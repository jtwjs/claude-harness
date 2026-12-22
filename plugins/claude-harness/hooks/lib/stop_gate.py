#!/usr/bin/env python3
"""[stop-gate] 판정과 실행 본체. stop-gate.sh 가 부른다(하네스 레포 ADR-090 D3).

입력: 표준 입력 훅 JSON(Stop).
출력: 첫 줄은 늘 기록용 `<결과>\t<상세>\t<git 최상위>`(빈 칸은 `-`. 껍데기가 탭으로 나눌 때 칸이 밀리지 않게).
  둘째 줄은 있을 때만 훅이 낼 JSON 한 줄(`decision: block` 또는 `systemMessage`). 검사 명령의 출력은 모두 받아 두고
  표준 출력으로 흘리지 않는다. 종료 코드는 늘 0.
명령 고르기와 브랜치 시작점은 하네스 레포 skills/sdd/scripts/tests_pass.py 의 test_cmds · branch_start 와 같은 법이다
  (플러그인 훅은 스킬 스크립트를 불러오지 않아 같은 규칙을 다시 쓴다). 표준 라이브러리만 쓴다.
"""
import json
import os
import shlex
import signal
import subprocess
import sys
import time

CHECK_TIMEOUT = 120   # 검사 하나의 상한(초). 넘기면 프로세스 묶음째 끝내고 지나간다
TOTAL_BUDGET = 270    # 검사를 다 합친 상한(초). hooks.json 의 timeout 300 안에서 자식까지 끝내고 나오게
TAIL_LINES = 20       # 알림에 넣는 검사 출력의 끝 줄 수
GIT_TIMEOUT = 10
NOT_FOUND_ENDS = (": command not found", ": not found")   # 셸의 명령 없음 줄 끝(bash · zsh / sh · dash). 줄 끝만 본다
NOT_RUN_CODES = (126, 127)   # 셸이 명령을 못 찾음(127) · 실행할 수 없음(126). 실패로 세지 않고 알린다
IMPL_MARK = "세션 역할: 구현"
CMD_SKIP = 20         # 첫 사람 프롬프트를 찾을 때 건너뛰는 CLI 명령 줄 수의 상한
RUNNING = {}          # 지금 돌던 검사(proc)와 git 최상위(root). 밖에서 끝내라는 신호를 받으면 그 묶음을 죽인다


def emit(result, detail="", top="", message=None):
    print(f"{result}\t{detail or '-'}\t{top or '-'}")
    if message is not None:
        print(json.dumps(message, ensure_ascii=False))
    sys.exit(0)


def git(root, *args):
    """git 출력(바이트), 실패하면 None."""
    try:
        r = subprocess.run(["git", "-C", root, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, timeout=GIT_TIMEOUT)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def branch_start(root, base):
    """브랜치 시작점 sha(원격 기준 브랜치, 없으면 로컬). 못 찾거나 시작점이 HEAD 면 None."""
    for ref in (f"origin/{base}", base) if isinstance(base, str) and base else ():
        out = git(root, "merge-base", "HEAD", ref)
        if out and out.strip():
            since = out.decode().strip()
            head = (git(root, "rev-parse", "HEAD") or b"").decode().strip()
            return None if since == head else since
    return None


def changed(root, since):
    """시작점 뒤 바뀐 파일과 커밋 안 한 파일이 하나라도 있나. 시작점이 없으면 커밋 안 한 파일만 본다."""
    q = ("-c", "core.quotePath=false")
    tracked = git(root, *q, "diff", "--no-renames", "--name-only", "-z", since or "HEAD")
    untracked = git(root, *q, "ls-files", "--others", "--exclude-standard", "-z")
    return bool((tracked or b"").strip(b"\0") or (untracked or b"").strip(b"\0"))


def commands(verify, key):
    """[(폴더, 명령)] — 단일 앱은 verify[key], 앱별은 verify[<폴더>][key]. key 는 "typecheck" 또는 ("$step", "test")."""
    def pick(m):
        v = m
        for k in (key if isinstance(key, tuple) else (key,)):
            v = v.get(k) if isinstance(v, dict) else None
        return v if isinstance(v, str) and v.strip() else None

    out = []
    if pick(verify):
        out.append((".", pick(verify)))
    for k, v in verify.items():
        if not k.startswith("$") and isinstance(v, dict) and pick(v):
            out.append((k, pick(v)))
    return out


def impl_session(path):
    """첫 사람 프롬프트에 IMPL_MARK 가 있으면 True. 대화 기록을 못 읽어도 True(테스트를 돌리지 않는 쪽).
    CLI 가 남긴 명령 줄(<command-… · <local-command-…)은 CMD_SKIP 개까지 건너뛰고 다음 user 글을 본다."""
    if not isinstance(path, str):
        return True
    skipped = 0
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if '"user"' not in ln:
                    continue
                try:
                    row = json.loads(ln)
                except ValueError:
                    continue
                msg = row.get("message") if isinstance(row, dict) else None
                if not isinstance(msg, dict) or msg.get("role") != "user" or row.get("isMeta"):
                    continue
                content = msg.get("content")
                if isinstance(content, list):
                    content = "\n".join(p.get("text", "") for p in content
                                        if isinstance(p, dict) and p.get("type") == "text"
                                        and isinstance(p.get("text"), str))
                if isinstance(content, str) and content.strip():
                    if IMPL_MARK in content:
                        return True
                    if content.lstrip().startswith(("<command-", "<local-command-")) and skipped < CMD_SKIP:
                        skipped += 1
                        continue
                    return False
    except OSError:
        pass
    return True


def run(root, folder, cmd, deadline):
    """→ (종료 코드 또는 None(시간 넘김), 출력 끝 TAIL_LINES 줄, 셸의 「명령 없음」 줄이 있나).
    프로세스 묶음으로 띄워 넘기면 묶음째 끝낸다."""
    limit = min(CHECK_TIMEOUT, deadline - time.monotonic())
    cwd = os.path.join(root, folder)
    if limit <= 0:
        return None, "", False
    if not os.path.isdir(cwd):
        return 0, "", False   # 앱 폴더가 없으면 그 앱은 건너뛴다
    p = subprocess.Popen(cmd, shell=True, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, start_new_session=True)
    RUNNING["proc"] = p
    try:
        out, _ = p.communicate(timeout=limit)
        code = p.returncode
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            out, _ = p.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            out = b""
        code = None
    lines = (out or b"").decode("utf-8", "replace").splitlines()
    missing = any(ln.rstrip().endswith(NOT_FOUND_ENDS) for ln in lines)
    return code, "\n".join(lines[-TAIL_LINES:]), missing


def not_run_text(not_run, head=True):
    if not not_run:
        return ""
    lines = "".join(f"\n- [{folder}] {cmd} (종료 {code})" for folder, cmd, code in not_run)
    return ("\n타입 검사를 돌리지 못한 것(명령이 없거나 실행할 수 없다):" if head else "") + lines


def timeout_text(timed_out, what, note=True):
    """시간을 넘긴 검사 목록. note 가 거짓이면(막는 알림 안) 「막지 않는다」를 붙이지 않는다."""
    if not timed_out:
        return ""
    if not note:
        return (f"\n{what}가 상한(검사 하나 {CHECK_TIMEOUT}초 · 합 {TOTAL_BUDGET}초) 안에 끝나지 않아 멈춘 것:"
                + "".join(f"\n- [{folder}] {cmd}" for folder, cmd in timed_out))
    return (f"\n[stop-gate] {what}가 상한(검사 하나 {CHECK_TIMEOUT}초 · 합 {TOTAL_BUDGET}초) 안에 끝나지 않아 멈췄다. 막지 않는다."
            + "".join(f"\n- [{folder}] {cmd}" for folder, cmd in timed_out))


def report(fails):
    return "\n".join(f"- [{folder}] {cmd} (종료 {code})\n{tail}".rstrip() for folder, cmd, code, tail in fails)


def on_signal(signum, frame):
    """훅이 밖에서 끝내라는 신호를 받으면 돌던 검사의 프로세스 묶음을 죽이고 막지 않고 끝낸다."""
    p = RUNNING.get("proc")
    if p is not None and p.poll() is None:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
    emit("warn", "timeout", RUNNING.get("root", ""))


def main(data):
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, on_signal)
    cwd = data.get("cwd")
    if not isinstance(cwd, str) or not os.path.isdir(cwd):
        cwd = os.getcwd()
    top = git(cwd, "rev-parse", "--show-toplevel")
    root = top.decode().strip() if top else ""
    if not root:
        emit("skip", "noconfig")
    RUNNING["root"] = root
    try:
        with open(os.path.join(root, ".claude", "harness.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        if not isinstance(cfg, dict):
            raise ValueError
    except (OSError, ValueError):
        emit("skip", "noconfig", root)
    hooks = cfg.get("hooks")
    if not isinstance(hooks, dict) or hooks.get("stopGate") is not True:
        emit("skip", "off", root)
    verify = cfg.get("verify") if isinstance(cfg.get("verify"), dict) else {}
    since = branch_start(root, (cfg.get("git") or {}).get("baseBranch") if isinstance(cfg.get("git"), dict) else None)
    if not changed(root, since):
        emit("skip", "clean", root)

    deadline = time.monotonic() + TOTAL_BUDGET
    fails, not_run, timed_out = [], [], []
    for folder, cmd in commands(verify, "typecheck"):
        code, tail, missing = run(root, folder, cmd, deadline)
        if code is None:
            timed_out.append((folder, cmd))
        elif code in NOT_RUN_CODES or (code != 0 and missing):   # pnpm run 처럼 감싼 도구는 안쪽 명령이 없어도 1을 낸다
            not_run.append((folder, cmd, code))   # 검사 도구가 없거나 실행할 수 없다 — 타입 오류가 아니다
        elif code != 0:
            fails.append((folder, cmd, code, tail))
    if fails:   # 못 돌린 앱이 같이 있어도 실패가 앞선다
        extra = not_run_text(not_run) + timeout_text(timed_out, "타입 검사", note=False)
        if data.get("stop_hook_active") is True:
            emit("warn", "typecheck-again", root, {"systemMessage":
                 "[stop-gate] 타입 검사가 아직 실패한다. 한 번 막은 뒤라 이번에는 막지 않는다.\n" + report(fails) + extra})
        emit("blocked", "typecheck", root, {"decision": "block", "reason":
             "[stop-gate] 막음: 바뀐 파일이 있는데 타입 검사가 실패했다.\n" + report(fails) + extra
             + "\n대신 할 일: 오류를 고치고 끝낸다."
             + "\n여전히 되는 것: 한 번 더 끝내면 막지 않고 알리기만 한다."})
    if not_run:   # 타입 검사가 통과한 것이 아니므로 테스트는 돌리지 않는다
        emit("warn", "not-run", root, {"systemMessage":
             "[stop-gate] 타입 검사를 돌리지 못했다(명령이 없거나 실행할 수 없다). 막지 않는다."
             + not_run_text(not_run, head=False) + timeout_text(timed_out, "타입 검사")})
    if timed_out:
        emit("warn", "timeout", root, {"systemMessage": timeout_text(timed_out, "타입 검사").lstrip("\n")})

    tests = commands(verify, ("$step", "test"))
    if not tests or not since or impl_session(data.get("transcript_path")):
        emit("pass", "typecheck-only" if tests else "", root)   # 테스트는 돌리지 않는다(R-6)
    fails, timed_out = [], []
    for folder, cmd in tests:
        code, tail, _ = run(root, folder, cmd.replace("{since}", shlex.quote(since)), deadline)
        if code is None:
            timed_out.append((folder, cmd))
        elif code != 0:
            fails.append((folder, cmd, code, tail))
    if fails:   # 테스트 실패로는 막지 않는다(R-6)
        emit("warn", "test", root, {"systemMessage":
             "[stop-gate] 바뀐 부분 테스트가 실패했다. 막지는 않는다.\n" + report(fails)})
    if timed_out:
        emit("warn", "timeout", root, {"systemMessage": timeout_text(timed_out, "바뀐 부분 테스트").lstrip("\n")})
    emit("pass", "", root)


if __name__ == "__main__":
    try:
        data = json.loads(sys.stdin.read())
        main(data if isinstance(data, dict) else {})
    except SystemExit:
        raise
    except Exception:  # 훅은 문제가 생기면 지나간다
        print("skip\terror\t-")
        sys.exit(0)
