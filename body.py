"""Claude's body: two tools, `look` and `move`. Claude Code starts this file by itself (see .mcp.json)."""

import io
import json
import os
import sys
import time
from pathlib import Path

if sys.platform == "linux":
    os.environ.setdefault("MUJOCO_GL", "egl")  # draw pictures without a window

import mujoco
import numpy as np
from mcp.server.fastmcp import FastMCP, Image
from PIL import Image as Picture
from robot import HERE, Robot, build

model = build()
robot = Robot(model)
camera = mujoco.Renderer(model, 480, 640)
body = FastMCP("body")
LOG = Path(os.environ.get("ROBOT_LOG", HERE / "last_run"))  # everything is saved here, watch.py reads it
LOG.mkdir(parents=True, exist_ok=True)
poses, events = [], []


def step(**command):
    robot.tick(**command)
    poses.append(robot.data.qpos.copy())


def save(tool, **info):
    events.append(dict(tool=tool, wall=time.time(), tick=len(poses), **info))
    np.save(LOG / "new.npy", np.array(poses, dtype=np.float32))
    os.replace(LOG / "new.npy", LOG / "poses.npy")
    (LOG / "events.json").write_text(json.dumps(events, indent=1))


@body.tool()
def look() -> Image:
    """See through the camera in your head. It points forward and a little down."""
    camera.update_scene(robot.data, camera="eyes")
    file = io.BytesIO()
    Picture.fromarray(camera.render()).save(file, format="PNG")
    (LOG / f"look_{len(events):03d}.png").write_bytes(file.getvalue())
    save("look")
    return Image(data=file.getvalue(), format="png")


@body.tool()
def move(forward: float = 0, left: float = 0, turn: float = 0, seconds: float = 1) -> str:
    """Move your legs, then stop and stand.

    forward: speed in m/s, -0.4 to 0.8 (minus = backwards)
    left: sideways speed in m/s, -0.4 to 0.4 (minus = right)
    turn: turning speed in rad/s, -0.8 to 0.8 (plus = turn left)
    seconds: how long, up to 6
    """
    forward, left = np.clip(forward, -0.4, 0.8), np.clip(left, -0.4, 0.4)
    turn, seconds = np.clip(turn, -0.8, 0.8), np.clip(seconds, 0, 6)
    start = len(poses)
    for _ in range(int(seconds * 50)):  # the brain thinks 50 times a second
        step(forward=forward, left=left, turn=turn)
        if robot.fallen:
            break
    for _ in range(50):  # one second to come to rest
        step()
    save("move", start=start, forward=float(forward), left=float(left), turn=float(turn), seconds=float(seconds),
         fallen=bool(robot.fallen))  # fmt: skip
    return "You fell over." if robot.fallen else "Done. You are standing."


if __name__ == "__main__":
    for _ in range(50):
        step()
    save("start")
    body.run()
