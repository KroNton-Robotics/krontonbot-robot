#!/usr/bin/env python3
"""RPLidar A1 + angular scan filter.

Pipeline (defaults):
    rplidar_node  --/scan_raw-->  scan_to_scan_filter_chain  --/scan-->  SLAM / AMCL / Nav2

The filtered scan is published on /scan, so the slam, localization and
navigation configs keep working unchanged. The raw scan stays on /scan_raw
for debugging and for measuring the rod angles.

Usage:
    ros2 launch krontonbot_perception laser_filter.launch.py
    ros2 launch krontonbot_perception laser_filter.launch.py use_lidar:=false scan_in:=scan
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    package_share = get_package_share_directory('krontonbot_perception')

    use_lidar = LaunchConfiguration('use_lidar')
    scan_in = LaunchConfiguration('scan_in')
    scan_out = LaunchConfiguration('scan_out')
    filter_params = LaunchConfiguration('filter_params')

    declare_args = [
        DeclareLaunchArgument(
            'use_lidar', default_value='true',
            description='Also start the RPLidar A1 driver (publishing on scan_in)'),
        DeclareLaunchArgument(
            'scan_in', default_value='scan_raw',
            description='Raw scan topic the filter subscribes to'),
        DeclareLaunchArgument(
            'scan_out', default_value='scan',
            description='Filtered scan topic'),
        DeclareLaunchArgument(
            'filter_params',
            default_value=os.path.join(package_share, 'config', 'laser_filter.yaml'),
            description='laser_filters chain parameters'),
    ]

    lidar = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(package_share, 'launch', 'rplidar_a1.launch.py')),
        launch_arguments={'scan_topic': scan_in}.items(),
        condition=IfCondition(use_lidar),
    )

    scan_filter = Node(
        package='laser_filters',
        executable='scan_to_scan_filter_chain',
        name='scan_to_scan_filter_chain',
        parameters=[filter_params],
        remappings=[
            ('scan', scan_in),
            ('scan_filtered', scan_out),
        ],
        output='screen',
    )

    return LaunchDescription(declare_args + [lidar, scan_filter])
