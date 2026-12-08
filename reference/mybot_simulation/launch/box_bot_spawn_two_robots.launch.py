from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    share = Path(get_package_share_directory("mybot_simulation"))
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(share / "launch/mybot_simulation.launch.py")),
            launch_arguments={"two_robots": "true", "gui": LaunchConfiguration("gui")}.items()),
    ])
