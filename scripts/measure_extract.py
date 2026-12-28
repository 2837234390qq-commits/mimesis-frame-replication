#!/usr/bin/env python3
"""测量参考视频并按间隔抽帧（默认 0.1s），输出报告与首帧/联系表。

用法:
    python3 measure_extract.py reference.mp4 --out ./work/demo --interval 0.1
依赖: ffmpeg / ffprobe 在 PATH 中。仅用 Python 标准库。
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"命令失败: {' '.join(cmd)}\n{r.stderr[-2000:]}")
    return r.stdout


def probe(path: Path) -> dict:
    out = run([
        "ffprobe", "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(path),
    ])
    return json.loads(out)


def fps_of(stream: dict) -> float:
    rate = stream.get("r_frame_rate", "0/1")
    num, _, den = rate.partition("/")
    try:
        return float(num) / float(den) if float(den) else 0.0
    except ValueError:
        return 0.0


def main() -> None:
    ap = argparse.ArgumentParser(description="测量视频并按间隔抽帧（逐帧分析前置步骤）")
    ap.add_argument("video", help="参考视频文件路径")
    ap.add_argument("--out", default="./measure_out", help="输出目录（默认 ./measure_out）")
    ap.add_argument("--interval", type=float, default=0.1, help="抽帧间隔秒（默认 0.1）")
    ap.add_argument("--contact-cols", type=int, default=5, help="联系表列数（默认 5）")
    args = ap.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"缺少依赖: {tool} 不在 PATH 中")

    video = Path(args.video)
    if not video.is_file():
        sys.exit(f"文件不存在: {video}")
    out = Path(args.out)
    frames_dir = out / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    info = probe(video)
    fmt = info.get("format", {})
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(fmt.get("duration", 0) or 0)
    fps = fps_of(v)
    expected = int(math.floor(duration / args.interval)) + 1 if duration else 0

    # 抽帧: fps=1/interval, 文件名带序号, 便于按秒回查
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(video),
        "-vf", f"fps=1/{args.interval}", "-q:v", "2",
        str(frames_dir / "frame_%04d.jpg"),
    ])
    frames = sorted(frames_dir.glob("frame_*.jpg"))

    # 首帧原图
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(video),
        "-frames:v", "1", str(out / "first_frame.png"),
    ])

    # 联系表（仅作索引, 判嘴/眼皮请回全分辨率原帧）
    if frames:
        rows = math.ceil(len(frames) / args.contact_cols)
        run([
            "ffmpeg", "-y", "-v", "error", "-i", str(video),
            "-vf", f"fps=1/{args.interval},scale=216:-1,tile={args.contact_cols}x{rows}",
            "-frames:v", "1", str(out / "contact_sheet.jpg"),
        ])

    size_mb = int(fmt.get("size", 0) or 0) / 1024 / 1024
    lines = [
        "# 测量报告",
        "",
        f"- 文件: {video.name}",
        f"- 时长: {duration:.3f}s",
        f"- 分辨率: {v.get('width')}x{v.get('height')}",
        f"- fps: {fps:.3f}  总帧数(流标注): {v.get('nb_frames', '未知')}",
        f"- 视频编码: {v.get('codec_name')}  大小: {size_mb:.2f}MB",
        f"- 音轨: {a.get('codec_name') + ' ' + str(a.get('sample_rate')) + 'Hz ' + str(a.get('channels')) + 'ch' if a else '无'}",
        f"- 抽帧间隔: {args.interval}s  预期帧数: {expected}  实际帧数: {len(frames)}",
        f"- 帧目录: {frames_dir}（frame_0001 ≈ 0.0s, 每帧 +{args.interval}s）",
        "- 注意: 节点时间从逐帧读数写, 不凑整; 联系表只作索引。",
    ]
    report = "\n".join(lines) + "\n"
    (out / "report.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
