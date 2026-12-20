#!/usr/bin/env python3
"""가설 게이트 원장 — 쓰기·읽기 (ADR-002·003·004). 줄 형식과 칸 뜻의 정본은 이 주석이다.

원장: CLAUDE_HYPOTHESIS_LEDGER(테스트용) 또는 ~/.claude/hypothesis-ledger.jsonl. 추가 전용 — 기존 줄은 고치지 않는다.
이름·프롬프트 원문·코드는 받지 않는다: 허용 칸·값 밖은 거부.

Usage:
    ledger.py append repo=.. hyp=.. rec=.. acc=.. [src=inbox]
                     [task=.. gate=.. diff=<easy|mid|hard|null> area=.. why=.. rebut=.. skip=.. intent=.. effort=.. verify=..]
    ledger.py hit <ref> <right|partial|wrong> <model|finn>
    ledger.py gate-fix <ref> <schema|api|error|delete|security|null>
    ledger.py state [repo task]          # on|off 한 줄. 줄 순서만으로 계산, 파일을 만들지 않음
    ledger.py pending-hits <repo> <task>   # hyp=true 인데 적중 줄이 없는 맡김 줄의 ts
    ledger.py pending-gates <repo> <task>  # 유효한 gate 가 null 인 맡김 줄의 ts

종료 코드: 0 성공 · 2 거부(칸·값·ref) · 1 쓰기 실패. 거부·실패는 stderr 한 줄만(재시도·복구 없음).
읽기 서브커맨드는 원장을 쓰지 않고, 원장이 없거나 깨져도 exit 0.
기준 횟수: CLAUDE_HYPOTHESIS_GATE_CONFIG(테스트용) 또는 ~/.claude/hypothesis-gate.json 의 threshold. 없으면 항상 off.

줄 세 종류 (JSONL 한 파일에 섞여 쌓인다. 키로 가른다)
    맡김 줄  ts 와 repo 가 있다. 사람 프롬프트 한 번에 한 줄
        {"ts":"2026-12-25T10:02:00.123456+09:00#a1b2","repo":"<repo>","hyp":…,"rec":…,"acc":…, (선택) "src":"inbox"}
        선택 칸까지 적힌 줄. 2026-12 판정 지시를 줄이기 전의 줄은 이 꼴이다
        {"ts":"2026-11-13T10:02:00.123456+09:00#a1b2","repo":"<repo>","task":"<task>"|null,"gate":…,"diff":…,"area":…,
         "hyp":…,"rec":…,"acc":…,"why":…,"rebut":…,"skip":…, (선택) "intent":…,"effort":…,"verify":…,"src":"inbox"}
    적중 줄  {"ref":"<맡김 줄의 ts>","hit":"right|partial|wrong","by":"model|finn"}   hyp=true 인 맡김 줄에만 붙인다
    보정 줄  {"ref":"<맡김 줄의 ts>","gate":<gate 값 | null>,"by":"finn"}             gate 만 바꾼다. 사람이 확정한 것만 쓴다
- 같은 ref 의 적중 줄 · 보정 줄이 여럿이면 종류마다 마지막 줄이 유효하다. by=finn 은 사용자가 정했다는 뜻이다.
- hyp=true 인데 적중 줄이 없으면 「판정 전」이다. 적중 · 보정은 sdd REFLECT 에서 쓴다.
- ts 는 「ISO 시각(마이크로초)#난수 4자리」이고 통째로 줄의 키다. 시각으로 읽을 때만 # 앞을 쓴다.
- 이 파일을 읽는 쪽이 레포 밖에도 있다. 칸은 더하기만 하고, 있는 칸의 이름과 값은 바꾸지 않는다.
- 줄을 잘라내면 재요구 상태가 사라진다. 상태를 줄 순서로만 계산하기 때문이다.

맡김 줄의 칸. 필수는 repo · hyp · rec · acc 이고 나머지는 선택이다 (ADR-083)
    repo · task   git 최상위 폴더 이름 · phases/ 아래 작업 이름. sdd 밖이면 task=null
    gate    맡긴 설계 결정의 종류(schema 스키마 · api API 계약 · error 에러 처리 · delete 삭제 · security 보안). 설계 결정이 아니면 null
    area    영역 하나. 모르면 unknown
    hyp     사용자 본인의 예상이나 가설이 한 줄이라도 있다. 「모르겠다」는 false
    rec     직전 AI 응답에 추천이나 권장안이 있었고, 이 프롬프트가 그에 답했다
    acc     rec=true 이고 그 추천을 그대로 받아들였다
    why     선택의 근거를 설명하는 말이 있다. 「기억 안 난다」 · 「모르겠다」는 false
    rebut   직전 AI 응답이 사용자의 가설에 반박이나 이견을 냈다
    skip    재요구 상태가 켜져 가설 요구를 받았는데 hyp=false 로 넘어갔다. 막지 않고 건너뛴 것만 남긴다
    diff    가설을 맞히기 어려운 정도(참고용). hyp=true 면 gate 와 상관없이 매긴다.
            여러 레이어에 걸침 · 되돌리기 어려움(마이그레이션 · 삭제 · 공개 API 계약) · 레포에 선례 없음 중 하나라도 맞으면 hard,
            하나도 아니면 easy, 애매하면 mid. hyp=false 면 null. 읽는 쪽은 hyp=true 줄의 diff 만 쓴다
            (hyp=false 줄에 값이 있어도 거부하지 않는다. 거부하면 판정 줄을 통째로 잃는다)
    intent  맡기는 말에 무엇을 왜(의도)가 있다
    effort  얼마나 깊이 볼지 말했다. 수준이 아니라 말했는지다
    verify  끝을 어떻게 확인할지 말했다
    src     inbox = plannotator 답 턴의 줄. 없으면 사람이 친 프롬프트다. 2026-12-10 전 줄은 Inbox 답이어도 이 칸이 없다
줄에 칸이 없으면 안 적은 것으로 읽는다. false 나 null 이 아니다. append 는 빠진 칸을 채우지 않는다.

재요구 상태 (맡김 줄만 순서대로, gate 는 보정 줄을 적용한 값으로)
- 이 상태를 부르는 훅은 없다(ADR-083에서 되묻기를 뺐다). 손으로 state 를 부를 때만 계산한다.
- task · gate 가 없는 줄은 null 로 보고 건너뛴다.
- task=null 줄은 건너뛴다. gate=null 줄은 세지도 끊지도 않는다.
- 같은 (repo, task)에서 rec=true · acc=true · why=false 인 줄이 이어진 횟수를 센다. 셋 중 하나라도 아니거나 (repo, task)가 바뀌면 0이다.
- 횟수가 기준에 닿으면 켜진다. 횟수가 0이 되거나 (repo, task)가 바뀌어도 켜진 채다.
- 켜진 뒤 같은 (repo, task)에서 hyp=true 와 rebut=true 가 순서 무관으로 모두 나오면 꺼진다(gate=null 줄의 것도 모은다).
  (repo, task)가 바뀌면 모은 것을 버린다.
"""
import datetime
import json
import os
import re
import secrets
import sys
from pathlib import Path

GATES = ("schema", "api", "error", "delete", "security")
DIFFS = ("easy", "mid", "hard")  # 참고용 칸 — 계산(state·pending-*)에는 쓰지 않는다
AREAS = ("FE", "BE", "infra", "domain", "unknown")
HITS = ("right", "partial", "wrong")
BYS = ("model", "finn")
BOOLS = ("hyp", "rec", "acc", "why", "rebut", "skip")
# 훅이 묻는 칸만 필수다(ADR-083). 나머지는 빠지면 줄에 쓰지 않는다. 주면 받는 이유: 세션 시작 때의 훅 문구가 끝까지 쓰여,
# 옛 문구 세션은 옛 칸을 모두 넣어 부른다(ADR-018 B-11)
REQUIRED = ("repo", "hyp", "rec", "acc")
# 값은 true|false(effort 도 수준이 아니라 「말했나」, ADR-019 D1)
OPTS = ("intent", "effort", "verify")
FIELDS = ("repo", "task", "gate", "diff", "area") + BOOLS + OPTS + ("src",)
# 출처 칸(ADR-053) — plannotator 답 줄에만 훅이 안내한다. 빠지면 줄에 쓰지 않는다(읽는 쪽은 없음 = 사람이 친 프롬프트)
SRCS = ("inbox",)
_NAME = re.compile(r"^[A-Za-z0-9._-]{1,100}$")


class Reject(Exception):
    pass


def ledger_path() -> Path:
    return Path(os.environ.get("CLAUDE_HYPOTHESIS_LEDGER") or Path.home() / ".claude" / "hypothesis-ledger.jsonl")


def read_lines():
    """원장의 JSON 객체 줄을 순서대로. 없거나 깨진 줄은 건너뛴다."""
    out = []
    try:
        data = ledger_path().read_bytes()
    except OSError:
        return out
    for raw in data.split(b"\n"):
        try:
            d = json.loads(raw.decode("utf-8"))  # UTF-8 아닌 바이트가 든 줄만 건너뛴다
        except (ValueError, RecursionError):  # UnicodeDecodeError 포함, 깊은 중첩도 그 줄만 건너뜀
            continue
        if isinstance(d, dict):
            out.append(d)
    return out


def _now() -> str:
    # 같은 순간의 줄이 겹치지 않게 마이크로초 + 난수 꼬리. 줄 키·ref 는 이 문자열 통째(불투명)
    return datetime.datetime.now().astimezone().isoformat(timespec="microseconds") + "#" + secrets.token_hex(2)


def _write(obj: dict) -> None:
    p = ledger_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def _gate(v: str, what: str):
    if v == "null":
        return None
    if v in GATES:
        return v
    raise Reject(f"{what}: 허용 밖 값")


def build_entry(pairs):
    kv = {}
    for a in pairs:
        k, sep, v = a.partition("=")
        if not sep or k not in FIELDS:
            raise Reject("허용 밖 칸이거나 key=value 형식이 아님")
        if k in kv:
            raise Reject(f"{k}: 중복")
        kv[k] = v
    missing = [k for k in REQUIRED if k not in kv]
    if missing:
        raise Reject("빠진 칸: " + ",".join(missing))
    if not _NAME.match(kv["repo"]):
        raise Reject("repo: 허용 밖 값")
    entry = {"ts": _now(), "repo": kv["repo"]}
    if "task" in kv:
        if kv["task"] != "null" and not _NAME.match(kv["task"]):
            raise Reject("task: 허용 밖 값")
        entry["task"] = None if kv["task"] == "null" else kv["task"]
    if "gate" in kv:
        entry["gate"] = _gate(kv["gate"], "gate")
    if "diff" in kv:
        if kv["diff"] != "null" and kv["diff"] not in DIFFS:
            raise Reject("diff: 허용 밖 값")
        entry["diff"] = None if kv["diff"] == "null" else kv["diff"]
    if "area" in kv:
        if kv["area"] not in AREAS:
            raise Reject("area: 허용 밖 값")
        entry["area"] = kv["area"]
    for b in BOOLS + OPTS:
        if b not in kv:
            continue
        if kv[b] not in ("true", "false"):
            raise Reject(f"{b}: true|false 만")
        entry[b] = kv[b] == "true"
    if "src" in kv:
        if kv["src"] not in SRCS:
            raise Reject("src: 허용 밖 값")
        entry["src"] = kv["src"]
    return entry


def _has_entry(ref: str, need_hyp: bool) -> bool:
    for d in read_lines():
        if d.get("ts") == ref and "repo" in d and (not need_hyp or d.get("hyp") is True):
            return True
    return False


def threshold():
    """기준 횟수(양의 정수). 파일·값이 없거나 이상하면 None → 재요구는 켜지지 않는다(AC6)."""
    p = Path(os.environ.get("CLAUDE_HYPOTHESIS_GATE_CONFIG") or Path.home() / ".claude" / "hypothesis-gate.json")
    try:
        v = json.loads(p.read_text(encoding="utf-8")).get("threshold")
    except (OSError, ValueError, AttributeError):
        return None
    if isinstance(v, int) and not isinstance(v, bool) and v >= 1:
        return v
    return None


# ts·ref 는 출력 가능한 ASCII 한 토큰만 인정(공백·제어문자·비ASCII 거부)
_TOKEN = re.compile(r"[\x21-\x7e]{1,64}")


def _split(lines):
    """줄 종류를 키로 가른다: ts 가 있으면 맡김 줄, hit 면 적중 줄, ref+gate 면 보정 줄(마지막이 유효)."""
    entries, hits, fixes = [], {}, {}
    for d in lines:
        if "ts" in d and "repo" in d:
            if _TOKEN.fullmatch(d["ts"]) if isinstance(d["ts"], str) else False:
                entries.append(d)
        elif not (isinstance(d.get("ref"), str) and _TOKEN.fullmatch(d["ref"])):
            continue
        elif "hit" in d:
            if d["hit"] in HITS:
                hits[d["ref"]] = d["hit"]
        elif "gate" in d and (d["gate"] is None or d["gate"] in GATES):
            fixes[d["ref"]] = d["gate"]
    return entries, hits, fixes


def _eff_gate(d, fixes):
    return fixes[d["ts"]] if d["ts"] in fixes else d.get("gate")


def compute_state(lines, thr) -> bool:
    """재요구 상태(파일 머리 주석 「재요구 상태」). 맡김 줄만, 보정을 적용해 처음부터 다시 센다."""
    if thr is None:
        return False
    entries, _, fixes = _split(lines)
    key, streak, on = None, 0, False
    got_hyp = got_rebut = False
    for d in entries:
        if d.get("task") is None:
            continue  # task=null 은 세지도 끊지도 모으지도 않는다
        k = (d["repo"], d["task"])
        if _eff_gate(d, fixes) is None:
            # gate=null 은 연속 계산에서만 빠진다: 세지도 끊지도 않고, (repo, task) 신호도 아니다.
            # 단 켜진 동안 같은 키면 hyp·rebut 은 꺼짐 조건에 모은다.
            if on and k == key:
                got_hyp = got_hyp or d.get("hyp") is True
                got_rebut = got_rebut or d.get("rebut") is True
                if got_hyp and got_rebut:
                    on, streak, got_hyp, got_rebut = False, 0, False, False
            continue
        if k != key:
            key, streak, got_hyp, got_rebut = k, 0, False, False
        if d.get("rec") is True and d.get("acc") is True and d.get("why") is False:
            streak += 1
        else:
            streak = 0
        if not on:
            if streak >= thr:
                on, got_hyp, got_rebut = True, False, False  # 켜진 뒤의 hyp·rebut 만 모은다
        else:
            got_hyp = got_hyp or d.get("hyp") is True
            got_rebut = got_rebut or d.get("rebut") is True
            if got_hyp and got_rebut:
                on, streak, got_hyp, got_rebut = False, 0, False, False
    return on


def _same(d, repo, task) -> bool:
    return d.get("repo") == repo and d.get("task") == (None if task == "null" else task)


def cmd_read(cmd, args):
    lines = read_lines()
    if cmd == "state":
        print("on" if compute_state(lines, threshold()) else "off")
        return 0
    if len(args) != 2:
        raise Reject(f"사용: {cmd} <repo> <task>")
    entries, hits, fixes = _split(lines)
    for d in entries:
        if not _same(d, args[0], args[1]):
            continue
        if cmd == "pending-hits" and d.get("hyp") is True and d["ts"] not in hits:
            print(d["ts"])
        elif cmd == "pending-gates" and _eff_gate(d, fixes) is None:
            print(d["ts"])
    return 0


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: ledger.py append|hit|gate-fix|state|pending-hits|pending-gates ...", file=sys.stderr)
        return 2
    cmd, args = argv[1], argv[2:]
    if cmd in ("state", "pending-hits", "pending-gates"):
        try:
            return cmd_read(cmd, args)
        except Reject as e:
            print(f"ledger: 거부 — {e}", file=sys.stderr)
            return 2
    try:
        if cmd == "append":
            obj = build_entry(args)
        elif cmd == "hit":
            if len(args) != 3 or args[1] not in HITS or args[2] not in BYS:
                raise Reject("사용: hit <ref> <right|partial|wrong> <model|finn>")
            if not _has_entry(args[0], True):
                raise Reject("ref: hyp=true 인 맡김 줄의 ts 가 아님")
            obj = {"ref": args[0], "hit": args[1], "by": args[2]}
        elif cmd == "gate-fix":
            if len(args) != 2:
                raise Reject("사용: gate-fix <ref> <gate|null>")
            gate = _gate(args[1], "gate")
            if not _has_entry(args[0], False):
                raise Reject("ref: 맡김 줄의 ts 가 아님")
            obj = {"ref": args[0], "gate": gate, "by": "finn"}
        else:
            raise Reject(f"모르는 명령: {cmd}")
    except Reject as e:
        print(f"ledger: 거부 — {e}", file=sys.stderr)
        return 2
    try:
        _write(obj)
    except OSError as e:
        print(f"ledger: 쓰기 실패 — {e.strerror or e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
