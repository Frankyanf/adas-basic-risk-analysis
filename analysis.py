"""
analysis.py
读取模拟数据，计算 TTC 与风险标签，并生成基础图表。
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(".")
DATA_PATH = PROJECT_ROOT / "data" / "adas_simulated_data.csv"
PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "adas_processed_data.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
MPL_CONFIG_DIR = OUTPUT_DIR / ".matplotlib"

# 将 matplotlib 缓存写到项目目录下，避免某些环境中用户目录无写权限的警告。
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CONFIG_DIR))

import matplotlib.pyplot as plt


def calculate_ttc(row):
    """
    TTC = 前车距离 / 相对速度
    相对速度 = 自车速度 - 前车速度，需要从 km/h 转换为 m/s。
    当前车更快或速度相同时，TTC 记为无穷大，表示短时间内不容易追尾。
    """
    if row["scenario"] != "ACC":
        return np.nan

    relative_speed_kmh = row["ego_speed_kmh"] - row["front_vehicle_speed_kmh"]
    relative_speed_ms = relative_speed_kmh / 3.6

    if relative_speed_ms <= 0:
        return np.inf
    return row["front_distance_m"] / relative_speed_ms


def label_risk(row):
    """用简单规则生成风险标签：0=低风险，1=高风险。"""
    if row["scenario"] == "ACC":
        return int(row["ttc_s"] < 3 or row["front_distance_m"] < 10)

    if row["scenario"] == "LKA":
        return int(abs(row["lane_offset_m"]) > 0.8 or abs(row["steering_angle_deg"]) > 15)

    if row["scenario"] == "Park Assist":
        return int(row["obstacle_distance_m"] < 0.8 and row["ego_speed_kmh"] > 3)

    return 0


def plot_acc_ttc(df):
    acc = df[df["scenario"] == "ACC"].replace([np.inf], np.nan).dropna(subset=["ttc_s"])
    plt.figure(figsize=(8, 5))
    plt.scatter(acc["front_distance_m"], acc["ttc_s"], alpha=0.7)
    plt.axhline(y=3, linestyle="--", label="TTC risk threshold = 3s")
    plt.xlabel("Front Vehicle Distance (m)")
    plt.ylabel("TTC (s)")
    plt.title("ACC Scenario: Distance vs TTC")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "acc_ttc.png", dpi=150)
    plt.close()


def plot_lka_offset(df):
    lka = df[df["scenario"] == "LKA"]
    plt.figure(figsize=(8, 5))
    plt.hist(lka["lane_offset_m"], bins=30)
    plt.axvline(x=0.8, linestyle="--", label="Risk threshold")
    plt.axvline(x=-0.8, linestyle="--")
    plt.xlabel("Lane Offset (m)")
    plt.ylabel("Count")
    plt.title("LKA Scenario: Lane Offset Distribution")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "lka_lane_offset.png", dpi=150)
    plt.close()


def plot_park_distance(df):
    park = df[df["scenario"] == "Park Assist"]
    plt.figure(figsize=(8, 5))
    plt.scatter(park["ego_speed_kmh"], park["obstacle_distance_m"], alpha=0.7)
    plt.axhline(y=0.8, linestyle="--", label="Obstacle distance threshold = 0.8m")
    plt.xlabel("Ego Speed (km/h)")
    plt.ylabel("Obstacle Distance (m)")
    plt.title("Park Assist Scenario: Speed vs Obstacle Distance")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "park_obstacle_distance.png", dpi=150)
    plt.close()


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MPL_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"未找到输入数据文件：{DATA_PATH}。请先运行 generate_data.py。")

    df = pd.read_csv(DATA_PATH)
    df["ttc_s"] = df.apply(calculate_ttc, axis=1)
    df["risk_label"] = df.apply(label_risk, axis=1)

    df.to_csv(PROCESSED_DATA_PATH, index=False)

    summary = df.groupby("scenario")["risk_label"].agg(["count", "sum", "mean"])
    summary = summary.rename(columns={"sum": "risk_count", "mean": "risk_rate"})
    print("风险统计：")
    print(summary)

    plot_acc_ttc(df)
    plot_lka_offset(df)
    plot_park_distance(df)
    print(f"图表已保存到 {OUTPUT_DIR}/ 文件夹")


if __name__ == "__main__":
    main()
