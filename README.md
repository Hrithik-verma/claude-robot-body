# Give Claude a robot body

Claude drives a humanoid robot (Unitree G1) through a house in [MuJoCo](https://github.com/google-deepmind/mujoco).
It has only two tools: **look** (a camera in the head) and **move** (a walking brain in the legs).
Then it reads its own logs and writes a **skill**, so it drives better the next time.

![Claude looks for the duck](media/duck.gif)

## Quick start

You need Python 3.10 or newer and [Claude Code](https://code.claude.com). No real robot.

```bash
git clone https://github.com/Hrithik-verma/claude-robot-body
cd claude-robot-body
pip install mujoco "mcp[cli]" pillow numpy
claude --tools ""
```

Claude Code finds `.mcp.json` and asks if it may use the `body` server. Say yes. Then give it a mission:

> You are inside a humanoid robot that stands in a house. Your body has two tools: look and move.
> Before every move, say in one short sentence what you see and what you will do.
> Your mission: find the yellow duck and stop right in front of it. It is somewhere in the house.

`--tools ""` switches off all other tools. Without it, Claude could open `house.xml` and read where the duck is.

With the skill: `claude --tools "Skill"`

Watch the robot live: open a second terminal in the same folder and run `python3 watch.py`.

## The files

| File | What it is |
|---|---|
| [`first_scene/`](first_scene) | **Start here.** A floor, a box, a ball: five tiny MuJoCo scenes |
| [`house.xml`](house.xml) | the house: walls, furniture, the gift box, the duck, the ball |
| [`robot.py`](robot.py) | the robot: 29 motors, the camera, and the walking brain |
| [`body.py`](body.py) | the two tools, `look` and `move` |
| [`watch.py`](watch.py) | a window with a follow camera and Claude's eyes |
| [`.mcp.json`](.mcp.json) | tells Claude Code how to start `body.py` |
| [`run.sh`](run.sh) | one mission without typing in Claude Code, everything is saved |
| [`make_logs.py`](make_logs.py) | turns saved runs into text: what Claude asked for, and what the body really did |
| [`write_skill.txt`](write_skill.txt) | the prompt that made the skill |
| [`.claude/skills/drive-robot/`](.claude/skills/drive-robot) | the skill Claude wrote from its logs (one line removed by hand) |

## Save a run and write your own skill

```bash
./run.sh ball_1 "You are inside a humanoid robot ... push the green ball through the door."
python3 make_logs.py runs logs
claude "$(cat write_skill.txt)"
```

## What we measured

| Mission | Runs each | Without the skill | With the skill |
|---|---|---|---|
| Walk to the red gift box | 3 | 3 of 3, 9 to 16 moves | 3 of 3, 4 moves |
| Find the yellow duck | 3 | 3 of 3, 25 to 30 moves | 3 of 3, 16 to 19 moves |
| Push the ball through the door | 10 | 8 of 10, no falls | 8 of 10, 2 falls |

So the skill made the easy missions faster. It did not help with the ball. Your runs will differ, because Claude does not answer the same way every time. The model was Claude Sonnet 5.6.

This is simulation only. The world waits while Claude thinks. We have not run it on a real robot.

## Where the walking brain comes from

It was trained from zero in [Train a robot to walk](https://github.com/Hrithik-verma/train-a-robot-to-walk).

## Thanks to

- [MuJoCo](https://github.com/google-deepmind/mujoco) (Apache-2.0): physics and pictures
- [Unitree](https://github.com/unitreerobotics) G1 model, as packaged in [mjlab](https://github.com/mujocolab/mjlab) (Apache-2.0)
- [SceneSmith example scenes](https://huggingface.co/datasets/nepfaff/scenesmith-example-scenes) (Apache-2.0) by Pfaff, Cohn, Zakharov, Cory and Tedrake: the furniture in `furniture/`. Changes: smaller textures, some pieces scaled. The Apache-2.0 text is in [`licenses/`](licenses)

Code in this repository: [MIT](LICENSE).
