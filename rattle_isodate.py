"""Batch validation and parsing of YYYY-MM-DD dates."""

from __future__ import annotations

import os
import struct
import subprocess
from datetime import date
from pathlib import Path

_MAX_BYTES = 16 * 1024 * 1024


class InvalidInput(RuntimeError):
    """An input record failed validation in the worker."""


def _engine() -> Path:
    path = os.getenv("RATTLE_ISODATE_BIN")

    if path:
        return Path(path).resolve()
    name = "_rattle_isodate_data"
    binary = Path(__file__).with_name(name) / "worker"
    if not binary.is_file():
        from importlib.metadata import distribution

        binary = Path(distribution("rattle-isodate").locate_file(name)) / "worker"
    return binary


def _send(request: bytearray) -> bytes:
    if not request:
        return b""
    binary = _engine()
    if not binary.is_file():
        raise FileNotFoundError("Install the wheel or set RATTLE_ISODATE_BIN")
    run = subprocess.run(
        [str(binary)], check=False, input=request, capture_output=True, timeout=120
    )
    if run.returncode == 2:
        raise InvalidInput("Rattle worker failed with exit code 2")
    if run.returncode:
        raise RuntimeError(f"Rattle worker failed with exit code {run.returncode}")
    return run.stdout


_DATE = struct.Struct("<HBB")

_HEADER = struct.Struct("<III")


def _validated(request: bytearray) -> bytes:
    try:
        return _send(request)
    except InvalidInput as exc:
        raise ValueError("Invalid input for worker") from exc


def parse_dates(strings: list[str]) -> list[date]:
    """Strict proleptic Gregorian calendar dates in the YYYY-MM-DD format."""
    if not strings:
        return []
    size = 11 * len(strings)
    if size + 12 > _MAX_BYTES:
        raise ValueError("Date batch exceeds 16 MiB")
    payload = "\n".join(strings).encode("ascii")
    if len(payload) != size - 1 or payload.count(b"\n") != len(strings) - 1:
        raise ValueError("Expected YYYY-MM-DD date strings")
    request = bytearray(_HEADER.pack(9, (size + 3) // 4, 0))
    request.extend(payload)
    request.append(10)
    request.extend(bytes(-size % 4))
    answer = _validated(request)
    if len(answer) != len(strings) * _DATE.size:
        raise RuntimeError("Unexpected date count")
    return [date(y, m, d) for y, m, d in _DATE.iter_unpack(answer)]


__all__ = ["parse_dates"]
