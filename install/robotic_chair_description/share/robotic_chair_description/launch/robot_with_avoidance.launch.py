#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    
    # Path to your URDF file
    # CHANGE THIS to your actual URDF path!
    urdf_file = os.path.join(
        os.path.expanduser('~'),
        'ros2_ws',
        'src',
        'robotic_chair_description',
        'urdf',
        'chair.urdf'
    )
    
    # Read URDF file
    with open(urdf_file, 'r') as f:
        robot_description = f.read()
    
    # ===== GAZEBO =====
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            ])
        ]),
        launch_arguments={
            'verbose': 'true',
            'pause': 'false'
        }.items()
    )
    
    # ===== ROBOT STATE PUBLISHER =====
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }]
    )
    
    # ===== SPAWN ROBOT IN GAZEBO =====
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_entity',
        output='screen',
        arguments=[
            '-entity', 'chair_robot',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.2'
        ]
    )
    
    # ===== OBSTACLE AVOIDANCE NODE =====
    obstacle_avoidance = Node(
        package='chair_navigation',
        executable='obstacle_avoidance',
        name='obstacle_avoidance',
        output='screen',
        parameters=[{
            'safe_distance': 0.8,
            'warning_distance': 1.5,
            'max_speed': 0.5,
            'turn_speed': 1.0,
            'use_sim_time': True
        }]
    )
    
    # ===== RVIZ (Optional - for visualization) =====
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', PathJoinSubstitution([
            FindPackageShare('chair_navigation'),
            'rviz',
            'robot_view.rviz'
        ])] if os.path.exists(os.path.join(
            get_package_share_directory('chair_navigation'),
            'rviz',
            'robot_view.rviz'
        )) else []
    )
    
    return LaunchDescription([
        # 1. Start Gazebo
        gazebo,
        
        # 2. Start robot state publisher
        robot_state_publisher,
        
        # 3. Wait 2 seconds, then spawn robot
        TimerAction(
            period=2.0,
            actions=[spawn_robot]
        ),
        
        # 4. Wait 4 seconds, then start obstacle avoidance
        TimerAction(
            period=4.0,
            actions=[obstacle_avoidance]
        ),
        
        # 5. Optional: Start RViz
        # TimerAction(
        #     period=5.0,
        #     actions=[rviz]
        # ),
    ])
