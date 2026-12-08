from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def spawn(context):
    share = Path(get_package_share_directory("mybot_description"))
    model = share / "urdf" / LaunchConfiguration("model").perform(context)
    return [Node(package="ros_gz_sim", executable="create", output="screen",
                 arguments=["-world", LaunchConfiguration("world"), "-file", str(model),
                            "-name", "mybot", "-x", LaunchConfiguration("x"), "-y", LaunchConfiguration("y"),
                            "-z", LaunchConfiguration("z")])]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("model", default_value="ch02_06.urdf"),
        DeclareLaunchArgument("world", default_value="default"),
        DeclareLaunchArgument("x", default_value="0"), DeclareLaunchArgument("y", default_value="0"),
        DeclareLaunchArgument("z", default_value="0.42"), OpaqueFunction(function=spawn),
    ])
