"""파이썬을 바로 부르는 기록 훅과 게이트가 훅 기록에 한 줄을 남긴다. rule_log.py · review_status.py · plugin_root.py 와 게이트 스크립트 넷이 쓴다.

record 는 실패한 자리에서만 부르고 결과가 늘 error 다. log 는 다른 결과 낱말도 남긴다(관측 줄을 쓴 뒤의 pass 한 줄, ADR-136 · 셸 명령 뒤에 규칙을 보이는 훅의 notice 와 clean, ADR-143).
gate 는 게이트 스크립트의 main 을 감싸 끝날 때 한 줄을 남긴다(ADR-136 D5).

기록이 0건일 때 일이 없던 것인지 훅이 고장 난 것인지 가르려는 것이다. 줄의 꼴과 자리는 hook-log.sh 가 정한다.
오류 글 · 명령 · 경로는 적지 않는다(비밀값이 섞일 수 있다). 상세 칸에는 오류 종류 이름이나 수만 간다. 머리를 못 읽는 규칙은 오류 종류 뒤에 규칙 파일 이름의 지문을 붙인다.
오류 처리: 못 남기면 조용히 끝난다. 부르는 훅의 출력과 종료 코드를 바꾸지 않는다.
"""
import json
import os
import signal
import subprocess
import sys
import time

TIMEOUT = 3        # bash 한 번의 상한(초)
INPUT_HEAD = 4000  # hook-log.sh 가 세션 칸을 찾는 앞부분의 길이
INPUT_TAIL = 1000  # hook-log.sh 가 부른 번호를 찾는 끝부분의 길이
LOG_LINE = '. "$1" && hook_log "$2" "$3" "$4" "$5" "$6"'


def record(hook, kind, raw=""):
    """실패 한 줄. kind 는 오류 종류 이름이다."""
    log(hook, "error", kind, raw)


def log(hook, result, detail, raw="", origin="harness", ms="", repo=None):
    """한 줄을 남긴다. raw 는 훅 입력 원문이고, 세션 칸과 부른 번호 칸을 뽑는 데만 쓴다.
    origin 은 출처(harness · gate), ms 는 걸린 시간(밀리초, 못 쟀으면 빈 글), repo 는 레포 칸에 이름을 적을 폴더(없으면 hook-log.sh 가 정한다)다."""
    try:
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hook-log.sh")
        if len(raw) > INPUT_HEAD + INPUT_TAIL:   # 환경 변수로 넘기므로 가운데를 뺀다
            raw = raw[:INPUT_HEAD] + raw[-INPUT_TAIL:]
        said = raw.replace("\0", "").encode("utf-8", "replace")   # 환경 변수에 못 넣는 글자를 뺀다
        subprocess.run(["bash", "-c", LOG_LINE, "hook-fail", script, hook, result, str(ms), detail, origin],
                       env={**os.environ, "HOOK_INPUT": said, "HOOK_MORE": "", **({"REPO_ROOT": repo} if repo else {})},
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=TIMEOUT)
    except Exception:
        pass


def top_folder(place):
    """place 가 든 git 레포의 맨 위 폴더. 레포가 아니거나 폴더가 없으면 지금 폴더로 다시 보고, 그것도 아니면 지금 폴더."""
    for folder in (place, "."):
        r = subprocess.run(["git", "-C", str(folder or "."), "rev-parse", "--show-toplevel"], stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=TIMEOUT)
        if r.returncode == 0:
            return os.fsdecode(r.stdout).rstrip("\n")
    return os.getcwd()


def gate(name, main, results):
    """게이트 스크립트의 main 을 돌리고 그 종료 코드로 끝낸다. 어떻게 끝나든 훅 기록에 한 줄을 남긴다.

    results 는 종료 코드 → 결과 낱말이고, 없는 코드는 error 다. 종료 코드만으로 못 가르면 main 이 받은 사전에 적는다:
    result(결과 낱말) · detail(상세. 정한 낱말만) · place(본 폴더. 없으면 지금 폴더). 예외와 Ctrl-C 는 error 로 적고 그대로 내보낸다.
    SIGTERM(시간 제한 등)으로 끊겨도 error 로 적고, 그 신호로 죽은 것으로 끝난다. SIGKILL 은 못 잡아 줄이 없다."""
    note, result, detail, start = {}, "error", "", time.monotonic()

    def leave(result, detail):
        ms = max(1, int((time.monotonic() - start) * 1000))
        try:
            session = os.environ.get("CLAUDE_CODE_SESSION_ID")
            log(name, result, detail, json.dumps({"session_id": session}) if session else "", "gate", ms, top_folder(note.get("place")))
        except Exception:   # 기록을 못 남겨도 게이트의 출력과 종료 코드는 그대로다
            pass

    def ended(signum, frame):
        signal.signal(signal.SIGTERM, signal.SIG_DFL)   # 줄을 남기는 동안 또 오면 바로 죽는다
        try:
            leave("error", "")
        finally:
            os.kill(os.getpid(), signal.SIGTERM)

    caught = False
    try:
        if signal.getsignal(signal.SIGTERM) == signal.SIG_DFL:   # 부르는 쪽이 무시하게 해 두었으면 그대로 둔다
            signal.signal(signal.SIGTERM, ended)
            caught = True
    except (ValueError, OSError):   # 처리기를 못 달아도 게이트는 돈다
        pass
    try:
        try:
            code = main(note)
        except SystemExit as e:
            code = e.code
        result, detail = note.get("result") or results.get(code, "error"), note.get("detail", "")
    finally:
        if caught:   # 여기부터는 아래의 한 줄만 남긴다
            signal.signal(signal.SIGTERM, signal.SIG_DFL)
        leave(result, detail)
    sys.exit(code)
