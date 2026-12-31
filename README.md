# rattle-isodate

Parse a list of calendar dates into Python `datetime.date` values in input order. The parser checks month lengths and leap years using the proleptic Gregorian calendar.

```python
from datetime import date
from rattle_isodate import parse_dates

assert parse_dates(["2024-02-29", "2025-01-01"]) == [
    date(2024, 2, 29),
    date(2025, 1, 1),
]
```

Use exactly ten ASCII characters per date in `YYYY-MM-DD` form, with years from 0001 through 9999. Timestamps, week dates, missing zeroes and surrounding whitespace are rejected. An invalid date fails the entire call. The encoded batch limit is 16 MiB.

## Install

Use Python 3.10 or newer on Linux x86-64 with AVX2. For a source build, install the [pinned rattleup toolchain](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) and put its `bin` directory on PATH. The expected SHA-256 of `rattle-x86_64-linux.tar.zst` is `71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f`. Use the compiler and standard library from this same unofficial distribution.

From this directory in a virtual environment, run

```sh
python -m pip install .
```

The wheel contains a dedicated worker and its notices. It requires neither the compiler nor any other Python package at runtime. Use batches of trusted local data. Each call that reaches the worker starts a fresh process. Small inputs can be faster in Python.

## Test

The test extra installs reference implementations. Use CPython 3.12 for these tests. Some reference libraries require a newer version than the runtime minimum.

```sh
python -m pip install '.[test]'
python -I -m pytest --import-mode=importlib -q test_api.py
```

This worker uses the Rust dialect of Rattle. There are no function-level proof claims for this algorithm. Differential and boundary tests cover its behaviour. The build runs `rattle-run --proved --release`. A successful build does not establish end-to-end correctness.

This standalone distribution derives from [rattle-seqmetrics](https://github.com/daeyoungryu/rattle-seqmetrics/tree/d42950976fb83b676985e085d0d16c4b4dd2bd37). It has its own source, distribution name and executable. The project source is MIT licensed. Bundled runtime components retain their own notices.

## Runtime attribution

Rattle  
Copyright 2026 Anthropic PBC

This product includes software developed at Anthropic PBC.
