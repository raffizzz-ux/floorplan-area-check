"""Runs against a local stand-in for the Grok Responses API, so no key is needed."""
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from ask_grok import GrokError, ask


class FakeGrok(BaseHTTPRequestHandler):
    requests = []
    mode = "tool_then_answer"

    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeGrok.requests.append({"path": self.path, "auth": self.headers.get("Authorization"), "body": body})
        if self.headers.get("Authorization") != "Bearer test-key":
            return self._send(401, {"error": "bad key"})
        outputs = [item for item in body["input"] if item.get("type") == "function_call_output"]
        if FakeGrok.mode == "always_tool" or not outputs:
            return self._send(200, {
                "id": "resp_1",
                "output": [{
                    "type": "function_call", "name": "room_size", "call_id": "call_1",
                    "arguments": json.dumps({"name": "Bedroom", "width": "14'-0\"", "depth": "12'-6\""}),
                }],
            })
        result = json.loads(outputs[0]["output"])
        text = f"The bedroom is {result['finished_width']} by {result['finished_depth']}."
        self._send(200, {"id": "resp_2", "output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}]})

    def _send(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class AskGrokTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), FakeGrok)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}/v1"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        FakeGrok.requests, FakeGrok.mode = [], "tool_then_answer"

    def test_tool_round_trip(self):
        log = []
        answer = ask("How big is the bedroom really?", api_key="test-key", base_url=self.base, log=log)
        self.assertEqual(answer, "The bedroom is 13'-6\" by 12'-0\".")
        self.assertEqual(log[0]["tool"], "room_size")
        first, second = FakeGrok.requests
        self.assertEqual(first["path"], "/v1/responses")
        self.assertEqual({tool["name"] for tool in first["body"]["tools"]}, {"room_size", "clear_span", "conditioned_area"})
        self.assertTrue(all(tool["type"] == "function" for tool in first["body"]["tools"]))
        self.assertEqual(second["body"]["previous_response_id"], "resp_1")
        self.assertEqual(second["body"]["input"][0]["call_id"], "call_1")

    def test_bad_key_is_reported(self):
        with self.assertRaises(GrokError) as caught:
            ask("hi", api_key="wrong", base_url=self.base)
        self.assertIn("401", str(caught.exception))

    def test_stops_if_grok_never_answers(self):
        FakeGrok.mode = "always_tool"
        with self.assertRaises(GrokError):
            ask("hi", api_key="test-key", base_url=self.base, max_rounds=3)
        self.assertEqual(len(FakeGrok.requests), 3)

    def test_unreachable(self):
        with self.assertRaises(GrokError):
            ask("hi", api_key="test-key", base_url="http://127.0.0.1:1/v1", timeout=2)


if __name__ == "__main__":
    unittest.main()
