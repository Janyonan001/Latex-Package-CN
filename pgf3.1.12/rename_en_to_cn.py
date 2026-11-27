#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
批量改名工具：把文件名中的 -en- 替换为 -cn-
附带可选的 \include / \input 引用同步更新，以及基于日志的回退。

默认只处理指定目录下的直接文件（不递归），默认试运行（dry-run），
真正执行需要显式加 --apply。

用法示例：
    python rename_en_to_cn.py                                   # 试运行，只打印计划
    python rename_en_to_cn.py --apply                           # 执行改名
    python rename_en_to_cn.py --apply --update-refs             # 改名 + 同步正文引用
    python rename_en_to_cn.py --apply --recursive               # 连子目录一起改
    python rename_en_to_cn.py --revert rename_log_20261115_101500.csv   # 按日志回退
"""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

OLD = "-en-"
NEW = "-cn-"

# 只在这些文本后缀的文件里做引用替换，二进制（如 .zip）一律不碰
TEXT_SUFFIXES = {".tex", ".cfg", ".sty", ".ist", ".cls", ".ltx", ".md", ".txt"}


def find_targets(root: Path, recursive: bool) -> list[Path]:
    """收集主文件名里含 OLD 的文件（扩展名不参与替换）。"""
    walker = root.rglob("*") if recursive else root.iterdir()
    hits = [p for p in walker if p.is_file() and OLD in p.stem]
    return sorted(hits, key=lambda p: str(p).lower())


def build_plan(items: list[Path]) -> tuple[list[tuple[Path, Path]], list[tuple[Path, Path]]]:
    """返回 (待执行, 需跳过)；目标文件已存在的一律跳过，不覆盖。"""
    todo, skipped = [], []
    for src in items:
        dst = src.with_name(src.stem.replace(OLD, NEW) + src.suffix)
        if dst.exists():
            skipped.append((src, dst))
        else:
            todo.append((src, dst))
    return todo, skipped


def write_log(rows: list[tuple[str, str]], log_path: Path) -> None:
    with log_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["old_path", "new_path"])
        writer.writerows(rows)


def do_rename(todo: list[tuple[Path, Path]], root: Path) -> Path | None:
    if not todo:
        return None
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = root / f"rename_log_{stamp}.csv"
    rows = []
    ok = fail = 0
    for src, dst in todo:
        try:
            src.rename(dst)
        except OSError as exc:
            fail += 1
            print(f"  [失败] {src.name} -> {dst.name} : {exc}")
            continue
        ok += 1
        rows.append((str(src), str(dst)))
        print(f"  {src.name}  ->  {dst.name}")
    write_log(rows, log_path)
    print(f"\n改名完成：成功 {ok} 个，失败 {fail} 个")
    print(f"回退日志：{log_path}")
    return log_path


def iter_text_files(root: Path, recursive: bool) -> list[Path]:
    walker = root.rglob("*") if recursive else root.iterdir()
    return [p for p in walker
            if p.is_file()
            and p.suffix.lower() in TEXT_SUFFIXES
            and p.name != Path(__file__).name]


def replace_refs(files: list[Path], mapping: dict[str, str], apply: bool) -> None:
    """按字节替换，完整保留原始编码与换行风格，不打乱 LaTeX 源码。"""
    keys = sorted(mapping, key=len, reverse=True)
    total_files = 0
    total_hits = 0
    for path in files:
        raw = path.read_bytes()
        new_raw = raw
        hits = 0
        for key in keys:
            kb = key.encode("utf-8")
            if kb in new_raw:
                count = new_raw.count(kb)
                new_raw = new_raw.replace(kb, mapping[key].encode("utf-8"))
                hits += count
        if hits:
            total_files += 1
            total_hits += hits
            print(f"  {path.name}: {hits} 处")
            if apply:
                path.write_bytes(new_raw)
    print(f"\n引用替换：{total_files} 个文件，共 {total_hits} 处"
          f"{'' if apply else '（试运行，未写入）'}")


def do_revert(log_path: Path, apply: bool) -> None:
    with log_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    todo = []
    for row in rows:
        old = Path(row["old_path"])
        new = Path(row["new_path"])
        if new.exists() and not old.exists():
            todo.append((new, old))
        else:
            print(f"  [跳过] {new.name}（源文件不存在或目标已存在）")
    print(f"待回退 {len(todo)} 个文件")
    if not apply:
        return
    for src, dst in todo:
        src.rename(dst)
        print(f"  {src.name}  ->  {dst.name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="把文件名中的 -en- 改为 -cn-")
    parser.add_argument("--dir", default=r"E:\pgf", help="工作目录，默认 E:\\pgf")
    parser.add_argument("--recursive", action="store_true", help="包含子目录")
    parser.add_argument("--apply", action="store_true", help="真正执行（默认只试运行）")
    parser.add_argument("--update-refs", action="store_true",
                        help="同步更新正文中的引用（如 \\include{...}）")
    parser.add_argument("--revert", metavar="LOG", help="按日志文件回退改名")
    args = parser.parse_args()

    root = Path(args.dir).resolve()
    if not root.is_dir():
        print(f"目录不存在：{root}")
        return 2

    if args.revert:
        do_revert(Path(args.revert).resolve(), args.apply)
        return 0

    items = find_targets(root, args.recursive)
    todo, skipped = build_plan(items)
    scope = "递归" if args.recursive else "仅当前目录"
    print(f"目录：{root}（{scope}）")
    print(f"命中 {OLD} 的文件：{len(items)} 个，可改 {len(todo)} 个，跳过 {len(skipped)} 个\n")
    for src, dst in skipped:
        print(f"  [跳过] {src.name}（目标 {dst.name} 已存在）")

    if not args.apply:
        for src, dst in todo:
            print(f"  {src.name}  ->  {dst.name}")
        print(f"\n以上为试运行结果，加 --apply 才会真正改名。")
        return 0

    log_path = do_rename(todo, root)

    if args.update_refs and todo:
        mapping = {src.stem: dst.stem for src, dst in todo}
        print("\n同步正文引用：")
        replace_refs(iter_text_files(root, args.recursive), mapping, apply=True)
        print("\n提示：旧引用日志可用于回退，回退时请配合 --revert。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
