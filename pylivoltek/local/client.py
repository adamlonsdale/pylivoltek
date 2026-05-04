# coding: utf-8
from __future__ import absolute_import

from typing import Protocol

from pylivoltek.local.exceptions import ScheduleVerificationError
from pylivoltek.local.modbus import (
    build_read_holding_registers_request,
    build_write_multiple_registers_request,
    decode_read_registers_response,
    decode_write_ack_response,
)
from pylivoltek.local.registers import decode_live_values
from pylivoltek.local.schedule import (
    SCHEDULE_SLOT_ADDRESS,
    ScheduleEntry,
    ScheduleMode,
    decode_schedule_entries,
    encode_schedule_values,
)
from pylivoltek.local.types import WorkMode


class LivoltekTransport(Protocol):
    async def request(self, frame):
        ...


WORK_MODE_LABELS = {
    0: "self_use",
    1: "backup",
    2: "self_define",
}


class LivoltekLocalClient(object):
    def __init__(self, transport, slave=17):
        self.transport = transport
        self.slave = slave

    async def _read_holding(self, address, count):
        frame = build_read_holding_registers_request(self.slave, address, count)
        response = await self.transport.request(frame)
        decoded = decode_read_registers_response(response, self.slave, 0x03, address)
        return decoded.registers

    async def _write_registers(self, address, values):
        frame = build_write_multiple_registers_request(self.slave, address, values)
        response = await self.transport.request(frame)
        return decode_write_ack_response(response, self.slave, address, len(values))

    async def read_live_data(self):
        registers = {}
        for address, count in ((450, 32), (468, 14), (543, 7)):
            registers.update(await self._read_holding(address, count))
        return decode_live_values(registers)

    async def read_work_mode(self):
        registers = await self._read_holding(0, 12)
        raw = registers.get(0)
        return WorkMode(raw=raw, label=WORK_MODE_LABELS.get(raw, "unknown"))

    async def read_schedule(self):
        registers = await self._read_holding(112, 96)
        return decode_schedule_entries(registers)

    async def set_schedule_slot(self, slot, mode, start, end, days):
        if slot not in SCHEDULE_SLOT_ADDRESS:
            raise ValueError("slot must be between 1 and 6")
        address = SCHEDULE_SLOT_ADDRESS[slot]
        values = encode_schedule_values(mode, start, end, days)
        await self._write_registers(address, values)
        schedule = await self.read_schedule()
        entry = self._find_schedule_slot(schedule, slot)
        if entry is None or entry.raw_values != values:
            raise ScheduleVerificationError("Schedule slot %s did not verify after write" % slot)
        return entry

    async def disable_schedule_slot(self, slot, preserve=True):
        if slot not in SCHEDULE_SLOT_ADDRESS:
            raise ValueError("slot must be between 1 and 6")
        if not preserve:
            raise ValueError("disable_schedule_slot currently requires preserve=True")

        schedule = await self.read_schedule()
        entry = self._find_schedule_slot(schedule, slot)
        if entry is None:
            raise ScheduleVerificationError("Schedule slot %s was not readable" % slot)

        values = ((entry.day_mask << 8) | ScheduleMode.DISABLE.value,) + entry.raw_values[1:]
        address = SCHEDULE_SLOT_ADDRESS[slot]
        await self._write_registers(address, values)
        verified = await self.read_schedule()
        verified_entry = self._find_schedule_slot(verified, slot)
        if verified_entry is None or verified_entry.raw_values != values:
            raise ScheduleVerificationError("Schedule slot %s did not verify after disable" % slot)
        return verified_entry

    @staticmethod
    def _find_schedule_slot(schedule, slot):
        for entry in schedule:
            if entry.slot == slot:
                return entry
        return None
