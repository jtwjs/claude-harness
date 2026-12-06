#!/usr/bin/env python3
"""code-reviewer 가 끝나면 결과 줄을 읽어 리뷰한 커밋에 code-review 커밋 상태를 올린다(ADR-044).

SubagentStop 훅. 표준 입력 JSON 하나(agent_type · cwd · agent_transcript_path · last_assistant_message).
- agent_type 이 claude-harness:code-reviewer 가 아니면 아무것도 하지 않는다(gh 0번).
- 보고 글: 기록 파일의 마지막 SubagentHandback 넘김 글 → 입력의 last_assistant_message → 기록 파일의 마지막 assistant 글.
- 결과 줄 `REVIEW-RESULT <40자> resolved=<번호,…|->` 과 지적 번호 줄 `- [<7자>-<n>] 🔴|🟡|⚠️` 만 읽는다.
- 남은 지적은 장부(git-path claude-review.json, 브랜치별)에 든다. 다시 부른 리뷰가 resolved 로 말한 번호만 지운다.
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
FINDING = re.compile(r"^- \[([0-9a-f]{7}-\d+)\] (🔴|🟡|⚠️)(.*)$", re.M)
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


def git(cwd, *args):
    r = subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, text=True, timeout=10)
    if r.returncode != 0:
        raise RuntimeError("git")
    return r.stdout.strip()


def ledger_path(cwd):
    p = git(cwd, "rev-parse", "--git-path", "claude-review.json")
    return p if os.path.isabs(p) else os.path.join(cwd, p)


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
        done = [] if resolved == "-" else [n for n in resolved.split(",") if n in before]
        found = {n: f"{grade} {rest.strip()}"[:200] for n, grade, rest in FINDING.findall(body)}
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
            desc = f"남은 지적 🔴 {grades.count('🔴')} · 🟡 {grades.count('🟡')} · 확인 필요 {grades.count('⚠️')}"
        ok = post(cwd, sha, state, desc)
    if not ok:
        print(json.dumps({"systemMessage": POST_FAILED}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # 훅은 세션을 막지 않는다
        pass
    sys.exit(0)
