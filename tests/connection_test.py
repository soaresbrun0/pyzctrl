"""Connection exception test cases"""

import unittest

from src.pyzctrl.devices.connection import ZControlDeviceConnection


class ConnectionErrorTests(unittest.TestCase):
    """Test cases for the connection exceptions."""

    def test_timeout_is_connection_error(self):
        """A timeout must be catchable as a ConnectionError."""
        self.assertTrue(
            issubclass(
                ZControlDeviceConnection.ConnectionTimeoutError,
                ZControlDeviceConnection.ConnectionError,
            )
        )
        try:
            raise ZControlDeviceConnection.ConnectionTimeoutError(
                "http://192.168.1.50"
            )
        except ZControlDeviceConnection.ConnectionError:
            caught = True
        else:
            caught = False
        self.assertTrue(caught)

    def test_timeout_message_renders_as_plain_string(self):
        """str() of a timeout must render as a plain message, not a tuple."""
        exc = ZControlDeviceConnection.ConnectionTimeoutError(
            "http://192.168.1.50"
        )
        rendered = str(exc)
        self.assertIsInstance(rendered, str)
        self.assertFalse(rendered.startswith("("))
        self.assertIn("http://192.168.1.50", rendered)

    def test_error_message_includes_reason_once(self):
        """The message must include the reason once, not duplicate itself."""
        exc = ZControlDeviceConnection.ConnectionError(
            "http://192.168.1.50", "connection refused"
        )
        self.assertEqual(
            str(exc),
            "Failed to connect to http://192.168.1.50; connection refused",
        )

    def test_error_message_without_reason(self):
        """Without a reason the message is just the failed URL."""
        exc = ZControlDeviceConnection.ConnectionError("http://192.168.1.50")
        self.assertEqual(str(exc), "Failed to connect to http://192.168.1.50")


if __name__ == "__main__":
    unittest.main()
