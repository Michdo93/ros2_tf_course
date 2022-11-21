# Copyright (c) 2021 PAL Robotics S.L.
# Modified by Roberto Zegers R.
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from os import environ, pathsep

from ament_index_python.packages import get_package_share_directory, get_package_prefix

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, TimerAction, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_pal.include_utils import include_launch_py_description

from launch_ros.actions import Node

pkg_gazebo_world = get_package_share_directory('tiago_demo')


def get_model_paths(packages_names):
    model_paths = ""
    for package_name in packages_names:
        if model_paths != "":
            model_paths += pathsep

        package_path = get_package_prefix(package_name)
        model_path = os.path.join(package_path, "share")

        model_paths += model_path

    return model_paths


def get_resource_paths(packages_names):
    resource_paths = ""
    for package_name in packages_names:
        if resource_paths != "":
            resource_paths += pathsep

        package_path = get_package_prefix(package_name)
        resource_paths += package_path

    return resource_paths


joint_state_publisher_gui = Node(
    package='joint_state_publisher_gui',
    executable='joint_state_publisher_gui',
    name='joint_state_publisher_gui',
)

# rviz_config_dir = os.path.join(
#     get_package_share_directory('tiago_demo'),
#     'rviz',
#     'tiago.rviz')

# rviz2 = Node(
#     package='rviz2',
#     executable='rviz2',
#     name='rviz2',
#     arguments=['-d', rviz_config_dir],
#     output='screen',
# )


def generate_launch_description():

    # Gazebo launch
    # gazebo = IncludeLaunchDescription(
    #     PythonLaunchDescriptionSource([os.path.join(
    #         get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]),
    # )

    tiago_spawn = include_launch_py_description(
        'tiago_demo', ['launch', 'spawn.launch.py'])

    tiago_default_controllers = include_launch_py_description(
        'tiago_controller_configuration',
        ['launch', 'default_controllers.launch.py'])

    # We get the whole install dir
    # We do this to avoid having to copy or softlink manually the packages so that gazebo can find them
    description_package_name = "tiago_demo"
    install_dir = get_package_prefix(description_package_name)

    # Set the path to the WORLD model files. Is to find the models inside the models folder in my_box_bot_gazebo package
    gazebo_models_path = os.path.join(pkg_gazebo_world, 'models')
    # os.environ["GAZEBO_MODEL_PATH"] = gazebo_models_path

    if 'GAZEBO_MODEL_PATH' in os.environ:
        os.environ['GAZEBO_MODEL_PATH'] = os.environ['GAZEBO_MODEL_PATH'] + \
            ':' + install_dir + '/share' + ':' + gazebo_models_path
    else:
        os.environ['GAZEBO_MODEL_PATH'] = install_dir + \
            "/share" + ':' + gazebo_models_path

    # pal-hey5 end-effector
    # Base: pmb2_description
    packages = ['tiago_description', 'pmb2_description',
                'hey5_description', 'pal_gripper_description', 'tiago_demo']

    model_path = get_model_paths(packages)
    resource_path = get_resource_paths(packages)

    if 'GAZEBO_MODEL_PATH' in environ:
        model_path += pathsep + environ['GAZEBO_MODEL_PATH']

    if 'GAZEBO_RESOURCE_PATH' in environ:
        resource_path += pathsep + environ['GAZEBO_RESOURCE_PATH']

    return LaunchDescription([
        SetEnvironmentVariable("GAZEBO_MODEL_PATH", model_path),
        # Using this prevents shared library from being found
        SetEnvironmentVariable("GAZEBO_RESOURCE_PATH", resource_path),
        # DeclareLaunchArgument(
        #     'world',
        #     default_value=[os.path.join(
        #         pkg_gazebo_world, 'worlds', 'tiago_demo_hollow.world'), ''],
        #     description='SDF world file'),
        # gazebo,
        tiago_spawn,
        TimerAction(
            period=7.0,
            actions=[tiago_default_controllers],
            cancel_on_shutdown=False
        ),
        # rviz2,
        joint_state_publisher_gui,

    ])
