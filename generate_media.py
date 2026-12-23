#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
扫描媒体目录,生成 media-tree.js 索引。
用法: python3 generate_media.py
运行后刷新 index.html 即可看到新增媒体。
"""
import os
import json
import sys

BASE = os.path.dirname(os.path.abspath(__file__))

# ===== 配置:媒体目录 =====
# 可写相对路径(相对本脚本所在目录)或绝对路径
# 例: "media" / "../照片" / "/Users/xxx/照片"
MEDIA_DIR = "media"
# =========================

OUT = os.path.join(BASE, "media-tree.js")

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".avif", ".heic"}
VIDEO_EXT = {".mp4", ".webm", ".ogg", ".mov", ".m4v"}


def kind_of(name):
    ext = os.path.splitext(name)[1].lower()
    if ext in IMAGE_EXT:
        return "image"
    if ext in VIDEO_EXT:
        return "video"
    return None


def build_tree(path, rel=""):
    entries = []
    for name in sorted(os.listdir(path)):
        if name.startswith("."):
            continue
        full = os.path.join(path, name)
        rel_path = os.path.join(rel, name) if rel else name
        if os.path.isdir(full):
            children = build_tree(full, rel_path)
            if children:
                entries.append({"type": "folder", "name": name, "children": children})
        else:
            kind = kind_of(name)
            if kind:
                entries.append({
                    "type": "file",
                    "name": os.path.splitext(name)[0],
                    "path": rel_path.replace(os.sep, "/"),
                    "kind": kind,
                })
    return entries


def count(nodes):
    total = 0
    for n in nodes:
        total += 1 if n["type"] == "file" else count(n["children"])
    return total


def main():
    media_path = MEDIA_DIR if os.path.isabs(MEDIA_DIR) else os.path.join(BASE, MEDIA_DIR)
    media_path = os.path.normpath(media_path)
    if not os.path.isdir(media_path):
        print("错误:找不到媒体目录 " + media_path)
        print("请修改本脚本顶部的 MEDIA_DIR 配置")
        sys.exit(1)

    # 页面访问前缀:相对 index.html 所在目录,自动计算
    prefix = os.path.relpath(media_path, BASE).replace(os.sep, "/")
    if prefix == ".":
        prefix = ""

    tree = build_tree(media_path, prefix)
    js = "// 本文件由 generate_media.py 自动生成,请勿手动修改\n"
    js += "window.MEDIA_DATA = " + json.dumps(tree, ensure_ascii=False, indent=2) + ";\n"
    # 供页面生成命令行操作使用:媒体目录绝对路径、脚本目录绝对路径、脚本文件名
    js += "window.MEDIA_ABS = " + json.dumps(media_path, ensure_ascii=False) + ";\n"
    js += "window.SCRIPT_DIR = " + json.dumps(BASE, ensure_ascii=False) + ";\n"
    js += "window.SCRIPT_NAME = " + json.dumps(os.path.basename(__file__), ensure_ascii=False) + ";\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(js)

    print("媒体目录: " + media_path)
    print("页面路径前缀: " + (prefix or "(同级)"))
    print("已生成 " + OUT)
    print("共 " + str(count(tree)) + " 个媒体文件")


if __name__ == "__main__":
    main()
