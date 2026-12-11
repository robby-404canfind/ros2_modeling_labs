# ROS 2 robot modeling labs

Student files for Parts 2–4 on Ubuntu 26.04, ROS 2 Lyrical and Gazebo Jetty. If you are following the lessons in order, start with the download for your current chapter. You will create the ROS packages yourself.

![The two-room world exported from the student floor plan.](images/two-room-world.png)

## Starter downloads

| When you reach | Download | What to do in Files |
|---|---|---|
| Part 2 Ch02-07 · Meshes | [URDF robot meshes and texture](https://raw.githubusercontent.com/robby-404canfind/ros2_modeling_labs/v1.0.0/starter/part2/urdf_meshes.zip) | Extract the ZIP. Open the extracted meshes folder. Copy the five DAE files and the PNG into the meshes folder of your urdfbot_description package. |
| Part 3 Ch01-02 · Gazebo controls | [Two tabletops](starter/part3/tabletop-check.sdf) | On the GitHub file page, click **Download raw file**. Save it in Downloads and run `gz sim ~/Downloads/tabletop-check.sdf`. Compare the two orange boxes when you press Play. |
| Part 3 Ch02-02 · Simulation package | [Four-wheel robot meshes](https://raw.githubusercontent.com/robby-404canfind/ros2_modeling_labs/v1.0.0/starter/part3/meshes.zip) | Extract the ZIP. Copy its meshes folder into mybot_description. |
| Part 3 Ch02-04 · Build a world | [Floor plan and starting layout](https://raw.githubusercontent.com/robby-404canfind/ros2_modeling_labs/v1.0.0/starter/part3/room-starter.zip) | Extract the floor plan, layout and conversion script into the same folder. Open room.building.yaml with Traffic Editor. |

## Chapter references

| Lesson | Compare your work with |
|---|---|
| Part 2 Ch01-03 · Static TF | [Table frame and expected translation](reference/README.md#part-2--frames-and-urdf) |
| Part 2 Ch02-03 to Ch02-09 · URDF | [Chapter and variant files](reference/urdfbot_description/urdf). The filename follows the chapter number. The final PlotJuggler example sets the second claw to one tenth of the first claw's angle. |
| Part 3 Ch01-02 · Gazebo controls | Start with `gz sim -r empty.sdf`. Add a box, pause the world, and drag the translation arrow or the rotation ring. |
| Part 3 Ch02-02 and Ch02-03 · Package and indoor world | [Four-wheel robot](reference/mybot_description) · [Small House setup and launch](reference/README.md#part-3--small-house-and-physical-properties) |
| Part 3 Ch02-04 · Build a world | [Finished layout and Jetty export](reference/room) |
| Part 3 Ch02-06, Ch02-07 and Ch02-09 · Collision and inertia | [Inertia calculator](reference/mybot_simulation/tools/inertia_calculator.py) · [URDF revisions](reference/mybot_description/urdf) · [Spawn launch file](reference/mybot_simulation/launch/spawn_robot.launch.py) |
| Part 4 Ch01-02 and Ch01-04 · Control and sensors | [Drive model](reference/mybot_description/urdf/drive.urdf) · [Sensor model](reference/mybot_description/urdf/sensors.urdf) · [Run the two stages](reference/README.md#part-4--drive-sensors-and-xacro) |
| Part 4 Ch02-02 and Ch02-03 · Xacro and multiple robots | [Single robot and box robot Xacro](reference/mybot_description/urdf) · [Two-robot launch file](reference/mybot_simulation/launch/box_bot_spawn_two_robots.launch.py) |
| Part 4 Ch03-01 and Ch03-02 · Modular drivetrains | [UniversalBot package and Xacro layout](reference/universalbot_description) · [Drive the three variants](reference/README.md#part-4--universalbot) |
| Part 4 Ch03-03 · Model optimization | [Compare collision shapes and the simplified visual mesh](reference/README.md#part-4--mesh-optimization) · [Optional FPS display for overlapping labels](starter/part4/ReadableFps) |

[Run the completed packages in a separate workspace](reference/README.md) · [Asset credits](ATTRIBUTION.md)
