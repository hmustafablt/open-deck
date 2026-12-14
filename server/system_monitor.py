import subprocess
import time
import psutil


class SystemMonitor:
    def __init__(self):
        self._last_net = psutil.net_io_counters()
        self._last_time = time.monotonic()
        psutil.cpu_percent(interval=None)

    def get_metrics(self) -> dict:
        now = time.monotonic()
        elapsed = max(0.2, now - self._last_time)
        net = psutil.net_io_counters()

        down_mbps = round(((net.bytes_recv - self._last_net.bytes_recv) * 8) / (elapsed * 1_000_000), 2)
        up_mbps = round(((net.bytes_sent - self._last_net.bytes_sent) * 8) / (elapsed * 1_000_000), 2)

        self._last_net = net
        self._last_time = now

        vm = psutil.virtual_memory()
        return {
            "cpu_percent": round(psutil.cpu_percent(interval=None), 1),
            "ram_percent": round(vm.percent, 1),
            "ram_used_gb": round(vm.used / (1024 ** 3), 1),
            "ram_total_gb": round(vm.total / (1024 ** 3), 1),
            "net_down_mbps": max(0.0, down_mbps),
            "net_up_mbps": max(0.0, up_mbps),
            "gpu_temp_c": self._get_gpu_temp(),
        }

    def _get_gpu_temp(self):
        try:
            out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                text=True,
                timeout=1.0,
                stderr=subprocess.DEVNULL,
            ).strip()
            first_line = out.splitlines()[0].strip() if out else ""
            return float(first_line) if first_line else None
        except Exception:
            return None

    def get_processes(self, limit: int = 35) -> list[dict]:
        procs = []
        for p in psutil.process_iter(["pid", "name", "memory_percent", "cpu_percent"]):
            try:
                info = p.info
                name = info.get("name") or ""
                if not name:
                    continue
                procs.append({
                    "pid": info["pid"],
                    "name": name,
                    "ram_percent": round(float(info.get("memory_percent") or 0.0), 1),
                    "cpu_percent": round(float(info.get("cpu_percent") or 0.0), 1),
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        procs.sort(key=lambda x: (x["ram_percent"], x["cpu_percent"]), reverse=True)
        return procs[:limit]

    def kill_process(self, pid: int) -> dict:
        try:
            proc = psutil.Process(int(pid))
            proc_name = proc.name()
            proc.terminate()
            try:
                proc.wait(timeout=2.0)
            except psutil.TimeoutExpired:
                proc.kill()
            return {"ok": True, "message": f"{proc_name} ({pid}) sonlandırıldı."}
        except psutil.NoSuchProcess:
            return {"ok": False, "message": f"PID {pid} bulunamadı."}
        except psutil.AccessDenied:
            return {"ok": False, "message": f"PID {pid} için yetki yetersiz (Yönetici gerekebilir)."}
        except Exception as e:
            return {"ok": False, "message": str(e)}