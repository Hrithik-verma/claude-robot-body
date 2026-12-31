"""Watch the robot live. Start this in a second terminal: python3 watch.py"""

import os
import sys
import tkinter as tk

if sys.platform == "linux":
    os.environ.setdefault("MUJOCO_GL", "egl")

import mujoco
import numpy as np
from PIL import Image, ImageTk
from robot import HERE, Robot, build

FILE = HERE / "last_run" / "poses.npy"
model = build()
robot = Robot(model)
big, small = mujoco.Renderer(model, 540, 960), mujoco.Renderer(model, 180, 240)
hide_boxes = mujoco.MjvOption()
hide_boxes.geomgroup[3] = 0
camera = mujoco.MjvCamera()
camera.distance, camera.elevation = 3.7, -38

window = tk.Tk()
window.title("Claude's robot")
label = tk.Label(window, bd=0)
label.pack()
state = dict(i=0, look=np.zeros(2), turn=0.0)


def show():
    window.after(33, show)
    if not FILE.exists():
        return
    poses = np.load(FILE)
    if state["i"] >= len(poses):  # a new run has started
        state["i"] = 0
    state["i"] = min(state["i"] + 2, len(poses) - 1)  # 50 poses per second
    pose = robot.data.qpos[:] = poses[state["i"]]
    mujoco.mj_forward(model, robot.data)
    x, y, _, w, _, _, z = pose[robot.q0 : robot.q0 + 7]
    state["look"] += 0.07 * (np.array([x, y]) - state["look"])
    behind = np.degrees(2 * np.arctan2(z, w)) - 28
    state["turn"] += 0.03 * ((behind - state["turn"] + 180) % 360 - 180)
    camera.lookat[:], camera.azimuth = [*state["look"], 0.65], state["turn"]
    big.update_scene(robot.data, camera, hide_boxes)
    small.update_scene(robot.data, "eyes")
    picture = Image.fromarray(big.render())
    picture.paste(Image.fromarray(small.render()), (710, 10))
    label.image = ImageTk.PhotoImage(picture)
    label.configure(image=label.image)


show()
window.mainloop()
