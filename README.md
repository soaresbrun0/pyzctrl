# PyZCtrl

Unofficial Python API to interact with select ZControl® devices.

## Install

```text
pip install pyzctrl
```

## Quickstart

```python
from pyzctrl import AquanotFit508, ZControlDeviceHTTPConnection

connection = ZControlDeviceHTTPConnection("http://192.168.1.50/")
device = AquanotFit508(connection)
device.update()

print(device.device_id)
print(device.batteries)  # backup battery voltage, current, state
print(device.floats)     # operational and high-water floats
print(device.pumps)      # DC pump current, runtime, state
```

The connection also exposes `perform_self_test()`, `silence_alarms()` and
`acknowledge_faults()` on the device (note: acknowledging faults resets the
device).

## Supported devices

- Zoeller Aquanot® Fit 508 battery backup sump pump system.

## Design

Local polling, no cloud. The library talks to the device's built-in web
server over plain HTTP on the LAN and reads one `status.xml` document per
poll — no ZControl account, no credentials, and nothing leaves the LAN.

Polling is deliberately fast by default in the Home Assistant integration
(5 seconds): the poll interval is the detection latency for the high-water
alarm and pump faults, and one tiny XML GET per poll is negligible load for
the controller. For a safety device, fast detection is worth more than
saving requests.
