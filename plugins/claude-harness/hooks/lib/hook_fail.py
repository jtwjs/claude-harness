"""파이썬을 바로 부르는 기록 훅의 실패를 훅 기록에 한 줄 남긴다. rule_log.py · review_status.py 가 실패한 자리에서만 불러온다.

기록이 0건일 때 일이 없던 것인지 훅이 고장 난 것인지 가르려는 것이다. 줄의 꼴과 자리는 hook-log.sh 가 정한다.
오류 글 · 명령 · 경로는 적지 않는다(비밀값이 섞일 수 있다). 상세 칸에는 오류 종류 이름만 간다.
오류 처리: 못 남기면 조용히 끝난다. 부르는 훅의 출력과 종료 코드를 바꾸지 않는다.
"""
import os
import subprocess

TIMEOUT = 3        # bash 한 번의 상한(초)
INPUT_HEAD = 4000  # hook-log.sh 가 세션 칸을 찾는 앞부분의 길이
LOG_ERROR = '. "$1" && hook_log "$2" error "" "$3"'


def record(hook, kind, raw=""):
    """kind 는 오류 종류 이름, raw 는 훅 입력 원문이다. raw 는 세션 칸을 뽑는 데만 쓴다."""
    try:
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hook-log.sh")
        head = raw[:INPUT_HEAD].replace("\0", "").encode("utf-8", "replace")   # 환경 변수에 못 넣는 글자를 뺀다
        subprocess.run(["bash", "-c", LOG_ERROR, "hook-fail", script, hook, kind], env={**os.environ, "HOOK_INPUT": head},
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=TIMEOUT)
    except Exception:
        pass
