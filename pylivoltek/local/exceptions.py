# coding: utf-8
from __future__ import absolute_import


class LivoltekLocalError(Exception):
    """Base error for local Livoltek operations."""


class LivoltekModbusError(LivoltekLocalError):
    """Raised when a Modbus RTU frame is malformed or unexpected."""


class LivoltekBleTimeoutError(LivoltekLocalError):
    """Raised when a BLE Modbus request does not receive a notification."""


class ScheduleVerificationError(LivoltekLocalError):
    """Raised when a schedule write acknowledgement is not confirmed by read-back."""
