"""Генератор синтетичного лог-файлу у форматі nginx access log. Завдання 2."""

import random
import sys

_PATHS = [
    "/", "/login", "/api/courses", "/api/lessons/12", "/assets/app.js",
    "/assets/style.css", "/profile", "/dashboard", "/api/progress",
    "/logout", "/api/notifications", "/courses/algo2/hw-06",
]
_METHODS = ["GET", "GET", "GET", "POST", "POST", "PUT", "DELETE"]
_STATUSES = [200, 200, 200, 200, 301, 302, 304, 404, 500]
_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/17.4",
    "Mozilla/5.0 (X11; Linux x86_64) Firefox/126.0",
    "curl/8.6.0",
]


def _random_ip(rng: random.Random) -> str:
    return (
        f"{rng.randint(1, 223)}.{rng.randint(0, 255)}."
        f"{rng.randint(0, 255)}.{rng.randint(1, 254)}"
    )


def generate_log(
    path: str,
    num_lines: int = 100_000,
    num_unique_ips: int = 20_000,
    seed: int = 42,
    malformed_ratio: float = 0.01,
) -> str:
    rng = random.Random(seed)
    ip_pool = [_random_ip(rng) for _ in range(num_unique_ips)]

    with open(path, "w", encoding="utf-8") as fh:
        for _ in range(num_lines):
            if rng.random() < malformed_ratio:
                fh.write("- - - invalid log line without an ip address\n")
                continue

            ip = rng.choice(ip_pool)
            method = rng.choice(_METHODS)
            path_ = rng.choice(_PATHS)
            status = rng.choice(_STATUSES)
            size = rng.randint(120, 50_000)
            agent = rng.choice(_AGENTS)
            day = rng.randint(1, 28)
            hour = rng.randint(0, 23)
            minute = rng.randint(0, 59)
            second = rng.randint(0, 59)
            fh.write(
                f'{ip} - - [{day:02d}/May/2024:{hour:02d}:{minute:02d}:{second:02d} +0000] '
                f'"{method} {path_} HTTP/1.1" {status} {size} "-" "{agent}"\n'
            )
    return path


if __name__ == "__main__":
    out = "lms-stage-access.log"
    lines = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
    uniques = int(sys.argv[2]) if len(sys.argv) > 2 else 20_000
    generate_log(out, num_lines=lines, num_unique_ips=uniques)
    print(f"Згенеровано '{out}': {lines} рядків, ~{uniques} унікальних IP.")
