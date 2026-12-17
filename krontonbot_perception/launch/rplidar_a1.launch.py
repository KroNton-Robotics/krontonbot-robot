#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    package_share = get_package_share_directory('krontonbot_perception')
    parameters_file = os.path.join(
        package_share, 'config', 'rplidar_a1.yaml'
    )

    scan_topic = LaunchConfiguration('scan_topic')

    return LaunchDescription([
        DeclareLaunchArgument(
            'scan_topic', default_value='scan',
            description='Topic the lidar scan is published on'),
        Node(
            package='rplidar_ros',
            executable='rplidar_node',
            name='rplidar_node',
            parameters=[parameters_file],
            remappings=[('scan', scan_topic)],
            output='screen'),
    ])
