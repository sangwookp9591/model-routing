#!/usr/bin/env python3
"""model-routing의 설정, 사용량 캐시, 배치 로그를 다룬다.

  routing.py detect                설치된 CLI와 로그인·플랜·사용량 확인 (저장하지 않음)
  routing.py setup --save < JSON   사용자가 승인한 설정 저장
  routing.py status [--fresh]      설정과 사용량. 10분 안의 값은 다시 읽지 않음
  routing.py log < JSON            배치와 이유 기록. 기록 번호를 출력
  routing.py result < JSON         단계의 결과 기록
  routing.py review [--days N]     배치 점검: 표와 다른 배치, 규칙 위반, 결과, 승격
  routing.py view                  화면 표시용 JSON (사용량을 새로 읽지 않음)

파일은 ~/.model-routing(또는 MODEL_ROUTING_HOME)에만 쓰고 밖으로 보내지 않는다.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import sys
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import usage  # noqa: E402

HOME = pathlib.Path(os.environ.get("MODEL_ROUTING_HOME") or pathlib.Path.home() / ".model-routing")
CONFIG, CACHE, LOG = HOME / "config.json", HOME / "usage.json", HOME / "log.jsonl"
SKILL = pathlib.Path(__file__).resolve().parents[1] / "SKILL.md"
FRESH = timedelta(minutes=10)

TIERS = ["T0 기계", "T1 코딩", "T1 판단", "T1 사실", "T1 시각", "T2 코딩", "T2 디자인", "T2 사실",
         "T2 판단", "T2 권한", "T2 글", "T3 코딩", "T3 연구"]
ENVS = ["현재 세션", "하위 에이전트", "다른 CLI", "worktree", "새 세션", "제안만"]
RESULTS = ["통과", "실패", "승격", "건너뜀"]
MODELS = ["astra", "sol", "terra", "luna", "opus", "sonnet", "haiku", "fable",
          "neon", "carbon", "helium", "hydrogen"]
EFFORTS = ["low", "medium", "high", "xhigh", "max"]
CONSENTS = {"headless": "다른 CLI를 헤드리스로 실행", "worktree": "격리 worktree 만들기", "log": "배치 로그 남기기"}
LOGIN = {"claude": "claude auth login", "codex": "codex login", "agy": "agy login"}


def now():
    return datetime.now(timezone.utc)


def fail(msg):
    sys.exit("오류: " + msg)


def write(path, text, append=False):
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    if append:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        return
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except ValueError:
        fail(f"{path}을 읽을 수 없다. 내용을 확인한다")


def stdin_json():
    try:
        data = json.loads(sys.stdin.read())
    except ValueError as e:
        fail(f"표준 입력이 JSON이 아니다 ({e})")
    if not isinstance(data, dict):
        fail("JSON 객체가 필요하다")
    return data


# ---------- 설정 ----------

def validate_profile(p):
    subs = p.get("subscriptions")
    if not isinstance(subs, list) or not subs:
        fail("subscriptions에 쓸 구독을 하나 이상 넣는다")
    for s in subs:
        if not isinstance(s, dict) or not s.get("name"):
            fail("구독마다 name이 필요하다")
        if s.get("source") not in ("auto", "manual"):
            fail(f"{s['name']}: source는 auto 또는 manual")
        if s["source"] == "auto" and s["name"] not in [n for n, _ in usage.READERS.values()]:
            fail(f"{s['name']}: 자동으로 읽을 수 없는 구독이다. source를 manual로 둔다")
        if not isinstance(s.get("send_code"), bool):
            fail(f"{s['name']}: send_code(이 구독의 CLI로 코드를 보내도 되는지)를 true/false로 적는다")
    consent = p.get("consent")
    if not isinstance(consent, dict):
        fail("consent가 필요하다")
    for k in CONSENTS:
        if not isinstance(consent.get(k), bool):
            fail(f"consent.{k}({CONSENTS[k]})를 true/false로 적는다")
    return {"version": 1, "updated_at": now().isoformat(),
            "subscriptions": [{k: s.get(k) for k in ("name", "plan", "source", "send_code")} for s in subs],
            "consent": {k: consent[k] for k in CONSENTS}}


def cmd_detect(_):
    clis = {c: {"subscription": n, "installed": bool(shutil.which(c)), "login": LOGIN[c]}
            for c, (n, _) in usage.READERS.items()}
    print(json.dumps({"configured": CONFIG.exists(), "clis": clis, "pools": usage.collect(now())},
                     ensure_ascii=False, indent=2))


def cmd_setup(a):
    if a.save:
        profile = validate_profile(stdin_json())
        write(CONFIG, json.dumps(profile, ensure_ascii=False, indent=2) + "\n")
        CACHE.unlink(missing_ok=True)
        print(f"저장함: {CONFIG}")
    print(profile_text(read_json(CONFIG)))


def profile_text(p):
    if not p:
        return "설정 안 됨. references/setup.md대로 처음 설정을 진행한다."
    subs = ", ".join(f"{s['name']}{' ' + s['plan'] if s.get('plan') else ''}"
                     f"(코드 전송 {'허용' if s['send_code'] else '안 함'}"
                     f"{', 사용량 직접 입력' if s['source'] == 'manual' else ''})" for s in p["subscriptions"])
    consent = " · ".join(f"{CONSENTS[k]} {'허용' if p['consent'][k] else '안 함'}" for k in CONSENTS)
    return f"구독: {subs}\n허용: {consent}"


# ---------- 사용량 ----------

def rejudge(pools, at):
    """캐시한 사용률을 지금 시각으로 다시 판정한다. 갱신 시각이 지난 창이 있으면 None."""
    out = []
    for p in pools:
        windows = []
        for w in p["windows"]:
            reset = datetime.fromisoformat(w["resets_at"]) if w["resets_at"] else None
            if reset and reset <= at:
                return None
            windows.append(usage.window(w["window"], w["used_percent"], reset, w["window_minutes"], at, w["scope"]))
        if not windows:
            out.append(p)
            continue
        new = usage.pool(p["pool"], windows, p["plan"])
        if p["state"] == "소진":  # 사용률이 아니라 거부로 소진된 경우를 유지한다
            new["state"] = "소진"
        out.append(new)
    return out


def cached(at, max_age=None):
    c = read_json(CACHE)
    if not c or (max_age and at - datetime.fromisoformat(c["checked_at"]) > max_age):
        return None
    pools = rejudge(c["pools"], at)
    return None if pools is None else {"checked_at": c["checked_at"], "pools": pools}


def get_usage(profile, fresh=False):
    at = now()
    hit = None if fresh else cached(at, FRESH)
    if hit:
        return hit
    only = [s["name"] for s in profile["subscriptions"] if s["source"] == "auto"]
    data = {"checked_at": at.isoformat(), "pools": usage.collect(at, only)}
    write(CACHE, json.dumps(data, ensure_ascii=False))
    return data


def cmd_status(a):
    p = read_json(CONFIG)
    print(profile_text(p))
    if not p:
        return
    u = get_usage(p, a.fresh)
    print("확인: " + local(u["checked_at"]))
    print(usage.table(u["pools"]))
    asks = [s["name"] for s in p["subscriptions"] if s["source"] == "manual"]
    if asks:
        print("직접 물어볼 구독: " + ", ".join(asks))


def local(iso):
    return datetime.fromisoformat(iso).astimezone().strftime("%m-%d %H:%M")


# ---------- 배치표 대조 ----------

def model_key(name):
    low = (name or "").lower()
    return next((m for m in MODELS if re.search(rf"(?<![a-z]){m}(?![a-z])", low)), None)


def load_table(text):
    """SKILL.md §4의 표 → {등급: [(1순위 모델, effort), ...], ...}과 모든 열의 조합"""
    first, every = defaultdict(list), defaultdict(set)
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5:
            continue
        tier = next((t for t in TIERS if re.match(re.escape(t) + r"(?![가-힣])", cells[0])), None)
        if not tier:
            continue
        for i, cell in enumerate(cells[1:]):
            key = model_key(cell)
            for effort in re.findall(r"\b(low|medium|high|xhigh|max)\b", cell) if key else []:
                every[tier].add((key, effort))
                if i == 0:
                    first[tier].append((key, effort))
        if cells[2] == "같음":
            every[tier].update(first[tier])
    return first, every


def audit(step, pools, profile, table):
    """단계 하나의 점검 결과. 판단이 아니라 규칙과 대조한 사실만 적는다."""
    first, every = table
    key, out = model_key(step["model"]), []
    pair = (key, step["effort"])
    tier = step["tier"]
    if key is None:
        out.append("배치표에 없는 모델")
    elif pair not in every[tier]:
        out.append("배치표에 없는 조합")
    elif pair not in first[tier]:
        out.append("1순위와 다름")
    state = next((p["state"] for p in pools if p["pool"] == step["pool"]), None)
    if state == "소진":
        out.append("규칙 위반: 소진된 구독")
    if tier == "T2 권한" and step["env"] not in ("현재 세션", "제안만"):
        out.append("규칙 위반: 권한 작업을 현재 세션 밖에서 실행")
    if tier == "T2 권한" and key in ("terra", "astra"):
        out.append("규칙 위반: 권한 작업에 제외된 모델")
    if key == "terra" and step["env"] in ("다른 CLI", "worktree"):
        out.append("규칙 위반: 승인 불가 실행에 Terra")
    if key == "fable" and not step.get("approved"):
        out.append("규칙 위반: 승인 기록 없는 Fable")
    if profile and step["env"] in ("다른 CLI", "worktree"):
        sub = next((s for s in profile["subscriptions"] if step["pool"].startswith(s["name"])), None)
        if step["env"] == "다른 CLI" and not profile["consent"]["headless"]:
            out.append("규칙 위반: 허용하지 않은 헤드리스 실행")
        if step["env"] == "worktree" and not profile["consent"]["worktree"]:
            out.append("규칙 위반: 허용하지 않은 worktree")
        if sub is None or not sub["send_code"]:
            out.append("규칙 위반: 코드 전송을 허용하지 않은 구독")
    return out


# ---------- 로그 ----------

def need(d, key, where, allowed=None):
    v = d.get(key)
    if not isinstance(v, str) or not v.strip():
        fail(f"{where}: {key}가 필요하다")
    if allowed and v not in allowed:
        fail(f"{where}: {key}는 다음 중 하나다: {', '.join(allowed)}")
    return v.strip()


def session_id():
    for k in ("CODEX_THREAD_ID", "CLAUDE_CODE_SESSION_ID", "ANTIGRAVITY_CONVERSATION_ID"):
        if os.environ.get(k):
            return os.environ[k]
    return None


def logging_on():
    p = read_json(CONFIG)
    if p and not p["consent"]["log"]:
        print("로그를 남기지 않도록 설정돼 있다")
        sys.exit(0)
    if not p:
        fail("설정 전에는 로그를 남기지 않는다. references/setup.md대로 먼저 설정한다")
    return p


def cmd_log(_):
    profile, d = logging_on(), stdin_json()
    steps = d.get("steps")
    if not isinstance(steps, list) or not steps:
        fail("steps에 단계를 하나 이상 넣는다")
    u = cached(now()) or {"pools": [], "checked_at": None}
    table = load_table(SKILL.read_text(encoding="utf-8"))
    clean = []
    for i, s in enumerate(steps, 1):
        w = f"{i}번째 단계"
        if not isinstance(s, dict):
            fail(f"{w}: 객체가 필요하다")
        c = {"step": need(s, "step", w), "tier": need(s, "tier", w, TIERS), "model": need(s, "model", w),
             "effort": need(s, "effort", w, EFFORTS + ["기본값"]), "pool": need(s, "pool", w),
             "env": need(s, "env", w, ENVS), "reason": need(s, "reason", w), "check": need(s, "check", w)}
        if s.get("approved") is True:
            c["approved"] = True
        c["flags"] = audit(c, u["pools"], profile, table)
        clean.append(c)
    rec = {"type": "plan", "id": uuid.uuid4().hex[:8], "at": now().isoformat(), "session": session_id(),
           "project": pathlib.Path.cwd().name, "harness": need(d, "harness", "배치"), "task": need(d, "task", "배치"),
           "directive": d.get("directive") or None, "usage_checked_at": u["checked_at"],
           "usage": [{"pool": p["pool"], "state": p["state"],
                      "windows": [{k: w[k] for k in ("window", "used_percent", "resets_at", "pace")}
                                  for w in p["windows"] if w["scope"] == "all"]} for p in u["pools"]],
           "steps": clean}
    write(LOG, json.dumps(rec, ensure_ascii=False) + "\n", append=True)
    print(f"기록 번호: {rec['id']}")
    for i, c in enumerate(clean, 1):
        if c["flags"]:
            print(f"{i}. {c['step']}: {', '.join(c['flags'])}")


def cmd_result(_):
    logging_on()
    d = stdin_json()
    plan = next((r for r in read_log() if r["type"] == "plan" and r["id"] == d.get("id")), None)
    if not plan:
        fail("id에 맞는 배치 기록이 없다")
    n = d.get("step")
    if type(n) is not int or not 1 <= n <= len(plan["steps"]):
        fail(f"step은 1~{len(plan['steps'])}의 단계 번호다")
    rec = {"type": "result", "id": plan["id"], "step": n, "at": now().isoformat(),
           "result": need(d, "result", "결과", RESULTS), "evidence": need(d, "evidence", "결과"),
           "actual_model": d.get("actual_model") or None, "note": d.get("note") or None}
    write(LOG, json.dumps(rec, ensure_ascii=False) + "\n", append=True)
    print("기록함")


def cmd_launch(a):
    """mod가 실제 실행을 기록한다. 명령이나 프롬프트 내용은 받지 않는다."""
    p = read_json(CONFIG)
    if p and p["consent"]["log"]:
        write(LOG, json.dumps({"type": "launch", "at": now().isoformat(), "session": a.session, "via": a.via,
                               "model": a.model, "effort": a.effort, "error": a.error}, ensure_ascii=False) + "\n",
              append=True)


def read_log():
    out = []
    try:
        lines = LOG.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return out
    for line in lines:
        try:
            r = json.loads(line)
        except ValueError:
            continue  # 쓰다가 끊긴 줄
        if isinstance(r, dict) and r.get("type") in ("plan", "result", "launch"):
            out.append(r)
    return out


def merged(days=None):
    """배치마다 단계의 마지막 결과와 실제 실행 여부를 붙인다."""
    records = read_log()
    results = {(r["id"], r["step"]): r for r in records if r["type"] == "result"}
    launches = defaultdict(list)
    for r in records:
        if r["type"] == "launch":
            launches[r["session"]].append(r)
    since = now() - timedelta(days=days) if days else None
    plans = []
    for p in records:
        if p["type"] != "plan" or (since and datetime.fromisoformat(p["at"]) < since):
            continue
        ran = [x for x in launches.get(p["session"], []) if x["at"] >= p["at"]] if p["session"] else []
        steps = []
        for i, s in enumerate(p["steps"], 1):
            r, flags = results.get((p["id"], i)), list(s["flags"])
            actual = r and r["actual_model"]
            if actual and model_key(actual) != model_key(s["model"]):
                flags.append(f"실제 모델이 다름: {actual}")
            seen = None
            if ran and s["env"] in ("하위 에이전트", "다른 CLI", "worktree"):
                seen = any(model_key(x["model"]) == model_key(s["model"]) for x in ran)
                if not seen and any(not x["model"] for x in ran):
                    seen = None  # 모델을 지정하지 않은 실행이 있어 단정할 수 없다
            steps.append({**s, "flags": flags, "launched": seen, "result": r and r["result"],
                          "evidence": r and r["evidence"], "note": r and r["note"]})
        plans.append({**p, "steps": steps})
    return plans


def stats(plans):
    groups = defaultdict(Counter)
    for p in plans:
        for s in p["steps"]:
            groups[(s["tier"], model_key(s["model"]) or s["model"], s["effort"])][s["result"] or "결과 없음"] += 1
    return [{"tier": t, "model": m, "effort": e, "total": sum(c.values()), **{k: c[k] for k in RESULTS + ["결과 없음"]}}
            for (t, m, e), c in sorted(groups.items())]


def cmd_review(a):
    plans = merged(a.days)
    if a.json:
        print(json.dumps({"plans": plans, "stats": stats(plans)}, ensure_ascii=False, indent=2))
        return
    if not plans:
        print(f"최근 {a.days}일 동안 배치 기록이 없다.")
        return
    steps = [(p, i, s) for p in plans for i, s in enumerate(p["steps"], 1)]
    print(f"최근 {a.days}일: 배치 {len(plans)}건, 단계 {len(steps)}개\n")
    print("| 등급 | 모델 / effort | 단계 | 통과 | 실패 | 승격 | 건너뜀 | 결과 없음 |\n" + "| --- " * 8 + "|")
    for g in stats(plans):
        print(f"| {g['tier']} | {g['model']} / {g['effort']} | {g['total']} | "
              + " | ".join(str(g[k]) for k in RESULTS + ["결과 없음"]) + " |")
    look = [(p, i, s) for p, i, s in steps if s["flags"] or s["result"] in ("실패", "승격") or s["launched"] is False]
    print(f"\n다시 볼 단계 {len(look)}개")
    for p, i, s in look:
        why = s["flags"] + ([s["result"]] if s["result"] in ("실패", "승격") else []) \
            + (["실행 기록을 찾지 못함"] if s["launched"] is False else [])
        print(f"- {local(p['at'])} [{p['id']}-{i}] {p['project']} · {s['step']} · {s['tier']} → {s['model']} / {s['effort']}"
              f"\n  점검: {', '.join(why)}\n  이유: {s['reason']}" + (f"\n  결과: {s['evidence']}" if s["evidence"] else ""))


def cmd_view(a):
    p = read_json(CONFIG)
    print(json.dumps({"configured": bool(p), "profile": p and profile_text(p), "usage": p and cached(now()),
                      "log": bool(p and p["consent"]["log"]), "plans": merged(30)[-a.limit:][::-1]}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description="model-routing 설정·사용량·배치 로그")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("detect", cmd_detect), ("setup", cmd_setup), ("status", cmd_status), ("log", cmd_log),
                     ("result", cmd_result), ("launch", cmd_launch), ("review", cmd_review), ("view", cmd_view)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name == "setup":
            s.add_argument("--save", action="store_true")
        elif name == "status":
            s.add_argument("--fresh", action="store_true")
        elif name == "review":
            s.add_argument("--days", type=int, default=14)
            s.add_argument("--json", action="store_true")
        elif name == "view":
            s.add_argument("--limit", type=int, default=10)
        elif name == "launch":
            for o in ("--session", "--via", "--model", "--effort"):
                s.add_argument(o)
            s.add_argument("--error", action="store_true")
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
