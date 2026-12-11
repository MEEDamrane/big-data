#!/usr/bin/env python3
"""Read-only SmartCRM host environment report."""
from __future__ import annotations

import json
import os
import platform
import shutil
import socket
import subprocess
from pathlib import Path

try:
    import psutil
except ImportError:
    psutil = None

PORTS = [55432, 7077, 8080, 8083, 8085, 9000, 9001, 9092]


def command_output(command: list[str]) -> str:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=15, check=False)
        return (result.stdout or result.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unavailable: {exc}"


def port_available(port: int) -> bool:
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def main() -> int:
    disk = shutil.disk_usage(Path.cwd())
    memory_gb = round(psutil.virtual_memory().total / 1024**3, 2) if psutil else None
    report = {
        "os": platform.platform(),
        "architecture": platform.machine(),
        "logical_cpus": os.cpu_count(),
        "memory_gb": memory_gb,
        "disk_free_gb": round(disk.free / 1024**3, 2),
        "recommended_profile": "32gb" if memory_gb and memory_gb >= 28 else "16gb",
        "tools": {
            name: {"path": shutil.which(name), "version": command_output(version_cmd)}
            for name, version_cmd in {
                "docker": ["docker", "--version"],
                "compose": ["docker", "compose", "version"],
                "python": ["python", "--version"],
                "java": ["java", "-version"],
                "git": ["git", "--version"],
                "wsl": ["wsl", "--status"],
            }.items()
        },
        "ports": {str(port): "available" if port_available(port) else "in-use" for port in PORTS},
        "docker_info": command_output(["docker", "info", "--format", "{{.ServerVersion}}"]),
        "docker_services": command_output(["docker", "ps", "--format", "{{.Names}}|{{.Image}}|{{.Ports}}"]),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

