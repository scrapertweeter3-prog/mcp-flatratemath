import unittest

from server import handle


class CostPerRequestValidationTests(unittest.TestCase):
    def _call(self, **arguments):
        return handle(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "cost_per_request", "arguments": arguments},
            }
        )

    def test_rejects_negative_rate(self):
        response = self._call(mode="flat", rate=-5995, months=12, requests=30)

        self.assertTrue(response["result"]["isError"])
        self.assertIn("rate must not be negative", response["result"]["content"][0]["text"])

    def test_rejects_zero_months(self):
        response = self._call(mode="flat", rate=5995, months=0, requests=30)

        self.assertTrue(response["result"]["isError"])
        self.assertIn("months must be at least 1", response["result"]["content"][0]["text"])

    def test_rejects_zero_requests(self):
        response = self._call(mode="flat", rate=5995, months=12, requests=0)

        self.assertTrue(response["result"]["isError"])
        self.assertIn("requests must be at least 1", response["result"]["content"][0]["text"])


class InitializeProtocolVersionTests(unittest.TestCase):
    def _initialize(self, client_version=None):
        params = {}
        if client_version is not None:
            params["protocolVersion"] = client_version
        return handle({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": params,
        })

    def test_echoes_client_protocol_version(self):
        response = self._initialize(client_version="2025-06-12")
        self.assertEqual(response["result"]["protocolVersion"], "2025-06-12")

    def test_falls_back_to_server_version_when_client_omits_it(self):
        response = self._initialize(client_version=None)
        self.assertEqual(response["result"]["protocolVersion"], "2024-11-05")


if __name__ == "__main__":
    unittest.main()
