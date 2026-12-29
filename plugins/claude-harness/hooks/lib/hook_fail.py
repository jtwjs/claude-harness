"""파이썬을 바로 부르는 기록 훅이 훅 기록에 한 줄을 남긴다. rule_log.py · review_status.py 가 쓴다.

record 는 실패한 자리에서만 부르고 결과가 늘 error 다. log 는 다른 결과 낱말도 남긴다(관측 줄을 쓴 뒤의 pass 한 줄, ADR-136).

기록이 0건일 때 일이 없던 것인지 훅이 고장 난 것인지 가르려는 것이다. 줄의 꼴과 자리는 hook-log.sh 가 정한다.
오류 글 · 명령 · 경로는 적지 않는다(비밀값이 섞일 수 있다). 상세 칸에는 오류 종류 이름이나 수만 간다.
오류 처리: 못 남기면 조용히 끝난다. 부르는 훅의 출력과 종료 코드를 바꾸지 않는다.
"""
import os
import subprocess

TIMEOUT = 3        # bash 한 번의 상한(초)
INPUT_HEAD = 4000  # hook-log.sh 가 세션 칸을 찾는 앞부분의 길이
INPUT_TAIL = 1000  # hook-log.sh 가 부른 번호를 찾는 끝부분의 길이
LOG_LINE = '. "$1" && hook_log "$2" "$3" "$4" "$5" "$6"'


def record(hook, kind, raw=""):
    """실패 한 줄. kind 는 오류 종류 이름이다."""
    log(hook, "error", kind, raw)


def log(hook, result, detail, raw="", origin="harness", ms=""):
    """한 줄을 남긴다. raw 는 훅 입력 원문이고, 세션 칸과 부른 번호 칸을 뽑는 데만 쓴다.
    origin 은 출처(harness · gate), ms 는 걸린 시간(밀리초, 못 쟀으면 빈 글)이다."""
    try:
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hook-log.sh")
        if len(raw) > INPUT_HEAD + INPUT_TAIL:   # 환경 변수로 넘기므로 가운데를 뺀다
            raw = raw[:INPUT_HEAD] + raw[-INPUT_TAIL:]
        said = raw.replace("\0", "").encode("utf-8", "replace")   # 환경 변수에 못 넣는 글자를 뺀다
        subprocess.run(["bash", "-c", LOG_LINE, "hook-fail", script, hook, result, str(ms), detail, origin],
                       env={**os.environ, "HOOK_INPUT": said, "HOOK_MORE": ""},
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=TIMEOUT)
    except Exception:
        pass
