#!/usr/bin/env python3
"""[whole-read] 판정 본체. whole-read.sh 가 부른다(하네스 레포 ADR-090).

입력: 표준 입력 훅 JSON(PreToolUse, tool_name Read · Grep).
설정(.claude/harness.json 의 hooks.wholeRead): 키 없음 · 빈 목록은 프로젝트 자리를 기본 패턴으로, 목록은 그 목록만 본다.
  false 는 끈 것이다(skip, 상세 off). 설치된 플러그인 글은 false 가 아니면 늘 본다.
출력: stdout 한 줄 `<결과>\t<상세>\t<git 최상위>`(기록용). 결과는 pass · skip · blocked. 빈 칸은 `-` 로 낸다
  (껍데기가 탭으로 나눌 때 이어진 탭이 하나로 합쳐져 칸이 밀리지 않게).
  막으면 stderr 에 알림을 쓰고 종료 2. 그 밖은 종료 0.
  막을 때 상세는 읽기 도구 `partial:<파일 바이트 수>` · 검색 도구 `grep:<파일 바이트 수>` 다.
문제가 생기면(설정이 JSON 이 아님 · 키의 꼴이 다름 · 예외) 지나간다(skip, 상세 error). 표준 라이브러리만 쓴다.
"""
import functools
import json
import os
import re
import sys

PROJECT_DEFAULT = (".claude/references/**/*.md",)   # 프로젝트 자리의 기본 패턴(git 최상위 기준)
# 설치된 이 플러그인의 글: 실제 경로가 INSTALLED 꼴이고, 버전 폴더 아래 상대 경로가 INSTALLED_DOCS 가운데 하나다
INSTALLED = re.compile(r".*/plugins/cache/[^/]+/claude-harness/[^/]+/(.+)", re.S)
INSTALLED_DOCS = ("skills/**/*.md", "agents/*.md", "docs/**/*.md")
CONFIG = os.path.join(".claude", "harness.json")


class Skip(Exception):
    """판정하지 않고 지나간다. 글자는 기록의 상세(off · error)다."""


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


def matches(rel, pats):
    return any(pattern_re(p).fullmatch(rel) for p in pats)


@functools.lru_cache(maxsize=None)
def project_rules(cwd):
    """지금 폴더의 (git 최상위, 프로젝트 자리 패턴). 설정이 없거나 git 밖이면 패턴이 빈다. 껐거나 못 읽으면 Skip."""
    top = git_top(cwd)
    if not top or not os.path.isfile(os.path.join(top, CONFIG)):
        return top, ()
    try:
        with open(os.path.join(top, CONFIG), encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        raise Skip("error")
    hooks = cfg.get("hooks", {}) if isinstance(cfg, dict) else None
    if not isinstance(hooks, dict):
        raise Skip("error")
    pats = hooks.get("wholeRead", [])
    if pats is False:
        raise Skip("off")
    if not isinstance(pats, list) or not all(isinstance(p, str) for p in pats):
        raise Skip("error")
    return top, tuple(pats) or PROJECT_DEFAULT


def whole_doc(path, cwd):
    """이 경로가 통째로 읽을 글인가 → (걸리는가, 보여 줄 경로, 파일 바이트 수). path 는 절대 경로다. 껐거나 설정을 못 읽으면 Skip."""
    top, pats = project_rules(cwd)
    real = os.path.realpath(path)   # 링크는 실제 경로로 푼다
    if not os.path.isfile(real):
        return False, path, 0
    if top and real.startswith(top + os.sep):
        rel = os.path.relpath(real, top).replace(os.sep, "/")
        if matches(rel, pats):
            return True, rel, os.path.getsize(real)
    m = INSTALLED.fullmatch(real.replace(os.sep, "/"))
    if m and matches(m.group(1), INSTALLED_DOCS):
        return True, path, os.path.getsize(real)
    return False, path, 0


def count_lines(path):
    with open(path, "rb") as f:
        body = f.read()
    return body.count(b"\n") + (1 if body and not body.endswith(b"\n") else 0)


def judge_read(ti, cwd, top):
    offset, limit = number(ti.get("offset")), number(ti.get("limit"))
    fp = ti.get("file_path")
    if limit is None or not isinstance(fp, str) or not fp:
        done("pass", "", top)   # limit 이 없으면 끝까지 읽는다(offset 만 준 이어 읽기 포함)
    path = os.path.join(cwd, fp)   # fp 가 절대 경로면 그대로다
    hit, shown, size = whole_doc(path, cwd)
    if not hit:
        done("pass", "", top)
    if (offset is None or offset <= 1) and limit >= count_lines(path):
        done("pass", "", top)   # 정한 범위가 파일 전체를 덮는다
    sys.stderr.write(
        f"[whole-read] 막음: {shown} 를 offset={'없음' if offset is None else offset} · limit={limit} 으로 잘라 읽으려 했다. "
        f"이 글은 통째로 읽는 프롬프트 글이다.\n"
        f"대신 할 일: 읽기 도구로 같은 경로를 limit 없이 읽는다. 한 번에 다 안 나오면 offset만 주고 이어 읽는다. "
        f"줄 번호는 통째로 읽은 결과에 이미 있다.\n"
        f"여전히 되는 것: 이 글의 이름 · 있는지 · 줄 수를 보는 것, 고치는 것, 패턴 밖 파일을 잘라 읽는 것. "
        f"끄려면 프로젝트 설정의 hooks.wholeRead 를 false 로 둔다.\n")
    done("blocked", f"partial:{size}", top, 2)


def judge_grep(ti, cwd, top):
    path = ti.get("path")
    if ti.get("output_mode") != "content" or not isinstance(path, str) or not path:
        done("pass", "", top)   # 파일 이름 · 개수만 내거나 대상이 글 하나가 아니다
    hit, shown, size = whole_doc(os.path.join(cwd, path), cwd)
    if not hit:
        done("pass", "", top)   # 폴더도 여기로 온다
    sys.stderr.write(
        f"[whole-read] 막음: {shown} 의 내용을 검색 도구로 잘라 내려 했다. 이 글은 통째로 읽는 프롬프트 글이다.\n"
        f"대신 할 일: 읽기 도구로 이 경로를 limit 없이 읽는다. 줄 번호는 통째로 읽은 결과에 이미 있다.\n"
        f"여전히 되는 것: 파일 이름만 찾기(output_mode files_with_matches) · 개수 세기(count) · 폴더를 대상으로 한 검색.\n")
    done("blocked", f"grep:{size}", top, 2)


JUDGES = {"Read": judge_read, "Grep": judge_grep}


def judge(data):
    judge_tool = JUDGES.get(data.get("tool_name"))
    if not judge_tool or not isinstance(data.get("tool_input"), dict):
        done("pass")
    cwd = data.get("cwd")
    if not isinstance(cwd, str) or not os.path.isdir(cwd):
        cwd = os.getcwd()
    top = git_top(cwd) or ""
    try:
        judge_tool(data["tool_input"], cwd, top)
    except Skip as e:
        done("skip", str(e), top)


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
