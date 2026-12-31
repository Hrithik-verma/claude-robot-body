"""Write every saved run as a text file: what Claude said, what it asked for, and what the body really did.

  python3 make_logs.py runs logs
"""

import json
import sys
from pathlib import Path

import mujoco
import numpy as np
from robot import Robot, build

runs, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(exist_ok=True)
model = build()
q = Robot(model).q0
ball = model.jnt_qposadr[model.body("ball").jntadr[0]]


def heading(p):
    w, x, y, z = p[q + 3 : q + 7]
    return np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


for run in sorted(runs.iterdir()):
    if not (run / "events.json").exists():
        continue
    poses, events = np.load(run / "poses.npy"), json.loads((run / "events.json").read_text())
    said, lines = [], []
    for line in open(run / "log.jsonl"):
        event = json.loads(line)["ev"]
        for block in event["message"]["content"] if event["type"] == "assistant" else []:
            if block["type"] == "text":
                said.append(block["text"])
            elif block.get("name", "").startswith("mcp__body"):
                said.append(None)
    said = iter(said)
    for e in events:
        if e["tool"] == "start":
            continue
        for text in iter(lambda: next(said, None), None):
            lines.append(f"  I said: {text}")
        if e["tool"] == "look":
            lines.append("look")
            continue
        a, b = poses[e["start"]], poses[e["tick"] - 1]
        h, step = heading(a), b[q : q + 2] - a[q : q + 2]
        forward, left = step @ [np.cos(h), np.sin(h)], step @ [-np.sin(h), np.cos(h)]
        turned = np.degrees((heading(b) - h + np.pi) % (2 * np.pi) - np.pi)
        rolled = np.linalg.norm(b[ball : ball + 2] - a[ball : ball + 2])
        asked = ", ".join(f"{k}={e[k]:.2g}" for k in ("forward", "left", "turn") if e[k])
        lines.append(f"move {asked or 'nothing'} for {e['seconds']:.2g} s -> really: {forward:+.2f} m forward, "
                     f"{left:+.2f} m left, turned {turned:+.0f} degrees" + (f", ball rolled {rolled:.2f} m" if rolled > 0.03 else ""))  # fmt: skip
    for text in said:
        if text:
            lines.append(f"  I said: {text}")
    x = poses[-1][ball]
    lines.append(f"END: the ball is {'in the other room' if x > 3.1 else 'still in the first room'}.")
    (out / f"{run.name}.txt").write_text(f"Mission: {(run / 'prompt.txt').read_text()}\n\n" + "\n".join(lines) + "\n")
    print(run.name, len(events), "calls")
