"""HTTP connection test cases"""

import unittest
from unittest import mock

from src.pyzctrl.devices import connection as connection_module
from src.pyzctrl.devices.connection import ZControlDeviceHTTPConnection


class HTTPConnectionTests(unittest.TestCase):
    """Test cases for the HTTP device connection."""

    def test_base_url_with_path_keeps_path_segment(self):
        """A base URL with a path must not lose it when fetching."""
        captured = {}

        def fake_get(url, timeout):
            captured["url"] = url
            response = mock.Mock()
            response.text = "<response/>"
            response.raise_for_status.return_value = None
            return response

        with mock.patch.object(connection_module.requests, "get", fake_get):
            conn = ZControlDeviceHTTPConnection("http://192.168.1.50/zc")
            conn.fetch_resource("status.xml")
        self.assertEqual(captured["url"], "http://192.168.1.50/zc/status.xml")

    def test_base_url_with_trailing_slash_unchanged(self):
        """A base URL that already ends with '/' is left alone."""
        conn = ZControlDeviceHTTPConnection("http://192.168.1.50/zc/")
        self.assertEqual(conn.base_url, "http://192.168.1.50/zc/")


if __name__ == "__main__":
    unittest.main()
