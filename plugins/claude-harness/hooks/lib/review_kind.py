"""바뀐 파일의 종류(코드 · 글 · 기록)와 위험을 가르는 표. 종류와 위험을 가르는 글자는 이 파일에만 둔다.

머지 가드 · 끝 훅 · 리뷰를 부르는 스크립트가 불러 쓴다. git 과 gh 를 부르지 않고 파일도 읽지 않는다.
틀리는 방향은 「더 보기」다. 설정이나 patch 를 모르면 리뷰가 필요하다고 본다.

  settings(cfg, missing)  .claude/harness.json 을 읽은 값에서 리뷰 설정을 뽑는다
  kind(path, patch, st)   CODE · DOC · RECORD 중 하나
  risky(path, st)         코드 파일이 위험한 경로에 닿는지. 글과 기록에는 대지 않는다
  needs(files, st)        필요한 체크와 종류마다의 경로
"""
import re
from typing import Dict, List, NamedTuple, Optional

CODE, DOC, RECORD = "code", "doc", "record"

CHECK_CODE = "code-review"
CHECK_VERIFY = "code-review-verify"
CHECK_DOC = "doc-review"

# code-review-verify 의 설명. 끝 훅이 쓰고 머지 가드가 이 글로 실제로 돈 것과 이어 적은 것을 가른다
VERIFY_RAN = "검증이 이 커밋에서 돌았다"
VERIFY_CARRIED = "이어 적음:"

RECORD_DIRS = ("docs/plans/", "phases/")   # 레포 맨 위에 있을 때만
TEXT_ENDS = (".md", ".mdx", ".md.tmpl")
DOC_NAMES = {"CLAUDE.md", "AGENTS.md", "SKILL.md", "CLAUDE.md.tmpl"}
DOC_DIRS = {".claude", "skills", "agents", "rules", "templates", "principles", "adr"}
NOT_DOC = {".claude/observations.md"}

RISKY_DIRS = ("migration", "migrations", "migrate", "auth", "login", "permission", "permissions", "security",
              "payment", "payments", "billing", "checkout")
RISKY_PATHS = tuple(f"**/{d}/**" for d in RISKY_DIRS) + (
    "**/*.sql", "**/*.prisma",
    "**/*openapi*", "**/*swagger*", "**/*.proto", "**/*.graphql",
    ".github/workflows/**", ".gitlab-ci.yml", ".circleci/**",
)
VERIFY_WHEN = ("risky", "always", "manual")
VERSION_LINE = re.compile(r'[+-]\s*"version"\s*:\s*"[^"]*"\s*,?\s*')


class Settings(NamedTuple):
    code_on: bool
    doc_on: bool
    doc_paths: Optional[List[str]]   # None 이면 기본 표로 가른다
    gate_paths: List[str]
    all_risky: bool
    verify: str
    problems: List[str]


class Needs(NamedTuple):
    checks: List[str]
    files: Dict[str, List[str]]
    notes: List[str]


def _globs(value):
    return isinstance(value, list) and all(isinstance(v, str) and v.strip() for v in value)


def settings(cfg, missing=False):
    """missing = 설정 파일이 아예 없음(키가 모두 없는 것). cfg 가 None 이면 못 읽은 것이다."""
    problems, all_risky = [], False
    review = {}
    if not missing:
        review = cfg.get("review", {}) if isinstance(cfg, dict) else None
        if not isinstance(review, dict):
            problems.append("리뷰 설정을 못 읽음" if cfg is None else "리뷰 설정이 객체가 아님")
            review, all_risky = {}, True

    on = review.get("requireReviewCheck", True)
    if not isinstance(on, bool):
        problems.append(f"review.requireReviewCheck 값이 틀림: {on!r}")
        on = True

    doc_paths = review.get("docPaths")
    if "docPaths" in review and not (doc_paths and _globs(doc_paths)):
        problems.append(f"review.docPaths 값이 틀림: {doc_paths!r}")
        doc_paths = None

    gate_paths = review.get("gatePaths", [])
    if not _globs(gate_paths):
        problems.append(f"review.gatePaths 값이 틀림: {gate_paths!r}")
        gate_paths, all_risky = [], True

    verify = review.get("verify", "risky")
    if verify not in VERIFY_WHEN:
        problems.append(f"review.verify 값이 틀림: {verify!r}")
        verify = "always"

    return Settings(on, on, doc_paths, gate_paths or list(RISKY_PATHS), all_risky, verify, problems)


def glob_match(path, pattern):
    """`**` 는 폴더 0개 이상, `*` 와 `?` 는 폴더 하나 안. 큰 글자와 작은 글자를 가린다."""
    parts, out = pattern.split("/"), ""
    for i, part in enumerate(parts):
        last = i == len(parts) - 1
        if part == "**":
            if last:
                out += ".+"
            elif parts[i + 1] != "**":   # 이어진 ** 는 하나로 센다
                out += "(?:[^/]+/)*"
            continue
        out += "".join("[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c) for c in part)
        out += "" if last else "/"
    return re.fullmatch(out, path, re.S) is not None


def _only_version(patch):
    """바뀐 줄이 하나 이상이고 모두 JSON 의 version 줄이다. 첫 @@ 앞은 git diff 의 머리라 세지 않는다."""
    changed, inside = [], False
    for line in patch.split("\n"):
        if line.startswith("@@"):
            inside = True
        elif inside and line[:1] in ("+", "-"):
            changed.append(line)
    return bool(changed) and all(VERSION_LINE.fullmatch(line) for line in changed)


def _doc_by_table(path):
    if path in NOT_DOC:
        return False
    *dirs, name = path.split("/")
    return (name in DOC_NAMES or name.startswith("ADR") or bool(DOC_DIRS & set(dirs))
            or ("docs", "system") in zip(dirs, dirs[1:]))


def kind(path, patch, st):
    """patch 가 None 이면 모르는 것이라 버전 줄 판정을 건너뛴다."""
    if path.startswith(RECORD_DIRS):
        return RECORD
    if path.endswith(TEXT_ENDS):
        if st.doc_paths is None:
            return DOC if _doc_by_table(path) else RECORD
        return DOC if any(glob_match(path, p) for p in st.doc_paths) else RECORD
    if path.endswith(".json") and patch is not None and _only_version(patch):
        return RECORD
    return CODE


def risky(path, st):
    return st.all_risky or any(glob_match(path, p) for p in st.gate_paths)


def needs(files, st):
    """files = (새 경로, 옛 경로 또는 "", patch 또는 None) 의 목록."""
    found = {CODE: [], DOC: [], RECORD: []}
    notes = list(st.problems)
    for path, old, patch in files:
        sort = kind(path, patch, st)
        found[sort].append(path)
        if sort == CODE and patch is None and path.endswith(".json"):
            notes.append(f"patch 를 몰라 코드로 셈: {path}")
        if old:
            found[kind(old, None, st)].append(old)
    found = {k: list(dict.fromkeys(v)) for k, v in found.items()}

    checks = []
    if st.code_on and found[CODE]:
        checks.append(CHECK_CODE)
        if st.verify == "always" or (st.verify == "risky" and any(risky(p, st) for p in found[CODE])):
            checks.append(CHECK_VERIFY)
    if st.doc_on and found[DOC]:
        checks.append(CHECK_DOC)
    return Needs(checks, found, notes)
