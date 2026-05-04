# coding: utf-8
from __future__ import absolute_import

import unittest

from pylivoltek.local import (
    LivoltekModbusError,
    ScheduleMode,
    build_read_holding_registers_request,
    build_write_multiple_registers_request,
    decode_read_registers_response,
    encode_day_mask,
    encode_schedule_time,
)


class LocalModbusCodecTests(unittest.TestCase):
    def test_write_slot3_tuesday_discharge_frame_matches_confirmed_probe(self):
        frame = build_write_multiple_registers_request(
            17, 119, [0x0202, 0x002D, 0x0032]
        )

        self.assertEqual(frame.hex(" "), "11 10 00 77 00 03 06 02 02 00 2d 00 32 02 1f")

    def test_disable_slot3_frame_matches_confirmed_probe(self):
        frame = build_write_multiple_registers_request(
            17, 119, [0x0200, 0x002D, 0x0032]
        )

        self.assertEqual(frame.hex(" "), "11 10 00 77 00 03 06 02 00 00 2d 00 32 7b df")

    def test_read_request_includes_modbus_crc(self):
        frame = build_read_holding_registers_request(17, 468, 14)

        self.assertEqual(frame.hex(" "), "11 03 01 d4 00 0e 87 5a")

    def test_decode_read_response_rejects_invalid_crc(self):
        with self.assertRaises(LivoltekModbusError):
            decode_read_registers_response(bytes.fromhex("11 03 02 00 4f 00 00"), 17, 3, 468)

    def test_decode_read_response_rejects_wrong_slave(self):
        response = bytes.fromhex("01 03 02 00 4f f9 b0")

        with self.assertRaises(LivoltekModbusError):
            decode_read_registers_response(response, 17, 3, 468)

    def test_decode_read_response_returns_addressed_registers(self):
        response = bytes.fromhex("11 03 04 00 4f 02 14 db 4a")

        decoded = decode_read_registers_response(response, 17, 3, 468)

        self.assertEqual(decoded.registers, {468: 79, 469: 532})

    def test_encode_schedule_validation_and_mappings(self):
        self.assertEqual(ScheduleMode.DISABLE.value, 0)
        self.assertEqual(ScheduleMode.CHARGE.value, 1)
        self.assertEqual(ScheduleMode.DISCHARGE.value, 2)
        self.assertEqual(
            encode_day_mask(["mon", "tue", "wed", "thu", "fri", "sat", "sun"]),
            0x7F,
        )
        self.assertEqual(encode_schedule_time("24:00", allow_24=True), 0x1800)

        with self.assertRaises(ValueError):
            encode_day_mask([])
        with self.assertRaises(ValueError):
            encode_schedule_time("24:00")


if __name__ == "__main__":
    unittest.main()
