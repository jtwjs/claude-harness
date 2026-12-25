"""점검 결과 화면 — doctor.py 의 결과 목록을 HTML 한 장으로 바꾼다 (하네스 레포 ADR-122).

파일을 쓰지 않고 글만 돌려준다. 셈과 먼저 고칠 것은 doctor.py 가 구한 값을 그대로 쓴다.
레포에서 온 글자는 모두 esc 를 거친다. 바깥 글꼴 · 스크립트 · 그림을 부르지 않는다.
"""
from __future__ import annotations

from html import escape as esc

TONE = {"🔴": "red", "⚠️": "amber", "확인 못 함": "blue", "✅": "green", "알림": "gray", "해당 없음": "gray"}   # 차례가 화면에 놓는 차례다
OPEN = ("🔴", "⚠️", "확인 못 함")   # 칸을 나눠 크게 보인다. 나머지는 한 줄로 보인다

CSS = """
:root { color-scheme: light dark; --bg: #fafafa; --surface: #fff; --border: #e5e7eb; --text: #0f172a; --text-2: #475569;
  --grid: #e8edf3; --bar: #2563eb; --red: #b91c1c; --amber: #a14a06; --blue: #1d4ed8; --green: #15803d; --gray: #475569;
  --red-soft: #fee2e2; --amber-soft: #fef3c7; --blue-soft: #e0eaff; --green-soft: #dcfce7; --gray-soft: #eef2f6; }
@media (prefers-color-scheme: dark) { :root { --bg: #0d1117; --surface: #161b22; --border: #30363d; --text: #e6edf3; --text-2: #a9b4c0;
  --grid: #2a313a; --bar: #6ea8fe; --red: #ff9b94; --amber: #f3be5b; --blue: #9cc2ff; --green: #74d68c; --gray: #b4bfca;
  --red-soft: #4a1d1f; --amber-soft: #423011; --blue-soft: #1b2f52; --green-soft: #143620; --gray-soft: #252c35; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--text); font: 15px/1.6 -apple-system, system-ui, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  overflow-wrap: anywhere; word-break: keep-all; }
main { max-width: 880px; margin: 0 auto; padding: 24px 16px 56px; }
header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 4px 16px; margin-bottom: 16px; }
h1 { font-size: 17px; margin: 0; } h2 { font-size: 16px; margin: 32px 0 10px; } p { margin: 0; }
header span, .sub, dt, .no { color: var(--text-2); }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; }
.red { --tone: var(--red); --soft: var(--red-soft); } .amber { --tone: var(--amber); --soft: var(--amber-soft); }
.blue { --tone: var(--blue); --soft: var(--blue-soft); } .green { --tone: var(--green); --soft: var(--green-soft); }
.gray { --tone: var(--gray); --soft: var(--gray-soft); }
.mark { display: inline-block; background: var(--soft); color: var(--tone); border-radius: 6px; padding: 0 8px; font-size: 13px; font-weight: 600; white-space: nowrap; }
.first { border: 2px solid var(--tone); padding: 20px 22px; }
.first h2 { margin: 0 0 10px; font-size: 14px; color: var(--text-2); }
.first .what { font-size: 25px; line-height: 1.4; font-weight: 700; margin: 8px 0 14px; }
.first dl { font-size: 17px; }
.first ul { margin: 6px 0 0; padding: 0; list-style: none; } .first li { padding: 7px 0; border-top: 1px solid var(--border); }
dl { display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 4px 14px; margin: 0; } dd { margin: 0; }
code, .detail { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: .92em; word-break: normal; }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 12px; }
.big { font-size: 30px; font-weight: 700; line-height: 1.3; font-variant-numeric: tabular-nums; } .big small { font-size: 16px; font-weight: 400; color: var(--text-2); }
.counts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; } .counts .mark { font-size: 15px; padding: 4px 12px; }
.row { margin-bottom: 8px; border-left: 4px solid var(--tone); padding: 12px 16px; }
.row .what { margin: 6px 0; } .row dl { font-size: 14px; }
.small { padding: 4px 18px; }
.line { display: grid; grid-template-columns: 76px 170px minmax(0, 1fr); gap: 2px 12px; padding: 7px 0; font-size: 14px; }
.line + .line { border-top: 1px solid var(--border); }
summary { cursor: pointer; color: var(--text-2); font-size: 13px; margin-top: 6px; }
.detail { white-space: pre-wrap; margin: 6px 0 0; padding: 10px 12px; background: var(--bg); border-radius: 6px; font-size: 12.5px; overflow-wrap: anywhere; }
.cell { display: grid; grid-template-columns: minmax(0, 290px) minmax(60px, 1fr) 64px; gap: 12px; align-items: center; padding: 5px 0; font-size: 14px; }
.cell b { text-align: right; font-variant-numeric: tabular-nums; }
.bar { height: 10px; border-radius: 4px; background: var(--grid); overflow: hidden; } .bar span { display: block; height: 100%; background: var(--bar); }
@media (max-width: 560px) { .pair { grid-template-columns: 1fr; } .first .what { font-size: 21px; } .line { grid-template-columns: 76px minmax(0, 1fr); }
  .line .said { grid-column: 1 / -1; } .cell { grid-template-columns: minmax(0, 1fr) 64px; } .cell .bar { grid-column: 1 / -1; grid-row: 2; } }
"""


def mark(row_mark, count=None) -> str:
    return f'<span class="mark">{esc(row_mark)}{"" if count is None else f" {count}"}</span>'


def facts(row) -> str:
    """자리와 고치는 법. 없는 칸은 뺀다."""
    cells = ((("자리", f"<code>{esc(row.where)}</code>") if row.where else None), (("고치는 법", esc(row.fix)) if row.fix else None))
    said = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in filter(None, cells))
    return f"<dl>{said}</dl>" if said else ""


def folded(row) -> str:
    if not row.detail:
        return ""
    return f'<details><summary>자세히 {len(row.detail)}줄</summary><div class="detail">{esc(chr(10).join(row.detail))}</div></details>'


def title(row) -> str:
    return f'<strong>{esc(row.name)}</strong> <span class="no">{esc(row.no)}번</span>'


def first_card(first, unknown) -> str:
    left = f'<p class="sub">확인 못 한 것이 {unknown}개 있다. 아래에 까닭이 있다.</p>' if unknown else ""
    if not first:
        return f'<section class="card first {"blue" if unknown else "green"}"><h2>먼저 고칠 것</h2><p class="what">없음</p>{left}</section>'
    top = first[0]
    if len(first) == 1:
        body = f'{mark(top.mark)} {title(top)}<p class="what">{esc(top.text)}</p>{facts(top)}'
    else:
        items = "".join(f"<li>{title(r)} {esc(r.text)}{f' <code>{esc(r.where)}</code>' if r.where else ''}</li>" for r in first)
        body = (f'{mark(top.mark)}<p class="what">{esc(top.fix)}</p>'
                f'<p class="sub">고치는 법이 같은 {esc(top.mark)} {len(first)}개</p><ul>{items}</ul>')
    return f'<section class="card first {TONE[top.mark]}"><h2>먼저 고칠 것</h2>{body}{left}</section>'


def score_cards(score) -> str:
    if not score:
        return '<div class="pair"><section class="card"><p class="sub">점수</p><p class="big">없음</p><p class="sub">채점하지 않았거나 못 했다</p></section></div>'
    if score.before is None:
        before = f'<p class="big">없음</p><p class="sub">{esc(score.note)}</p>'
    else:
        move = "떨어짐" if score.now < score.before else "오름" if score.now > score.before else "그대로"
        before = f'<p class="big">{score.before} <small>{esc(score.date)}</small></p><p>{move}</p>'
    return (f'<div class="pair"><section class="card"><p class="sub">점수</p><p class="big">{score.now} <small>/ 100</small></p></section>'
            f'<section class="card"><p class="sub">앞 점수</p>{before}</section></div>')


def result(row) -> str:
    if row.mark in OPEN:
        return (f'<section class="card row {TONE[row.mark]}">{mark(row.mark)} {title(row)}<p class="what">{esc(row.text)}</p>'
                f"{facts(row)}{folded(row)}</section>")
    where = f" <code>{esc(row.where)}</code>" if row.where else ""
    return (f'<div class="line {TONE[row.mark]}"><div>{mark(row.mark)}</div><div>{title(row)}</div>'
            f'<div class="said">{esc(row.text)}{where}{folded(row)}</div></div>')


def bars(score) -> str:
    if not score:
        return ""
    cells = "".join(f'<div class="cell"><span>{esc(key)} {esc(name)}</span><div class="bar"><span style="width:{min(100, 100 * got / top) if top else 0:.0f}%"></span></div>'
                    f"<b>{got}{f' / {top}' if top else ''}</b></div>" for key, (name, got, top) in score.cells.items())
    return f'<h2>점수 칸</h2><section class="card">{cells}</section>'


def render(repo_name, date, rows, first, counts, score) -> str:
    """rows 는 doctor.py 의 Row 목록, first 는 그 가운데 고른 묶음(없으면 빈 목록), score 는 Score 나 None. 다른 값을 새로 구하지 않는다."""
    order = list(TONE)
    rows = sorted(rows, key=lambda r: order.index(r.mark))
    tall = "".join(result(r) for r in rows if r.mark in OPEN)
    small = "".join(result(r) for r in rows if r.mark not in OPEN)
    name = esc(repo_name)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{name} 하네스 점검</title>
<style>{CSS}</style>
</head>
<body><main>
<header><h1>{name} 하네스 점검</h1><span>{esc(date)}</span></header>
{first_card(first, counts.get("확인 못 함", 0))}
{score_cards(score)}
<div class="counts">{"".join(f'<span class="{TONE[m]}">{mark(m, n)}</span>' for m, n in counts.items())}</div>
<h2>검사별 결과</h2>
{tall}
{f'<section class="card small">{small}</section>' if small else ""}
{bars(score)}
</main></body>
</html>
"""
