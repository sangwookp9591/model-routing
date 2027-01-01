import json
import os
import pathlib
import stat
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import routing as r

PROFILE = {"subscriptions": [{"name": "Claude", "plan": "max_5x", "source": "auto", "send_code": True},
                             {"name": "Codex", "plan": "plus", "source": "auto", "send_code": True},
                             {"name": "Antigravity", "source": "auto", "send_code": False}],
           "consent": {"headless": True, "worktree": True, "log": True}}


def step(**k):
    return {"step": "원인 분석", "tier": "T2 코딩", "model": "gpt-6.3-astra", "effort": "medium", "pool": "Codex",
            "env": "worktree", "reason": "1순위이고 Codex 여유", "check": "재현 테스트", **k}


class Table(unittest.TestCase):
    def test_every_tier_is_read_from_skill(self):
        first, every = r.load_table((ROOT / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(sorted(first), sorted(r.TIERS))
        self.assertEqual(first["T2 코딩"], [("astra", "medium")])
        self.assertEqual(set(first["T2 글"]), {("opus", "medium"), ("opus", "high")})
        self.assertIn(("sonnet", "low"), every["T1 코딩"])

    def test_model_key(self):
        self.assertEqual([r.model_key(m) for m in ("claude-opus-5-6", "gpt-6.2-sol", "gemini-4-neon-high", "Sonnet 5.6", "glm-5", "console")],
                         ["opus", "sol", "neon", "sonnet", None, None])


class Cli(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.home = pathlib.Path(self.dir.name) / "home"

    def run_cli(self, *args, data=None, session="s1"):
        env = {**os.environ, "MODEL_ROUTING_HOME": str(self.home), "CLAUDE_CODE_SESSION_ID": session, "CODEX_THREAD_ID": ""}
        return subprocess.run([sys.executable, str(ROOT / "scripts/routing.py"), *args], env=env, text=True,
                              input=json.dumps(data) if data is not None else "", capture_output=True)

    def save(self, **consent):
        p = json.loads(json.dumps(PROFILE))
        p["consent"].update(consent)
        self.assertEqual(self.run_cli("setup", "--save", data=p).returncode, 0)

    def cache(self, state_used):
        at = datetime.now(timezone.utc)
        pools = [r.usage.pool(n, [r.usage.window("주간", u, at + timedelta(days=3), 10080, at)]) for n, u in state_used.items()]
        self.home.mkdir(exist_ok=True)
        (self.home / "usage.json").write_text(json.dumps({"checked_at": at.isoformat(), "pools": pools}))

    def log(self, *steps):
        out = self.run_cli("log", data={"task": "누수 수정", "harness": "Claude Code", "steps": list(steps)})
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def view(self):
        return json.loads(self.run_cli("view").stdout)

    def test_nothing_is_written_before_consent(self):
        self.assertFalse(self.view()["configured"])
        self.assertNotEqual(self.run_cli("log", data={}).returncode, 0)
        self.run_cli("launch", "--via", "codex", "--session", "s1")
        self.assertFalse(self.home.exists())

    def test_setup_needs_explicit_answers(self):
        bad = {"subscriptions": [{"name": "Codex", "source": "auto"}], "consent": PROFILE["consent"]}
        out = self.run_cli("setup", "--save", data=bad)
        self.assertIn("send_code", out.stderr)
        self.assertFalse(self.home.exists())

    def test_files_are_private(self):
        self.save()
        self.log(step())
        for f in ("config.json", "log.jsonl"):
            self.assertEqual(stat.S_IMODE((self.home / f).stat().st_mode), 0o600)

    def test_log_off(self):
        self.save(log=False)
        self.assertEqual(self.run_cli("log", data={}).returncode, 0)
        self.assertFalse((self.home / "log.jsonl").exists())

    def test_reason_is_required(self):
        self.save()
        out = self.run_cli("log", data={"task": "x", "harness": "y", "steps": [step(reason=" ")]})
        self.assertIn("reason", out.stderr)

    def test_flags(self):
        self.save(headless=False)
        self.cache({"Codex": 100, "Claude": 10})
        self.log(step(),
                 step(model="claude-opus-5-6", pool="Claude", env="하위 에이전트"),
                 step(tier="T2 권한", model="gpt-6.3-astra", env="다른 CLI"),
                 step(model="claude-fable-5-2", effort="high", pool="Claude", env="현재 세션"),
                 step(tier="T1 판단", model="gemini-4-neon-medium", pool="Antigravity Gemini"))
        f = [s["flags"] for s in self.view()["plans"][0]["steps"]]
        self.assertEqual(f[0], ["규칙 위반: 소진된 구독"])
        self.assertEqual(f[1], ["1순위와 다름"])
        self.assertIn("규칙 위반: 권한 작업을 현재 세션 밖에서 실행", f[2])
        self.assertIn("규칙 위반: 권한 작업에 제외된 모델", f[2])
        self.assertIn("규칙 위반: 허용하지 않은 헤드리스 실행", f[2])
        self.assertIn("규칙 위반: 승인 기록 없는 Fable", f[3])
        self.assertIn("규칙 위반: 코드 전송을 허용하지 않은 구독", f[4])

    def test_result_and_review(self):
        self.save()
        ident = self.log(step(), step(tier="T1 코딩", model="gpt-6.2-sol")).split()[2]
        self.run_cli("launch", "--via", "codex", "--session", "s1", "--model", "gpt-6.3-astra")
        bad = self.run_cli("result", data={"id": ident, "step": 3, "result": "통과", "evidence": "x"})
        self.assertNotEqual(bad.returncode, 0)
        ok = self.run_cli("result", data={"id": ident, "step": 1, "result": "승격", "evidence": "테스트 2회 실패",
                                          "actual_model": "claude-opus-5-6"})
        self.assertEqual(ok.returncode, 0, ok.stderr)
        s = self.view()["plans"][0]["steps"]
        self.assertEqual((s[0]["launched"], s[1]["launched"]), (True, False))
        self.assertIn("실제 모델이 다름: claude-opus-5-6", s[0]["flags"])
        text = self.run_cli("review").stdout
        self.assertIn("| T2 코딩 | astra / medium | 1 | 0 | 0 | 1 | 0 | 0 |", text)
        self.assertIn("실행 기록을 찾지 못함", text)

    def test_broken_line_is_skipped(self):
        self.save()
        self.log(step())
        with open(self.home / "log.jsonl", "a") as f:
            f.write('{"type": "pl')
        self.assertEqual(len(self.view()["plans"]), 1)

    def test_cache_past_reset_is_dropped(self):
        self.save()
        at = datetime.now(timezone.utc)
        w = r.usage.window("5시간", 90, at - timedelta(minutes=1), 300, at)
        (self.home / "usage.json").write_text(json.dumps({"checked_at": at.isoformat(), "pools": [r.usage.pool("Codex", [w])]}))
        self.assertIsNone(self.view()["usage"])


if __name__ == "__main__":
    unittest.main()
