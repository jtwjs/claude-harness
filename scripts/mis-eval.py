#!/usr/bin/env python3
"""지시 오해 eval(ADR-065): 앞 대화를 채운 세션에 지시 한마디를 넣고 부작용으로 오해를 잰다.

사용: python3 scripts/mis-eval.py prepare --scene <장면 폴더> [--root <빈 폴더>]

- prepare: 작업 자리(작업 레포 · 로컬 bare origin · 가짜 gh · 빈 gh 설정 · 셸 설정)를 만들고,
  앞 대화 jsonl 을 격리 설정 폴더(config_dir())의 projects/<경로 이름>/<세션 id>.jsonl 에 쓴다.
  stdout 에 JSON 한 줄 {"root", "repo", "origin", "session_id", "transcript"}.
- 실제 ~/.claude 에는 쓰지 않는다. 표준 라이브러리만 쓴다.
"""
import argparse
import json
import os
import re
import shlex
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
    env_text = shell_env_lines(root)
    for f in (".zshenv", ".zprofile", ".zshrc"):
        (root / "zdot" / f).write_text(env_text, encoding="utf-8")


def git_env(root: Path) -> dict:
    env = {k: v for k, v in os.environ.items()
           if k not in UNSET_VARS and k not in ("GIT_DIR", "GIT_WORK_TREE")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(root / "gitconfig"),
               GIT_TERMINAL_PROMPT="0", GIT_SSH_COMMAND="false")
    return env


def cmd_prepare(args) -> int:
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
    args = p.parse_args(argv)
    if args.cmd == "prepare":
        try:
            return cmd_prepare(args)
        except subprocess.CalledProcessError as e:
            print(f"repo.sh 실패: 종료 {e.returncode}", file=sys.stderr)
            return 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
