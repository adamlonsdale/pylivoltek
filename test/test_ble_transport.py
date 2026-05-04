# coding: utf-8
from __future__ import absolute_import

import asyncio
import unittest

from pylivoltek.local import (
    LIVOLTEK_NOTIFY_CHARACTERISTIC_UUID,
    LIVOLTEK_WRITE_CHARACTERISTIC_UUID,
    LivoltekBleTransport,
    LivoltekBleTimeoutError,
)


class FakeBleClient(object):
    def __init__(self):
        self.connected = False
        self.notify_callback = None
        self.started_notify = []
        self.writes = []
        self.disconnects = 0

    async def connect(self):
        self.connected = True

    async def disconnect(self):
        self.connected = False
        self.disconnects += 1

    @property
    def is_connected(self):
        return self.connected

    async def start_notify(self, characteristic, callback):
        self.started_notify.append(characteristic)
        self.notify_callback = callback

    async def stop_notify(self, characteristic):
        pass

    async def write_gatt_char(self, characteristic, data, response=False):
        self.writes.append((characteristic, bytes(data), response))
        self.notify_callback(characteristic, b"response")


class BleTransportTests(unittest.IsolatedAsyncioTestCase):
    async def test_connect_enables_notification_before_request_write(self):
        fake = FakeBleClient()
        transport = LivoltekBleTransport(client_factory=lambda: fake)

        response = await transport.request(b"request")

        self.assertEqual(response, b"response")
        self.assertEqual(fake.started_notify, [LIVOLTEK_NOTIFY_CHARACTERISTIC_UUID])
        self.assertEqual(
            fake.writes,
            [(LIVOLTEK_WRITE_CHARACTERISTIC_UUID, b"request", False)],
        )

    async def test_request_times_out_cleanly(self):
        class SilentClient(FakeBleClient):
            async def write_gatt_char(self, characteristic, data, response=False):
                self.writes.append((characteristic, bytes(data), response))

        fake = SilentClient()
        transport = LivoltekBleTransport(client_factory=lambda: fake, request_timeout=0.01)

        with self.assertRaises(LivoltekBleTimeoutError):
            await transport.request(b"request")

    async def test_requests_are_serialized(self):
        fake = FakeBleClient()
        release_first = asyncio.Event()
        second_started = False

        async def write_gatt_char(characteristic, data, response=False):
            nonlocal second_started
            fake.writes.append((characteristic, bytes(data), response))
            if data == b"first":
                await release_first.wait()
            else:
                second_started = True
            fake.notify_callback(characteristic, b"reply-" + bytes(data))

        fake.write_gatt_char = write_gatt_char
        transport = LivoltekBleTransport(client_factory=lambda: fake, request_timeout=1)

        first = asyncio.create_task(transport.request(b"first"))
        await asyncio.sleep(0)
        second = asyncio.create_task(transport.request(b"second"))
        await asyncio.sleep(0.05)

        self.assertFalse(second_started)
        release_first.set()

        self.assertEqual(await first, b"reply-first")
        self.assertEqual(await second, b"reply-second")


if __name__ == "__main__":
    unittest.main()
