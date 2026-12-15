"""Read-only local observations. Resource measurements are host-wide."""
import os
from pathlib import Path
import platform
import shutil
import subprocess
from threading import Event, Thread
from time import monotonic


def query(*args):
    try:
        return subprocess.check_output(args, stderr=subprocess.DEVNULL, text=True, timeout=10).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def gpu(fields):
    return query("nvidia-smi", "-i", os.getenv("DEXTER_GPU", "0"), "--query-gpu=" + fields,
                 "--format=csv,noheader,nounits")


def doctor(cpu):
    tools = ("bash", "podman", "systemd-run", "systemctl", "devbox", "git", "node", "npm",
             "rustup", "cargo", "wasm-bindgen", "wasm-opt", "nvidia-smi", "nvidia-ctk")
    found = {name: shutil.which(name) for name in tools}
    try:
        distro = platform.freedesktop_os_release().get("PRETTY_NAME")
    except (OSError, AttributeError):
        distro = platform.system()
    return dict(os=distro, kernel=platform.release(), cpu_count=os.cpu_count(),
                cpu_topology=topology(),
                ram_mib=os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") // 2**20,
                disk_home_free_gib=shutil.disk_usage(Path.home()).free // 2**30,
                python=platform.python_version(), tools=found, podman=query("podman", "--version"),
                rootless_cgroups=query("podman", "info", "--format",
                                       "{{.Host.Security.Rootless}} {{.Host.CgroupsVersion}}"),
                user_systemd=query("systemctl", "--user", "show", "--property=Version"),
                gpu=None if cpu else gpu("name,driver_version,memory.total,memory.free,utilization.gpu"))


def topology():
    lines = query("lscpu", "-p=SOCKET,CORE,NODE")
    if not lines:
        return None
    ids = [row.split(",") for row in lines.splitlines() if row and not row.startswith("#")]
    return {key: len({item[n] for item in ids if len(item) > n and item[n]})
            for n, key in enumerate(("sockets", "cores", "numa_nodes"))}


class Samples:
    def __init__(self, with_gpu):
        self.with_gpu = with_gpu
        self.stop = Event()
        self.thread = Thread(target=self.loop, daemon=True)
        self.rows = []
        self.previous = None
        self.phase = "before"
        self.start = monotonic()

    def sample(self):
        row = dict(seconds=round(monotonic() - self.start, 2), phase=self.phase)
        try:
            mem = Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]
            row["available_mib"] = int(mem) // 1024
            ticks = list(map(int, Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
            total, idle = sum(ticks), sum(ticks[3:5])
            if self.previous and total > self.previous[0]:
                row["cpu_pct"] = round(100 * (1 - (idle - self.previous[1]) / (total - self.previous[0])), 2)
            self.previous = total, idle
        except (OSError, IndexError, ValueError):
            pass
        if self.with_gpu:
            try:
                used, load = map(int, (gpu("memory.used,utilization.gpu") or "").split(","))
                row.update(vram_mib=used, gpu_pct=load)
            except ValueError:
                pass
        self.rows.append(row)

    def loop(self):
        while not self.stop.wait(5):
            self.sample()

    def finish(self):
        self.stop.set()
        self.thread.join()
        self.phase = "after"
        self.sample()
        result = dict(before=self.rows[0], after=self.rows[-1], samples=len(self.rows))
        for key in ("available_mib", "cpu_pct", "vram_mib", "gpu_pct"):
            values = [r[key] for r in self.rows if key in r]
            if values:
                result[key] = dict(min=min(values), max=max(values))
        return result
