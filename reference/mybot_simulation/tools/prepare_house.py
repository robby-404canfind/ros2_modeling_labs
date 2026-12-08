"""Install the course revision of AWS Small House for Gazebo Jetty."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree as ET

REVISION = "ff9631ca6d1db9c1ba656498151464b5ab74aafe"
REPOSITORY = "https://github.com/aws-robotics/aws-robomaker-small-house-world.git"


def adapt(source, output):
    models = output / "models"
    shutil.copytree(source / "models", models)
    shutil.copy2(source / "LICENSE", output / "LICENSE")
    world = source / "worlds/small_house.world"
    shutil.copy2(world, output / "small_house.sdf")
    scene = ET.parse(world)
    for item in ("ShoeRack_01", "Dumbbell_01"):
        name = "aws_robomaker_residential_" + item
        wrappers = [m for m in scene.findall(".//world/model") if m.findtext("include/uri") == "model://" + name]
        if not wrappers or any(m.findtext("static") not in ("1", "true") for m in wrappers):
            raise ValueError(f"Expected a static fixture for {name}")
        path = models / name / "model.sdf"
        tree = ET.parse(path)
        for link in tree.findall(".//link"):
            inertia = link.find("inertial")
            if inertia is not None:
                link.remove(inertia)
        tree.write(path, encoding="utf-8", xml_declaration=True)
    for mesh in models.glob("*/meshes/*"):
        if mesh.suffix.lower() != ".dae":
            continue
        text = mesh.read_text()
        sources = set(re.findall(r"\.\./\.\./\.\./\.\./photos/([^<]+)", text))
        for name in sources:
            if Path(name).name != name:
                raise ValueError(f"Unexpected photo name in {mesh}")
            textures = mesh.parent.parent / "materials/textures"
            textures.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / "photos" / name, textures / name)
            text = text.replace("../../../../photos/" + name, "../materials/textures/" + name)
        if sources:
            mesh.write_text(text)
    (output / "revision.txt").write_text(REVISION + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=Path.home() / ".local/share/ros2_modeling_labs/house")
    dest = parser.parse_args().dest.expanduser().resolve()
    if dest.exists():
        marker = dest / "revision.txt"
        if marker.is_file() and marker.read_text().strip() == REVISION and (dest / "small_house.sdf").is_file():
            print(dest)
            return
        parser.error(f"Choose an empty destination. Existing files in {dest} were preserved.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
        base = Path(folder)
        source, out = base / "upstream", base / "house"
        subprocess.run(["git", "clone", "--filter=blob:none", "--no-checkout", REPOSITORY, str(source)], check=True)
        subprocess.run(["git", "-C", str(source), "checkout", "--detach", REVISION], check=True)
        out.mkdir()
        adapt(source, out)
        out.rename(dest)
    print(dest)


if __name__ == "__main__":
    main()
