from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def display(context):
    share = Path(get_package_share_directory("mybot_description"))
    model = share / "urdf" / LaunchConfiguration("model").perform(context)
    return [
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": ParameterValue(model.read_text(), value_type=str)}]),
        Node(package="rviz2", executable="rviz2", condition=IfCondition(LaunchConfiguration("use_rviz")),
             arguments=["-d", str(share / "rviz/urdf_vis.rviz")]),
    ]


def generate_launch_description():
    folder = Path(get_package_share_directory("mybot_simulation")) / "launch"
    world = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(folder / "start_world.launch.py")),
        launch_arguments={"gui": LaunchConfiguration("gui")}.items())
    robot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(folder / "spawn_robot.launch.py")),
        launch_arguments={key: LaunchConfiguration(key) for key in ("model", "x", "y", "z")}.items())
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
        DeclareLaunchArgument("use_rviz", default_value="true", choices=["true", "false"]),
        DeclareLaunchArgument("model", default_value="ch02_06.urdf"),
        DeclareLaunchArgument("x", default_value="0"),
        DeclareLaunchArgument("y", default_value="0"),
        DeclareLaunchArgument("z", default_value="0.42"),
        world, robot, OpaqueFunction(function=display),
    ])
