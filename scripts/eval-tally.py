#!/usr/bin/env python3
"""claude plugin eval --json 결과를 case · 쪽마다 센다(ADR-018 A1 ② 결과 + 실행 비용).

사용: python3 scripts/eval-tally.py <결과.json> [<결과.json> ...]
      python3 scripts/eval-tally.py --outcome --threshold <비율> <결과.json> [...]   # 결과 채점 묶음표(ADR-020)

- 턴 상한에 걸린 실행은 점수에서 빼고 「무효」로 따로 센다(error 에 max turns, 또는 통과 못 했고 turns >= maxTurns).
  turns 가 maxTurns 를 넘어도 error 가 없고 통과했으면 끝까지 답한 실행이라 유효로 센다(2026-11-26 첫 점검 실측).
- 그 밖의 error(사용량 한도 · API 오류)는 「오류」로 따로 세고 점수 · 비용 평균에서 뺀다 — 0점으로 섞이면 Δ가 깎인다.
- 유효 실행만으로 평균 점수와 Δ(있음 − 없음)를 낸다. 비용 · 턴 · 시간은 무효 실행까지 포함한 평균이다(돈은 이미 썼다).
- 비용은 실행의 costUsd에서 judgeCostUsd(llm 채점비)를 뺀 에이전트 비용이다(ADR-020 「설계 전에 확인한 것」).
- 출력: 탭 구분 case · 쪽 · 유효통과/유효 · 무효 · 평균점수 · 평균$ · 평균턴 · 평균초, case 마다 Δ 한 줄.

--outcome: case 이름으로 묶는다. 구간 `outcome-<skill>-*` → 스킬, 흐름 `outcome-flow-<단계>` → `flow-<단계>`. 여러 파일의 실행을 합친다.
  묶음마다 있음 통과/N · 없음 통과/N · D · 판정 · 발동 표시 · 늘 드는 비용을 낸다. 판정 식은 docs/outcome-eval-2026-11-26/RUNS.md
  「덜기 후보 문턱」이 정본이고, 문턱 비율은 --threshold로만 받는다(기본값 없음).
  - N = 유효 실행 × 점수에 드는 채점기 수. withOnly · scored false · type tool_used 채점기는 N과 통과 수에서 뺀다
  - D = 있음 통과 − 없음 통과. 판정: |D| ≤ t×N 「≈」, D < −t×N 「<」, D > t×N 「>」. ||D| − t×N| ≤ 1 이면 「경계」를 붙인다
  - 두 쪽 N이 다르면 통과율 차이로 같은 식을 쓴다(경계는 작은 쪽 N으로 환산). 한쪽 N이 0이면 판정하지 않는다(「-」)
  - 발동 표시 = 있음 쪽에서 withOnly 채점기(tool_used: Skill)가 통과한 실행 수 / 오류 아닌 실행 수
  - 늘 드는 비용 = scripts/always-on.py plugins/claude-harness 출력의 그 스킬 description 글자 수(흐름 · 못 찾음은 「-」)
"""
import argparse
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

MAX_TURNS_ERR = re.compile(r"max(imum)?[ _]?(number of )?turns", re.I)


def is_invalid(run, max_turns):
    if MAX_TURNS_ERR.search(run.get("error") or ""):
        return True
    return bool(max_turns) and not run.get("passed") and (run.get("turns") or 0) >= max_turns


def is_error(run):
    return bool(run.get("error")) and not MAX_TURNS_ERR.search(run.get("error") or "")


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def agent_cost(run):
    return (run.get("costUsd") or 0) - (run.get("judgeCostUsd") or 0)


def fmt(x, nd=2):
    return "-" if x is None else f"{x:.{nd}f}"


def tally(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    for case in data.get("cases", []):
        name, max_turns = case.get("name", "?"), case.get("maxTurns")
        scores = {}
        for arm in ("with", "without"):
            runs = (case.get("arms") or {}).get(arm)
            if runs is None:
                continue
            errors = [r for r in runs if is_error(r)]
            runs = [r for r in runs if not is_error(r)]
            valid = [r for r in runs if not is_invalid(r, max_turns)]
            passed = sum(1 for r in valid if r.get("passed"))
            score = mean([r.get("score", 0) for r in valid])
            scores[arm] = score
            print("\t".join([
                name, arm, f"{passed}/{len(valid)}", str(len(runs) - len(valid)), fmt(score),
                fmt(mean([agent_cost(r) for r in runs]), 3),
                fmt(mean([r.get("turns", 0) for r in runs]), 1),
                fmt(mean([r.get("durationSeconds") for r in runs if r.get("durationSeconds") is not None]), 0),
                str(len(errors)), path.rsplit("/", 1)[-1],
            ]))
        if scores.get("with") is not None and scores.get("without") is not None:
            print(f"{name}\tdelta\t{scores['with'] - scores['without']:+.2f}")


REPO = Path(__file__).resolve().parents[1]


def scored(g):
    return not g.get("withOnly") and g.get("scored") is not False and g.get("type") != "tool_used"


def always_on():
    try:
        out = subprocess.run([sys.executable, str(REPO / "scripts" / "always-on.py"), str(REPO / "plugins" / "claude-harness")],
                             capture_output=True, encoding="utf-8", timeout=30, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return {}
    return {p[1]: p[2] for p in (l.split("\t") for l in out.splitlines()) if len(p) == 3 and p[0] == "skill"}


def group_of(name, skills):
    if name.startswith("outcome-flow-"):
        return name[len("outcome-"):]
    if not name.startswith("outcome-"):
        return None
    rest = name[len("outcome-"):]
    hits = [s for s in skills if rest == s or rest.startswith(s + "-")]
    return max(hits, key=len) if hits else rest.split("-", 1)[0]


def verdict(pw, nw, po, no, t):
    if not nw or not no:
        return "-", "-"
    if nw == no:
        d, lim, n = pw - po, t * nw, nw
        shown = f"{d:+d}"
    else:
        d, lim, n = Fraction(pw, nw) - Fraction(po, no), Fraction(str(t)), min(nw, no)  # 율은 정확한 분수로 문턱과 비교한다
        shown = f"{float(d):+.2f}(율)"
    mark = "≈" if abs(d) <= lim else ("<" if d < 0 else ">")
    near = abs(abs(d) - lim) * (1 if nw == no else n) <= 1
    return shown, mark + (" 경계" if near else "")


def outcome(paths, t):
    skills = always_on()
    groups = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for case in data.get("cases", []):
            key = group_of(case.get("name", ""), skills)
            if key is None:
                continue
            g = groups.setdefault(key, {"with": [0, 0], "without": [0, 0], "fired": [0, 0]})
            for arm in ("with", "without"):
                runs = [r for r in (case.get("arms") or {}).get(arm) or [] if not is_error(r)]
                if arm == "with":
                    g["fired"][0] += sum(1 for r in runs if any(x.get("withOnly") and x.get("passed") for x in r.get("graders") or []))
                    g["fired"][1] += len(runs)
                for r in runs:
                    if is_invalid(r, case.get("maxTurns")):
                        continue
                    gs = [x for x in r.get("graders") or [] if scored(x)]
                    g[arm][0] += sum(1 for x in gs if x.get("passed"))
                    g[arm][1] += len(gs)
    print("group\twith_pass/N\twithout_pass/N\tD\tverdict\tfired\talways_on_chars")
    for key in sorted(groups):
        g = groups[key]
        (pw, nw), (po, no) = g["with"], g["without"]
        d, mark = verdict(pw, nw, po, no, t)
        print("\t".join([key, f"{pw}/{nw}", f"{po}/{no}", d, mark,
                         f"{g['fired'][0]}/{g['fired'][1]}", str(skills.get(key, "-"))]))


def main(argv):
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--outcome", action="store_true")
    ap.add_argument("--threshold", type=float)
    args = ap.parse_args(argv)
    if args.outcome:
        if args.threshold is None:
            print("--outcome 에는 --threshold <비율> 이 필요하다(RUNS.md 「덜기 후보 문턱」)", file=sys.stderr)
            return 2
        outcome(args.files, args.threshold)
        return 0
    print("case\tarm\tvalid_pass\tinvalid\tscore\tusd\tturns\tsec\terrors\tfile")
    for p in args.files:
        tally(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
