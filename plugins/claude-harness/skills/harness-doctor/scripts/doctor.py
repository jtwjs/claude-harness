#!/usr/bin/env python3
"""하네스 점검 — 깔린 하네스가 실제와 어긋난 곳을 찾아 검사마다 줄로 낸다. 고치지 않는다 (하네스 레포 ADR-122).

Usage:
    doctor.py [--model <모델 ID>]   # 지금 폴더의 레포를 본다. 모델 ID 는 덜기 점검(11)에만 쓴다

출력: 검사 줄 → 셈 한 줄 → 먼저 고칠 것 한 줄.
    검사 번호는 점검 스킬의 것이다. 다시 매기지 않는다. 훅과 이미 깔린 글이 이 번호를 부른다. 8 은 비어 있다.
    표시: 🔴 · ⚠️ · ✅ · 확인 못 함. 「해당 없음」은 볼 것이 없는 검사이고 「알림」은 알리기만 하는 줄이다.

이미 있는 스크립트의 판정은 여기에 다시 쓰지 않는다. 불러서 종료 코드와 낸 줄을 옮긴다.
불렀는데 약속한 꼴의 줄이 없으면(도중에 죽음 등) ✅ 로 내지 않고 「확인 못 함」으로 낸다.

Exit: 0 고칠 것 없음(「확인 못 함」이 있어도 0) · 1 🔴 나 ⚠️ 가 있음 · 2 하네스 없음이나 시작하지 못함
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import signal
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다

PLUGIN = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
TIMEOUT = 20   # 바깥 명령 하나의 제한(초)

RED, WARN, OK, UNKNOWN = "🔴", "⚠️", "✅", "확인 못 함"
NONE, NOTE = "해당 없음", "알림"   # 고칠 것으로 세지 않는다
UPGRADE = "harness-init 업그레이드 모드(§0)를 돌린다"
NO_SEAT = ("지휘 설정이 없다", "이 폴더는 지휘 자리가 아니다", "설정에 secondBrain 칸이 없다")   # seat_check.py 의 「건너뜀」 가운데 볼 것이 없는 것
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class Unknown(Exception):
    """확인할 수 없다. 글이 까닭이다."""


class Row(NamedTuple):
    mark: str
    no: str
    name: str
    text: str
    where: str = ""
    fix: str = ""
    detail: tuple = ()   # 부른 스크립트가 낸 줄 그대로


class Out(NamedTuple):
    code: int
    out: str
    err: str

    @property
    def lines(self) -> tuple:
        return tuple(self.out.splitlines())

    @property
    def said(self) -> tuple:
        """표준 출력에 이어 오류 출력까지."""
        return (*self.out.splitlines(), *self.err.splitlines())

    def why(self) -> str:
        """확인하지 못한 까닭 한 줄. 파이썬 오류는 마지막 줄에 까닭이 있다."""
        text = [x.strip() for x in (self.err or self.out).splitlines() if x.strip()]
        return f"종료 {self.code}" + (f" · {text[-1]}" if text else "")


class Ctx:
    """검사가 함께 쓰는 값."""

    def __init__(self, root: Path, model: str = ""):
        self.root, self.model = root, model
        self.config = root / ".claude" / "harness.json"
        self.broken = ""   # harness.json 을 못 읽은 까닭
        self._harness: dict = {}
        if not self.config.exists():
            return
        try:
            data = json.loads(self.config.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("맨 위가 객체가 아니다")
            self._harness = data
        except (OSError, ValueError, RecursionError) as e:
            self.broken = one_line(e)

    @property
    def harness(self) -> dict:
        if self.broken:
            raise Unknown("harness.json 을 못 읽어 견줄 값이 없음")
        return self._harness


def one_line(text) -> str:
    return " ".join(str(text).split())


def run(cmd, timeout=TIMEOUT, cwd=None) -> Out:
    """바깥 명령은 모두 여기로 부른다. 시간을 넘기면 자식까지 끝낸다. 자식이 출력을 붙들고 있으면 계속 기다리게 된다."""
    cmd = [str(c) for c in cmd]
    try:
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             encoding="utf-8", errors="replace", start_new_session=True,
                             env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    except OSError as e:
        raise Unknown(f"명령을 못 부름: {cmd[0]} ({e.strerror or e})")
    done = False
    try:
        out, err = p.communicate(timeout=timeout)
        done = True
    except subprocess.TimeoutExpired:
        raise Unknown(f"{timeout}초 넘김. 직접 돌릴 명령: {shlex.join(cmd)}")
    finally:
        if not done:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            p.wait()
    return Out(p.returncode, out, err)


def script(ctx: Ctx, path: Path, *args) -> Out:
    return run([sys.executable, path, *args], cwd=ctx.root)


# ── 검사 ─────────────────────────────────────────────────

def check_config(ctx):
    """0. harness.json 이 깨졌을 때만 부른다."""
    return [Row(RED, "0", "버전과 키 차이", f"harness.json 을 읽을 수 없다: {ctx.broken}", ".claude/harness.json", "JSON 을 고친다")]


def check_seat(ctx):
    no, name = "10", "지휘 자리 연결"
    r = script(ctx, PLUGIN / "skills/harness-init/scripts/seat_check.py", "links", ctx.root)
    if r.code == 0 and r.out.startswith("건너뜀"):
        why = one_line(r.out.partition(":")[2])
        if why not in NO_SEAT:   # 지휘 설정을 못 읽었다. 연결을 못 본 것이지 볼 것이 없는 것이 아니다
            raise Unknown(why)
        return [Row(NONE, no, name, why)]
    if r.code == 0 and r.lines:
        return [Row(OK, no, name, "끊긴 연결 없음", detail=r.said)]
    cut = sum(x.startswith(WARN) for x in r.lines)
    if r.code == 1 and cut:
        return [Row(WARN, no, name, f"끊긴 연결 {cut}개", fix="아래 줄에 적힌 「고칠 방법」대로 한다", detail=r.said)]
    raise Unknown(r.why())


def check_baseline(ctx):
    no, name = "11", "덜기 점검"
    r = script(ctx, HERE / "eval_baseline.py", "--root", ctx.root, "--", ctx.model or "모름")   # 볼 레포인지는 모델 ID 없이도 안다
    if r.code == 0 and r.out.startswith("해당 없음"):
        return [Row(NONE, no, name, one_line(r.out.partition(":")[2]))]
    if not ctx.model:
        raise Unknown("모델 ID 모름")
    if r.code == 0 and r.lines:
        return [Row(OK, no, name, one_line(r.out))]
    if r.code == 1 and r.out.startswith(WARN):
        return [Row(WARN, no, name, one_line(r.out[len(WARN):]), "evals/baseline.json",
                    "비용을 확인한 뒤 사람이 돌린다(하네스 레포 evals/README.md)")]
    raise Unknown(r.why())


def rule_blocks(lines, head):
    """head 로 시작하는 줄과 그 아래 들여 쓴 줄(「되돌릴 줄」 등)."""
    got, keep = [], False
    for x in lines:
        keep = x.startswith(head) or (keep and x[:1].isspace())
        if keep:
            got.append(x)
    return tuple(got)


def first_file(lines) -> str:
    m = re.match(r"(?:오류|알림) (\S+\.md(?::\d+)?)", lines[0])
    return m.group(1) if m else ""


def rules_check(ctx, no, name):
    r = script(ctx, PLUGIN / "scripts/rule_index.py", "--root", ctx.root, "check")
    total = re.match(r"규칙 (\d+)개 · 오류 (\d+) · 알림 (\d+)$", r.lines[-1]) if r.lines else None
    if r.code not in (0, 1) or not total:
        raise Unknown(r.why())
    count, errors, notes = map(int, total.groups())
    rows, extra = [], tuple(r.err.splitlines())
    if errors:
        lines = rule_blocks(r.lines, "오류 ")
        rows.append(Row(RED, no, name, f"오류 {errors}개", first_file(lines), "아래 줄마다 규칙 파일을 고친다", lines))
    if notes:
        lines = rule_blocks(r.lines, "알림 ")
        rows.append(Row(WARN, no, name, f"알림 {notes}개", first_file(lines), "아래 줄을 보고 고칠지 사용자가 정한다", lines))
    if not rows:
        rows.append(Row(OK, no, name, f"규칙 {count}개"))
    return [rows[0]._replace(detail=rows[0].detail + extra), *rows[1:]]


def rules_gaps(ctx, no, name):
    r = script(ctx, PLUGIN / "scripts/rule_index.py", "--root", ctx.root, "gaps")
    if r.code:
        raise Unknown(r.why())
    return [Row(NOTE, no, name, "확장자와 폴더마다 규칙이 닿는 파일 수" if r.lines else "스크립트가 낸 줄이 없음", detail=r.said)]


def rules_missing(ctx, no, name):
    r = script(ctx, PLUGIN / "scripts/rule_lay.py", "--root", ctx.root, "missing")
    if r.code or not r.lines:
        why = r.why()
        return [Row(UNKNOWN, no, name, why, detail=tuple(x for x in r.said if x.strip() not in why))]
    want = tuple(x for x in r.lines if x.startswith("권함 |"))
    rest = tuple(x for x in r.said if x not in want)
    if r.lines == ("빠진 것 없음",):
        return [Row(OK, no, name, "빠진 것 없음", detail=tuple(r.err.splitlines()))]
    rows = []
    if want:
        rows.append(Row(WARN, no, name, f"안 깔린 규칙 {len(want)}개", ".claude/rules", UPGRADE, want))
    if rest:
        rows.append(Row(NOTE, no, name, "일부러 뺀 것일 수 있는 규칙", detail=rest))
    return rows


def check_rules(ctx):
    """셋은 따로 돈다. 하나를 확인하지 못해도 나머지 둘의 줄은 낸다."""
    rows = []
    for name, fn in (("규칙 검사", rules_check), ("규칙이 안 닿는 곳", rules_gaps), ("빠진 표준 규칙", rules_missing)):
        rows += guarded("13", name, lambda c: fn(c, "13", name), ctx)
    return rows


def main_repo(ctx) -> Path:
    """본 레포(메인 워크트리). 자동 채점 훅이 점수를 여기에 쌓는다."""
    r = run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ctx.root)
    common = Path(r.out.strip())
    return common.parent if r.code == 0 and common.name == ".git" else ctx.root


def score_cells(data) -> tuple:
    """(총점, {칸: (이름, 점수)}). 꼴이 다르면 ValueError."""
    try:
        return data["total"] + 0, {k: (str(v["name"]), v["score"] + 0) for k, v in data["categories"].items()}
    except (AttributeError, KeyError, TypeError) as e:
        raise ValueError(f"점수 칸이 없거나 꼴이 다르다({type(e).__name__})")


def check_score(ctx):
    no, name, file = "14", "점수", "ai-readiness-score.json"
    r = script(ctx, HERE / "score.py", ctx.root, "--quiet", "--json", "-")
    if r.code:
        raise Unknown(r.why())
    now, cells = score_cells(json.loads(r.out))
    main = main_repo(ctx)
    try:
        reports = main / ".claude" / "reports"
        dates = sorted(d.name for d in reports.iterdir()
                       if DATE.fullmatch(d.name) and (d / file).is_file()) if reports.is_dir() else []
        if not dates:
            return [Row(NOTE, no, name, f"지금 {now}점 · 견줄 점수 없음")]
        before, old = score_cells(json.loads((reports / dates[-1] / file).read_text(encoding="utf-8")))
    except (OSError, ValueError, RecursionError) as e:
        return [Row(NOTE, no, name, f"지금 {now}점 · 앞 점수를 못 읽음: {one_line(e)}")]
    text = f"지금 {now}점 · 앞 점수 {before}점({dates[-1]})"
    if main.resolve() != ctx.root.resolve():
        text += " · 앞 점수는 본 레포에서 잼"
    if now >= before:
        return [Row(OK, no, name, text)]
    fell = [f"{k} {label} {old[k][1]}→{got}" for k, (label, got) in cells.items() if k in old and got < old[k][1]]
    return [Row(WARN, no, name, f"{text} · 떨어진 칸: {', '.join(fell) or '총점만'}",
                fix="떨어진 칸의 문서가 코드를 따라왔는지 본다")]


CHECKS = [   # 번호 차례
    ("10", "지휘 자리 연결", check_seat),
    ("11", "덜기 점검", check_baseline),
    ("13", "규칙 검사", check_rules),
    ("14", "점수", check_score),
]


# ── 돌리고 내기 ──────────────────────────────────────────

def guarded(no, name, fn, ctx) -> list:
    """검사 하나의 오류가 다른 검사를 멈추지 않게 한다."""
    try:
        return fn(ctx) or [Row(UNKNOWN, no, name, "검사가 결과를 내지 않음")]
    except Unknown as e:
        return [Row(UNKNOWN, no, name, one_line(e))]
    except Exception as e:
        return [Row(UNKNOWN, no, name, f"검사가 오류로 끝남: {type(e).__name__} {one_line(e)}")]


def head_line(row: Row) -> str:
    return (f"{row.mark} {row.no} {row.name} — {one_line(row.text)}" + (f" ({row.where})" if row.where else "")
            + (f" · 고치는 법: {row.fix}" if row.fix else ""))


def count_marks(rows) -> dict:
    return {m: sum(r.mark == m for r in rows) for m in (RED, WARN, OK, UNKNOWN, NONE)}


def first_fix(rows):
    return next((r for m in (RED, WARN) for r in rows if r.mark == m), None)


def report(checks, ctx) -> int:
    rows = [r for no, name, fn in checks for r in guarded(no, name, fn, ctx)]
    for r in rows:
        print(head_line(r))
        for x in r.detail:
            print("    " + x)
    counts, first = count_marks(rows), first_fix(rows)
    print(f"검사 {len(checks)}개 · " + " · ".join(f"{m} {n}" for m, n in counts.items()))
    print("먼저 고칠 것: " + (head_line(first) if first else "없음")
          + (f" · 확인 못 함 {counts[UNKNOWN]}개" if counts[UNKNOWN] else ""))
    return 1 if first else 0


def find_root() -> Path:
    try:
        r = run(["git", "rev-parse", "--show-toplevel"])
    except Unknown:   # git 이 없다
        return Path.cwd()
    return Path(r.out.strip()) if r.code == 0 and r.out.strip() else Path.cwd()


def main() -> int:
    ap = argparse.ArgumentParser(prog="doctor.py", description="하네스 점검. 고치지 않는다")
    ap.add_argument("--model", default="", help="지금 모델 ID. 덜기 점검에만 쓴다")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        ctx = Ctx(find_root(), args.model.strip())
        if ctx.config.exists():
            return report([("0", "버전과 키 차이", check_config), *CHECKS] if ctx.broken else CHECKS, ctx)
        seat = [c for c in CHECKS if c[2] is check_seat]
        if script(ctx, PLUGIN / "hooks/lib/conductor.py", "is-seat", ctx.root).code == 0:
            print("지휘 자리라 연결만 본다. .claude/harness.json 이 없어 나머지 검사는 보지 않았다")
            return report(seat, ctx)
        why = guarded(*seat[0], ctx)[0]
        print(f"하네스 없음: .claude/harness.json 이 없다 ({ctx.root}) · 지휘 자리 연결: {why.mark}, {why.text}")
        return 2
    except (Unknown, OSError) as e:
        print(f"시작하지 못함: {one_line(e)}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
