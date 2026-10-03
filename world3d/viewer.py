"""Watch a rat live in World v2: a GIF + stills. Privileged views are for humans only (the rat never sees them).

    python -m world3d.viewer --steps 600 --every 2      # → results/world3d/viewer/<stamp>/

Panels per frame:
  left   chase camera behind and above the rat (third person)
  right  bird's-eye view of the whole maze  |  the rat's OWN eye (32×16 pixels, nearest-neighbour upscaled)
  bottom what its 32 eye-rays report (colour = type, height = nearness), energy, pain, touch, action, faints
The demo starts the rat hungry (energy 0.25, logged as a `feed` intervention) so a faint fits in a short clip,
as experiments/random_life.py does for v1.
"""
from __future__ import annotations

import argparse
import json
import math

import mujoco
import numpy as np
from PIL import Image, ImageDraw

from baselines.random_agent import RandomAgent
from common.runlog import new_run, write_json
from world.config import ACTIONS, N_TYPES

from .adapter import make_brain
from .config import World3DConfig
from .env import World3D

TYPE_RGB = [(204, 204, 204), (90, 90, 90), (209, 73, 91), (46, 134, 171), (237, 174, 73), (123, 94, 167),
            (58, 157, 74), (228, 87, 46)]
W_FRAME, H_FRAME = 760, 420


def _chase_cam(world: World3D, az: float) -> mujoco.MjvCamera:
    cs = world.cfg.body.cell_size
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE.value
    h = world.heading
    cam.lookat[:] = ((world.x + 0.6 * math.cos(h)) * cs, -(world.y + 0.6 * math.sin(h)) * cs, 0.02)
    cam.distance = 1.0
    cam.elevation = -42.0
    cam.azimuth = az
    return cam


def _overview_cam(world: World3D) -> mujoco.MjvCamera:
    cs = world.cfg.body.cell_size
    H, W = world.grid.shape
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE.value
    cam.lookat[:] = (W / 2 * cs, -H / 2 * cs, 0.0)
    cam.distance = 1.15 * max(H, W) * cs
    cam.elevation = -88.0
    cam.azimuth = 90.0
    return cam


def frame(world: World3D, obs: np.ndarray, action: int, az: float, energy_hist: list[float]) -> Image.Image:
    L = world.obs_layout
    s = world.cfg.senses
    img = Image.new("RGB", (W_FRAME, H_FRAME), (24, 24, 28))
    img.paste(Image.fromarray(world.render_view(_chase_cam(world, az), 440, 340)), (0, 0))
    img.paste(Image.fromarray(world.render_view(_overview_cam(world), 320, 180)), (440, 0))
    eye = world.camera_image()
    k = 10
    img.paste(Image.fromarray(np.kron(eye, np.ones((k, k, 1), np.uint8))), (440, 180))   # 320×160
    d = ImageDraw.Draw(img)
    d.text((446, 184), "its own eye (32x16 px)", fill=(255, 255, 255))
    d.text((446, 4), "world from above (privileged)", fill=(20, 20, 20))
    d.text((6, 4), f"t={world.t}   faints={world.stats['faints']}   ate={world.stats['food_eaten']}   "
                   f"bumps={world.stats['bumps']}", fill=(15, 15, 15))
    # bottom strip: the 32 rays as the rat gets them
    y0 = 342
    dist = obs[L.ray_dist]
    types = obs[L.ray_type].reshape(-1, N_TYPES).argmax(1)
    bw = 300 / s.n_rays
    for i in range(s.n_rays):
        hgt = int(70 * (1 - dist[i]))
        d.rectangle([6 + i * bw, y0 + 76 - hgt, 6 + (i + 1) * bw - 1, y0 + 76], fill=TYPE_RGB[types[i]])
    d.text((6, y0 + 2), "its 32 eye-rays, left->right (tall = near)", fill=(220, 220, 220))
    e = float(obs[L.energy])
    d.text((320, y0 + 2), f"energy {e:.2f}", fill=(220, 220, 220))
    d.rectangle([320, y0 + 18, 320 + 200, y0 + 30], outline=(120, 120, 120))
    d.rectangle([320, y0 + 18, 320 + int(200 * e), y0 + 30], fill=(80, 200, 120) if e > 0.3 else (230, 80, 60))
    pts = [(320 + 200 * i / max(len(energy_hist) - 1, 1), y0 + 76 - 40 * v) for i, v in enumerate(energy_hist[-200:])]
    if len(pts) > 1:
        d.line(pts, fill=(120, 200, 140), width=1)
    pain = float(obs[L.pain])
    touch = float(obs[L.touch])
    d.text((540, y0 + 2), f"action  {ACTIONS[action]}", fill=(220, 220, 220))
    d.text((540, y0 + 18), f"pain    {pain:.2f}", fill=(255, 120, 100) if pain > 0 else (220, 220, 220))
    d.text((540, y0 + 34), f"touch   {touch:.0f}", fill=(255, 220, 120) if touch else (220, 220, 220))
    d.text((540, y0 + 50), f"smell   {float(obs[L.smell]):.2f}", fill=(220, 220, 220))
    if hasattr(L, "whiskers"):
        wsk = obs[L.whiskers]
        d.text((660, y0 + 2), "whiskers", fill=(220, 220, 220))
        for j, v in enumerate(wsk):
            d.rectangle([660 + j * 14, y0 + 50 - int(30 * v), 660 + j * 14 + 10, y0 + 50], fill=(230, 210, 160))
    return img


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=600)
    ap.add_argument("--every", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--brain", default="random", choices=("random", "graph_mind", "brain_v1"))
    ap.add_argument("--start-energy", type=float, default=0.25)
    args = ap.parse_args()
    cfg = World3DConfig()
    world = World3D(cfg, seed=args.seed)
    agent = RandomAgent(args.seed) if args.brain == "random" else make_brain(args.brain, world, args.seed)
    world.feed(args.start_energy - world.energy)
    run = new_run("world3d/viewer", {"world": cfg, "args": vars(args)})
    frames: list[Image.Image] = []
    stills: dict[str, Image.Image] = {}
    obs = world.observe()
    hist: list[float] = []
    az = math.degrees(-world.heading)
    for t in range(args.steps):
        a = agent.act(obs)
        obs, info = world.step(a)
        hist.append(float(world.energy))
        target = math.degrees(-world.heading)
        az += ((target - az + 180) % 360 - 180) * 0.35            # smooth chase camera
        if info["fainted"]:
            az = target
        if t % args.every == 0 or info["fainted"]:
            f = frame(world, obs, a, az, hist)
            frames.append(f.convert("P", palette=Image.ADAPTIVE, colors=128))
            if t == 0:
                stills["first"] = f
            if info["fainted"] and "faint" not in stills:
                stills["faint"] = f
            if info["ate"] and "ate" not in stills:
                stills["ate"] = f
            if info["bumped"] and "bump" not in stills:
                stills["bump"] = f
    stills.setdefault("last", f)
    gif = run / "life3d.gif"
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=80, loop=0, optimize=False)
    for k, im in stills.items():
        im.save(run / f"still_{k}.png")
    summary = {"stats": world.stats, "t": world.t, "frames": len(frames), "gif_mb": gif.stat().st_size / 1e6,
               "camera_backend": world.camera_backend, "events": world.events}
    write_json(run / "summary.json", summary)
    print(json.dumps({k: v for k, v in summary.items() if k != "events"}))
    print("run dir:", run)


if __name__ == "__main__":
    main()
