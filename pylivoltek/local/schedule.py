# coding: utf-8
from __future__ import absolute_import

from dataclasses import dataclass
from enum import Enum


class ScheduleMode(Enum):
    DISABLE = 0x00
    CHARGE = 0x01
    DISCHARGE = 0x02


DAY_TO_BIT = {
    "mon": 0x01,
    "tue": 0x02,
    "wed": 0x04,
    "thu": 0x08,
    "fri": 0x10,
    "sat": 0x20,
    "sun": 0x40,
}

SCHEDULE_SLOT_ADDRESS = {
    1: 113,
    2: 116,
    3: 119,
    4: 122,
    5: 197,
    6: 200,
}


@dataclass(frozen=True)
class ScheduleEntry(object):
    slot: int
    control_address: int
    day_mask: int
    mode: ScheduleMode
    start: str
    end: str
    raw_values: tuple


def _normalise_mode(mode):
    if isinstance(mode, ScheduleMode):
        return mode
    if isinstance(mode, str):
        return ScheduleMode[mode.upper()]
    return ScheduleMode(mode)


def encode_day_mask(days):
    if not days:
        raise ValueError("days must not be empty")
    mask = 0
    for day in days:
        key = str(day).lower()
        if key not in DAY_TO_BIT:
            raise ValueError("Unsupported schedule day: %s" % day)
        mask |= DAY_TO_BIT[key]
    return mask


def _parse_time(value):
    pieces = str(value).split(":")
    if len(pieces) != 2:
        raise ValueError("Schedule time must be HH:MM")
    try:
        hour = int(pieces[0])
        minute = int(pieces[1])
    except ValueError:
        raise ValueError("Schedule time must be HH:MM")
    return hour, minute


def encode_schedule_time(value, allow_24=False):
    hour, minute = _parse_time(value)
    if hour == 24 and minute == 0 and allow_24:
        return 0x1800
    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        raise ValueError("Schedule time must be between 00:00 and 23:59")
    return (hour << 8) | minute


def decode_schedule_time(raw):
    hour = (int(raw) >> 8) & 0xFF
    minute = int(raw) & 0xFF
    if hour == 24 and minute == 0:
        return "24:00"
    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        raise ValueError("Invalid encoded schedule time")
    return "%02d:%02d" % (hour, minute)


def encode_schedule_values(mode, start, end, days):
    schedule_mode = _normalise_mode(mode)
    day_mask = encode_day_mask(days)
    control = (day_mask << 8) | schedule_mode.value
    return (
        control,
        encode_schedule_time(start),
        encode_schedule_time(end, allow_24=True),
    )


def decode_schedule_entries(registers):
    entries = []
    for slot, address in sorted(SCHEDULE_SLOT_ADDRESS.items()):
        if (
            address not in registers
            or address + 1 not in registers
            or address + 2 not in registers
        ):
            continue
        control = registers[address]
        start_raw = registers[address + 1]
        end_raw = registers[address + 2]
        day_mask = (control >> 8) & 0xFF
        try:
            mode = ScheduleMode(control & 0xFF)
        except ValueError:
            mode = ScheduleMode.DISABLE
        entries.append(
            ScheduleEntry(
                slot=slot,
                control_address=address,
                day_mask=day_mask,
                mode=mode,
                start=decode_schedule_time(start_raw),
                end=decode_schedule_time(end_raw),
                raw_values=(control, start_raw, end_raw),
            )
        )
    return entries
