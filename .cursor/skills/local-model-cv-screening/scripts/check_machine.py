#!/usr/bin/env python3
"""Print this computer's OS, RAM, and a local-model suggestion for CV screening."""

import json
import platform
import subprocess


def ram_bytes():
    system = platform.system()
    try:
        if system == "Darwin":
            out = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip()
            return int(out)
        if system == "Linux":
            with open("/proc/meminfo", encoding="utf-8") as handle:
                for line in handle:
                    if line.startswith("MemTotal:"):
                        return int(line.split()[1]) * 1024
        if system == "Windows":
            out = subprocess.check_output(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory",
                ],
                text=True,
            ).strip()
            return int(out)
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None
    return None


def cpu_brand():
    if platform.system() == "Darwin":
        try:
            return subprocess.check_output(
                ["sysctl", "-n", "machdep.cpu.brand_string"], text=True
            ).strip()
        except (OSError, subprocess.CalledProcessError):
            return platform.machine()
    return platform.processor() or platform.machine()


def os_label():
    if platform.system() == "Darwin":
        try:
            name = subprocess.check_output(["sw_vers", "-productName"], text=True).strip()
            ver = subprocess.check_output(["sw_vers", "-productVersion"], text=True).strip()
            return f"{name} {ver}"
        except (OSError, subprocess.CalledProcessError):
            return platform.platform()
    return platform.platform()


def recommend(ram_gb, system):
    if ram_gb is None:
        return {
            "model": "Ask for RAM before choosing.",
            "quant": None,
            "runtime": None,
            "reason": "This script could not read memory.",
        }
    if ram_gb < 8:
        model = "Do not host a 14B model. Use the cloud API option in the platform, or a 3B demo model only."
        quant = None
    elif ram_gb < 16:
        model = "7B or 8B instruct"
        quant = "Q4_K_M or Q5_K_M"
    elif ram_gb < 24:
        model = "7B or 8B as the default. 14B Q4 only with other heavy apps closed."
        quant = "Q5_K_M for 7B/8B, Q4_K_M for 14B"
    elif ram_gb < 32:
        model = "14B instruct for CV screening. Keep a 7B or 8B model as the fast fallback."
        quant = "Q4_K_M"
    elif ram_gb < 48:
        model = "14B Q4 is comfortable. 32B Q4 is possible, but tight for long CVs."
        quant = "Q4_K_M"
    else:
        model = "32B Q4 can be the daily model. Use 14B when speed matters more."
        quant = "Q4_K_M"

    if system == "Darwin":
        runtime = "Try Ollama first. If Metal fails on every model, switch to MLX. The screening platform calls MLX at http://localhost:8080."
    elif system == "Windows":
        runtime = "Install Ollama or LM Studio with winget. The platform local option expects an OpenAI-compatible server. LM Studio can use port 8080. Ollama's compatible API is http://localhost:11434/v1 — set LOCAL_MLX_URL to that base."
    else:
        runtime = "Use Ollama, then point LOCAL_MLX_URL at its OpenAI-compatible base."

    return {
        "model": model,
        "quant": quant,
        "runtime": runtime,
        "avoid": "70B is not a fit under 48 GB. 32B is a poor daily driver on 24 GB.",
    }


def main():
    raw = ram_bytes()
    ram_gb = round(raw / (1024**3)) if raw else None
    system = platform.system()
    print(
        json.dumps(
            {
                "os": os_label(),
                "system": system,
                "machine": platform.machine(),
                "cpu": cpu_brand(),
                "ram_gb": ram_gb,
                "recommendation": recommend(ram_gb, system),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
