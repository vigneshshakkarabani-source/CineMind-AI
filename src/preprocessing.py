"""Non-destructive preparation of observed events."""
import pandas as pd


def prepare_events(events):
    seconds = pd.to_numeric(events["timestamp"], errors="coerce")
    utc = pd.to_datetime(seconds, unit="s", utc=True, errors="coerce")
    valid = seconds.mod(1).eq(0) & seconds.gt(0) & utc.le(pd.Timestamp.now(tz="UTC"))
    return events.assign(event_time=utc.where(valid))
