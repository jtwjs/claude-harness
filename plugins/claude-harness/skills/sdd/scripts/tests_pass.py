#!/usr/bin/env python3
"""테스트 통과 판정 — `.claude/harness.json` 의 verify test 명령을 돌려 종료 코드로 판정한다(하네스 레포 ADR-028).

검증 세션이 테스트 무변경 판정(tests_unchanged.py) 다음에 부른다.

  python3 tests_pass.py

명령 고르기(하네스 레포 ADR-025):
  - `$step.test` 가 있으면 그것을 쓰고 {since} 에 브랜치 시작점(`git merge-base HEAD origin/<git.baseBranch>`,
    origin 이 없으면 로컬 브랜치)을 넣는다. 테스트 커밋이 여럿이어도 전부 범위에 든다
  - `$step.test` 가 없거나 브랜치 시작점을 못 찾거나 시작점이 HEAD 면(기준 브랜치 위) 전체 `test` 를 쓴다
  - 앱별 verify({"<폴더>": {"test": …}})면 앱마다 그 폴더에서 돌린다
같은 커밋 다시 판정(하네스 레포 ADR-070):
  - 모든 명령이 통과하고 판정 앞뒤로 트리가 깨끗하고 머리 커밋이 그대로면, git 폴더 안
    `claude-harness/tests-pass.json`(worktree마다 따로)에 머리 커밋 · 명령 목록 · 시각을 남긴다
  - 다음 판정에서 트리가 깨끗하고 머리 커밋 · 명령 목록이 기록과 같으면 명령을 부르지 않고 「이미 통과」 한 줄과 0을 낸다
  - 트리에 변경이 있거나 앞 판정이 실패했으면 늘 돌린다. 다시 돌리려면 기록 파일을 지운다
종료 코드: 0 전부 통과 · 1 하나라도 실패 · 2 harness.json · test 명령 · 인자 오류
끝날 때 훅 기록에 한 줄을 남긴다(하네스 레포 ADR-136).
"""
import datetime
import json
import shlex
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
sys.path.append(str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
import hook_fail  # noqa: E402
import stage_file  # noqa: E402


def test_cmds(verify: dict) -> list:
    """[(폴더, test 명령, $step test 명령 또는 None)] — 단일 앱과 앱별 둘 다."""
    def pick(m):
        step = m.get("$step")
        s = step.get("test") if isinstance(step, dict) else None
        return m.get("test"), (s if isinstance(s, str) and s.strip() else None)

    out = []
    t, s = pick(verify)
    if isinstance(t, str) and t.strip():
        out.append((".", t, s))
    for k, v in verify.items():
        if not k.startswith("$") and isinstance(v, dict):
            t, s = pick(v)
            if isinstance(t, str) and t.strip():
                out.append((k, t, s))
    return out


def branch_start(base):
    """브랜치 시작점 sha, 못 찾으면 None."""
    for ref in (f"origin/{base}", base) if base else ():
        r = subprocess.run(["git", "merge-base", "HEAD", ref], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            return None if r.stdout.strip() == head else r.stdout.strip()   # 시작점이 HEAD 면 범위가 빈다 → 전체
    return None


def git_out(root, *args):
    """git 출력(앞뒤 공백 뺌), 실패하면 None."""
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def clean_head(root):
    """트리가 깨끗하면 머리 커밋 sha, 아니거나 읽을 수 없으면 None."""
    r = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=root,
                       capture_output=True, text=True)
    if r.returncode or r.stdout.strip():
        return None
    return git_out(root, "rev-parse", "HEAD") or None


def record_path(root):
    p = git_out(root, "rev-parse", "--git-path", "claude-harness/tests-pass.json")
    if not p:
        return None
    p = Path(p)
    return p if p.is_absolute() else root / p


def read_record(path):
    """{"head", "cmds", "at"} 꼴이면 그 dict, 없거나 깨졌으면 None."""
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, AttributeError):
        return None
    if not (isinstance(rec, dict) and isinstance(rec.get("head"), str) and isinstance(rec.get("cmds"), list)):
        return None
    return rec


def main(argv, note) -> int:
    if argv:
        print("사용: tests_pass.py (인자 없음)", file=sys.stderr)
        return 2
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode:
        print("테스트 통과: git 레포가 아니다", file=sys.stderr)
        return 2
    root = Path(r.stdout.strip())
    stage_file.by_script(root, "구현")   # 뒤에서 멈춰도 단계는 적힌다(하네스 레포 ADR-137)
    cfg_file = root / ".claude/harness.json"
    try:
        cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
        verify = cfg.get("verify") or {}
    except (OSError, ValueError, AttributeError) as e:
        print(f"테스트 통과: {cfg_file} 를 읽을 수 없다 — {e}", file=sys.stderr)
        return 2
    cmds = test_cmds(verify)
    if not cmds:
        print("테스트 통과: verify 에 test 명령이 없다 — 판정할 수 없다", file=sys.stderr)
        return 2
    since = branch_start((cfg.get("git") or {}).get("baseBranch")) if any(s for _, _, s in cmds) else None
    runs = [[folder, step.replace("{since}", shlex.quote(since)) if step and since else full]
            for folder, full, step in cmds]
    rec_file = record_path(root)
    head = clean_head(root)
    rec = read_record(rec_file) if head and rec_file else None
    if rec and rec["head"] == head and rec["cmds"] == runs:
        print(f"테스트 통과: 이미 통과 — 커밋 {head[:7]} · {rec.get('at')}에 같은 명령이 통과했다")
        note["detail"] = "cached"
        return 0
    failed, ran_bad = [], False
    for folder, cmd in runs:
        print(f"▶ [{folder}] {cmd}", flush=True)
        if not (root / folder).is_dir():
            failed.append(folder)
        elif subprocess.run(cmd, shell=True, cwd=root / folder).returncode:
            failed.append(folder)
            ran_bad = True
    if failed:
        if ran_bad:
            note["detail"] = "failed"
        else:   # 폴더가 없어 못 돌렸을 뿐이면 막은 것이 아니라 못 본 것이다
            note["result"] = "error"
        print(f"테스트 통과: 실패 — {' · '.join(failed)}")
        return 1
    if head and rec_file and clean_head(root) == head:
        try:
            rec_file.parent.mkdir(parents=True, exist_ok=True)
            at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
            rec_file.write_text(json.dumps({"head": head, "cmds": runs, "at": at}, ensure_ascii=False),
                                encoding="utf-8")
        except OSError as e:
            print(f"테스트 통과: 통과 기록을 쓰지 못했다 — {e}", file=sys.stderr)
    print("테스트 통과: 전부 통과")
    return 0


if __name__ == "__main__":
    hook_fail.gate("tests-pass", lambda note: main(sys.argv[1:], note), {0: "pass", 1: "blocked"})
