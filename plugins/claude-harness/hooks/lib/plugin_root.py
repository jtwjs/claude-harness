#!/usr/bin/env python3
"""SessionStart(모두) — [plugin-root] 막지 않는다. 플러그인 폴더의 경로 한 줄을 하네스 폴더의 plugin-root 에 적는다(하네스 레포 ADR-136).

배경 사고: 프로젝트 훅은 플러그인 폴더를 알 길이 없어(훅의 PATH 에 하네스 명령이 없다) 훅 기록에 한 줄도 남기지 못했다.
경계: 모든 레포에서 시작하는 모든 세션 / 프로젝트 훅을 고치거나 부르지는 않는다
판정: 파일의 글이 이 파일이 든 플러그인 폴더의 실제 경로 한 줄과 같으면 쓰지 않는다. 다르거나, 없거나, 보통 파일이 아니면(링크 포함) 바꿔 놓는다
예외(이유): 경로에 줄바꿈이 들었으면 적지 않는다(읽는 쪽이 한 줄로 읽어 다른 폴더를 가리킨다)
오탐 방지: 해당 없음. 명령이나 글을 판정하지 않는다
틀리는 방향: 덜 적는다 — 옛 경로가 남거나 파일이 없으면 프로젝트 훅이 기록을 남기지 않을 뿐이다. 반쯤 적힌 경로는 남기지 않는다(임시 파일에 쓴 뒤 바꿔 놓는다)
  - 판이 다른 세션이 같이 돌면 마지막에 시작한 세션의 폴더가 남는다
오류 처리: 어떤 경우에도 종료 0이고 출력이 없다. 실패하면 훅 기록에 plugin-root 의 error 한 줄을 남긴다(hook_fail.py). 상세는 오류 종류 이름뿐이고 경로는 적지 않는다
  - 바꿔 놓기 전에 시간 제한으로 죽으면 임시 파일(.plugin-root.*)이 남을 수 있다. 읽는 쪽은 그 파일을 보지 않는다

부르는 법(표준 입력은 훅 입력 JSON): plugin_root.py. 자리는 paths.py 의 plugin_root_file() 이 정한다.
"""
import os
import stat
import sys
import tempfile

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다


def same(path, text):
    """그 자리에 같은 글의 보통 파일이 이미 있나."""
    try:
        if not stat.S_ISREG(os.lstat(path).st_mode):   # 파이프는 열면 멈춘다
            return False
        with open(path, "rb") as f:
            return f.read(len(text) + 1) == text
    except OSError:
        return False


def main():
    import paths
    here = os.path.realpath(__file__)
    text = os.fsencode(os.path.dirname(os.path.dirname(os.path.dirname(here))))
    if b"\n" in text:
        raise ValueError("경로에 줄바꿈이 있다")
    text += b"\n"
    path = paths.plugin_root_file()
    if same(path, text):
        return
    folder = os.path.dirname(path)
    os.makedirs(folder, mode=0o700, exist_ok=True)
    fd, made = tempfile.mkstemp(prefix=".plugin-root.", dir=folder)   # 0600 으로 만든다
    try:
        with open(fd, "wb") as f:
            f.write(text)
        os.replace(made, path)
    except BaseException:
        os.unlink(made)
        raise


if __name__ == "__main__":
    raw = ""
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
        main()
    except Exception as e:  # 훅은 세션을 막지 않는다
        try:
            import hook_fail
            hook_fail.record("plugin-root", type(e).__name__, raw)
        except Exception:
            pass
    sys.exit(0)
