from pathlib import Path
import os
import shlex

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def start(context):
    house = Path(LaunchConfiguration("house").perform(context)).expanduser().resolve()
    world = house / LaunchConfiguration("world_file").perform(context)
    if not world.is_file():
        raise FileNotFoundError(f"World file not found: {world}. Prepare or export it first.")
    description = Path(get_package_share_directory("mybot_description"))
    resources = os.pathsep.join(filter(None, [str(world.parent / "models"), str(description.parent),
                                              os.getenv("GZ_SIM_RESOURCE_PATH")]))
    gz = Path(get_package_share_directory("ros_gz_sim"))
    args = ["-r", str(world)]
    if LaunchConfiguration("gui").perform(context) == "false":
        args[:0] = ["-s", "--headless-rendering"]
    return [SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", resources),
            IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz / "launch/gz_sim.launch.py")),
                launch_arguments={"gz_args": shlex.join(args), "on_exit_shutdown": "true"}.items())]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("house", default_value=str(Path.home() / ".local/share/ros2_modeling_labs/house")),
        DeclareLaunchArgument("world_file", default_value="small_house.sdf"),
        DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
        OpaqueFunction(function=start),
    ])
