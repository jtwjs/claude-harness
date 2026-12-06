#!/usr/bin/env python3
"""code-reviewer 가 끝나면 결과 줄을 읽어 리뷰한 커밋에 code-review 커밋 상태를 올린다(ADR-044).

SubagentStop 훅. 표준 입력 JSON 하나(agent_type · cwd · agent_transcript_path · last_assistant_message).
- agent_type 이 claude-harness:code-reviewer 가 아니면 아무것도 하지 않는다(gh 0번).
- 보고 글: 기록 파일의 마지막 SubagentHandback 넘김 글 → 입력의 last_assistant_message → 기록 파일의 마지막 assistant 글.
- 결과 줄 `REVIEW-RESULT <40자> resolved=<번호,…|->` 과 번호 `[<7자>-<n>]` 이 든 줄만 읽는다. 번호 뒤 첫 등급
  기호(🔴 · 🟡 · ⚠)를 쓰고, 등급이 없으면 확인 필요로 센다.
- 남은 지적은 장부(git-common-dir 의 claude-review.json, 브랜치별)에 든다. 다시 부른 리뷰가 resolved 로 말한 번호만 지운다.
- 상태: 남은 지적이 없으면 success, 있으면 failure. 결과 줄이 없으면 HEAD 에 failure, 장부는 고치지 않는다.
- 올리기가 실패하면 systemMessage 한 줄. 어떤 경우에도 종료 0(세션을 막지 않는다).
시간 상한: CLAUDE_REVIEW_STATUS_TIMEOUT 초(기본 10).
"""
import json
import os
import re
import subprocess
import sys

AGENT = "claude-harness:code-reviewer"
RESULT = re.compile(r"^REVIEW-RESULT ([0-9a-f]{40}) resolved=(-|[0-9a-f]{7}-\d+(?:,[0-9a-f]{7}-\d+)*)\s*$", re.M)
FINDING_ID = re.compile(r"\[([0-9a-f]{7}-\d+)\]")
GRADE = re.compile("(🔴|🟡|⚠)️?")
POST_FAILED = "리뷰 체크를 올리지 못했다 — push 뒤 리뷰를 다시 부른다"


def transcript(path):
    rows = []
    try:
        with open(path, encoding="utf-8") as f:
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


def findings(body):
    """번호 → "<등급> <줄 글>". 번호가 줄 어디에 있든 후보로 보고, 번호 뒤 첫 등급 기호를 쓴다.
    같은 번호는 등급이 있는 첫 줄을 쓰고, 어느 줄에도 등급이 없으면 확인 필요(⚠️)로 센다."""
    found, bare = {}, {}
    for line in body.splitlines():
        if RESULT.match(line):
            continue
        for m in FINDING_ID.finditer(line):
            n = m.group(1)
            rest = line[m.end():]
            g = GRADE.search(rest)
            if g and n not in found:
                grade = "⚠️" if g.group(1) == "⚠" else g.group(1)
                found[n] = f"{grade} {rest[g.end():].strip()}"[:200]
            elif not g and n not in bare:
                bare[n] = f"⚠️ {rest.strip()}"[:200]
    for n, v in bare.items():
        found.setdefault(n, v)
    return found


def git(cwd, *args):
    r = subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, text=True, timeout=10)
    if r.returncode != 0:
        raise RuntimeError("git")
    return r.stdout.strip()


def ledger_path(cwd):
    # worktree 공용 자리 — worktree 를 지우고 다시 만들어도 같은 브랜치의 앞 지적이 남는다
    p = git(cwd, "rev-parse", "--git-common-dir")
    return os.path.join(p if os.path.isabs(p) else os.path.join(cwd, p), "claude-review.json")


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def post(cwd, sha, state, desc):
    """커밋 상태를 올린다. 성공이면 True."""
    timeout = float(os.environ.get("CLAUDE_REVIEW_STATUS_TIMEOUT", "10"))
    try:
        r = subprocess.run(
            ["gh", "api", "-X", "POST", f"repos/{{owner}}/{{repo}}/statuses/{sha}",
             "-f", f"state={state}", "-f", "context=code-review", "-f", f"description={desc}"],
            cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return False
    return r.returncode == 0


def main():
    data = json.loads(sys.stdin.read() or "{}")
    if not isinstance(data, dict) or data.get("agent_type") != AGENT:
        return
    cwd = data.get("cwd") or os.getcwd()
    body = report_text(data)
    results = RESULT.findall(body)
    if not results:
        ok = post(cwd, git(cwd, "rev-parse", "HEAD"), "failure", "결과 줄 없음 — 리뷰를 다시 부른다")
    else:
        sha, resolved = results[-1]
        path = ledger_path(cwd)
        book = load(path)
        branch = git(cwd, "rev-parse", "--abbrev-ref", "HEAD")
        entry = book.get(branch) if isinstance(book.get(branch), dict) else {}
        before = entry.get("open") if isinstance(entry.get("open"), dict) else {}
        claimed = [] if resolved == "-" else resolved.split(",")
        done = [n for n in claimed if n in before]
        # 고친 앞 번호를 본문에 다시 써도 resolved 가 이긴다. 커밋 접두로 거르지 않는다(접두를 틀리면 새 지적이 빠진다)
        found = {n: v for n, v in findings(body).items() if n not in claimed}
        opened = {n: v for n, v in before.items() if n not in done}
        opened.update(found)
        reviews = entry.get("reviews") if isinstance(entry.get("reviews"), list) else []
        reviews.append({"sha": sha, "new": sorted(found), "resolved": done})
        book[branch] = {"open": opened, "reviews": reviews}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(book, f, ensure_ascii=False, indent=1)
        if not opened:
            state, desc = "success", "남은 지적 없음"
        else:
            grades = [v.split(" ", 1)[0] for v in opened.values()]
            state = "failure"
            # GitHub 은 상태 설명의 4바이트 글자(이모지)를 거절한다 — 설명은 글로만 쓴다
            desc = f"남은 지적 크리티컬 {grades.count('🔴')} · 경고 {grades.count('🟡')} · 확인 필요 {grades.count('⚠️')}"
        ok = post(cwd, sha, state, desc)
    if not ok:
        print(json.dumps({"systemMessage": POST_FAILED}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # 훅은 세션을 막지 않는다
        pass
    sys.exit(0)
