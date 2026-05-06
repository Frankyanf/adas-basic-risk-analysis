# ADAS 基础场景数据分析与风险识别项目
个人练手项目，使用 `Python / Pandas / NumPy / Matplotlib / Scikit-learn`

## 1. 项目背景

这是一个面向辅助驾驶基础场景的入门级数据分析项目，目标不是做复杂仿真，
而是搭建一条完整的小闭环：

**模拟数据 -> 特征计算 -> 风险规则判断 -> 简单模型分类 -> 图表展示**

项目覆盖 3 个基础 ADAS 场景：

1. `ACC` 跟车场景：关注前车距离、车速差、TTC。
2. `LKA` 车道保持场景：关注车道偏移和方向盘转角。
3. `Park Assist` 泊车辅助场景：关注障碍物距离和低速状态。

## 2. 项目结构

```text
adas-basic-risk-analysis/
├── data/
│   ├── adas_simulated_data.csv
│   └── adas_processed_data.csv
├── outputs/
│   ├── acc_ttc.png
│   ├── lka_lane_offset.png
│   └── park_obstacle_distance.png
├── generate_data.py
├── analysis.py
├── model.py
├── README.md
└── requirements.txt
```

## 3. 字段说明

| 字段名 | 含义 |
|---|---|
| `sample_id` | 样本编号 |
| `scenario` | 场景类型，包括 `ACC`、`LKA`、`Park Assist` |
| `ego_speed_kmh` | 自车速度，单位 km/h |
| `front_vehicle_speed_kmh` | 前车速度，主要用于 `ACC` |
| `front_distance_m` | 与前车距离，主要用于 `ACC` |
| `lane_offset_m` | 相对车道中心线的偏移，主要用于 `LKA` |
| `steering_angle_deg` | 方向盘转角，主要用于 `LKA` |
| `obstacle_distance_m` | 障碍物距离，主要用于 `Park Assist` |
| `brake` | 是否制动，`0` 表示未制动，`1` 表示制动 |
| `ttc_s` | Time To Collision，碰撞时间，主要用于 `ACC` |
| `risk_label` | 风险标签，`0` 表示低风险，`1` 表示高风险 |

## 4. 风险判断规则

### ACC 跟车场景

- `TTC < 3s`，认为存在较高跟车风险。
- 或者前车距离 `< 10m`，也认为存在风险。

### LKA 车道保持场景

- 车道偏移绝对值 `> 0.8m`，认为存在车道偏离风险。
- 或者方向盘转角绝对值 `> 15°`，认为车辆状态变化较明显。

### Park Assist 泊车辅助场景

- 障碍物距离 `< 0.8m` 且车速 `> 3 km/h`，认为存在泊车风险。

## 5. 运行方法

建议优先使用项目虚拟环境运行，避免系统 Python 缺少依赖。

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python generate_data.py
python analysis.py
python model.py
```

如果你不使用虚拟环境，也可以手动安装：

```bash
pip install pandas numpy matplotlib scikit-learn
```

## 6. 当前输出

项目会输出：

1. 模拟数据文件 `data/adas_simulated_data.csv`
2. 处理后数据文件 `data/adas_processed_data.csv`
3. 三张基础图表
4. 模型准确率、混淆矩阵、分类报告

## 7. 图表示例

### ACC 场景：前车距离与 TTC

![ACC Scenario](outputs/acc_ttc.png)

### LKA 场景：车道偏移分布

![LKA Scenario](outputs/lka_lane_offset.png)

### Park Assist 场景：车速与障碍物距离

![Park Assist Scenario](outputs/park_obstacle_distance.png)

## 8. 说明

- 这是一个教学和练手导向的小项目，不是工业级 ADAS 系统。
- 风险标签来自人工规则，因此模型更像是在学习这些规则，而不是学习真实世界驾驶风险。
- 适合作为课程作业、简历项目或数据分析入门作品。
