#!/usr/bin/env python3
"""[whole-read] 판정 본체. whole-read.sh 가 부른다(하네스 레포 ADR-090).

입력: 표준 입력 훅 JSON(PreToolUse, tool_name Read).
출력: stdout 한 줄 `<결과>\t<상세>\t<git 최상위>`(기록용). 결과는 pass · skip · blocked. 빈 칸은 `-` 로 낸다
  (껍데기가 탭으로 나눌 때 이어진 탭이 하나로 합쳐져 칸이 밀리지 않게).
  막으면 stderr 에 알림을 쓰고 종료 2. 그 밖은 종료 0.
문제가 생기면(설정이 JSON 이 아님 · 키의 꼴이 다름 · 예외) 지나간다(skip, 상세 error). 표준 라이브러리만 쓴다.
"""
import json
import os
import re
import sys

MAX_BYTES = 30 * 1024   # 이보다 큰 파일은 통째로 읽기에 커서 막지 않는다. 읽기 도구는 바이트가 아니라 토큰 수로 잘라, 바이트로 작아도 빽빽한 파일은 통째로 안 읽힌다(사용자, 2026-12-22)
CONFIG = os.path.join(".claude", "harness.json")


def done(result, detail="", top="", code=0):
    print(f"{result}\t{detail or '-'}\t{top or '-'}")
    sys.exit(code)


def number(v):
    if isinstance(v, bool):
        return None
    return v if isinstance(v, (int, float)) else None   # 숫자가 아니면(글자 "50" 포함) 없는 것으로 본다


def git_top(start):
    """`.git`(폴더 또는 worktree 의 파일)이 있는 가장 가까운 위 폴더. 없으면 None. git 을 부르지 않는다."""
    p = os.path.realpath(start)
    while True:
        if os.path.exists(os.path.join(p, ".git")):
            return p
        parent = os.path.dirname(p)
        if parent == p:
            return None
        p = parent


def pattern_re(pat):
    """레포 기준 패턴 → 정규식. `**` 는 깊이를 가리지 않고, `*` · `?` 는 한 칸 안에서만 맞는다."""
    out, i = [], 0
    while i < len(pat):
        if pat.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pat.startswith("**", i):
            out.append(".*")
            i += 2
        elif pat[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pat[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pat[i]))
            i += 1
    return re.compile("".join(out))


def judge(data):
    if data.get("tool_name") != "Read" or not isinstance(data.get("tool_input"), dict):
        done("pass")
    ti = data["tool_input"]
    offset, limit = number(ti.get("offset")), number(ti.get("limit"))
    if limit is None and (offset is None or offset <= 1):
        done("pass")   # 잘라 읽지 않는다
    cwd = data.get("cwd")
    if not isinstance(cwd, str) or not os.path.isdir(cwd):
        cwd = os.getcwd()
    top = git_top(cwd)
    if not top or not os.path.isfile(os.path.join(top, CONFIG)):
        done("skip", "off", top or "")
    try:
        with open(os.path.join(top, CONFIG), encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        done("skip", "error", top)
    hooks = cfg.get("hooks") if isinstance(cfg, dict) else None
    if hooks is None or (isinstance(hooks, dict) and hooks.get("wholeRead") is None):
        done("skip", "off", top)
    pats = hooks.get("wholeRead") if isinstance(hooks, dict) else None
    if not isinstance(pats, list) or not all(isinstance(p, str) for p in pats):
        done("skip", "error", top)
    if not pats:
        done("skip", "off", top)

    fp = ti.get("file_path")
    if not isinstance(fp, str) or not fp:
        done("pass", "", top)
    real = os.path.realpath(fp if os.path.isabs(fp) else os.path.join(cwd, fp))
    if not real.startswith(top + os.sep):
        done("pass", "", top)   # 레포 밖(링크가 밖을 가리키는 것 포함)은 보지 않는다
    rel = os.path.relpath(real, top).replace(os.sep, "/")
    if not any(pattern_re(p).fullmatch(rel) for p in pats):
        done("pass", "", top)
    if not os.path.isfile(real) or os.path.getsize(real) > MAX_BYTES:
        done("pass", "", top)
    with open(real, "rb") as f:
        body = f.read()
    lines = body.count(b"\n") + (1 if body and not body.endswith(b"\n") else 0)
    if (offset is None or offset <= 1) and (limit is None or limit >= lines):
        done("pass", "", top)   # 정한 범위가 파일 전체를 덮는다

    shown = lambda v: "없음" if v is None else str(v)   # 숫자일 때만 받은 값을 옮긴다
    sys.stderr.write(
        f"[whole-read] 막음: {rel} 를 offset={shown(offset)} · limit={shown(limit)} 으로 잘라 읽으려 했다. "
        f"이 파일은 레포 설정(hooks.wholeRead)이 정한 프롬프트 파일이라 통째로 읽어야 한다.\n"
        f"대신 할 일: offset · limit 없이 같은 파일을 다시 읽는다.\n"
        f"여전히 되는 것: 패턴 밖 파일과 {MAX_BYTES // 1024}KB를 넘는 파일은 잘라 읽어도 된다.\n")
    done("blocked", "partial", top, 2)


if __name__ == "__main__":
    try:
        data = json.loads(sys.stdin.read())
        if not isinstance(data, dict):
            done("pass")
        judge(data)
    except SystemExit:
        raise
    except Exception:  # 훅은 문제가 생기면 지나간다
        print("skip\terror\t-")
        sys.exit(0)
