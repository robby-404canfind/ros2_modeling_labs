# Run the chapter references

Use this workspace when you want to compare a completed example with your own. Keep building your own packages in ros2_ws as shown in class. The reference packages use the original package names.

```bash
source /opt/ros/lyrical/setup.bash
mkdir -p ~/modeling_reference_ws/src
cd ~/modeling_reference_ws/src
git clone https://github.com/robby-404canfind/ros2_modeling_labs.git
cd ~/modeling_reference_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

Open another terminal with Ctrl+Alt+T whenever a launch file needs to stay running. Source `~/modeling_reference_ws/install/setup.bash` there to select the reference packages. Stop each simulation with Ctrl+C in its launch terminal before starting another.

## Part 2 · Frames and URDF

Publish the table frame and leave the terminal running:

```bash
ros2 run tf2_ros static_transform_publisher --x 1.5 --y -0.5 --z 0.92 --frame-id map --child-frame-id table1
```

In a second terminal, run `ros2 run tf2_ros tf2_echo map table1`. The table origin is at (1.50, –0.50, 0.92) metres in map. For Part 2 Ch02-03, launch the first cube in RViz:

```bash
ros2 launch urdfbot_description urdf_visualize.launch.py model:=ch02_03_1.urdf
```

Use the same command with another filename from [urdf](urdfbot_description/urdf). Ch02-04 compares fixed links and visual offsets. Ch02-05 compares continuous, revolute and prismatic joints. Ch02-06 adds colors, Ch02-07 uses meshes, and Ch02-08 adds the arm and claw. For Ch02-09, stop the previous launch and open the claw model. Install the plotting tools once.

```bash
sudo apt install ros-lyrical-plotjuggler ros-lyrical-foxglove-bridge
ros2 launch urdfbot_description urdf_visualize.launch.py model:=ch02_09_plot.urdf
```

In a second terminal, open the bridge on your own computer:

```bash
ros2 run foxglove_bridge foxglove_bridge --ros-args -p address:=127.0.0.1 -p port:=18765
```

In a third terminal, run `ros2 run plotjuggler plotjuggler`. Under **Streaming**, select **Foxglove ROS2 Bridge**, click **Start**, then connect to `ws://127.0.0.1:18765`. Subscribe to **/joint_states**. Drag the two claw position series onto the same plot and move the claw A slider. At 0.70 rad on claw A, claw B reads 0.07 rad.

## Part 3 · Small House and physical properties

First inspect the new robot in RViz:

```bash
ros2 launch mybot_description display_robot.launch.py
```

For Ch02-03, prepare the house once. The script retrieves the pinned AWS revision, repairs two static fixtures and resolves the model texture paths in your copy.

```bash
share=$(ros2 pkg prefix --share mybot_simulation)
python3 "$share/tools/prepare_house.py"
ros2 launch mybot_simulation start_world.launch.py
```

For Ch02-04, follow the [floor-plan exercise](room/README.md). In Ch02-06, run the calculator. For a 0.2 kg cube with sides of 0.10 m, each diagonal inertia is about 0.0003333 kg·m².

```bash
python3 "$(ros2 pkg prefix --share mybot_simulation)/tools/inertia_calculator.py"
```

For Ch02-07, leave Small House running. In another terminal, spawn the model with collision and inertia in its world named default. Use a single instance per run. For Ch02-09 repeat after restarting the world, using `model:=ch02_09.urdf`.

```bash
ros2 launch mybot_simulation spawn_robot.launch.py model:=ch02_06.urdf
```

To inspect the transforms in Ch02-07, stop the separate world first. The combined example opens Small House and RViz, loads the same URDF in both, and publishes the fixed camera transform. The wheel transforms appear once a source publishes their joint angles in Part 4.

```bash
ros2 launch mybot_simulation house_robot.launch.py
```

## Part 4 · Drive, sensors and Xacro

In Ch01-02, launch [drive.urdf](mybot_description/urdf/drive.urdf) with the drive and wheel-state systems.

```bash
ros2 launch mybot_simulation drive_robot.launch.py
```

In a second terminal run `ros2 run teleop_twist_keyboard teleop_twist_keyboard`. Click that terminal, press **i** to drive forward and **k** to stop. Press Ctrl+C in the controller terminal and then in the launch terminal. For Ch01-04, start [sensors.urdf](mybot_description/urdf/sensors.urdf) with both sensor bridges enabled.

```bash
ros2 launch mybot_simulation drive_robot.launch.py model:=sensors.urdf sensors:=true
```

In the RViz window that opens, set **Fixed Frame** to **odom**. Use **Add → By topic** to select **Image** under **/camera/image** and **LaserScan** under **/scan**. Check the 640 × 480 image and a near-forward reading from the 360-beam scan in another terminal.

```bash
ros2 topic echo /camera/image --field width --once
ros2 topic echo /scan --field ranges.[180] --once
```

Start the keyboard controller again, drive briefly toward the wall and stop with **k**. Repeat the same scan command. The distance should decrease. To inspect the calibration in RQt, leave this extra bridge running in its own terminal.

```bash
ros2 run ros_gz_bridge parameter_bridge '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo'
```

In Ch02-02, stop the previous launch and the separate camera bridge. The [Xacro launch file](mybot_simulation/launch/xacro_robot.launch.py) expands [the main file](mybot_description/urdf/mybot.urdf.xacro) and [its Gazebo settings](mybot_description/urdf/mybot.gazebo.xacro) and starts all three sensor bridges. To inspect the result before you launch, run the following commands.

```bash
xacro "$(ros2 pkg prefix --share mybot_description)/urdf/mybot.urdf.xacro" -o /tmp/mybot-expanded.urdf
check_urdf /tmp/mybot-expanded.urdf
ros2 launch mybot_simulation xacro_robot.launch.py
```

If you saved the RViz layout in Ch01-04, open a second terminal and run `rviz2 -d ~/ros2_ws/sensors.rviz --ros-args -p use_sim_time:=true`. Check the camera image and the scan as you drive. Stop the controller, RViz and the launch before continuing.

In Ch02-03 start two smaller box robots instead.

```bash
ros2 launch mybot_simulation box_bot_spawn_two_robots.launch.py
```

Run `ros2 topic list` and locate the two command topics. Before driving, run `ros2 run tf2_ros tf2_echo world robot2/base_link`. The second base should be near (1, 1, 0.06) m. Press **Ctrl+C** to stop the echo.

Start `rviz2 --ros-args -p use_sim_time:=true`. Set **Fixed Frame** to `world` and add **TF**. Add two **RobotModel** displays. Use `/robot1/robot_description` with **TF Prefix** `robot1`, then `/robot2/robot_description` with **TF Prefix** `robot2`.

Start the keyboard controller without a remap. In this world neither robot subscribes to `/cmd_vel`. Check with `ros2 topic info /cmd_vel` in a second terminal, then stop the controller. Run the commands below one at a time. Drive robot1 forward with **i**, stop with **k**, then quit with **Ctrl+C**. Use **j** and **k** to turn and stop robot2. Check the other robot stays still in each test.

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/robot1/cmd_vel
```

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/robot2/cmd_vel
```

## Part 4 · UniversalBot

Inspect the [robots, controllers, mechanisms, properties and sensors](universalbot_description/urdf). Start with `drive:=2wd`, repeat with `drive:=4wd`, then try the mecanum wheels:

```bash
ros2 launch universalbot_description simulation.launch.py drive:=mecanum
```

Run the same keyboard controller as in Ch01-02. For a lateral command hold **Shift** and press **J** for left or **L** for right, then **k** to stop. Watch the wheels and chassis together. Only the mecanum robot should translate sideways.

## Part 4 · Mesh optimization

Use Blender's Limited Dissolve operation on a copy of [base_link.dae](mybot_description/meshes/base_link.dae), preserving material and UV boundaries. The [5-degree reference export](mybot_description/meshes/base_link_limited.dae) is included for comparison.

With Small House running, use the Ch02-07 spawn command with one of the following filenames. Restart the same world for each trial. Keep the camera, rendering settings and robot count the same.

| Model | Chassis visual | Chassis collision |
|---|---|---|
| ch03_03_mesh_collision.urdf | Original mesh | Mesh |
| ch03_03_box_collision.urdf | Original mesh | Two boxes |
| ch03_03_limited_visual.urdf | Limited Dissolve mesh | Two boxes |

Check the triangle count in Blender and the file size in Files. Compare Gazebo's Camera FPS display with the real-time factor. In the course reference, the triangles fell from 176,850 to 151,308, while the exported DAE grew from 14.1 MB to 15.6 MB.
