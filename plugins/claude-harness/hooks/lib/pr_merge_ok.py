#!/usr/bin/env python3
"""gh pr merge 를 확인 없이 통과시켜도 되는지 본다(ADR-026 D5 · ADR-042).

종료 0 = 통과(출력 없음). 종료 1 = 통과 못 함, 표준 출력:
  첫 줄  fix 또는 report
  둘째 줄 이유 한 줄. 못 채운 조건은 끝까지 모아 한 번에 말한다(ADR-113). 하나면 그 까닭 그대로이고, 둘 이상이면
          `못 채운 조건 N: <이름> · <이름> — <이름>: <까닭> / …` 로 이름을 먼저 쓴다. 훅이 자르는 길이(REASON_MAX 바이트) 안으로
          스스로 줄이고, 줄였으면 `…` 로 끝낸다 — 잘려도 이름은 남는다
  셋째 줄 fix 면 다시 부를 명령 전체. report 면 리뷰 기록 표시 `record` 또는 없음 — 규칙 파일 · Risk Score · 사람이 볼 것 ·
          리뷰 체크를 채웠고 리뷰 기록이 모자란 때만 쓴다. 훅은 이 표시로 훅 기록을 따로 센다(이유 글의 글자로 세지 않는다)
조건:
  1. 규칙 파일 변경 0 — 이름 바꾸기의 옛 경로도 본다. 규칙 파일은 CLAUDE.md · .claude/rules/** 와
     하네스 템플릿의 스택 규칙 · 장부 틀(templates/stacks/ 아래 rules/ · ledger/ 의 .md) · CLAUDE.md.tmpl 이다(ADR-078 D16)
  2. PR 본문 Risk Score 30 이하 — 템플릿 머리 줄(`## ⚠️ Risk Score: N/100`)이 코드 블록 밖에 정확히 하나
  3. PR 본문 「사람이 볼 것」 절에 남은 항목 0(ADR-077 D6) — 체크하지 않았고 줄 끝에 「건너뜀」도 없는 항목이 남은 것이다.
     같은 절의 `안 고친 리뷰 지적:` 줄과 `안 고친 보안 지적` 줄도 하나씩 센다(사용자 2026-12-27). 마지막 ` — ` 바로 뒤가 `건너뜀:`인 줄은 뺀다.
     절이 없으면 통과한다. 누가 체크했는지는 모른다. 어디까지 코드 블록인지 모르는 본문은 멈추는 쪽으로 틀린다
  4. CI 체크 전부 통과 — 리뷰 체크(code-review · code-review-verify · doc-review)는 빼고 센다
  5. 바뀐 파일의 종류에 맞는 리뷰 체크 성공(ADR-044). 코드면 code-review, 검증 code-review-verify 는 `review.verify`대로(기본은 위험한 코드), 글이면 doc-review 다.
     기록만 바뀌었으면 없다. 종류와 위험은 lib/review_kind.py 가 기준 브랜치의 `.claude/harness.json` `review`로 가른다.
     설정을 못 읽으면 더 보는 쪽이다. `review.requireReviewCheck`가 `false`인 레포는 이 조건을 보지 않는다(ADR-072).
     이어 적은 code-review-verify 는 PR 의 기준 브랜치가 레포의 기본 브랜치일 때만 인정한다
  6. 필요한 리뷰 체크마다 이 컴퓨터의 리뷰 기록이 있음(ADR-112). 5를 채운 뒤에만 본다. 리뷰 장부(lib/review_status.py 가 쓴다)의
     PR 브랜치 줄에서 마지막 리뷰가 머리 커밋이고, 머리 커밋에 체크를 올린 표시가 있고, 남은 지적이 없어야 한다.
     장부를 볼 폴더는 하나다: 지휘 설정의 대상 레포 가운데 origin 이 PR 의 레포와 같은 것, 없으면 지금 폴더(origin 이 같을 때만).
     틀리는 방향은 더 막기다. 못 읽음 · 모름 · 시간 넘음은 모두 report 다. 확인 없이 된 머지는 되돌리기 어렵기 때문이다
PR 본문을 못 가른 것(Risk Score 머리 줄을 하나로 못 찾음 · 코드 블록 짝이 안 맞음)은 그 조건을 못 채운 것으로 모으고 나머지를 이어 본다.
report = 조건 하나라도 못 채움 · PR 을 못 읽음 · 시간 초과 · gh 를 못 부름 · 응답을 못 읽음 · 바뀐 파일을 다 못 받음 ·
  `--match-head-commit` 형식은 맞는데 PR 머리 커밋(headRefOid)의 앞부분과 다름(ADR-042 D4).
fix = 조건은 다 채웠고 꼴만 틀림: head 옵션 없음 · head 값이 7~40자 소문자 16진수가 아님 · `--squash`/`-s` 없음 ·
  `--merge`/`--rebase` 있음 · `--auto`. 셋째 줄은 PR 응답 값으로만 만든다:
  `gh pr merge <번호> -R <owner>/<repo> --squash --match-head-commit <headRefOid 40자>`.
  PR 번호를 뽑지 못하는 꼴(단순한 `gh pr merge <번호> …` 하나가 아님)은 gh 를 부르지 않고 자리표시 꼴 틀을 준다.
text = 단순한 머지 명령이 아니고, 줄바꿈 · && · || · ; · | 로 나눈 조각 어느 머리도 gh pr merge 가 아님(글 안 머지 글자) — gh 를 부르지 않는다.
조건은 사용자가 고른 것뿐이다(ADR-026 D5 · ADR-044 · ADR-072 · ADR-077 D6 · ADR-078 D16 · ADR-112). 넓히거나 줄이지 않는다.

쓰는 법: pr_merge_ok.py <명령 원문>   (시간 상한: CLAUDE_PR_MERGE_TIMEOUT 초, 기본 10 — gh 호출마다.
  리뷰 기록 확인은 전체에 CLAUDE_PR_MERGE_LEDGER_TIMEOUT 초, 기본 20)
"""
import base64
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import time
import urllib.parse

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
import conductor  # noqa: E402
import review_kind  # noqa: E402
import review_status  # noqa: E402

RISK_MAX = 30
RULE_FILE = re.compile(r"(^|/)CLAUDE\.md(\.tmpl)?$|(^|/)\.claude/rules/|(^|/)templates/stacks/(.+/)?(rules|ledger)/.+\.md$")
RISK = re.compile(r"^## ⚠️ Risk Score: (\d+)/100\b", re.M)
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
# 「사람이 볼 것」 절 읽기. 절을 여는 제목은 느슨하게, 닫는 제목은 엄격하게 본다 — 틀리면 항목을 더 세는 쪽이다
HUMAN = "사람이 볼 것"
HUMAN_OPEN = re.compile(r" {0,3}(#{1,6})(?!#).*" + HUMAN)
HEADING = re.compile(r"(#{1,6})(?:\s|$)")
FENCE_OPEN = re.compile(r"(`{3,})[^`]*$")
ITEM = re.compile(r"([\s>]*)(?:[-*+]|\d+[.)])(?:\s+(.*))?$")
BOX = re.compile(r"\[([^\]]{0,2})\](?:\s|$)")
SKIPPED = re.compile(r"(?:^|\s)건너뜀(?:\s*[:：].*)?$")
# 목록이 아닌 맨 글로 쓴 안 고친 지적 줄. 굵게 쓴 줄도 맞는다
OPEN_FINDING = re.compile(r"[\s>*]*안 고친 (?:리뷰 지적\**[:：]|보안 지적)")
# 지적 줄의 건너뜀 표시. 지적 줄은 이유가 자유 글이라 체크칸 줄보다 좁게 읽는다
FINDING_SKIPPED = re.compile(r"\s—\s+건너뜀\s*[:：][^—]*$")
# 명령이 하나인지 흐리게 만드는 글자: 연결자 · 줄바꿈 · 치환 · 재지정
NOT_SIMPLE = re.compile(r"[;&|\n`<>]|\$\(")
SQUASH = {"-s", "--squash"}
OTHER_WAY = {"-m", "--merge", "-r", "--rebase"}
# --auto 는 꼴 틀림이다 — 지금 본 CI 가 아니라 나중 상태로 머지된다(트랙이 정함, ADR-026 D1)
FLAGS = SQUASH | OTHER_WAY | {"-d", "--delete-branch", "--admin", "--disable-auto", "--auto"}
VALUE_FLAGS = {"-R", "--repo", "-t", "--subject", "-b", "--body", "-F", "--body-file", "--match-head-commit", "-A", "--author-email"}
HEX = re.compile(r"[0-9a-f]{7,40}")
PR_URL = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/pull/\d+")
# 명령 조각을 나누는 글자와 조각 머리의 머지 명령 — 조각 머리가 하나도 머지가 아니면 글(커밋 메시지 · 본문) 안 글자다
PIECES = re.compile(r"\n|&&|\|\||;|\|")
MERGE_HEAD = re.compile(r"gh\s+pr\s+merge\b")
# 리뷰 체크 이름 → 부를 리뷰어
REVIEWERS = {
    review_kind.CHECK_CODE: "code-reviewer",
    review_kind.CHECK_VERIFY: "code-reviewer 검증 역할",
    review_kind.CHECK_DOC: "design-reviewer",
}
NO_VERIFY = "검증 리뷰 없음"
CALL_REVIEWER = "새 맥락 리뷰어를 PR 머리 커밋에서 부른다"
# 리뷰 체크 이름 → 기록이 든 장부(review_status.LEDGERS 의 키)
LEDGER_OF = {review_kind.CHECK_CODE: "code", review_kind.CHECK_VERIFY: "code", review_kind.CHECK_DOC: "doc"}
LEDGER_TIMEOUT = 20.0
# origin 주소의 세 꼴에서 owner · 레포 이름. 로컬 경로 등 다른 꼴은 맞지 않는 것으로 본다
ORIGIN = re.compile(r"(?:https://[^/\s]+/|ssh://[^/\s]+/|[^/\s:@]+@[^/\s:]+:)([^/\s]+)/([^/\s]+)")
CONTROL = re.compile(r"[\x00-\x1f\x7f\x85\u2028\u2029]+")
# 훅(block-dangerous-bash.sh)이 이유 글에서 지우는 글자와 자르는 길이. 훅과 같이 고친다
HOOK_DROPS = re.compile(r'[\x00-\x1f"\\]')
REASON_MAX = 600
# 못 채운 조건의 이름. 차례는 보는 차례다
RULES, RISK_NAME, CHECK, RECORD, CI = "규칙 파일", "Risk Score", "리뷰 체크", "리뷰 기록", "CI 체크"
NOT_RECORD = (RULES, RISK_NAME, HUMAN)   # 이 가운데 하나라도 못 채웠으면 리뷰 기록 표시를 쓰지 않는다
TEMPLATE = "gh pr merge <PR 번호> -R <owner>/<repo> --squash --match-head-commit <PR 머리 커밋 40자>"


def report(reason, mark=None):
    print("report")
    print(CONTROL.sub(" ", reason))   # 이유는 둘째 줄 하나다 — 파일 이름이나 설정 값의 줄바꿈이 줄을 나누지 못하게 한다
    if mark:
        print(mark)
    sys.exit(1)


def reason_of(lacks):
    """못 채운 조건 [(이름, 까닭)] → 이유 한 줄. 훅이 자른 뒤에도 이름이 모두 남게 이름을 앞에 두고 스스로 줄인다."""
    if len(lacks) == 1:
        return lacks[0][1]   # 하나면 옛 글 그대로다. 줄이지 않는다
    text = (f"못 채운 조건 {len(lacks)}: " + " · ".join(name for name, _ in lacks) + " — "
            + " / ".join(f"{name}: {why}" for name, why in lacks))
    text = HOOK_DROPS.sub("", CONTROL.sub(" ", text))
    raw = text.encode("utf-8")
    if len(raw) <= REASON_MAX:
        return text
    return raw[:REASON_MAX - len("…".encode("utf-8"))].decode("utf-8", "ignore") + "…"


def fix(reason, cmd):
    print("fix")
    print(reason)
    print(cmd)
    sys.exit(1)


def target(cmd):
    """`gh pr merge <번호> [아는 옵션]` 하나일 때만 (번호, 레포, 머리 커밋, 옵션 집합). 아니면 None."""
    if NOT_SIMPLE.search(cmd):
        return None
    try:
        toks = shlex.split(cmd)
    except ValueError:
        return None
    if toks[:3] != ["gh", "pr", "merge"]:   # 앞에 환경 변수 · 경로 · cd 가 붙으면 아니다
        return None
    num, repo, head, flags, i = None, None, None, set(), 3
    while i < len(toks):
        t = toks[i]
        if t in VALUE_FLAGS:
            if i + 1 >= len(toks):
                return None
            if t in ("-R", "--repo"):
                repo = toks[i + 1]
            if t == "--match-head-commit":
                head = toks[i + 1]
            i += 2
            continue
        if t in FLAGS:
            flags.add(t)
            i += 1
            continue
        if t.isdigit() and num is None:
            num = t
            i += 1
            continue
        return None   # 모르는 옵션(-sR · -R=x · --repo=x 등) · 번호가 아닌 지정(브랜치 · URL) · 두 번째 지정
    if num is None:
        return None
    return num, repo, head, flags


def shape_wrong(head, flags):
    """꼴 틀림 이유 또는 None. 머리 커밋이 다른지는 여기서 보지 않는다(report 쪽)."""
    if not head:
        return "--match-head-commit <7자 이상 커밋> 이 없다"
    if not HEX.fullmatch(head):
        return "--match-head-commit 값이 7~40자 소문자 16진수가 아니다"
    if "--auto" in flags:
        return "--auto 는 나중 상태로 머지된다"
    if flags & OTHER_WAY or not flags & SQUASH:
        return "머지 방식이 --squash 가 아니다"
    return None


def visible_lines(body):
    """코드 블록과 짝이 맞는 HTML 주석을 뺀 줄 목록. 어디까지 코드 블록인지 모르면 None."""
    lines = body.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if sum(ln.startswith("```") for ln in lines) % 2:
        return None
    out, fence, i = [], None, 0
    while i < len(lines):
        ln = lines[i]
        i += 1
        if fence:
            if re.fullmatch(r" {0,3}`{%d,}\s*" % len(fence), ln):
                fence = None
            continue
        m = FENCE_OPEN.match(ln)
        if m:
            fence = m.group(1)
            continue
        ln = re.sub(r"<!--.*?-->", "", ln)
        # 여러 줄 주석은 줄 머리에서 열 때만 뺀다 — 글 속 `<!--` 가 뒤의 항목을 숨기지 못하게 한다
        if re.match(r" {0,3}<!--", ln):
            end = next((j for j in range(i, len(lines)) if "<!--" in lines[j] or "-->" in lines[j]), None)
            if end is not None and "<!--" not in lines[end].split("-->")[0]:
                ln = lines[end].split("-->", 1)[1]
                i = end + 1
        out.append(ln)
    return None if fence else out


def human_left(body):
    """「사람이 볼 것」 절에 남은 항목과 안 고친 지적 줄의 수. 절이 없으면 0, 본문을 가를 수 없으면 None."""
    lines = visible_lines(body)
    if lines is None:
        return None
    left, level = 0, 0   # level = 지금 절을 연 제목의 단계, 0 이면 절 밖
    for ln in lines:
        h = HEADING.match(ln)
        if h and len(h.group(1)) <= level:
            level = 0
        opened = HUMAN_OPEN.match(ln)
        if opened and not level:
            level = len(opened.group(1))
        m = ITEM.match(ln) if level else None
        if not m:
            if level and OPEN_FINDING.match(ln) and not FINDING_SKIPPED.search(ln):
                left += 1
            continue
        indent, text = m.group(1), (m.group(2) or "").strip()
        box = BOX.match(text)
        if box:
            done = box.group(1) in ("x", "X")
        else:
            done = bool(indent) or text.startswith("없음")
        if not done and not SKIPPED.search(text):
            left += 1
    return left


def result_of(c):
    return c.get("conclusion") if c.get("__typename") == "CheckRun" else c.get("state")


def gh(args):
    timeout = float(os.environ.get("CLAUDE_PR_MERGE_TIMEOUT", "10"))
    r = subprocess.run(["gh"] + args, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        report("PR 을 읽지 못했다")
    return r.stdout


def ask(args):
    """gh 를 부르고 실패해도 멈추지 않는다. (성공했나, 표준 출력, 표준 오류)."""
    try:
        timeout = float(os.environ.get("CLAUDE_PR_MERGE_TIMEOUT", "10"))
        r = subprocess.run(["gh"] + args, capture_output=True, text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, ValueError, OSError):
        return False, "", ""
    return r.returncode == 0, r.stdout, r.stderr


def review_settings(where, base):
    """기준 브랜치의 .claude/harness.json 에서 읽은 리뷰 설정(ADR-072 결정 5).

    작업 폴더의 파일은 읽지 않는다 — PR 이 자기 설정을 바꿔 자기 리뷰 체크를 끄지 못하게 기준 브랜치 값만 본다.
    HTTP 404 면 파일이 없는 것이다. 그 밖의 실패 · 시간 초과 · 깨진 글은 못 읽은 것이라 더 보는 쪽이 된다.
    """
    if not base:
        return review_kind.settings(None)
    ok, out, err = ask(["api", f"repos/{where}/contents/.claude/harness.json?ref={urllib.parse.quote(base, safe='')}", "--jq", ".content"])
    if not ok:
        return review_kind.settings(None, missing="HTTP 404" in err)
    try:
        return review_kind.settings(json.loads(base64.b64decode(out.strip()).decode("utf-8")))
    except ValueError:   # binascii.Error · UnicodeDecodeError · JSONDecodeError 는 ValueError
        return review_kind.settings(None)


def changed_files(rows):
    """파일마다 JSON 한 줄 → (새 경로, 옛 경로 또는 "", patch 또는 None). 못 읽으면 ValueError."""
    files = []
    for ln in rows.split("\n"):
        if not ln:
            continue
        row = json.loads(ln)
        if not isinstance(row, dict) or not isinstance(row.get("filename"), str):
            raise ValueError("files")
        patch = row.get("patch")
        files.append((row["filename"], row.get("previous_filename") or "", patch if isinstance(patch, str) else None))
    return files


def is_status(c, name):
    """끝 훅이 올린 커밋 상태인가. 이름이 같은 CI 잡(체크 런)은 보통 CI 체크로 센다."""
    return c.get("__typename") == "StatusContext" and c.get("context") == name


def descriptions(where, oid):
    """머리 커밋의 상태 이름 → 설명. `gh pr view` 는 설명을 주지 않아 따로 묻는다. 못 읽으면 빈 것."""
    ok, out, _ = ask(["api", f"repos/{where}/commits/{oid}/status?per_page=100", "--jq", ".statuses[] | {context, description} | tojson"])
    found = {}
    for ln in out.split("\n") if ok else []:
        try:
            row = json.loads(ln)
            found[row["context"]] = str(row["description"] or "")
        except (ValueError, KeyError, TypeError):
            continue
    return found


def review_lacks(where, pr, need, checks):
    """(필요한 리뷰 체크 가운데 못 채운 것마다 이유 한 토막, 기본 브랜치로 가는 PR 임을 물어서 확인했나)."""
    got = {name: [result_of(c) for c in checks if is_status(c, name)] for name in need}
    said = descriptions(where, str(pr.get("headRefOid") or "")) if any(got.values()) else {}
    out, on_default = [], False
    for name in need:
        bad = [r for r in got[name] if r != "SUCCESS"]
        if not got[name]:
            head = NO_VERIFY if name == review_kind.CHECK_VERIFY else "리뷰 체크 없음"
            out.append(f"{head}: {name}({REVIEWERS[name]})")
        elif bad:
            out.append(f"리뷰 체크 🟡 남음: {name} — {said.get(name) or bad[0] or '?'}")
        elif name == review_kind.CHECK_VERIFY and said.get(name) != review_kind.VERIFY_RAN:
            # 이어 적을 때는 기본 브랜치의 설정으로 위험을 갈랐다 — 다른 브랜치로 가는 PR 에는 그 판단이 안 맞을 수 있다
            ok, default, _ = ask(["api", f"repos/{where}", "--jq", ".default_branch"])
            on_default = ok and bool(default.strip()) and default.strip() == pr.get("baseRefName")
            if not on_default:
                out.append(f"{NO_VERIFY} — 이어 적은 체크는 기본 브랜치로 가는 PR에서만 본다")
    if not all(got.values()):
        out.append(CALL_REVIEWER)
    return out, on_default


class LedgerTimeout(BaseException):
    """리뷰 기록 확인의 시간 상한. review_status.carries 와 `except Exception` 이 삼키지 못하게 BaseException 이다."""


class LedgerUnreadable(Exception):
    """장부를 못 읽은 까닭 낱말(없음 · 깨짐 · 링크)."""


def on_alarm(signum, frame):
    raise LedgerTimeout


def ledger_timeout():
    try:
        limit = float(os.environ.get("CLAUDE_PR_MERGE_LEDGER_TIMEOUT", ""))
    except ValueError:
        return LEDGER_TIMEOUT
    return limit if 0 < limit < float("inf") else LEDGER_TIMEOUT


def git_line(folder, deadline, *args):
    """git 출력 한 줄. git 이 실패하면(폴더 없음 · git 레포 아님 · origin 없음) None."""
    left = deadline - time.monotonic()
    if left <= 0:
        raise LedgerTimeout
    r = subprocess.run(["git", "-C", str(folder)] + list(args), capture_output=True, text=True, timeout=left)
    return r.stdout.strip() if r.returncode == 0 else None


def has_origin(folder, slug, deadline):
    url = git_line(folder, deadline, "remote", "get-url", "origin")
    m = ORIGIN.fullmatch(re.sub(r"\.git$", "", (url or "").rstrip("/")))
    return bool(m) and (m.group(1).lower(), m.group(2).lower()) == slug


def ledger_folder(url, deadline):
    """(장부를 볼 폴더, None) 또는 (None, 이유). 대상 레포에 있으면 지금 폴더는 보지 않는다."""
    none = "리뷰 기록을 찾을 폴더가 없다"
    m = PR_URL.fullmatch(str(url or ""))
    if not m:
        return None, none
    slug = (m.group(1).lower(), m.group(2).lower())
    found = {}   # git 공용 폴더의 실제 경로 → 폴더. 같은 레포의 worktree 는 하나로 센다
    for folder in conductor.repos():
        if not has_origin(folder, slug, deadline):
            continue
        common = git_line(folder, deadline, "rev-parse", "--git-common-dir")
        if not common:
            raise RuntimeError("git-common-dir")
        found.setdefault(os.path.realpath(os.path.join(str(folder), common)), str(folder))
    if len(found) > 1:
        return None, "리뷰 기록을 볼 폴더를 하나로 정하지 못했다"
    if found:
        return next(iter(found.values())), None
    here = os.getcwd()
    return (here, None) if has_origin(here, slug, deadline) else (None, none)


def ledger_entry(folder, sort, branch):
    """장부의 브랜치 줄. 줄이 없으면 None, 장부를 못 읽으면 LedgerUnreadable."""
    path = review_status.ledger_path(folder, sort)
    if os.path.islink(path):
        raise LedgerUnreadable("링크")
    try:
        with open(path, encoding="utf-8") as f:
            book = json.load(f)
    except FileNotFoundError:
        raise LedgerUnreadable("없음")
    except (OSError, ValueError):
        raise LedgerUnreadable("깨짐")
    if not isinstance(book, dict):
        raise LedgerUnreadable("깨짐")
    if not isinstance(branch, str) or not branch or branch not in book:
        return None
    entry = book[branch]
    if not isinstance(entry, dict) or not isinstance(entry.get("open"), dict) or not isinstance(entry.get("reviews"), list) \
            or not all(isinstance(r, dict) for r in entry["reviews"]):
        raise LedgerUnreadable("깨짐")
    return entry


def posted(rows):
    return any(r.get("posted") is True for r in rows)


def record_lack(name, folder, pr, on_default):
    """리뷰 체크 하나의 기록에서 못 채운 이유 한 토막 또는 None."""
    oid = str(pr.get("headRefOid") or "")
    try:
        entry = ledger_entry(folder, LEDGER_OF[name], pr.get("headRefName"))
    except LedgerUnreadable as e:
        return f"리뷰 기록을 못 읽었다({e})"
    rows = entry["reviews"] if entry else []
    # 검증 줄은 첫 리뷰를 대신하지 못한다. 글 장부의 줄은 역할이 늘 첫 리뷰다
    first = [r for r in rows if r.get("sha") == oid and r.get("role") == review_status.FIRST]
    if not first or rows[-1].get("sha") != oid or not review_status.SHA.fullmatch(oid):
        return f"리뷰 기록 없음: {name}({REVIEWERS[name]})"
    if not posted(first):
        return f"리뷰 기록에 올린 표시가 없다: {name}"
    if entry["open"]:
        return f"리뷰 기록에 남은 지적이 있다: {name}"
    if name != review_kind.CHECK_VERIFY:
        return None

    def verify_ran(sha):
        return posted([r for r in rows if r.get("sha") == sha and r.get("role") == review_status.VERIFY])

    if verify_ran(oid):
        return None
    # 이어 적은 검증 — 하나라도 거짓이거나 모르면 통과시키지 않는다
    ran = entry.get("verified")
    if on_default and isinstance(ran, str) and review_status.SHA.fullmatch(ran) and verify_ran(ran) \
            and review_status.carries(folder, ran, oid):
        return None
    return "리뷰 기록으로 이어 적은 검증을 확인하지 못했다"


def record_lacks(need, pr, on_default):
    """필요한 리뷰 체크 가운데 이 컴퓨터의 리뷰 기록이 못 채운 것마다 이유 한 토막. 빈 목록이면 통과다."""
    late = ["리뷰 기록을 시간 안에 보지 못했다"]
    try:
        limit = ledger_timeout()
        deadline = time.monotonic() + limit
        signal.signal(signal.SIGALRM, on_alarm)
        signal.setitimer(signal.ITIMER_REAL, limit)
        try:
            folder, why = ledger_folder(pr.get("url"), deadline)
            if why:
                return [why]
            out = [why for why in (record_lack(name, folder, pr, on_default) for name in need) if why]
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
    except (LedgerTimeout, subprocess.TimeoutExpired):
        return late
    except Exception:   # 모르는 오류도 통과가 아니다(ADR-112)
        return ["리뷰 기록을 못 읽었다(판정 오류)"]
    out = list(dict.fromkeys(out))
    if any(why.startswith("리뷰 기록 없음") for why in out):
        out[-1] += f" / {CALL_REVIEWER}"
    return out


def main():
    if len(sys.argv) != 2:
        report("쓰는 법: pr_merge_ok.py <명령>")
    got = target(sys.argv[1])
    if got is None:
        if not any(MERGE_HEAD.match(p.lstrip()) for p in PIECES.split(sys.argv[1])):
            print("text")
            print("머지 명령이 아닌 글에 머지 글자가 있다")
            sys.exit(1)
        fix("단순한 gh pr merge <번호> 명령 하나가 아니다 (조건은 아직 보지 않았다)", TEMPLATE)
    num, repo, head, flags = got
    where = repo or "{owner}/{repo}"
    try:
        view = gh(["pr", "view", num] + (["-R", repo] if repo else []) + ["--json", "headRefOid,headRefName,baseRefName,body,changedFiles,statusCheckRollup,url"])
        # 이름 바꾸기의 옛 경로는 REST 파일 목록에만 있다(previous_filename)
        rows = gh(["api", f"repos/{where}/pulls/{num}/files", "--paginate",
                   "--jq", ".[] | {filename, previous_filename, patch} | tojson"])
    except (subprocess.TimeoutExpired, ValueError, OSError):
        report("PR 을 읽다 시간이 넘었거나 gh 를 부르지 못했다")
    try:
        pr = json.loads(view)
    except ValueError:
        report("PR 응답을 읽지 못했다")
    if not isinstance(pr, dict):
        report("PR 응답을 읽지 못했다")
    oid = str(pr.get("headRefOid") or "")
    # 확인한 커밋과 머지될 커밋이 같다고 명령이 말해야 한다 — 형식이 맞는데 다르면 새 머리로 고치지 않고 보고한다(ADR-042 D4)
    if head and HEX.fullmatch(head) and not oid.startswith(head):
        report("--match-head-commit 이 PR 머리 커밋과 다르다")
    try:
        files = changed_files(rows)
    except ValueError:
        report("바뀐 파일 목록을 읽지 못했다")
    if len(files) != pr.get("changedFiles"):
        report("바뀐 파일 목록을 다 받지 못했다")
    lacks = []   # 못 채운 조건 (이름, 까닭). 통과 · 멈춤은 이 목록이 비었는지로만 가른다
    paths = [p for new, old, _ in files for p in (new, old) if p]
    rules = sorted({p for p in paths if RULE_FILE.search(p)})
    if rules:
        lacks.append((RULES, f"규칙 파일이 바뀌었다: {', '.join(rules[:3])}"))
    body = pr.get("body") or ""
    if not isinstance(body, str):
        report("PR 본문을 읽지 못했다")
    risks = RISK.findall(FENCE.sub("", body))
    if len(risks) != 1:
        lacks.append((RISK_NAME, "PR 본문에서 Risk Score 머리 줄을 하나로 찾지 못했다"))
    elif int(risks[0]) > RISK_MAX:
        lacks.append((RISK_NAME, f"Risk Score {risks[0]} > {RISK_MAX}"))
    left = human_left(body)
    if left is None:
        lacks.append((HUMAN, f"PR 본문의 코드 블록 짝이 안 맞아 「{HUMAN}」을 세지 못했다"))
    elif left:
        lacks.append((HUMAN, f"「{HUMAN}」 {left}개 남음"))
    checks = pr.get("statusCheckRollup") or []
    need = review_kind.needs(files, review_settings(where, str(pr.get("baseRefName") or "")))
    review, on_default = review_lacks(where, pr, need.checks, checks)
    if review:
        lacks.append((CHECK, " / ".join(review + need.notes)))
    elif need.checks:
        record = record_lacks(need.checks, pr, on_default)
        if record:
            lacks.append((RECORD, " / ".join(record)))
    # 이 PR 에 필요 없는 리뷰 체크는 실패여도 보지 않는다
    checks = [c for c in checks if not any(is_status(c, name) for name in REVIEWERS)]
    failed = [c for c in checks if result_of(c) != "SUCCESS"]
    if not checks:
        lacks.append((CI, "CI 체크가 없다"))
    elif failed:
        c = failed[0]
        more = f" 외 {len(failed) - 1}개" if len(failed) > 1 else ""
        lacks.append((CI, f"CI 체크가 다 통과하지 않았다: {c.get('name') or c.get('context') or '?'} "
                          f"{result_of(c) or c.get('status') or '?'}{more}"))
    if lacks:
        names = [name for name, _ in lacks]
        report(reason_of(lacks), "record" if RECORD in names and not set(names) & set(NOT_RECORD) else None)
    why = shape_wrong(head, flags)
    if why:
        # 다시 부를 명령은 PR 응답 값으로만 만든다 — 형식이 어긋나면 만들지 않고 보고한다
        m = PR_URL.fullmatch(str(pr.get("url") or ""))
        if not m or not re.fullmatch(r"[0-9a-f]{40}", oid):
            report(f"{why} — PR 응답에서 레포나 머리 커밋을 읽지 못해 고친 명령을 만들지 못했다")
        fix(f"{why} (조건은 채웠다)", f"gh pr merge {num} -R {m.group(1)}/{m.group(2)} --squash --match-head-commit {oid}")
    sys.exit(0)


if __name__ == "__main__":
    main()
