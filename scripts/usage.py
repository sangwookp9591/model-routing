#!/usr/bin/env python3
"""구독별 남은 사용량과 갱신 시각을 읽어 예산 상태를 판정한다.

설치된 CLI(claude, codex, agy)의 사용량 조회 기능만 부른다. 모델을 호출하지 않고,
인증 파일을 읽지 않으며, 계정 ID와 이메일은 출력하지 않는다.

  python3 usage.py                 표로 출력
  python3 usage.py --json          JSON으로 출력
  python3 usage.py --add "Copilot,72,2027-02-01T00:00:00Z,720"
                                   직접 읽을 수 없는 구독: 이름,사용률%,갱신 시각,창 길이(시간)
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python 3.8 이하
    ZoneInfo = None

TIMEOUT = 25
# 조회하려고 띄운 claude 안에서 mod가 다시 조회하지 않게 하는 표시
CHILD_ENV = {**os.environ, "MODEL_ROUTING_CHILD": "1"}
ORDER = ["여유", "보통", "부족", "소진"]
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()


# ---------- 판정 ----------

def judge(used, reset, minutes, now):
    """창 하나의 상태. 기준은 references/plans.md 4절과 같아야 한다."""
    left = None
    if reset is not None:
        left = max((reset - now).total_seconds() / 60, 0)
    pace = None
    if left is not None and minutes:
        elapsed = min(max(1 - left / minutes, 0.01), 1)
        pace = used / 100 / elapsed

    if used >= 100:
        state = "소진"
    elif pace is None:
        state = "부족" if used >= 80 else "보통" if used >= 50 else "여유"
    elif used >= 95 or (used >= 80 and pace > 1) or (used >= 30 and pace > 1.5):
        state = "부족"
    elif used >= 80 or (used >= 20 and pace > 1):
        state = "보통"
    else:
        state = "여유"

    hint = None
    if left is not None and minutes:
        short = minutes <= 24 * 60
        soon = left <= (60 if short else 24 * 60)
        if soon and state in ("부족", "소진"):
            hint = "곧 갱신: 기다리기"
        elif soon and not short and used <= 70:
            hint = "곧 갱신: 먼저 쓰기"
    return {"state": state, "pace": None if pace is None else round(pace, 2),
            "left_minutes": None if left is None else round(left), "hint": hint}


def window(name, used, reset, minutes, now, scope="all"):
    w = {"window": name, "used_percent": round(used, 1), "scope": scope,
         "resets_at": reset.isoformat() if reset else None, "window_minutes": minutes}
    w.update(judge(used, reset, minutes, now))
    return w


def pool(name, windows, plan=None, blocked=False):
    shared = [w for w in windows if w["scope"] == "all"]
    state = max((w["state"] for w in shared), key=ORDER.index) if shared else "알 수 없음"
    if blocked:
        state = "소진"
    return {"pool": name, "plan": plan, "state": state, "windows": windows}


# ---------- 읽기 ----------

def run(cmd):
    return subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True, timeout=TIMEOUT,
                          env=CHILD_ENV).stdout


def parse_claude_reset(text, now):
    """'Jan 6 at 4pm (Asia/Seoul)' 또는 '11:30pm (Asia/Seoul)' → datetime"""
    m = re.search(r"(?:([A-Z][a-z]{2})[a-z]* (\d{1,2})(?:,? at|,)? )?"
                  r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)(?: \(([^)]+)\))?", text)
    if not m:
        return None
    mon, day, hour, minute, ampm, tz = m.groups()
    try:
        zone = ZoneInfo(tz) if tz and ZoneInfo else None
    except Exception:
        return None
    local = now.astimezone(zone)
    hour = int(hour) % 12 + (12 if ampm == "pm" else 0)
    at = local.replace(hour=hour, minute=int(minute or 0), second=0, microsecond=0)
    if mon:
        if mon.lower() not in MONTHS:
            return None
        at = at.replace(month=MONTHS.index(mon.lower()) + 1, day=int(day))
        if at < local - timedelta(days=180):  # 연말에 읽은 내년 날짜
            at = at.replace(year=at.year + 1)
    elif at < local:
        at += timedelta(days=1)
    return at


def parse_claude(text, now):
    out = []
    for line in text.splitlines():
        m = re.match(r"Current (session|week)(?: \(([^)]+)\))?: ([\d.]+)% used(.*)", line.strip())
        if not m:
            continue
        kind, label, used, rest = m.groups()
        reset = parse_claude_reset(rest.split("resets", 1)[1], now) if "resets" in rest else None
        scope = "all" if label in (None, "all models") else label
        name = "5시간" if kind == "session" else "주간"
        out.append(window(name, float(used), reset, 300 if kind == "session" else 10080, now, scope))
    return out


def read_claude(now):
    data = json.loads(run(["claude", "-p", "/usage", "--output-format", "json",
                           "--no-session-persistence"]))
    if isinstance(data, list):
        data = data[-1]
    windows = parse_claude(data.get("result") or "", now)
    if not windows:
        raise ValueError("/usage 출력에서 한도를 찾지 못함 (API 키 사용 중이거나 형식이 바뀜)")
    plan = None
    try:
        auth = json.loads(run(["claude", "auth", "status"]))  # 이메일도 들어 있으므로 플랜만 꺼낸다
        plan = auth.get("planTier") or auth.get("subscriptionType")
    except Exception:
        pass
    return [pool("Claude", windows, plan)]


def parse_codex(result, now):
    limits = result.get("rateLimitsByLimitId") or {"codex": result.get("rateLimits") or {}}
    pools = []
    for key, lim in limits.items():
        windows = []
        for slot in ("primary", "secondary"):
            w = lim.get(slot)
            if not w:
                continue
            minutes, ts = w.get("windowDurationMins"), w.get("resetsAt")
            if ts and ts > 1e11:  # 밀리초로 오는 경우
                ts /= 1000
            reset = datetime.fromtimestamp(ts, timezone.utc) if ts else None
            name = {300: "5시간", 10080: "주간"}.get(minutes) or (f"{minutes // 60}시간" if minutes else slot)
            windows.append(window(name, float(w["usedPercent"]), reset, minutes, now))
        blocked = key == "codex" and result.get("ordinaryUsageAllowed") is False
        name = "Codex" if key == "codex" else f"Codex {lim.get('limitName') or key}"
        pools.append(pool(name, windows, lim.get("planType"), blocked))
    return pools


def read_codex(now):
    p = subprocess.Popen(["codex", "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, env=CHILD_ENV)
    timer = threading.Timer(TIMEOUT, p.kill)
    timer.start()
    try:
        for msg in ({"id": 1, "method": "initialize",
                     "params": {"clientInfo": {"name": "model-routing", "version": "1"}}},
                    {"method": "initialized"},
                    {"id": 2, "method": "account/rateLimits/read"}):
            p.stdin.write(json.dumps(msg) + "\n")
        p.stdin.flush()
        for line in p.stdout:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("id") == 2:
                if "error" in d:
                    raise ValueError("app-server가 한도를 주지 않음 (API 키 사용 중이거나 로그인 필요)")
                return parse_codex(d["result"], now)
        raise ValueError("app-server 응답 없음")
    finally:
        timer.cancel()
        p.kill()
        p.wait()


def parse_agy(data, now):
    pools = []
    for g in data["command"]["data"]["groups"]:
        windows = []
        for b in g["buckets"]:
            ts = b.get("reset_time")
            reset = datetime.fromisoformat(ts.replace("Z", "+00:00")) if ts else None
            weekly = b.get("window") == "weekly"
            # 값이 빠진 것과 0을 구분한다. 빠졌으면 남은 양을 모르는 것이다.
            if b.get("remaining_fraction") is None:
                continue
            windows.append(window("주간" if weekly else "5시간", (1 - b["remaining_fraction"]) * 100,
                                  reset, 10080 if weekly else 300, now))
        pools.append(pool("Antigravity " + g["name"].replace(" Models", "").replace(" models", ""), windows))
    return pools


def read_agy(now):
    return parse_agy(json.loads(run(["agy", "usage", "--json"])), now)


READERS = {"claude": ("Claude", read_claude), "codex": ("Codex", read_codex), "agy": ("Antigravity", read_agy)}


def safe(cmd, now):
    name, reader = READERS[cmd]
    try:
        return reader(now)
    except subprocess.TimeoutExpired:
        reason = f"{TIMEOUT}초 안에 응답 없음"
    except Exception as e:
        reason = str(e) if isinstance(e, ValueError) and not isinstance(e, json.JSONDecodeError) \
            else f"읽기 실패 ({type(e).__name__})"
    return [{"pool": name, "plan": None, "state": "알 수 없음", "windows": [], "reason": reason}]


def collect(now, only=None):
    """설치된 CLI를 동시에 읽는다. only는 읽을 구독 이름(Claude, Codex, Antigravity)이다."""
    found = [c for c, (name, _) in READERS.items() if shutil.which(c) and (only is None or name in only)]
    if not found:
        return []
    with ThreadPoolExecutor(max_workers=len(found)) as ex:
        return [p for ps in ex.map(lambda c: safe(c, now), found) for p in ps]


def manual(spec, now):
    try:
        name, used, reset, hours = [s.strip() for s in spec.split(",")]
        at = datetime.fromisoformat(reset.replace("Z", "+00:00")) if reset else None
        if at and at.tzinfo is None:
            at = at.astimezone()
        minutes = int(float(hours) * 60) if hours else None
        return pool(name, [window("직접 입력", float(used), at, minutes, now)])
    except ValueError:
        sys.exit(f'--add 형식 오류: "{spec}"\n"이름,사용률%,갱신 시각(ISO 8601),창 길이(시간)". 모르는 값은 비운다.')


# ---------- 출력 ----------

def span(minutes):
    if minutes is None:
        return "모름"
    d, h, m = minutes // 1440, minutes % 1440 // 60, minutes % 60
    return f"{d}일 {h}시간" if d else f"{h}시간 {m}분" if h else f"{m}분"


def table(pools):
    rows = ["| 구독 | 상태 | 창 | 사용률 | 갱신 (남은 시간) | 소진 속도 | 힌트 |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for p in pools:
        name = p["pool"] + (f" ({p['plan']})" if p["plan"] else "")
        if not p["windows"]:
            rows.append(f"| {name} | {p['state']} | — | — | — | — | {p.get('reason') or '—'} |")
        for w in p["windows"]:
            at = datetime.fromisoformat(w["resets_at"]).astimezone().strftime("%m-%d %H:%M") if w["resets_at"] else "—"
            label = w["window"] + ("" if w["scope"] == "all" else f" · {w['scope']} 전용")
            rows.append(f"| {name} | {p['state']} | {label} | {w['used_percent']:g}% | {at} ({span(w['left_minutes'])}) | "
                        f"{'—' if w['pace'] is None else w['pace']} | {w['hint'] or '—'} |")
    return "\n".join(rows)


def main():
    ap = argparse.ArgumentParser(description="구독별 남은 사용량과 예산 상태")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--add", action="append", default=[], metavar="이름,사용률,갱신시각,창시간")
    args = ap.parse_args()
    now = datetime.now(timezone.utc)
    extra = [manual(s, now) for s in args.add]
    pools = collect(now) + extra
    if args.json:
        print(json.dumps({"checked_at": now.isoformat(), "pools": pools}, ensure_ascii=False, indent=2))
    elif pools:
        print(table(pools))
    else:
        print("읽을 수 있는 구독이 없다. --add로 직접 넣거나 사용자에게 묻는다.")


if __name__ == "__main__":
    main()
