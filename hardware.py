
import platform
import subprocess
import re


def run_safe_command(command):
    """Run only predefined read-only hardware commands."""

    allowed_commands = {
        "lscpu": ["lscpu"],
        "free": ["free", "-h"],
        "lsblk": ["lsblk", "-o", "NAME,SIZE,TYPE,MOUNTPOINT"],
        "lspci": ["lspci"],
    }

    if command not in allowed_commands:
        return {"error": "Command is not allowed"}

    try:
        result = subprocess.run(
            allowed_commands[command],
            capture_output=True,
            text=True,
            timeout=10,
            check=True
        )

        return {"data": result.stdout.strip()}

    except subprocess.TimeoutExpired:
        return {"error": "Command timed out"}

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

    output = result["data"]

    model = re.search(r"Model name:\s*(.+)", output)
    cores = re.search(r"Core\(s\) per socket:\s*(\d+)", output)
    sockets = re.search(r"Socket\(s\):\s*(\d+)", output)
    threads = re.search(r"CPU\(s\):\s*(\d+)", output)

    physical_cores = None

    if cores and sockets:
        physical_cores = (
            int(cores.group(1)) * int(sockets.group(1))
        )

    return {
        "model": model.group(1).strip() if model else "Unknown",
        "cores": physical_cores,
        "threads": int(threads.group(1)) if threads else None
    }


def get_ram_info():
    result = run_safe_command("free")

    if "error" in result:
        return result

    return {"raw_output": result["data"]}


def get_storage_info():
    result = run_safe_command("lsblk")

    if "error" in result:
        return result

    return {"raw_output": result["data"]}


def get_gpu_info():
    result = run_safe_command("lspci")

    if "error" in result:
        return result

    gpu_lines = [
        line
        for line in result["data"].splitlines()
        if re.search(
            r"VGA|3D controller|Display controller",
            line,
            re.I
        )
    ]

    return {
        "devices": gpu_lines or ["No GPU information available"]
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
