# PySentinel: System Health Snapshot (Week 1)

A command-line Python script that reports the health of a folder and the disk it is on. Built during my Python Engineering internship at SkillMe.

## Features

- Total, used and free disk space
- Folder size, including subfolders
- Top 5 largest files
- File count by extension (top 10)
- One summary line per successful run, appended to `health_log.txt`
- Friendly messages for missing or unreadable folders

## Requirements

Python 3.8 or newer. No packages to install.

## Usage

```bash
python monitor.py
```

Type a folder path, or press Enter to scan the current folder.

## Tests

```bash
python -m unittest -v
```

## How it works

| Function | Purpose |
|---|---|
| `disk_usage(path)` | Disk space in GB, using `shutil` |
| `folder_size(path)` | Adds up file sizes found with `os.walk` |
| `largest_files(path, n)` | Returns `(size, filepath)` tuples, largest first |
| `count_extensions(path)` | Counts files by type |
| `human_size(num_bytes)` | Formats bytes as KB, MB, GB or TB |

## Notes

- Links and files that cannot be read are skipped, so totals may differ slightly from your file manager.
- Sizes use 1 KB = 1024 bytes.
- The folder is walked once for each check, which keeps the functions independent but is slower on very large folders.
