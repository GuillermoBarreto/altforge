import io
import json
import os
import unittest
from unittest import mock

from altforge.ai import VisionClient


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class VisionClientTests(unittest.TestCase):
    def test_describe_posts_image_and_returns_text(self):
        seen = {}

        def opener(req):
            seen["url"] = req.full_url
            seen["body"] = json.loads(req.data.decode())
            payload = {"choices": [{"message": {"content": "A rack of servers."}}]}
            return FakeResponse(json.dumps(payload).encode())

        client = VisionClient("test-key", opener=opener)
        self.assertEqual(client.describe("https://example.com/rack.jpg", "Tour"),
                         "A rack of servers.")
        self.assertTrue(seen["url"].endswith("/chat/completions"))
        content = seen["body"]["messages"][0]["content"]
        self.assertEqual(content[1]["image_url"]["url"], "https://example.com/rack.jpg")

    def test_local_path_is_rejected(self):
        with self.assertRaises(ValueError):
            VisionClient("k").describe("images/local.jpg")

    def test_from_env_without_key_is_none(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(VisionClient.from_env())

    def test_from_env_reads_key_and_model(self):
        env = {"OPENAI_API_KEY": "k", "ALTFORGE_MODEL": "some-vision-model"}
        with mock.patch.dict(os.environ, env, clear=True):
            client = VisionClient.from_env()
            self.assertEqual(client.model, "some-vision-model")


if __name__ == "__main__":
    unittest.main()
