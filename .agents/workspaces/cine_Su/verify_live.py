"""シネマティックライティング_Su の実機検証（起動済みの検証用インスタンスに接続）。"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WORK = Path(__file__).resolve().parent
DEV = WORK / ".aviutl2-cli/development"
OUT = WORK / "output"
EFFECT = "シネマティックライティング_Su"
W, H = 640, 360

sys.path.insert(0, str(WORK))
from mcp_client import MCP  # noqa: E402


def make_input(path: Path) -> None:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / (W - 1)
    v = yy / (H - 1)
    sky = np.stack([0.10 + 0.85 * v ** 2.2, 0.22 + 0.55 * v ** 2.6,
                    0.55 - 0.30 * v ** 1.4], axis=-1)
    sun = np.exp(-(((u - 0.72) ** 2 + (v - 0.28) ** 2) / (2 * 0.045 ** 2)))
    sky += sun[..., None] * np.array([1.6, 1.35, 0.95], np.float32)
    ground = np.stack([0.16 + 0.10 * (1 - v), 0.13 + 0.08 * (1 - v),
                       0.11 + 0.06 * (1 - v)], axis=-1)
    horizon = 0.62
    img = np.where((v > horizon)[..., None], ground, sky)
    for i, (cx, wd, ht) in enumerate([(0.12, 0.09, 0.22), (0.26, 0.06, 0.34),
                                      (0.45, 0.11, 0.26), (0.60, 0.05, 0.16)]):
        bm = ((u > cx - wd / 2) & (u < cx + wd / 2) & (v > horizon - ht) & (v < horizon))
        shade = 0.055 + 0.03 * i
        img[bm] = np.array([shade, shade * 0.92, shade * 0.85], np.float32)
        win = bm & (((xx.astype(int) // 4) % 3 == 0) & ((yy.astype(int) // 5) % 3 == 0))
        img[win] = np.array([1.15, 0.85, 0.45], np.float32)
    fx, fy, fr = 0.30, 0.80, 0.10
    face = ((u - fx) ** 2 / fr ** 2 + (v - fy) ** 2 / (fr * 1.35) ** 2) < 1.0
    img[face] = np.array([0.62, 0.44, 0.36], np.float32)
    shade = np.clip(1.0 - ((u - fx + 0.03) ** 2 + (v - fy + 0.02) ** 2) / (fr ** 2), 0, 1)
    img[face] *= (0.55 + 0.45 * shade[face])[:, None]
    body = ((u - fx) ** 2 / (fr * 1.8) ** 2 + (v - (fy + 0.22)) ** 2 / (fr * 1.1) ** 2) < 1.0
    img[body] = np.array([0.86, 0.87, 0.88], np.float32)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)


def decode(path: Path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path),
                                   "-f", "rawvideo", "-pix_fmt", "rgba", "-"])
    return np.frombuffer(raw, np.uint8).reshape(H, W, 4).astype(np.float32) / 255.0


def luma(a):
    return a[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src_png = OUT / "cine_input.png"
    make_input(src_png)
    client = MCP()
    try:
        client.mutate("set_scene_settings", name="Cine検証", width=W, height=H,
                      rate=30, scale=1, sample_rate=48000, dry_run=False)
        objs = client.data("inspect_timeline", {"layer_start": 0, "layer_end": 9,
                                               "frame_start": 0, "frame_end": 400}
                           )["timeline"]["objects"]
        if objs:
            client.mutate("delete_objects", object_ids=[o["id"] for o in objs])

        r = client.mutate("add_media", file=str(src_png.resolve()), layer=0, frame=0, length=180)
        oid = r["mutation"]["results"][0]["object_id"]

        off = decode(client.preview(OUT / "cine_off.png", frame=10, max_width=W, max_height=H))
        print(f"OFF        mean_luma={luma(off).mean():.4f} alpha={off[...,3].mean():.4f} "
              f"sat={(off[...,:3].max(-1)-off[...,:3].min(-1)).mean():.4f}")

        client.mutate("add_effect", object_id=oid, effect=EFFECT)
        values = client.data("inspect_object_values", {"object_id": oid})["values"]
        eff = [e for e in values["effects"] if e["name"] == EFFECT][0]
        index = eff["index"]
        print("params:", [p["name"] for p in eff.get("params", [])])

        on = decode(client.preview(OUT / "cine_on.png", frame=10, max_width=W, max_height=H))
        print(f"ON         mean_luma={luma(on).mean():.4f} alpha={on[...,3].mean():.4f} "
              f"sat={(on[...,:3].max(-1)-on[...,:3].min(-1)).mean():.4f}")
        print(f"           最大輝度={luma(on).max():.4f} 白飛び={(luma(on)>0.999).sum()}")

        def setp(name, value):
            client.mutate("set_track_values", object_ids=[oid],
                          tracks=[{"effect": EFFECT, "item": name, "raw_value": str(value)}])

        setp("ブルーム", "0")
        setp("ハレーション", "0")
        nog = decode(client.preview(OUT / "cine_noglow.png", frame=10, max_width=W, max_height=H))
        print(f"グローOFF  mean_luma={luma(nog).mean():.4f}")

        setp("レターボックス", "1")
        lb = decode(client.preview(OUT / "cine_lb.png", frame=10, max_width=W, max_height=H))
        bar = int(H * 0.5 * (1 - (W / H) / 2.39))
        print(f"レターボックス 帯高={bar}px 上帯最大輝度={luma(lb)[:bar].max():.5f} "
              f"中央={luma(lb)[H//2].mean():.4f}")

        setp("レターボックス", "0")
        setp("ブルーム", "20")
        setp("ハレーション", "18")
        f30 = decode(client.preview(OUT / "cine_f30.png", frame=30, max_width=W, max_height=H))
        f30b = decode(client.preview(OUT / "cine_f30b.png", frame=30, max_width=W, max_height=H))
        f60 = decode(client.preview(OUT / "cine_f60.png", frame=60, max_width=W, max_height=H))
        print(f"同フレーム再描画の差={np.abs(f30-f30b).max():.5f} "
              f"別フレーム差={np.abs(f30-f60).max():.5f}")

        logs = sorted((DEV / "data/Log").glob("aviutl2_*.log"))
        if logs:
            text = logs[-1].read_text(encoding="utf-8", errors="replace")
            lines = text.splitlines()
            errs = [l for l in lines if "[ERROR]" in l or "[WARN]" in l]
            print(f"log {logs[-1].name}: {len(lines)}行 / ERROR・WARN {len(errs)}件")
            for l in errs[-8:]:
                print("  ", l)
            times = [l for l in lines if "rendered video frame" in l]
            if times:
                print("  フレーム時間:", times[-3:])
    finally:
        client.close()


if __name__ == "__main__":
    main()
