#!/usr/bin/env python3
"""提示词自检: 字数、七段齐全性、时间节点规律性（估时嫌疑）。

用法:
    python3 check_prompt.py prompt.md [--limit 4000]
节点若大量落在 0.5s 网格上, 提示可能在估时间而非逐帧实测。
仅用 Python 标准库。
"""
import argparse
import re
import sys
from pathlib import Path

SECTIONS = ["总览", "总原则", "路线预告", "首帧", "时间轴", "光线一致", "收尾"]
NODE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[–—-]\s*(\d+(?:\.\d+)?)\s*秒")


def main() -> None:
    ap = argparse.ArgumentParser(description="复刻提示词自检（字数/七段/节点规律性）")
    ap.add_argument("prompt", help="提示词 .md/.txt 文件")
    ap.add_argument("--limit", type=int, default=4000, help="工具字数上限（默认 4000）")
    args = ap.parse_args()

    p = Path(args.prompt)
    if not p.is_file():
        sys.exit(f"文件不存在: {p}")
    text = p.read_text(encoding="utf-8")
    chars = len(text)
    han = len(re.findall(r"[\u4e00-\u9fff]", text))
    print(f"总字符: {chars}  汉字: {han}  工具上限: {args.limit}  "
          f"{'超限, 需忠实压缩并声明' if chars > args.limit else '未超限'}")

    missing = [s for s in SECTIONS if s not in text]
    print("七段检查:", "齐全" if not missing else f"缺失关键词: {', '.join(missing)}")

    nodes = [(float(a), float(b)) for a, b in NODE_RE.findall(text)]
    print(f"时间节点数: {len(nodes)}")
    if nodes:
        bounds = [x for pair in nodes for x in pair]
        on_grid = sum(1 for x in bounds if abs(x * 2 - round(x * 2)) < 1e-9)
        ratio = on_grid / len(bounds)
        print(f"落在 0.5s 网格上的边界: {on_grid}/{len(bounds)} ({ratio:.0%})")
        if ratio >= 0.8 and len(nodes) >= 4:
            print("警告: 节点过于整齐, 疑似估时而非 0.1s 逐帧实测, 请回帧核对。")
        bad = [(a, b) for a, b in nodes if b <= a]
        if bad:
            print(f"警告: 起止倒置节点: {bad}")

    for phrase in ("按首帧图生成", "不要变脸"):
        print(f"显式句「{phrase}」:", "有" if phrase in text else "缺失, 建议补入")


if __name__ == "__main__":
    main()
