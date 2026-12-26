import numpy as np
from rig import bones, names, transforms
from scipy.spatial.transform import Rotation


def guide(params, points):
    params["curve"] = np.array(points)
    # Khớp nối tiếp theo đường tâm. Lá quay thêm quanh trục dọc để nằm trên nền.
    for i, key in enumerate(["Tail1", "Tail2", "Tail3", "Tail4", "Tail5", "Leaf"]):
        parent, p = bones[key]
        mat = transforms(params)[names.index(parent)]
        target, dest = points[i : i + 2]
        a = (
            bones["Tail" + str(i + 2) if i < 4 else "Leaf"][1] - p
            if i < 5
            else np.array([0, 0.025, -0.27])
        )
        b = np.subtract(dest, target)
        rot = Rotation.align_vectors(b / np.linalg.norm(b), a / np.linalg.norm(a))[0]
        if i == 5:
            rot = rot * Rotation.from_euler("z", 86, degrees=True)
        params[key] = (Rotation.from_matrix(mat[:3, :3].T) * rot).as_euler("xyz", degrees=True)
        params[key + ".move"] = mat[:3, :3].T @ (target - mat[:3, 3]) - p


def both(name, rot):
    if name.endswith(".move"):
        return {name[:-5] + s + ".move": rot for s in "LR"}
    return {name + "L": rot, name + "R": rot}


def orient(params, key, angles):
    parent = bones[key][0]
    rot = transforms(params)[names.index(parent), :3, :3]
    params[key] = (
        Rotation.from_matrix(rot.T) * Rotation.from_euler("xyz", angles, degrees=True)
    ).as_euler("xyz", degrees=True)


calm = {"Head": (1, 0, -11), "EarL": (0, 0, -37), "Dilate": 0.22}
curious = {"Head": (-3, 3, -28), "EarL": (0, 0, -31), "Dilate": 0.9}
hunt = {
    "Head": (15, 0, 0),
    "Sharp": 1,
    "Lower": 0.25,
    "Slit": 1,
    "EarR": (0, 0, 35),
    "EarL": (0, 0, -35),
}
doubt = {
    "Head": (3, -13, -9),
    "Heavy": 1,
    "Lower": 0.19,
    "Look": -1,
    "Sad": 0.7,
    "EarL": (0, 0, -55),
}
grin = {"Head": (1, 0, -11), "Grin": 1, "Smile": 1, "EarL": (0, 0, -30), "Dilate": 0.28}
laugh = {"Head": (-6, 0, -12), "Laugh": 1, "Smile": 1, "HappyEyes": 1, "EarL": (0, 0, -28)}
sad = {
    "Head": (3, 0, -9),
    "Worry": 1,
    "Dilate": 0.61,
    "Sad": 1,
    "EarL": (0, 0, -87),
    "EarR": (0, 0, 87),
}
sulk = {"Head": (9, 26, -9), "Glance": 1, "Look": -0.9, "Sad": 1, "EarR": (0, 0, 51)}
pet = {"Head": (-18, 0, -12), "HappyEyes": 1, "EarL": (0, 0, -60), "EarR": (0, 0, 55)}
faces = [calm, curious, hunt, doubt, grin, laugh, sad, sulk, pet]


sit = dict(
    Pelvis=(-22, 0, 0),
    Head=(21, 12, -26),
    EarL=(0, 0, -34),
    Dilate=0.31,
    Fold=0.155,
    **both("Arm", (22, 0, 0)),
    **both("Thigh", (-27, 0, 0)),
    **both("Foot", (49, 0, 0)),
    **both("Foot.move", (0, 0.004, 0.029)),
    **both("Thigh.move", (0, -0.025, 0.054)),
    **{
        "ArmL.move": (-0.04, -0.063, 0.003),
        "ArmR.move": (0.04, -0.063, 0.003),
        "Chest.move": (0, 0, -0.05),
        "Spine.move": (0, -0.092, 0),
    },
)
walk = dict(
    Fold=1,
    Head=(10, 16, -14),
    ArmR=(-26, 0, 0),
    ElbowR=(40, 0, 0),
    HandR=(-21, 0, -14),
    EarL=(0, 0, -34),
    **{
        "Head.move": (0, -0.039, 0.048),
        "Neck.move": (0, -0.027, 0.02),
        "ElbowR.move": (0, 0.044, 0.006),
    },
)
guide(
    sit,
    [
        (0, 0.22, -0.36),
        (0.15, 0.16, -0.405),
        (0.31, 0.116, -0.36),
        (0.42, 0.094, -0.222),
        (0.45, 0.086, -0.04),
        (0.455, 0.078, 0.255),
        (0.107, 0.043, 0.63),
    ],
)
guide(
    walk,
    [
        (0, 0.25, -0.37),
        (0.13, 0.18, -0.46),
        (0.283, 0.12, -0.465),
        (0.411, 0.09, -0.362),
        (0.48, 0.066, -0.19),
        (0.54, 0.065, 0.163),
        (0.287, 0.031, 0.46),
    ],
)

open_wings = {
    **walk,
    "Fold": 0,
    "Spread": 1,
    "ArmR": (0, 0, 0),
    "ElbowR": (0, 0, 0),
    "HandR": (0, 0, 0),
    "ElbowR.move": (0, 0, 0),
    "Head": (8, 14, -16),
    "Head.move": (0, -0.075, 0.024),
    "Dilate": 0.34,
}
crouch = {
    "Fold": 1,
    "Spine": (14, 0, 0),
    "Neck": (29, 0, 0),
    "Head": (-39, 9, -1),
    "Neck.move": (0, -0.155, 0.045),
    "Head.move": (0, -0.136, 0.107),
    **both("Arm", (-69, 0, 0)),
    **both("Elbow", (22, 0, 0)),
    **both("Hand", (33, 0, 0)),
    "ArmL.move": (0.16, -0.06, 0.036),
    "ArmR.move": (-0.16, -0.06, 0.036),
    "EarR": (0, 0, 38),
    "EarL": (0, 0, -38),
    "Slit": 1,
}
sleep = {
    **crouch,
    "Head": (-41, -9, -13),
    "Neck.move": (0, -0.087, 0),
    "Head.move": (-0.084, -0.15, 0.046),
    "Slit": 0,
    "Upper": 1,
    "Lower": 1,
    "EarL": (0, 0, -72),
    "EarR": (0, 0, 78),
    "ArmL.move": (-0.013, -0.064, -0.027),
    "ArmR.move": (0.013, -0.064, -0.027),
}
hug = {
    **sit,
    "Pelvis": (-76, 0, 0),
    "Fold": 1,
    "Neck": (0, 19, 0),
    "Head.move": (0.012, -0.045, 0.139),
    "WingL": (0, 0, -6),
    "ArmL": (14, 0, 2),
    "ArmR": (40, 0, -9),
    "EarL": (0, 0, -38),
    "ArmL.move": (-0.04, -0.146, 0.045),
    "ArmR.move": (0.169, -0.153, -0.052),
    "Dilate": 0.5,
    **both("Thigh.move", (0, 0, 0)),
    **both("Foot.move", (0, 0.024, 0)),
}
orient(hug, "Head", (0, 67, -27))
guide(
    sleep,
    [
        (0, 0.24, -0.37),
        (0.21, 0.164, -0.408),
        (0.374, 0.128, -0.18),
        (0.421, 0.112, 0.204),
        (0.338, 0.083, 0.486),
        (0.142, 0.065, 0.585),
        (0.18, 0.286, 0.59),
    ],
)
guide(
    crouch,
    [
        (0, 0.245, -0.37),
        (0.13, 0.172, -0.426),
        (0.253, 0.128, -0.421),
        (0.415, 0.1, -0.292),
        (0.498, 0.077, -0.12),
        (0.526, 0.06, 0.066),
        (0.373, 0.045, 0.36),
    ],
)
guide(
    hug,
    [
        (0, 0.17, -0.27),
        (0.02, 0.055, -0.294),
        (0.04, -0.082, -0.28),
        (0.047, -0.182, -0.19),
        (0.06, -0.209, -0.078),
        (0.04, -0.221, 0.033),
        (0.031, -0.247, 0.29),
    ],
)
for p in [sleep, crouch]:
    p.update(**both("Wing.move", (0, -0.039, -0.003)))
    orient(p, "WingL", (1, 0, -8))
    orient(p, "WingR", (1, 0, 8))

poses = [sit, open_wings, walk, crouch, sleep, hug]
views = [(14, 12), (20, 9), (52, 11), (15, 6), (16, 9), (83, 5)]

for p in faces:
    p.update(Fold=1, **both("Wing.move", (0, -0.128, -0.097)))
sulk.update(Neck=(0, -27, 0), Head=(5, -20, -11), Look=-0.16, WingL=(0, 0, -34))
