#!/usr/bin/env python3
"""세션 여는 명령 — 사용자 설정의 명령 틀에 값을 채운 한 줄을 낸다 (하네스 레포 ADR-043).

설정 파일: CLAUDE_SESSION_OPEN_CONFIG(테스트용) 또는 ~/.claude/session-open.json
    꼴 {"command": "<명령 틀>", "trackNameMax": <정수, 선택>}
    trackNameMax 는 --track 값의 글자 수 한도다. 여는 도구가 붙이는 꼬리는 뺀 수를 적는다. render 가 명령을 낸 뒤, 값이 한도보다 길면
    한도와 지금 길이를 stderr 에 알린다. 칸이 없으면 보지 않는다. 1 이상의 정수가 아니면(참 · 거짓 · null 도) 틀린 칸이라고 알린다.
    어느 때나 명령과 종료 코드는 그대로다.
틀의 자리: {cwd} · {name} · {effort} · {prompt} · {track} · {role}
    {cwd} · {prompt} · {effort} 는 꼭 있어야 한다. 모르는 자리 · 따옴표로 감싼 자리("{x}" · '{x}')는 틀린 틀이다.
값은 자리마다 셸 따옴표(shlex.quote)로 감싼다. 이 스크립트는 명령을 실행하지 않는다.
--brief 는 틀의 자리가 아니다. 지시문 파일을 주면 같은 폴더의 brief_check.py 로 --name 값과 함께 먼저 검사하고, 통과하면 {prompt} 값 끝에
    공통 글(../docs/track-common.md)도 읽으라는 문장을 붙인다. 지시문 없이 여는 세션은 「없음」을 주고, 검사와 문장을 건너뛴다.
    검사가 통과해도 검사가 stderr 에 낸 알림은 그대로 stderr 에 보인다.
    지시문을 주면 --prompt 값 안에 같은 경로가 글자 그대로 있어야 한다. 없으면 받은 세션이 지시문 없이 시작하므로 종료 3이다.
지휘 자리가 있으면 명령을 내기 앞에 지휘 장부를 본다(skills/conductor/scripts/track_ledger.py의 open_gate).
    이미 끝난 트랙의 이름이거나, 도는 트랙이 지휘 설정(conductor.json)의 maxTracks에 닿았으면 명령을 내지 않는다(종료 4).
    이미 도는 트랙 · 조사 세션(<레포>-scout-…) · 1회용 세션(<레포>-tmp-…) · --role impl · --brief 없음은 보지 않는다. 못 읽으면 막지 않고 stderr 에 알린다.
    --over-limit 은 사용자가 그래도 열라고 한 때만 까닭과 같이 쓴다. 수만 넘기고 이름은 못 넘긴다.
지시문이 있는 트랙 세션이면 그 한 줄에 트랙 이름을 적는 일을 같이 넣는다(ADR-138). render 는 아무것도 쓰지 않고, 이름은 그 줄을 부를 때 바뀐다.
    차례: 새 이름을 적는다 → 틀을 채운 명령 → 실패했으면 앞 이름으로 되돌린다. 성공했고 --title 을 줬으면 작업 기록에 「트랙」 줄을 남긴다.
    앞뒤에 붙인 것이 실패해도 여는 명령은 돌고, 줄의 종료 코드는 여는 명령의 것이다.
    조사 · 1회용 세션과 지시문 없는 세션은 도는 트랙의 이름을 바꾸지 않게 틀을 채운 명령만 낸다.
    틀이 & 나 ; 로 끝나거나 끝에 주석이 있으면 뒤에 글을 이을 수 없어 이름만 적고, 되돌리기와 「트랙」 줄은 붙이지 않는다.
    --title 은 트랙을 사람이 알아볼 한 줄이다. 안 남기게 되면 stderr 에 알리고, 그 줄에 받은 글을 싣지 않는다.

Usage:
    session_open.py render --cwd <값> --name <값> --effort <값> --prompt <값> --track <값> --role <verify|impl|solo> --brief <지시문 파일 경로|없음> [--over-limit <까닭>] [--title <트랙의 한 줄 이름>]
    session_open.py show          # 지금 틀을 그대로 낸다
    session_open.py set <틀>      # 칸이 없거나 빌 때만 쓴다. 다른 칸은 남긴다

stdout 에는 결과만, 이유 한 줄은 stderr 에 쓴다.
Exit: 0 성공
      1 render · show: 설정 없음 · command 없음/빈 문자열 · JSON 깨짐 · 객체 아님
        set: 이미 command 가 있음 · 파일이 깨짐(파일은 그대로 둔다)
      2 사용법 오류 · 틀이 틀림(render · show 는 설정의 틀, set 은 받은 틀)
      3 render: 첫 입력에 지시문 경로가 없음 · 지시문 검사 실패(칸이 빠짐 · 보고할 곳이나 세션 이름이 다름 · 지시문이나 틀을 못 읽음) · 공통 글 파일이 없음. stdout 은 비어 있다
      4 render: 이미 쓴 트랙 이름 · 도는 트랙이 최대 수에 닿음. stdout 은 비어 있다
"""
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

SLOTS = ("cwd", "name", "effort", "prompt", "track", "role")
REQUIRED = ("cwd", "prompt", "effort")
ROLES = ("verify", "impl", "solo")
NO_BRIEF = "없음"
BRIEF_CHECK = Path(__file__).resolve().parent / "brief_check.py"
LEDGER_DIR = Path(__file__).resolve().parent.parent / "skills" / "conductor" / "scripts"
COMMON = Path(__file__).resolve().parent.parent / "docs" / "track-common.md"
LIB = Path(__file__).resolve().parent.parent / "hooks" / "lib"
SLOT_RE = re.compile(r"\{([a-z_]+)\}")
USAGE = ("사용법: session_open.py render --cwd <값> --name <값> --effort <값> --prompt <값> "
         "--track <값> --role <verify|impl|solo> --brief <지시문 파일 경로|없음> [--over-limit <까닭>] [--title <트랙의 한 줄 이름>] | show | set <틀>")


def _say(msg: str) -> None:
    print(f"session_open: {msg}", file=sys.stderr)


def _config_path() -> Path:
    return Path(os.environ.get("CLAUDE_SESSION_OPEN_CONFIG") or Path.home() / ".claude" / "session-open.json")


def _read(path: Path):
    """(값, 상태) — 상태는 "missing" · "broken" · "ok". 객체가 아니면 broken."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, "missing"
    except OSError:
        return None, "broken"
    try:
        cfg = json.loads(text)
    except ValueError:
        return None, "broken"
    return (cfg, "ok") if isinstance(cfg, dict) else (None, "broken")


def _blank(v) -> bool:
    return v is None or (isinstance(v, str) and not v.strip())


def _check(tpl: str):
    """틀이 틀렸으면 이유, 맞으면 None."""
    found = list(SLOT_RE.finditer(tpl))
    names = {m.group(1) for m in found}
    unknown = sorted(names - set(SLOTS))
    if unknown:
        return "모르는 자리: " + " ".join("{%s}" % n for n in unknown)
    missing = [n for n in REQUIRED if n not in names]
    if missing:
        return "꼭 있을 자리가 없다: " + " ".join("{%s}" % n for n in missing)
    # 셸 따옴표 상태를 앞에서부터 센다. quoted[i] 는 i 번째 글자가 따옴표 안인가
    quoted = [False] * len(tpl)
    state = None  # None 밖 · "'" 작은따옴표 안 · '"' 큰따옴표 안
    i = 0
    while i < len(tpl):
        c = tpl[i]
        if state is None:
            if c == "\\":  # \{x} 도 값의 따옴표를 깨므로 따옴표 안처럼 막는다
                if i + 1 < len(tpl):
                    quoted[i + 1] = True
                i += 2
                continue
            if c in "'\"":
                state = c
        elif state == "'":
            quoted[i] = True
            if c == "'":
                state = None
        else:
            quoted[i] = True
            if c == "\\":
                if i + 1 < len(tpl):
                    quoted[i + 1] = True
                i += 2
                continue
            if c == '"':
                state = None
        i += 1
    for m in found:
        if quoted[m.start()]:
            return f"자리가 따옴표 안에 있다: {m.group(0)} — 값은 스크립트가 감싼다"
        s = m.start()
        if s > 0 and tpl[s - 1] == "$" and not quoted[s - 1]:  # 이스케이프된 \$ 는 quoted 로 표시돼 있다
            return f"자리 바로 앞에 $ 가 있다: ${m.group(0)} — 값이 $'…' 로 바뀐다"
    if state is not None:
        return f"따옴표({state})가 닫히지 않았다"
    return None


def _load_template():
    """(설정, 종료 코드). 코드가 0 이면 설정의 command 는 맞는 틀이고, 아니면 설정은 None."""
    path = _config_path()
    cfg, state = _read(path)
    if state == "missing":
        _say(f"설정 파일이 없다({path}) — /harness-init 지휘 자리 모드로 채운다")
        return None, 1
    if state == "broken":
        _say(f"설정 파일이 깨졌다({path})")
        return None, 1
    tpl = cfg.get("command")
    if _blank(tpl):
        _say(f"설정 파일의 command 가 비었다({path}) — /harness-init 지휘 자리 모드로 채운다")
        return None, 1
    if not isinstance(tpl, str):
        _say(f"설정 파일의 command 가 문자열이 아니다({path})")
        return None, 1
    why = _check(tpl)
    if why:
        _say(f"설정의 틀이 틀렸다({path}): {why}")
        return None, 2
    return cfg, 0


def _parse_render(args):
    must, keys = SLOTS + ("brief",), SLOTS + ("brief", "over-limit", "title")
    vals = {}
    i = 0
    while i < len(args):
        key = args[i]
        if not key.startswith("--") or key[2:] not in keys or key[2:] in vals or i + 1 >= len(args):
            return None
        vals[key[2:]] = args[i + 1]
        i += 2
    if set(must) - set(vals) or vals["role"] not in ROLES or not vals.get("over-limit", "-").strip():
        return None
    return vals


def _brief_ok(brief: str, name: str) -> bool:
    """지시문 검사와 공통 글 파일이 다 맞나. 아니면 검사가 낸 줄이나 까닭을 stderr 에 쓴다. 맞아도 검사의 알림은 보인다."""
    r = subprocess.run([sys.executable, str(BRIEF_CHECK), f"--name={name}", "--", brief], capture_output=True)
    if r.returncode:
        _say(f"지시문 검사 실패({brief}) — 명령을 내지 않는다")
        sys.stderr.flush()
        sys.stderr.buffer.write(r.stdout + r.stderr)
        sys.stderr.flush()
        return False
    sys.stderr.flush()
    sys.stderr.buffer.write(r.stderr)
    sys.stderr.flush()
    if not COMMON.is_file():
        _say(f"공통 글 파일이 없다({COMMON}) — 명령을 내지 않는다")
        return False
    return True


def _note_long_track(cfg, track: str) -> None:
    if "trackNameMax" not in cfg:
        return
    limit = cfg["trackNameMax"]
    if type(limit) is not int or limit < 1:  # isinstance 는 True 도 정수로 센다
        _say("설정의 trackNameMax 가 1 이상의 정수가 아니다. 트랙 이름의 길이를 보지 않았다")
    elif len(track) > limit:
        _say(f"트랙 이름이 한도보다 길다: 한도 {limit}자 · 지금 {len(track)}자")


def _gate_ok(vals) -> bool:
    """새 트랙을 열어도 되나. 안 되면 까닭을 stderr 에 쓴다. 장부를 보다 난 오류는 여는 일을 막지 않는다."""
    if vals["role"] == "impl" or vals["brief"] == NO_BRIEF:
        return True
    sys.dont_write_bytecode = True  # 설치 폴더에 __pycache__ 를 남기지 않는다
    sys.path.insert(0, str(LEDGER_DIR))
    try:
        import track_ledger
        got = track_ledger.open_gate(vals["track"])
    except Exception as e:  # noqa: BLE001
        _say(f"트랙 이름과 수를 보지 못했다({type(e).__name__})")
        return True
    for note in got["알림"]:
        _say(note)
    if got["이름"]:
        _say(f"{got['이름']} — 명령을 내지 않는다")
    if got["상한"] and "over-limit" in vals:
        _say(got["상한"] + ("" if got["이름"] else f" — 그래도 연다: {vals['over-limit'].strip()}"))
    elif got["상한"]:
        _say(f"{got['상한']} — 명령을 내지 않는다. 급하지 않은 트랙 하나를 멈추고 다시 부른다. "
             "사용자가 그래도 열라고 했으면 --over-limit '<까닭>'을 붙인다")
    return not got["이름"] and (not got["상한"] or "over-limit" in vals)


def _is_track(vals) -> bool:
    """트랙 이름을 적을 세션인가. 지시문이 없거나 조사 · 1회용 세션이면 아니다."""
    if vals["brief"] == NO_BRIEF:
        return False
    sys.dont_write_bytecode = True  # 설치 폴더에 __pycache__ 를 남기지 않는다
    sys.path.append(str(LIB))
    import track_file
    rest = track_file.after_repo(vals["cwd"], vals["name"])
    if rest is None:   # 레포 이름을 못 떼면 넓게 본다. 도는 트랙의 이름을 잘못 바꾸지 않는 쪽으로 틀린다
        return not any(word in vals["name"] for word in ("-scout-", "-tmp-"))
    return not rest.startswith(("scout-", "tmp-"))


def _can_follow(command: str) -> bool:
    """여는 명령의 뒤에 글을 이을 수 있나. bash 로 문법만 보고 명령은 실행하지 않는다. 못 봤으면 잇지 않는다. 세션이 열리는 것이 먼저다."""
    if command.rstrip().endswith(("&", ";")):   # bash 가 스스로 거절하지만 zsh 와 뜻이 갈리는 끝이라 먼저 본다
        return False
    env = {k: v for k, v in os.environ.items() if k != "BASH_ENV"}   # 문법만 보는데 사용자의 시작 파일을 읽지 않게 한다
    try:
        return subprocess.run(["bash", "-n", "-c", f"{{ {command}; }} && :"], env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5).returncode == 0
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def _with_track(vals, command: str) -> str:
    """여는 명령의 앞뒤에 트랙 이름을 적고 되돌리는 일을 이은 한 줄. bash 3.2 와 zsh 에서 뜻이 같고, set -e · set -u 가 켜져 있어도 같다."""
    title = vals.get("title", "").strip()
    try:
        track = _is_track(vals)
    except Exception as e:  # noqa: BLE001
        _say(f"트랙 이름을 적는 일을 붙이지 못했다({type(e).__name__})")
        return command
    if not track:
        if title:
            _say("트랙 이름을 적지 않는 세션이라 「트랙」 줄을 남기지 않는다")
        return command
    folder, tool = shlex.quote(vals["cwd"]), "python3 " + shlex.quote(str(LIB / "track_file.py"))
    write = f"__cho_p=$({tool} open {folder} {shlex.quote(vals['track'])})"
    command = command.rstrip("\n")
    if not _can_follow(command):
        _say("설정의 틀 뒤에 글을 이을 수 없어서(끝의 & · ; · 주석이나, bash가 문법을 못 읽은 때), 열기에 실패해도 트랙 이름을 되돌리지 못하고 「트랙」 줄도 남기지 못한다")
        return f"{write} || :; {command}"
    log = ""
    if title:
        log = (f"elif [ $__cho_o = 1 ]; then python3 {shlex.quote(str(LIB / 'work_log.py'))} track {folder} {shlex.quote(vals['title'])} || :; "
               "else echo 'session_open: 트랙 이름을 못 적어 「트랙」 줄을 남기지 않았다' >&2; ")
    return (f"{write} && __cho_o=1 || __cho_o=0; {{ {command}; }} && __cho_r=0 || __cho_r=$?; "
            f'if [ $__cho_r != 0 ]; then {tool} back {folder} "$__cho_p" || :; {log}fi; (exit $__cho_r)')


def _render(args) -> int:
    vals = _parse_render(args)
    if vals is None:
        _say(USAGE)
        return 2
    cfg, rc = _load_template()
    if rc:
        return rc
    if vals["brief"] != NO_BRIEF:
        if vals["brief"] not in vals["prompt"]:
            _say(f"첫 입력에 지시문 경로가 없다({vals['brief']}) — 명령을 내지 않는다. --prompt 값에 --brief 와 같은 경로를 넣는다")
            return 3
        if not _brief_ok(vals["brief"], vals["name"]):
            return 3
        vals["prompt"] += f" 먼저 {COMMON}도 통째로 읽는다"
    if not _gate_ok(vals):
        return 4
    print(_with_track(vals, SLOT_RE.sub(lambda m: shlex.quote(vals[m.group(1)]), cfg["command"])))
    _note_long_track(cfg, vals["track"])
    return 0


def _show(args) -> int:
    if args:
        _say(USAGE)
        return 2
    cfg, rc = _load_template()
    if rc:
        return rc
    print(cfg["command"])
    return 0


def _set(args) -> int:
    if len(args) != 1:
        _say(USAGE)
        return 2
    tpl = args[0]
    why = _check(tpl)
    if why:
        _say(f"받은 틀이 틀렸다: {why}")
        return 2
    path = _config_path()
    cfg, state = _read(path)
    if state == "broken":
        _say(f"설정 파일이 깨졌다({path}) — 덮지 않는다. 손으로 고친다")
        return 1
    if state == "missing":
        cfg = {}
    elif not _blank(cfg.get("command")):
        _say(f"command 가 이미 있다({path}) — 덮지 않는다")
        return 1
    cfg["command"] = tpl
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
            os.replace(tmp, path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
    except OSError as e:
        _say(f"쓸 수 없다({path}): {e}")
        return 1
    return 0


def main(argv) -> int:
    cmds = {"render": _render, "show": _show, "set": _set}
    if not argv or argv[0] not in cmds:
        _say(USAGE)
        return 2
    return cmds[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
