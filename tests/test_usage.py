import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import usage as u

NOW = datetime(2027, 1, 1, 10, 0, tzinfo=timezone.utc)
WEEK = 10080


def j(used, left_h, minutes=WEEK):
    return u.judge(used, NOW + timedelta(hours=left_h), minutes, NOW)


class Judge(unittest.TestCase):
    def test_states(self):
        self.assertEqual(j(11, 150)["state"], "여유")
        self.assertEqual(j(37, 117)["state"], "보통")    # 이대로면 갱신 전에 한도를 넘는다
        self.assertEqual(j(60, 16.8)["state"], "여유")   # 90% 지났는데 60%만 썼다
        self.assertEqual(j(85, 8)["state"], "보통")      # 많이 썼지만 곧 갱신된다
        self.assertEqual(j(85, 60)["state"], "부족")
        self.assertEqual(j(35, 140)["state"], "부족")
        self.assertEqual(j(100, 60)["state"], "소진")

    def test_early_window_noise(self):
        self.assertEqual(j(8, 166)["state"], "여유")

    def test_no_reset(self):
        self.assertEqual([u.judge(x, None, WEEK, NOW)["state"] for x in (40, 60, 90)], ["여유", "보통", "부족"])

    def test_hints(self):
        self.assertEqual(j(40, 10)["hint"], "곧 갱신: 먼저 쓰기")
        self.assertEqual(j(98, 0.5, 300)["hint"], "곧 갱신: 기다리기")
        self.assertIsNone(j(10, 0.5, 300)["hint"])


class Parse(unittest.TestCase):
    def test_claude(self):
        text = ("Current session: 7% used · 21m of 5h · resets Jan 1 at 11:30pm (Asia/Seoul)\n"
                "Current week (all models): 37% used · day 3 of 7 · resets Jan 6 at 4pm (Asia/Seoul)\n"
                "Current week (Fable): 100% used · resets Jan 6 at 4pm (Asia/Seoul)\n")
        w = u.parse_claude(text, NOW)
        self.assertEqual([x["resets_at"] for x in w[:2]],
                         ["2027-01-01T23:30:00+09:00", "2027-01-06T16:00:00+09:00"])
        self.assertEqual(w[2]["scope"], "Fable")
        self.assertEqual(u.pool("Claude", w)["state"], "보통")  # Fable 전용 창은 전체 상태에 넣지 않는다

    def test_claude_year_rollover_and_time_only(self):
        dec = datetime(2026, 12, 30, 10, 0, tzinfo=timezone.utc)
        self.assertEqual(u.parse_claude_reset("Jan 6 at 4pm (Asia/Seoul)", dec).year, 2027)
        self.assertEqual(u.parse_claude_reset("12:15am (UTC)", NOW).isoformat(), "2027-01-02T00:15:00+00:00")

    def test_codex(self):
        lim = {"primary": {"usedPercent": 11, "windowDurationMins": WEEK, "resetsAt": 1799371909},
               "secondary": None, "planType": "plus"}
        ok = u.parse_codex({"rateLimits": lim}, NOW)[0]
        self.assertEqual((ok["state"], ok["plan"]), ("여유", "plus"))
        self.assertEqual(u.parse_codex({"rateLimits": lim, "ordinaryUsageAllowed": False}, NOW)[0]["state"], "소진")

    def test_agy(self):
        def data(b):
            return {"command": {"data": {"groups": [{"name": "Gemini Models", "buckets": [b]}]}}}
        full = u.parse_agy(data({"window": "weekly", "remaining_fraction": 1}), NOW)[0]
        self.assertEqual(full["state"], "여유")
        self.assertEqual(u.parse_agy(data({"window": "5h"}), NOW)[0]["state"], "알 수 없음")


if __name__ == "__main__":
    unittest.main()
