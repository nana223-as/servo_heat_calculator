# Copyright (c) 2026 Nagomi Shimizu
# SPDX-License-Identifier: BSD-3-Clause
from setuptools import find_packages, setup

package_name = 'servo_heat_calculator'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Nagomi Shimizu',
    maintainer_email='s25c1054wk@chibatech.ac.jp',
    description='Calculate servo motor winding heat and power.',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
        entry_points={
        'console_scripts': [
            'heat_calculator = servo_heat_calculator.heat_calculator:main',
        ],
    },
)
