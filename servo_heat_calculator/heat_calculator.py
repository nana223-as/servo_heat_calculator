# Copyright (c) 2026 Nagomi Shimizu
# SPDX-License-Identifier: BSD-3-Clause

import math

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray


class HeatCalculator(Node):

    def __init__(self):
        super().__init__('heat_calculator')

        self.subscription = self.create_subscription(
            Float64MultiArray,
            'servo_heat/input',
            self.calculate,
            10
        )

        self.publisher = self.create_publisher(
            Float64MultiArray,
            'servo_heat/result',
            10
        )

    def calculate(self, msg):

        if len(msg.data) != 3:
            self.get_logger().error(
                 'Expected three values: current, resistance and time.'
            )
            return

        current, resistance, duration = msg.data

        if not all(math.isfinite(x) for x in msg.data):
            self.get_logger().error('Invalid number.')
            return

        if resistance <= 0:
            self.get_logger().error(
                'Resistance must be positive.'
            )
            return

        if duration < 0:
            self.get_logger().error(
                'Time must not be negative.'
            )
            return

        power = current * current * resistance
        heat = power * duration

        if not math.isfinite(power) or not math.isfinite(heat):
            self.get_logger().error('Calculation overflow.')
            return

        result = Float64MultiArray()
        result.data = [power, heat]

        self.publisher.publish(result)


def main(args=None):
    rclpy.init(args=args)

    node = HeatCalculator()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
