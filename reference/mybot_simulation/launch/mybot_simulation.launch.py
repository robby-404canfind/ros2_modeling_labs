"""Start one four-wheel mybot or the two-robot namespace exercise."""
import os
from pathlib import Path
import shlex

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def start(context):
    description = Path(get_package_share_directory("mybot_description"))
    simulation = Path(get_package_share_directory("mybot_simulation"))
    gz = Path(get_package_share_directory("ros_gz_sim"))
    dual = LaunchConfiguration("two_robots").perform(context) == "true"
    sensors = LaunchConfiguration("sensors").perform(context)
    args = ["-r", str(simulation / "worlds/course2.sdf")]
    if LaunchConfiguration("gui").perform(context) == "false":
        args[:0] = ["-s", "--headless-rendering"]
    resources = os.pathsep.join(filter(None, [str(description.parent), os.getenv("GZ_SIM_RESOURCE_PATH")]))
    actions = [
        SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", resources),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz / "launch/gz_sim.launch.py")),
            launch_arguments={"gz_args": shlex.join(args), "on_exit_shutdown": "true"}.items()),
        Node(package="ros_gz_bridge", executable="parameter_bridge", name="clock_bridge",
             arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock"]),
    ]
    # The wheel centers sit 0.025 m below base_link. The wheel radius is 0.035 m.
    base_height = 0.025 + 0.035
    for index, name in enumerate(("robot1", "robot2") if dual else ("mybot",)):
        namespace = name if dual else ""
        prefix = name + "/" if dual else ""
        robot_path = description / "urdf" / ("box_bot.urdf.xacro" if dual else "mybot.urdf.xacro")
        robot = xacro.process_file(str(robot_path), mappings={"robot_name": name, "sensors": sensors}).toxml()
        topics = ["cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist", "odom@nav_msgs/msg/Odometry[gz.msgs.Odometry",
                  "joint_states@sensor_msgs/msg/JointState[gz.msgs.Model", "tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V"]
        if not dual and sensors == "true":
            topics.extend(["scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan",
                           "camera/image@sensor_msgs/msg/Image[gz.msgs.Image",
                           "camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo"])
        actions.extend([
            Node(package="robot_state_publisher", executable="robot_state_publisher", namespace=namespace,
                 parameters=[{"frame_prefix": prefix, "use_sim_time": True,
                              "robot_description": ParameterValue(robot, value_type=str)}]),
            Node(package="ros_gz_sim", executable="create", name="spawn_" + name,
                 arguments=["-world", "course2", "-name", name, "-topic", "/" + prefix + "robot_description",
                            "-x", str(index), "-y", str(index), "-z", str(base_height + 0.002) if dual else "0.28"]),
            Node(package="ros_gz_bridge", executable="parameter_bridge", name="bridge_" + name,
                 arguments=["/" + prefix + topic for topic in topics],
                 remappings=[("/" + prefix + "tf", "/tf")] if dual else []),
        ])
        if dual:
            actions.append(Node(package="tf2_ros", executable="static_transform_publisher",
                name="world_to_" + name, arguments=["--x", str(index), "--y", str(index), "--z", str(base_height),
                                                    "--frame-id", "world", "--child-frame-id", prefix + "odom"]))
    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
        DeclareLaunchArgument("two_robots", default_value="false", choices=["true", "false"]),
        DeclareLaunchArgument("sensors", default_value="true", choices=["true", "false"]),
        OpaqueFunction(function=start),
    ])
