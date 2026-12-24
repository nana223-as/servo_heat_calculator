# Copyright (c) 2026 Nagomi Shimizu
# SPDX-License-Identifier: BSD-3-Clause

import os
import signal
import subprocess
import time
import uuid

import rclpy
from std_msgs.msg import Float64MultiArray


def test_communication():

    rclpy.init()

    namespace = '/test_' + uuid.uuid4().hex

    process = subprocess.Popen(
        [
            'ros2', 'run',
            'servo_heat_calculator', 'heat_calculator',
            '--ros-args', '-r', '__ns:=' + namespace
        ],
        start_new_session=True
    )

    node = rclpy.create_node(
        'test_client',
        namespace=namespace
    )

    results = []

    publisher = node.create_publisher(
        Float64MultiArray,
        'servo_heat/input',
        10
    )

    subscription = node.create_subscription(
        Float64MultiArray,
        'servo_heat/result',
        lambda msg: results.append(list(msg.data)),
        10
    )

    def wait_until(condition, seconds):
        deadline = time.monotonic() + seconds

        while time.monotonic() < deadline:
            if condition():
                return True

            rclpy.spin_once(node, timeout_sec=0.1)

        return condition()

    def send(values):
        msg = Float64MultiArray()
        msg.data = values
        publisher.publish(msg)

    def check_result(values, expected):
        results.clear()
        send(values)

        assert wait_until(lambda: bool(results), 5.0)
        assert results[0] == expected

    def check_error(values):
        results.clear()
        send(values)

        assert not wait_until(lambda: bool(results), 1.0)
        assert process.poll() is None

    try:
        assert wait_until(
            lambda: publisher.get_subscription_count() > 0
            and node.count_publishers(
                namespace + '/servo_heat/result'
            ) > 0,
            15.0
        )

        # Normal inputs
        check_result([2.0, 1.0, 10.0], [4.0, 40.0])
        check_result([0.5, 2.0, 10.0], [0.5, 5.0])
        check_result([0.0, 1.0, 10.0], [0.0, 0.0])
        check_result([2.0, 1.0, 0.0], [4.0, 0.0])

        # Invalid inputs
        check_error([2.0, -1.0, 10.0])
        check_error([2.0, 0.0, 10.0])
        check_error([2.0, 1.0, -10.0])
        check_error([2.0, 1.0])
        check_error([float('nan'), 1.0, 10.0])

        # Check recovery after invalid inputs
        check_result([3.0, 2.0, 5.0], [18.0, 90.0])

    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGINT)

            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()

        node.destroy_node()
        rclpy.shutdown()
