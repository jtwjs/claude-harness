"""리뷰어의 대화 기록에서 읽은 범위 · 모델 · 토큰 · 도구 수를 세고, 하네스 버전과 보고의 뺀 지적 줄을 읽는다(ADR-121).

review_status.py 가 부른다. 장부를 읽지도 쓰지도 않고 gh 를 부르지 않는다. review_status.py 를 불러오지 않는다.
- 대화 줄: type 이 user · assistant 인 줄만 본다. 요청 사본 줄(api-request-blob 등)은 같은 호출이 한 번 더 나와서 세지 않는다.
- 받은 글: 도구 결과가 하나도 없는 user 줄. 토큰과 도구 수는 마지막 받은 글 뒤만 센다(이어 부른 리뷰어를 두 번 세지 않는다).
  읽은 범위와 모델은 처음부터 본다.
- 마지막 assistant 글이 훅 입력의 마지막 글과 다르면 아직 덜 적힌 기록이다. REREAD_WAIT 초씩 REREADS 번까지 다시 읽고,
  끝까지 다르면 tokens · tools 를 뺀다.
- 준 파일이 많으면 FILES: 줄이 목록 파일의 경로와 개수다(judge_call.py 의 listing). 그 레포의 git 폴더 아래 claude-harness/ 에 있고
  링크가 아닌 파일만 연다. 못 열거나 줄 수가 개수와 다르면 읽은 범위를 뺀다.
- 셸 명령은 풀어 읽지 않는다. 명령 글자에 경로가 들어 있는지만 본다. 그래서 shell 목록은 어림이다.
- 뺀 지적 줄은 `REVIEW-OMITTED <종류>:<까닭>=<수>,…` 나 `REVIEW-OMITTED -` 다. 줄이 여럿이면 마지막 줄을 쓴다.
  목록에 없는 낱말은 unknown 으로 적고, 꼴이 다른 토막과 두 번 나온 `종류:까닭` 은 unknown 한 건으로 적는다. 짐작해 고치지 않는다.
- 틀리는 방향: 덜 적기. 못 잰 값은 0 이나 빈 값으로 적지 않고 칸이나 키를 뺀다. 한 칸이 실패해도 다른 칸은 낸다.
- 경로는 레포 기준 상대 경로만 낸다. 레포 밖 경로는 준 파일로 세지 않는다.
"""
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다

REREADS = 2
REREAD_WAIT = 0.15
GIT_TIMEOUT = 5
DELETED = " (지움)"
NO_DIFF = "없음"
LIST_FILE = re.compile(r"(/.+) \((\d+)개\)")
SYNTHETIC = "<synthetic>"
TOKENS = (("in", "input_tokens"), ("cacheWrite", "cache_creation_input_tokens"),
          ("cacheRead", "cache_read_input_tokens"), ("out", "output_tokens"))

OMITTED = re.compile(r"^REVIEW-OMITTED(?!\S)[ \t]*(.*)$", re.M)   # review_status.py 의 OMITTED 와 같은 줄을 본다
OMITTED_PART = re.compile(r"([^\s:=]+):([^\s:=]+)=([0-9]+)")
OMITTED_KIND = ("security", "correctness", "structure", "test", "smell", "doc")
OMITTED_WHY = ("decided", "unchanged", "checked", "judge", "out-of-scope", "minor", "other")
UNKNOWN = "unknown"


def talk(path):
    """대화 기록의 대화 줄. 깨진 줄은 건너뛴다. 파일을 못 열거나 대화 줄이 없으면 빈 목록."""
    rows = []
    if not isinstance(path, str):
        return rows
    try:
        with open(path, "rb") as f:
            for ln in f:
                try:
                    row = json.loads(ln)
                except ValueError:
                    continue
                if isinstance(row, dict) and row.get("type") in ("user", "assistant") and isinstance(row.get("message"), dict):
                    rows.append(row)
    except OSError:
        return []
    return rows


def parts(row, kind):
    content = row["message"].get("content")
    return [p for p in content if isinstance(p, dict) and p.get("type") == kind] if isinstance(content, list) else []


def text_of(row):
    content = row["message"].get("content")
    if isinstance(content, str):
        return content
    return "\n".join(p["text"] for p in parts(row, "text") if isinstance(p.get("text"), str))


def received(row):
    return (row["type"] == "user" and isinstance(row["message"].get("content"), (str, list))
            and not parts(row, "tool_result"))


def complete(rows, said):
    """기록의 마지막 assistant 글이 훅 입력의 마지막 글과 같나."""
    last = next((r for r in reversed(rows) if r["type"] == "assistant"), None)
    return last is not None and text_of(last).strip() == said.strip()


def settled(path, said):
    """(대화 줄, 마지막 글까지 적혔나). 견줄 글이 없으면 다시 읽어도 알 수 없어 기다리지 않는다."""
    rows = talk(path)
    if not rows or not isinstance(said, str):
        return rows, False
    for _ in range(REREADS):
        if complete(rows, said):
            break
        time.sleep(REREAD_WAIT)
        rows = talk(path) or rows
    return rows, complete(rows, said)


def since_received(rows):
    """마지막으로 받은 글 뒤의 줄. 받은 글이 없으면 전부."""
    start = max((i + 1 for i, r in enumerate(rows) if received(r)), default=0)
    return rows[start:]


def calls(rows):
    """도구 호출. 같은 도구 번호는 한 번만 낸다."""
    seen, out = set(), []
    for row in rows:
        if row["type"] != "assistant":
            continue
        for p in parts(row, "tool_use"):
            n = p.get("id")
            if n is not None and n in seen:
                continue
            seen.add(n)
            out.append(p)
    return out


def harness():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude-plugin", "plugin.json")
    with open(path, encoding="utf-8") as f:
        version = json.load(f)["version"]
    return version if isinstance(version, str) and version else None


def model(rows):
    for row in reversed(rows):
        name = row["message"].get("model")
        if row["type"] == "assistant" and isinstance(name, str) and name and name != SYNTHETIC:
            return name
    return None


def agent(rows):
    return next((r["agentId"] for r in reversed(rows) if isinstance(r.get("agentId"), str) and r["agentId"]), None)


def tokens(rows):
    """메시지 번호마다 마지막 사용량 하나만 더한다. 어느 메시지에도 없는 값은 키를 뺀다."""
    used = {}
    for row in since_received(rows):
        msg = row["message"]
        if row["type"] == "assistant" and isinstance(msg.get("usage"), dict) and msg.get("id") is not None:
            used[msg["id"]] = msg["usage"]
    out = {}
    for key, name in TOKENS:
        values = [u[name] for u in used.values() if type(u.get(name)) is int]
        if values:
            out[key] = sum(values)
    return out or None


def tools(rows):
    out = {}
    for c in calls(since_received(rows)):
        if isinstance(c.get("name"), str):
            out[c["name"]] = out.get(c["name"], 0) + 1
    return out


def rev_parse(cwd, *args):
    r = subprocess.run(["git", "-C", cwd, "rev-parse", *args], capture_output=True, text=True,
                       timeout=GIT_TIMEOUT, check=True)
    return r.stdout.rstrip("\n")


def field(text, name):
    """받은 글의 `<이름>: <값>` 줄의 값. 줄이 없으면 None."""
    m = re.search(rf"^{name}:[ \t]*(.*)$", text, re.M)
    return m.group(1).strip() if m else None


def kept(lines):
    """`- ` 줄들의 경로. 지운 파일은 뺀다."""
    return [ln[2:] for ln in lines if not ln.endswith(DELETED)]


def listed(text):
    """`FILES:` 줄 바로 다음에 이어지는 `- ` 줄들의 경로."""
    out, on = [], False
    for ln in text.splitlines():
        if not on:
            on = ln.startswith("FILES:")
        elif ln.startswith("- "):
            out.append(ln)
        else:
            break
    return kept(out)


def from_file(root, path, count):
    """목록 파일의 경로들. 믿을 수 없는 목록이면 None. 폴더가 링크면 그 안의 파일은 링크로 안 보여서 폴더도 본다."""
    folder = os.path.join(root, rev_parse(root, "--git-path", "claude-harness"))
    if os.path.islink(folder) or os.path.islink(path) or os.path.realpath(os.path.dirname(path)) != os.path.realpath(folder):
        return None
    with open(path, encoding="utf-8", errors="surrogateescape") as f:   # 못 열면 columns 가 이 칸을 뺀다
        lines = [ln for ln in f.read().split("\n") if ln.startswith("- ")]
    return kept(lines) if len(lines) == count else None


def read(rows, cwd):
    """준 파일이 읽기 도구 · 그 파일을 가리킨 Grep · 셸 명령 글자 · 어디에도 없음 가운데 처음 맞는 하나에 든다."""
    text = next((t for t in (text_of(r) for r in reversed(rows) if received(r)) if field(t, "FILES") is not None), None)
    if text is None:
        return None
    root = os.path.normpath(field(text, "ROOT") or rev_parse(cwd, "--show-toplevel"))

    def full(path):
        return os.path.normpath(os.path.join(root, path))

    book = LIST_FILE.fullmatch(field(text, "FILES"))
    paths = from_file(root, book[1], int(book[2])) if book else listed(text)
    if paths is None:
        return None
    given = []
    for path in paths:
        rel = os.path.relpath(full(path), root)
        if rel not in given and rel not in (os.curdir, os.pardir) and not rel.startswith(os.pardir + os.sep):
            given.append(rel)

    passed = {p.get("tool_use_id") for r in rows if r["type"] == "user" for p in parts(r, "tool_result") if not p.get("is_error")}
    opened, grepped, commands = set(), set(), []
    for c in calls(rows):
        name, args = c.get("name"), c.get("input") if isinstance(c.get("input"), dict) else {}
        if name == "Read" and c.get("id") in passed and isinstance(args.get("file_path"), str):
            opened.add(full(args["file_path"]))
        elif name == "Grep" and isinstance(args.get("path"), str):
            grepped.add(full(args["path"]))
        elif name == "Bash" and isinstance(args.get("command"), str):
            commands.append(args["command"])

    out = {"given": len(given), "tool": 0, "grep": [], "shell": [], "none": []}
    for rel in given:
        if full(rel) in opened:
            out["tool"] += 1
        elif full(rel) in grepped:
            out["grep"].append(rel)
        elif any(rel in cmd for cmd in commands):   # 절대 경로에도 상대 경로의 글자가 들어 있다
            out["shell"].append(rel)
        else:
            out["none"].append(rel)
    diff = field(text, "DIFF")
    if diff and diff != NO_DIFF:
        out["diff"] = full(diff) in opened
    return out


def omitted(body):
    """보고의 마지막 뺀 지적 줄 → [{"kind", "why", "n"}]. `-` 면 빈 목록, 줄이 없으면 None."""
    lines = OMITTED.findall(body)
    if not lines:
        return None
    if lines[-1].strip() == "-":
        return []
    lost, out = {"kind": UNKNOWN, "why": UNKNOWN, "n": 1}, {}
    for i, part in enumerate(lines[-1].split(",")):
        m = OMITTED_PART.fullmatch(part.strip())
        if not m:
            out[i] = dict(lost)
            continue
        kind, why, n = m.group(1), m.group(2), int(m.group(3))
        if n == 0:
            continue
        out[(kind, why)] = dict(lost) if (kind, why) in out else {
            "kind": kind if kind in OMITTED_KIND else UNKNOWN, "why": why if why in OMITTED_WHY else UNKNOWN, "n": n}
    return list(out.values())


def columns(data, body, root=None):
    """훅 입력과 보고 글 → 리뷰 줄에 더할 칸. root 는 받은 글에 ROOT 줄이 없을 때 쓸 레포 폴더(없으면 훅 입력의 작업 폴더)다."""
    makers = [("harness", harness)]
    rows, whole = [], False
    try:
        rows, whole = settled(data.get("agent_transcript_path"), data.get("last_assistant_message"))
    except Exception:   # 기록을 못 읽어도 하네스 버전과 뺀 지적은 낸다
        pass
    if rows:
        makers += [("model", lambda: model(rows)), ("agent", lambda: agent(rows))]
        if whole:
            makers += [("tokens", lambda: tokens(rows)), ("tools", lambda: tools(rows))]
        makers.append(("read", lambda: read(rows, root or data.get("cwd") or os.getcwd())))
    makers.append(("omitted", lambda: omitted(body)))
    out = {}
    for name, make in makers:
        try:
            value = make()
            if value is not None:
                json.dumps(value, ensure_ascii=False).encode("utf-8")   # 못 적는 글자가 장부 저장을 깨지 않게 여기서 거른다
                out[name] = value
        except Exception:   # 한 칸이 실패하면 그 칸만 뺀다
            continue
    return out
