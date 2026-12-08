from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def display(context):
    share = Path(get_package_share_directory("urdfbot_description"))
    path = share / "urdf" / LaunchConfiguration("model").perform(context)
    return [
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": ParameterValue(path.read_text(), value_type=str)}]),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui"),
        Node(package="rviz2", executable="rviz2", arguments=["-d", str(share / "rviz/urdf_vis.rviz")]),
    ]


def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument("model", default_value="urdfbot_simple.urdf"),
                              OpaqueFunction(function=display)])
