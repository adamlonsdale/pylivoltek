# coding: utf-8
from __future__ import absolute_import

from dataclasses import dataclass

from pylivoltek.local.exceptions import LivoltekModbusError


READ_HOLDING_REGISTERS = 0x03
WRITE_MULTIPLE_REGISTERS = 0x10


@dataclass(frozen=True)
class ModbusReadResponse(object):
    slave: int
    function: int
    registers: dict


@dataclass(frozen=True)
class ModbusWriteAck(object):
    slave: int
    function: int
    address: int
    count: int


def modbus_crc(data):
    crc = 0xFFFF
    for byte in bytes(data):
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc & 0xFFFF


def _append_crc(payload):
    crc = modbus_crc(payload)
    return payload + crc.to_bytes(2, "little")


def _validate_u16(name, value):
    if not 0 <= int(value) <= 0xFFFF:
        raise ValueError("%s must fit in an unsigned 16-bit register" % name)


def build_read_holding_registers_request(slave, address, count):
    _validate_u16("address", address)
    _validate_u16("count", count)
    payload = (
        bytes([int(slave), READ_HOLDING_REGISTERS])
        + int(address).to_bytes(2, "big")
        + int(count).to_bytes(2, "big")
    )
    return _append_crc(payload)


def build_write_multiple_registers_request(slave, address, values):
    _validate_u16("address", address)
    if not values:
        raise ValueError("values must not be empty")
    if len(values) > 0x7B:
        raise ValueError("Modbus write multiple registers supports at most 123 registers")
    for value in values:
        _validate_u16("value", value)

    register_bytes = b"".join(int(value).to_bytes(2, "big") for value in values)
    payload = (
        bytes([int(slave), WRITE_MULTIPLE_REGISTERS])
        + int(address).to_bytes(2, "big")
        + len(values).to_bytes(2, "big")
        + bytes([len(register_bytes)])
        + register_bytes
    )
    return _append_crc(payload)


def _validate_crc(frame):
    if len(frame) < 4:
        raise LivoltekModbusError("Modbus frame is too short")
    expected = int.from_bytes(frame[-2:], "little")
    actual = modbus_crc(frame[:-2])
    if expected != actual:
        raise LivoltekModbusError("Modbus CRC mismatch")


def _validate_common(frame, expected_slave, expected_function):
    frame = bytes(frame)
    _validate_crc(frame)
    slave = frame[0]
    function = frame[1]
    if slave != expected_slave:
        raise LivoltekModbusError(
            "Unexpected Modbus slave %s, expected %s" % (slave, expected_slave)
        )
    if function != expected_function:
        raise LivoltekModbusError(
            "Unexpected Modbus function %s, expected %s"
            % (function, expected_function)
        )
    return frame


def decode_read_registers_response(frame, expected_slave, expected_function, start_address):
    frame = _validate_common(frame, expected_slave, expected_function)
    if len(frame) < 5:
        raise LivoltekModbusError("Read response is too short")
    byte_count = frame[2]
    if byte_count % 2:
        raise LivoltekModbusError("Read response byte count must be even")
    if len(frame) != 3 + byte_count + 2:
        raise LivoltekModbusError("Read response byte count does not match frame length")

    registers = {}
    offset = 3
    address = int(start_address)
    while offset < 3 + byte_count:
        registers[address] = int.from_bytes(frame[offset : offset + 2], "big")
        address += 1
        offset += 2
    return ModbusReadResponse(frame[0], frame[1], registers)


def decode_write_ack_response(frame, expected_slave, address, count):
    frame = _validate_common(frame, expected_slave, WRITE_MULTIPLE_REGISTERS)
    if len(frame) != 8:
        raise LivoltekModbusError("Write acknowledgement must be 8 bytes")
    ack_address = int.from_bytes(frame[2:4], "big")
    ack_count = int.from_bytes(frame[4:6], "big")
    if ack_address != int(address) or ack_count != int(count):
        raise LivoltekModbusError("Write acknowledgement does not match request")
    return ModbusWriteAck(frame[0], frame[1], ack_address, ack_count)
