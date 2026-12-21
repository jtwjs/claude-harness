#!/usr/bin/env python3
"""gh pr merge 를 확인 없이 통과시켜도 되는지 본다(ADR-026 D5 · ADR-042).

종료 0 = 통과(출력 없음). 종료 1 = 통과 못 함, 표준 출력:
  첫 줄  fix 또는 report
  둘째 줄 이유 한 줄
  셋째 줄 (fix 만) 다시 부를 명령 전체
조건:
  1. 규칙 파일 변경 0 — 이름 바꾸기의 옛 경로도 본다. 규칙 파일은 CLAUDE.md · .claude/rules/** 와
     하네스 템플릿의 스택 규칙 · 장부 틀(templates/stacks/ 아래 rules/ · ledger/ 의 .md) · CLAUDE.md.tmpl 이다(ADR-078 D16)
  2. PR 본문 Risk Score 30 이하 — 템플릿 머리 줄(`## ⚠️ Risk Score: N/100`)이 코드 블록 밖에 정확히 하나
  3. PR 본문 「사람이 볼 것」 절에 남은 항목 0(ADR-077 D6) — 체크하지 않았고 줄 끝에 「건너뜀」도 없는 항목이 남은 것이다.
     절이 없으면 통과한다. 누가 체크했는지는 모른다. 어디까지 코드 블록인지 모르는 본문은 멈추는 쪽으로 틀린다
  4. CI 체크 전부 통과 — 리뷰 체크(code-review · code-review-verify · doc-review)는 빼고 센다
  5. 바뀐 파일의 종류에 맞는 리뷰 체크 성공(ADR-044). 코드면 code-review, 검증 code-review-verify 는 `review.verify`대로(기본은 위험한 코드), 글이면 doc-review 다.
     기록만 바뀌었으면 없다. 종류와 위험은 lib/review_kind.py 가 기준 브랜치의 `.claude/harness.json` `review`로 가른다.
     설정을 못 읽으면 더 보는 쪽이다. `review.requireReviewCheck`가 `false`인 레포는 이 조건을 보지 않는다(ADR-072).
     이어 적은 code-review-verify 는 PR 의 기준 브랜치가 레포의 기본 브랜치일 때만 인정한다
report = 조건 하나라도 못 채움 · PR 을 못 읽음 · 시간 초과 · gh 를 못 부름 · 응답을 못 읽음 · 바뀐 파일을 다 못 받음 ·
  `--match-head-commit` 형식은 맞는데 PR 머리 커밋(headRefOid)의 앞부분과 다름(ADR-042 D4).
fix = 조건은 다 채웠고 꼴만 틀림: head 옵션 없음 · head 값이 7~40자 소문자 16진수가 아님 · `--squash`/`-s` 없음 ·
  `--merge`/`--rebase` 있음 · `--auto`. 셋째 줄은 PR 응답 값으로만 만든다:
  `gh pr merge <번호> -R <owner>/<repo> --squash --match-head-commit <headRefOid 40자>`.
  PR 번호를 뽑지 못하는 꼴(단순한 `gh pr merge <번호> …` 하나가 아님)은 gh 를 부르지 않고 자리표시 꼴 틀을 준다.
text = 단순한 머지 명령이 아니고, 줄바꿈 · && · || · ; · | 로 나눈 조각 어느 머리도 gh pr merge 가 아님(글 안 머지 글자) — gh 를 부르지 않는다.
조건은 사용자가 고른 것뿐이다(ADR-026 D5 · ADR-044 · ADR-072 · ADR-077 D6 · ADR-078 D16). 넓히거나 줄이지 않는다.

쓰는 법: pr_merge_ok.py <명령 원문>   (시간 상한: CLAUDE_PR_MERGE_TIMEOUT 초, 기본 10 — gh 호출마다)
"""
import base64
import json
import os
import re
import shlex
import subprocess
import sys
import urllib.parse

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
import review_kind  # noqa: E402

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
CONTROL = re.compile(r"[\x00-\x1f\x7f\x85\u2028\u2029]+")
TEMPLATE = "gh pr merge <PR 번호> -R <owner>/<repo> --squash --match-head-commit <PR 머리 커밋 40자>"


def report(reason):
    print("report")
    print(CONTROL.sub(" ", reason))   # 이유는 둘째 줄 하나다 — 파일 이름이나 설정 값의 줄바꿈이 줄을 나누지 못하게 한다
    sys.exit(1)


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
    """「사람이 볼 것」 절에 남은 항목 수. 절이 없으면 0, 본문을 가를 수 없으면 None."""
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
    """필요한 리뷰 체크 가운데 못 채운 것마다 이유 한 토막."""
    got = {name: [result_of(c) for c in checks if is_status(c, name)] for name in need}
    said = descriptions(where, str(pr.get("headRefOid") or "")) if any(got.values()) else {}
    out = []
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
            if not ok or not default.strip() or default.strip() != pr.get("baseRefName"):
                out.append(f"{NO_VERIFY} — 이어 적은 체크는 기본 브랜치로 가는 PR에서만 본다")
    if not all(got.values()):
        out.append("새 맥락 리뷰어를 PR 머리 커밋에서 부른다")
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
        view = gh(["pr", "view", num] + (["-R", repo] if repo else []) + ["--json", "headRefOid,baseRefName,body,changedFiles,statusCheckRollup,url"])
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
    paths = [p for new, old, _ in files for p in (new, old) if p]
    rules = sorted({p for p in paths if RULE_FILE.search(p)})
    if rules:
        report(f"규칙 파일이 바뀌었다: {', '.join(rules[:3])}")
    body = pr.get("body") or ""
    if not isinstance(body, str):
        report("PR 본문을 읽지 못했다")
    risks = RISK.findall(FENCE.sub("", body))
    if len(risks) != 1:
        report("PR 본문에서 Risk Score 머리 줄을 하나로 찾지 못했다")
    if int(risks[0]) > RISK_MAX:
        report(f"Risk Score {risks[0]} > {RISK_MAX}")
    left = human_left(body)
    if left is None:
        report(f"PR 본문의 코드 블록 짝이 안 맞아 「{HUMAN}」을 세지 못했다")
    if left:
        report(f"「{HUMAN}」 {left}개 남음")
    checks = pr.get("statusCheckRollup") or []
    need = review_kind.needs(files, review_settings(where, str(pr.get("baseRefName") or "")))
    lacks = review_lacks(where, pr, need.checks, checks)
    if lacks:
        report(" / ".join(lacks + need.notes))
    # 이 PR 에 필요 없는 리뷰 체크는 실패여도 보지 않는다
    checks = [c for c in checks if not any(is_status(c, name) for name in REVIEWERS)]
    if not checks:
        report("CI 체크가 없다")
    for c in checks:
        result = result_of(c)
        if result != "SUCCESS":
            report(f"CI 체크가 다 통과하지 않았다: {c.get('name') or c.get('context') or '?'} {result or c.get('status') or '?'}")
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
