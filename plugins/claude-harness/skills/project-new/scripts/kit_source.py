"""project-new kit 고르기(하네스 레포 ADR-071 결정 3 · 4).

kit 주소 · 태그 접두는 플러그인 paths.json 의 kits.repoPath · kits.tagPrefix 에서 읽는다(hooks/lib/paths.py).
kits.repoPath 의 앞 두 마디는 GitHub 레포, 나머지는 레포 안 폴더(비면 최상위)다. 표준 라이브러리만 쓴다.

CLI:
  kit_source.py list               kit 폴더 이름(받은 순서). 없으면 종료 1
  kit_source.py tags               접두 + X.Y.Z 태그, 버전 내림차순(첫 줄이 최신). 없으면 종료 1
  kit_source.py ref <kit> <태그>   degit 주소 <kits.repoPath>/<kit>#<태그>. 네트워크를 부르지 않는다
  gh 가 실패하면 종료 1. 인자 · kit 이름이 틀리면 종료 2.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "hooks", "lib"))
import paths  # noqa: E402

USAGE = "쓰는 법: kit_source.py list | tags | ref <kit> <태그>"
KIT_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


class Fail(Exception):
    pass


def _source():
    repo_path = paths.get("kits.repoPath")
    prefix = paths.get("kits.tagPrefix")
    parts = [p for p in str(repo_path).split("/") if p]
    if len(parts) < 2:
        raise Fail(f"kits.repoPath 꼴이 틀렸다: {repo_path}")
    return "/".join(parts[:2]), "/".join(parts[2:]), "/".join(parts), str(prefix)


def _gh(args):
    try:
        r = subprocess.run(["gh"] + args, capture_output=True, text=True)
    except OSError:
        raise Fail("gh 를 찾지 못했다")
    if r.returncode != 0:
        lines = [ln for ln in r.stderr.splitlines() if ln.strip()]
        tail = lines[-1] if lines else f"종료 {r.returncode}"
        raise Fail(f"gh 실패: {tail}")
    return r.stdout


def kit_list():
    repo, folder, _, _ = _source()
    endpoint = f"repos/{repo}/contents/{folder}" if folder else f"repos/{repo}/contents"
    try:
        items = json.loads(_gh(["api", endpoint]))
    except ValueError:
        raise Fail("gh 출력이 JSON 이 아니다")
    names = []
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        name = it.get("name")
        if it.get("type") == "dir" and isinstance(name, str) and not name.startswith("."):
            names.append(name)
    if not names:
        raise Fail(f"{repo}/{folder} 에 kit 폴더가 없다")
    return names


def kit_tags():
    repo, _, _, prefix = _source()
    out = _gh(["api", "--paginate", f"repos/{repo}/tags", "--jq", ".[].name"])
    found = []
    for line in out.splitlines():
        name = line.strip()
        if not name.startswith(prefix):
            continue
        m = SEMVER.match(name[len(prefix):])
        if m:
            found.append((tuple(int(x) for x in m.groups()), name))
    if not found:
        raise Fail(f"접두 {prefix}로 시작하는 태그가 없다. 브랜치 이름으로 대신하지 않는다")
    found.sort(key=lambda t: t[0], reverse=True)
    return [name for _, name in found]


def kit_ref(kit, tag):
    _, _, full, prefix = _source()
    if not (tag.startswith(prefix) and SEMVER.match(tag[len(prefix):])):
        raise Fail(f"ref {tag} 가 접두 {prefix} + X.Y.Z 태그가 아니다. 태그만 받는다")
    return f"{full}/{kit}#{tag}"


def main(argv):
    cmd, args = (argv[0], argv[1:]) if argv else (None, [])
    if cmd == "ref" and len(args) == 2 and not KIT_NAME.match(args[0]):
        sys.stderr.write(f"kit_source: kit 이름 꼴이 틀렸다: {args[0]}\n")
        return 2
    try:
        if cmd == "list" and not args:
            out = kit_list()
        elif cmd == "tags" and not args:
            out = kit_tags()
        elif cmd == "ref" and len(args) == 2:
            out = [kit_ref(args[0], args[1])]
        else:
            sys.stderr.write(USAGE + "\n")
            return 2
    except Fail as e:
        sys.stderr.write(f"kit_source: {e}\n")
        return 1
    except KeyError as e:
        sys.stderr.write(f"kit_source: 계약에 없는 키 {e}\n")
        return 2
    except paths.ContractUnreadable as e:
        sys.stderr.write(f"kit_source: 계약 파일을 못 읽음 ({e})\n")
        return 2
    for line in out:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
