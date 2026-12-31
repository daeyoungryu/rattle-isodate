from datetime import date
from random import Random

import pytest
from dateutil.parser import isoparser
from rattle_isodate import parse_dates


def test_calendar_boundaries_and_random_days():
    assert parse_dates([]) == []
    expected = [
        date.min,
        date(4, 2, 29),
        date(100, 3, 1),
        date(400, 2, 29),
        date(1582, 10, 10),
        date(1900, 2, 28),
        date(2000, 2, 29),
        date(2024, 2, 29),
        date(2100, 3, 1),
        date.max,
        date.min,
    ]
    rng = Random(718)
    expected.extend(
        (date.fromordinal(rng.randint(1, date.max.toordinal())) for _ in range(2048))
    )
    strings = [day.isoformat() for day in expected]
    iso = isoparser()
    assert parse_dates(strings) == expected == [iso.parse_isodate(s) for s in strings]


@pytest.mark.parametrize(
    "invalid",
    [
        "",
        "0000-01-01",
        "10000-01-01",
        "1900-02-29",
        "2100-02-29",
        "2023-02-29",
        "2024-02-30",
        "2024-04-31",
        "2024-13-01",
        "2024-00-01",
        "2024-01-00",
        "2024/02/29",
        "2024-2-29",
        "20240229",
        "2024-W09-4",
        "2024-02-29T00:00",
        "2024-02-29 ",
        "2024-02-2\n",
        "2024-０２-29",
        "2024-02-2\x00",
    ],
)
def test_calendar_rejects_invalid_member(invalid):
    with pytest.raises(ValueError):
        parse_dates(["2020-01-01", invalid, "2020-01-02"])


def test_date_lengths_cannot_compensate_across_rows():
    with pytest.raises(ValueError):
        parse_dates(["2024-02-2", "92024-02-29"])


def test_reject_foreign_operation():
    import struct

    import pytest
    import rattle_isodate as local

    with pytest.raises(local.InvalidInput):
        local._send(bytearray(struct.pack("<III", 9999, 0, 0)))
