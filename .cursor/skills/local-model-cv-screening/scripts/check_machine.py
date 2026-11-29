#!/usr/bin/env python3
"""Print this computer's OS, RAM, and a local-model suggestion for CV screening."""

import json
import math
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


def is_apple_silicon():
    return platform.system() == "Darwin" and platform.machine().lower() in ("arm64", "aarch64")


def pick_mlx_model(ram_gb):
    if ram_gb is None or ram_gb < 8:
        return None
    if ram_gb < 24:
        return "mlx-community/Qwen2.5-7B-Instruct-4bit"
    if ram_gb < 32:
        return "mlx-community/Qwen2.5-14B-Instruct-4bit"
    if ram_gb < 48:
        return "mlx-community/Qwen2.5-14B-Instruct-4bit"
    return "mlx-community/Qwen2.5-14B-Instruct-4bit"


def pick_ollama_model(ram_gb):
    if ram_gb is None or ram_gb < 8:
        return None
    if ram_gb < 24:
        return "qwen2.5:7b"
    return "qwen2.5:14b"


def recommend(ram_gb, system, apple_silicon):
    if ram_gb is None:
        return {
            "model": "Ask for RAM before choosing.",
            "quant": None,
            "runtime": None,
            "mlx_model": None,
            "ollama_model": None,
            "reason": "This script could not read memory.",
        }
    if ram_gb < 8:
        model = "Do not host a 14B model. Use the cloud API option in the platform, or a 3B demo model only."
        quant = None
    elif ram_gb < 16:
        model = "7B or 8B instruct"
        quant = "Q4_K_M or Q5_K_M"
    elif ram_gb < 24:
        model = "7B or 8B instruct as the default. 14B instruct Q4 only with other heavy apps closed."
        quant = "Q5_K_M for 7B/8B, Q4_K_M for 14B"
    elif ram_gb < 32:
        model = "14B instruct for CV screening. Keep 7B instruct as the fast fallback."
        quant = "Q4_K_M"
    elif ram_gb < 48:
        model = "14B instruct Q4 is comfortable. 32B Q4 is possible, but tight for long CVs."
        quant = "Q4_K_M"
    else:
        model = "32B instruct Q4 can be the daily model. Use 14B when speed matters more."
        quant = "Q4_K_M"

    mlx_model = pick_mlx_model(ram_gb)
    ollama_model = pick_ollama_model(ram_gb)

    if system == "Darwin" and not apple_silicon:
        runtime = (
            "Intel Mac: skip MLX. Use Ollama or LM Studio. "
            "Set LOCAL_MLX_URL to the server base (Ollama: http://localhost:11434/v1; "
            "LM Studio default: http://localhost:1234/v1)."
        )
    elif system == "Darwin":
        runtime = (
            "Try Ollama first with an instruct tag. If Metal fails on every model, switch to MLX on Apple Silicon. "
            "The screening platform calls the local server at http://localhost:8080 unless LOCAL_MLX_URL is set."
        )
    elif system == "Windows":
        runtime = (
            "Install Ollama or LM Studio with winget. Use instruct models, not reasoning-first R1 tags, for screening. "
            "LM Studio default is http://localhost:1234/v1 — set LOCAL_MLX_URL. "
            "Ollama: http://localhost:11434/v1."
        )
    else:
        runtime = (
            "Use Ollama with an instruct model, then set LOCAL_MLX_URL to its OpenAI-compatible base. "
            "MLX is not used on Linux in this lesson."
        )

    return {
        "model": model,
        "quant": quant,
        "runtime": runtime,
        "mlx_model": mlx_model,
        "ollama_model": ollama_model,
        "avoid": (
            "70B is not a fit under 48 GB. 32B is a poor daily driver on 24 GB. "
            "Do not use DeepSeek R1 / reasoning-first models for platform screening — they often "
            "skip strict JSON and break analyse-cv."
        ),
    }


def main():
    raw = ram_bytes()
    ram_gb_exact = (raw / (1024**3)) if raw else None
    # Floor so 7.9 GB is treated as 7 GB (under-8 path), not rounded up to 8.
    ram_gb = math.floor(ram_gb_exact) if ram_gb_exact is not None else None
    system = platform.system()
    apple_silicon = is_apple_silicon()
    print(
        json.dumps(
            {
                "os": os_label(),
                "system": system,
                "machine": platform.machine(),
                "apple_silicon": apple_silicon,
                "cpu": cpu_brand(),
                "ram_gb": ram_gb,
                "ram_gb_exact": round(ram_gb_exact, 2) if ram_gb_exact is not None else None,
                "recommendation": recommend(ram_gb, system, apple_silicon),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()