#!/usr/bin/env python3
"""리뷰어가 끝나면 결과 줄을 읽어 리뷰한 커밋에 커밋 상태를 올린다(ADR-044).

SubagentStop 훅. 표준 입력 JSON 하나(agent_type · cwd · agent_transcript_path · last_assistant_message).
- claude-harness:code-reviewer 와 claude-harness:design-reviewer 만 본다. 다른 에이전트면 아무것도 하지 않는다(gh 0번).
- 보고 글: 기록 파일의 마지막 SubagentHandback 넘김 글 → 입력의 last_assistant_message → 기록 파일의 마지막 assistant 글.
- 결과 줄 `REVIEW-RESULT <40자> resolved=<번호,…|->` 과 번호 `[<7자>-<n>]` 이 든 줄을 읽는다. 번호 뒤 첫 등급
  기호(🔴 · 🟡 · ⚠)를 쓰고, 등급이 없으면 확인 필요로 센다.
- 역할 줄 `ROLE: 첫 리뷰` · `ROLE: 검증` 은 code-reviewer 에서만 본다. 없거나 서로 다르면 첫 리뷰다.
- 남은 지적은 장부(git-common-dir 의 claude-review.json, 글 리뷰는 claude-doc-review.json, 브랜치별)에 든다.
  새 지적이 남은 지적과 번호가 겹치고 글이 다르면 다음 빈 번호를 붙인다. 앞 지적을 덮지 않는다.
  다시 부른 리뷰가 resolved 로 말한 번호만 지운다. 검증이 🔴 를 resolved 로 말하면 지우지 않고 확인 필요로 내려 남긴다.
- 올리는 체크(남은 지적이 없으면 success, 있으면 failure):
  design-reviewer  doc-review. 결과 줄이 없으면 설계 단계의 호출이라 아무것도 하지 않는다(gh 0번)
  첫 리뷰          code-review. 앞서 돈 검증이 이 커밋에도 통하면 code-review-verify 를 이어 적는다
  검증             code-review 를 다시 올리고 code-review-verify 를 success 로 올린다. 올라갔을 때만 장부의 verified 를 바꾼다
  올릴 체크가 모두 올라갔을 때만 장부의 그 줄에 posted 를 적는다. push 전이라 못 올린 리뷰를 돈 것으로 세지 않는다
  code-reviewer 의 보고에 결과 줄이 없으면 HEAD 에 code-review failure 만 올리고 장부는 고치지 않는다.
- 리뷰 줄에 규칙 이름을 남긴다(ADR-114). 머지 판정과 올리는 체크는 이 칸들을 쓰지 않는다:
  rules    {"<번호>": ["<id>", …]} 새 번호 가운데 규칙 표시가 있는 것. `규칙 없음` 은 빈 목록, 표시가 없는 번호는 넣지 않는다(안 붙임)
  unknown  ["<번호>", …] 쓴 id 가운데 레포 규칙 파일에 없는 것이 하나라도 있는 번호
  ruleIds  그때 레포 규칙 폴더(.claude/rules)의 규칙 파일에 있는 id 수. 장부 파일과 훅 거절 id 는 뺀다. 폴더가 없으면 0
  규칙 파일을 읽다 오류가 나거나 RULES_TIMEOUT 초를 넘으면 unknown · ruleIds 를 적지 않는다. 칸이 없는 줄은 옛 줄이다.
- 리뷰 줄에 닫힌 지적의 등급과 까닭을 남긴다(ADR-115). 머지 판정과 올리는 체크는 이 칸을 쓰지 않는다:
  closed   {"<번호>": {"grade": "<🔴 · 🟡 · ⚠️ · unknown>", "why": "<fixed · dropped · refuted · unknown>"}} 이 리뷰가 닫은 번호만
  등급은 지우기 전 남은 지적 글의 맨 앞에서 읽는다. 검증이 닫으려 해 확인 필요로 내려 둔 지적은 원래 등급 🔴 다.
  까닭은 보고의 까닭 줄 `REVIEW-CLOSED <번호>=<fixed|dropped|refuted>,…` 에서 옮긴다. 줄이 여럿이면 마지막 줄,
  같은 번호가 두 번이거나 꼴 · 낱말이 다르거나 줄이 없으면 unknown 이다. 짐작해 적지 않는다.
  까닭 줄은 결과 줄처럼 지적을 찾을 때 건너뛴다. 칸이 없는 줄은 옛 줄이고, 그 줄이 닫은 지적의 등급과 까닭은 모름이다.
- 리뷰 줄에 새 지적의 등급과 자리를 남긴다. 닫힌 뒤에도 센다. 머지 판정과 올리는 체크는 이 칸을 쓰지 않는다:
  found    {"<번호>": {"grade": "<🔴 · 🟡 · ⚠️ · unknown>", "at": "<경로:줄 · 경로:줄-줄>"}} 새 번호마다. 새 지적이 없으면 빈 사전이다
  자리는 첫 「—」 앞에서 등급과 규칙 표시를 뗀 나머지가 자리로 시작할 때 그 첫 자리만 적는다. 다른 말로 시작하거나
  「—」가 없거나 `~` 로 시작하는 경로면 at 을 뺀다. `/` 로 시작하는 경로는 레포 기준으로 바꿔 적고, 레포 밖이거나
  레포 맨 위 폴더를 못 찾으면 at 을 뺀다. 지적의 글은 넣지 않는다. 칸이 없는 줄은 옛 줄이거나 칸을 만들다 오류가 난 줄이다.
- 리뷰 줄에 읽은 범위 · 판 · 비용 · 뺀 지적을 남긴다(ADR-121). 머지 판정과 올리는 체크는 이 칸들을 쓰지 않는다. 세는 법은 review_trace.py 에 있다:
  harness  플러그인 버전 파일의 버전
  model    대화 기록의 마지막 모델
  agent    서브에이전트 번호
  tokens   {"in", "cacheWrite", "cacheRead", "out"} 마지막으로 받은 글 뒤, 메시지 번호마다 한 번
  tools    {"<도구 이름>": 수} 마지막으로 받은 글 뒤, 도구 번호마다 한 번
  read     {"given": 준 파일 수, "tool": 읽기 도구로 연 수, "grep" · "shell" · "none": [경로], "diff": diff 파일을 열었나}
  omitted  [{"kind", "why", "n"}] 보고의 뺀 지적 줄 `REVIEW-OMITTED <종류>:<까닭>=<수>,…`. `-` 면 빈 목록, 줄이 없으면 칸이 없다(안 적음)
           뺀 지적 줄은 결과 줄처럼 지적을 찾을 때 건너뛴다. 새 지적의 수는 이 줄이 있든 없든 같다
  못 잰 값은 0 으로 적지 않고 칸이나 키를 뺀다. harness 도 없는 줄은 옛 줄이거나 버전을 못 읽은 줄이다.
- 검증 줄에 검증이 닫으려 했으나 남긴 🔴 를 남긴다(ADR-121). 머지 판정과 올리는 체크는 이 칸을 쓰지 않는다:
  held     {"<번호>": "<refuted · fixed · unknown>"} 이번에 확인 필요로 내린 번호만. 앞 검증이 이미 내려 둔 번호는 넣지 않는다
  까닭은 까닭 줄의 낱말이다. refuted · fixed 가 아니거나 줄이 없으면 unknown 이다. 닫으려 한 🔴 가 없으면 빈 사전이다.
- 보고 원문은 git-common-dir 의 claude-harness/ 아래에 남긴다(report_path). 검증을 부르는 스크립트가 같은 이름으로 찾는다.
- 틀리는 방향: 더 막기. 이어 적어도 되는지 모르면 올리지 않는다. 체크가 없으면 저절로 머지되지 않을 뿐이다.
- 올리기가 실패하면 systemMessage 한 줄. 어떤 경우에도 종료 0(세션을 막지 않는다).
- 오류 처리: 오류로 끝나면 훅 기록에 review-status 의 error 한 줄을 남긴다(hook_fail.py). 상세는 오류 종류 이름뿐이다.
시간 상한: CLAUDE_REVIEW_STATUS_TIMEOUT 초(기본 10, gh 호출마다).
"""
import datetime
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
import review_kind  # noqa: E402

CODE_AGENT = "claude-harness:code-reviewer"
DOC_AGENT = "claude-harness:design-reviewer"
FIRST, VERIFY = "first", "verify"
LEDGERS = {"code": "claude-review.json", "doc": "claude-doc-review.json"}
ROLE = re.compile(r"^ROLE: (첫 리뷰|검증)(?=\s|$)", re.M)
SHA = re.compile(r"[0-9a-f]{40}")
REFUTED = "⚠️ 검증이 반박함 · 원래 🔴"
RESULT = re.compile(r"^REVIEW-RESULT ([0-9a-f]{40}) resolved=(-|[0-9a-f]{7}-\d+(?:,[0-9a-f]{7}-\d+)*)\s*$", re.M)
CLOSED = re.compile(r"^REVIEW-CLOSED[ \t]+(.*)$", re.M)
CLOSED_PART = re.compile(r"([0-9a-f]{7}-\d+)=(\S*)")
CLOSED_WHY = ("fixed", "dropped", "refuted")
UNKNOWN = "unknown"
OMITTED = re.compile(r"^REVIEW-OMITTED(?!\S)")   # review_trace.py 의 OMITTED 와 같은 줄을 본다
FINDING_ID = re.compile(r"\[([0-9a-f]{7}-\d+)\]")
HEAD_ID = re.compile(r"\s*[-*]\s*\[([0-9a-f]{7}-\d+)\]")
GRADE = re.compile("(🔴|🟡|⚠)️?")
RULE_ID = r"[a-z0-9-]{1,80}"   # 규칙 기록(rule_log.py)의 id 꼴과 같다
# 지적 글 맨 앞의 규칙 표시: `<등급> [확인 필요] [냄새 <id>( · <id>)*] 규칙 없음` 또는 `… 규칙 <id>( · <id>)*`
RULE_TAG = re.compile(rf"\S+\s+(?:확인 필요\s+)?(?:냄새\s+[^\s·]+(?:\s*·\s*[^\s·]+)*\s+)?규칙\s+(없음|{RULE_ID}(?:\s*·\s*{RULE_ID})*)(?=\s|$)")
GRADE_TAG = re.compile(r"\S+\s+(?:확인 필요\s+)?")   # 규칙 표시가 없는 지적 글의 맨 앞
AT = re.compile(r"\s*`?([^\s`:,·~][^\s`:,·]*:[0-9]+(?:-[0-9]+)?)`?(?=[\s,·]|$)")
RULES_TIMEOUT = 5.0
POST_FAILED = "리뷰 체크를 올리지 못했다 — push 뒤 리뷰를 다시 부른다"


def transcript(path):
    rows = []
    try:
        with open(path, "rb") as f:   # 글자로 열면 UTF-8 이 아닌 바이트 하나에 읽기가 멈춘다
            for ln in f:
                try:
                    rows.append(json.loads(ln))
                except ValueError:
                    continue
    except (OSError, TypeError):
        pass
    return rows


def report_text(data):
    """보고 글: 넘김 도구 → last_assistant_message → 마지막 assistant 글."""
    rows = transcript(data.get("agent_transcript_path"))
    handback, text = None, None
    for row in rows:
        msg = row.get("message") if isinstance(row, dict) else None
        if not isinstance(msg, dict) or msg.get("role") != "assistant":
            continue
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use" and part.get("name") == "SubagentHandback":
                m = (part.get("input") or {}).get("message")
                if isinstance(m, str):
                    handback = m
            elif part.get("type") == "text" and isinstance(part.get("text"), str):
                text = part["text"]
    if handback is not None:
        return handback
    if isinstance(data.get("last_assistant_message"), str) and data["last_assistant_message"]:
        return data["last_assistant_message"]
    return text or ""


def graded(rest):
    """번호 뒤 글 → "<등급> <줄 글>". 등급이 없으면 None."""
    g = GRADE.search(rest)
    if not g:
        return None
    grade = "⚠️" if g.group(1) == "⚠" else g.group(1)
    return f"{grade} {rest[g.end():].strip()}"[:200]


def findings(body):
    """번호 → "<등급> <줄 글>". 번호가 줄 어디에 있든 후보로 보고, 번호 뒤 첫 등급 기호를 쓴다.
    같은 번호는 등급이 있는 첫 줄을 쓰고, 어느 줄에도 등급이 없으면 확인 필요(⚠️)로 센다."""
    found, bare = {}, {}
    for line in body.splitlines():
        if RESULT.match(line) or CLOSED.match(line) or OMITTED.match(line):
            continue
        for m in FINDING_ID.finditer(line):
            n = m.group(1)
            rest = line[m.end():]
            v = graded(rest)
            if v and n not in found:
                found[n] = v
            elif not v and n not in bare:
                bare[n] = f"⚠️ {rest.strip()}"[:200]
    for n, v in bare.items():
        found.setdefault(n, v)
    return found


def new_findings(body, before, claimed, past, skip=()):
    """이번 보고의 새 지적. 앞 지적과 번호가 겹치면 같은 커밋 접두의 다음 빈 번호를 붙여 하나도 버리지 않는다.
    앞 지적과 번호도 글도 같은 줄은 앞 지적을 다시 말한 것이라 새 지적이 아니다. skip 의 번호는 보지 않는다."""
    items = list(findings(body).items())
    for line in body.splitlines():   # 한 보고에서 같은 번호를 두 번 단 지적
        if CLOSED.match(line) or OMITTED.match(line):
            continue
        m = HEAD_ID.match(line)
        v = graded(line[m.end():]) if m else None
        if v and (m.group(1), v) not in items:
            items.append((m.group(1), v))
    items = [(n, v) for n, v in items if n not in skip]
    taken = set(before) | set(claimed) | set(past) | {n for n, _ in items}
    new = {}
    for n, v in items:
        if before.get(n) == v:
            continue
        if n in before or n in claimed or n in new:
            head, num = n.split("-")
            num = int(num)
            while f"{head}-{num}" in taken:
                num += 1
            n = f"{head}-{num}"
            taken.add(n)
        new[n] = v
    return new


def settle(entry, body, claimed, role):
    """브랜치 기록에 이번 보고를 얹는다. (남은 지적, 새 번호, 지운 번호)."""
    before = entry.get("open") if isinstance(entry.get("open"), dict) else {}
    done = [n for n in claimed if n in before]
    opened = dict(before)
    past = [n for r in entry.get("reviews") or [] if isinstance(r, dict) for n in r.get("new") or []]
    if role == VERIFY:
        found = new_findings(body, before, claimed, past)
        # 검증은 🔴 를 닫지 못한다 — 확인 필요로 내려 사람이 보게 남기고, 다음 커밋에서 첫 리뷰만 닫는다
        refuted = [n for n in done if before[n].startswith(("🔴", REFUTED))]
        for n in refuted:
            if not before[n].startswith(REFUTED):
                opened[n] = REFUTED + before[n][len("🔴"):]
        done = [n for n in done if n not in refuted]
    else:
        # 고친 앞 번호를 본문에 다시 써도 resolved 가 이긴다. 커밋 접두로 거르지 않는다(접두를 틀리면 새 지적이 빠진다)
        found = new_findings(body, before, claimed, past, skip=claimed)
    for n in done:
        opened.pop(n, None)
    opened.update(found)
    return opened, sorted(found), done


def closed_reasons(body):
    """보고의 마지막 까닭 줄 → {번호: 까닭}. 같은 번호가 두 번이면 unknown, 꼴이 다른 토막은 버린다."""
    lines = CLOSED.findall(body)
    out = {}
    for part in (lines[-1].split(",") if lines else []):
        m = CLOSED_PART.fullmatch(part.strip())
        if m:   # 번호를 먼저 센다. 두 번 나온 번호는 한쪽 낱말이 틀려도 unknown 이다
            n, why = m.group(1), m.group(2)
            out[n] = why if n not in out and why in CLOSED_WHY else UNKNOWN
    return out


def closed_grade(text):
    """닫기 전 남은 지적 글 → 리뷰어가 처음 매긴 등급. 못 읽으면 unknown."""
    if not isinstance(text, str):
        return UNKNOWN
    if text.startswith(REFUTED):
        return "🔴"
    head = text.split(" ", 1)[0]
    return head if head in ("🔴", "🟡", "⚠️") else UNKNOWN


def closed_column(before, done, body):
    """리뷰 줄에 더할 closed 칸. done 은 이 리뷰가 실제로 닫은 번호다."""
    why = closed_reasons(body)
    return {n: {"grade": closed_grade(before.get(n)), "why": why.get(n, UNKNOWN)} for n in done}


def found_at(text):
    """지적 글(`<등급> <글>`) → 첫 자리 `경로:줄`. 첫 「—」 앞이 자리로 시작하지 않으면 None."""
    head, dash, _ = text.partition("—")
    tag = RULE_TAG.match(head) or GRADE_TAG.match(head)
    m = AT.match(head, tag.end()) if dash and tag else None
    return m.group(1) if m else None


def repo_relative(root, path):
    """절대 경로 → 레포 기준 경로. 레포 밖이거나 절대 경로가 아니거나 root 가 없으면 None."""
    if not root or not isinstance(path, str) or not os.path.isabs(path):
        return None
    for p in (os.path.normpath(path), os.path.realpath(path)):
        if p.startswith(root + os.sep):
            return p[len(root) + 1:]
    return None


def found_column(top, opened, new):
    """리뷰 줄에 더할 found 칸. 새 번호마다 등급과, 읽히면 자리. 지적의 글은 넣지 않는다. top 은 레포 맨 위 폴더다."""
    out = {}
    for n in new:
        text = opened.get(n, "")
        out[n] = {"grade": closed_grade(text)}
        at = found_at(text)
        if at and os.path.isabs(at):   # 홈 폴더 경로가 장부에 남지 않게
            path, _, line = at.rpartition(":")
            path = repo_relative(top, path)
            at = f"{path}:{line}" if path else None
        if at:
            out[n]["at"] = at
    return out


def held_column(before, claimed, body):
    """검증 줄에 더할 held 칸. 검증이 닫으려 했으나 이번에 확인 필요로 내려 남긴 🔴 의 번호와 까닭."""
    why = closed_reasons(body)
    return {n: why[n] if why.get(n) in ("refuted", "fixed") else UNKNOWN for n in claimed if before.get(n, "").startswith("🔴")}


def rule_tag(text):
    """장부에 적는 지적 글(`<등급> <글>`) → 규칙 id 목록. `규칙 없음` 은 [], 표시가 없으면 None(안 붙임)."""
    m = RULE_TAG.match(text)
    if not m:
        return None
    return [] if m.group(1) == "없음" else [s.strip() for s in m.group(1).split("·")]


def known_rule_ids(top):
    """레포 규칙 폴더의 규칙 파일에 있는 id 집합. 폴더가 없으면 빈 집합, 읽다 오류가 나거나 시간이 넘으면 None.
    파일만 읽는다 — 훅 거절 id 와 장부 파일은 빼고, 프로젝트의 린트 설정 코드는 돌리지 않는다. 링크는 따라가지 않는다."""
    try:
        from pathlib import Path
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
        import rule_index
        folder = Path(top) / ".claude" / "rules"
        if folder.is_symlink():
            return None
        if not folder.is_dir():
            return set()
        until, ids = time.monotonic() + RULES_TIMEOUT, set()
        for p in sorted(folder.rglob("*.md")):
            if time.monotonic() > until:
                return None
            if rule_index.LEDGER.fullmatch(p.name):
                continue
            if p.is_symlink() or any(d.is_symlink() for d in p.parents if folder in d.parents) or not p.is_file():
                return None
            ids |= {r["id"] for r in rule_index.load_rule_file(p, p.name)["rules"]}
        return ids
    except Exception:   # 규칙을 못 읽어도 장부와 체크는 그대로 간다
        return None


def rule_columns(top, opened, new):
    """리뷰 줄에 더할 칸. 규칙 파일을 못 읽으면 rules 만 낸다."""
    rules = {n: tag for n in new for tag in [rule_tag(opened.get(n, ""))] if tag is not None}
    cols = {"rules": rules}
    known = known_rule_ids(top) if top else None
    if known is not None:
        cols["unknown"] = sorted(n for n, ids in rules.items() if any(i not in known for i in ids))
        cols["ruleIds"] = len(known)
    return cols


def git_raw(cwd, *args):
    r = subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, text=True, timeout=10)
    if r.returncode != 0:
        raise RuntimeError("git")
    return r.stdout


def toplevel(cwd):
    """레포 맨 위 폴더. 못 찾으면 None."""
    try:
        return git_raw(cwd, "rev-parse", "--show-toplevel").rstrip("\n") or None
    except Exception:
        return None


def git(cwd, *args):
    return git_raw(cwd, *args).strip()


def common_path(cwd, *names):
    # worktree 공용 자리 — worktree 를 지우고 다시 만들어도 같은 브랜치의 앞 지적이 남는다
    p = git(cwd, "rev-parse", "--git-common-dir")
    return os.path.join(p if os.path.isabs(p) else os.path.join(cwd, p), *names)


def ledger_path(cwd, sort="code"):
    return common_path(cwd, LEDGERS[sort])


def report_path(cwd, sort, role, branch):
    """보고 원문의 자리. sort 는 code · doc, role 은 first · verify. 첫 줄은 `<브랜치> <커밋 40자>` 다."""
    name = branch.replace("%", "%25").replace("/", "%2F")
    return common_path(cwd, "claude-harness", f"review-{sort}-{role}-{name}.md")


def save_report(cwd, sort, role, branch, sha, body):
    try:
        path = report_path(cwd, sort, role, branch)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"{branch} {sha}\n{body}\n")
    except OSError:   # 원문을 못 남겨도 체크는 올린다. 부르는 스크립트는 첫 줄의 커밋을 보고 멈춘다
        pass


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def save(path, book):
    tmp = f"{path}.{os.getpid()}.tmp"   # 다 쓴 뒤 한 번에 바꾼다. 두 훅이 장부에 바로 쓰면 깨져서 빈 장부로 읽힌다
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            if os.path.exists(path):
                os.chmod(tmp, os.stat(path).st_mode & 0o7777)
            json.dump(book, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def base_settings(top, ref="origin/HEAD"):
    """ref 의 리뷰 설정. 못 읽으면 예외, 브랜치는 있는데 파일이 없으면 설정이 없는 것이다."""
    git(top, "rev-parse", "--verify", "-q", ref + "^{commit}")
    if not git(top, "ls-tree", "--name-only", ref, "--", ".claude/harness.json"):
        return review_kind.settings(None, missing=True)
    cfg = json.loads(git(top, "show", f"{ref}:.claude/harness.json"))
    if not isinstance(cfg, dict):
        raise ValueError("harness.json")
    return review_kind.settings(cfg)


def carries(cwd, verified, sha):
    """verified 에서 돈 검증이 sha 에도 통하나. 둘 사이에 검증이 필요한 파일이 없을 때만 True, 모르면 False."""
    try:
        top = git_raw(cwd, "rev-parse", "--show-toplevel").rstrip("\n")
        git(top, "merge-base", "--is-ancestor", verified, sha)
        st = base_settings(top)
        diff = ["--literal-pathspecs", "-c", "core.quotePath=false", "diff", "--no-renames", "--no-ext-diff",
                "--no-textconv", "--no-color", "--ignore-submodules=none"]
        names = git_raw(top, *diff, "--name-only", "-z", verified, sha)
        for path in filter(None, names.split("\0")):
            # patch 를 모른다고 보고 먼저 댄다. 필요하다고 나온 파일만 patch 를 받아 다시 댄다
            for patch in (lambda: None, lambda: git_raw(top, *diff, verified, sha, "--", path)):
                if review_kind.CHECK_VERIFY not in review_kind.needs([(path, "", patch())], st).checks:
                    break
            else:
                return False
        return True
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
        return False


def post(cwd, sha, context, state, desc):
    """커밋 상태를 올린다. 성공이면 True."""
    timeout = float(os.environ.get("CLAUDE_REVIEW_STATUS_TIMEOUT", "10"))
    try:
        r = subprocess.run(
            ["gh", "api", "-X", "POST", f"repos/{{owner}}/{{repo}}/statuses/{sha}",
             "-f", f"state={state}", "-f", f"context={context}", "-f", f"description={desc}"],
            cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return False
    return r.returncode == 0


def mark(path, branch, sha, role, ok, ran):
    """체크가 올라간 뒤에 적는다. posted = 올릴 체크가 모두 올라감. 부르는 스크립트는 posted 인 리뷰만 그 커밋에서 돈 것으로 본다.
    verified 는 검증 체크가 올라갔을 때만 바꾼다 — 안 올라간 검증을 다음 커밋에 이어 적지 않는다."""
    book = load(path)
    entry = book.get(branch) if isinstance(book.get(branch), dict) else {}
    if ok:
        row = next((r for r in reversed(entry.get("reviews") or []) if r.get("sha") == sha and r.get("role") == role), None)
        if row is not None:
            row["posted"] = True
    if ran:
        entry["verified"] = sha
    book[branch] = entry
    save(path, book)


def verdict(opened):
    if not opened:
        return "success", "남은 지적 없음"
    grades = [v.split(" ", 1)[0] for v in opened.values()]
    # GitHub 은 상태 설명의 4바이트 글자(이모지)를 거절한다 — 설명은 글로만 쓴다
    return "failure", f"남은 지적 크리티컬 {grades.count('🔴')} · 경고 {grades.count('🟡')} · 확인 필요 {grades.count('⚠️')}"


def main(raw):
    data = json.loads(raw or "{}")
    if not isinstance(data, dict) or data.get("agent_type") not in (CODE_AGENT, DOC_AGENT):
        return
    sort = "code" if data["agent_type"] == CODE_AGENT else "doc"
    check = review_kind.CHECK_CODE if sort == "code" else review_kind.CHECK_DOC
    cwd = data.get("cwd") or os.getcwd()
    body = report_text(data)
    results = RESULT.findall(body)
    if not results:
        if sort == "code" and not post(cwd, git(cwd, "rev-parse", "HEAD"), check, "failure", "결과 줄 없음 — 리뷰를 다시 부른다"):
            print(json.dumps({"systemMessage": POST_FAILED}, ensure_ascii=False))
        return
    role = VERIFY if sort == "code" and set(ROLE.findall(body)) == {"검증"} else FIRST
    sha, resolved = results[-1]
    claimed = [] if resolved == "-" else resolved.split(",")
    path = ledger_path(cwd, sort)
    try:   # 대화 기록을 기다리는 일은 장부를 읽기 전에 끝낸다. 장부를 읽고 쓰는 사이에 기다리면 다른 워크트리가 적은 줄을 덮는다
        import review_trace
        trace = review_trace.columns(data, body)
    except Exception:
        trace = {}
    book = load(path)
    branch = git(cwd, "rev-parse", "--abbrev-ref", "HEAD")
    entry = book.get(branch) if isinstance(book.get(branch), dict) else {}
    opened, new, done = settle(entry, body, claimed, role)
    reviews = entry.get("reviews") if isinstance(entry.get("reviews"), list) else []
    at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")   # rule_log 의 t 와 같은 꼴
    top = toplevel(cwd)
    try:
        extra = rule_columns(top, opened, new)
    except Exception:   # 새 칸 때문에 장부 저장과 체크 올리기가 멈추지 않는다
        extra = {}
    try:
        extra["closed"] = closed_column(entry.get("open") if isinstance(entry.get("open"), dict) else {}, done, body)
    except Exception:
        pass
    try:
        extra["found"] = found_column(top, opened, new)
    except Exception:
        pass
    extra.update(trace)
    if role == VERIFY:
        try:
            extra["held"] = held_column(entry.get("open") if isinstance(entry.get("open"), dict) else {}, claimed, body)
        except Exception:
            pass
    reviews.append({"t": at, "sha": sha, "role": role, "new": new, "resolved": done, **extra})
    book[branch] = {**entry, "open": opened, "reviews": reviews}
    save(path, book)
    save_report(cwd, sort, role, branch, sha, body)

    ok = post(cwd, sha, check, *verdict(opened))
    verified, ran = entry.get("verified"), False
    if role == VERIFY:
        ran = post(cwd, sha, review_kind.CHECK_VERIFY, "success", review_kind.VERIFY_RAN)
        ok = ok and ran
    elif sort == "code" and isinstance(verified, str) and SHA.fullmatch(verified) and verified != sha and carries(cwd, verified, sha):
        desc = f"{review_kind.VERIFY_CARRIED} 검증은 {verified[:7]}에서 돌았다"
        ok = post(cwd, sha, review_kind.CHECK_VERIFY, "success", desc) and ok
    if ok or ran:
        mark(path, branch, sha, role, ok, ran)
    if not ok:
        print(json.dumps({"systemMessage": POST_FAILED}, ensure_ascii=False))


if __name__ == "__main__":
    raw = ""
    try:
        raw = sys.stdin.read()
        main(raw)
    except Exception as e:  # 훅은 세션을 막지 않는다
        try:
            import hook_fail
            hook_fail.record("review-status", type(e).__name__, raw)
        except Exception:
            pass
    sys.exit(0)
