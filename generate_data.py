"""
generate_data.py
生成简易 ADAS 场景模拟数据。场景包括：ACC 跟车、LKA 车道保持、Park Assist 泊车。
"""

from pathlib import Path

import numpy as np
import pandas as pd


DATA_DIR = Path("data")
SIMULATED_DATA_PATH = DATA_DIR / "adas_simulated_data.csv"


def generate_acc_data(n=300, seed=42):
    """生成 ACC 跟车场景数据。"""
    rng = np.random.default_rng(seed)
    ego_speed = rng.uniform(30, 110, n)  # km/h
    front_vehicle_speed = ego_speed + rng.normal(-5, 12, n)
    front_vehicle_speed = np.clip(front_vehicle_speed, 0, 120)
    front_distance = rng.uniform(5, 120, n)  # m
    brake = rng.integers(0, 2, n)

    return pd.DataFrame(
        {
            "scenario": "ACC",
            "ego_speed_kmh": ego_speed,
            "front_vehicle_speed_kmh": front_vehicle_speed,
            "front_distance_m": front_distance,
            "lane_offset_m": np.nan,
            "steering_angle_deg": np.nan,
            "obstacle_distance_m": np.nan,
            "brake": brake,
        }
    )


def generate_lka_data(n=300, seed=43):
    """生成 LKA 车道保持场景数据。"""
    rng = np.random.default_rng(seed)
    ego_speed = rng.uniform(40, 100, n)
    lane_offset = rng.normal(0, 0.45, n)  # m
    steering_angle = rng.normal(0, 8, n)  # deg

    return pd.DataFrame(
        {
            "scenario": "LKA",
            "ego_speed_kmh": ego_speed,
            "front_vehicle_speed_kmh": np.nan,
            "front_distance_m": np.nan,
            "lane_offset_m": lane_offset,
            "steering_angle_deg": steering_angle,
            "obstacle_distance_m": np.nan,
            "brake": np.nan,
        }
    )


def generate_park_data(n=300, seed=44):
    """生成泊车辅助场景数据。"""
    rng = np.random.default_rng(seed)
    ego_speed = rng.uniform(1, 15, n)
    obstacle_distance = rng.uniform(0.1, 5.0, n)
    brake = rng.integers(0, 2, n)

    return pd.DataFrame(
        {
            "scenario": "Park Assist",
            "ego_speed_kmh": ego_speed,
            "front_vehicle_speed_kmh": np.nan,
            "front_distance_m": np.nan,
            "lane_offset_m": np.nan,
            "steering_angle_deg": np.nan,
            "obstacle_distance_m": obstacle_distance,
            "brake": brake,
        }
    )


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    acc = generate_acc_data()
    lka = generate_lka_data()
    park = generate_park_data()

    df = pd.concat([acc, lka, park], ignore_index=True)
    df.insert(0, "sample_id", range(1, len(df) + 1))
    df.to_csv(SIMULATED_DATA_PATH, index=False)

    print(f"数据已生成：{SIMULATED_DATA_PATH}")
    print(df.head())


if __name__ == "__main__":
    main()
