"""The robot: the G1 body, its 29 motors, and the walking brain from "Train a Robot to Walk"."""

import re
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent

# spring, brake, strongest torque and inertia of every motor
MOTORS = {
    r"(hip_pitch|hip_yaw|waist_yaw)": (40.2, 2.56, 88, 0.0102),
    r"(hip_roll|knee)": (99.1, 6.31, 139, 0.0251),
    r"(ankle|waist_roll|waist_pitch)": (28.5, 1.81, 50, 0.0072),
    r"(shoulder|elbow|wrist_roll)": (14.3, 0.91, 25, 0.0036),
    r"(wrist_pitch|wrist_yaw)": (16.8, 1.07, 5, 0.0042),
}
STANDING = {"hip_pitch": -0.312, "knee": 0.669, "ankle_pitch": -0.363, "shoulder_pitch": 0.2, "elbow": 0.6,
            "left_shoulder_roll": 0.2, "right_shoulder_roll": -0.2}  # fmt: skip


def build(scene=HERE / "house.xml", down=20):
    """Put the robot in the scene, add its motors and a camera in its head."""
    world = mujoco.MjSpec.from_file(str(scene))
    g1 = mujoco.MjSpec.from_file(str(HERE / "robot/g1.xml"))
    for light in g1.lights:  # the house has its own light
        g1.delete(light)
    for joint in g1.joints[1:]:  # joint 0 lets the whole body move freely
        spring, brake, limit, inertia = next(v for k, v in MOTORS.items() if re.search(k, joint.name))
        joint.armature = inertia
        motor = g1.add_actuator(name=joint.name, target=joint.name, trntype=mujoco.mjtTrn.mjTRN_JOINT)
        motor.set_to_position(kp=spring, kv=brake)
        motor.forcerange = [-limit, limit]
    # the eyes: a camera in front of the head, looking `down` degrees down
    a = np.radians(down)
    torso = g1.body("torso_link")
    torso.add_camera(name="eyes", pos=[0.10, 0, 0.42], fovy=70, xyaxes=[0, -1, 0, np.sin(a), 0, np.cos(a)])
    world.attach(g1, prefix="", frame=world.worldbody.add_frame())
    world.option.timestep = 0.005
    world.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    world.option.iterations, world.option.ls_iterations = 10, 20
    model = world.compile()
    for g in range(model.ngeom):  # the same feet as in training
        name = model.geom(g).name
        if "foot" in name:
            model.geom_priority[g], model.geom_condim[g], model.geom_friction[g, 0] = 1, 3, 0.6
        elif "collision" in name:
            model.geom_condim[g] = 1
    return model


class Robot:
    def __init__(self, model):
        self.model, self.data = model, mujoco.MjData(model)
        root = model.joint("floating_base_joint")
        self.q0, self.v0 = root.qposadr[0], root.dofadr[0]
        self.q = slice(self.q0 + 7, self.q0 + 36)  # the 29 joint angles
        self.v = slice(self.v0 + 6, self.v0 + 35)  # and their speeds
        names = [model.actuator(i).name for i in range(29)]
        self.standing = np.array([next((v for k, v in STANDING.items() if k in n), 0.0) for n in names])
        self.scale = 0.25 * model.actuator_forcerange[:, 1] / model.actuator_gainprm[:, 0]
        self.data.qpos[self.q0 + 2], self.data.qpos[self.q] = 0.76, self.standing
        self.last = np.zeros(29)
        b = np.load(HERE / "robot/brain.npz")
        self.mean, self.std = b["mean"], b["std"]
        self.layers = [(b[f"w{i}"], b[f"b{i}"]) for i in range(4)]
        mujoco.mj_forward(model, self.data)

    def think(self, x):
        x = (x - self.mean) / (self.std + 0.01)
        for i, (weights, bias) in enumerate(self.layers):
            x = weights @ x + bias
            if i < 3:
                x = np.where(x > 0, x, np.exp(np.minimum(x, 0)) - 1)
        return x

    def tick(self, forward=0.0, left=0.0, turn=0.0):
        """20 ms: 99 numbers in, 29 joint targets out, 4 physics steps."""
        d = self.data
        mujoco.mj_forward(self.model, d)
        down = d.body("pelvis").xmat.reshape(3, 3).T @ np.array([0, 0, -1.0])
        x = np.concatenate([d.sensor("imu_lin_vel").data, d.sensor("imu_ang_vel").data, down,
                            d.qpos[self.q] - self.standing, d.qvel[self.v], self.last, [forward, left, turn]])  # fmt: skip
        self.last = self.think(x)
        d.ctrl[:] = self.standing + self.scale * self.last
        mujoco.mj_step(self.model, d, 4)

    @property
    def fallen(self):
        upright = self.data.body("torso_link").xmat[8]  # 1 = straight up, 0 = lying down
        return self.data.qpos[self.q0 + 2] < 0.45 or upright < 0.5
