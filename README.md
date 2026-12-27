# Healthcare API Integration Toolkit

A small, offline Python prototype for developers testing hospital appointment integrations. It maps synthetic bookings to FHIR R4 Appointment examples and catches conflicting retries before any network request.

## Run locally

Use Python 3.10 or newer from the repository root. No dependencies, credentials or network access are required.

```sh
python toolkit.py
python -m doctest -v toolkit.py
```

The demo prints one appointment for two identical inputs. The test run checks nine examples, including invalid IDs, missing time zones and conflicting retries.

## Try a booking

```python
from toolkit import batch

booking = dict(booking="A1", patient="P1", start="2030-01-15T10:00:00+03:00", minutes=30)
items = batch([booking, booking])
assert len(items) == 1
assert items[0]["start"] == "2030-01-15T07:00:00Z"
```

- Use synthetic IDs with 1–64 letters (ASCII), digits or hyphens.
- Supply a timestamp with seconds and a timezone, plus 1–1440 whole minutes.
- A repeated booking ID with different mapped data raises ValueError. Each batch is independent. No records are stored.

## Scope and contributions

This example assumes a booked appointment with an accepted patient participant. It does not validate full FHIR profiles, check scheduling availability or prevent retries across separate calls. Use synthetic data only. Do not include patient information, secrets or partner specifications in issues or patches.

Planned work includes referral examples and mock API responses. To propose a mapping, include a synthetic input, expected output and a regression test.

[MIT license](LICENSE)
