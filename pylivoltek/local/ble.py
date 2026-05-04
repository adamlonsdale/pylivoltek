# coding: utf-8
from __future__ import absolute_import

import asyncio
import inspect

from pylivoltek.local.exceptions import LivoltekBleTimeoutError, LivoltekLocalError


LIVOLTEK_SERVICE_UUID = "0000fee7-0000-1000-8000-00805f9b34fb"
LIVOLTEK_WRITE_CHARACTERISTIC_UUID = "0000fec7-0000-1000-8000-00805f9b34fb"
LIVOLTEK_NOTIFY_CHARACTERISTIC_UUID = "0000fec8-0000-1000-8000-00805f9b34fb"


class LivoltekBleTransport(object):
    def __init__(
        self,
        ble_device=None,
        client_factory=None,
        request_timeout=10,
        write_characteristic=LIVOLTEK_WRITE_CHARACTERISTIC_UUID,
        notify_characteristic=LIVOLTEK_NOTIFY_CHARACTERISTIC_UUID,
    ):
        self.ble_device = ble_device
        self.client_factory = client_factory
        self.request_timeout = request_timeout
        self.write_characteristic = write_characteristic
        self.notify_characteristic = notify_characteristic
        self._client = None
        self._lock = asyncio.Lock()
        self._pending = None
        self._notify_started = False

    async def connect(self):
        if self._client is None:
            self._client = await self._create_client()
        if not self._is_connected(self._client):
            result = self._client.connect()
            if inspect.isawaitable(result):
                await result
        if not self._notify_started:
            await self._client.start_notify(self.notify_characteristic, self._notification)
            self._notify_started = True

    async def disconnect(self):
        if self._client is None:
            return
        if self._notify_started:
            try:
                await self._client.stop_notify(self.notify_characteristic)
            finally:
                self._notify_started = False
        if self._is_connected(self._client):
            result = self._client.disconnect()
            if inspect.isawaitable(result):
                await result

    async def request(self, frame):
        async with self._lock:
            await self.connect()
            loop = asyncio.get_running_loop()
            self._pending = loop.create_future()
            try:
                await self._client.write_gatt_char(
                    self.write_characteristic, bytes(frame), response=False
                )
                return await asyncio.wait_for(self._pending, timeout=self.request_timeout)
            except asyncio.TimeoutError:
                raise LivoltekBleTimeoutError("Timed out waiting for Livoltek BLE notification")
            finally:
                self._pending = None

    async def _create_client(self):
        if self.client_factory is not None:
            client = self.client_factory()
            if inspect.isawaitable(client):
                client = await client
            return client
        if self.ble_device is None:
            raise LivoltekLocalError("ble_device or client_factory is required")
        try:
            from bleak import BleakClient
        except ImportError:
            raise LivoltekLocalError(
                "Install pylivoltek[local] to use LivoltekBleTransport"
            )
        return BleakClient(self.ble_device)

    @staticmethod
    def _is_connected(client):
        connected = getattr(client, "is_connected", False)
        return connected() if callable(connected) else bool(connected)

    def _notification(self, _characteristic, data):
        pending = self._pending
        if pending is not None and not pending.done():
            pending.set_result(bytes(data))
