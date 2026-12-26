"""Parser, formatter and mocked-Telegram tests. No network, no token."""
import json
import unittest

from weatherbot.app import handle_update, reply_text
from weatherbot.data import load_places
from weatherbot.formatter import format_best, format_month
from weatherbot.parser import find_month, parse_query
from weatherbot.telegram import TelegramClient

PLACES = load_places()


class DataTest(unittest.TestCase):
    def test_158_places_12_months(self):
        self.assertEqual(len(PLACES), 158)
        for place in PLACES:
            self.assertEqual(len(place["months"]), 12, place["slug"])


class ParserTest(unittest.TestCase):
    def test_bali_in_march(self):
        q = parse_query("Bali in March", PLACES)
        self.assertEqual(q.place["slug"], "bali")
        self.assertEqual(q.month, 3)
        self.assertEqual(q.kind, "month")

    def test_month_first_and_abbreviations(self):
        self.assertEqual(parse_query("March in Bali", PLACES).month, 3)
        self.assertEqual(parse_query("bali mar weather", PLACES).month, 3)
        self.assertEqual(parse_query("/weather Tokyo Oct", PLACES).place["slug"], "tokyo")
        self.assertEqual(find_month("in Sept please"), 9)

    def test_best_time_and_bare_place(self):
        q = parse_query("best time to visit Bali", PLACES)
        self.assertEqual((q.place["slug"], q.kind), ("bali", "best"))
        self.assertEqual(parse_query("/best Iceland", PLACES).kind, "best")
        self.assertEqual(parse_query("Lisbon", PLACES).kind, "best")

    def test_aliases_and_longest_match(self):
        self.assertEqual(parse_query("NYC in December", PLACES).place["slug"],
                         "new-york-city")
        self.assertEqual(parse_query("New York City in June", PLACES).place["slug"],
                         "new-york-city")
        self.assertEqual(parse_query("Saigon in January", PLACES).place["slug"],
                         "ho-chi-minh-city")

    def test_unknown_place(self):
        self.assertIsNone(parse_query("Atlantis in March", PLACES))
        self.assertIsNone(parse_query("", PLACES))
        self.assertIn("158 destinations", reply_text("Atlantis in March", PLACES))


class FormatterTest(unittest.TestCase):
    def test_bali_march_real_figures(self):
        bali = next(p for p in PLACES if p["slug"] == "bali")
        text = format_month(bali, 3)
        self.assertIn("Bali in March", text)
        self.assertIn("28.2°C", text)          # real avg high from the dataset
        self.assertIn("24.4 rain days", text)  # real rain days
        self.assertIn("August", text)          # best month
        self.assertIn("https://worldweatherweb.com/weather/bali/march/", text)

    def test_best_lists_august_first_for_bali(self):
        bali = next(p for p in PLACES if p["slug"] == "bali")
        text = format_best(bali)
        self.assertIn("1. August", text)


class MockedTelegramTest(unittest.TestCase):
    def test_handle_update_sends_reply_via_mock_client(self):
        sent = []

        class FakeClient:
            def send_message(self, chat_id, text):
                sent.append((chat_id, text))
                return {"ok": True}

        update = {"update_id": 1, "message": {
            "chat": {"id": 42}, "text": "Bali in March"}}
        handle_update(update, FakeClient(), PLACES)
        self.assertEqual(sent[0][0], 42)
        self.assertIn("Bali in March", sent[0][1])

    def test_start_command_and_non_text_update(self):
        self.assertIn("Bali in March", reply_text("/start", PLACES))

        class FakeClient:
            def send_message(self, chat_id, text):  # pragma: no cover
                raise AssertionError("should not send")

        self.assertIsNone(handle_update({"update_id": 2, "message": {
            "chat": {"id": 1}, "photo": []}}, FakeClient(), PLACES))

    def test_client_posts_to_bot_api_with_mocked_opener(self):
        requests = []

        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps({"ok": True, "result": {}}).encode()

        def fake_opener(request):
            requests.append(request)
            return FakeResponse()

        client = TelegramClient("TESTTOKEN", opener=fake_opener)
        client.send_message(42, "hello")
        self.assertIn("/botTESTTOKEN/sendMessage", requests[0].full_url)
        self.assertEqual(json.loads(requests[0].data),
                         {"chat_id": 42, "text": "hello",
                          "disable_web_page_preview": True})

    def test_empty_token_rejected(self):
        with self.assertRaises(ValueError):
            TelegramClient("")


if __name__ == "__main__":
    unittest.main()
