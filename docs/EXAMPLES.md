# Task examples

## Release folder audit

Run against a build output folder and keep only the summary:

```sh
python -m src.dirtree dist --depth 3 --max-file-size 500000 --counts-only
```

Expected shape:

```text
4 directories, 19 files, 2.8 MB
```

## Home directory scan

Skip hidden state and dependency caches:

```sh
python -m src.dirtree ~ --depth 2 --ignore .git,.cache,node_modules
```

## Repeated ignore flags

The flag can be repeated when a wrapper script builds it up:

```sh
python -m src.dirtree . --ignore .git --ignore '*.pyc' --ignore node_modules
```

## Cron job usage

Keep output small in scheduled jobs:

```sh
cd /srv/app && python -m src.dirtree . --depth 2 --counts-only >> /var/log/app-tree.log
```

The summary line is stable enough for log diffing, while the full tree is better for interactive checks.
