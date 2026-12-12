import json
import platform
import re
import subprocess


ALLOWED_COMMANDS = {
    "lscpu": ["lscpu"],
    "free": ["free", "-b"],
    "lsblk": [
        "lsblk",
        "--json",
        "-o",
        "NAME,SIZE,TYPE,MOUNTPOINT,MODEL,TRAN"
    ],
    "lspci": ["lspci"],
}


def run_safe_command(command):
    """Execute only predefined read-only hardware commands."""

    if command not in ALLOWED_COMMANDS:
        return {"error": "Command is not allowed"}

    try:
        result = subprocess.run(
            ALLOWED_COMMANDS[command],
            capture_output=True,
            text=True,
            timeout=10,
            check=True
        )

        return {"data": result.stdout.strip()}

    except subprocess.TimeoutExpired:
        return {"error": f"{command} command timed out"}

    except subprocess.CalledProcessError:
        return {"error": f"{command} execution failed"}

    except FileNotFoundError:
        return {"error": f"{command} is not installed"}

    except OSError:
        return {"error": "Unable to execute system command"}


def get_cpu_info():
    result = run_safe_command("lscpu")

    if "error" in result:
        return result

    cpu_data = {}

    for line in result["data"].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            cpu_data[key.strip()] = value.strip()

    try:
        cores_per_socket = int(
            cpu_data.get("Core(s) per socket", 0)
        )
        sockets = int(cpu_data.get("Socket(s)", 0))

        physical_cores = (
            cores_per_socket * sockets
            if cores_per_socket and sockets
            else None
        )

        threads = int(cpu_data["CPU(s)"])

    except (ValueError, KeyError):
        physical_cores = None
        threads = None

    return {
        "model": (
            cpu_data.get("Model name")
            or cpu_data.get("BIOS Model name")
            or "Unknown"
        ),
        "architecture": cpu_data.get("Architecture", "Unknown"),
        "physical_cores": physical_cores,
        "threads": threads,
        "vendor": cpu_data.get("Vendor ID", "Unknown")
    }


def get_ram_info():
    result = run_safe_command("free")

    if "error" in result:
        return result

    lines = result["data"].splitlines()

    for line in lines:
        parts = line.split()

        if parts and parts[0] == "Mem:" and len(parts) >= 7:
            try:
                return {
                    "total_bytes": int(parts[1]),
                    "used_bytes": int(parts[2]),
                    "free_bytes": int(parts[3]),
                    "shared_bytes": int(parts[4]),
                    "buff_cache_bytes": int(parts[5]),
                    "available_bytes": int(parts[6])
                }
            except ValueError:
                return {"error": "Unable to parse RAM information"}

    return {"error": "RAM information not found"}


def get_storage_info():
    result = run_safe_command("lsblk")

    if "error" in result:
        return result

    try:
        data = json.loads(result["data"])
        devices = []

        def extract_devices(device_list):
            for device in device_list:
                devices.append({
                    "name": device.get("name"),
                    "size": device.get("size"),
                    "type": device.get("type"),
                    "mountpoint": device.get("mountpoint"),
                    "model": device.get("model"),
                    "transport": device.get("tran")
                })

                extract_devices(device.get("children", []))

        extract_devices(data.get("blockdevices", []))

        return {"devices": devices}

    except (json.JSONDecodeError, TypeError):
        return {"error": "Unable to parse storage information"}


def get_gpu_info():
    result = run_safe_command("lspci")

    if "error" in result:
        return result

    gpu_lines = [
        line.strip()
        for line in result["data"].splitlines()
        if re.search(
            r"VGA compatible controller|3D controller|Display controller",
            line,
            re.I
        )
    ]

    return {
        "devices": gpu_lines,
        "detected": bool(gpu_lines)
    }


def get_all_hardware():
    return {
        "system": {
            "os": platform.system(),
            "release": platform.release(),
            "architecture": platform.machine()
        },
        "cpu": get_cpu_info(),
        "ram": get_ram_info(),
        "storage": get_storage_info(),
        "gpu": get_gpu_info()
    }
