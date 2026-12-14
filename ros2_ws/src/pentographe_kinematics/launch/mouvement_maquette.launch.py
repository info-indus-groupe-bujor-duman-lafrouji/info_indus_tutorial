from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.actions import ExecuteProcess
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

import os


def generate_launch_description():

    package_dir = os.path.expanduser(
        '~/info_indus/info_indus_tutorial/ros2_ws/src/pentographe_kinematics'
    )

    enable_motors = LaunchConfiguration('enable_motors')

    return LaunchDescription([

        DeclareLaunchArgument(
            'enable_motors',
            default_value='false'
        ),

        # Driver Dynamixel
        Node(
            package='dynamixel_sdk_examples',
            executable='read_write_node',
            output='screen'
        ),

        # Modèle géométrique inverse
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    package_dir,
                    'launch',
                    'kinematics.launch.py'
                )
            )
        ),

        # Bridge Python
        ExecuteProcess(
            cmd=[
                'python3',
                os.path.join(
                    package_dir,
                    'pentographe_kinematics',
                    'dynamixel_bridge.py'
                ),
                '--ros-args',
                '--params-file',
                os.path.join(
                    package_dir,
                    'config',
                    'calibration.yaml'
                ),
                '-p',
                ['enable_motors:=', enable_motors]
            ],
            output='screen'
        )
    ])
