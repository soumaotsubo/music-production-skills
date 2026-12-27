#!/usr/bin/env python3
"""Stem を計画どおりに改名して種類別に分け、元に戻す。使い方は SKILL.md を参照。"""
import argparse
import json
import os
import sys
import unicodedata

LOG = "stem-sorting-log.json"
AUDIO = (".wav", ".aif", ".aiff", ".flac")


class Stop(Exception):
    pass


def key(path):
    return unicodedata.normalize("NFC", path).casefold()


def inside(root, rel):
    """root の中を指す相対パスだけを絶対パスにする。"""
    path = os.path.join(root, rel)
    base = os.path.realpath(root)
    parent = os.path.realpath(os.path.dirname(path))
    if (os.path.isabs(rel) or os.path.normpath(rel) != rel or rel.split("/")[0] == ".."
            or os.path.commonpath([base, parent]) != base or not rel.lower().endswith(AUDIO)):
        raise Stop(f"Folder の中の Audio を指していない: {rel}")
    return path


def load_plan(path):
    with open(path, encoding="utf-8") as f:
        plan = json.load(f)
    root, moves = os.path.abspath(plan["root"]), plan["moves"]
    if not os.path.isdir(root):
        raise Stop(f"Folder がない: {root}")
    if os.path.lexists(os.path.join(root, LOG)):
        raise Stop(f"前回の記録がある。undo で戻すか、不要と確かめてから {LOG} を片付ける")
    if not moves:
        raise Stop("動かす File がない")
    if len({key(new) for new in moves.values()}) != len(moves):
        raise Stop("新しい名前が重複している")
    for old, new in moves.items():
        src, dst = inside(root, old), inside(root, new)
        if os.path.islink(src) or not os.path.isfile(src):
            raise Stop(f"File がない: {old}")
        if os.path.splitext(old)[1].lower() != os.path.splitext(new)[1].lower():
            raise Stop(f"拡張子が変わる: {old} → {new}")
        if os.path.lexists(dst) and not os.path.samefile(src, dst):
            raise Stop(f"同じ名前の File が既にある: {new}")
    return root, moves


def left_out(root, moves):
    planned = {key(old) for old in moves}
    for folder, _, files in os.walk(root):
        for name in sorted(files):
            rel = os.path.relpath(os.path.join(folder, name), root)
            if name != ".DS_Store" and key(rel) not in planned:
                yield rel


def new_folders(root, moves):
    found = []
    for new in moves.values():
        folder, missing = os.path.dirname(new), []
        while folder and not os.path.isdir(os.path.join(root, folder)):
            missing.append(folder)
            folder = os.path.dirname(folder)
        found += [m for m in reversed(missing) if m not in found]
    return found


def move(root, moves):
    log = {"moves": list(moves.items()), "folders": new_folders(root, moves)}
    with open(os.path.join(root, LOG), "x", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    try:
        for folder in log["folders"]:
            os.mkdir(os.path.join(root, folder))
        for old, new in log["moves"]:
            os.rename(inside(root, old), inside(root, new))
    except BaseException:
        undo(root)
        raise


def undo(root):
    root = os.path.abspath(root)
    path = os.path.join(root, LOG)
    if os.path.islink(path) or not os.path.isfile(path):
        raise Stop(f"戻すための記録がない: {path}")
    with open(path, encoding="utf-8") as f:
        log = json.load(f)
    pending = []
    for old, new in log["moves"]:
        src, dst = inside(root, old), inside(root, new)
        before, after = os.path.lexists(src), os.path.lexists(dst)
        if before and after and not os.path.samefile(src, dst):
            raise Stop(f"戻す先に別の File がある: {old}")
        if not before and not after:
            raise Stop(f"戻す File が見つからない: {new}")
        if after:
            pending.append((dst, src))
    for dst, src in reversed(pending):
        os.makedirs(os.path.dirname(src), exist_ok=True)
        os.rename(dst, src)
    for folder in reversed(log["folders"]):
        full = os.path.dirname(inside(root, folder + "/x.wav"))
        if os.path.isdir(full) and set(os.listdir(full)) <= {".DS_Store"}:
            if os.path.lexists(full + "/.DS_Store"):
                os.remove(full + "/.DS_Store")
            os.rmdir(full)
    os.remove(path)
    return len(pending)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("move", help="計画を検査する。--apply で実行する")
    p.add_argument("plan")
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("undo", help="改名と移動を元に戻す")
    p.add_argument("folder")
    a = parser.parse_args()
    if a.cmd == "undo":
        print(f"{undo(a.folder)} File を元に戻した")
        return
    root, moves = load_plan(a.plan)
    for old, new in moves.items():
        print(f"  {old}  →  {new}")
    for rel in left_out(root, moves):
        print(f"  計画にない  {rel}")
    if a.apply:
        move(root, moves)
        print(f"{len(moves)} File を動かした")
    else:
        print("検査だけを行った。動かすには --apply を付ける")


if __name__ == "__main__":
    try:
        main()
    except Stop as error:
        sys.exit(f"中止: {error}")
