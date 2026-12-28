#!/usr/bin/env python3
"""증거 검사 — 브리프의 전이표에 있는 상태마다 구현 화면의 캡처가 있나, 고칠 것이 남은 채 통과했나.

화면 대조에서 회차마다 두 번 부른다(design-reconcile.md). `결과:` 줄이 없으면 캡처만, 있으면 남은 🔴와 넘침도 본다.

  python3 capture_check.py <브리프> <증거 표>

브리프에서 읽는 꼴
  화면 크기: 390 · 1440
  ### 전이표: <화면>        아래 표 하나의 첫 열이 상태. 나머지 채운 칸이 모두 「해당 없음」으로 시작하는 행은 뺀다
  전이표 없음: <이유>       표 대신 쓴다. 이어서 `상태: 정상 · 로딩`
  한계 데이터 없음: <까닭>   화면마다 하나 더 세는 「한계 데이터」 행을 뺀다
증거 표 파일에서 읽는 꼴
  찍은 커밋: <sha>
  | 화면 | 상태 | 크기 | 캡처 | 넘침(px) |          캡처 경로는 이 파일의 폴더 기준. 못 찍었으면 `못 찍음: <까닭>`
  | 화면·상태 | 항목 | 시안 | 구현 | 판정 | 방향 |
  결과: 통과 · 미확인 · 고칠 것 남음 가운데 하나

못 잡는 것: 다른 상태를 찍은 캡처 · 한 픽셀만 다른 같은 화면 · 전이표 제목이 아예 없는 화면 · 다시 찍지 않고 커밋만 고쳐 적은 것 ·
통과한 뒤 바뀐 코드 · .gitignore에 든 파일의 변경 · 페이지가 아니라 안쪽 상자가 통째로 스크롤하는 화면의 넘침 ·
코드 블록과 주석 안의 표 · 이미지가 아닌 파일을 적은 캡처 칸 · `결과:` 줄이 둘일 때 둘째 줄 ·
통째로 백틱에 싸인 끊긴 행 · 표 바로 아래의 | 없는 줄 · 한 줄에 열고 닫는 코드 블록 표시 둘 사이의 글. 그래서 읽은 상태를 늘 찍는다. 브리프와 견준다.
종료 코드: 0 다 있고 고칠 것 없음 · 1 빠짐 · 못 찍음 · 옛 캡처 · 고칠 것이 남은 결과 · 2 모름(못 읽음 · 꼴이 어긋난 표 · 0행 · git 오류)
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

LIMIT = "한계 데이터"
SKIP_DIRS = ("docs/", "phases/", ".claude/")
RESULTS = ("통과", "미확인", "고칠 것 남음")
NOT_TO_FIX = ("코드 → 디자인", "토큰")
PIPE = re.compile(r"(?<!\\)\|")
RULE = re.compile(r"\|?[\s:|-]*-[\s:|-]*")


class Unknown(Exception):
    pass


def norm(text: str) -> str:
    return " ".join(re.sub(r"[`*]", "", text).split())


def split_row(line: str) -> list:
    return [c.replace("\\|", "|").strip() for c in PIPE.split(re.sub(r"^\||(?<!\\)\|$", "", line.strip()))]


def visible_lines(path: Path) -> list:
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise Unknown(f"{path}를 못 읽었다: {e}")
    out, fence = [], False
    for line in re.sub(r"<!--.*?-->", "", raw, flags=re.S).split("\n"):
        if re.match(r"\s*(```|~~~)", line):
            fence = not fence
        elif not fence:
            out.append(line.strip())
    if fence:
        raise Unknown(f"{path}: 코드 블록을 닫는 줄이 없다. 그 뒤를 못 읽는다")
    return out


def tables(lines: list) -> list:
    """[(머리 칸들, [행 칸들, …]), …]. 표에 못 넣은 표 줄은 버리지 않고 모름으로 낸다."""
    found, i = [], 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and RULE.fullmatch(lines[i + 1]):
            head, rows, i = [norm(c) for c in split_row(lines[i])], [], i + 2
            while i < len(lines) and PIPE.search(lines[i]):
                rows.append(split_row(lines[i]))
                if len(rows[-1]) != len(head):
                    raise Unknown(f"표의 칸 수가 머리와 다르다(칸 안의 |는 \\|로 쓴다): {lines[i]}")
                i += 1
            found.append((head, rows))
        elif PIPE.search(re.sub(r"`[^`]*`", "", lines[i])):
            raise Unknown(f"머리 없는 표 줄이다. 표 안에 빈 줄이나 다른 글이 끼었나 본다. 표가 아닌 글이면 | 대신 ·를 쓴다: {lines[i]}")
        else:
            i += 1
    return found


def field(lines: list, name: str):
    """`이름: 값` 줄의 값. 줄이 없으면 None. 목록 표시와 굵은 글씨는 뗀다."""
    for line in lines:
        m = re.match(r"(?:[-*]\s+)?" + re.escape(name) + r"\s*:\s*(.*)$", re.sub(r"[`*]{1,2}(?=\S)|(?<=\S)[`*]{1,2}", "", line))
        if m:
            return m[1].strip()
    return None


def items(value) -> list:
    return [x for x in (norm(p) for p in re.split(r"[·,]", value or "")) if x]


def wanted(path: Path):
    """있어야 할 (화면, 상태, 크기) 목록 · 크기 목록 · 뺀 행의 이름. 한계 데이터의 크기는 None(아무 크기나 하나)."""
    lines = visible_lines(path)
    sizes = items(field(lines, "화면 크기"))
    if not sizes:
        raise Unknown("브리프에 `화면 크기: <크기> · <크기>` 줄이 없다")
    sections, depth = [], 6
    for line in lines:
        head = re.match(r"(#+)\s+(.*)$", line)
        m = head and re.match(r"전이표\s*:\s*(.+)$", norm(head[2]))
        if m or head and len(head[1]) <= depth:
            sections.append((m[1] if m else None, []))
            depth = len(head[1]) if m else 6
        elif sections:
            sections[-1][1].append(line)
    want, left_out = [], []
    for screen, body in sections:
        if screen is None:
            continue
        found = tables(body)
        if len(found) > 1:
            raise Unknown(f"{screen}: 전이표 아래에 표가 둘 이상이다. 상태를 표 하나에 모은다")
        if found and field(body, "전이표 없음") is not None:
            raise Unknown(f"{screen}: 전이표와 `전이표 없음`이 같이 있다. 하나만 남긴다")
        if found:
            states = []
            for row in found[0][1]:
                state, rest = norm(row[0]), [norm(c) for c in row[1:] if norm(c) not in ("", "-", "—")]
                if not state:
                    raise Unknown(f"{screen}: 전이표에 상태 이름이 빈 행이 있다")
                if rest and all(c.startswith("해당 없음") for c in rest):
                    left_out.append(f"{screen} · {state}")
                else:
                    states.append(state)
        elif field(body, "전이표 없음"):
            states = items(field(body, "상태"))
        else:
            raise Unknown(f"{screen}: 전이표도 `전이표 없음: <이유>`도 없다")
        if not states:
            raise Unknown(f"{screen}: 셀 상태가 0개다")
        want += [(screen, s, size) for s in states for size in sizes]
        if LIMIT not in states and not field(body, "한계 데이터 없음"):
            want.append((screen, LIMIT, None))
    if not want:
        raise Unknown("브리프에서 `### 전이표: <화면>`을 못 찾았다")
    return list(dict.fromkeys(want)), left_out


def pick(found: list, *names) -> list:
    """머리에 그 열이 모두 있는 표의 행을 {열: 칸}으로."""
    rows = []
    for head, body in found:
        if all(n in head for n in names):
            rows += [dict(zip(head, r)) for r in body]
    return rows


def has_table(found: list, *names) -> bool:
    return any(all(n in head for n in names) for head, _ in found)


def image_path(cell: str) -> str:
    m = re.search(r"\]\(<?([^)>]+)>?\)", cell)
    return (m[1] if m else cell.strip().strip("`")).strip()


def git(cwd: Path, *args) -> str:
    try:
        r = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd, capture_output=True, text=True)
    except OSError as e:
        raise Unknown(f"git을 못 돌렸다: {e}")
    if r.returncode:
        raise Unknown(f"git {args[0]}: {r.stderr.strip()}")
    return r.stdout


def changed_since(sha: str, near: Path) -> list:
    root = Path(git(near, "rev-parse", "--show-toplevel").strip())
    names = git(root, "diff", "--no-ext-diff", "--no-renames", "--name-only", "-z", sha, "--")
    names += git(root, "ls-files", "--others", "--exclude-standard", "-z")
    return sorted({n for n in names.split("\0") if n and not n.startswith(SKIP_DIRS)})


def label(key) -> str:
    return " · ".join(x for x in key if x)


def check(brief: Path, evidence: Path):
    want, left_out = wanted(brief)
    lines = visible_lines(evidence) if evidence.exists() else []
    found = tables(lines)
    columns = ("화면", "상태", "크기", "캡처", "넘침(px)")
    if found and not has_table(found, *columns):
        raise Unknown("증거 표의 머리가 `" + " | ".join(columns) + "`가 아니다")
    for head, rows in found:
        if not ("판정" in head and "방향" in head) and any("🔴" in c for row in rows for c in row):
            raise Unknown("`판정`과 `방향` 열이 없는 표에 🔴가 있다: " + " | ".join(head))
    shots = {}
    for row in pick(found, *columns):
        shots.setdefault((norm(row["화면"]), norm(row["상태"]), norm(row["크기"])), []).append(row)

    bad, unseen, wide, pictures, used = [], [], [], {}, set()
    for key in want:
        keys = [k for k in shots if k[:2] == key[:2]] if key[2] is None else [key]
        rows = [(k, r) for k in keys for r in shots.get(k, [])]
        used.update(keys)
        if not rows:
            bad.append(f"캡처 없음: {label(key)}")
        for k, row in rows:
            cell = norm(row["캡처"])
            if cell.startswith("못 찍음"):
                if re.match(r"못 찍음\s*:\s*\S", cell):
                    unseen.append(f"미확인: {label(k)} · {cell}")
                else:
                    bad.append(f"못 찍은 까닭 없음: {label(k)}")
                continue
            path = evidence.parent / image_path(row["캡처"])
            if not cell or not path.is_file():
                bad.append(f"캡처 파일 없음: {label(k)}")
                continue
            data = path.read_bytes()
            if not data:
                bad.append(f"빈 캡처 파일: {label(k)}")
                continue
            pictures.setdefault(hashlib.sha256(data).hexdigest(), []).append(label(k))
            over = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(?:px)?", norm(row["넘침(px)"]))
            if not over:
                bad.append(f"넘침 칸이 비었거나 숫자가 아니다: {label(k)}")
            elif float(over[1]) > 0:
                wide.append(f"가로로 넘침: {label(k)} · {over[1]}px")
    bad += ["같은 그림: " + " / ".join(names) for names in pictures.values() if len(names) > 1]

    if pictures:
        sha = norm(field(lines, "찍은 커밋") or "")
        if not re.fullmatch(r"[0-9a-f]{7,64}", sha):
            bad.append("`찍은 커밋: <sha>` 줄이 없다. 커밋한 뒤 다시 찍는다")
        else:
            changed = changed_since(sha, evidence.resolve().parent)
            if changed:
                more = f" 밖 {len(changed) - 5}개" if len(changed) > 5 else ""
                bad.append("옛 캡처: 찍은 뒤 바뀐 파일이 있다. 커밋하고 모두 다시 찍는다 · " + ", ".join(changed[:5]) + more)

    result, to_fix = field(lines, "결과"), []
    if result is None and has_table(found, "판정", "방향"):
        bad.append("판정 표가 있는데 `결과:` 줄이 없다")
    if result is not None:
        result = norm(result)
        if result not in RESULTS:
            raise Unknown("`결과:`는 " + " · ".join(RESULTS) + " 가운데 하나다")
        if not has_table(found, "판정", "방향"):
            raise Unknown("판정 표에 `판정`과 `방향` 열이 없다")
        judged = pick(found, "판정", "방향")
        if not judged:
            raise Unknown("판정 표에 행이 0개다")
        for row in judged:
            if "🔴" in row["판정"] and (norm(row["방향"]) not in NOT_TO_FIX or "접근성" in row.get("항목", "")):
                to_fix.append("고칠 🔴: " + " · ".join(norm(row.get(n, "")) for n in ("화면·상태", "항목")))
        to_fix += wide
        if result == "고칠 것 남음" and not to_fix:
            to_fix.append("결과가 「고칠 것 남음」이다")
    extra = [f"{label(k)} · 넘침 {norm(row['넘침(px)'])}" for k in shots if k not in used for row in shots[k]]
    return want, left_out, bad, unseen, to_fix, wide, result, extra


def main(argv: list) -> int:
    if len(argv) != 2:
        print("쓰는 법: capture_check.py <브리프> <증거 표>", file=sys.stderr)
        return 2
    try:
        want, left_out, bad, unseen, to_fix, wide, result, extra = check(*map(Path, argv))
    except (Unknown, OSError) as e:
        print(f"모름: {e}")
        return 2
    print(f"있어야 할 행 {len(want)}개 · 문제 {len(bad)}개 · 못 찍음 {len(unseen)}개 · 고칠 것 {len(to_fix)}개 · "
          + (f"결과 {result}" if result else "판정 앞"))
    for screen in dict.fromkeys(k[0] for k in want):
        print(f"읽은 상태: {screen} · " + " / ".join(dict.fromkeys(k[1] for k in want if k[0] == screen)))
    for line in bad + to_fix + unseen:
        print(f"✗ {line}")
    if result is None:
        for line in wide:
            print(f"알림: 판정 표에 🔴로 올린다 · {line}")
    for name in left_out:
        print(f"알림: 브리프의 `해당 없음`이라 세지 않았다 · {name}")
    for name in extra:
        print(f"알림: 브리프에 없는 행이다 · {name}")
    if bad:
        print("다음: 위 행을 고친 뒤 다시 돌린다. 못 찍으면 까닭을 적는다. 그 전에는 넘어가지 않는다")
    elif to_fix:
        print("다음: 고치고 커밋한 뒤 다시 찍는다. 「미확인」으로도 넘기지 못한다")
    elif unseen and result == "통과":
        print("다음: 못 찍은 상태가 있어 「통과」를 쓸 수 없다. 결과를 「미확인」으로 고친다")
    elif unseen:
        print("다음: 찍은 상태를 판정한다" if result is None else "다음: 「미확인」이다. 넘길지는 사람이 정한다")
    return 1 if bad or to_fix or unseen else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
