#!/usr/bin/env python3
"""explain 학습용 저장 경로 — 세션이 경로를 짓지 않고 이 스크립트가 낸다 (하네스 레포 ADR-033 결정 1 · 2 · 5).

저장 폴더: CLAUDE_EXPLAIN_LEARN_CONFIG(테스트용) 또는 ~/.claude/explain-learn.json 의 "dir".
    없거나 깨졌거나 비면 ~/.local/share/claude-harness/explain-learn
세컨드브레인: CLAUDE_CONDUCTOR_CONFIG(테스트용) 또는 ~/.claude/conductor.json 의 secondBrain.path.
    저장 폴더가 그 안이면 기본 폴더로 바꾸고, 기본 폴더까지 안이면 경로를 내지 않는다.
    대소문자 · 한글 자모 표기만 다른 같은 폴더도 안으로 본다.
설정 파일 두 개는 읽기만 한다. 저장 폴더 밖에는 아무것도 만들지 않는다.

Usage:
    learn_path.py new <slug>              # 새 HTML 절대 경로 한 줄. 폴더가 없으면 만든다(파일은 안 만든다)
    learn_path.py wrong <HTML 파일 이름>   # 같은 폴더의 짝 틀린 문항 목록 절대 경로 한 줄
                                          # 그 HTML 이 링크면 경로를 내지 않는다(종료 1)
    learn_path.py solved <HTML 파일 이름>  # 같은 폴더의 짝 풀이 기록(.solved(-N).md) 절대 경로 한 줄. wrong 과 같은 검사
    learn_path.py list                    # 저장 폴더의 학습용 파일(HTML · 틀린 목록 · 풀이 기록) 절대 경로, 한 줄에 하나, 이름 순
    learn_path.py review [<갈래>]         # 복습 후보. 한 줄에 하나, 탭으로 나눔:
                                          #   past\t<경로>  3일 전(없으면 7일 전) 퀴즈(class="q") 든 학습용 HTML 가운데
                                          #                 풀이 흔적(링크 아닌 .solved(-N).md 또는 .wrong(-N).md)이 있는 것, 이름 순.
                                          #                 3일 전이 거름에 다 걸리면 7일 전을 본다
                                          #   wrong\t<경로> 가장 최근 틀린 목록. 다른 HTML 끼리는 짝 HTML 이름 순,
                                          #                 같은 HTML 끼리는 번호 순(.wrong.md=1 · .wrong-N.md=N)
                                          # 후보가 없으면 그 줄이 없다. 아무것도 만들지 않는다
                                          # 저장 폴더 안 링크는 건너뛴다(따라가 읽지 않는다)
                                          # 짝 HTML(.wrong(-N).md → .html)이 링크인 틀린 목록도 뺀다
                                          # <갈래>(FE · BE · infra · 제품 · UX · 복습 · 기타)를 주면 past 는 HTML 의, wrong 은 짝 HTML 의
                                          #   <body data-area> 가 같은 것만. 기타 · 값 없음 · 짝 HTML 없음은 맺지 않는다

stdout 에는 경로만, 이유 한 줄은 stderr 에 쓴다.
Exit: 0 성공 · 1 폴더를 만들 수 없음 / wrong · solved 의 HTML 이 저장 폴더에 없음 · 링크임 / 기본 폴더까지 세컨드브레인 안
      (review 는 후보 · 폴더가 없어도 0)
      · 2 사용법 오류 / slug · 파일 이름에 경로 문자(/ · \\ · ..)
"""
import datetime
import json
import os
import re
import sys
from pathlib import Path

AREAS = ("FE", "BE", "infra", "제품", "UX", "복습")   # 짝을 맺는 갈래(복습은 주간 복습). 기타는 받되 맺지 않는다
AREA_ARGS = AREAS + ("기타",)
AREA_RE = re.compile(r"<body\b[^>]*\bdata-area=\"([^\"]*)\"")
LEARN_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-.+\.html$|^\d{4}-\d{2}-\d{2}-.+\.wrong(-\d+)?\.md$"
                      r"|^\d{4}-\d{2}-\d{2}-.+\.solved(-\d+)?\.md$")
WRONG_RE = re.compile(r"\.wrong(-\d+)?\.md$")
TRACE_RE = re.compile(r"\.(?:wrong|solved)(?:-\d+)?\.md$")   # 풀이 흔적: 틀린 목록 · 풀이 기록


def _say(msg: str) -> None:
    print(f"learn_path: {msg}", file=sys.stderr)


def _resolve(p: str) -> Path:
    return Path(os.path.expanduser(p)).resolve()


def _read_json(path: Path):
    """(값, 상태) — 상태는 "missing" · "broken" · "ok"."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, "missing"
    except OSError:
        return None, "broken"
    try:
        return json.loads(text), "ok"
    except ValueError:
        return None, "broken"


def _default_dir() -> Path:
    return (Path.home() / ".local" / "share" / "claude-harness" / "explain-learn").resolve()


def _configured_dir():
    path = Path(os.environ.get("CLAUDE_EXPLAIN_LEARN_CONFIG") or Path.home() / ".claude" / "explain-learn.json")
    cfg, state = _read_json(path)
    if state == "missing":
        return None
    if state == "broken" or not isinstance(cfg, dict):
        _say(f"설정 파일이 깨졌다({path}) — 기본 폴더를 쓴다")
        return None
    d = cfg.get("dir")
    if not isinstance(d, str) or not d.strip():
        _say(f"설정 파일의 dir 이 비었다({path}) — 기본 폴더를 쓴다")
        return None
    return _resolve(d)


def _second_brain():
    path = Path(os.environ.get("CLAUDE_CONDUCTOR_CONFIG") or Path.home() / ".claude" / "conductor.json")
    cfg, state = _read_json(path)
    if state != "ok" or not isinstance(cfg, dict):
        return None
    sb = cfg.get("secondBrain")
    p = sb.get("path") if isinstance(sb, dict) else None
    return _resolve(p) if isinstance(p, str) and p.strip() else None


def _same(a, b) -> bool:
    """같은 폴더인가. 대소문자 · 한글 자모 표기만 다른 같은 폴더는 samefile 이 잡는다."""
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def _under(p: Path, root: Path) -> bool:
    """p 가 root 안인가(root 자신 포함)."""
    return p.is_relative_to(root) or any(_same(x, root) for x in (p, *p.parents))


def save_dir():
    """저장 폴더 — 세컨드브레인 밖임을 확인한 경로. 기본 폴더까지 안이면 None."""
    default = _default_dir()
    cand = _configured_dir() or default
    sb = _second_brain()
    if sb is None:
        return cand
    if cand != default and _under(cand, sb):
        _say(f"저장 폴더({cand})가 세컨드브레인 안이다 — 기본 폴더를 쓴다")
        cand = default
    if _under(cand, sb):
        _say(f"기본 폴더({cand})도 세컨드브레인 안이다 — 경로를 내지 않는다")
        return None
    return cand


def _bad_name(name: str) -> bool:
    return not name or "/" in name or "\\" in name or ".." in name


def _first_free(folder: Path, stem: str, suffix: str) -> Path:
    p = folder / f"{stem}{suffix}"
    n = 2
    while os.path.lexists(p):   # 끊긴 링크도 있는 이름이다
        p = folder / f"{stem}-{n}{suffix}"
        n += 1
    return p


def _has_quiz(p: Path) -> bool:
    try:
        return 'class="q"' in p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def _wrong_key(p: Path):
    """(짝 HTML 이름, 번호) — 같은 HTML 의 틀린 목록은 번호가 큰 것이 최근이다."""
    m = re.search(r"\.wrong(?:-(\d+))?\.md$", p.name)
    return (p.name[:m.start()], int(m.group(1) or 1)) if m else (p.name, 0)


def _area_of(html: Path):
    """짝 HTML 의 <body data-area> 값. 링크 · 없음 · 못 읽음이면 None."""
    if html.is_symlink() or not html.is_file():
        return None
    try:
        m = AREA_RE.search(html.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return None
    return m.group(1).strip() if m else None


def _review(folder: Path, area=None) -> None:
    """복습 후보를 stdout 에 쓴다. 읽기만 한다. area 를 주면 past · wrong 은 같은 갈래 HTML 의 것만."""
    if not folder.is_dir():
        return
    try:
        names = [p for p in folder.iterdir()
                 if not p.is_symlink() and p.is_file() and LEARN_RE.match(p.name)]   # 링크는 따라가지 않는다
    except OSError:
        return
    names.sort(key=lambda q: q.name)
    traced = {TRACE_RE.sub("", p.name) for p in names if TRACE_RE.search(p.name)}   # 풀이 흔적이 있는 HTML 이름(.html 뺌)
    today = datetime.date.today()
    for days in (3, 7):
        day = f"{today - datetime.timedelta(days=days):%Y-%m-%d}-"
        past = [p for p in names if p.name.startswith(day) and p.name.endswith(".html")
                and p.name[:-len(".html")] in traced and _has_quiz(p)
                and (area is None or (area in AREAS and _area_of(p) == area))]
        if past:
            for p in past:
                print(f"past\t{p}")
            break
    wrong = [p for p in names if WRONG_RE.search(p.name)
             and not (folder / WRONG_RE.sub(".html", p.name)).is_symlink()]   # 짝 HTML이 링크면 뺀다
    if area is not None:
        wrong = [p for p in wrong if area in AREAS
                 and _area_of(folder / WRONG_RE.sub(".html", p.name)) == area]
    if wrong:
        print(f"wrong\t{max(wrong, key=_wrong_key)}")


def main(argv) -> int:
    if not argv or argv[0] not in ("new", "wrong", "solved", "list", "review"):
        _say("사용법: learn_path.py new <slug> | wrong <HTML 파일 이름> | solved <HTML 파일 이름> | list | review [<갈래>]")
        return 2
    mode, args = argv[0], argv[1:]
    if mode == "review":
        if len(args) > 1 or (args and args[0] not in AREA_ARGS):
            _say(f"사용법: review [<갈래>] — 갈래는 {' · '.join(AREA_ARGS)} 중 하나")
            return 2
    elif len(args) != (0 if mode == "list" else 1):
        _say(f"사용법: 인자 수가 틀렸다({mode})")
        return 2
    if args and mode != "review" and _bad_name(args[0]):
        _say(f"이름에 경로 문자가 있거나 비었다: {args[0]!r}")
        return 2

    folder = save_dir()
    if folder is None:
        return 1

    if mode == "list":
        if folder.is_dir():
            for p in sorted(folder.iterdir(), key=lambda q: q.name):
                if p.is_file() and LEARN_RE.match(p.name):
                    print(p)
        return 0

    if mode == "review":
        _review(folder, args[0] if args else None)
        return 0

    if mode in ("wrong", "solved"):
        html = args[0]
        if not html.endswith(".html") or not (folder / html).is_file():
            _say(f"저장 폴더({folder})에 {html} 이 없다")
            return 1
        if (folder / html).is_symlink():
            _say(f"저장 폴더({folder})의 {html} 이 링크다 — 경로를 내지 않는다")
            return 1
        print(_first_free(folder, f"{html[:-len('.html')]}.{mode}", ".md"))
        return 0

    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        _say(f"폴더를 만들 수 없다({folder}): {e}")
        return 1
    print(_first_free(folder, f"{datetime.date.today():%Y-%m-%d}-{args[0]}", ".html"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
