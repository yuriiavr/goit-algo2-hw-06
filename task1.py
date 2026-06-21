"""Завдання 1. Перевірка унікальності паролів за допомогою фільтра Блума."""

from typing import Dict, Iterable

try:
    import mmh3

    def _hash(data: str, seed: int) -> int:
        return mmh3.hash(data, seed, signed=False)

except ImportError:
    import hashlib

    def _hash(data: str, seed: int) -> int:
        digest = hashlib.sha256(f"{seed}\x00{data}".encode("utf-8")).digest()
        return int.from_bytes(digest[:8], "big")


class BloomFilter:
    def __init__(self, size: int, num_hashes: int) -> None:
        if not isinstance(size, int) or size <= 0:
            raise ValueError("size має бути додатним цілим числом")
        if not isinstance(num_hashes, int) or num_hashes <= 0:
            raise ValueError("num_hashes має бути додатним цілим числом")

        self.size = size
        self.num_hashes = num_hashes
        self._bits = bytearray((size + 7) // 8)

    @staticmethod
    def _is_valid(item: object) -> bool:
        return isinstance(item, str) and item != ""

    def _indices(self, item: str) -> Iterable[int]:
        h1 = _hash(item, 0)
        h2 = _hash(item, 1) or 1
        for i in range(self.num_hashes):
            yield (h1 + i * h2) % self.size

    def add(self, item: object) -> None:
        if not self._is_valid(item):
            return
        for idx in self._indices(item):
            self._bits[idx >> 3] |= 1 << (idx & 7)

    def contains(self, item: object) -> bool:
        if not self._is_valid(item):
            return False
        return all(
            self._bits[idx >> 3] & (1 << (idx & 7)) for idx in self._indices(item)
        )

    __contains__ = contains


def check_password_uniqueness(
    bloom: BloomFilter, passwords: Iterable[object]
) -> Dict[object, str]:
    results: Dict[object, str] = {}
    for password in passwords:
        if not isinstance(password, str) or password == "":
            results[password] = "некоректний"
        elif bloom.contains(password):
            results[password] = "вже використаний"
        else:
            results[password] = "унікальний"
    return results


if __name__ == "__main__":
    # Ініціалізація фільтра Блума
    bloom = BloomFilter(size=1000, num_hashes=3)

    # Додавання існуючих паролів
    existing_passwords = ["password123", "admin123", "qwerty123"]
    for password in existing_passwords:
        bloom.add(password)

    # Перевірка нових паролів
    new_passwords_to_check = ["password123", "newpassword", "admin123", "guest"]
    results = check_password_uniqueness(bloom, new_passwords_to_check)

    # Виведення результатів
    for password, status in results.items():
        print(f"Пароль '{password}' - {status}.")
