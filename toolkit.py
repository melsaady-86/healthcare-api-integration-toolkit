"""Offline mapping of synthetic bookings to a small FHIR R4 Appointment example.

Run with Python 3.10+ and no dependencies:
    python toolkit.py
    python -m doctest -v toolkit.py

>>> row = dict(booking="A1", patient="P1", start="2030-01-15T10:00:00+03:00", minutes=30)
>>> appt = appointment(**row)
>>> appt["start"], appt["end"]
('2030-01-15T07:00:00Z', '2030-01-15T07:30:00Z')
>>> appt["participant"][0]["actor"]["reference"]
'Patient/P1'
>>> len(batch([row, dict(row, start="2030-01-15T07:00:00Z")]))
1
>>> batch([row, dict(row, minutes=60)])
Traceback (most recent call last):
...
ValueError: conflicting booking ID
>>> appointment(**dict(row, start="2030-01-15T10:00:00"))
Traceback (most recent call last):
...
ValueError: expected ISO timestamp with timezone
>>> appointment(**dict(row, minutes=0))
Traceback (most recent call last):
...
ValueError: expected 1 to 1440 whole minutes
>>> appointment(**dict(row, patient="../P"))
Traceback (most recent call last):
...
ValueError: invalid demo ID
"""
import json
import re
from datetime import datetime, timedelta, timezone


def appointment(*, booking, patient, start, minutes):
    """Map demo fields only. No patient lookup or clinical validation."""
    for value in (booking, patient):
        if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9-]{1,64}", value):
            raise ValueError("invalid demo ID")
    if type(minutes) is not int or not 1 <= minutes <= 1440:
        raise ValueError("expected 1 to 1440 whole minutes")
    if not isinstance(start, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", start
    ):
        raise ValueError("expected ISO timestamp with timezone")
    begin = datetime.fromisoformat(start.replace("Z", "+00:00")).astimezone(timezone.utc)
    end = begin + timedelta(minutes=minutes)
    return {
        "resourceType": "Appointment",
        "identifier": [{"system": "https://example.org/bookings", "value": booking}],
        "status": "booked",
        "start": begin.isoformat().replace("+00:00", "Z"),
        "end": end.isoformat().replace("+00:00", "Z"),
        "participant": [{"actor": {"reference": f"Patient/{patient}"}, "status": "accepted"}],
    }


def batch(rows):
    """Collapse identical retries within one batch. Reject conflicting IDs."""
    seen = {}
    for row in rows:
        item = appointment(**row)
        key = row["booking"]
        if seen.setdefault(key, item) != item:
            raise ValueError("conflicting booking ID")
    return list(seen.values())


if __name__ == "__main__":
    demo = dict(booking="A1", patient="P1", start="2030-01-15T10:00:00+03:00", minutes=30)
    print(json.dumps(batch([demo, demo]), indent=2))
