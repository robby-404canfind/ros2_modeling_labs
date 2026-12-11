from pathlib import Path
import shlex
import subprocess
import tempfile
from xml.etree import ElementTree as ET

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def start(context):
    share = Path(get_package_share_directory("universalbot_description"))
    gz = Path(get_package_share_directory("ros_gz_sim"))
    kind = LaunchConfiguration("drive").perform(context)
    path = share / "urdf/robots" / f"{kind}.urdf.xacro"
    robot = xacro.process_file(str(path)).toxml()
    # gz sdf resolves the URDF links. The tire's low-friction axis must stay
    # in the chassis frame while the wheel spins.
    with tempfile.TemporaryDirectory() as folder:
        urdf = Path(folder) / "robot.urdf"
        urdf.write_text(robot)
        sdf = ET.fromstring(subprocess.check_output(["gz", "sdf", "-p", str(urdf)], text=True))
    if kind == "mecanum":
        namespace = "http://gazebosim.org/schema"
        ET.register_namespace("gz", namespace)
        for link in sdf.findall("model/link"):
            if link.get("name").endswith("_wheel_link"):
                axis = link.find("collision/surface/friction/ode/fdir1")
                axis.set(f"{{{namespace}}}expressed_in", "base_footprint")
    args = ["-r", str(share / "worlds/practice.sdf")]
    if LaunchConfiguration("gui").perform(context) == "false":
        args[:0] = ["-s", "--headless-rendering"]
    return [
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz / "launch/gz_sim.launch.py")),
            launch_arguments={"gz_args": shlex.join(args), "on_exit_shutdown": "true"}.items()),
        Node(package="ros_gz_sim", executable="create", arguments=["-world", "course2", "-name",
             kind, "-string", ET.tostring(sdf, encoding="unicode"), "-z", "0.08"]),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"use_sim_time": True, "robot_description": ParameterValue(robot, value_type=str)}]),
        Node(package="ros_gz_bridge", executable="parameter_bridge", arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock", "/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist",
            "/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry", "/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V",
            "/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model", "/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan",
            "/imu/data@sensor_msgs/msg/Imu[gz.msgs.IMU", "/rear_rgb_camera/image@sensor_msgs/msg/Image[gz.msgs.Image",
            "/camera/depth@sensor_msgs/msg/Image[gz.msgs.Image"]),
        # The cloud uses forward X. Keep the depth image in its optical frame.
        Node(package="ros_gz_bridge", executable="parameter_bridge", name="depth_points_bridge",
             arguments=["/camera/depth/points@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked"],
             parameters=[{
                 "override_frame_id": "camera_link",
                 "qos_overrides./camera/depth/points.publisher.reliability": "best_effort",
             }]),
    ]


def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument("drive", default_value="2wd", choices=["2wd", "4wd", "mecanum"]),
                             DeclareLaunchArgument("gui", default_value="true", choices=["true", "false"]),
                             OpaqueFunction(function=start)])
