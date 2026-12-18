#!/usr/bin/env bash
# PreToolUse(Bash) — ① 같은 폴더 deny-patterns.yaml 의 사고 패턴 차단 ② owner별 gh 쓰기 계정 확인(~/.claude/gh-accounts.txt)
#   ③ gh pr merge 는 자동 머지 조건(ADR-026 D5)을 못 채우면 트랙 쪽은 차단(꼴만 틀리면 바른 명령 · 아니면 지휘에 보고, ADR-042), 지휘 자리 · 설정 없음은 사람 확인(ask) ④ harness.json guard.prodDb 운영 DB 조회 밖 SQL·운영 프로필 실행 차단
#   ①은 명령 자리가 모두 데이터 명령(cat · tee · git add/commit/push … · gh pr/issue … 등)일 때만 heredoc 본문(데이터 줄)을 비우고 맞춘다(ADR-069)
# stdin: { tool_input: { command: "..." } }
# exit 2 = 차단 (Claude가 stderr 메시지를 deny 사유로 인식)
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit block-dangerous-bash   # 끝나는 모든 경로에서 기록 한 줄 — blocked(exit 2) · ask · pass 로 가른다

# 이 훅만 harness.json 게이팅 없이 항상 켜진다. 그래서 꺼지는 조건은 소리 내서 꺼진다 —
# python3 가 없으면 cmd="" 로 조용히 exit 0 하던 것이 "차단이 켜져 있는 줄" 알게 만들었다 (2026-10-08).
if ! command -v python3 >/dev/null 2>&1; then
  printf '⚠️ block-dangerous-bash: python3 없음 — 위험 명령 차단이 꺼져 있습니다\n' >&2
  HOOK_RESULT=nopython; exit 0
fi

input=$(cat 2>/dev/null || true)
cmd=$(printf '%s' "$input" | python3 -c "import json,sys; print(json.load(sys.stdin).get('tool_input',{}).get('command',''))" 2>/dev/null || echo "")

[ -z "$cmd" ] && { HOOK_RESULT=noinput; exit 0; }

# 플러그인 hooks/ 안에 정책 데이터가 같이 있다.
# ⚠️ 이 훅만 harness.json 게이팅 없이 항상 동작한다 (하네스 미설치 레포도 보호).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
YAML="$SCRIPT_DIR/deny-patterns.yaml"
[ -f "$YAML" ] || { HOOK_RESULT=noyaml; exit 0; }

# python3 로 YAML 파싱 후, 명령에 매칭되는 첫 패턴을 stdout에 (id|title|reason) 한 줄로 출력.
# PyYAML 없이 표준 라이브러리만 사용: 단순 키-값 YAML이라 정규식으로 추출.
matched=$(CMD="$cmd" YAML_PATH="$YAML" LIB_DIR="$SCRIPT_DIR/lib" python3 <<'PY'
import os, re, sys

cmd = os.environ["CMD"]
text = open(os.environ["YAML_PATH"], encoding="utf-8").read()

# 셸 낱말은 글자 경계로 어디서든 찾는다 — 따옴표 · $( · 괄호 · 역슬래시 · 붙은 << 안에 있어도 본다(hfp 재판정)
SHELL_RE = re.compile(r"(?<![A-Za-z0-9_.-])(?:sh|bash|zsh|dash|ksh|ssh|source|eval|exec|xargs)(?![A-Za-z0-9_.-])")
# 명령 자리를 가르는 글자: 줄바꿈 ; & | 괄호 중괄호. 백틱 · $ 는 낱말 첫 글자로 남겨 명령 자리 검사에 걸리게 한다
CMD_SPLIT = re.compile("[;&|\n\x28\x29{}]")
CMD_PREFIX = {"sudo", "env", "nohup", "time", "command", "nice", "exec", "xargs", "timeout", "do", "then", "else", "elif", "!"}
PATH_HEADS = ("/", "./", "../", "~/", "$", "\x60")
LEAD_QUOTES = "\x22\x27\x5c"


def runs_something(text):
    """heredoc 본문을 비운 명령 → 셸이 본문을 받거나 경로 명령을 부를 수 있으면 True."""
    if SHELL_RE.search(text):
        return True
    for chunk in CMD_SPLIT.split(text):
        saw_prefix = False
        first = True
        for tok in chunk.split():
            t = tok.lstrip(LEAD_QUOTES)
            if first and (ENV_NAME.match(t) or t in CMD_PREFIX):
                saw_prefix = saw_prefix or t in CMD_PREFIX
                continue
            if first:
                first = False
                if t == "." or t.startswith(PATH_HEADS):
                    return True
                if not saw_prefix:
                    break
            elif t.startswith(PATH_HEADS):  # 앞 낱말(sudo · env …) 뒤에서는 옵션 값까지 다 본다 — 더 막는 쪽
                return True
    return False


ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
# heredoc 읽기가 bash와 갈릴 수 있는 꼴(리뷰 76404f8-1). 따옴표 · 백틱 · 괄호 · 꺾쇠 글자는 bash 3.2 가 이 훅의 명령 치환 안 heredoc 을 잘못 읽지 않게 \x 로 쓴다
QUOTED_RUN = re.compile(r"\x27[^\x27]*\x27|\x22(?:[^\x22\x5c]|\x5c.)*\x22")
COMMENT_MARK = re.compile(r"(?:^|[\s;&|\x28\x60])#")
DELIM_STOP = " \t\n;&|\x3c\x3e\x28\x29"


def misread_heredoc(blanked):
    """본문을 비운 글의 heredoc 여는 표시마다 → 앞에 따옴표 밖 # 이 있거나 끝 표시 낱말 가운데 따옴표 · $ 가 있으면 True."""
    i = 0
    while True:
        i = blanked.find("\x3c\x3c", i)
        if i < 0:
            return False
        if blanked.startswith("\x3c\x3c\x3c", i):
            i += 3
            continue
        line_start = blanked.rfind("\n", 0, i) + 1
        if COMMENT_MARK.search(QUOTED_RUN.sub(" ", blanked[line_start:i])):
            return True
        j = i + 2
        if j < len(blanked) and blanked[j] == "-":
            j += 1
        while j < len(blanked) and blanked[j] in " \t":
            j += 1
        k = j
        while k < len(blanked) and blanked[k] not in DELIM_STOP:
            k += 1
        word = blanked[j:k]
        whole = re.fullmatch(r"\x27[^\x27]*\x27|\x22[^\x22$\x5c]*\x22", word)
        if word and not whole and any(c in "\x22\x27$" for c in word[1:]):
            return True
        i = k if k > i + 2 else i + 2


# 데이터만 다루는 명령 목록(ADR-069 결정 4, 리뷰 76404f8-2 뒤 좁힘). 인터프리터는 넣지 않는다.
# 명령 안 모든 명령 자리가 이 목록이거나 대입만 있는 조각일 때만 본문을 비운다. 앞 낱말(sudo · env …) · 앞에 붙은 대입은 목록 밖이다
DATA_COMMANDS = {"cat", "tee", "echo", "printf", "mkdir", "cd", "true", "ls", "wc", "head", "tail"}
DATA_GIT_SUBS = {"add", "commit", "push", "status", "diff", "log", "show", "rev-parse"}
DATA_GH_SUBS = {"pr", "issue", "api", "release", "repo", "run", "label", "search"}  # alias · extension 은 스스로 셸을 띄운다(리뷰 e1b39f4-3)
# 판단용 명령 자리 나누기: 백틱도 나눈다 — 인자 자리 백틱 안 명령도 목록에 있어야 한다(리뷰 e1b39f4-1)
DATA_SPLIT = re.compile("[;&|\n\x28\x29{}\x60]")
# git 훅 자리: 경로 조각 .git · .githooks · .husky 또는 hooksPath 글자(리뷰 e1b39f4-2)
HOOK_PLACE = re.compile(r"(?m)(?:^|(?<=[\s/=\x22\x27]))\.(?:git|githooks|husky)(?=$|[\s/\x22\x27])|hooksPath")
SUB_CHECKED = {"git": DATA_GIT_SUBS, "gh": DATA_GH_SUBS}


def only_data_commands(text):
    """본문과 끝 표시 줄을 비운 명령 → 모든 명령 자리가 데이터 목록이면 True. git 훅 자리가 있으면 False."""
    if HOOK_PLACE.search(text):
        return False
    for chunk in DATA_SPLIT.split(text):
        toks = [t.lstrip(LEAD_QUOTES) for t in chunk.split()]
        toks = [t for t in toks if t]
        if not toks:
            continue
        if ENV_NAME.match(toks[0]):
            if all(ENV_NAME.match(t) for t in toks):
                continue  # 대입만 있는 조각
            return False  # 앞에 붙은 대입(GIT_EDITOR=… git …)은 명령이 그 값을 실행할 수 있다
        head = toks[0]
        if head in SUB_CHECKED:
            sub = next((t for t in toks[1:] if not t.startswith("-")), None)
            if sub not in SUB_CHECKED[head]:
                return False
        elif head not in DATA_COMMANDS:
            return False
    return True


def blank_terminators(chars, cmd, spans):
    """판단용: heredoc 끝 표시 줄의 끝 표시 낱말(앞 탭 포함, 「)」 앞까지)도 비운다."""
    for _, e in spans:
        end = cmd.find("\n", e)
        if end < 0:
            end = len(cmd)
        close = cmd.find("\x29", e, end)
        for k in range(e, end if close < 0 else close):
            chars[k] = " "


def blank_heredoc_data(cmd):
    """heredoc 본문(실행되지 않는 데이터 줄)을 비운 명령(ADR-069 결정 4). 줄 수는 그대로 둔다.
    셸이 본문을 받거나 쓴 파일을 실행할 수 있는 꼴(셸 낱말 · 경로로 부르는 명령)이면 비우지 않는다.
    명령 자리가 모두 데이터 명령 목록일 때만 비운다(목록 밖 실행기 · 인터프리터 · git 훅 자리면 비우지 않는다).
    판단은 본문만 비운 글로 한다(본문 안 글자는 판단에 넣지 않는다).
    불러오기 · 읽기에서 예외가 나면 비우지 않는다 — 덜 비우는 쪽으로 틀린다."""
    try:
        sys.path[:] = [p for p in sys.path if p not in ("", ".")]
        sys.path.insert(0, os.environ["LIB_DIR"])
        import identifier_check as ic
        chars = list(cmd)
        spans = ic.heredoc_spans(cmd)
        for s, e in spans:
            for k in range(s, e):
                if chars[k] != "\n":
                    chars[k] = " "
        blanked = "".join(chars)
        if runs_something(blanked) or misread_heredoc(blanked):
            return cmd
        bare = chars[:]
        blank_terminators(bare, cmd, spans)
        return blanked if only_data_commands("".join(bare)) else cmd
    except Exception:
        return cmd


data_cmd = blank_heredoc_data(cmd)

# 패턴 블록 분리: 각 entry는 "- id:" 로 시작
entries = re.split(r'(?m)^\s*-\s+id:\s*', text)[1:]

import subprocess

def grep_match(pattern: str, s: str) -> bool:
    # 시스템 grep -E 로 일관성 유지 (shell 스크립트와 동일 엔진)
    r = subprocess.run(
        ["grep", "-qE", pattern],
        input=s, text=True
    )
    return r.returncode == 0

for entry in entries:
    def field(name, default=""):
        m = re.search(rf'(?m)^\s*{name}:\s*(.+?)\s*$', entry)
        return m.group(1).strip().strip('"').strip("'") if m else default

    id_     = entry.splitlines()[0].strip().strip('"').strip("'")
    pattern = field("pattern")
    title   = field("title")
    reason  = field("reason")

    if not pattern:
        continue

    # ignore_quoted: 따옴표 안 문자열을 비우고 매칭 (커밋 메시지·printf 인자 속 "-n" 오탐 방지)
    target = data_cmd
    if field("ignore_quoted").lower() == "true":
        target = re.sub(r"'[^']*'|\"[^\"]*\"", "''", data_cmd)

    if not grep_match(pattern, target):
        continue

    # exclude: 매칭되면 이 항목은 차단하지 않는다 (.env.example 같은 템플릿 파일)
    excl = field("exclude")
    if excl and grep_match(excl, target):
        continue

    # match_all 처리 (yaml list)
    ma_block = re.search(r'(?ms)^\s*match_all:\s*\n((?:\s+-\s+.+\n?)+)', entry)
    if ma_block:
        extras = re.findall(r'^\s+-\s+(.+?)\s*$', ma_block.group(1), re.M)
        ok = all(grep_match(p.strip().strip('"').strip("'"), target) for p in extras)
        if not ok:
            continue

    print(f"{id_}|{title}|{reason}")
    sys.exit(0)

sys.exit(0)
PY
)

if [ -n "$matched" ]; then
  title=$(printf '%s' "$matched" | awk -F'|' '{print $2}')
  reason=$(printf '%s' "$matched" | awk -F'|' '{print $3}')
  printf '🚫 차단됨: %s\n   사유: %s\n' "$title" "$reason" >&2
  HOOK_RESULT=blocked HOOK_DETAIL="deny:${matched%%|*}"; exit 2
fi

# GitHub 쓰기 계정 — ~/.claude/gh-accounts.txt 에 「owner 계정」 줄이 있으면, 그 owner 레포에 이슈·PR·릴리스를 쓰는 명령은
# 활성 gh 계정이 그 계정일 때만 통과(2026-10-15). 다른 계정이면 에러 없이 그 계정 이름으로 올라간다(jtwjs/claude-harness #1~3·#7 실측).
# 같은 명령 안에 gh auth switch -u <계정> 이 먼저 있으면 통과. 목록 파일이 없으면 아무것도 안 한다.
# 지휘 자리(~/.claude/conductor.json seat)에서는 gh 쓰기에 -R/--repo 필수 (ADR-003, 2026-10-31). 없으면 cwd(vault) 레포가 owner 가 되어
# 지휘가 다른 레포에 쓸 이슈·댓글이 vault 레포에 생긴다. 지휘 설정이 없으면 이 절은 아무것도 안 한다.
unqw=$(printf '%s' "$cmd" | sed -E "s/'[^']*'//g; s/\"[^\"]*\"//g")
# 조각마다 본다(\\+줄바꿈 이어 쓰기를 먼저 붙인 뒤 &&·||·;·| 로 나눈 각 명령) — 앞 조각의 -R 이 뒤 조각을 덮지 않게. label·pr ready 도 쓰기 (ADR-003 개정, REVIEW 1회차)
no_r=""
while IFS= read -r seg; do
  printf '%s' "$seg" | grep -Eq 'gh[[:space:]]+((issue|pr|release)[[:space:]]+(create|comment|edit|close|reopen|review|delete|merge|ready)|label[[:space:]]+(create|edit|delete|clone))\b' \
    && ! printf '%s' "$seg" | grep -Eq '(^|[[:space:]])(-R|--repo)([[:space:]=]|$)' && no_r=1
done <<EOF_SEGS
$(printf '%s' "$unqw" | sed -e ':a' -e '/\\$/N; s/\\\n/ /; ta' | awk '{gsub(/&&|\|\||;|\|/, "\n"); print}')
EOF_SEGS
if [ -n "$no_r" ] && python3 "$SCRIPT_DIR/lib/conductor.py" is-seat "$PWD" 2>/dev/null; then
  printf '🚫 차단됨: 지휘 자리에서는 -R <owner>/<repo> 로 대상 레포를 적는다\n   사유: -R 이 없으면 지금 폴더의 레포에 이슈·댓글이 생긴다 (conductor ADR-003)\n' >&2
  HOOK_RESULT=blocked HOOK_DETAIL=seat; exit 2
fi

GH_ACCOUNTS="${CLAUDE_GH_ACCOUNTS:-$HOME/.claude/gh-accounts.txt}"
if [ -f "$GH_ACCOUNTS" ]; then
  unqg=$(printf '%s' "$cmd" | sed -E "s/'[^']*'//g; s/\"[^\"]*\"//g")
  if printf '%s' "$unqg" | grep -Eq 'gh[[:space:]]+(issue|pr|release)[[:space:]]+(create|comment|edit|close|reopen|review|delete|merge)\b'; then
    owner=$(printf '%s' "$unqg" | grep -Eo '(-R|--repo)[[:space:]=]+[^[:space:]/]+/' | head -1 | sed -E 's/^(-R|--repo)[[:space:]=]+//; s#/$##')
    [ -z "$owner" ] && owner=$(git remote get-url origin 2>/dev/null | sed -E 's#^(https://[^/]+/|git@[^:]+:)##; s#/.*##')
    need=$(awk -v o="$owner" '$1==o{print $2; exit}' "$GH_ACCOUNTS" 2>/dev/null)
    if [ -n "$owner" ] && [ -n "$need" ] && ! printf '%s' "$unqg" | grep -Eq "gh[[:space:]]+auth[[:space:]]+switch[[:space:]].*-u[[:space:]]+$need\b"; then
      active="${CLAUDE_GH_ACTIVE:-$(gh config get -h github.com user 2>/dev/null)}"
      if [ "$active" != "$need" ]; then
        printf '🚫 차단됨: %s 레포는 %s 계정으로 쓴다\n   사유: 지금 gh 활성 계정은 %s — 그대로 두면 그 이름으로 올라간다. gh auth switch -u %s 로 바꾸고(같은 명령 앞에 붙여도 된다) 끝나면 원래 계정으로 되돌린다 (%s)\n' "$owner" "$need" "${active:-알 수 없음}" "$need" "$GH_ACCOUNTS" >&2
        HOOK_RESULT=blocked HOOK_DETAIL=gh-account; exit 2
      fi
    fi
  fi
fi

# 리뷰 체크 직접 올리기 — code-review 상태는 리뷰가 끝날 때 끝 훅만 올린다. 메인 세션 · 서브에이전트 모두 막는다(ADR-044)
if { printf '%s' "$cmd" | grep -Eq '(^|[^[:alnum:]_-])gh([^[:alnum:]_-]|$)' \
     && printf '%s' "$cmd" | grep -q 'statuses' \
     && printf '%s' "$cmd" | grep -q 'code-review'; } \
   || printf '%s\n' "$cmd" | awk '{gsub(/&&|\|\||;|\|/, "\n"); print}' \
      | grep -Eq 'python[0-9.]*[[:space:]].*review_status\.py|^[[:space:]]*[^[:space:]]*review_status\.py([[:space:]]|$)'; then
  printf '🚫 차단됨: 리뷰 체크는 리뷰가 끝날 때 훅이 올린다 — 직접 올리지 않는다 (ADR-044)\n   리뷰 결과가 필요하면 새 맥락 code-reviewer를 PR 머리 커밋에서 부른다\n' >&2
  HOOK_RESULT=blocked HOOK_DETAIL=review-status-direct; exit 2
fi

# PR 머지 — 훅이 그 PR 을 한 번 읽어 네 조건(규칙 파일 변경 0 · Risk Score 30 이하 · CI 체크 전부 통과 · 머리 커밋의 code-review 체크 성공)을 모두 채우면 확인 없이 통과(ADR-026 D5 · ADR-044).
# 통과 못 하면 판정기가 fix(조건은 채웠고 꼴만 틀림 + 다시 부를 명령) 또는 report(조건 미충족 · 못 읽음)를 낸다. 판정은 lib/pr_merge_ok.py.
# text(머지 명령이 아닌 글 안 머지 글자)는 트랙 쪽에서 머지를 시키지 않고 긴 글을 파일로 넘기라고 차단한다.
# 트랙 쪽(지휘 설정에 seat 가 있고 지금 폴더가 지휘 자리가 아님)은 확인 창 대신 차단(exit 2)한다 — 머지를 정하는 자리는 지휘 하나(ADR-042). 지휘 자리 · 설정 없음은 사람 확인(ask).
unq=$(printf '%s' "$cmd" | sed -E "s/'[^']*'//g; s/\"[^\"]*\"//g")
if printf '%s' "$unq" | grep -Eq 'gh[[:space:]]+pr[[:space:]]+merge\b'; then
  # 통과해도 여기서 끝내지 않는다 — 아래 검사(운영 DB · 검사 상한)를 끝까지 돌린다. 판정기는 단순한 머지 명령 하나만 통과시킨다
  if verdict=$(python3 "$SCRIPT_DIR/lib/pr_merge_ok.py" "$cmd" 2>/dev/null); then
    HOOK_DETAIL=pr-merge-ok
  else
    kind=$(printf '%s\n' "$verdict" | sed -n 1p)
    why=$(printf '%s\n' "$verdict" | sed -n 2p | tr -d '\000-\037"\\' | head -c 200)
    fixcmd=$(printf '%s\n' "$verdict" | sed -n 3p | tr -d '\000-\037' | head -c 300)
    [ -z "$why" ] && why="판정 실패"
    if python3 -c 'import os, sys; sys.path.insert(0, sys.argv[1]); import conductor; sys.exit(0 if conductor.seat() is not None and not conductor.is_seat(os.getcwd()) else 1)' "$SCRIPT_DIR/lib" 2>/dev/null; then
      if [ "$kind" = text ]; then
        printf '🚫 차단됨: 머지 명령이 아닌 글에 머지 글자가 있다\n   긴 글은 파일(Write · -F/--body-file)로 넘긴다\n' >&2
        HOOK_RESULT=blocked HOOK_DETAIL=pr-merge-text; exit 2
      fi
      if [ "$kind" = fix ] && [ -n "$fixcmd" ]; then
        printf '🚫 차단됨: 머지 명령 꼴이 다르다 — %s\n   이 명령을 혼자 한 번의 Bash 호출로 다시 부른다: %s\n' "$why" "$fixcmd" >&2
        HOOK_RESULT=blocked HOOK_DETAIL=pr-merge-fix; exit 2
      fi
      printf '🚫 차단됨: 자동 머지 조건 미충족 — %s\n   머지하지 않고 판정 재료를 지휘에 보고한다 (ADR-042)\n' "$why" >&2
      HOOK_RESULT=blocked HOOK_DETAIL=pr-merge-report; exit 2
    fi
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"PR 머지는 사람 확인 — 자동 머지 조건 미충족: %s (ADR-026 D5)"}}\n' "$why"
    HOOK_RESULT=ask HOOK_DETAIL=pr-merge; exit 0
  fi
fi

# 운영 DB — 레포의 .claude/harness.json guard.prodDb 가 있을 때만 (2026-10-13). 판별은 lib/prod_db.py:
# harness.json 에 적힌 위치(spring:<프로필> · env:<파일>:<키>)에서 호스트를 디스크로 읽는다. 값은 어디에도 옮기지 않는다.
#   ① 운영 DB 를 가리키는 명령(호스트·그 값을 담은 변수 이름)에 쓰기 SQL·SQL 파일 실행 → 차단. 조회(SELECT)는 허용
#   ② 운영을 가리키는 Spring 프로필(같은 호스트면 자동) · switches(Node) 로 실행 → 차단
# 대상 레포 (ADR-004, 2026-10-31): 명령이 `cd <경로> &&|;` 또는 `git -C <경로>` 로 시작하면 그 경로의 레포로 판정한다 —
# 지휘 자리(하네스 없는 폴더)에서 다른 레포를 건드리는 명령이 가드를 지나가지 않게. 경로가 없거나 git 이 아니면 cwd.
tgt=$(printf '%s' "$cmd" | sed -nE 's/^[[:space:]]*cd[[:space:]]+([^;&[:space:]]+)[[:space:]]*(&&|;).*/\1/p; s/^[[:space:]]*git[[:space:]]+-C[[:space:]]+([^;&[:space:]]+).*/\1/p' | head -1)
tgt="${tgt/#\~/$HOME}"
REPO_ROOT=""
[ -n "$tgt" ] && [ -d "$tgt" ] && REPO_ROOT="$(git -C "$tgt" rev-parse --show-toplevel 2>/dev/null)"
# 검사 상한 (ADR-007, 2026-10-31): 직접 친 검사 명령은 이 머신에서 도는 검사가 상한(CLAUDE_VERIFY_MAX, 기본 2) 이상이면 막는다.
# 명령은 바꾸지 않는다 — 바꿔 넣기(updatedInput)는 자동 승인이나 승인 창과 짝이라 쓰지 않는다. 세션이 하나면 닿지 않는다.
VROOT="${REPO_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
if python3 "$SCRIPT_DIR/lib/verify_busy.py" match "$VROOT" "$cmd" 2>/dev/null; then
  if n=$(python3 "$SCRIPT_DIR/lib/verify_busy.py" busy "$VROOT" 2>/dev/null); then
    printf '🚫 차단됨: 다른 세션 검사 %s개 중 — 30초 뒤 다시 실행\n   사유: 검사 동시 실행 상한(CLAUDE_VERIFY_MAX, 기본 2). 여러 세션이 전체 검사를 동시에 돌리면 머신이 멈춘다 (ADR-007)\n' "$n" >&2
    HOOK_RESULT=blocked HOOK_DETAIL=verify-busy; exit 2
  fi
fi
# 머리 레포에 하네스가 없으면 cwd 레포로 다시 본다 — `git -C ../docs pull && ./gradlew bootRun …` 이 cwd 가드를 지나가지 않게(REVIEW 1회차)
[ -n "$REPO_ROOT" ] && [ ! -f "$REPO_ROOT/.claude/harness.json" ] && REPO_ROOT=""
[ -n "$REPO_ROOT" ] || REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { HOOK_RESULT=pass; exit 0; }
[ -f "$REPO_ROOT/.claude/harness.json" ] || { HOOK_RESULT=pass; exit 0; }
prod=$(python3 "$SCRIPT_DIR/lib/prod_db.py" check "$REPO_ROOT" "$cmd" 2>/dev/null); prc=$?
# 판별이 죽으면 막는다(fail-closed). guard.prodDb 가 없는 레포는 설정을 읽자마자 끝나 여기 올 일이 없다 — 10-13 리뷰: 조용히 통과했다
if [ "$prc" -ne 0 ]; then
  printf '🚫 차단됨: 운영 DB 가드 오류\n   사유: lib/prod_db.py 가 종료 코드 %s 로 죽었다 — 판별 못 한 명령은 통과시키지 않는다. harness.json guard.prodDb 와 설정 파일을 확인한다\n' "$prc" >&2
  HOOK_RESULT=blocked HOOK_DETAIL=prodDb-error; exit 2
fi
if [ -n "$prod" ]; then
  printf '🚫 차단됨: %s\n   사유: %s\n' "${prod%%|*}" "${prod#*|}" >&2
  HOOK_RESULT=blocked HOOK_DETAIL=prodDb; exit 2
fi

HOOK_RESULT=pass; exit 0
