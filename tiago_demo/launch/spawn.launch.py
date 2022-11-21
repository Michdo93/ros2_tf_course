#!/usr/bin/python3
# -*- coding: utf-8 -*-

#import random

from launch_ros.actions import Node
from launch import LaunchDescription

from launch.actions import ExecuteProcess

from launch.substitutions import Command, PathJoinSubstitution, FindExecutable
from launch_ros.substitutions import FindPackageShare

from launch_pal.include_utils import include_launch_py_description

# Publish Robot Model
tiago_state_publisher = include_launch_py_description(
    'tiago_description',
    ['launch', 'robot_state_publisher.launch.py'])


def generate_launch_description():

    # Position [X, Y, Z] and orientation [Roll, Pitch, Yaw]
    position = [0.0, 0.0, 0.0]
    orientation = [0.0, 0.0, 0.0]
    # Robot name in Gazebo
    robot_base_name = "tiago"

    # Spawn robot in Gazebo
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_entity',
        output='screen',
        arguments=['-entity',
                   robot_base_name,
                   '-x', str(position[0]), '-y', str(position[1]
                                                     ), '-z', str(position[2]),
                   '-R', str(orientation[0]), '-P', str(orientation[1]
                                                        ), '-Y', str(orientation[2]),
                   '-topic', '/robot_description'
                   ]
    )

    # Create and return launch description object
    return LaunchDescription(
        [
            tiago_state_publisher,
            spawn_robot,
        ]
    )
