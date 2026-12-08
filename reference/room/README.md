# Part 3 Ch02-04 · Draw a two-room world

Download the [starter files](../../starter/part3/room-starter.zip) and extract them together in Files. Install the Lyrical versions of the editor and exporter:

```bash
sudo apt install ros-lyrical-rmf-traffic-editor ros-lyrical-rmf-building-map-tools
traffic-editor
```

In Traffic Editor choose **File → Open** and select room.building.yaml. The outside walls and floor are ready. Use the wall tool to draw the two interior sections, leaving the 1.20 m doorway open. Use the model tool to select the OpenRobotics Chair and place one chair. Save the layout. The [completed layout](room.building.yaml) uses the same floor plan.

In Files, right-click inside the folder containing your saved room.building.yaml and choose **Open in Terminal**. Export it:

```bash
ros2 run rmf_building_map_tools building_map_generator gazebo room.building.yaml room.sdf models
python3 ~/modeling_reference_ws/src/ros2_modeling_labs/reference/room/prepare_world.py .
export GZ_SIM_RESOURCE_PATH="$PWD/models:${GZ_SIM_RESOURCE_PATH:-}"
gz sim -r classroom.sdf
```

The exported room contains the walls and furniture from your drawing. The last script selects a versioned Fuel chair and adds a window section built from four collision boxes. Gazebo downloads the chair on first use.
