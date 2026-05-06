"""
model.py
使用简单机器学习模型对风险标签进行分类。这里使用 RandomForestClassifier，
目标是演示基础建模流程，不追求工业级效果。
"""

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


DATA_PATH = Path("data") / "adas_processed_data.csv"


def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"未找到处理后的数据文件：{DATA_PATH}。请先运行 analysis.py。")

    df = pd.read_csv(DATA_PATH)

    features = [
        "scenario",
        "ego_speed_kmh",
        "front_vehicle_speed_kmh",
        "front_distance_m",
        "lane_offset_m",
        "steering_angle_deg",
        "obstacle_distance_m",
        "brake",
        "ttc_s",
    ]
    target = "risk_label"

    X = df[features].replace([float("inf")], 999)
    y = df[target]

    categorical_features = ["scenario"]
    numeric_features = [col for col in features if col not in categorical_features]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
            ("num", SimpleImputer(strategy="median"), numeric_features),
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", RandomForestClassifier(n_estimators=100, random_state=42)),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print("模型准确率：", round(accuracy_score(y_test, y_pred), 4))
    print("混淆矩阵：")
    print(confusion_matrix(y_test, y_pred))
    print("分类报告：")
    print(classification_report(y_test, y_pred))


if __name__ == "__main__":
    main()
