"""Keep the exported room and furniture, using Jetty systems for a standalone class scene."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as E
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path, help="Folder containing the exported room.sdf")
root = parser.parse_args().directory
doc=E.parse(root/"room.sdf");w=doc.find("world");w.set("name","course_room")
for p in list(w.findall("plugin")):
    if p.get("filename") in ("libdoor.so","liblift.so","libregister_component.so"):w.remove(p)
gui=w.find("gui")
if gui is not None:w.remove(gui)
for inc in w.findall("include"):
    if inc.findtext("uri")=="model://Chair":
        inc.find("uri").text="https://fuel.gazebosim.org/1.0/OpenRobotics/models/Chair/3"
        inc.find("name").text="classroom_chair"
# A separate section illustrates a real window opening in the stand-alone SDF.
model=E.SubElement(w,"model",name="window_section")
E.SubElement(model,"static").text="true"
E.SubElement(model,"pose").text="5.45 -2.70 0 0 0 0"
link=E.SubElement(model,"link",name="wall")
for name,y,z,width,height in [("sill",0,.40,1.60,.80),("lintel",0,1.75,1.60,.30),
                              ("left_jamb",-.66,1.20,.28,.80),("right_jamb",.66,1.20,.28,.80)]:
    for kind in ("collision","visual"):
        item=E.SubElement(link,kind,name=name)
        E.SubElement(item,"pose").text=f"0 {y} {z} 0 0 0"
        E.SubElement(E.SubElement(E.SubElement(item,"geometry"),"box"),"size").text=f"0.14 {width} {height}"
        if kind=="visual":
            mat=E.SubElement(item,"material");E.SubElement(mat,"ambient").text=".78 .82 .80 1";E.SubElement(mat,"diffuse").text=".78 .82 .80 1"
doc.write(root/"classroom.sdf",encoding="utf-8",xml_declaration=True)
