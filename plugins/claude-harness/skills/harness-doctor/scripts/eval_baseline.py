#!/usr/bin/env python3
"""덜기 점검 알림 판정. 기준점(evals/baseline.json)의 모델과 지금 모델이 다를 때만 한 줄 알림을 낸다. 하네스 레포 ADR-045.

Usage:
    eval_baseline.py <지금 모델 ID> [--root <레포 폴더>]   # --root 기본값은 지금 폴더
        0 같음 · 해당 없음(하네스 레포 표지 plugins/claude-harness/.claude-plugin/plugin.json 없음 · 기준점 파일 없음)
        1 ⚠️ 알림 한 줄
        2 확인 못 함(지금 모델 ID가 비어 있음 · 기준점 파일을 읽지 못함) · 인자 오류

    <root>/evals/baseline.json을 읽기만 한다. 파일을 쓰지 않고 네트워크를 쓰지 않는다.
    모델 ID는 앞뒤 공백과 끝의 [...] 꼬리(예: [1m])를 떼고 비교한다. 하네스 · Claude Code 버전 차이로는 알리지 않는다.
    칸이 여럿이면 날짜가 가장 늦은 칸만 비교한다(하네스 레포 ADR-045 D4). 날짜가 같으면 그 칸들을 다 비교한다.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SLOTS = ("fire", "outcome")
SUFFIX = re.compile(r"\[[^\]]*\]$")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def norm(model: str) -> str:
    return SUFFIX.sub("", model.strip()).strip()


def check(now: str, root: Path):
    if not (root / "plugins" / "claude-harness" / ".claude-plugin" / "plugin.json").is_file():
        return 0, "해당 없음: 하네스 레포가 아님 (plugins/claude-harness 없음)"
    current = norm(now)
    if not current:
        return 2, "확인 못 함: 지금 모델 ID가 비어 있음"
    path = root / "evals" / "baseline.json"
    if not path.is_file():
        return 0, "해당 없음: evals/baseline.json 없음 (하네스 레포에서만 본다)"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return 2, f"확인 못 함: evals/baseline.json을 JSON으로 읽지 못함 ({' '.join(str(e).splitlines())})"
    if not isinstance(data, dict):
        return 2, "확인 못 함: evals/baseline.json 최상위가 객체가 아님"
    filled = [(s, data[s]) for s in SLOTS if data.get(s) is not None]
    if not filled:
        return 2, "확인 못 함: fire · outcome 칸이 모두 비어 있음"
    models = []
    for slot, value in filled:
        model = value.get("model") if isinstance(value, dict) else None
        if not isinstance(model, str) or not norm(model):
            return 2, f"확인 못 함: {slot} 칸에 문자열 model이 없음"
        date = value.get("date")
        if not isinstance(date, str) or not DATE.fullmatch(date):
            return 2, f"확인 못 함: {slot} 칸에 date(YYYY-MM-DD)가 없음"
        models.append((slot, norm(model), date))
    latest = max(d for _, _, d in models)
    models = [(s, m) for s, m, d in models if d == latest]
    diff = [(s, m) for s, m in models if m != current]
    if not diff:
        return 0, f"같음: 기준점 모델 {models[0][1]}"
    base = " · ".join(f"{s} {m}" for s, m in diff)
    return 1, f"⚠️ 덜기 점검을 돌릴 때 — 기준점 {base} · 지금 {current}"


def main() -> int:
    p = argparse.ArgumentParser(description="덜기 점검 알림 판정 (하네스 레포 ADR-045)")
    p.add_argument("model", help="지금 모델 ID")
    p.add_argument("--root", default=".", help="레포 폴더 (기본: 지금 폴더)")
    args = p.parse_args()
    code, line = check(args.model, Path(args.root))
    print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
