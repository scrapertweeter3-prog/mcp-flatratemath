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


if __name__ == "__main__":
    unittest.main()


class MalformedParamsTests(unittest.TestCase):
    def test_non_object_request_is_answered_not_crashing(self):
        response = handle([1, 2, 3])
        self.assertEqual(response["error"]["code"], -32600)

    def test_tools_call_with_string_params_does_not_crash(self):
        response = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                           "params": "oops"})
        self.assertEqual(response["error"]["code"], -32602)

    def test_tools_call_with_array_params_does_not_crash(self):
        response = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                           "params": [1, 2]})
        self.assertEqual(response["error"]["code"], -32602)

    def test_tools_call_with_string_arguments_does_not_crash(self):
        response = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                           "params": {"name": "cost_per_request", "arguments": "oops"}})
        self.assertEqual(response["error"]["code"], -32602)

    def test_tools_call_with_array_arguments_does_not_crash(self):
        response = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                           "params": {"name": "cost_per_request", "arguments": [1, 2]}})
        self.assertEqual(response["error"]["code"], -32602)

    def test_compare_lanes_with_non_string_lanes_entry_does_not_crash(self):
        for entry in ("oops", 42, None):
            response = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                               "params": {"name": "compare_lanes",
                                          "arguments": {"lanes": [entry]}}})
            self.assertTrue(response.get("result", {}).get("isError"), str(entry))
            self.assertIn("error", response["result"]["content"][0]["text"])

    def test_compare_lanes_with_non_array_lanes_does_not_crash(self):
        response = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                           "params": {"name": "compare_lanes",
                                      "arguments": {"lanes": "oops"}}})
        self.assertTrue(response.get("result", {}).get("isError"))

    def test_initialize_with_non_object_params_does_not_crash(self):
        response = handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                           "params": "oops"})
        self.assertEqual(response["error"]["code"], -32602)
