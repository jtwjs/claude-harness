#!/usr/bin/env python3
"""있는 eval 답을 에이전트를 다시 돌리지 않고 확정 기준으로 다시 채점한다(docs/slim-2026-12-06 「다시 채점 스크립트」).

사용: python3 evals/rescore-2026-12-06/rescore.py --results <원자료 json> --criteria <criteria.json> --out <결과 json>
      [--limit N] [--max-cost USD] [--votes N] [--model 이름]

- 답 순서: 원자료 cases 순서 → with · without → 회차. criteria.json에 없는 case는 건너뛴다(표준 오류에 한 줄).
- 답마다 채점 호출을 --votes 번 한다. 호출은 임시 폴더에서 `claude -p --safe-mode --tools ""`, 입력은 표준 입력.
- 기준 판정 = 쓴 표 가운데 과반. 쓴 표가 둘 미만이거나 같으면 null. 군더더기 = 쓴 표 값의 가운데 값(짝수면 작은 쪽).
- 다음 호출 전에 「합 + 지금까지 호출 평균(첫 호출 전 0.002)」이 --max-cost를 넘으면 멈추고 그때까지 결과를 쓴다.
- 결과 json에 답 원문(final)은 싣지 않는다. 표마다 채점 출력 앞 200자만 싣는다.
- 종료: 0 다 끝남 · 3 비용으로 멈춤 · 2 인자 · 파일 오류.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

EVALS = Path(__file__).resolve().parent.parent
FIRST_CALL_GUESS = 0.002
ARMS = ("with", "without")
CRIT_LINE = re.compile(r"^c(\d+):\s*(PASS|FAIL)", re.M)
WASTE_LINE = re.compile(r"^waste:\s*(\d+)", re.M)

INSTRUCTION = """너는 채점하는 사람이다. 아래 「과제 지문」을 받은 도구가 쓴 「답」을 「기준」마다 따로 판정한다.
기준 문장이 정한 대로만 판정한다. 기준에 없는 것으로 점수를 주거나 깎지 않는다.
「군더더기 질문」은 그 규칙대로 세어 정수 하나로 적는다.
출력은 `c1: PASS` 또는 `c1: FAIL` 꼴 줄을 기준 수만큼(c1부터 차례로) 쓰고, 마지막 줄에 `waste: <정수>`를 쓴다. 다른 말은 쓰지 않는다."""


def fail(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as e:
        fail("파일을 못 읽음: %s (%s)" % (path, e))


def prompt_body(case):
    path = EVALS / case / "prompt.md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        fail("과제 지문을 못 읽음: %s (%s)" % (path, e))
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is not None:
            lines = lines[end + 1:]
    return "\n".join(lines).strip()


def grader_input(body, criteria, waste_rule, final):
    numbered = "\n".join("%d. %s" % (i, c) for i, c in enumerate(criteria, 1))
    return "\n\n".join([
        INSTRUCTION,
        "## 과제 지문\n\n" + body,
        "## 기준\n\n" + numbered,
        "## 군더더기 질문\n\n" + waste_rule,
        "## 답\n\n" + (final or ""),
    ]) + "\n"


def call_grader(text, model):
    """(result 글 또는 None, 비용). 실패한 호출은 비용 0으로 센다."""
    cmd = ["claude", "-p", "--safe-mode", "--tools", "", "--model", model, "--output-format", "json"]
    try:
        proc = subprocess.run(cmd, input=text, cwd=tempfile.mkdtemp(prefix="rescore-"),
                              capture_output=True, text=True, timeout=180)
    except (subprocess.TimeoutExpired, OSError):
        return None, 0.0
    if proc.returncode != 0:
        return None, 0.0
    try:
        data = json.loads(proc.stdout)
    except ValueError:
        return None, 0.0
    if not isinstance(data, dict):
        return None, 0.0
    cost = data.get("total_cost_usd")
    cost = float(cost) if isinstance(cost, (int, float)) else 0.0
    result = data.get("result")
    return (result if isinstance(result, str) else None), cost


def read_vote(result, n):
    """기준 n개가 다 읽히고 waste가 있으면 ([bool]*n, waste), 아니면 (None, None)."""
    if result is None:
        return None, None
    found = {}
    for num, word in CRIT_LINE.findall(result):
        found.setdefault(int(num), word == "PASS")
    waste = WASTE_LINE.findall(result)
    if not waste or any(i not in found for i in range(1, n + 1)):
        return None, None
    return [found[i] for i in range(1, n + 1)], int(waste[-1])


def verdict_of(votes, n):
    used = [v for v in votes if v["c"] is not None]
    verdict = []
    for i in range(n):
        yes = sum(1 for v in used if v["c"][i])
        no = len(used) - yes
        if len(used) < 2 or yes == no:
            verdict.append(None)
        else:
            verdict.append(yes > no)
    wastes = sorted(v["waste"] for v in used)
    waste = wastes[(len(wastes) - 1) // 2] if wastes else None
    return verdict, waste


def answers_in_order(results, criteria):
    for case in results.get("cases") or []:
        name = case.get("name")
        if name not in criteria:
            print("건너뜀: criteria.json에 없는 case %s" % name, file=sys.stderr)
            continue
        arms = case.get("arms") or {}
        for arm in ARMS:
            for run in arms.get(arm) or []:
                yield name, arm, run


def print_table(answers, criteria):
    by_case = {}
    for a in answers:
        by_case.setdefault(a["case"], []).append(a)
    for case, rows in by_case.items():
        print(case)
        for i in range(len(criteria[case]["criteria"])):
            cells = []
            for arm, label in (("with", "있음"), ("without", "없음")):
                judged = [r["verdict"][i] for r in rows if r["arm"] == arm and r["verdict"][i] is not None]
                cells.append("%s %d/%d" % (label, sum(1 for j in judged if j), len(judged)))
            print("c%d  %s  %s" % (i + 1, cells[0], cells[1]))
        cells = []
        for arm, label in (("with", "있음"), ("without", "없음")):
            ws = [r["waste"] for r in rows if r["arm"] == arm and r["waste"] is not None]
            cells.append("%s 평균 %s" % (label, ("%.2f" % (sum(ws) / len(ws))) if ws else "-"))
        print("waste  %s  %s" % (cells[0], cells[1]))


def main():
    ap = argparse.ArgumentParser(description="있는 eval 답을 확정 기준으로 다시 채점한다")
    ap.add_argument("--results", required=True)
    ap.add_argument("--criteria", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--max-cost", type=float, default=0.25)
    ap.add_argument("--votes", type=int, default=3)
    ap.add_argument("--model", default="claude-haiku-5-5")
    try:
        args = ap.parse_args()
    except SystemExit as e:
        sys.exit(2 if e.code else 0)
    if args.votes < 1 or (args.limit is not None and args.limit < 0):
        fail("--votes는 1 이상, --limit는 0 이상이어야 한다")

    results = load_json(args.results)
    criteria = load_json(args.criteria)
    if not isinstance(results, dict) or not isinstance(criteria, dict):
        fail("원자료와 criteria.json은 JSON 객체여야 한다")
    for name, spec in criteria.items():
        if not isinstance(spec, dict) or not isinstance(spec.get("criteria"), list) or not spec["criteria"] \
                or not isinstance(spec.get("waste"), str):
            fail("criteria.json 꼴이 틀림: %s" % name)

    todo = list(answers_in_order(results, criteria))
    if args.limit is not None:
        todo = todo[:args.limit]

    total = 0.0
    calls = 0
    stopped = False
    answers = []
    bodies = {}
    for name, arm, run in todo:
        spec = criteria[name]
        n = len(spec["criteria"])
        if name not in bodies:
            bodies[name] = prompt_body(name)
        text = grader_input(bodies[name], spec["criteria"], spec["waste"], run.get("final"))
        votes = []
        for _ in range(args.votes):
            avg = (total / calls) if calls else FIRST_CALL_GUESS
            if total + avg > args.max_cost:
                stopped = True
                break
            result, cost = call_grader(text, args.model)
            calls += 1
            total += cost
            c, waste = read_vote(result, n)
            votes.append({"c": c, "waste": waste, "costUsd": cost, "head": (result or "")[:200]})
        if votes:
            verdict, waste = verdict_of(votes, n)
            answers.append({"case": name, "arm": arm, "run": run.get("run"),
                            "votes": votes, "verdict": verdict, "waste": waste})
        if stopped:
            break

    out = {"model": args.model, "votes": args.votes, "maxCost": args.max_cost, "costUsd": round(total, 6),
           "stoppedByCost": stopped, "answers": answers}
    try:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    except OSError as e:
        fail("결과를 못 씀: %s (%s)" % (args.out, e))

    print_table(answers, criteria)
    print("합계 비용 $%.4f" % total)
    if stopped:
        print("비용 상한 $%.4f에 닿아 멈춤" % args.max_cost, file=sys.stderr)
        sys.exit(3)
    sys.exit(0)


if __name__ == "__main__":
    main()
