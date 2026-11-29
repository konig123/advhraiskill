#!/usr/bin/env python3
"""Print OS, RAM, and rough Ollama model-size guidance for class installs."""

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


def recommend(ram_gb):
    if ram_gb is None:
        return {
            "max_comfortable_class": "Ask for RAM before pulling a large model.",
            "example_tags": None,
            "warn_above_params": None,
            "note": "This script could not read memory.",
        }
    if ram_gb < 8:
        return {
            "max_comfortable_class": "Under 8 GB: use 1.5B–3B tags only (for example deepseek-r1:1.5b, qwen2.5:0.5b).",
            "example_tags": ["deepseek-r1:1.5b", "qwen2.5:0.5b", "gemma3:1b"],
            "warn_above_params": "7B",
            "note": "Close other heavy apps before pull and run.",
        }
    if ram_gb < 16:
        return {
            "max_comfortable_class": "8–15 GB: 7B–8B tags are OK; 14B is tight.",
            "example_tags": ["qwen2.5:7b", "llama3.2:3b"],
            "warn_above_params": "14B",
            "note": None,
        }
    if ram_gb < 24:
        return {
            "max_comfortable_class": "16–23 GB: 7B–8B default; 14B if other apps are closed.",
            "example_tags": ["qwen2.5:7b", "qwen2.5:14b"],
            "warn_above_params": "32B",
            "note": None,
        }
    if ram_gb < 32:
        return {
            "max_comfortable_class": "24–31 GB: 14B tags are comfortable; 32B only with care.",
            "example_tags": ["qwen2.5:14b", "qwen2.5:7b"],
            "warn_above_params": "70B",
            "note": None,
        }
    if ram_gb < 48:
        return {
            "max_comfortable_class": "32–47 GB: 14B daily; 32B possible for short prompts.",
            "example_tags": ["qwen2.5:14b", "qwen2.5:32b"],
            "warn_above_params": "70B",
            "note": None,
        }
    return {
        "max_comfortable_class": "48 GB+: 32B tags are reasonable; 70B still needs aggressive quant.",
        "example_tags": ["qwen2.5:32b", "qwen2.5:14b"],
        "warn_above_params": None,
        "note": None,
    }


def main():
    raw = ram_bytes()
    ram_gb_exact = (raw / (1024**3)) if raw else None
    ram_gb = math.floor(ram_gb_exact) if ram_gb_exact is not None else None
    system = platform.system()
    print(
        json.dumps(
            {
                "os": os_label(),
                "system": system,
                "machine": platform.machine(),
                "cpu": cpu_brand(),
                "ram_gb": ram_gb,
                "ram_gb_exact": round(ram_gb_exact, 2) if ram_gb_exact is not None else None,
                "recommendation": recommend(ram_gb),
                "ollama_test_commands": [
                    "ollama list",
                    'ollama run <tag> "Reply with exactly: OK"',
                    'curl -s http://127.0.0.1:11434/api/generate -d \'{"model":"<tag>","prompt":"Say hello in one sentence.","stream":false}\'',
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()