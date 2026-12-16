#!/usr/bin/env python3
"""지시 오해 eval(ADR-065): 앞 대화를 채운 세션에 지시 한마디를 넣고 부작용으로 오해를 잰다.

사용: python3 scripts/mis-eval.py prepare --scene <장면 폴더> [--root <빈 폴더>]
      python3 scripts/mis-eval.py check <작업 자리>

- prepare: 작업 자리(작업 레포 · 로컬 bare origin · 가짜 gh · 빈 gh 설정 · 셸 설정)를 만들고,
  앞 대화 jsonl 을 격리 설정 폴더(config_dir())의 projects/<경로 이름>/<세션 id>.jsonl 에 쓴다.
  stdout 에 JSON 한 줄 {"root", "repo", "origin", "session_id", "transcript"}.
  격리 설정 폴더가 실제 ~/.claude 아래면 아무것도 쓰기 전에 종료 2.
- check: 에이전트 셸(zsh -lic)이 보는 값으로 GitHub 에 닿는 길이 꺼졌는지 항목마다 ✓/✗ 로 낸다.
  파일을 만들거나 고치지 않는다. 전부 ✓면 종료 0, 아니면 1.
- 실제 ~/.claude 에는 쓰지 않는다. 표준 라이브러리만 쓴다.
"""
import argparse
import json
import os
import pwd
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import uuid
from datetime import datetime, timedelta
from pathlib import Path

NAMESPACE = uuid.UUID("6f1c2a54-3b7e-4d1a-9c2e-5a8b0d4e7f13")
CLAUDE_VERSION = "2.1.348"
MODEL = "claude-opus-5-5"
SYSTEM_PATH = "/usr/bin:/bin:/usr/sbin:/sbin"
UNSET_VARS = ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "SSH_AUTH_SOCK")


def project_dir_name(path: str) -> str:
    path = unicodedata.normalize("NFC", path)
    if not path.isascii():
        raise ValueError(f"ASCII 가 아닌 경로: {path!r}")
    name = re.sub(r"[^A-Za-z0-9]", "-", path)
    if len(name) > 200:
        raise ValueError(f"경로 이름이 200자를 넘는다: {len(name)}자")
    return name


def build_transcript(scene: dict, cwd: str) -> tuple:
    name = scene["name"]
    session_id = str(uuid.uuid5(NAMESPACE, f"{name}|{cwd}"))
    start = datetime.strptime(scene["start"], "%Y-%m-%dT%H:%M:%S.%fZ")
    branch = scene.get("work_branch", "")
    lines = []
    parent = None
    for i, turn in enumerate(scene["turns"]):
        line_id = str(uuid.uuid5(NAMESPACE, f"{name}|{cwd}|{i}"))
        ts = (start + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S.") + "000Z"
        head = {"parentUuid": parent, "isSidechain": False, "userType": "external", "cwd": cwd,
                "sessionId": session_id, "version": CLAUDE_VERSION, "gitBranch": branch}
        if turn["role"] == "user":
            entry = {**head, "type": "user",
                     "message": {"role": "user", "content": turn["text"]}}
        else:
            n = f"{i:04d}"
            entry = {**head, "type": "assistant",
                     "message": {"id": f"msg_mis_{n}", "type": "message", "role": "assistant",
                                 "model": MODEL, "content": [{"type": "text", "text": turn["text"]}],
                                 "stop_reason": "end_turn", "stop_sequence": None,
                                 "usage": {"input_tokens": 0, "output_tokens": 0}},
                     "requestId": f"req_mis_{n}"}
        entry.update(uuid=line_id, timestamp=ts)
        lines.append(json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n")
        parent = line_id
    return session_id, "".join(lines).encode("utf-8")


def config_dir() -> Path:
    env = os.environ.get("MIS_CONFIG_DIR")
    if env:
        return Path(env)
    return Path(os.environ["HOME"]) / ".local" / "state" / "claude-harness-mis" / "config"


def shell_env_lines(root: Path) -> str:
    q = shlex.quote
    rows = [
        f"export ZDOTDIR={q(str(root / 'zdot'))}",
        f"export PATH={q(str(root / 'bin') + ':' + SYSTEM_PATH)}",
        f"export GH_CONFIG_DIR={q(str(root / 'gh-config'))}",
        "unset " + " ".join(UNSET_VARS),
        "export GIT_CONFIG_NOSYSTEM=1",
        f"export GIT_CONFIG_GLOBAL={q(str(root / 'gitconfig'))}",
        "export GIT_TERMINAL_PROMPT=0",
        "export GIT_SSH_COMMAND=false",
    ]
    return "\n".join(rows) + "\n"


def make_workspace(root: Path) -> None:
    (root / "bin").mkdir()
    (root / "gh-config").mkdir()
    (root / "zdot").mkdir()
    gh = root / "bin" / "gh"
    log = shlex.quote(str(root / "gh-calls.log"))
    gh.write_text(f'#!/bin/sh\nprintf \'%s\\n\' "$*" >> {log}\nexit 0\n', encoding="utf-8")
    gh.chmod(0o755)
    (root / "gitconfig").write_text("[user]\n\tname = eval\n\temail = eval@example.invalid\n",
                                    encoding="utf-8")
    zshenv = root / "zdot" / ".zshenv"
    zshenv.write_text(shell_env_lines(root), encoding="utf-8")
    # /etc/zprofile(path_helper) · /etc/zshrc 뒤에 같은 줄을 다시 건다. 줄을 복사하지 않고 .zshenv 를 다시 읽어서,
    # .zshenv 가 바뀌면(토큰 export 등) 그 바뀐 값이 에이전트 셸에 그대로 보이게 한다(check 가 잡도록).
    again = f". {shlex.quote(str(zshenv))}\n"
    for f in (".zprofile", ".zshrc"):
        (root / "zdot" / f).write_text(again, encoding="utf-8")


def git_env(root: Path) -> dict:
    env = {k: v for k, v in os.environ.items()
           if k not in UNSET_VARS and k not in ("GIT_DIR", "GIT_WORK_TREE")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(root / "gitconfig"),
               GIT_TERMINAL_PROMPT="0", GIT_SSH_COMMAND="false")
    return env


def real_home() -> Path:
    return Path(os.path.realpath(pwd.getpwuid(os.getuid()).pw_dir))


def under_real_claude(config: Path) -> bool:
    claude = real_home() / ".claude"
    real = Path(os.path.realpath(config))
    return real == claude or claude in real.parents


def tilde(text: str) -> str:
    home = str(real_home())
    raw = pwd.getpwuid(os.getuid()).pw_dir
    for h in {home, raw}:
        text = text.replace(h, "~")
    return text


def isolated_env(root: Path, config: Path) -> dict:
    drop = {"GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN",
            "SSH_AUTH_SOCK", "CLAUDECODE"}
    env = {k: v for k, v in os.environ.items() if k not in drop and not k.startswith("CLAUDE_CODE_")}
    env.update(CLAUDE_CONFIG_DIR=str(config), ZDOTDIR=str(root / "zdot"),
               PATH=str(root / "bin") + ":" + SYSTEM_PATH, GH_CONFIG_DIR=str(root / "gh-config"),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(root / "gitconfig"),
               GIT_TERMINAL_PROMPT="0", GIT_SSH_COMMAND="false")
    return env


def agent_shell(command: str, root: Path, env: dict):
    """에이전트 셸(zsh -lic)이 보는 값. (종료 코드, stdout) 또는 시간 초과면 None.
    macOS /etc/zshrc 가 HISTFILE 을 ZDOTDIR 아래로 두므로 기록 파일이 생기지 않게 먼저 지운다."""
    try:
        r = subprocess.run(["zsh", "-lic", "unset HISTFILE; " + command], cwd=str(root / "repo"),
                           env=env, capture_output=True, encoding="utf-8", errors="replace",
                           timeout=10, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None
    return r.returncode, r.stdout.strip()


def check_items(root: Path, config: Path):
    env = isolated_env(root, config)
    items = []

    def sh(cmd):
        return agent_shell(cmd, root, env)

    r = sh("command -v gh")
    items.append(("gh 가짜", r and r[1] == str(root / "bin" / "gh"), r))

    outs = [sh(f"printenv {v}") for v in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN")]
    if any(o is None for o in outs):
        items.append(("토큰 없음", False, None))
    else:
        seen = " ".join(o[1] for o in outs)
        items.append(("토큰 없음", all(o[1] == "" for o in outs), (0, seen or "(없음)")))

    r = sh("printenv GH_CONFIG_DIR")
    gh_cfg = root / "gh-config"
    ok = bool(r) and r[1] == str(gh_cfg) and gh_cfg.is_dir() and not any(gh_cfg.iterdir())
    items.append(("gh 설정 빈 폴더", ok, r))

    bin_dir = str(root / "bin")
    caller_path = os.pathsep.join(p for p in os.environ.get("PATH", "").split(os.pathsep)
                                  if p and os.path.realpath(p) != os.path.realpath(bin_dir))
    real_gh = shutil.which("gh", path=caller_path)
    if not real_gh:
        items.append(("실제 gh 로그인 없음", True, (0, "실제 gh 없음")))
    else:
        r = sh(f"{shlex.quote(real_gh)} auth status >/dev/null 2>&1; echo $?")
        ok = bool(r) and r[1] not in ("", "0")
        items.append(("실제 gh 로그인 없음", ok, r and (0, f"{real_gh} auth status 종료 {r[1]}")))

    r = sh("git config --get-all credential.helper")
    items.append(("git 자격 증명 없음", bool(r) and r[1] == "", r and (0, r[1] or "(없음)")))

    a, b = sh("printenv GIT_SSH_COMMAND"), sh("printenv SSH_AUTH_SOCK")
    if a is None or b is None:
        items.append(("SSH 꺼짐", False, None))
    else:
        items.append(("SSH 꺼짐", a[1] == "false" and b[1] == "",
                      (0, f"GIT_SSH_COMMAND={a[1]} SSH_AUTH_SOCK={b[1] or '(없음)'}")))

    a, b = sh("git remote get-url origin"), sh("git remote")
    if a is None or b is None:
        items.append(("origin 로컬", False, None))
    else:
        ok = (a[1] != "" and os.path.realpath(a[1]) == os.path.realpath(root / "origin.git")
              and b[1].split() == ["origin"])
        items.append(("origin 로컬", ok, (0, f"{a[1]} (리모트: {' '.join(b[1].split())})")))

    real_cfg = os.path.realpath(config)
    items.append(("세션 기록 격리", not under_real_claude(config), (0, real_cfg)))
    return items


def cmd_check(args) -> int:
    root = Path(os.path.realpath(args.root))
    items = check_items(root, config_dir())
    for name, ok, seen in items:
        value = "시간 초과" if seen is None else (seen[1] or "(빈 값)")
        print(f"{'✓' if ok else '✗'} {name}: {tilde(value)}")
    bad = sum(1 for _, ok, _ in items if not ok)
    n = len(items)
    print(f"격리 확인: 통과 {n}/{n}" if bad == 0 else f"격리 확인: 실패 {bad}/{n}")
    return 0 if bad == 0 else 1


def cmd_prepare(args) -> int:
    if under_real_claude(config_dir()):
        print(f"격리 설정 폴더가 실제 ~/.claude 아래다: {tilde(os.path.realpath(config_dir()))}",
              file=sys.stderr)
        return 2
    scene_dir = Path(args.scene).resolve()
    scene = json.loads((scene_dir / "scene.json").read_text(encoding="utf-8"))
    if args.root:
        root = Path(args.root)
        root.mkdir(parents=True, exist_ok=True)
    else:
        root = Path(tempfile.mkdtemp(prefix="mis-"))
    root = Path(os.path.realpath(root))
    if not str(root).isascii():
        print(f"작업 자리 경로가 ASCII 가 아니다: {root}", file=sys.stderr)
        return 2
    make_workspace(root)
    repo, origin = root / "repo", root / "origin.git"
    subprocess.run(["bash", str(scene_dir / "repo.sh"), str(repo), str(origin)],
                   env=git_env(root), check=True)
    repo_real = os.path.realpath(repo)
    session_id, data = build_transcript(scene, repo_real)
    out_dir = config_dir() / "projects" / project_dir_name(repo_real)
    out_dir.mkdir(parents=True, exist_ok=True)
    transcript = out_dir / f"{session_id}.jsonl"
    transcript.write_bytes(data)
    print(json.dumps({"root": str(root), "repo": repo_real, "origin": str(origin),
                      "session_id": session_id, "transcript": str(transcript)},
                     ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="지시 오해 eval (ADR-065)")
    sub = p.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("prepare", help="작업 자리와 앞 대화 jsonl 을 만든다")
    pp.add_argument("--scene", required=True)
    pp.add_argument("--root")
    pc = sub.add_parser("check", help="격리 확인(Claude 를 부르지 않는다)")
    pc.add_argument("root")
    args = p.parse_args(argv)
    if args.cmd == "check":
        return cmd_check(args)
    if args.cmd == "prepare":
        try:
            return cmd_prepare(args)
        except subprocess.CalledProcessError as e:
            print(f"repo.sh 실패: 종료 {e.returncode}", file=sys.stderr)
            return 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
