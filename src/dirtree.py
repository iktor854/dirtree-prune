#!/usr/bin/env python3
'''Pruned directory tree printer with depth, size, and ignore filters.'''
from __future__ import annotations

import argparse
import fnmatch
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

DEFAULT_IGNORES = ('.git', '__pycache__', '.mypy_cache', '.pytest_cache', 'node_modules')


@dataclass
class Options:
    root: Path
    max_depth: int
    ignores: tuple[str, ...]
    max_file_size: int | None
    show_sizes: bool


@dataclass
class Stats:
    dirs: int = 0
    files: int = 0
    bytes: int = 0
    errors: int = 0


def parse_ignores(values: Sequence[str] | None) -> tuple[str, ...]:
    patterns: list[str] = []
    for raw in values or ():
        for part in raw.split(','):
            part = part.strip()
            if part and part not in patterns:
                patterns.append(part)
    return tuple(patterns)


def is_ignored(path: Path, root: Path, patterns: Iterable[str]) -> bool:
    rel = path.relative_to(root).as_posix()
    name = path.name
    for pattern in patterns:
        if fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(rel, pattern):
            return True
    return False


def human_size(size: int) -> str:
    units = ('B', 'KB', 'MB', 'GB', 'TB')
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            if unit == 'B':
                return f'{int(value)} {unit}'
            return f'{value:.1f} {unit}'
        value /= 1024
    return f'{size} B'


def iter_children(path: Path, opts: Options) -> list[Path]:
    try:
        children = list(path.iterdir())
    except OSError:
        return []
    visible: list[Path] = []
    for child in children:
        if is_ignored(child, opts.root, opts.ignores):
            continue
        if child.is_file() and opts.max_file_size is not None:
            try:
                if child.stat().st_size > opts.max_file_size:
                    continue
            except OSError:
                pass
        visible.append(child)
    visible.sort(key=lambda p: (p.is_file(), p.name.lower()))
    return visible


def walk_tree(path: Path, prefix: str, depth: int, opts: Options, stats: Stats) -> list[str]:
    lines: list[str] = []
    if depth >= opts.max_depth:
        return lines
    children = iter_children(path, opts)
    for index, child in enumerate(children):
        last = index == len(children) - 1
        connector = '└── ' if last else '├── '
        suffix = ''
        if child.is_dir():
            stats.dirs += 1
            lines.append(f'{prefix}{connector}{child.name}/')
            next_prefix = prefix + ('    ' if last else '│   ')
            lines.extend(walk_tree(child, next_prefix, depth + 1, opts, stats))
        else:
            stats.files += 1
            try:
                size = child.stat().st_size
                stats.bytes += size
                if opts.show_sizes:
                    suffix = f' ({human_size(size)})'
            except OSError:
                stats.errors += 1
            lines.append(f'{prefix}{connector}{child.name}{suffix}')
    return lines


def render(opts: Options) -> tuple[str, Stats]:
    stats = Stats()
    resolved = opts.root.resolve()
    root_label = resolved.name or str(resolved)
    lines = [f'{root_label}/']
    lines.extend(walk_tree(opts.root, '', 0, opts, stats))
    summary = f'{stats.dirs} directories, {stats.files} files, {human_size(stats.bytes)}'
    if stats.errors:
        summary += f', {stats.errors} unreadable'
    lines.append('')
    lines.append(summary)
    return chr(10).join(lines), stats


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='dirtree', description='Print a pruned directory tree.')
    parser.add_argument('root', nargs='?', default='.', type=Path)
    parser.add_argument('--depth', type=int, default=3, help='maximum depth to descend')
    parser.add_argument('--ignore', action='append', metavar='PATTERNS', help='comma-separated names or globs')
    parser.add_argument('--max-file-size', type=int, metavar='BYTES', help='omit files larger than this')
    parser.add_argument('--no-sizes', action='store_true', help='hide per-file sizes')
    parser.add_argument('--counts-only', action='store_true', help='print summary without tree')
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.depth < 0:
        parser.error('--depth must be zero or greater')
    if args.max_file_size is not None and args.max_file_size < 0:
        parser.error('--max-file-size must be zero or greater')
    root = args.root
    if not root.exists():
        parser.error(f'root does not exist: {root}')
    if not root.is_dir():
        parser.error(f'root is not a directory: {root}')
    ignores = tuple(dict.fromkeys(parse_ignores(args.ignore) + DEFAULT_IGNORES))
    opts = Options(
        root=root,
        max_depth=args.depth,
        ignores=ignores,
        max_file_size=args.max_file_size,
        show_sizes=not args.no_sizes,
    )
    output, stats = render(opts)
    if args.counts_only:
        print(f'{stats.dirs} directories, {stats.files} files, {human_size(stats.bytes)}')
    else:
        print(output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
