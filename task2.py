"""Завдання 2. Порівняння HyperLogLog із точним підрахунком унікальних IP."""

import math
import os
import re
import time
from typing import Iterator, List

try:
    import mmh3

    def _hash32(data: str) -> int:
        return mmh3.hash(data, 0, signed=False)

except ImportError:
    import hashlib

    def _hash32(data: str) -> int:
        return int.from_bytes(hashlib.sha1(data.encode("utf-8")).digest()[:4], "big")


class HyperLogLog:
    _BITS = 32

    def __init__(self, p: int = 14) -> None:
        if not 4 <= p <= 16:
            raise ValueError("p має бути в діапазоні [4, 16]")
        self.p = p
        self.m = 1 << p
        self.registers = bytearray(self.m)
        self.alpha = self._alpha(self.m)

    @staticmethod
    def _alpha(m: int) -> float:
        if m == 16:
            return 0.673
        if m == 32:
            return 0.697
        if m == 64:
            return 0.709
        return 0.7213 / (1.0 + 1.079 / m)

    def add(self, item: object) -> None:
        x = _hash32(str(item))
        j = x >> (self._BITS - self.p)
        w = x & ((1 << (self._BITS - self.p)) - 1)
        rho = self._rho(w, self._BITS - self.p)
        if rho > self.registers[j]:
            self.registers[j] = rho

    @staticmethod
    def _rho(w: int, max_bits: int) -> int:
        if w == 0:
            return max_bits + 1
        return max_bits - w.bit_length() + 1

    def count(self) -> float:
        m = self.m
        z = sum(2.0 ** (-r) for r in self.registers)
        estimate = self.alpha * m * m / z

        if estimate <= 2.5 * m:
            zeros = self.registers.count(0)
            if zeros:
                estimate = m * math.log(m / zeros)
        elif estimate > (1 << 32) / 30.0:
            estimate = -(1 << 32) * math.log(1.0 - estimate / (1 << 32))

        return estimate


_IPV4_RE = re.compile(r"(?<!\d)(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?!\d)")


def extract_ip(line: str) -> str | None:
    match = _IPV4_RE.search(line)
    if not match:
        return None
    octets = match.groups()
    if any(int(o) > 255 for o in octets):
        return None
    return ".".join(str(int(o)) for o in octets)


def iter_ips(path: str) -> Iterator[str]:
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            ip = extract_ip(line)
            if ip is not None:
                yield ip


def load_ips(path: str) -> List[str]:
    return list(iter_ips(path))


def exact_count(ips: List[str]) -> int:
    return len(set(ips))


def hyperloglog_count(ips: List[str], p: int = 14) -> float:
    hll = HyperLogLog(p=p)
    for ip in ips:
        hll.add(ip)
    return hll.count()


def print_results_table(
    exact_value: float, exact_time: float, hll_value: float, hll_time: float
) -> None:
    columns = ["Точний підрахунок", "HyperLogLog"]
    index = ["Унікальні елементи", "Час виконання (сек.)"]
    data = {
        columns[0]: [f"{float(exact_value):.1f}", f"{exact_time:.4f}"],
        columns[1]: [f"{float(hll_value):.1f}", f"{hll_time:.4f}"],
    }

    print("\nРезультати порівняння:")
    try:
        import pandas as pd

        df = pd.DataFrame(data, index=index)
        print(df.to_string(justify="right"))
    except ImportError:
        width = max(len(s) for s in index) + 2
        print(" " * width + "".join(f"{c:>20}" for c in columns))
        for row, name in enumerate(index):
            cells = "".join(f"{data[c][row]:>20}" for c in columns)
            print(f"{name:<{width}}{cells}")


LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lms-stage-access.log")


def main() -> None:
    if not os.path.exists(LOG_PATH):
        print("Лог-файл не знайдено — генерую синтетичний для демонстрації...")
        from generate_log import generate_log

        generate_log(LOG_PATH, num_lines=100_000, num_unique_ips=20_000)

    print(f"Завантаження даних з '{os.path.basename(LOG_PATH)}'...")
    ips = load_ips(LOG_PATH)
    print(f"Завантажено коректних записів IP: {len(ips):,}")

    start = time.perf_counter()
    exact_value = exact_count(ips)
    exact_time = time.perf_counter() - start

    start = time.perf_counter()
    hll_value = hyperloglog_count(ips)
    hll_time = time.perf_counter() - start

    print_results_table(exact_value, exact_time, hll_value, hll_time)

    error = abs(hll_value - exact_value) / exact_value * 100 if exact_value else 0.0
    print(f"\nВідносна похибка HyperLogLog: {error:.2f}%")


if __name__ == "__main__":
    main()
