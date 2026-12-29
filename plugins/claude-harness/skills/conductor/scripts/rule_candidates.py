#!/usr/bin/env python3
"""규칙 후보를 자리마다 읽어 낸다 (하네스 레포 ADR-134). 읽기만 한다. 잠금 파일도 캐시도 만들지 않는다.

Usage:
    rule_candidates.py [--repo <owner/name>] [--folder <레포 폴더>]    # 하나는 있어야 한다
        --repo      「허브의 표」와 「대기함」에서 이 레포의 후보를 읽는다. 대소문자를 가리지 않는다
        --folder    그 폴더의 「.claude/observations.md」를 읽는다. 레포의 하위 폴더를 주면 레포의 맨 위 폴더에서 읽는다

자리마다 머리 한 줄 `<자리>: <결과>`와 그 아래 `  - …` 줄들을 낸다. 한 자리를 못 읽어도 다른 자리는 읽는다.
까닭에는 세컨드브레인의 경로를 넣지 않는다.

허브의 표: 지휘 설정(conductor.json) secondBrain.hubFiles의 허브 파일과 같은 폴더에 있는 rule-candidates.md
    hubFiles    {"<owner/name>": "<허브 파일. secondBrain.path 기준 상대 경로, 확장자까지>"}
    표의 머리   | 번호 | 후보 | 이유 | PR | 답 | 답한 날과 까닭 |      답은 아직 · 보류 · 넣음 · 버림. 칸 안의 세로줄은 `\\|`로 쓴다
    이 레포의 줄은 PR 칸의 github.com/<owner>/<name>/pull/<번호>로 가른다. 다른 레포의 줄은 내지 않는다
    결과
        아직 N · 보류 N              줄마다 번호 · 답 · 문장 · 이유 · PR을 글자 그대로 낸다
        넣음 N · 버림 N              수만 낸다
        어느 레포인지 모름 N줄       PR 칸에 주소가 없다. 답이 아직 · 보류인 줄만 보인다
        꼴이 다른 줄 N개             칸 수 · 답 · 번호가 틀렸다. 줄을 그대로 보인다
        없음 (표 1개 · 줄 N개를 읽음)
    못 읽은 까닭
        설정 없음                    지휘 설정 · secondBrain(path까지) · hubFiles가 없다
        이 레포의 허브가 설정에 없음
        설정 값이 틀림               글자가 아님 · 절대 경로 · `..` · 링크를 지남
        경로가 틀림                  허브 파일이 없다
        표를 아직 안 만듦
        표의 머리가 다름
        못 읽음: <까닭>              표가 링크인 것도 여기 든다

대기함: secondBrain.queue의 「올림 대기」 줄에 있는 `규칙 후보: <문장> · 이유: … · PR: …` 칸. 줄의 꼴은 track_ledger.py 머리 글에 있다
    이 레포의 후보인지는 후보의 PR 주소로, 주소가 없으면 줄의 허브 링크를 hubFiles와 견줘 가른다(확장자는 있어도 없어도 같다).
    꼴이 다른 줄은 PR을 못 갈랐으니 글 속의 주소를 보지 않고 허브 링크로만 가른다
    반영됐는지는 같은 키의 「올림 반영」 줄이 있는지로 본다. 표의 이 레포 줄이나
    레포를 모르는 줄에 같은 문장이 있는 후보는 PR 주소로 가른다. 다른 레포의 줄과는 견주지 않는다
        그 줄들의 PR 칸에 후보의 PR 주소가 있다      이미 옮긴 그 후보다. 다시 내지 않는다
        없다                                         다른 PR에서 다시 나온 것이다. 「또 남」으로 낸다
        후보나 그 줄들 모두에 PR 주소가 없다         견줄 수 없다. 「PR 주소가 없어 못 견줌」으로 낸다
    문장은 글자가 같아야 같다. 낱말이 조금 다른 재등장은 「아직 안 옮김」 · 「옮겼다는데 허브에 없음」으로 나온다
    날짜가 secondBrain.queueSince보다 앞선 「올림 대기」 줄은 보지 않고 수만 낸다. 그날 줄과 날짜를 못 읽는 줄은 본다. 반영 줄은 날짜와
    상관없이 읽는다. queueSince가 없으면 모두 본다
    결과
        아직 안 옮김                 반영 줄이 없다
        옮겼다는데 허브에 없음       반영 줄은 있는데 표의 그 줄들에 같은 문장이 없다
        허브의 표를 못 읽어 견주지 못함
        또 남                        표에 같은 문장이 있는데 그 줄들의 PR 칸에 이 후보의 PR 주소가 없다. 줄 끝에 표의 그 줄들을
                                     `표의 N번 <답>`으로 낸다. 답이 넣음 · 버림인 줄도, 반영 줄이 있는 후보도 낸다.
                                     표의 그 줄 PR 칸에 이 주소가 적히면 그친다
        PR 주소가 없어 못 견줌       표에 같은 문장이 있는데 후보나 그 줄들 모두에 PR 주소가 없다. 옮긴 그 후보인지 또 난 것인지 모른다
        못 받음 N줄                  `규칙 후보: 못 받음`으로 적힌 줄. 키를 보인다. 「없음」이 아니다. 반영된 뒤에는 내지 않는다
        칸이 없음 N줄                줄에 규칙 후보 칸이 없다. 키를 보인다. 반영된 뒤에는 내지 않는다
        어느 레포인지 모름 N줄       맞는 레포가 없거나, 이 레포를 넣어 둘 이상이다. 못 받음 · 칸이 없음이면 그것도 같이 보인다
                                     또 남이나 못 견줌이었을 후보도 여기로 온다. 그 줄은 끝에 `표의 N번 <답>`이 붙는다
        꼴이 다른 줄 N개             칸은 있는데 문장 · 이유 · PR로 갈리지 않는다
        없음 (올림 대기 줄 N개를 읽음 · <queueSince> 앞의 M줄은 안 봄)      N은 안 본 줄까지 넣은 수다. M이 0이면 뒤 구절은 없다
        설정 없음 · 못 읽음: <까닭>

.claude/observations.md: 「규칙 후보」 절의 `- 규칙 후보: …` 줄. 목록 표시가 없어도 읽는다. 코드 울타리 안은 읽지 않는다
    결과: 후보 N · 꼴이 다른 줄 N개 · 없음 · 자리 없음(파일이나 절이 없다) · 못 읽음: <까닭>

종료 코드: 이 레포의 후보를 다 알 수 있었나로 가른다
    0   준 자리를 모두 읽었다. 없음 · 자리 없음 · 아직 안 옮김 · 옮겼다는데 허브에 없음 · 또 남 · PR 주소가 없어 못 견줌 · 글이 보이는 「어느 레포인지 모름」도 0이다
    1   못 읽은 자리가 있거나, 꼴이 다른 줄 · 못 받음 · 칸이 없음이 있다. 이 셋은 어느 레포인지 몰라도 1이고, 다른 레포의 대기 줄이면 내지 않고 세지 않는다
    2   잘못 부름
"""
import argparse
import re
import sys
from pathlib import Path, PurePosixPath

sys.dont_write_bytecode = True  # 아래 import가 플러그인 폴더에 캐시를 남기지 않게 한다
sys.path.insert(0, str(Path(__file__).resolve().parent))
import track_ledger as ledger  # noqa: E402

TABLE = "rule-candidates.md"
HEAD = ["번호", "후보", "이유", "PR", "답", "답한 날과 까닭"]
OPEN, CLOSED = ("아직", "보류"), ("넣음", "버림")
CELL = "규칙 후보:"
DONE_MARK = " · 올림 반영 "
UNKNOWN = "어느 레포인지 모름"
BAD = "꼴이 다른 줄"
AGAIN, BLIND = "또 남", "PR 주소가 없어 못 견줌"
PR_RE = re.compile(rf"github\.com/({ledger.REPO_RE.pattern})/pull/([0-9]+)", re.I)


class Unread(Exception):
    """이 자리를 못 읽은 까닭. 머리 줄에 그대로 나온다."""


def read_text(path: Path, what: str) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise Unread(f"못 읽음: {what} 글자로 읽을 수 없음")
    except OSError as e:
        raise Unread(f"못 읽음: {ledger.reason(e)}")


def show(place: str, parts, lines, read: str) -> None:
    """머리 한 줄과 그 아래 줄들. parts가 비면 「없음」이다."""
    print(f"{place}: {' · '.join(parts) or '없음'}{f' ({read})' if read else ''}")
    for x in lines:
        print(f"  - {x}")


def pr_keys(text: str) -> set:
    """글 속의 PR 주소들 → {(레포, 번호)}."""
    return {(repo.lower(), int(number)) for repo, number in PR_RE.findall(text)}


def pr_repos(text: str) -> set:
    return {repo for repo, _ in pr_keys(text)}


def same(text: str) -> str:
    """견줄 문장. 표와 대기 줄의 `\\|`를 세로줄로 본다."""
    return text.replace("\\|", "|").strip()


# ---- 설정

def brain_root():
    """세컨드브레인의 실제 경로. 설정이 없으면 Unread."""
    if ledger.conductor.load() is None and ledger.conductor._path().exists():
        raise Unread("못 읽음: 지휘 설정이 깨졌거나 읽을 수 없음")
    try:
        root = ledger.vault()
    except (OSError, ValueError, RuntimeError):
        raise Unread("못 읽음: secondBrain.path를 실제 경로로 풀지 못함")
    if root is None:
        raise Unread("설정 없음")
    return root


def hub_owners(link: str) -> set:
    """허브 링크의 경로를 쓰는 레포들(소문자)."""
    def bare(path):
        path = str(PurePosixPath(path.strip()))
        return path[:-3] if path.endswith(".md") else path
    hubs = ledger.brain_cell("hubFiles")
    return {r.lower() for r, rel in hubs.items() if isinstance(rel, str) and bare(rel) == bare(link)} if isinstance(hubs, dict) else set()


# ---- 허브의 표

def table_file(repo: str) -> Path:
    root, hubs = brain_root(), ledger.brain_cell("hubFiles")
    if hubs is None:
        raise Unread("설정 없음")
    if not isinstance(hubs, dict):
        raise Unread("설정 값이 틀림")
    found = [rel for r, rel in hubs.items() if r.lower() == repo]
    if not found:
        raise Unread("이 레포의 허브가 설정에 없음")
    rel = found[0]
    if any(x != rel for x in found) or not isinstance(rel, str) or not rel.strip():
        raise Unread("설정 값이 틀림")
    _, why = ledger.brain_file(root, rel)
    if why:
        raise Unread({"없음": "경로가 틀림", "못 읽음": "못 읽음: 허브 파일을 열 수 없음"}.get(why, "설정 값이 틀림"))
    table, why = ledger.brain_file(root, str(PurePosixPath(rel).parent / TABLE))
    if why:
        raise Unread({"없음": "표를 아직 안 만듦", "링크": "못 읽음: 표가 링크임"}.get(why, "못 읽음: 표를 열 수 없음"))
    return table


def split_row(line: str) -> list:
    """표의 한 줄 → 칸들. `\\|`는 글자로 두고 바꾸지 않는다."""
    line = re.sub(r"(?<!\\)\|$", "", line.strip())
    return [c.strip() for c in re.split(r"(?<!\\)\|", line[1:] if line.startswith("|") else line)]


def table_rows(text: str) -> list:
    """머리와 가름줄 아래의 줄들. 빈 줄로 끊긴 표의 줄도, 세로줄 없이 표에 붙은 줄도 읽는다."""
    lines = text.splitlines()
    at = next((i for i, x in enumerate(lines) if x.lstrip().startswith("|")), None)
    if at is None or split_row(lines[at]) != HEAD or at + 1 >= len(lines) or not ledger._is_rule(split_row(lines[at + 1])):
        raise Unread("표의 머리가 다름")
    out, inside = [], True
    for line in lines[at + 2:]:
        x = line.strip()
        inside = x.startswith("|") or (inside and bool(x) and not x.startswith(("#", ">", "```")))
        if inside:
            out.append(x)
    return out


def read_table(repo: str) -> tuple:
    """허브의 표를 내고 (못 읽은 줄이 없나, {이 레포의 줄과 레포를 모르는 줄의 문장: [(번호, 답, PR 주소들)]})을 돌려준다."""
    rows = table_rows(read_text(table_file(repo), "표를"))
    count, lines, unknown, bad, texts = dict.fromkeys(OPEN + CLOSED, 0), [], [], [], {}
    lost = 0
    for raw in rows:
        cells = split_row(raw)
        if len(cells) != len(HEAD) or cells[4] not in count or not re.fullmatch(r"[0-9]+", cells[0]):
            bad.append(f"{BAD}: {raw}")
            continue
        number, text, why, pr, answer, _ = cells
        line = f"{number}번 · {answer} · {text} · 이유: {why} · PR: {pr}"
        repos = pr_repos(pr)
        if not repos or repo in repos:  # 다른 레포의 같은 문장으로 이 레포의 후보를 빼지 않는다
            texts.setdefault(same(text), []).append((number, answer, pr_keys(pr)))
        if not repos:
            lost += 1
            if answer in OPEN:
                unknown.append(f"{UNKNOWN}: {line}")
        elif repo in repos:
            count[answer] += 1
            if answer in OPEN:
                lines.append(line)
    parts = [f"{k} {n}" for k, n in count.items() if n]
    parts += [f"{UNKNOWN} {lost}줄"] if lost else []
    parts += [f"{BAD} {len(bad)}개"] if bad else []
    show("허브의 표", parts, lines + unknown + bad, f"표 1개 · 줄 {len(rows)}개를 읽음")
    return not bad, texts


# ---- 대기함

def queue_lines(text: str, tail: str) -> tuple:
    """대기함의 글 → ([(날짜 또는 None, 키, 허브 링크의 경로 또는 None, 칸들)], 반영된 키들). 줄의 종류는 먼저 나오는 표시로 가른다."""
    waiting, done = [], set()
    for line in text.split("\n"):
        line = line.rstrip("\r")
        head, mark, rest = line.partition(ledger.QUEUE_MARK)
        before, reflected, after = line.partition(DONE_MARK)
        if reflected and (not mark or len(before) < len(head)):
            mark, rest = "", after
        key = re.match(r"\S+", rest) if line.startswith("- ") else None
        if not key:
            continue
        if not mark:
            done.add(key.group())
            continue
        if tail and rest.endswith(tail):
            rest = rest[:-len(tail)]
        link = ledger.QUEUE_HUB_RE.search(head)
        body = rest[key.end():]
        day = line[2:12] if ledger.is_date(line[2:12]) else None
        waiting.append((day, key.group(), link.group(1) if link else None, re.sub(r"^ — ", "", body).split(" / ")))
    return waiting, done


def read_queue(repo: str, texts) -> bool:
    """대기함을 낸다. texts는 read_table이 돌려준 문장과 그 줄들이고, 표를 못 읽었으면 None이다. 못 읽은 줄이 없으면 True."""
    brain_root()
    if ledger.brain_cell("queue") in (None, ""):
        raise Unread("설정 없음")
    since = ledger.brain_cell("queueSince")
    if since in (None, ""):
        since = None
    elif not ledger.is_date(since):
        raise Unread("못 읽음: secondBrain.queueSince가 YYYY-MM-DD가 아님")
    try:
        box, tail = ledger.queue_file(), ledger.queue_tail()
    except ledger.Stop as e:
        raise Unread(f"못 읽음: {e}")
    waiting, done = queue_lines(read_text(box, "대기함을"), tail)
    seen = [x for x in waiting if not (since and x[0] and x[0] < since)]
    skipped = len(waiting) - len(seen)
    names = ("아직 안 옮김", "옮겼다는데 허브에 없음", "허브의 표를 못 읽어 견주지 못함", AGAIN, BLIND, "못 받음", "칸이 없음", UNKNOWN, BAD)
    got, clean = {k: [] for k in names}, True

    def put(name, repos, line, unread=False):
        """이 레포의 줄이거나 어느 레포인지 모르면 낸다. 아는 레포들에 이 레포가 없으면 남의 줄이다. unread면 후보를 다 알 수 없었던 줄이다."""
        nonlocal clean
        if repos and repo not in repos:
            return
        got[name if len(repos) == 1 else UNKNOWN].append(line)
        clean = clean and not unread

    for _, key, link, cells in seen:
        hub = hub_owners(link) if link else set()
        found = [c.strip()[len(CELL):].strip() for c in cells if c.strip().startswith(CELL)]
        if not found and key not in done:
            put("칸이 없음", hub, f"{key} · 규칙 후보 칸이 없음", unread=True)
        for value in found:
            if value == "없음":
                continue
            if value == "못 받음":
                if key not in done:
                    put("못 받음", hub, f"{key} · {CELL} {value}", unread=True)
                continue
            left, pr_mark, pr = value.rpartition(ledger.RULE_PR)
            text, why_mark, _ = left.rpartition(ledger.RULE_WHY)
            line = f"{key} · {value}"
            if not (pr_mark and why_mark and text.strip()):
                put(BAD, hub, f"{key} · {CELL} {value} ({BAD})", unread=True)
            elif texts is None or same(text) not in texts:
                put(names[0] if key not in done else names[2] if texts is None else names[1], pr_repos(pr) or hub, line)
            else:
                rows, mine, repos = texts[same(text)], pr_keys(pr), pr_repos(pr) or hub
                if any(mine & prs for _, _, prs in rows):  # 이미 옮긴 그 후보다
                    continue
                seen_in = " · 표의 " + " · ".join(f"{number}번 {answer}" for number, answer, _ in rows)
                put(AGAIN if mine and any(prs for _, _, prs in rows) else BLIND, repos, line + seen_in)
    parts = [f"{k} {len(v)}{'줄' if k in ('못 받음', '칸이 없음', UNKNOWN) else '개'}" for k, v in got.items() if v]
    show("대기함", parts, [f"{k}: {x}" for k, v in got.items() for x in v],
         f"올림 대기 줄 {len(waiting)}개를 읽음" + (f" · {since} 앞의 {skipped}줄은 안 봄" if skipped else ""))
    return clean


# ---- .claude/observations.md

def read_observations(folder: Path) -> bool:
    place = ".claude/observations.md"
    if folder.is_symlink():
        raise Unread("못 읽음: 링크임")
    if not folder.is_dir():
        raise Unread("못 읽음: 폴더가 없음")
    folder = folder.absolute()
    # .git은 워크트리에서는 파일이다. 레포가 아니면 받은 폴더를 그대로 쓴다
    at = next((p for p in (folder, *folder.parents) if (p / ".git").exists()), folder) / place
    if at.parent.is_symlink() or at.is_symlink():
        raise Unread("못 읽음: 링크임")
    if not at.exists():
        print(f"{place}: 자리 없음")
        return True
    if not at.is_file():
        raise Unread("못 읽음: 보통 파일이 아님")
    level, seen, fence, items, bad, last = 0, False, "", [], [], False
    for line in read_text(at, "파일을").splitlines():
        x = line.strip()
        mark = re.match(r"`{3,}|~{3,}", x)
        if fence:
            if mark and mark.group().startswith(fence) and x == mark.group():
                fence = ""
            continue
        if mark:
            fence, last = mark.group(), False
            continue
        title = re.match(r"(#{1,6})\s+(.*)", line)
        if title:
            last = False
            if title.group(2).startswith("규칙 후보"):
                level, seen = len(title.group(1)), True
            elif len(title.group(1)) <= level:
                level = 0
            continue
        if not level:
            continue
        item = re.match(r"(?:[-*+]|\d+[.)])\s+(.*)", x)
        text = item.group(1) if item else x
        if text.startswith(CELL):  # 목록 표시가 없어도 새 후보다
            last = text[len(CELL):].strip() != "없음"
            if last:
                items.append(text)
        elif item:
            bad.append(f"{BAD}: {x}")
            last = False
        elif x and last:  # 후보의 글이 다음 줄로 이어진다
            items[-1] += f" {x}"
        else:
            last = False
    if fence:
        raise Unread("못 읽음: 코드 울타리가 닫히지 않음")
    if not seen:
        print(f"{place}: 자리 없음")
        return True
    parts = [f"후보 {len(items)}"] if items else []
    parts += [f"{BAD} {len(bad)}개"] if bad else []
    show(place, parts, items + bad, "")
    return not bad


def attempt(place: str, job, failed):
    """자리 하나를 읽는다. 못 읽으면 머리에 까닭을 내고 failed를 돌려준다."""
    try:
        return job()
    except Unread as e:
        print(f"{place}: {e}")
    except (ledger.Stop, OSError, ValueError, RuntimeError) as e:
        print(f"{place}: 못 읽음: {ledger.reason(e)}")
    return failed


def main(argv) -> int:
    p = argparse.ArgumentParser(description="규칙 후보를 자리마다 읽어 낸다. 읽기만 한다", allow_abbrev=False)
    p.add_argument("--repo", metavar="owner/name", help="허브의 표와 대기함에서 이 레포의 후보를 읽는다")
    p.add_argument("--folder", metavar="레포 폴더", help="그 폴더의 .claude/observations.md를 읽는다")
    a = p.parse_args(argv)
    if a.repo is None and a.folder is None:
        p.error("--repo나 --folder 하나는 있어야 함")
    if a.repo is not None and not ledger.REPO_RE.fullmatch(a.repo):
        p.error(f"--repo는 owner/name 꼴이어야 함: {a.repo!r}")
    if a.folder is not None and not a.folder.strip():
        p.error("--folder가 비었음")
    ok = True
    if a.repo is not None:
        repo = a.repo.lower()
        clean, texts = attempt("허브의 표", lambda: read_table(repo), (False, None))
        ok = attempt("대기함", lambda: read_queue(repo, texts), False) and clean
    if a.folder is not None:
        ok = attempt(".claude/observations.md", lambda: read_observations(Path(a.folder)), False) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
