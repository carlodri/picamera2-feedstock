import json
import os
import subprocess
import sys

from picamera2 import Picamera2

cameras = Picamera2.global_camera_info()
print(f"Found {len(cameras)} camera(s): {cameras}")

# libcamera's data files must be found in the environment, not only in /usr.
# The Raspberry Pi files are not part of the linux-64 libcamera build, so use
# stand-ins (without a Pi ISP, picamera2 falls back to the vc4 directories).
data = os.path.join(sys.prefix, "share", "libcamera")

tuning_dir = os.path.join(data, "ipa", "rpi", "vc4")
os.makedirs(tuning_dir, exist_ok=True)
with open(os.path.join(tuning_dir, "conda_test.json"), "w") as f:
    json.dump({"version": 2.0}, f)
assert Picamera2.load_tuning_file("conda_test.json") == {"version": 2.0}

config = os.path.join(data, "pipeline", "rpi", "vc4", "rpi_apps.yaml")
os.makedirs(os.path.dirname(config), exist_ok=True)
if not os.path.exists(config):
    with open(config, "w") as f:
        f.write("{}\n")
# The variable is set when picamera2 is imported, so check in a new process.
env = {k: v for k, v in os.environ.items() if k != "LIBCAMERA_RPI_CONFIG_FILE"}
found = subprocess.run(
    [sys.executable, "-c", "import os, picamera2; print(os.environ.get('LIBCAMERA_RPI_CONFIG_FILE'))"],
    env=env, capture_output=True, text=True, check=True,
).stdout.strip()
assert found == config, f"expected {config}, got {found}"
