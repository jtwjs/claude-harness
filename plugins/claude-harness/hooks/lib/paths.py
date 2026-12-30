"""경로 계약 읽는 함수(ADR-071 결정 3).

공개 경로는 플러그인 폴더의 paths.json 한 곳에서, 이 맥 값은 레포 밖 machine.json 에서 읽는다.
계약 파일 자리: 환경 변수 CLAUDE_HARNESS_PATHS 가 있으면 그 경로, 없으면 플러그인 폴더의 paths.json.
홈은 HOME 으로 푼다. 표준 라이브러리만 쓴다. 개발 쪽 파일을 불러오지 않는다.

CLI:
  paths.py get <점 키>     종료 0 · 없는 키 1 · 계약 파일을 못 읽음 2
  paths.py machine <키>    종료 0 · machineDefaults 에도 없는 키 1 · 계약 파일을 못 읽음 2
  paths.py private-list    비공개 목록 경로 한 줄(없으면 출력 없음) · 종료 0. 계약 파일을 못 읽음 2
계약 값의 타입이 틀려도(local · machineDefaults 가 객체가 아님, local.* 가 글자가 아님) 계약 파일을 못 읽음으로 본다.
private-list 는 목록 자리를 풀 키(local · local.dir · local.privatePatterns)가 없거나 비어도 못 읽음(2)으로 본다.
"""
import json
import os
import sys

USAGE = "쓰는 법: paths.py get <점 키> | machine <키> | private-list"
_MISSING = object()


class ContractUnreadable(Exception):
    pass


def contract_path():
    env = os.environ.get("CLAUDE_HARNESS_PATHS")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(here, "..", "..", "paths.json"))


def _contract():
    try:
        with open(contract_path(), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise ContractUnreadable(str(e))
    if not isinstance(data, dict):
        raise ContractUnreadable("계약 파일이 객체가 아니다")
    return data


def _lookup(data, key):
    node = data
    for part in key.split("."):
        if not isinstance(node, dict) or part not in node:
            return _MISSING
        node = node[part]
    return node


LOCAL_KEYS = ("dir", "machine", "privatePatterns", "ruleLog", "handoffTaken", "factUse", "workLog", "pluginRoot")


def _local(data):
    local = data.get("local", {})
    if not isinstance(local, dict):
        raise ContractUnreadable("local 이 객체가 아니다")
    for k in LOCAL_KEYS:
        if k in local and not isinstance(local[k], str):
            raise ContractUnreadable(f"local.{k} 가 글자가 아니다")
    return local


def _defaults(data):
    defaults = data.get("machineDefaults", {})
    if not isinstance(defaults, dict):
        raise ContractUnreadable("machineDefaults 가 객체가 아니다")
    return defaults


def get(key):
    """paths.json 의 점 키 값. 없으면 KeyError."""
    value = _lookup(_contract(), key)
    if value is _MISSING:
        raise KeyError(key)
    return value


def _expand(value):
    if isinstance(value, str) and (value == "~" or value.startswith("~/")):
        return os.path.expanduser(value)
    return value


def _join_tilde(base, name):
    return base.rstrip("/") + "/" + name


def machine(key):
    """machine.json 의 그 키(~ 는 홈으로 편다). 파일 · 키가 없으면 machineDefaults 값. 둘 다 없으면 KeyError."""
    data = _contract()
    local = _local(data)
    defaults = _defaults(data)
    path = None
    if local.get("dir") and local.get("machine"):
        path = os.path.expanduser(_join_tilde(local["dir"], local["machine"]))
    if path:
        try:
            with open(path, encoding="utf-8") as f:
                mach = json.load(f)
            if isinstance(mach, dict) and key in mach:
                return _expand(mach[key])
        except (OSError, ValueError):
            pass
    if key in defaults:
        return _expand(defaults[key])
    raise KeyError(key)


def private_list():
    """비공개 목록 파일 경로. 새 자리 → None."""
    local = _local(_contract())
    for k in ("dir", "privatePatterns"):
        if not local.get(k):
            raise ContractUnreadable(f"local.{k} 가 없거나 비었다")
    name = local["privatePatterns"]
    new_t = _join_tilde(local["dir"], name)
    if os.path.isfile(os.path.expanduser(new_t)):
        return os.path.expanduser(new_t)
    return None


def _under_local(key):
    """local.dir 아래 local.<key> 의 경로. 둘 가운데 하나라도 없거나 비면 ContractUnreadable."""
    local = _local(_contract())
    for k in ("dir", key):
        if not local.get(k):
            raise ContractUnreadable(f"local.{k} 가 없거나 비었다")
    return os.path.expanduser(_join_tilde(local["dir"], local[key]))


def rule_log_dir():
    """규칙 기록 폴더(ADR-078 D9). 환경 변수 CLAUDE_HARNESS_RULE_LOG 가 있으면 그 폴더. 만들지는 않는다."""
    env = os.environ.get("CLAUDE_HARNESS_RULE_LOG")
    if env:
        return env
    return _under_local("ruleLog")


def handoff_taken_file():
    """받은 표시 파일(ADR-136). 만들지는 않는다.
    CLAUDE_HARNESS_HOOK_LOG 가 있으면 그 파일과 같은 폴더다. 시험으로 돈 줄이 실제 표시에 섞이지 않게 한다."""
    path = _under_local("handoffTaken")
    hook_log = os.environ.get("CLAUDE_HARNESS_HOOK_LOG")
    if hook_log:
        return os.path.join(os.path.dirname(os.path.abspath(hook_log)), os.path.basename(path))
    return path


def fact_use_file():
    """받은 사실을 쓴 기록 파일(ADR-136). 만들지는 않는다.
    CLAUDE_HARNESS_HOOK_LOG 가 있으면 그 파일과 같은 폴더다. 시험으로 돈 줄이 실제 기록에 섞이지 않게 한다."""
    path = _under_local("factUse")
    hook_log = os.environ.get("CLAUDE_HARNESS_HOOK_LOG")
    if hook_log:
        return os.path.join(os.path.dirname(os.path.abspath(hook_log)), os.path.basename(path))
    return path


def work_log_file():
    """작업 기록 파일(ADR-138). 만들지는 않는다.
    CLAUDE_HARNESS_HOOK_LOG 가 있으면 그 파일과 같은 폴더다. 시험으로 돈 줄이 실제 기록에 섞이지 않게 한다."""
    path = _under_local("workLog")
    hook_log = os.environ.get("CLAUDE_HARNESS_HOOK_LOG")
    if hook_log:
        return os.path.join(os.path.dirname(os.path.abspath(hook_log)), os.path.basename(path))
    return path


def plugin_root_file():
    """플러그인 폴더의 경로를 적는 파일(ADR-136). 만들지는 않는다.
    CLAUDE_HARNESS_HOOK_LOG 가 있으면 그 파일과 같은 폴더다. 시험으로 연 세션이 실제 파일을 시험용 플러그인 폴더로 바꾸지 않게 한다."""
    path = _under_local("pluginRoot")
    hook_log = os.environ.get("CLAUDE_HARNESS_HOOK_LOG")
    if hook_log:
        return os.path.join(os.path.dirname(os.path.abspath(hook_log)), os.path.basename(path))
    return path


def _print_value(value):
    if isinstance(value, str):
        print(value)
    else:
        print(json.dumps(value, ensure_ascii=False, separators=(",", ":")))


def main(argv):
    if not argv:
        sys.stderr.write(USAGE + "\n")
        return 2
    cmd, args = argv[0], argv[1:]
    try:
        if cmd == "get" and len(args) == 1:
            try:
                _print_value(get(args[0]))
            except KeyError:
                sys.stderr.write(f"paths: 없는 키 {args[0]}\n")
                return 1
            return 0
        if cmd == "machine" and len(args) == 1:
            try:
                _print_value(machine(args[0]))
            except KeyError:
                sys.stderr.write(f"paths: 없는 키 {args[0]}\n")
                return 1
            return 0
        if cmd == "private-list" and not args:
            found = private_list()
            if found:
                print(found)
            return 0
    except ContractUnreadable as e:
        sys.stderr.write(f"paths: 계약 파일을 못 읽음 ({e})\n")
        return 2
    sys.stderr.write(USAGE + "\n")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
