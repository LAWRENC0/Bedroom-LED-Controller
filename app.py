import asyncio
import os
import time
from typing import Tuple

import numpy as np
import mss
from bleak import BleakClient
import colorsys

# BLE Configuration
DEVICE_MAC: str | None = os.getenv("LED_DEVICE_MAC")
CHAR_UUID: str = os.getenv("LED_CHAR_UUID", "0000ffd9-0000-1000-8000-00805f9b34fb")

# Settings
DOWNSCALE_WIDTH = 64
DOWNSCALE_HEIGHT = 36
UPDATE_INTERVAL = 0.05  # 20 Hz
SMOOTH_ALPHA = 0.2       # Smoothing factor for EMA


def average_screen_color(sct: mss.mss) -> Tuple[int, int, int]:
    """Capture screen, downscale, and compute trimmed mean color."""
    screenshot = sct.grab(sct.monitors[1])
    img = np.array(screenshot)[:, :, :3]  # Ignore alpha

    # Downscale for speed
    small = np.array(
        np.array(img).reshape((img.shape[0]//DOWNSCALE_HEIGHT, DOWNSCALE_HEIGHT,
                               img.shape[1]//DOWNSCALE_WIDTH, DOWNSCALE_WIDTH, 3))
        .mean(axis=(0, 2))
    )

    r_channel = np.percentile(small[:, :, 0].flatten(), [5, 95]).mean()
    g_channel = np.percentile(small[:, :, 1].flatten(), [5, 95]).mean()
    b_channel = np.percentile(small[:, :, 2].flatten(), [5, 95]).mean()

    return int(r_channel), int(g_channel), int(b_channel)


async def send_color(client: BleakClient, color: Tuple[int, int, int]) -> None:
    """Send RGB color packet to LED (with R/B swap)."""
    r, g, b = color
    packet = bytes([0x56, b, g, r, 0x00, 0xF0, 0xAA])
    await client.write_gatt_char(CHAR_UUID, packet, response=False)


async def turn_on_led(client: BleakClient) -> None:
    """Send the activation packet to turn on the LED strip."""
    packet = bytes([0xCC, 0x23, 0x33])  # Activation packet for your LED
    await client.write_gatt_char(CHAR_UUID, packet, response=False)


async def ambient_loop() -> None:
    """Main loop: capture, process, smooth, and send color to LED."""
    if not DEVICE_MAC:
        raise RuntimeError("Set the LED_DEVICE_MAC environment variable before running the app.")

    async with BleakClient(DEVICE_MAC) as client:
        print("Connected. Activating LED...")
        await turn_on_led(client)
        await asyncio.sleep(0.05)  # small delay to ensure LED is ready

        print("Starting Ambilight mode...")
        with mss.mss() as sct:
            while True:
                start = time.time()

                # Capture & compute trimmed mean color
                rgb = average_screen_color(sct)

                # Send to LED
                await send_color(client, rgb)

                # Wait for next update
                elapsed = time.time() - start
                await asyncio.sleep(max(0.0, UPDATE_INTERVAL - elapsed))


if __name__ == "__main__":
    asyncio.run(ambient_loop())
