# servo_heat_calculator

サーボモーターの巻線電流、巻線抵抗、通電時間から、
発熱電力と発熱量を計算するROS 2パッケージです。

ロボット相撲や二足歩行ロボットなどの
モーターの発熱量を見積もるために利用できます。

## 計算方法

- 発熱電力 P [W] = I² × R
- 発熱量 Q [J] = P × t

Iは巻線電流 [A]、Rは巻線抵抗 [Ω]、
tは通電時間 [s] を表します。

電流と抵抗が一定であると仮定した計算です。
放熱やモーター内部のほかの損失は考慮していません。
サーボ全体の温度を推定するものではありません。

## 動作環境

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3.12

## インストール方法

ROS 2 Jazzyがインストールされている必要があります。

```bash
$ sudo apt update
$ sudo apt install git python3-colcon-common-extensions python3-pytest ros-jazzy-rclpy ros-jazzy-std-msgs
$ source /opt/ros/jazzy/setup.bash
$ mkdir -p ~/ros2_ws/src
$ cd ~/ros2_ws/src
$ git clone https://github.com/nana223-as/servo_heat_calculator.git
$ cd ~/ros2_ws
$ colcon build --packages-select servo_heat_calculator
$ source ~/ros2_ws/install/setup.bash
```

## 使用方法

### ターミナル1：ノードの起動

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 run servo_heat_calculator heat_calculator
```

### ターミナル2：計算結果の受信

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic echo /servo_heat/result
```

### ターミナル3：データの送信

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic pub --once /servo_heat/input std_msgs/msg/Float64MultiArray "{data: [2.0, 1.0, 10.0]}"
```

入力値は、巻線電流2 A、巻線抵抗1 Ω、
通電時間10秒です。

### 出力例

```yaml
layout:
  dim: []
  data_offset: 0
data:
- 4.0
- 40.0
---
```

発熱電力が4 W、発熱量が40 Jであることを示しています。

## ノード

### heat_calculator

受信したデータから発熱電力と発熱量を計算し、
結果をパブリッシュします。

## トピック

| トピック名 | 通信方法 | メッセージ型 |
| --- | --- | --- |
| `/servo_heat/input` | Subscribe | `std_msgs/msg/Float64MultiArray` |
| `/servo_heat/result` | Publish | `std_msgs/msg/Float64MultiArray` |

### 入力データ

以下の順番で3つの数値を入力します。

1. 巻線電流 [A]
2. 巻線抵抗 [Ω]
3. 通電時間 [s]

抵抗値は正の数、通電時間は0以上としてください。
電流値は有限の実数を指定します。

異常値を受信した場合はエラーを表示し、
計算結果をパブリッシュしません。

### 出力データ

1. 発熱電力 [W]
2. 発熱量 [J]

## テスト

```bash
$ cd ~/ros2_ws
$ source install/setup.bash
$ colcon test --packages-select servo_heat_calculator
$ colcon test-result --verbose
```

正常値、小数、ゼロ、異常値および
異常入力後の動作を確認します。

## ライセンス

- BSD-3-Clause
- Copyright (c) 2026 Nagomi Shimizu
