#!/usr/bin/env python3
"""작업 기록에 한 줄을 더한다(하네스 레포 ADR-138). 할 일 · 이유 · 트랙의 한 줄 이름이 파일에 닿는 길은 여기 한 곳이다.

배경: 막힌 줄만 보면 그때 무엇을 왜 하려 했는지 알 수 없다. 단계의 시작마다 한 줄씩 따로 남긴다.
자리: 하네스 폴더의 work-log.jsonl(paths.work_log_file). 줄의 키와 뜻은 플러그인 폴더의 records.json 이 정본이다.
글: 사람이 읽을 글이 들어서, 적기 전에 비공개 낱말과 열쇠 꼴을 본다. 걸리면 어느 낱말인지 남기지 않고 글 전체를 「가림」으로 바꾼다.
  못 가리는 것: 비공개 목록에 없는 이름, 이름 없이 적은 평범한 꼴의 비밀번호, 아래 KEYS 에 없는 다른 서비스의 열쇠, = 나 : 없이 이름 뒤에 빈칸만 두고 적은 값, Bearer 가 아닌 인증 머리글의 값.
틀리는 방향: 더 가리기. 목록이 있는데 못 읽으면 가린다. 목록이 아예 없는 컴퓨터면 열쇠 꼴만 본다.
쓰기: 잠금을 걸지도 보지도 않고 쓰기 한 번으로 덧붙인다. 관측 때문에 하던 일이 기다리지 않게 하려는 것이다. 쓰다 끊긴 줄은 고치지 않고 읽는 쪽이 건너뛴다. 끊긴 줄에는 줄바꿈이 없어 바로 다음 줄 하나도 같이 못 읽는다.
오류: 함수는 예외도 글도 내지 않는다. 못 쓰면 False 이고, 부른 쪽의 판정과 종료 코드는 그대로다.

부르는 법(scripts/session_open.py 가 낸 줄이 부른다):
  python3 work_log.py track <폴더> <한 줄 이름>   그 폴더에 적힌 트랙 이름으로 「트랙」 줄을 남긴다. 남겼으면 종료 0
      못 남겼으면 표준 오류에 한 줄을 내고 종료 1. 그 줄에 한 줄 이름을 싣지 않는다
"""
import datetime
import json
import os
import re
import stat
import sys
import unicodedata

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402

HIDDEN = "가림"
NO_DO, NO_WHY = "할 일 없음", "이유 없음"
LIMIT = 120   # 글 하나의 글자 수
# 열쇠의 앞 글자는 낱말의 앞에 있고 뒤가 열쇠만큼 길 때만 본다. task-list · disk-usage 를 가리지 않으려는 것이다
# GitHub 의 ghs_ 는 뒤에 앱 번호와 밑줄이 더 오는 꼴이 있어 밑줄도 받는다
KEYS = re.compile(
    r"(?<![A-Za-z0-9])(?:sk-[A-Za-z0-9_-]{20}|gh[pousr]_[A-Za-z0-9_]{20}|github_pat_[A-Za-z0-9_]{20}|AKIA[A-Z0-9]{16}|xox[a-z]-[A-Za-z0-9-]{10})"
    r"|-----BEGIN [A-Z0-9 ]*PRIVATE KEY")
# 이름에 값을 넣은 꼴. 앞에 붙은 말(GITHUB_TOKEN · api_key)은 가르지 않는다
NAMED = re.compile(r"""(?:password|passwd|pwd|비밀번호|token|secret|key)[\\"'`]*\s*[:=]\s*\S""", re.I)
# 인증 머리글의 값과, 주소에 넣은 비밀번호. 포트가 든 보통 주소는 @ 앞에 / 가 있어 걸리지 않는다
CARRIED = re.compile(r"bearer\s+\S{20}|://[^\s/:@]*:[^\s/]+@", re.I)


def _has_private_word(text):
    """비공개 목록의 낱말이 있나. 목록이 없으면 False. 목록을 못 읽으면 예외를 낸다."""
    place = os.environ.get("CLAUDE_PRIVATE_WORDS") or paths.private_list()
    if not place:
        return False
    import identifier_check   # 불러오는 데 오래 걸린다. 볼 글과 목록이 있을 때만 쓴다
    try:
        words = identifier_check.read_words(place)
    except identifier_check.ListUnreadable as e:
        if isinstance(e.__cause__, FileNotFoundError):
            return False
        raise
    text = unicodedata.normalize("NFC", text)
    return any(word.search(text) for _, word in words)


def clean(text):
    """기록에 적어도 되는 한 줄. 자르기 전의 글로 보고, 걸리거나 볼 수 없으면 「가림」이다."""
    try:
        text = " ".join(text.splitlines())
        seen = unicodedata.normalize("NFC", text)   # 풀어 쓴 한글(NFD)도 같은 글자로 본다
        if any(shape.search(seen) for shape in (KEYS, NAMED, CARRIED)) or _has_private_word(text):
            return HIDDEN
    except Exception:   # 어떤 까닭이든 못 봤으면 적지 않는다
        return HIDDEN
    return text if len(text) <= LIMIT else text[:LIMIT] + "…"


def _said(text, empty):
    return clean(text) if text and text.strip() else empty


def _common(kind, repo, track, session):
    row = {"t": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "kind": kind, "repo": repo, "track": track}
    session = session or os.environ.get("CLAUDE_CODE_SESSION_ID")
    if session:
        row["session"] = session
    try:
        import review_trace
        version = review_trace.harness()
    except Exception:   # 판을 못 읽어도 줄은 남긴다
        version = None
    if version:
        row["harness"] = version
    return row


def _append(row):
    """줄 하나를 쓰기 한 번으로 덧붙인다. 끝까지 썼으면 True."""
    try:
        path = paths.work_log_file()
        # UTF-8 로 못 적는 글자는 \udcff 꼴이 된다. JSON 에서도 같은 뜻이라 줄이 온전하다
        line = (json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8", "backslashreplace")
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        # O_NONBLOCK 이 없으면 이름 있는 파이프를 열다가 멈춘다
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        try:
            return stat.S_ISREG(os.fstat(fd).st_mode) and os.write(fd, line) == len(line)
        finally:
            os.close(fd)
    except Exception:
        return False


def stage_row(repo, branch, track, stage, by, do=None, why=None, session=None):
    """「단계」 줄을 남긴다. 남겼으면 True. 세션을 안 넘기면 이 세션의 번호다."""
    return _append({**_common("단계", repo, track, session), "branch": branch, "stage": stage, "stage_by": by,
                    "do": _said(do, NO_DO), "why": _said(why, NO_WHY)})


def track_row(repo, track, title, session=None):
    """「트랙」 줄을 남긴다. 남겼으면 True. 한 줄 이름이 비면 쓰지 않는다."""
    title = _said(title, "")
    return bool(title) and _append({**_common("트랙", repo, track, session), "title": title})


def _track(folder, title):
    import stage_file
    import track_file
    repo, track = stage_file.repo_name(folder), track_file.name_at(stage_file._place(folder, "track"))
    if repo and track != track_file.UNKNOWN and track_row(repo, track, title):
        return 0
    print("work_log: 작업 기록에 「트랙」 줄을 못 남겼다", file=sys.stderr)
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "track":
        print("쓰는 법: work_log.py track <폴더> <한 줄 이름>", file=sys.stderr)
        sys.exit(2)
    sys.exit(_track(*sys.argv[2:]))
