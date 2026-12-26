"""[tdd-guard] 판정 본체. tdd-guard.sh 가 부른다.

입력: 표준 입력의 PreToolUse 훅 JSON · 첫 인자는 레포 최상위.
출력: 막으면 거절 JSON 한 줄, 아니면 「결과<탭>상세」 한 줄(훅 기록용). 둘 다 종료 0 이다. 예외로 죽으면 껍데기가 통과시키고 error 로 적는다.
대상 · 면제 · 선언만 있는 파일 · 짝 찾기의 기준은 이 파일 한 벌이다.
파일 수정 도구의 판정은 다른 lib 모듈을 부르지 않는다. 그 모듈이 깨져도 이 판정은 살아 있어야 한다.
표준 라이브러리만 쓴다.
"""
import fnmatch
import json
import os
import pathlib
import re
import sys

RULE_FILE = ".claude/rules/testing.md"


def settings(root):
    """레포의 짝 테스트 설정 → (상태, tdd 칸). 상태는 on · off · nocfg · badinput."""
    path = os.path.join(root, ".claude", "harness.json")
    if not os.path.isfile(path):
        return "nocfg", {}
    try:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        return "badinput", {}
    tdd = cfg.get("tdd") or {}
    return ("on" if tdd.get("enabled") else "off"), tdd


def is_jvm(p):
    return p.suffix in (".kt", ".java")


def skipped(rel, tdd):
    """경로만 보고 짝을 안 묻는 파일이면 그 까닭(notarget · exempt · testfile), 아니면 빈 글."""
    def match(pats):
        return any(fnmatch.fnmatch(rel, p) for p in pats)

    if not match(tdd.get("include") or []):
        return "notarget"            # 대상 범위 밖
    if match(tdd.get("exclude") or []):
        return "exempt"              # 면제
    p = pathlib.Path(rel)
    if any(s in p.name for s in (".test.", ".spec.")) or "__tests__" in p.parts:
        return "testfile"            # 테스트 파일 자체
    if is_jvm(p) and (p.stem.endswith(("Test", "Tests")) or "/src/test/" in f"/{rel}"):
        return "testfile"            # JVM 테스트 파일 자체
    return ""


def declares_only(rel, text):
    """선언만 있는 파일(data class · enum · type · interface, 함수 본문 0)인가 — testing.md §0 「타입 선언」"""
    code = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
    logic = r"\bfun\b|\binit\s*\{|\bget\(\)" if is_jvm(pathlib.Path(rel)) else r"\bfunction\b|=>|\bclass\b"
    return bool(code.strip()) and not re.search(logic, code)


def candidates(rel):
    """짝 테스트가 될 수 있는 경로들과, 알림에 보일 기대 경로."""
    p = pathlib.Path(rel)
    stem, ext = p.name.rsplit(".", 1)[0], p.suffix
    if is_jvm(p):
        # src/main/kotlin/a/Foo.kt ↔ src/test/kotlin/a/FooTest.kt (또는 FooTests.kt)
        tdir = pathlib.Path(f"/{rel}".replace("/src/main/", "/src/test/", 1).lstrip("/")).parent
        return [tdir / f"{stem}Test{ext}", tdir / f"{stem}Tests{ext}"], f"{tdir}/{stem}Test{ext}"
    cands = [p.with_name(f"{stem}.test{ext}"), p.with_name(f"{stem}.spec{ext}"),
             p.parent / "__tests__" / f"{stem}.test{ext}",
             p.with_name(f"{stem}.test.ts"), p.with_name(f"{stem}.test.tsx")]
    return cands, f"{stem}.test{ext} 또는 __tests__/{stem}.test{ext}"


def pair(root, rel, after, tdd, coming=frozenset()):
    """파일 하나 → (결과, 상세, 기대 경로). 결과는 ignore · paired · missing.
    after 는 바뀐 뒤의 내용이다. None 이면 내용을 모르는 것이라 선언만 있는지 보지 않는다.
    coming 은 같은 커밋에 들어갈 파일(레포 최상위 기준)이다. 짝이 폴더에 없어도 여기 있으면 있는 것이다."""
    why = skipped(rel, tdd)
    if why:
        return "ignore", why, ""
    if after is not None and declares_only(rel, after):
        return "ignore", "decl", ""
    cands, expect = candidates(rel)
    if any(str(c) in coming or (pathlib.Path(root) / c).is_file() for c in cands):
        return "paired", "", expect
    return "missing", "", expect


def deny(reason):
    return json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}, ensure_ascii=False)


def edit(payload, root):
    """파일 수정 도구(Write · Edit) → 표준 출력에 낼 한 줄."""
    state, tdd = settings(root)
    if state != "on":
        return f"{state}\t"
    ti = payload.get("tool_input") or {}
    fp = ti.get("file_path") or ""
    if not fp:
        return "noinput\t"
    try:
        rel = str(pathlib.Path(fp).resolve().relative_to(root))
    except Exception:
        return "ignore\toutside"     # 레포 밖 파일은 대상 아님
    why = skipped(rel, tdd)
    if why:
        return f"ignore\t{why}"
    if "content" in ti:
        after = ti.get("content") or ""
    else:                            # Edit: 지금 파일에 바꿀 조각을 대 본 결과로 판정
        try:
            cur = (pathlib.Path(root) / rel).read_text(encoding="utf-8")
        except Exception:
            cur = ""
        after = cur.replace(ti.get("old_string") or "", ti.get("new_string") or "")
    result, detail, expect = pair(root, rel, after, tdd)
    if result != "missing":
        return f"{result}\t{detail}"
    # 알림은 레포에 실제로 있는 파일만 가리킨다 — 없는 규칙 파일을 가리키면 막힌 세션이 찾다가 멈춘다
    lines = [
        f"[tdd-guard] '{rel}' 의 짝 테스트가 없어 쓰기를 막았습니다.",
        f"  대신 할 일: 실패 테스트를 먼저 씁니다. 기대 경로: {expect}",
        "  대상 범위는 .claude/harness.json 의 tdd.include, 면제는 tdd.exclude 입니다.",
    ]
    if (pathlib.Path(root) / RULE_FILE).is_file():
        lines.append(f"  무엇을 테스트하고 무엇을 안 하는지의 정본은 {RULE_FILE} §0 입니다.")
    lines.append("  여전히 되는 것: 테스트 파일 쓰기 · 대상 밖이나 면제 파일 쓰기 · 짝 테스트가 생긴 뒤 이 파일 쓰기.")
    return deny("\n".join(lines))


def main():
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "surrogateescape"))
    except Exception:
        return "badinput\t"
    return edit(payload, sys.argv[1])


if __name__ == "__main__":
    print(main())
