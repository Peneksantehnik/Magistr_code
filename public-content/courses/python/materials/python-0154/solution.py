"""Create a short teaching tone without overwriting an existing recording."""
import argparse
import math
from pathlib import Path
import struct
import wave

RATE = 8000
FRAMES = 4000


def tone_bytes(frequency: int) -> bytes:
    pcm = b"".join(
        struct.pack("<h", int(4500 * math.sin(math.tau * frequency * i / RATE)))
        for i in range(FRAMES)
    )
    # PCM, mono, 16 bits: one two-byte sample per frame.
    fmt = struct.pack("<HHIIHH", 1, 1, RATE, RATE * 2, 2, 16)
    chunks = b"WAVEfmt " + struct.pack("<I", len(fmt)) + fmt
    chunks += b"data" + struct.pack("<I", len(pcm)) + pcm
    return b"RIFF" + struct.pack("<I", len(chunks)) + chunks


def save_new_tone(frequency: int, data: bytes) -> Path:
    for version in range(1, 1001):
        suffix = "" if version == 1 else f"-{version}"
        path = Path(f"tone-{frequency}hz{suffix}.wav")
        try:
            with path.open("xb") as stream:
                stream.write(data)
        except FileExistsError:
            continue
        return path
    raise SystemExit("Не нашлось свободного имени. Выбери другую папку.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Создать тестовый тон длительностью 0,5 с.")
    parser.add_argument("frequency", type=int, nargs="?", default=440, help="целая частота от 100 до 1500 Гц")
    frequency = parser.parse_args().frequency
    if not 100 <= frequency <= 1500:
        parser.error("частота должна быть от 100 до 1500 Гц")
    path = save_new_tone(frequency, tone_bytes(frequency))
    # Read the WAV header, not the length of the entire file including metadata.
    with wave.open(str(path), "rb") as reader:
        rate, frames = reader.getframerate(), reader.getnframes()
    assert (rate, frames) == (RATE, FRAMES)
    print(f"{frequency} Гц / {rate} Гц / {frames} кадров / {frames / rate:.2f} с")
    print(f"Файл: {path.name}")


if __name__ == "__main__":
    main()
