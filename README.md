# LED Controller

Basic Python script that captures the current screen color and sends it to a Bluetooth LED controller for a simple ambient-light effect.

## Requirements

- Python 3.12
- A Bluetooth LED device supported by `bleak`
- Windows desktop environment for screen capture

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```powershell
pip install bleak mss numpy
```

3. Set the required environment variable for your device MAC address:

```powershell
$env:LED_DEVICE_MAC="AA:BB:CC:DD:EE:FF"
```

Optional:

```powershell
$env:LED_CHAR_UUID="0000ffd9-0000-1000-8000-00805f9b34fb"
```

## Run

```powershell
python app.py
```
