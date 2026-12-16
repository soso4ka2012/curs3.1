
import hashlib
from typing import List


# Размер одного блока — 1 МБ
CHUNK_SIZE = 1024 * 1024


def calculate_cid(data: bytes) -> str:
    """Вычисляет CID блока или манифеста."""
    return hashlib.sha256(data).hexdigest()


def split_file(data: bytes) -> List[bytes]:
    """Разбивает файл на блоки одинакового размера."""

    if not data:
        return [b""]

    chunks = []

    for i in range(0, len(data), CHUNK_SIZE):
        chunk = data[i:i + CHUNK_SIZE]
        chunks.append(chunk)

    return chunks


def assemble_file(chunks: List[bytes]) -> bytes:
    """Собирает исходный файл из последовательности блоков."""

    return b"".join(chunks)