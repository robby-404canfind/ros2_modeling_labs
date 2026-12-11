from pathlib import Path
import os
import shlex

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def start(context):
    description = Path(get_package_share_directory("mybot_description"))
    simulation = Path(get_package_share_directory("mybot_simulation"))
    model = description / "urdf" / LaunchConfiguration("model").perform(context)
    resources = os.pathsep.join(filter(None, [str(description.parent), os.getenv("GZ_SIM_RESOURCE_PATH")]))
    gazebo = Path(get_package_share_directory("ros_gz_sim")) / "launch/gz_sim.launch.py"
    args = ["-r", str(simulation / "worlds/course2.sdf")]
    if LaunchConfiguration("gui").perform(context) == "false":
        args[:0] = ["-s", "--headless-rendering"]
    topics = [
        "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
        "/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist",
        "/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry",
        "/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V",
        "/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model",
    ]
    if LaunchConfiguration("sensors").perform(context) == "true":
        topics.extend(["/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan",
                       "/camera/image@sensor_msgs/msg/Image[gz.msgs.Image"])
    return [
        SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", resources),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gazebo)),
            launch_arguments={"gz_args": shlex.join(args), "on_exit_shutdown": "true"}.items()),
        Node(package="robot_state_publisher", executable="robot_state_publisher", parameters=[
            {"use_sim_time": True, "robot_description": ParameterValue(model.read_text(), value_type=str)}]),
        Node(package="ros_gz_sim", executable="create",
             arguments=["-world", "course2", "-name", "mybot", "-topic", "/robot_description", "-z", "0.28"]),
        Node(package="ros_gz_bridge", executable="parameter_bridge", arguments=topics),
        Node(package="rviz2", executable="rviz2",
             condition=IfCondition(LaunchConfiguration("use_rviz")),
             arguments=["-d", str(description / "rviz" / "urdf_vis.rviz")],
             parameters=[{"use_sim_time": True}]),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("model", default_value="drive.urdf"),
        DeclareLaunchArgument("sensors", default_value="false", choices=["true", "false"]),
        DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
        DeclareLaunchArgument("use_rviz", default_value=LaunchConfiguration("gui"), choices=["true", "false"]),
        OpaqueFunction(function=start),
    ])
