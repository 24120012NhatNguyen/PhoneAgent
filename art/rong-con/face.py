"""Mí trượt trên nhãn cầu, đồng tử và khóe môi cùng biến dạng với da."""

import numpy as np
from rig import Part, head_weights, smooth
from source import white


def grid(name, points, targets, colors, reverse=False):
    rows, cols = points.shape[:2]
    f = []
    for j in range(rows - 1):
        for i in range(cols - 1):
            a = j * cols + i
            f.extend([(a, a + 1, a + cols), (a + 1, a + 1 + cols, a + cols)])
    v = points.reshape(-1, 3)
    part = Part(
        name,
        v,
        np.array(f)[:, :: (-1 if reverse else 1)],
        np.zeros((len(v), 2)),
        head_weights(v),
        {k: a.reshape(-1, 3) - v for k, a in targets.items()},
    )
    part.color = dict(zip(["white", "black"], colors))
    return part


def features(x, y):
    return np.stack([x * 0 + 1, x, y, x * y, x * x, y * y], -1)


def eyes(part, side):
    s = side * 2 - 1
    p, _, _, _ = white.mesh(side)
    x, y, z = p.T
    fit = np.linalg.lstsq(features(s * x - 0.15, y - 0.685), z, rcond=None)[0]

    def dome(x, y):
        return features(x - 0.15, y - 0.685) @ fit

    # Giữ viền cố định khi co giãn con ngươi.
    x, y, z = part.v.T
    dist = s * x - 0.128
    falloff = smooth(0.072, 0.032, np.hypot(dist, (y - 0.685) * 0.83))
    for key, dx, dy in [
        ("Slit", -0.74 * dist, 0),
        ("Dilate", 0.39 * dist, (y - 0.685) * 0.21),
        ("Look", np.full(len(x), s * 0.024), 0),
    ]:
        a = x * s + dx * falloff
        b = y + dy * falloff
        part.morph[key] = np.column_stack([s * a, b, z + dome(a, b) - dome(x * s, y)]) - part.v
    t, r = np.meshgrid(np.linspace(-1, 1, 31), np.linspace(0, 1, 10))
    x = 0.148 + 0.076 * t - 0.003 * t**9
    bound = np.sqrt(np.maximum(0, 1 - t * t))
    for upper in [True, False]:
        sign = 1 if upper else -1
        key = "Upper" if upper else "Lower"
        edge = 0.685 + sign * (0.071 if upper else 0.065) * bound + 0.005 * t

        def surface(close=0, tilt=0, smile=0, sign=sign, upper=upper, edge=edge):
            opening = (1 - close) * sign * (0.061 if upper else 0.055)
            line = (
                0.685
                + 0.005 * t
                + bound * (opening + tilt * 0.044 * t + smile * 0.027 * (1 - 1.66 * t * t))
            )
            y = edge + (line - edge) * r
            z = dome(x, y) + 0.010 - 0.016 * (1 - r) ** 4 - 0.003 * r**12
            z -= 0.032 * t**8
            z += close * 0.004 * np.sin(np.pi * r) - smile * 0.013 * bound**2
            return np.stack([s * x, y, z], -1)

        curves = {key: surface(1), "HappyEyes": surface(1, 0, 1)}
        if upper:
            curves.update(
                Sharp=surface(0.83, 1),
                Heavy=surface(0.86),
                Worry=surface(0.47, -0.82),
                Glance=surface(0.85, 0.35),
            )
        yield grid(
            key + str(side),
            surface(),
            curves,
            [(0.805, 0.739, 0.7), (0.105, 0.109, 0.138)],
            s * sign > 0,
        )
        if upper:

            def rim(a):
                b = a[-2:].copy()
                b[0] = b[1]
                b[0, :, 1] -= 0.0045 * np.maximum(0.05, bound[0])
                b[:, :, 2] += 0.0008
                return b

            yield grid(
                "Lash" + str(side),
                rim(surface()),
                {k: rim(a) for k, a in curves.items()},
                [(0.22, 0.137, 0.11), (0.025, 0.021, 0.03)],
                s < 0,
            )
    part.morph["Upper"] = np.tile([0, 0, -0.017], (len(part.v), 1))
    part.morph["HappyEyes"] = np.tile([0, 0, -0.065], (len(part.v), 1))


def mouth(body):
    # Đường khe miệng đo từ vùng tối trên da gốc.
    x, y, z = body.v.T
    active = smooth(0.293, 0.377, z) * smooth(0.47, 0.564, y) * smooth(0.658, 0.575, y)
    lift = (0.025 * smooth(0.045, 0.19, abs(x)) - 0.003) * active
    body.morph["Smile"] = np.column_stack([x * 0, lift, x * 0])
    body.morph["Sad"] = np.column_stack(
        [x * 0, -1.04 * lift + 0.009 * active * np.exp(-((x / 0.07) ** 2)), x * 0]
    )
    chin = smooth(0.565, 0.529, y) * smooth(0.46, 0.495, y) * smooth(0.26, 0.402, z)
    body.morph["Laugh"] = np.column_stack([x * 0, -0.043 * chin, 0.009 * chin])
    body.morph["Grin"] = body.morph["Laugh"] * 0.4
    t, r = np.meshgrid(np.linspace(-1, 1, 39), np.linspace(0, 1, 9))
    x = t * 0.174
    y0 = 0.568 + 0.009 * t * t + 0.003 * t**4
    height = np.maximum(0.001, 1 - t * t) ** 0.8

    def shape(amount, low, high):
        y = y0 + 0.025 * smooth(0.045, 0.19, abs(x)) - 0.003
        y += amount * height * (0.019 - 0.097 * (low + (high - low) * r))
        z = 0.454 - 1.33 * x * x - 8 * x**4 - 0.109 * np.maximum(0, 0.562 - y) + 0.005 * height
        return np.stack([x, y, z], -1)

    for name, lo, hi, colors in [
        ("Mouth", 0, 1, [(0.15, 0.047, 0.051)] * 2),
        ("Gum", 0.65, 0.94, [(0.59, 0.269, 0.275)] * 2),
        ("Tongue", 0.53, 0.89, [(0.75, 0.379, 0.393)] * 2),
    ]:

        def layer(amount, lo=lo, hi=hi, name=name):
            v = shape(amount, lo, hi)
            if name == "Gum":
                v[:, :, 2] += 0.001 + 0.003 * np.sin(np.pi * r) * height
            if name == "Tongue":
                v[:, :, 2] += 0.002 + 0.009 * np.sin(np.pi * r) * height - 0.003 * t * t
                v[:, :, 1] += amount * 0.006 * (1 - r) * np.cos(2 * np.pi * t)
            return v

        rest = layer(0)
        rest[:, :, 2] -= 0.03
        rest[:, :, 1] += 0.001 * r
        yield grid(name, rest, {"Grin": layer(0.54), "Laugh": layer(1)}, colors, True)

    # Mầm răng thấp hơn môi, chỉ lộ khi kéo lợi.
    u, v = np.meshgrid(np.linspace(-1, 1, 8), np.linspace(0, 1, 5))
    for i, cx in enumerate([-0.116, -0.089, -0.054, 0.054, 0.089, 0.116]):
        x = cx + 0.01 * u * (0.84 + 0.16 * v)
        h = (1 - (x / 0.174) ** 2) ** 0.8
        y = (
            0.565
            + 0.009 * (x / 0.174) ** 2
            + 0.003 * (x / 0.174) ** 4
            + 0.025 * smooth(0.045, 0.19, abs(x))
        )
        y -= h * (0.012 + 0.009 * v - 0.008 * np.sqrt(1.001 - u * u) * (1 - v))
        z = 0.47 - 1.33 * x * x - 8 * x**4 + 0.002 * (1 - u * u) - 0.003 * v
        tip = np.stack([x, y, z], -1)
        yield grid(
            "Bud" + str(i), tip - [0, 0, 0.045], {"Grin": tip}, [(0.92, 0.833, 0.76)] * 2, True
        )


def details(body, parts):
    return [body, *parts, *(p for i, e in enumerate(parts) for p in eyes(e, i)), *mouth(body)]
