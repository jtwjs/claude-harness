"""로컬 검증 통과 표시 — 레포 verify 의 lint · test 가 통과한 머리 커밋에만 GitHub 커밋 상태 local-test 를 올린다.

하는 일: 지금 폴더의 git 레포에서 `.claude/harness.json` `verify` 에 적힌 lint · test(앱별이면 앱마다)를 돌린다.
모두 통과하고 그동안 머리 커밋 · 트리가 그대로면 머리 커밋에 local-test 성공 상태를 올린다.
실패 · 변경 남음 · 검증 중 머리 바뀜이면 상태를 올리지 않는다. 그러면 머지 가드가 확인 창으로 보낸다.

쓰는 법: python3 "$(claude-harness root)/scripts/local_verify.py"   (인자 없음. PR 브랜치를 push 한 뒤 돌린다)
종료 코드: 0 올렸다 · 1 안 올렸다 · 3 PR CI 가 있어 건너뛰었다
끝날 때 훅 기록에 한 줄을 남긴다(하네스 레포 ADR-136). 종료 1 가운데 검증 실패 · 남은 변경 · 바뀐 머리나 트리만 막음(blocked)이고 나머지는 error 다
근거: 하네스 레포 ADR-039
"""
import json
import shlex
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
sys.path.append(str(Path(__file__).resolve().parents[1] / "hooks" / "lib"))
import hook_fail  # noqa: E402

HERE = Path(__file__).resolve().parent


def die(msg: str, code: int = 1) -> None:
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(code)


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def has_pr_ci(root: Path) -> bool:
    wf = root / ".github" / "workflows"
    if not wf.is_dir():
        return False
    for p in sorted(list(wf.glob("*.yml")) + list(wf.glob("*.yaml"))):
        try:
            if "pull_request" in p.read_text(encoding="utf-8", errors="replace"):
                return True
        except OSError:
            continue
    return False


def nonempty(v) -> bool:
    return isinstance(v, str) and v.strip() != ""


def apps(verify: dict) -> list:
    """[(폴더, 앱 설정)] — `$` 로 시작하지 않는 객체 키가 있으면 앱별, 없으면 verify 자체가 폴더 `.`."""
    per_app = [(k, v) for k, v in verify.items() if not k.startswith("$") and isinstance(v, dict)]
    return per_app or [(".", verify)]


def step_test(cfg: dict):
    step = cfg.get("$step")
    s = step.get("test") if isinstance(step, dict) else None
    return s if nonempty(s) else None


def branch_start(root: Path, head: str):
    """브랜치 시작점 sha, 못 구하면 None(전체 test)."""
    r = subprocess.run(["bash", str(HERE / "base-branch.sh"), str(root)], capture_output=True, text=True)
    base = r.stdout.strip() if r.returncode == 0 else ""
    if not base:
        return None
    for ref in (f"origin/{base}", base):
        m = git(root, "merge-base", "HEAD", ref)
        if m.returncode == 0 and m.stdout.strip():
            sha = m.stdout.strip()
            return None if sha == head else sha
    return None


def tail(text: str, n: int = 10) -> str:
    return "\n".join(text.rstrip("\n").splitlines()[-n:])


def main(note) -> int:
    if len(sys.argv) > 1:
        print('쓰는 법: python3 "$(claude-harness root)/scripts/local_verify.py"   (인자 없음)', file=sys.stderr)
        return 1

    # 1. 레포 루트
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        die("git 레포 안이 아니다")
    root = Path(r.stdout.strip())

    # 2. PR CI 가 있으면 그쪽 체크를 쓴다
    if has_pr_ci(root):
        print("PR CI가 있다 — local-test를 올리지 않는다")
        note["detail"] = "prci"
        return 3

    # 3. 커밋 안 된 변경
    if git(root, "status", "--porcelain", "--untracked-files=all").stdout.strip():
        note.update(result="blocked", detail="dirty")
        die("커밋 안 된 변경이 있다 — 검증한 내용과 커밋이 달라진다")

    # 4. 머리 sha
    head = git(root, "rev-parse", "HEAD").stdout.strip()

    # 5. harness.json
    try:
        cfg = json.loads((root / ".claude" / "harness.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        die(".claude/harness.json 이 없거나 JSON이 아니다")
    verify = cfg.get("verify") if isinstance(cfg, dict) else None
    if not isinstance(verify, dict):
        verify = {}

    # 6 · 7. 명령 목록 · 브랜치 시작점
    app_list = apps(verify)
    since = branch_start(root, head) if any(step_test(a) for _, a in app_list) else None
    cmds = []
    for folder, a in app_list:
        if nonempty(a.get("lint")):
            cmds.append((folder, "lint", a["lint"]))
        s = step_test(a)
        if s and since:
            cmds.append((folder, "test", s.replace("{since}", shlex.quote(since))))
        elif nonempty(a.get("test")):
            cmds.append((folder, "test", a["test"]))
        elif s:
            die("검증할 test가 없다 — $step.test 는 브랜치 시작점이 있어야 돈다")
    if not cmds:
        die("검증할 명령이 없다(verify 에 lint · test 가 없다)")

    # 8. 돌린다
    last = ""
    for folder, kind, cmd in cmds:
        print(f"▶ [{folder}] {kind}", flush=True)
        cwd = root / folder
        if not cwd.is_dir():
            die(f"폴더가 없다: {folder} — 실패 — 상태를 올리지 않는다")
        p = subprocess.run(cmd, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        last = p.stdout or ""
        if p.returncode != 0:
            print(tail(last))
            note.update(result="blocked", detail="failed")
            die("실패 — 상태를 올리지 않는다")

    # 9. 검증 중 머리 · 트리 변화
    if git(root, "rev-parse", "HEAD").stdout.strip() != head or git(root, "status", "--porcelain", "--untracked-files=all").stdout.strip():
        note.update(result="blocked", detail="moved")
        die("검증 중 머리 커밋이나 트리가 바뀌었다")

    # 10. 상태 — 설명에 폴더 이름 · 경로 · 출력을 넣지 않는다(ADR-039 결정 6)
    scope = f"바뀐 부분({since[:7]} 이후)" if since else "전체"
    desc = f"로컬 검증 통과 · lint·test · 앱 {len(app_list)}개 · {scope}"
    g = subprocess.run(
        ["gh", "api", "-X", "POST", f"repos/{{owner}}/{{repo}}/statuses/{head}",
         "-f", "state=success", "-f", "context=local-test", "-f", f"description={desc}"],
        cwd=root, stdout=subprocess.DEVNULL,
    )
    if g.returncode != 0:
        die("상태를 못 올렸다 — 이 레포에 쓰기 권한이 있는 gh 계정으로 다시")

    # 11. 보고의 「확인한 것」에 붙일 끝
    print("보고의 「확인한 것」에 붙일 끝:")
    print(tail(last))
    return 0


if __name__ == "__main__":
    hook_fail.gate("local-verify", main, {0: "pass", 3: "skip"})
