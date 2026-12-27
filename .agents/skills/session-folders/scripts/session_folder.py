#!/usr/bin/env python3
"""制作 Folder の参照を調べ、計画どおりに動かし、元に戻す。使い方は SKILL.md を参照。"""
import argparse
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import unicodedata
import zipfile
from urllib.parse import unquote

WORK = "migration-temp"
PROJECTS = (".da3", ".rpp", ".song", ".project", ".mon", ".cpr", ".npr", ".als", ".ptx", ".wpr")
SKIP = {"history", "backups", "cache"}
APPS = re.compile(
    r"^/Applications/.*(REAPER|Studio One|Studio Pro|WaveLab|Dolby|Logic Pro|Pro Tools|Ableton Live|"
    r"Bitwig Studio|Cubase|Nuendo)[^/]*\.app/Contents/MacOS/[^/]+$", re.M)
AUDIO = r"\.(?:wav|aiff?|flac|caf|mp3|m4a|w64)"


class Stop(Exception):
    pass


def key(path):
    return unicodedata.normalize("NFC", path).casefold()


def inside(root, rel):
    """root の中を指す相対パスだけを絶対パスにする。.. やリンクで外へ出るものは止める。"""
    path = os.path.join(root, rel)
    base = os.path.realpath(root)
    parent = os.path.realpath(os.path.dirname(path))
    if os.path.isabs(rel) or ".." in rel.split("/") or os.path.commonpath([base, parent]) != base:
        raise Stop(f"Folder の外を指している: {rel}")
    return path


def walk(root, skip=()):
    def fail(error):
        raise error
    for folder, dirs, files in os.walk(root, onerror=fail):
        dirs[:] = [d for d in dirs if d.lower() not in skip and not d.startswith(WORK)]
        for name in files:
            if name != ".DS_Store":
                yield os.path.join(folder, name)


def is_project(path):
    name = os.path.basename(path)
    return not name.startswith("._") and (name.lower().endswith(PROJECTS) or name == "ProjectData")


def raw_refs(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".song", ".project"):
        with zipfile.ZipFile(path) as z:
            text = "".join(z.read(n).decode("utf-8", "replace") for n in z.namelist()
                           if "mediapool" in n.lower() and n.endswith(".xml"))
        return [html.unescape(p) for p in re.findall(r'file://([^"]+)', text)]
    with open(path, "rb") as f:
        data = f.read()
    if ext == ".da3":
        return re.findall(r"MasterPath: (.*?)\r?$", data.decode("utf-8"), re.M)
    if ext == ".rpp":
        return re.findall(r'^\s*FILE "?([^"\r\n]+)', data.decode("utf-8", "replace"), re.M)
    if ext == ".mon":
        found = []
        for enc, unit in (("utf-8", 1), ("utf-16-le", 2)):
            heads = b"|".join(re.escape(h.encode(enc)) for h in ("/Volumes/", "/Users/", "../"))
            end = 0
            for m in re.finditer(heads, data):
                if m.start() < end:
                    continue
                text = data[m.start():m.start() + 600 * unit].decode(enc, "ignore")
                hit = re.match(r"[^\x00-\x1f|]+?" + AUDIO, text, re.I)
                if hit:
                    ref = hit.group()
                    end = m.start() + len(ref.encode(enc))
                    pair = re.match(r"\|([^\x00-\x1f|]+?" + AUDIO + ")", text[len(ref):], re.I)
                    if pair:
                        end += len(pair.group().encode(enc))
                        near = os.path.join(os.path.dirname(os.path.abspath(path)), pair.group(1))
                        if not os.path.exists(ref) and os.path.exists(near):
                            ref = near
                    found.append(ref)
        return found
    return None


def refs(root, containing=None):
    """(Project, 参照, 実在するか) を返す。読めない形式は参照を None にする。"""
    for path in sorted(walk(root, SKIP)):
        if not is_project(path):
            continue
        try:
            items = raw_refs(path)
        except (OSError, UnicodeError, zipfile.BadZipFile) as error:
            print(f"読めない: {path}: {error}", file=sys.stderr)
            items = None
        if items is None:
            yield path, None, False
            continue
        seen = set()
        for ref in items:
            full = os.path.normpath(os.path.join(os.path.dirname(path), ref))
            if key(full) in seen or (containing and key(containing) not in key(unquote(full))):
                continue
            seen.add(key(full))
            yield path, full, os.path.exists(full) or os.path.exists(unquote(full))


def external(folder):
    """Folder の外を指す参照を (集める {元: 先}, 見つからない一覧, Audio ではない一覧) で返す。"""
    folder = os.path.abspath(folder)
    parent, wanted, missing, refused = os.path.dirname(folder), {}, set(), set()
    for _, ref, ok in refs(folder):
        if ref is None:
            continue
        ref = ref if os.path.exists(ref) else os.path.normpath(unquote(ref))
        if key(ref + "/").startswith(key(folder + "/")):
            continue
        if not ok:
            missing.add(ref)
        elif os.path.isfile(ref) and not re.search(AUDIO + "$", os.path.realpath(ref), re.I):
            refused.add(ref)
        elif os.path.isfile(ref):
            near = key(ref).startswith(key(parent + "/"))
            rel = "/".join(ref.split("/")[len(parent.split("/")):]) if near else "Outside" + ref
            wanted[ref] = inside(folder, os.path.join("Collected", rel))
    return wanted, sorted(missing), sorted(refused)


def collect(wanted):
    for src, dst in wanted.items():
        if os.path.lexists(dst):
            if os.path.getsize(dst) != os.path.getsize(src):
                raise Stop(f"集める先に違う File がある: {dst}")
            continue
        copy(src, dst)


def read_axml(path):
    """ADM BWF の axml チャンクを返す。なければ None。4GB を超える File は ds64 の長さを使う。"""
    with open(path, "rb") as f:
        if f.read(12)[8:12] != b"WAVE":
            return None
        long_sizes = {}
        while len(head := f.read(8)) == 8:
            name, size = head[:4], struct.unpack("<I", head[4:])[0]
            start = f.tell()
            if name == b"ds64":
                data = f.read(size)
                long_sizes[b"data"] = struct.unpack("<Q", data[8:16])[0]
                for i in range(struct.unpack("<I", data[24:28])[0]):
                    entry = data[28 + 12 * i:40 + 12 * i]
                    long_sizes[entry[:4]] = struct.unpack("<Q", entry[4:])[0]
            elif size == 0xFFFFFFFF:
                size = long_sizes[name]
            if name == b"axml":
                return f.read(size).decode("utf-8", "replace")
            f.seek(start + size + size % 2)
    return None


def bed_layout(xml):
    """7.1.2 のような表記を返す。Bed が複数あれば数も付ける。"""
    labels = re.findall(r"<speakerLabel>(?:RC_)?([^<]+)</speakerLabel>", xml)
    beds = len(re.findall(r'<audioPackFormat [^>]*typeDefinition="DirectSpeakers"', xml))
    if not labels:
        return "Bed なし"
    lfe = sum("LFE" in s for s in labels)
    top = sum(s[1:2] == "t" for s in labels)
    layout = f"{len(labels) - lfe - top}.{lfe}" + (f".{top}" if top else "")
    return layout if beds == 1 else f"{layout}（Bed {beds} 個の合計）"


def beds(folder):
    """(File, Bed 構成) を返す。ADM でない WAV は None にする。"""
    for name in sorted(os.listdir(folder)):
        if name.lower().endswith(".wav") and not name.startswith("._"):
            xml = read_axml(os.path.join(folder, name))
            yield name, bed_layout(xml) if xml else None


def snapshot(root):
    result = []
    for path in walk(root):
        st = os.lstat(path)
        result.append((st.st_ino, st.st_size))
    return sorted(result)


def load_plan(path):
    with open(path, encoding="utf-8") as f:
        plan = json.load(f)
    root = os.path.abspath(plan["root"])
    name = plan.get("name", os.path.basename(root))
    moves = {os.path.normpath(a): os.path.normpath(b) for a, b in plan["moves"].items()}
    if not os.path.isdir(root):
        raise Stop(f"Folder がない: {root}")
    if os.path.lexists(os.path.join(root, WORK)):
        raise Stop(f"前回の {WORK} が残っている。Audio の実体が stage に入っていることがあるので消さない。"
                   "途中で止まった移行なら undo で戻す")
    if not name or "/" in name or name in (".", ".."):
        raise Stop(f"name が不正: {name}")
    target = os.path.join(os.path.dirname(root), name)
    if os.path.lexists(target) and not os.path.samefile(target, root):
        raise Stop(f"移動先の親 Folder が既にある: {target}")
    for rel in [*moves, *moves.values()]:
        if os.path.isabs(rel) or rel.split("/")[0] in (".", "..", WORK):
            raise Stop(f"整理する Folder の中の相対パスではない: {rel}")
    for src in moves:
        if not os.path.lexists(inside(root, src)):
            raise Stop(f"移動元がない: {src}")
    for dst in moves.values():
        inside(root, dst)
        leaves = any(key(dst + "/").startswith(key(src + "/")) for src in moves)
        if os.path.lexists(os.path.join(root, dst)) and not leaves:
            raise Stop(f"移動先に既にある: {dst}")
    for names, label in ((list(moves), "移動元"), (list(moves.values()), "移動先")):
        if len({key(n) for n in names}) != len(names):
            raise Stop(f"{label}が重複している")
    return root, target, moves


class Journal:
    """実行した操作を 1 行ずつ残し、逆順にたどって戻す。"""

    def __init__(self, root):
        self.root = root
        self.file = os.path.join(root, WORK, "journal.jsonl")

    def at(self, rel):
        path = inside(self.root, rel)
        real = os.path.join(os.path.realpath(os.path.dirname(path)), os.path.basename(path))
        work = os.path.join(os.path.realpath(self.root), WORK)
        in_work = key(real + "/").startswith(key(work + "/"))
        if os.path.normpath(rel) != rel or (in_work and not re.fullmatch(rf"{WORK}/stage/\d+", rel)):
            raise Stop(f"記録が不正: {rel}")
        return path

    def do(self, op, a, b=None):
        if op == "move" and os.path.lexists(self.at(b)):
            raise Stop(f"移動先に既にある: {b}")
        with open(self.file, "a", encoding="utf-8") as f:
            f.write(json.dumps([op, a, b], ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        if op == "move":
            os.rename(self.at(a), self.at(b))
        elif op == "mkdir":
            os.mkdir(self.at(a))
        elif op == "rmdir":
            remove_empty(self.at(a))

    def rollback(self):
        if not os.path.exists(self.file):
            return
        with open(self.file, encoding="utf-8") as f:
            lines = f.readlines()
        if lines and not lines[-1].endswith("\n"):
            lines.pop()
        while lines:
            op, a, b = json.loads(lines[-1])
            if op == "move":
                old, new = os.path.lexists(self.at(a)), os.path.lexists(self.at(b))
                if old and new:
                    raise Stop(f"戻す先に別のものがある: {a}。よそへ移してから undo をもう一度実行する")
                if not old and not new:
                    raise Stop(f"戻すものが見つからない: {b}。名前を元に戻してから undo をもう一度実行する")
                if new:
                    os.rename(self.at(b), self.at(a))
            elif op == "mkdir" and os.path.isdir(self.at(a)) and only_ds_store(self.at(a)):
                remove_empty(self.at(a))
            elif op == "rmdir":
                os.makedirs(self.at(a), exist_ok=True)
            lines.pop()
            part = free_name(self.file + ".tmp")
            with open(part, "x", encoding="utf-8") as f:
                f.writelines(lines)
            os.replace(part, self.file)


def only_ds_store(folder):
    return set(os.listdir(folder)) <= {".DS_Store"}


def remove_empty(folder):
    ds = os.path.join(folder, ".DS_Store")
    if os.path.lexists(ds):
        os.remove(ds)
    os.rmdir(folder)


def make_parents(journal, rel):
    parent = os.path.dirname(rel)
    if parent and not os.path.isdir(journal.at(parent)):
        make_parents(journal, parent)
        journal.do("mkdir", parent)


def copy(src, dst):
    """別名に書いてから置き換える。dst や別名がリンクでも、その先には書き込まない。"""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    part = free_name(dst + ".tmp")
    subprocess.run(["cp", "-cp", src, part], check=True)
    if os.path.getsize(part) != os.path.getsize(src):
        raise Stop(f"コピーのサイズが合わない: {src}")
    os.replace(part, dst)


def remap(path, root, target, moves):
    """移動前の絶対パスを移動後のパスにする。対象外なら元のまま返す。"""
    parts, base = path.split("/"), root.split("/")
    if key("/".join(parts[:len(base)])) != key(root):
        return path
    rest = parts[len(base):]
    table = {key(a): b for a, b in moves.items()}
    for n in range(len(rest), 0, -1):
        new = table.get(key("/".join(rest[:n])))
        if new:
            return "/".join([target, new, *rest[n:]])
    return "/".join([target, *rest])


def rewrite_da3(path, root, target, moves):
    with open(path, encoding="utf-8", newline="") as f:
        text = f.read()
    new = re.sub(r"(MasterPath: )(.*?)(?=\r?$)",
                 lambda m: m.group(1) + remap(m.group(2), root, target, moves), text, flags=re.M)
    if new != text:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(new)


def move(root, target, moves):
    before = snapshot(root)
    projects = [os.path.relpath(p, root) for p in walk(root, SKIP) if is_project(p) and not os.path.islink(p)]
    os.mkdir(os.path.join(root, WORK))
    journal = Journal(root)
    try:
        with open(os.path.join(root, WORK, "info.json"), "w", encoding="utf-8") as f:
            json.dump({"root": root, "projects": projects}, f, ensure_ascii=False)
        for rel in projects:
            copy(os.path.join(root, rel), os.path.join(root, WORK, "projects", rel))
        os.mkdir(os.path.join(root, WORK, "stage"))
        order = sorted(moves, key=lambda s: -s.count("/"))
        for i, src in enumerate(order):
            journal.do("move", src, f"{WORK}/stage/{i}")
        for src in order:
            parent = os.path.dirname(src)
            while parent and os.path.isdir(journal.at(parent)) and only_ds_store(journal.at(parent)):
                journal.do("rmdir", parent)
                parent = os.path.dirname(parent)
        for i, src in sorted(enumerate(order), key=lambda x: moves[x[1]].count("/")):
            make_parents(journal, moves[src])
            journal.do("move", f"{WORK}/stage/{i}", moves[src])
        if snapshot(root) != before:
            raise Stop("移動の前後で File が一致しない")
        os.rename(root, target)
    except BaseException:
        if os.path.exists(journal.file):
            journal.rollback()
        if snapshot(root) == before:
            shutil.rmtree(os.path.join(root, WORK))
        raise
    failed = []
    for path in walk(target, SKIP):
        if is_project(path) and not os.path.islink(path) and path.lower().endswith(".da3"):
            try:
                rewrite_da3(path, root, target, moves)
            except (OSError, UnicodeError) as error:
                failed.append(f"{path}: {error}")
    return len(before), failed


def reject_links(work):
    """記録と控えにリンクがあれば止める。stage の中は、移動中の制作 Folder の中身なので見ない。"""
    found = [work, os.path.join(work, "stage")]
    for folder, dirs, files in os.walk(work):
        found += [os.path.join(folder, name) for name in dirs + files]
        if folder == work and "stage" in dirs:
            dirs.remove("stage")
    for path in found:
        if os.path.islink(path):
            raise Stop(f"記録や控えがリンクになっている: {path}")


def undo(folder):
    folder = os.path.abspath(folder)
    work = os.path.join(folder, WORK)
    reject_links(work)
    if not os.path.isfile(os.path.join(work, "info.json")):
        raise Stop(f"戻すための記録がない: {work}")
    with open(os.path.join(work, "info.json"), encoding="utf-8") as f:
        info = json.load(f)
    root = os.path.join(os.path.dirname(folder), os.path.basename(info["root"]))
    if os.path.lexists(root) and not os.path.samefile(root, folder):
        raise Stop(f"元の場所に別の Folder がある: {root}")
    count = len(snapshot(folder))
    journal = Journal(folder)
    journal.rollback()
    reject_links(work)
    for rel in info["projects"] if os.path.exists(journal.file) else []:
        now, saved, edited = (inside(folder, os.path.join(base, rel)) for base in ("", f"{WORK}/projects", f"{WORK}/edited"))
        if os.path.islink(now):
            raise Stop(f"Project がリンクになっている: {rel}")
        if os.path.exists(now) and not os.path.exists(edited):
            copy(now, edited)
        copy(saved, now)
    if len(snapshot(folder)) < count:
        raise Stop("戻したあとの File 数が足りない")
    os.rename(folder, root)
    os.rename(os.path.join(root, WORK), free_name(os.path.join(root, WORK + "-undone")))
    return root


def free_name(path):
    n, name = 2, path
    while os.path.lexists(name):
        name, n = f"{path}-{n}", n + 1
    return name


def require_closed():
    ps = subprocess.run(["ps", "axo", "comm"], capture_output=True, text=True, check=True).stdout
    running = sorted({m.group(1) for m in APPS.finditer(ps)})
    if running:
        raise Stop("起動中のアプリがある。保存して閉じてから実行する: " + "、".join(running))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("refs", help="Project が参照する Audio を調べる")
    p.add_argument("folder")
    p.add_argument("--containing", help="この文字列を含む参照だけを出す")
    p = sub.add_parser("collect", help="Folder の外にある参照先を一覧にする。--apply で中へコピーする")
    p.add_argument("folder")
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("beds", help="Folder 直下の ADM の Bed 構成を比べる")
    p.add_argument("folder")
    p = sub.add_parser("move", help="計画を検査する。--apply で実行する")
    p.add_argument("plan")
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("undo", help="移行を元に戻す")
    p.add_argument("folder")
    a = parser.parse_args()
    if a.cmd == "refs":
        if not os.path.isdir(a.folder):
            raise Stop(f"Folder がない: {a.folder}")
        last, unread = None, 0
        for path, ref, ok in refs(a.folder, a.containing):
            if ref is None and a.containing:
                unread += 1
                continue
            if path != last:
                print(f"\n== {os.path.relpath(path, a.folder)}")
                last = path
            print("  未対応の形式。アプリで開いて確かめる" if ref is None else f"  {'OK' if ok else '見つからない'}  {ref}")
        if unread:
            print(f"\n未対応の形式が {unread} 件あり、参照を調べられなかった")
    elif a.cmd == "collect":
        wanted, missing, refused = external(a.folder)
        for src in wanted:
            print(f"  {os.path.getsize(src) / 1e6:8.1f} MB  {src}")
        for ref in missing:
            print(f"  見つからない  {ref}")
        for ref in refused:
            print(f"  Audio ではないので集めない  {ref}")
        unread = sum(ref is None for _, ref, _ in refs(a.folder))
        if unread:
            print(f"  未対応の形式が {unread} 件あり、参照を調べられなかった。アプリの機能で集める")
        print(f"{len(wanted)} File、{sum(map(os.path.getsize, wanted)) / 1e9:.2f} GB")
        if a.apply:
            collect(wanted)
            print("Collected にコピーした。元の File は動かしていない")
        else:
            print("一覧だけを出した。コピーするには --apply を付ける")
    elif a.cmd == "beds":
        found = list(beds(a.folder))
        for name, layout in found:
            print(f"  {layout or 'ADM ではない'}  {name}")
        layouts = {layout for _, layout in found if layout}
        print("ADM がない" if not layouts else "Bed 構成は揃っている" if len(layouts) == 1 else "Bed 構成が揃っていない")
        print("fps は判定していない。アプリで確認する")
    elif a.cmd == "move":
        root, target, moves = load_plan(a.plan)
        print(f"{root}\n→ {target}\n")
        for src, dst in moves.items():
            print(f"  {src}  →  {dst}")
        if not a.apply:
            print("\n検査だけを行った。動かすには --apply を付ける")
            return
        require_closed()
        count, failed = move(root, target, moves)
        print(f"\n{count} File を照合し、すべて一致した")
        if failed:
            raise Stop("移動は完了したが、書き換えられない .da3 がある。アプリで再リンクする:\n" + "\n".join(failed))
    else:
        require_closed()
        print(f"元に戻した: {undo(a.folder)}")


if __name__ == "__main__":
    try:
        main()
    except Stop as error:
        sys.exit(f"中止: {error}")
