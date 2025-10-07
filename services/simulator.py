from __future__ import annotations
import threading
import time
import random
from dataclasses import dataclass, asdict
from typing import Dict

@dataclass
class SensorState:
    temp_in: float
    temp_out: float
    pressure_in: float
    pressure_out: float
    flow_rate: float


class MachineSimulator:
    """
    簡易機台模擬器：
    - 以 tick 間隔更新感測值（加入雜訊）
    - 根據 setpoint 緩慢收斂（模擬控制器行為）
    """
    def __init__(self, *, tick_ms: int, initial: Dict[str, float], noise: Dict[str, float], targets: Dict[str, float]):
        self.tick_s = tick_ms / 1000.0
        self.noise = noise
        self.targets = targets
        self.state = SensorState(**initial)
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)


# ── public API ───────────────────────────────────────────────────────────
    def start(self) -> None:
        if not self._thread.is_alive():
            self._stop.clear()
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()


    def stop(self) -> None:
        self._stop.set()
        self._thread.join(timeout=1.0)


    def read_sensors(self) -> Dict:
        with self._lock:
            return asdict(self.state)


    def set_setpoints(self, *, temp_out: float | None = None, flow_rate: float | None = None) -> Dict:
            with self._lock:
                if temp_out is not None:
                    self.targets["temp_out"] = float(temp_out)
                if flow_rate is not None:
                    self.targets["flow_rate"] = float(flow_rate)
                return {"targets": dict(self.targets)}


# ── internal loop ───────────────────────────────────────────────────────
    def _loop(self) -> None:
        while not self._stop.is_set():
            with self._lock:
            # toward target (first-order lag)
                self.state.temp_out += 0.10 * (self.targets["temp_out"] - self.state.temp_out)
                self.state.flow_rate += 0.15 * (self.targets["flow_rate"] - self.state.flow_rate)


            # physics-ish coupling
                self.state.temp_in = max(self.state.temp_out + 2.5 + random.uniform(-0.1, 0.1), self.state.temp_out)
                self.state.pressure_in = 1.0 + 0.08 * self.state.flow_rate + random.uniform(-self.noise["pressure"], self.noise["pressure"])
                self.state.pressure_out = max(0.8, self.state.pressure_in - 0.5 + random.uniform(-self.noise["pressure"], self.noise["pressure"]))


            # noise
                self.state.temp_out += random.uniform(-self.noise["temp"], self.noise["temp"])
                self.state.flow_rate += random.uniform(-self.noise["flow"], self.noise["flow"]) * 0.2


            time.sleep(self.tick_s)