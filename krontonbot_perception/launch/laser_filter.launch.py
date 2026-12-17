#!/usr/bin/env python3
"""Angular laser scan filter (filter only, no lidar driver).

Pipeline (defaults):
    lidar / Gazebo  --/scan-->  scan_to_scan_filter_chain  --/scan_filtered-->  SLAM / AMCL / Nav2

The lidar driver is not started here, so the same launch file works on the
real robot (run rplidar_a1.launch.py separately) and in simulation (Gazebo
bridge publishes /scan).

Usage:
    ros2 launch krontonbot_perception laser_filter.launch.py
    ros2 launch krontonbot_perception laser_filter.launch.py use_sim_time:=true
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    package_share = get_package_share_directory('krontonbot_perception')

    use_sim_time = LaunchConfiguration('use_sim_time')
    scan_in = LaunchConfiguration('scan_in')
    scan_out = LaunchConfiguration('scan_out')
    filter_params = LaunchConfiguration('filter_params')

    declare_args = [
        DeclareLaunchArgument(
            'use_sim_time', default_value='false',
            description='Use the simulation (Gazebo) clock'),
        DeclareLaunchArgument(
            'scan_in', default_value='scan',
            description='Raw scan topic the filter subscribes to'),
        DeclareLaunchArgument(
            'scan_out', default_value='scan_filtered',
            description='Filtered scan topic'),
        DeclareLaunchArgument(
            'filter_params',
            default_value=os.path.join(package_share, 'config', 'laser_filter.yaml'),
            description='laser_filters chain parameters'),
    ]

    scan_filter = Node(
        package='laser_filters',
        executable='scan_to_scan_filter_chain',
        name='scan_to_scan_filter_chain',
        parameters=[
            filter_params,
            {'use_sim_time': ParameterValue(use_sim_time, value_type=bool)},
        ],
        remappings=[
            ('scan', scan_in),
            ('scan_filtered', scan_out),
        ],
        output='screen',
    )

    return LaunchDescription(declare_args + [scan_filter])
