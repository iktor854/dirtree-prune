# dirtree-prune

Print a directory tree without dragging in ignored caches, dependency folders, or oversized files.

## Quick start

```sh
python -m src.dirtree . --depth 3 --ignore .git,node_modules --max-file-size 1000000
```

```text
dirtree-prune/
├── README.md (2.1 KB)
├── pyproject.toml (290 B)
├── src/
│   └── dirtree.py (5.9 KB)
└── tests/
    └── test_dirtree.py (3.4 KB)

2 directories, 4 files, 11.7 KB
```

## What gets pruned

- Names and relative paths are matched with shell-style globs.
- `--ignore` accepts comma-separated patterns and can be repeated.
- Built-in ignores cover `.git`, `__pycache__`, `node_modules`, and similar cache folders.
- `--max-file-size` drops files above the byte limit; directories are still walked.
- `--depth` counts from the root directory as zero.

## Flags

| Flag | Default | Purpose |
| --- | --- | --- |
| `--depth N` | `3` | Descend at most N levels below the root. |
| `--ignore PATTERNS` | built-ins | Comma-separated names or globs to skip. |
| `--max-file-size BYTES` | off | Hide files larger than this size. |
| `--no-sizes` | off | Omit per-file size suffixes. |
| `--counts-only` | off | Print only the summary line. |

## Output

Tree connectors are plain UTF-8. Sizes use binary units (`B`, `KB`, `MB`) and are rounded to one decimal place above bytes. The final line always reports directory count, file count, and total bytes of visible files.

A file that cannot be read is counted in the summary as unreadable but does not stop the walk.

## Common runs

Audit a home directory without hidden state:

```sh
python -m src.dirtree ~ --depth 2 --ignore .git,.cache,node_modules
```

Check a release folder with a hard size cap:

```sh
python -m src.dirtree dist --depth 4 --max-file-size 500000 --counts-only
```

## Development

```sh
git clone https://github.com/iktor854/dirtree-prune.git
cd dirtree-prune
python -m unittest discover -s tests
```

The package uses only the Python standard library. `src/dirtree.py` is the whole implementation; `tests/test_dirtree.py` covers parsing, pruning, depth, size, and the counts-only path.

## Caveats

- Directory sizes are not summed; only visible file bytes count toward the total.
- Symlinked directories are listed but not followed.
- Ignore globs match basenames and root-relative paths, not absolute paths.

Exit code is zero on a successful walk. Bad flags and missing roots exit with argparse's status 2.
