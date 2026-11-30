"""Aquanot® test cases"""

import unittest

from src.pyzctrl.devices.aquanot import AquanotFit508
from src.pyzctrl.devices.battery import ZControlBatteryDevice
from src.pyzctrl.devices.connection import ZControlDeviceConnection
from src.pyzctrl.devices.float import ZControlFloatDevice
from src.pyzctrl.devices.pump import ZControlPumpDevice
from tests.utils import MockDeviceConnection, read_file


class AquanotFit508Tests(unittest.TestCase):
    """Test cases for the Aquanot® Fit 508 device."""

    def test_valid_status(self):
        """Tests parsing of a valid status.xml file."""
        device = AquanotFit508(
            MockDeviceConnection({"status.xml": read_file("valid_status.xml")})
        )
        device.update()
        self.assertEqual(device.device_id, "test_device")
        self.assertEqual(device.firmware_version, "1.40")
        self.assertEqual(device.system_uptime, 920172.1)
        self.assertEqual(device.is_self_test_running, False)

        # ZControlBatteryDevice
        self.assertEqual(device.is_primary_power_missing, True)
        backup_battery = device.batteries[
            ZControlBatteryDevice.Battery.Type.BACKUP
        ]
        self.assertEqual(backup_battery.voltage, 12.85)
        self.assertEqual(backup_battery.current, 0)
        self.assertEqual(backup_battery.is_charging, False)
        self.assertEqual(backup_battery.is_low, False)
        self.assertEqual(backup_battery.is_missing, False)
        self.assertEqual(backup_battery.is_bad, False)
        self.assertEqual(backup_battery.is_polarity_reversed, False)

        # ZControlFloatDevice
        operational_float: ZControlFloatDevice.Float = device.floats[
            ZControlFloatDevice.Float.Type.OPERATIONAL
        ]
        self.assertEqual(operational_float.is_active, False)
        self.assertEqual(operational_float.activation_count, 2)
        self.assertEqual(operational_float.is_malfunctioning, False)
        self.assertEqual(operational_float.is_missing, False)
        self.assertEqual(operational_float.never_present, False)

        high_water_float: ZControlFloatDevice.Float = device.floats[
            ZControlFloatDevice.Float.Type.HIGH_WATER
        ]
        self.assertEqual(high_water_float.is_active, False)
        self.assertEqual(high_water_float.activation_count, 0)
        self.assertEqual(high_water_float.is_malfunctioning, None)
        self.assertEqual(high_water_float.is_missing, False)
        self.assertEqual(high_water_float.never_present, False)

        # ZControlPumpDevice
        dc_pump = device.pumps[ZControlPumpDevice.Pump.Type.DC]
        self.assertEqual(dc_pump.current, 0)
        self.assertEqual(dc_pump.is_running, False)
        self.assertEqual(dc_pump.runtime, 78.8)
        self.assertEqual(dc_pump.airlock_detected, False)
        self.assertEqual(dc_pump.has_low_current, False)
        self.assertEqual(dc_pump.has_cycled, False)
        self.assertEqual(dc_pump.has_locked_rotor_current, False)
        self.assertEqual(dc_pump.has_no_current, False)

    def test_pump_fault_alarms(self):
        """Pump fault alarm bits must decode onto pump/battery attributes."""
        status = read_file("valid_status.xml").replace(
            "<alarms>1</alarms>", "<alarms>17288</alarms>"
        )
        device = AquanotFit508(MockDeviceConnection({"status.xml": status}))
        device.update()

        backup_battery = device.batteries[
            ZControlBatteryDevice.Battery.Type.BACKUP
        ]
        self.assertEqual(backup_battery.is_polarity_reversed, True)

        dc_pump = device.pumps[ZControlPumpDevice.Pump.Type.DC]
        self.assertEqual(dc_pump.has_low_current, True)
        self.assertEqual(dc_pump.has_cycled, True)
        self.assertEqual(dc_pump.has_locked_rotor_current, True)
        self.assertEqual(dc_pump.has_no_current, True)

        # Bits that are not set in this fixture stay False.
        self.assertEqual(device.is_primary_power_missing, False)
        self.assertEqual(backup_battery.is_low, False)
        self.assertEqual(backup_battery.is_bad, False)

    def test_malformed_status_raises_parse_error(self):
        """Malformed status.xml must raise ParseError, not ExpatError."""
        device = AquanotFit508(
            MockDeviceConnection({"status.xml": "<response><deviceid>oops"})
        )
        with self.assertRaises(ZControlDeviceConnection.ParseError):
            device.update()

    def test_empty_status_raises_parse_error(self):
        """An empty status.xml body must raise ParseError."""
        device = AquanotFit508(MockDeviceConnection({"status.xml": ""}))
        with self.assertRaises(ZControlDeviceConnection.ParseError):
            device.update()

    def test_status_without_response_raises_parse_error(self):
        """Valid XML without a <response> element must raise ParseError."""
        device = AquanotFit508(
            MockDeviceConnection(
                {"status.xml": "<?xml version='1.0'?><other></other>"}
            )
        )
        with self.assertRaises(ZControlDeviceConnection.ParseError):
            device.update()

    def test_partial_status_reads_missing_fields_as_none(self):
        """A status.xml with missing attributes must not crash update()."""
        status = (
            "<?xml version='1.0' encoding='utf-8'?>"
            "<response><deviceid>test_device</deviceid>"
            "<firm>1.40</firm></response>"
        )
        device = AquanotFit508(MockDeviceConnection({"status.xml": status}))
        device.update()
        self.assertEqual(device.device_id, "test_device")
        self.assertEqual(device.firmware_version, "1.40")
        self.assertIsNone(device.system_uptime)
        self.assertIsNone(device.is_primary_power_missing)
        backup_battery = device.batteries[
            ZControlBatteryDevice.Battery.Type.BACKUP
        ]
        self.assertIsNone(backup_battery.voltage)
        self.assertIsNone(backup_battery.is_low)
        operational_float = device.floats[
            ZControlFloatDevice.Float.Type.OPERATIONAL
        ]
        self.assertIsNone(operational_float.is_active)
        self.assertIsNone(operational_float.activation_count)
        dc_pump = device.pumps[ZControlPumpDevice.Pump.Type.DC]
        self.assertIsNone(dc_pump.current)
        self.assertIsNone(dc_pump.is_running)

    def test_unknown_fields_are_ignored(self):
        """Unknown attributes in status.xml must not break update()."""
        status = read_file("valid_status.xml").replace(
            "</response>", "<somethingnew>42</somethingnew></response>"
        )
        device = AquanotFit508(MockDeviceConnection({"status.xml": status}))
        device.update()
        self.assertEqual(device.device_id, "test_device")
        self.assertEqual(device.firmware_version, "1.40")


if __name__ == "__main__":
    unittest.main()
