# coding: utf-8
from __future__ import absolute_import

import unittest

from pylivoltek.local import (
    LivoltekLocalClient,
    ScheduleMode,
    ScheduleVerificationError,
    build_read_holding_registers_request,
    build_write_multiple_registers_request,
)


def read_response(slave, function, values):
    payload = bytes([slave, function, len(values) * 2])
    for value in values:
        payload += int(value & 0xFFFF).to_bytes(2, "big")
    from pylivoltek.local.modbus import modbus_crc

    crc = modbus_crc(payload)
    return payload + crc.to_bytes(2, "little")


def write_ack(slave, address, count):
    payload = bytes([slave, 0x10]) + address.to_bytes(2, "big") + count.to_bytes(2, "big")
    from pylivoltek.local.modbus import modbus_crc

    crc = modbus_crc(payload)
    return payload + crc.to_bytes(2, "little")


class FakeTransport(object):
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    async def request(self, frame):
        self.requests.append(frame)
        return self.responses.pop(0)


class LocalClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_read_live_data_combines_confirmed_register_blocks(self):
        transport = FakeTransport(
            [
                read_response(17, 3, [0] * 13 + [1234, 5678, 0, 0] + [0] * 15),
                read_response(17, 3, [79, 532, 0xFF7A, 0xFD32] + [0] * 10),
                read_response(17, 3, [2431, 9, 24, 0, 0, 0, 5011]),
            ]
        )
        client = LivoltekLocalClient(transport)

        data = await client.read_live_data()

        self.assertEqual(data["pv1_input_power"].value, 1234)
        self.assertEqual(data["pv2_input_power"].value, 5678)
        self.assertEqual(data["battery_storage_soc"].value, 79)
        self.assertEqual(data["battery_storage_current"].value, -13.4)
        self.assertEqual(data["battery_storage_power"].value, -718)
        self.assertEqual(data["utility_grid_import_current"].value, 0.09)
        self.assertEqual(data["utility_grid_import_frequency"].value, 50.11)

    async def test_read_work_mode_labels_observed_self_define_value(self):
        transport = FakeTransport([read_response(17, 3, [2] + [0] * 11)])
        client = LivoltekLocalClient(transport)

        work_mode = await client.read_work_mode()

        self.assertEqual(work_mode.raw, 2)
        self.assertEqual(work_mode.label, "self_define")

    async def test_set_schedule_slot_writes_and_verifies_read_back(self):
        schedule = [0] * 96
        schedule[119 - 112] = 0x0202
        schedule[120 - 112] = 0x002D
        schedule[121 - 112] = 0x0032
        transport = FakeTransport(
            [
                write_ack(17, 119, 3),
                read_response(17, 3, schedule),
            ]
        )
        client = LivoltekLocalClient(transport)

        result = await client.set_schedule_slot(
            3, ScheduleMode.DISCHARGE, "00:45", "00:50", ["tue"]
        )

        self.assertEqual(result.slot, 3)
        self.assertEqual(result.mode, ScheduleMode.DISCHARGE)
        self.assertEqual(
            transport.requests[0],
            build_write_multiple_registers_request(17, 119, [0x0202, 0x002D, 0x0032]),
        )

    async def test_set_schedule_slot_raises_when_read_back_differs(self):
        transport = FakeTransport(
            [
                write_ack(17, 119, 3),
                read_response(17, 3, [0] * 96),
            ]
        )
        client = LivoltekLocalClient(transport)

        with self.assertRaises(ScheduleVerificationError):
            await client.set_schedule_slot(
                3, ScheduleMode.DISCHARGE, "00:45", "00:50", ["tue"]
            )

    async def test_disable_schedule_slot_preserves_existing_days_and_times(self):
        schedule = [0] * 96
        schedule[119 - 112] = 0x0202
        schedule[120 - 112] = 0x002D
        schedule[121 - 112] = 0x0032
        verified = list(schedule)
        verified[119 - 112] = 0x0200
        transport = FakeTransport(
            [
                read_response(17, 3, schedule),
                write_ack(17, 119, 3),
                read_response(17, 3, verified),
            ]
        )
        client = LivoltekLocalClient(transport)

        await client.disable_schedule_slot(3)

        self.assertEqual(
            transport.requests[0],
            build_read_holding_registers_request(17, 112, 96),
        )
        self.assertEqual(
            transport.requests[1],
            build_write_multiple_registers_request(17, 119, [0x0200, 0x002D, 0x0032]),
        )


if __name__ == "__main__":
    unittest.main()
