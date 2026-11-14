"""光芒と極端値を実機で振り、例外が出ないことと効きを確認する。

シーン設定を変えると generation が進んで object_id が失効するので、
変更のたびにオブジェクトを作り直す。
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

WORK = Path(__file__).resolve().parent
DEV = WORK / ".aviutl2-cli/development"
OUT = WORK / "output"
EFFECT = "シネマティックライティング_Su"
SRC = OUT / "cine_input.png"


def decode(path: Path, w: int, h: int):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path),
                                   "-f", "rawvideo", "-pix_fmt", "rgba", "-"])
    return np.frombuffer(raw, np.uint8).reshape(h, w, 4).astype(np.float32) / 255.0


def luma(a):
    return a[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def setup(client, w, h):
    """シーンを作り直して効果を載せ、object_id を返す。"""
    client.mutate("set_scene_settings", name="Cine検証", width=w, height=h,
                  rate=30, scale=1, sample_rate=48000, dry_run=False)
    objs = client.data("inspect_timeline", {"layer_start": 0, "layer_end": 9,
                                           "frame_start": 0, "frame_end": 400}
                       )["timeline"]["objects"]
    if objs:
        client.mutate("delete_objects", object_ids=[o["id"] for o in objs])
    r = client.mutate("add_media", file=str(SRC.resolve()), layer=0, frame=0, length=180)
    oid = r["mutation"]["results"][0]["object_id"]
    client.mutate("add_effect", object_id=oid, effect=EFFECT)
    return oid


def main():
    sys.path.insert(0, str(WORK))
    from mcp_client import MCP
    client = MCP()
    try:
        W, H = 640, 360
        oid = setup(client, W, H)

        def setp(name, value):
            client.mutate("set_track_values", object_ids=[oid],
                          tracks=[{"effect": EFFECT, "item": name, "raw_value": str(value)}])

        def shot(tag):
            p = client.preview(OUT / f"r_{tag}.png", frame=10, max_width=W, max_height=H)
            a = decode(p, W, H)
            return a, luma(a)

        a, l = shot("default")
        print(f"既定       mean={l.mean():.4f} max={l.max():.4f} alpha={a[...,3].mean():.4f}")

        setp("ブルーム", "0")
        setp("ハレーション", "0")
        setp("光芒", "100")
        setp("光源X", "72")
        setp("光源Y", "28")
        setp("光芒の長さ", "90")
        a, l = shot("rays_only")
        print(f"光芒のみ   mean={l.mean():.4f} 太陽周辺={l[20:60, 430:470].mean():.4f} "
              f"alpha={a[...,3].mean():.4f}")

        setp("ブルーム", "20")
        setp("ハレーション", "18")
        a, l = shot("rays_bloom")
        print(f"光芒+ブルーム mean={l.mean():.4f} 太陽周辺={l[20:60, 430:470].mean():.4f}")

        setp("光芒", "0")
        a, l = shot("no_rays")
        print(f"光芒0      mean={l.mean():.4f} 太陽周辺={l[20:60, 430:470].mean():.4f}")

        for name, val in [("露出", "300"), ("コントラスト", "100"), ("彩度", "200"),
                          ("ティール&オレンジ", "100"), ("ビネット", "100"),
                          ("グレイン", "100"), ("色収差", "100"), ("明瞭度", "100"),
                          ("フィルミック", "100"), ("ブルーム", "200"), ("ハレーション", "200")]:
            setp(name, val)
        a, l = shot("extreme")
        print(f"全項目最大 mean={l.mean():.4f} max={l.max():.4f} "
              f"NaN={np.isnan(a).any()} Inf={np.isinf(a).any()}")

        for name in ["露出", "コントラスト", "フィルミック", "ハイライト", "シャドウ", "明瞭度",
                     "自然な彩度", "色温度", "ティール&オレンジ", "ブルーム", "ハレーション",
                     "光芒", "ビネット", "色収差", "グレイン"]:
            setp(name, "0")
        setp("彩度", "100")
        a, l = shot("zero")
        print(f"全部0      mean={l.mean():.4f} （OFF=0.2510 に近ければ恒等）")

        for w, h in [(1280, 720), (1920, 1080)]:
            setup(client, w, h)
            p = client.preview(OUT / f"r_{w}x{h}.png", frame=10, max_width=w, max_height=h)
            a = decode(p, w, h)
            print(f"{w}x{h}  mean={luma(a).mean():.4f} alpha={a[...,3].mean():.4f}")

        logs = sorted((DEV / "data/Log").glob("*.log"))
        print("logs:", [p.name for p in logs])
        for p in logs:
            t = p.read_text(encoding="utf-8", errors="replace")
            errs = [x for x in t.splitlines() if "[ERROR]" in x or "[WARN]" in x]
            print(f"  {p.name}: {len(t.splitlines())}行, ERROR/WARN {len(errs)}")
            for x in errs[-6:]:
                print("    ", x)
    finally:
        client.close()


if __name__ == "__main__":
    main()
