"""PySentinel, Week 1: System Health Snapshot.

Reports disk space, folder size, the largest files and file types for a folder,
then appends a one-line summary to health_log.txt.
Uses only the Python standard library.
"""

import heapq
import os
import shutil
import sys
from collections import Counter
from datetime import datetime

BYTES_PER_GB = 1024 ** 3
TOP_N = 5
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "health_log.txt")


def iter_files(path):
    """Yield (size_in_bytes, filepath) for every readable file under path.

    Links are skipped so nothing is counted through a shortcut. Files that
    cannot be read (locked, protected or just deleted) are skipped too.
    """
    for root, _dirs, names in os.walk(path):
        for name in names:
            filepath = os.path.join(root, name)
            try:
                if os.path.islink(filepath):
                    continue
                size = os.path.getsize(filepath)
            except OSError:  # includes PermissionError
                continue
            yield size, filepath


def disk_usage(path):
    """Return (total, used, free) space, in GB, of the disk that holds path."""
    usage = shutil.disk_usage(path)
    return tuple(value / BYTES_PER_GB for value in usage)


def folder_size(path):
    """Return the combined size, in bytes, of all files under path."""
    return sum(size for size, _filepath in iter_files(path))


def largest_files(path, n):
    """Return the n biggest files as (size, filepath) tuples, largest first."""
    return heapq.nlargest(n, iter_files(path))


def count_extensions(path):
    """Return a Counter of file extensions under path, ignoring letter case."""
    return Counter(
        os.path.splitext(filepath)[1].lower() or "(no extension)"
        for _size, filepath in iter_files(path)
    )


def human_size(num_bytes):
    """Turn a byte count into readable text, e.g. 5242880 -> '5.0 MB'."""
    size = num_bytes / 1024
    for unit in ("KB", "MB", "GB"):
        if round(size, 1) < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def build_report(folder, timestamp, disk, total_bytes, biggest, extensions):
    """Return the full health report as one printable string."""
    total, used, free = disk
    line = "=" * 60
    rows = [
        line,
        "SYSTEM HEALTH SNAPSHOT",
        f"Time   : {timestamp}",
        f"Folder : {folder}",
        line,
        "",
        "DISK SPACE",
        f"  Total : {total:.1f} GB",
        f"  Used  : {used:.1f} GB",
        f"  Free  : {free:.1f} GB ({free / total:.1%})",
        "",
        "FOLDER SIZE",
        f"  {human_size(total_bytes)} in {sum(extensions.values())} files",
        "",
        f"TOP {TOP_N} LARGEST FILES",
    ]
    for rank, (size, filepath) in enumerate(biggest, start=1):
        rows.append(f"  {rank}. {human_size(size):>10}  {os.path.relpath(filepath, folder)}")
    if not biggest:
        rows.append("  No files found.")

    rows += ["", "FILES BY EXTENSION (top 10)"]
    for extension, count in extensions.most_common(10):
        rows.append(f"  {count:>6}  {extension}")
    if not extensions:
        rows.append("  No files found.")
    rows.append(line)
    return "\n".join(rows)


def append_log(log_file, timestamp, free_percent, total_bytes, folder):
    """Add exactly one summary line to the log, keeping older lines."""
    with open(log_file, "a", encoding="utf-8", errors="replace") as log:
        log.write(
            f"{timestamp} | free disk: {free_percent:.1f}% | "
            f"folder size: {human_size(total_bytes)} | folder: {folder}\n"
        )


def ask_folder():
    """Ask which folder to scan. Pressing Enter means the current folder."""
    answer = input("Folder to scan (press Enter for current folder): ")
    # Windows "Copy as path" wraps the path in quotes, so remove them.
    answer = answer.strip().strip('"')
    return os.path.abspath(os.path.expanduser(answer or "."))


def main():
    """Run one health check. Return 0 on success and 1 on failure."""
    # Avoid a crash on file names the terminal cannot display.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    try:
        folder = ask_folder()
        if not os.path.isdir(folder):
            print(f"Sorry, I couldn't find a folder at: {folder}")
            print("Please check the path and run the script again.")
            return 1

        os.listdir(folder)  # fail early if the folder itself is locked
        print("Scanning, please wait...")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        disk = disk_usage(folder)
        total_bytes = folder_size(folder)
        biggest = largest_files(folder, TOP_N)
        extensions = count_extensions(folder)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return 1
    except OSError as error:
        print(f"Sorry, that folder could not be read: {error}")
        return 1

    print(build_report(folder, timestamp, disk, total_bytes, biggest, extensions))

    total, _used, free = disk
    try:
        append_log(LOG_FILE, timestamp, free / total * 100, total_bytes, folder)
    except OSError as error:
        print(f"The report is complete, but the log could not be saved: {error}")
        return 1
    print(f"Summary saved to {LOG_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
