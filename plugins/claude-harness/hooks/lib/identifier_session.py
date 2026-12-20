"""세션 시작 때 pre-push 식별자 검사를 이 Claude 세션의 환경에만 넣는다(ADR-079). identifier-session.sh 가 부른다.

입력: 표준 입력 훅 JSON {"session_id": ...} · 환경 CLAUDE_ENV_FILE · CLAUDE_PRIVATE_WORDS · HOME.
argv[1] 이 --state 이면 명령 검사(identifier-check.sh)가 부른 것이다: 이 세션의 표시가 있으면 「on」, 없거나 모르면 「off」를 쓴다.
출력: stdout 한 줄 「<결과> [까닭]」(껍데기가 훅 기록에만 쓴다) · 종료 0.
  결과: injected · nolist(목록 없음) · nogit(git 이 설정 훅을 모름) · error.
사용자의 git 설정 · 레포 설정 · 훅 파일은 고치지 않는다. 표준 라이브러리만 쓴다.
"""
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time

import paths

HOOK_NAME = "claude-harness-identifiers"
EVENT_ON = "hook.pre-push.enabled"  # 이벤트 전체의 켜짐. 레포 설정이 이것을 끄면 훅마다의 켜짐과 상관없이 안 돈다
MARK_DIR = (".claude", "harness-push-check")
MARK_DAYS = 30
SESSION_ID = re.compile(r"[A-Za-z0-9_-]+")
GIT_TIMEOUT = 3  # 초. 두 번 불러도 hooks.json 의 10초 안에 끝난다
# 세션 환경에 있으면 임시 레포 대신 사용자 레포를 가리키는 변수
REPO_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_NAMESPACE")
GONE = (
    "🚫 [identifier-pre-push] 차단됨: 세션을 열 때 있던 검사 훅 파일이 없어졌다. 식별자가 걸려서 막은 것이 아니다",
    "사람에게 세션을 다시 열어 달라고 한다. push 말고 다른 명령은 그대로 된다",
)


class SessionError(Exception):
    """넣지 못한 까닭. 글이 훅 기록에 남으므로 경로나 낱말을 담지 않는다."""


def mark_path(home, session_id):
    """이 세션의 표시 파일 경로. 번호가 없거나 이상하면 None. 표시를 쓰는 쪽과 읽는 쪽이 이 함수 하나를 쓴다."""
    if not home or not isinstance(session_id, str) or not SESSION_ID.fullmatch(session_id):
        return None
    return os.path.join(home, *MARK_DIR, session_id)


def clean_marks(home, own):
    """자기 세션의 옛 표시와 오래된 표시를 지운다. 자기 것을 못 지우면 예외(옛 표시를 믿게 두지 않는다)."""
    try:
        os.unlink(own)
    except FileNotFoundError:
        pass
    folder = os.path.join(home, *MARK_DIR)
    try:
        names = os.listdir(folder)
    except OSError:
        return
    limit = time.time() - MARK_DAYS * 86400
    for name in names:
        p = os.path.join(folder, name)
        try:
            if SESSION_ID.fullmatch(name) and os.lstat(p).st_mtime < limit:
                os.unlink(p)
        except OSError:
            pass


def find_list():
    """목록 파일 절대 경로. 없으면 None. 자리를 정하는 법은 identifier-check.sh 와 같다."""
    p = os.environ.get("CLAUDE_PRIVATE_WORDS") or paths.private_list()
    return os.path.abspath(p) if p and os.path.exists(p) else None


def hook_command(hook, words, home):
    """git 이 sh 로 돌리는 글. 뒤에 git 이 원격 이름과 URL 을 붙이므로 exec 줄이 맨 끝이어야 한다."""
    gone = " ".join(shlex.quote(line) for line in GONE)
    return (
        f"if [ ! -f {shlex.quote(hook)} ]; then printf '%s\\n' {gone} >&2; exit 1; fi; "
        f"exec bash {shlex.quote(hook)} --list {shlex.quote(words)} --home {shlex.quote(home)}"
    )


# ── 셸 조각 ──
# 사용자의 모든 Bash 명령 앞에서 돈다: 한 줄 · 셸 내장만 · 출력 없음 · bash 3.2 와 zsh 에서 같은 뜻 · set -eu 여도 안전.
# __chi_n 설정 개수 · __chi_i 번호 · __chi_l 우리 이름의 마지막 명령 · __chi_e pre-push 이벤트가 있나 · __chi_o 마지막 켜짐 값 · __chi_p 이벤트 전체의 마지막 켜짐 값

# 개수가 다섯 자리를 넘으면 훑지 않는다(모든 명령이 멈춘 듯 느려진다). 그때는 뒤에 붙이기만 한다
SCAN = (
    '__chi_n="${GIT_CONFIG_COUNT:-}"; case "$__chi_n" in ""|*[!0-9]*) __chi_n=0;; esac; '
    'while case "$__chi_n" in 0?*) true;; *) false;; esac; do __chi_n="${__chi_n#0}"; done; '
    '__chi_i=0; __chi_k=; __chi_v=; __chi_l=; __chi_e=; __chi_o=; __chi_p=; '
    'if [ "${#__chi_n}" -le 4 ]; then while [ "$__chi_i" -lt "$__chi_n" ]; do '
    'eval "__chi_k=\\"\\${GIT_CONFIG_KEY_${__chi_i}:-}\\"; __chi_v=\\"\\${GIT_CONFIG_VALUE_${__chi_i}:-}\\""; '
    'case "$__chi_k" in '
    f'hook.{HOOK_NAME}.command) __chi_l="$__chi_v";; '
    f'hook.{HOOK_NAME}.event) if [ "$__chi_v" = pre-push ]; then __chi_e=1; fi;; '
    f'hook.{HOOK_NAME}.enabled) __chi_o="$__chi_v";; '
    f'{EVENT_ON}) __chi_p="$__chi_v";; '
    'esac; __chi_i=$((__chi_i+1)); done; fi; '
)
CLEAN = "unset __chi_c __chi_n __chi_i __chi_k __chi_v __chi_l __chi_e __chi_o __chi_p"


def _append(key, value):
    """설정 하나를 맨 뒤 번호에 붙이는 글. value 는 셸에서 큰따옴표 안에 들어갈 글이다."""
    return (
        f'eval "export GIT_CONFIG_KEY_$__chi_n={key} GIT_CONFIG_VALUE_$__chi_n=\\"{value}\\""; '
        '__chi_n=$((__chi_n+1)); export GIT_CONFIG_COUNT="$__chi_n"; '
    )


def _marker(state):
    return f": {HOOK_NAME} {state}; "  # 「:」은 아무 일도 안 한다. 환경 파일에서 우리 줄을 찾는 머리다


def snippet_on(command):
    # 같은 이름의 명령과 켜짐은 git 이 마지막 값을 쓴다 — 마지막 값이 우리 것이 아닐 때만 뒤에 붙인다
    return (
        _marker("on") + f"__chi_c={shlex.quote(command)}; " + SCAN
        + 'if [ "$__chi_l" != "$__chi_c" ]; then ' + _append(f"hook.{HOOK_NAME}.command", "\\$__chi_c") + "fi; "
        + 'if [ -z "$__chi_e" ]; then ' + _append(f"hook.{HOOK_NAME}.event", "pre-push") + "fi; "
        + 'if [ "$__chi_o" != true ]; then ' + _append(f"hook.{HOOK_NAME}.enabled", "true") + "fi; "
        + 'if [ "$__chi_p" != true ]; then ' + _append(EVENT_ON, "true") + "fi; "
        + CLEAN
    )


def snippet_off():
    return (
        _marker("off") + SCAN
        + 'if [ -n "$__chi_l" ] && [ "$__chi_o" != false ]; then ' + _append(f"hook.{HOOK_NAME}.enabled", "false") + "fi; "
        + CLEAN
    )


def last_line(env_file):
    """환경 파일에 우리가 마지막으로 넣은 줄. 없으면 None."""
    try:
        with open(env_file, encoding="utf-8", errors="surrogateescape") as f:
            ours = [x for x in f.read().split("\n") if x.startswith(f": {HOOK_NAME} ")]
    except FileNotFoundError:
        return None
    return ours[-1] if ours else None


def add_line(env_file, line):
    """뒤에 더하기만 한다 — 다른 훅이 같은 파일에 쓴 것을 건드리지 않는다."""
    with open(env_file, "ab+") as f:
        head = b""
        if f.seek(0, os.SEEK_END):
            f.seek(-1, os.SEEK_END)
            head = b"" if f.read(1) == b"\n" else b"\n"
        f.write(head + (line + "\n").encode("utf-8", "surrogateescape"))


def inherited_on():
    """이 세션을 띄운 환경에 우리 훅이 켜진 채 들어 있나(Claude 세션이 띄운 터미널에서 연 세션)."""
    count = os.environ.get("GIT_CONFIG_COUNT") or ""
    command = enabled = None
    for i in range(int(count) if re.fullmatch(r"[0-9]{1,4}", count) else 0):
        key, value = os.environ.get(f"GIT_CONFIG_KEY_{i}"), os.environ.get(f"GIT_CONFIG_VALUE_{i}")
        if key == f"hook.{HOOK_NAME}.command":
            command = value
        elif key == f"hook.{HOOK_NAME}.enabled":
            enabled = value
    return bool(command) and enabled != "false"


def turn_off(env_file):
    """전에 넣은 것이나 물려받은 것이 켜진 채면 끈다. 안 그러면 목록을 지운 뒤 다시 열어도 push 가 계속 막힌다."""
    if not env_file:
        return
    last = last_line(env_file)
    if last.startswith(_marker("on")) if last else inherited_on():
        add_line(env_file, snippet_off())


def git_lists_hook(snippet):
    """임시 레포에서 조각을 실제로 돌려 git 이 우리 훅을 켜진 채 잡나 본다. 꺼진 훅은 이름 앞에 다른 글자가 붙는다."""
    env = {k: v for k, v in os.environ.items() if k not in REPO_ENV}

    def run(args, cwd):
        return subprocess.run(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=GIT_TIMEOUT)

    with tempfile.TemporaryDirectory(prefix="claude-harness-push-") as tmp:
        if run(["git", "init", "-q", "--template=", "."], tmp).returncode != 0:
            raise SessionError("gitinit")
        p = run(["bash", "-c", snippet + "\nexec git hook list pre-push"], tmp)
    return p.returncode == 0 and HOOK_NAME in p.stdout.decode("utf-8", errors="replace").split("\n")


def main():
    raw = sys.stdin.read()
    data = json.loads(raw) if raw.strip() else {}
    home = os.environ.get("HOME") or ""
    env_file = os.environ.get("CLAUDE_ENV_FILE") or ""
    mark = mark_path(home, data.get("session_id"))
    if mark:
        clean_marks(home, mark)
    try:
        words = find_list()
    except paths.ContractUnreadable:
        turn_off(env_file)
        raise SessionError("contract") from None
    if not words:
        turn_off(env_file)
        return "nolist"
    if not mark:
        raise SessionError("session_id")
    if not env_file:
        raise SessionError("noenvfile")
    hook = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "identifier-pre-push.sh")
    if not os.path.isfile(hook):
        raise SessionError("nohook")
    command = hook_command(hook, words, home)
    if "\n" in command:  # 조각은 한 줄이어야 한다
        raise SessionError("newline")
    line = snippet_on(command)
    if not git_lists_hook(line):
        return "nogit"
    if last_line(env_file) != line:
        add_line(env_file, line)
    os.makedirs(os.path.dirname(mark), exist_ok=True)
    with open(mark, "w", encoding="utf-8"):
        pass
    return "injected"


def state():
    raw = sys.stdin.read()
    mark = mark_path(os.environ.get("HOME") or "", json.loads(raw).get("session_id"))
    return "on" if mark and os.path.isfile(mark) else "off"


if __name__ == "__main__":
    if sys.argv[1:] == ["--state"]:
        try:
            print(state())
        except Exception:  # 모르면 엄하게 보는 쪽
            print("off")
        sys.exit(0)
    try:
        print(main())
    except SessionError as e:
        print(f"error {e}")
    except Exception as e:  # 세션을 막지 않는다. 표시가 없으니 명령 검사가 엄하게 본다
        print(f"error {type(e).__name__}")
