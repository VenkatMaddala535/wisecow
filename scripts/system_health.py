#!/usr/bin/env python3
"""Check CPU, memory, disk and process count, and alert when a limit is crossed."""
import argparse
import logging
import os
import shutil
import sys
import time


def cpu_times():
    with open("/proc/stat") as f:
        values = [int(v) for v in f.readline().split()[1:9]]
    idle = values[3] + values[4]  # idle + iowait
    return idle, sum(values)


def cpu_percent(interval=1.0):
    idle1, total1 = cpu_times()
    time.sleep(interval)
    idle2, total2 = cpu_times()
    total = total2 - total1
    return 100.0 * (total - (idle2 - idle1)) / total if total else 0.0


def memory_percent():
    info = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, value = line.split(":")
            info[key] = int(value.split()[0])
    return 100.0 * (info["MemTotal"] - info["MemAvailable"]) / info["MemTotal"]


def disk_percent(path):
    usage = shutil.disk_usage(path)
    return 100.0 * usage.used / (usage.used + usage.free)


def process_count():
    return sum(name.isdigit() for name in os.listdir("/proc"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cpu", type=float, default=80, help="CPU limit in %%")
    p.add_argument("--memory", type=float, default=80, help="memory limit in %%")
    p.add_argument("--disk", type=float, default=80, help="disk limit in %%")
    p.add_argument("--processes", type=int, default=1000, help="process limit")
    p.add_argument("--path", default="/", help="path whose disk is checked")
    p.add_argument("--log", default="system_health.log", help="log file")
    args = p.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(args.log)],
    )

    checks = [
        ("CPU usage", cpu_percent(), args.cpu, "%"),
        ("Memory usage", memory_percent(), args.memory, "%"),
        (f"Disk usage ({args.path})", disk_percent(args.path), args.disk, "%"),
        ("Running processes", process_count(), args.processes, ""),
    ]

    alerts = 0
    for name, value, limit, unit in checks:
        if value > limit:
            alerts += 1
            logging.warning("ALERT %s: %.0f%s (limit %.0f%s)", name, value, unit, limit, unit)
        else:
            logging.info("OK %s: %.0f%s (limit %.0f%s)", name, value, unit, limit, unit)
    return 1 if alerts else 0


if __name__ == "__main__":
    sys.exit(main())
