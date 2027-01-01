#!/usr/bin/env python3
"""규칙의 판정 · 실림 · 거절을 한 줄씩 쌓는다(하네스 레포 ADR-078 D8 · D9).

SubagentStop(^claude-harness:rule-judge$ · ^claude-harness:block-observer$) · InstructionsLoaded · SessionStart(compact · 모든 시작)
  · 막는 훅의 EXIT 처리 · UserPromptSubmit(signal) · PostToolUse(Bash) · PostToolUseFailure(Bash)(shell-rules).
배경 사고: 규칙을 깔기만 하고 어느 규칙이 실렸고 어겨졌는지 본 적이 없다.
after-compact 는 단계 · 단계 글의 경로 · 스킬 · 규칙 글과, 끝나지 않은 step 이 있는 작업의 상태 파일 · 설계서 자리(위치 줄)를 다시 싣는다
경계: judge · loaded · after-compact 는 레포 최상위에 .claude/harness.json 이 있을 때만(after-compact 의 0자 줄은 모든 곳) / deny 는 훅이 막은 모든 곳
  / signal 은 모든 레포에서, lib/prompt_kind.py 가 사람이 친 글로 본 프롬프트만(표준 출력은 늘 비어 있다)
판정: 막지 않는다. 받은 줄을 세기만 한다
예외(이유): 홈의 지침 · CLAUDE.md 는 실림으로 적지 않는다(id 가 붙은 규칙 파일만 센다)
판정 줄의 칸: call(부른 번호) · branch · nth(몇 번째 판정, 1이나 2)는 한 번 부른 것의 모든 줄에, tokens 는 첫 줄에만 쓴다.
cache_read(캐시에서 읽은 토큰, ADR-114)도 첫 줄에만 쓴다. 사용량을 못 쟀으면 칸이 없다 — 칸이 없는 줄은 「기록 없음」이고 0 은 잰 값이다.
targets(구현 diff 에 든 파일 수) · unread(그 가운데 diff 의 줄을 하나라도 읽기 도구로 안 읽은 파일 수)도 첫 줄에만 쓴다. 둘은 늘 같이 있거나 같이 없다.
  배경: 큰 diff 를 다 안 읽은 판정도 지킴으로 끝나, 어김이 적은 것이 지켜서인지 안 읽어서인지 가를 수 없었다
  틀리는 방향: 더 센다 — 검색으로만 훑었거나 diff 대신 그 파일을 열어 본 것은 안 읽음이다
  못 세면 칸만 빼고 판정 줄은 그대로 쓴다. 까닭은 훅 기록의 rule-log-judge error 줄에 오류 종류로 남는다
  branch · nth 는 정한 꼴(파일 위 상수)일 때만 쓴다. 칸이 없으면 「모름」이다(하네스 레포 ADR-096)
  stage(판정이 끝난 때의 단계, ADR-137. 단계 파일에서 읽는다. 모르면 모름이다). 어긴 단계는 이 칸이 아니라 at 으로 센다
  stage_by(단계를 안 법). stage 가 모름이면 칸이 없다
  track(트랙 이름, ADR-138. 트랙 파일에서 읽는다). 모르면 모름이다
  files(지킴이라고 판정하며 본 파일의 목록, ADR-137 D9. 레포 기준 경로이고 줄 번호는 없다). 지킴 줄에만 쓰고, 남은 파일이 없으면 칸이 없다
  볼 규칙이 없어 에이전트를 안 불렀으면 skills/sdd/scripts/judge_call.py 가 no_rules 로 「규칙 없음」 한 줄을 남긴다(ADR-137 D10).
  why(볼 규칙이 없던 까닭)는 그 줄에만 쓰고, 못 갈랐으면 칸이 없다
실림 줄의 칸: chars(실릴 때 그 규칙 파일의 글자 수, 머리까지. 못 재면 칸만 빼고 줄은 적는다) · agent_id(서브에이전트의 번호. 부모면 칸이 없다).
  reason 이 shell(본문) · shell_name(이름 줄)이면 셸 명령 뒤에 하네스가 보인 줄이고, 그때 chars 는 보인 글자 수다
다시 실음 줄의 칸: bodies(본문을 실은 규칙 파일의 레포 기준 경로 목록. 이름만 실은 것은 없다). 칸이 없으면 옛 줄이다.
  chars 가 0 이면 다시 실은 글은 없고 압축만 있었다. 세션이 레포를 옮겨 다녀도 shell-rules 의 구간이 나뉘게 남긴다
모든 줄의 칸: harness(플러그인 버전 파일의 버전). 칸이 없는 줄은 옛 줄이거나 버전을 못 읽은 줄이다.
  dir(훅 기록의 레포 칸과 같은 법으로 구한 폴더 이름, ADR-136). 워크트리면 repo 는 본 클론의 이름이고 dir 는 워크트리 폴더의 이름이다.
거절 줄의 칸(ADR-136): branch(지금 브랜치. 못 구하면 칸이 없다) · origin(플러그인 폴더 밖의 훅이 막았거나 훅 파일의 자리를 모르면 project.
  하네스 훅이면 칸이 없다). origin 과 dir 가 둘 다 없는 거절 줄은 이 칸들이 생기기 전의 줄이다.
  stage · stage_by(단계 · 단계를 안 법, ADR-137. 같은 호출의 훅 기록 줄이 쓴 값을 그대로 받는다. 여기서 다시 정하지 않는다).
  정한 낱말이 아니거나 못 받았으면 stage 는 모름이고 stage_by 는 없다
  track(트랙 이름, ADR-138. 단계와 같은 길로 받는다). 이름의 꼴이 아니거나 못 받았으면 모름이다
  hook(막은 훅의 이름. 훅 기록의 훅 칸과 같은 글자). 칸이 없으면 이 칸이 생기기 전의 줄이거나, 이름이 정한 꼴(HOOK_ID) 밖인 줄이다.
observe(관측 에이전트가 끝날 때) · sweep(세션이 시작될 때) — 하네스 레포 ADR-136 D2
  배경: 거절 줄만으로는 그 막음이 도움이었는지 방해였는지 알 수 없다. 에이전트의 판정을 거절 줄 옆에 「관측」 줄로 남긴다
  경계: observe 는 block-observer 가 끝날 때 모든 레포에서 / sweep 은 git 워크트리에서 시작하는 모든 세션에서
  판정: 장면 파일의 실행 표식이 부르는 글의 RUN: 과 같을 때만 쓴다. 넘긴 쌍의 줄만 받고, 낱말 밖이거나 짝이 어긋난 답은 모름 · 장면 모자람으로 바꾸고,
    길거나 장면의 글자를 옮긴 자유 글은 뺀다. 상세 칸은 수만이다: rows(쓴 줄) · changed(바꾼 줄) · note(뺀 자유 글) · drop(넘기지 않은 쌍이라 버린 줄)
  장면 파일: 명령 원문이 들어 있어 표식이 같으면 어떻게 끝나든 지운다. 표식이 다른 파일은 다른 실행의 것이라 두고, 하루가 넘으면 sweep 이 지운다
  틀리는 방향: 덜 쓴다 — 못 쓴 쌍은 관측 줄이 없어 다음 실행에 다시 나온다
  오류 처리: 표식 다름(SceneMismatch) · 받은 줄 없음(NoAnswer) · 못 씀(CannotWrite)은 훅 기록에 error 한 줄. 세션은 막지 않는다
shell-rules(셸 명령이 끝날 때) — 명령과 출력에 나온 레포 파일에 걸리는 paths: 규칙을 그 명령 뒤에 보인다(하네스 레포 ADR-143)
  배경 사고: 세션은 파일을 거의 이어 붙인 셸로 열고 고치는데, 그때는 규칙이 안 실려 못 보고 고친 뒤 리뷰에서 다시 고쳤다
  경계: harness.json 이 읽히고 hooks.shellRules 가 false 가 아닌 레포에서만 / 레포 밖 · 안쪽의 다른 git 폴더 · 링크인 규칙 파일은 안 본다
  판정: 경로 글자를 실제로 있는 파일로 풀어 규칙에 맞춘다(rule_match.py). 압축과 압축 사이에 규칙마다 한 번이고, 서브에이전트와 레포는 따로 센다
  예외(이유): git 이 무시하는 파일은 명령에 적혔을 때만 본다(출력의 폴더 목록에는 안 만진 파일이 섞인다)
  오탐 방지: 커밋 메시지 · heredoc 안의 경로도 그 파일이 레포에 있으면 본다. 막지 않아서 규칙 하나가 더 보이는 데서 그친다
  틀리는 방향: 덜 보인다 — 먼저 적고 나서 보인다. 적지 못하면 명령마다 되풀이해 보이게 되어 안 보인다
  오류 처리: 잠금을 못 잡음(LockBusy) · 못 씀(CannotWrite) · git 실패(GitFailed)는 안 보이고 훅 기록에 error 한 줄.
    못 읽는 규칙 머리는 그 규칙만 빼고, 세션마다 규칙 하나에 error 한 줄(상세는 오류 종류와 규칙 파일 이름의 지문)
  훅 기록: 보였으면 notice, 볼 것이 없었으면 clean 과 걸린 시간. 안 도는 레포에서는 안 남긴다
오탐 방지: 꼴이 맞는 줄만 읽는다. 까닭 글 · 명령 글 · 걸린 글자는 어떤 칸에도 쓰지 않는다(비밀값이 섞일 수 있다).
  예외는 관측 줄의 note 하나다. 위의 거름을 지난 자유 글만 남긴다
  - 거절 줄의 tool · cmd · detail · call 은 정한 꼴(파일 위 상수)만 통과한다. cmd 는 따옴표 · heredoc 을 가린 글에서 뽑아
    프로그램 이름과, 정해 둔 프로그램이면 바로 다음 낱말이 목록에 있을 때만 그 하위 명령을 남긴다 — 옵션의 값 · 인자가 들어가지 않는다
틀리는 방향: 덜 센다 — 기록을 못 남기는 것이 작업을 막거나 느리게 하는 것보다 낫다
  - identifier-check 가 경로 계약을 못 읽어 막은 것은 그 훅이 error 로 적으므로 거절로 안 남는다
  - 거절의 repo · commit 은 명령이 향한 레포가 아니라 세션이 있던 폴더(입력의 cwd)의 것이다
오류 처리: 어떤 경우에도 종료 0. 못 쓰면 judge · observe 는 systemMessage, deny 는 stderr 한 줄, 나머지는 조용히 끝난다
  deny 말고는 오류로 끝나거나 입력을 못 읽거나 기록을 못 쓰면 훅 기록에 rule-log-<하는 일> 의 error 한 줄을 남긴다(hook_fail.py).
  상세는 첫 오류의 종류 이름뿐이다. deny 는 부른 막는 훅이 자기 줄을 따로 남긴다

부르는 법(표준 입력은 훅 입력 JSON): rule_log.py judge | loaded | after-compact | deny <훅> <상세> | signal | observe | sweep | shell-rules
자리: <폴더>/<YYYY-MM>.jsonl. 폴더는 CLAUDE_HARNESS_RULE_LOG 가 있으면 그 폴더, 없고 CLAUDE_HARNESS_HOOK_LOG(시험용 훅 기록)가
  있으면 그 파일 옆 rule-log 폴더(시험 줄이 진짜 기록에 섞이지 않게), 둘 다 없으면 <local.dir>/<local.ruleLog>. 지우거나 돌려 쓰지 않는다.
"""
import contextlib
import datetime
import hashlib
import json
import os
import re
import secrets
import stat
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
import review_status  # noqa: E402

AGENT = "claude-harness:rule-judge"
GIT_TIMEOUT = 5        # git 호출 하나의 상한(초)
DENY_GIT_BUDGET = 3    # 거절 한 번에 git 이 쓸 수 있는 합(초). 막는 훅이 시간 제한으로 죽으면 막기가 풀린다
SHELL_REASONS = ("shell", "shell_name")   # 셸 명령 뒤에 하네스가 보인 것(본문 · 이름 줄)
SHELL_EVENTS = ("PostToolUse", "PostToolUseFailure")
SHELL_GIT_BUDGET, LOCK_WAIT = 2, 2   # 셸 명령 한 번에 git 이 쓸 수 있는 합 · 기록의 잠금을 기다리는 상한(초). 훅의 시간 제한은 5초다
RELOAD_REASONS = ("path_glob_match", "nested_traversal", *SHELL_REASONS)   # 압축 뒤 저절로 다시 실리지 않는 것
RELOAD_LIMIT = 8000          # 압축 뒤 다시 싣는 글 전체(머리 줄부터 이름 목록까지)의 글자 수 상한
FAIL_MODES = ("judge", "loaded", "after-compact", "signal", "observe", "sweep", "shell-rules")   # 실패를 훅 기록에 남기는 것
PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
DENY_REPO_ENV, DENY_FILE_ENV = "CLAUDE_HARNESS_DENY_REPO", "CLAUDE_HARNESS_DENY_FILE"   # hook-log.sh 의 hook_log_deny 가 넘긴다
DENY_STAGE_ENV, DENY_STAGE_BY_ENV = "CLAUDE_HARNESS_DENY_STAGE", "CLAUDE_HARNESS_DENY_STAGE_BY"   # 위와 같은 곳이 넘긴다
DENY_TRACK_ENV = "CLAUDE_HARNESS_DENY_TRACK"
SCENE_FILE = "claude-harness/block-observe.json"   # git 폴더 안 장면 파일. skills/sdd/scripts/observe_call.py 가 쓴다
SCENE_KEEP = 24 * 3600        # 이보다 오래된 장면 파일은 세션이 시작될 때 지운다(초)
OBSERVER = "claude-harness:block-observer"
RUN = re.compile(r"^\s*RUN:\s*([0-9a-f]{16})\s*$", re.M)
# 관측 줄의 낱말. 정본은 관측 도구 쪽과 맞춘 계약이고 에이전트 글(agents/block-observer.md)도 같은 글자를 쓴다
UNKNOWN, UNSURE = "모름", "장면 모자람"
OBSERVE_WHY = {"겨눈 일": "도움", "겨누지 않은 일": "방해", "이미 한 일": "방해", UNSURE: UNKNOWN, "규칙 모름": UNKNOWN}   # 까닭 낱말 → 판정
OBSERVE_AFTER = ("고쳐서 통과", "다른 길로 돌아감", "끝내 막힘", UNKNOWN)
NOTE_MAX, NOTE_OVERLAP = 120, 12   # 자유 글의 길이 상한 · 장면의 글자와 이어서 겹쳐도 되는 길이
SMELLS = "code-smells.md"     # 냄새 목록 파일의 이름
RELOAD_SKILLS = 5            # 다시 알리는 스킬 수(뒤의 것부터)
RELOAD_WORKS = 3             # 자리를 싣는 진행 중인 작업 수(폴더 이름순)
WORK_PATH = 300              # 이보다 긴 경로는 싣지 않는다. 위치 줄이 상한을 다 쓰지 않게 한다
STAGE_MARK = "단계 시작: "
SKILL_NAME = re.compile(r"[\w:.@/-]{1,80}")
HEADER = re.compile(r"^\s*RULE-JUDGE (계획|구현) 규칙=\d+\s*$")
NTH = re.compile(r"^\s*NTH:\s*([12])\s*$", re.M)   # 부르는 글은 skills/sdd/scripts/judge_call.py 가 만든다
DIFF_AT = re.compile(r"^DIFF: (/.+)$", re.M)            # 바뀐 파일이 없으면 「없음」이라 안 걸린다
SHOWN_LINE = re.compile(r"^ *(\d+)\t", re.M)            # 읽기 도구가 줄 앞에 붙이는 번호
BRANCH = re.compile(r"[A-Za-z0-9._/-]{1,200}")
RULE_ID = re.compile(r"[a-z0-9-]{1,80}")
WHERE = re.compile(r"[^\s:]+(:\d+(-\d+)?)?")
DETAIL = re.compile(r"[A-Za-z][\w-]*", re.A)
STRENGTH = ("모름", "지킴", "해당없음")   # 같은 id 가 겹치면 앞의 것을 쓴다(어김은 늘 먼저)

# 거절 줄에 더하는 칸의 꼴(하네스 레포 ADR-090 D2). 안 맞으면 그 칸을 쓰지 않는다
TOOL_NAME = re.compile(r"[A-Za-z_]{1,40}")
CALL_ID = re.compile(r"[A-Za-z0-9_-]{1,80}")
HOOK_ID = re.compile(r"[a-z0-9-]{1,80}")   # 막은 훅의 이름. 규칙 id(RULE_ID)와 글자는 같지만 다른 것이라 따로 둔다
DENY_DETAIL = re.compile(r"[A-Za-z0-9=+:_-]{1,60}")
PROGRAM = re.compile(r"[a-z0-9._-]{1,30}")
COMMAND_WORD = re.compile(r"[A-Za-z0-9._/~-]+")   # 경로를 자르기 전 첫 낱말의 꼴. 안 맞으면 cmd 를 안 쓴다
ASSIGN_STOP = "()`${}"   # 앞쪽 대입 값에 이 글자가 하나라도 있으면 cmd 를 안 쓴다
SIGNAL_WORDS = ("매번", "또", "자꾸", "계속", "몇 번째", "아까도")   # 되풀이 신호. 여럿이 잡히면 앞선 낱말 하나
SIGNAL_EDGE = "가-힣ㄱ-ㅎㅏ-ㅣA-Za-z0-9"   # 낱말 앞뒤가 이 글자면 잡지 않는다(「또는」 · 「계속해」)
CMD_PREFIX = {"sudo", "env"}   # 이 낱말 뒤의 프로그램을 본다. 바로 뒤가 옵션이면 그 값을 가를 수 없어 cmd 를 안 쓴다
SUBCOMMANDS = {   # 프로그램 → 남겨도 되는 하위 명령(그 프로그램의 실제 하위 명령 이름만)
    "git": {"add", "am", "bisect", "blame", "branch", "checkout", "cherry-pick", "clean", "clone", "commit", "config",
            "diff", "fetch", "init", "log", "merge", "mv", "pull", "push", "rebase", "reflog", "remote", "reset",
            "restore", "revert", "rm", "show", "stash", "status", "switch", "tag", "worktree"},
    "gh": {"api", "auth", "browse", "issue", "pr", "release", "repo", "run", "secret", "variable", "workflow"},
    "npm": {"audit", "ci", "exec", "init", "install", "link", "ls", "pack", "publish", "rebuild", "run",
            "test", "uninstall", "unpublish", "update", "version"},
    "pnpm": {"add", "audit", "dlx", "exec", "install", "link", "publish", "remove", "run", "test", "update"},
    "yarn": {"add", "audit", "dlx", "exec", "install", "link", "publish", "remove", "run", "test", "upgrade"},
    "docker": {"build", "compose", "exec", "images", "login", "logs", "ps", "pull", "push", "rm", "rmi", "run",
               "start", "stop", "tag"},
    "kubectl": {"apply", "config", "create", "delete", "describe", "edit", "exec", "get", "logs",
                "port-forward", "rollout", "scale"},
}


class CannotWrite(Exception):
    pass


class LockBusy(CannotWrite):
    pass


class GitFailed(Exception):
    pass


class DiffRewritten(Exception):
    """판정이 시작된 뒤에 diff 파일이 다시 쓰였거나, 시작한 때를 몰라 가를 수 없다."""


class NoLineNumbers(Exception):
    """diff 를 읽은 결과에서 줄 번호를 하나도 못 찾았다. 읽기 도구의 꼴이 바뀐 것일 수 있다."""


class SceneMismatch(Exception):
    """장면 파일이 없거나 읽을 수 없거나 다른 실행의 것이다."""


class NoAnswer(Exception):
    """에이전트의 답에 받을 줄이 하나도 없다."""


class Repo:
    """지금 폴더의 레포. 못 읽은 칸은 None 이다. budget 은 git 호출을 다 합친 상한(초)."""

    def __init__(self, cwd, budget=None):
        self.cwd = cwd
        self.deadline = None if budget is None else time.monotonic() + budget
        self.root = self.name = self.commit = self.dirty = None
        rc, out = self._git("rev-parse", "--path-format=absolute", "--git-common-dir", "--show-toplevel")
        if rc is None:
            return
        lines = out.splitlines()
        if rc != 0 or len(lines) < 2:
            self.name = os.path.basename(os.path.realpath(cwd))
            return
        common, self.root = lines[0], lines[1]
        self.name = os.path.basename(os.path.dirname(common) if os.path.basename(common) == ".git" else self.root)

    def _git(self, *args, said=None):
        """said 는 표준 입력으로 줄 바이트다."""
        limit = GIT_TIMEOUT
        if self.deadline is not None:
            limit = min(limit, self.deadline - time.monotonic())
            if limit <= 0:
                return None, ""
        # 훅이 index.lock 을 잡아 사용자의 git 명령과 부딪치지 않게 한다
        env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
        try:
            r = subprocess.run(["git", "-C", self.cwd, *args], stdout=subprocess.PIPE,
                               **({"stdin": subprocess.DEVNULL} if said is None else {"input": said}),
                               stderr=subprocess.DEVNULL, timeout=limit, env=env)
        except (OSError, subprocess.SubprocessError):
            return None, ""
        return r.returncode, os.fsdecode(r.stdout)

    def has_harness(self):
        return self.root is not None and os.path.isfile(os.path.join(self.root, ".claude", "harness.json"))

    def read_state(self):
        if self.root is None:
            return
        rc, out = self._git("rev-parse", "--verify", "-q", "HEAD")
        self.commit = out.strip() if rc == 0 else None
        rc, out = self._git("status", "--porcelain")
        self.dirty = bool(out.strip()) if rc == 0 else None

    def ignored(self, files):
        """레포 기준 경로 가운데 git 이 무시하는 것의 집합."""
        rc, out = self._git("check-ignore", "-z", "--stdin", said=b"".join(os.fsencode(os.path.join(self.root, f)) + b"\0" for f in files))
        if rc not in (0, 1):
            raise GitFailed
        return {p[len(self.root) + 1:] for p in out.split("\0") if p}

    def branch(self):
        """지금 브랜치. 브랜치가 없는 상태이거나 이름이 정한 꼴이 아니면 None."""
        # --short 는 같은 이름의 태그가 있으면 앞에 heads/ 를 붙여, 훅 기록의 브랜치와 글자가 달라진다
        rc, out = self._git("symbolic-ref", "-q", "HEAD")
        head, name = "refs/heads/", out.strip()
        if rc != 0 or not name.startswith(head):
            return None
        name = name[len(head):]
        return name if BRANCH.fullmatch(name) else None

    def scene_path(self):
        """이 워크트리의 장면 파일 자리. git 레포가 아니거나 그 폴더가 링크면 None.
        --git-path 의 절대 경로는 파일이 링크일 때 링크가 가리키는 곳을 낸다. 그러면 링크를 알아볼 수 없어 git 폴더에 이어 붙인다."""
        rc, out = self._git("rev-parse", "--absolute-git-dir")
        path = os.path.join(out.rstrip("\n"), SCENE_FILE)
        return path if rc == 0 and not os.path.islink(os.path.dirname(path)) else None

    def relative(self, path):
        """레포 기준 경로. 레포 밖이면 None."""
        return review_status.repo_relative(self.root, path)


def now():
    return datetime.datetime.now().astimezone()


def harness_column():
    """줄에 더할 harness 칸. 버전을 못 읽으면 빈 사전이라 칸만 빠진다."""
    try:
        import review_trace
        version = review_trace.harness()
    except Exception:
        return {}
    return {"harness": version} if version else {}


def dir_column(folder=None):
    """줄에 더할 dir 칸. folder 가 없으면 구하는 법은 hook-log.sh 의 hook_log 와 같다(훅이 정한 레포 → 세션을 연 폴더 → 지금 폴더). 못 구하면 칸만 빠진다."""
    try:
        path = folder or os.environ.get(DENY_REPO_ENV) or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
        path, home = path.rstrip("/"), os.environ.get("HOME", "").rstrip("/")
        if home and (path == home or (os.path.exists(path) and os.path.exists(home) and os.path.samefile(path, home))):
            return {"dir": "~"}
        return {"dir": re.sub(r"[\t\n]", " ", path.rsplit("/", 1)[-1]) or "?"}
    except (OSError, ValueError):
        return {}


def origin_column():
    """거절 줄에 더할 origin 칸. 막은 훅 파일이 이 플러그인 안이면 빈 사전, 밖이거나 모르면 project."""
    path = os.environ.get(DENY_FILE_ENV)
    if path and os.path.isfile(path) and os.path.realpath(path).startswith(PLUGIN_ROOT + os.sep):
        return {}
    return {"origin": "project"}


def stage_columns():
    """거절 줄에 더할 stage · stage_by 칸. 훅 기록이 정한 값을 환경 변수로 받는다. 정한 낱말이 아니면 모름이다."""
    try:
        import stage_file
        stage, by = os.environ.get(DENY_STAGE_ENV), os.environ.get(DENY_STAGE_BY_ENV)
        if stage in stage_file.STAGES:
            return {"stage": stage, **({"stage_by": by} if by in stage_file.BYS else {})}
        return {"stage": stage_file.OUTSIDE if stage == stage_file.OUTSIDE else UNKNOWN}
    except Exception:   # 단계를 못 구해도 거절 줄은 남긴다
        return {"stage": UNKNOWN}


def track_column():
    """거절 줄에 더할 track 칸. 훅 기록이 정한 값을 환경 변수로 받는다. 이름의 꼴이 아니면 모름이다."""
    try:
        import track_file
        track = os.environ.get(DENY_TRACK_ENV)
        return {"track": track if track_file.is_name(track) else UNKNOWN}
    except Exception:   # 트랙을 못 구해도 거절 줄은 남긴다
        return {"track": UNKNOWN}


def work_columns(folder):
    """판정 줄에 더할 stage · stage_by · track 칸. 그 폴더의 단계 파일과 트랙 파일에서 읽는다. 못 읽으면 모름이다."""
    try:
        import stage_file
        import track_file
        found, track = stage_file.read(folder), track_file.read(folder)
        if found:
            return {"stage": found[0], "stage_by": found[1], "track": track}
        return {"stage": UNKNOWN, "track": track}
    except Exception:   # 단계나 트랙을 못 구해도 판정 줄은 남긴다
        return {"stage": UNKNOWN, "track": UNKNOWN}


def base(data, repo, at, source):
    repo.read_state()
    return {"t": now().isoformat(timespec="seconds"), "repo": repo.name, "session": data.get("session_id"),
            "at": at, "commit": repo.commit, "dirty": repo.dirty, "source": source, **harness_column(), **dir_column()}


def log_dir():
    """규칙 기록 폴더. 적고 읽는 곳이 모두 이것을 쓴다(R-8). paths.ContractUnreadable 을 낼 수 있다."""
    env = os.environ.get("CLAUDE_HARNESS_RULE_LOG")
    if env:
        return env
    hook_log = os.environ.get("CLAUDE_HARNESS_HOOK_LOG")
    if hook_log:
        return os.path.join(os.path.dirname(os.path.abspath(hook_log)), "rule-log")
    return paths.rule_log_dir()


def append(rows):
    """줄을 한 글자열로 모아 한 번에 덧붙인다."""
    folder = "paths.json 의 local.ruleLog"
    try:
        folder = log_dir()
        os.makedirs(folder, mode=0o700, exist_ok=True)
        text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        fd = os.open(os.path.join(folder, now().strftime("%Y-%m") + ".jsonl"),
                     os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(fd, text.encode("utf-8", "replace"))
        finally:
            os.close(fd)
    except (OSError, paths.ContractUnreadable):
        raise CannotWrite(f"규칙 판정 기록을 못 썼다: {folder}")


# judge ────────────────────────────────────────────────────────────────

def call_text(rows):
    """에이전트를 부른 글: 기록의 첫 user 글."""
    for row in rows:
        msg = row.get("message") if isinstance(row, dict) else None
        if isinstance(msg, dict) and msg.get("role") == "user":
            content = msg.get("content")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return "\n".join(p["text"] for p in content
                                 if isinstance(p, dict) and p.get("type") == "text" and isinstance(p.get("text"), str))
            return ""
    return ""


def usage(rows):
    """(마지막 모델, 새로 읽고 쓴 토큰, 캐시에서 읽은 토큰). 같은 message.id 는 마지막 줄만 센다.
    캐시에서 읽은 토큰은 사용량 칸이 든 메시지가 하나도 없으면 None 이다."""
    model, by_id = None, {}
    for n, row in enumerate(rows):
        msg = row.get("message") if isinstance(row, dict) else None
        if not isinstance(msg, dict) or msg.get("role") != "assistant":
            continue
        model = msg.get("model") or model
        if isinstance(msg.get("usage"), dict):
            by_id[msg.get("id") or n] = msg["usage"]
    keys = ("input_tokens", "cache_creation_input_tokens", "output_tokens")
    cached = sum(u["cache_read_input_tokens"] for u in by_id.values() if isinstance(u.get("cache_read_input_tokens"), int))
    return model, sum(u[k] for u in by_id.values() for k in keys if isinstance(u.get(k), int)), cached if by_id else None


def place(raw, repo):
    """자리 칸 → 레포 기준 `경로[:줄]`. 레포에 없는 파일이거나 꼴이 다르면 None. 그 파일에 없는 줄 번호는 뺀다."""
    path, line = re.fullmatch(r"(.*?)((?::\d+(?:-\d+)?)?)", raw).groups()
    if os.path.isabs(path):   # 홈 폴더 경로가 남지 않고, 작업 폴더가 달라도 같은 자리가 되게
        path = repo.relative(path)
    path = os.path.normpath(path) if path else "-"
    full = os.path.join(repo.root, path)
    if path.startswith("../") or not os.path.isfile(full):
        return None
    if line:
        with open(full, "rb") as f:
            last = sum(1 for _ in f)
        if not all(1 <= int(n) <= last for n in line[1:].split("-")):
            line = ""
    where = path + line
    return where if len(where) <= 200 and WHERE.fullmatch(where) else None


def seen_files(raw, repo):
    """지킴 줄의 셋째 칸(쉼표로 이은 경로) → 레포 기준 경로의 목록. 감싼 백틱과 줄 번호는 떼고, 레포 밖이거나 없는 파일은 뺀다."""
    found = (place(re.sub(r"`?:\d+(-\d+)?$", "", part.strip(" \t`")), repo) for part in raw.split(","))
    return [path for path in found if path]


def read_report(body, repo):
    """보고 글 → (at, 어김 {id: [where]}, 나머지 {id: (결과, where)}, 꼴이 틀린 id 수, 지킴 줄에 적힌 파일 {id: [경로]}).
    헤더가 없으면 None."""
    lines = body.splitlines()
    heads = [i for i, ln in enumerate(lines) if HEADER.match(ln)]
    if not heads:
        return None
    broken, others, bad, seen = {}, {}, 0, {}
    for ln in lines[heads[-1] + 1:]:
        cells = [c.strip() for c in ln.split("|", 3)]
        kind = cells[0]
        if len(cells) < 2 or kind not in ("어김",) + STRENGTH:
            continue
        ids = [cells[1]] if kind in ("어김", "모름") else [x.strip() for x in cells[1].split(",")]
        files = seen_files(cells[2], repo) if kind == "지킴" and len(cells) > 2 else []
        for rid in ids:
            if rid in ("", "-"):
                continue
            if not RULE_ID.fullmatch(rid):
                bad += 1
                continue
            if files:
                seen[rid] = list(dict.fromkeys(seen.get(rid, []) + files))
            if kind == "어김":
                where = place(cells[2], repo) if len(cells) > 2 else None
                places = broken.setdefault(rid, [])
                if where not in places:
                    places.append(where)
            elif rid not in others or STRENGTH.index(kind) < STRENGTH.index(others[rid][0]):
                others[rid] = (kind, place(cells[2], repo) if kind == "모름" and len(cells) > 2 else None)
    return HEADER.match(lines[heads[-1]]).group(1), broken, others, bad, seen


def read_lines(rows, path):
    """읽기 도구가 보여 준 그 파일의 줄 번호."""
    asked, lines, answered = set(), set(), False
    for row in rows:
        msg = row.get("message") if isinstance(row, dict) else None
        content = msg.get("content") if isinstance(msg, dict) else None
        for part in content if isinstance(content, list) else []:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use" and part.get("name") == "Read" and (part.get("input") or {}).get("file_path") == path:
                asked.add(part.get("id"))
            elif part.get("type") == "tool_result" and part.get("tool_use_id") in asked and not part.get("is_error"):
                body = part.get("content")
                if isinstance(body, list):
                    body = "\n".join(p["text"] for p in body if isinstance(p, dict) and isinstance(p.get("text"), str))
                answered = True
                lines.update(int(n) for n in SHOWN_LINE.findall(body or ""))
    if answered and not lines:
        raise NoLineNumbers
    return lines


def count_unread(asked, rows):
    """→ (diff 에 든 파일 수, 그 가운데 diff 를 다 안 읽은 파일 수). 부르는 글에 diff 가 없으면 None."""
    m = DIFF_AT.search(asked)
    if not m:
        return None
    path = m.group(1).strip()
    began = next((r["timestamp"] for r in rows if isinstance(r, dict) and isinstance(r.get("timestamp"), str)), None)
    # diff 파일의 이름은 판정마다 같다. 뒤에 다시 쓰였으면 다른 판정의 것이라 줄 번호가 안 맞는다
    if began is None or os.path.getmtime(path) > datetime.datetime.fromisoformat(began.replace("Z", "+00:00")).timestamp():
        raise DiffRewritten
    seen, whole = read_lines(rows, path), []   # whole: 파일마다 다 읽었나
    with open(path, "rb") as f:
        for no, line in enumerate(f, 1):
            if line.startswith(b"diff --git "):   # 본문 줄은 judge_call.py 가 앞에 번호나 빈칸을 붙여 안 걸린다
                whole.append(True)
            if whole and no not in seen:
                whole[-1] = False
    return len(whole), whole.count(False)


def judge(data, errors):
    if data.get("agent_type") != AGENT:
        return
    repo = Repo(data.get("cwd") or os.getcwd())
    if not repo.has_harness():
        return
    rows = review_status.transcript(data.get("agent_transcript_path"))
    asked = call_text(rows)
    m = re.search(r"^\s*RULES:(.*)$", asked, re.M)
    given = list(dict.fromkeys(x.strip() for x in m.group(1).split(",") if RULE_ID.fullmatch(x.strip()))) if m else []
    report = read_report(review_status.report_text(data), repo)

    found, seen = [], {}   # (source, rule, result, where) · 지킴 줄에 적힌 파일
    if report is None:
        m = re.search(r"^\s*AT:\s*(계획|구현)\s*$", asked, re.M)
        at = m.group(1) if m else None
        found.append(("hook", None, "판정 없음", None))
    else:
        at, broken, others, bad, seen = report
        for rid in given:
            if rid in broken:
                found += [("agent", rid, "어김", w) for w in broken[rid]]
            elif rid in others:
                found.append(("agent", rid) + others[rid])
            else:
                found.append(("hook", rid, "답 없음", None))
        found += [("hook", rid, "모르는 id", None) for rid in dict.fromkeys([*broken, *others]) if rid not in given]
        found += [("hook", None, "모르는 id", None)] * bad
    if not found:
        return

    model, tokens, cache_read = usage(rows)
    common = base(data, repo, at, None)
    branch, nth = repo.branch(), NTH.search(asked)
    if data.get("agent_id"):
        common["call"] = data["agent_id"]
    if branch:
        common["branch"] = branch
    if nth:
        common["nth"] = int(nth.group(1))
    common.update(work_columns(repo.root))
    out = []
    for source, rule, result, where in found:
        row = dict(common, source=source, model=model)
        if rule:
            row["rule"] = rule
        row["result"] = result
        if where:
            row["where"] = where
        if result == "지킴" and seen.get(rule):
            row["files"] = seen[rule]
        out.append(row)
    out[0]["tokens"] = tokens
    if cache_read is not None:
        out[0]["cache_read"] = cache_read
    try:
        counted = count_unread(asked, rows) if at == "구현" else None
    except Exception as e:   # 못 세도 판정 줄은 남긴다
        errors.append(e)
        counted = None
    if counted:
        out[0]["targets"], out[0]["unread"] = counted
    append(out)


def no_rules(data, at, why):
    """볼 규칙이 없어 판정을 부르지 않았다는 한 줄. why 는 까닭 낱말이고 None 이면 칸을 뺀다. 훅이 아니라 judge_call.py 가 부른다."""
    repo = Repo(data["cwd"])
    if not repo.has_harness():
        return
    # 스크립트는 하위 폴더에서도 불린다. 세션을 연 폴더가 아니라 판정한 레포의 이름을 적는다
    row = dict(base(data, repo, at, "script"), **dir_column(repo.root))
    branch = repo.branch()
    if branch:
        row["branch"] = branch
    row.update(work_columns(repo.root), model=None, result="규칙 없음")
    if why:
        row["why"] = why
    append([row])


# observe · sweep ──────────────────────────────────────────────────────

def read_scenes(path):
    """장면 파일의 내용. 없거나 링크거나 꼴이 다르면 None."""
    if not path or os.path.islink(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, RecursionError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("scenes"), list) else None


def strings(value):
    """JSON 값 안의 글자열 값 전부(키 이름은 빼고)."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for v in value.values() if isinstance(value, dict) else value:
            yield from strings(v)


def note_ok(note, texts):
    """자유 글을 남겨도 되는지. 장면의 글자를 NOTE_OVERLAP 자 넘게 이어서 옮겼으면 비밀값이 섞였을 수 있다."""
    if len(note) > NOTE_MAX or "\t" in note or len(note.splitlines()) > 1:
        return False
    size = NOTE_OVERLAP + 1
    return not any(note[i:i + size] in t for i in range(len(note) - size + 1) for t in texts)


def read_observed(body, pairs):
    """답 → ({(번호, 규칙): [판정, 막힌 뒤 한 일, 까닭, 자유 글]}, 넘기지 않은 쌍이라 버린 줄 수). 같은 쌍이 겹치면 마지막 줄."""
    found, dropped = {}, 0
    for ln in body.split("\n"):
        cells = [c.strip() for c in ln.split("|", 5)]
        if len(cells) < 5:
            continue
        cells[0] = cells[0].removeprefix("- ")   # 부르는 글의 PAIRS 줄을 그대로 옮긴 답
        if (cells[0], cells[1]) in pairs:
            found[cells[0], cells[1]] = (cells[2:] + [""])[:4]
        else:
            dropped += 1
    return found, dropped


def settle(result, after, why):
    """낱말 밖의 값을 바꾸고 짝을 본다."""
    result = result if result in OBSERVE_WHY.values() else UNKNOWN
    after = after if after in OBSERVE_AFTER else UNKNOWN
    why = why if why in OBSERVE_WHY else UNSURE
    return (result, after, why) if OBSERVE_WHY[why] == result else (UNKNOWN, after, UNSURE)


def observed_rows(data, scenes, talk):
    """→ (관측 줄들, 훅 기록의 상세 칸)"""
    pairs = {(s["call"], r["rule"]): (s, r) for s in scenes["scenes"] for r in s["rules"]}
    found, dropped = read_observed(review_status.report_text(data), pairs)
    if not found:
        raise NoAnswer
    texts = list(strings(scenes))
    numbers = {k: scenes[k] for k in ("issue", "pr") if type(scenes.get(k)) is int and scenes[k] > 0}   # 참거짓은 뺀다
    tail = {"model": usage(talk)[0], "source": "agent", **harness_column(), **dir_column()}
    rows, changed, cut = [], 0, 0
    for (call, rule), (*said, note) in found.items():
        scene, denied = pairs[call, rule]
        kept = settle(*said)
        changed += kept != tuple(said)
        row = {"t": now().isoformat(timespec="seconds"), "repo": denied.get("repo"), "session": scene.get("session"), "at": "관측",
               "branch": denied.get("branch"), **numbers, "call": call, "rule": rule}
        if denied.get("harness") and not denied.get("origin"):   # 하네스 훅의 거절이면 그때의 하네스 판이 규칙의 버전이다
            row["rule_ver"] = denied["harness"]
        row.update(zip(("result", "after", "why"), kept))
        if note not in ("", "-"):
            if note_ok(note, texts):
                row["note"] = note
            else:
                cut += 1
        rows.append({**row, **tail})
    return rows, f"rows={len(rows)} changed={changed} note={cut} drop={dropped}"


def observe(data, raw):
    if data.get("agent_type") != OBSERVER:
        return
    path = Repo(data.get("cwd") or os.getcwd()).scene_path()
    talk = review_status.transcript(data.get("agent_transcript_path"))
    mark, scenes = RUN.search(call_text(talk)), read_scenes(path)
    if not mark or not scenes or scenes.get("run") != mark.group(1):
        raise SceneMismatch
    try:
        rows, detail = observed_rows(data, scenes, talk)
        append(rows)
    finally:
        left = read_scenes(path)   # 그 사이 스크립트가 다시 돌아 다른 실행의 파일이 됐으면 지우지 않는다
        if left and left.get("run") == mark.group(1):
            os.unlink(path)
    import hook_fail
    hook_fail.log("rule-log-observe", "pass", detail, raw)


def sweep(data):
    """기록 훅이 끝내 돌지 않아 남은 장면 파일을 지운다."""
    path = Repo(data.get("cwd") or os.getcwd()).scene_path()
    try:
        info = os.lstat(path) if path else None
    except FileNotFoundError:
        return
    if info and stat.S_ISREG(info.st_mode) and time.time() - info.st_mtime > SCENE_KEEP:
        os.unlink(path)


# shell-rules ──────────────────────────────────────────────────────────

@contextlib.contextmanager
def locked():
    """이번 달 규칙 기록 파일을 잠근다. 나란히 끝난 명령들이 하나씩 읽고 쓰게 한다."""
    import fcntl
    try:
        folder = log_dir()
        os.makedirs(folder, mode=0o700, exist_ok=True)
        fd = os.open(os.path.join(folder, now().strftime("%Y-%m") + ".jsonl"), os.O_RDWR | os.O_CREAT, 0o600)
    except (OSError, paths.ContractUnreadable):
        raise CannotWrite("규칙 기록을 못 열었다")
    try:
        until = time.monotonic() + LOCK_WAIT
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() > until:
                    raise LockBusy("규칙 기록의 잠금을 못 잡았다")
                time.sleep(0.02)
        yield
    finally:
        os.close(fd)


def segment(session, agent, name):
    """이 구간에 이미 실린 규칙 파일과, 셸 명령 뒤에 보인 글자 수. 부모의 구간은 마지막 「다시 실음」 줄에서, 서브에이전트의 구간은 처음부터다.
    대화가 하나라 구간과 글자 수는 레포를 가리지 않는다. 규칙 파일은 이름이 name 인 레포의 것만 센다. 다른 레포에도 같은 경로가 있다."""
    files, chars, mark = set(), 0, json.dumps(session, ensure_ascii=False).encode()
    this = now()
    for month in (this.replace(day=1) - datetime.timedelta(days=1), this):
        try:
            with open(os.path.join(log_dir(), month.strftime("%Y-%m") + ".jsonl"), "rb") as f:
                lines = [ln for ln in f if mark in ln]
        except OSError:
            continue
        for ln in lines:
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if not isinstance(r, dict) or r.get("session") != session:
                continue
            if r.get("at") == "다시 실음" and not agent:
                bodies = r.get("bodies")
                here = isinstance(bodies, list) and r.get("repo") == name
                files, chars = {b for b in bodies if isinstance(b, str)} if here else set(), 0
            elif r.get("at") == "실림" and isinstance(r.get("file"), str) and (r.get("agent_id") == agent if agent else "agent" not in r):
                if r.get("repo") == name:
                    files.add(r["file"])
                if r.get("reason") in SHELL_REASONS and isinstance(r.get("chars"), int):
                    chars += r["chars"]
    return files, chars


def report_broken(data, raw, broken):
    """머리를 못 읽는 규칙을 훅 기록에 세션마다 한 줄씩 남긴다. 상세에는 오류 종류와 규칙 파일 이름의 지문만 쓴다."""
    import hook_fail
    # 세션 칸의 글자는 hook-log.sh 의 hook_sid 와 같아야 한다. 대화 기록 파일이 없는 셸 명령은 test 다
    talk, session = data.get("transcript_path"), data["session_id"]
    sid = "test" if not (isinstance(talk, str) and os.path.isfile(talk)) else session if re.fullmatch(r"[0-9A-Za-z_-]+", session) else ""
    path = os.environ.get("CLAUDE_HARNESS_HOOK_LOG") or os.path.expanduser(f"~/.claude/harness-hook-log/{now():%Y-%m}.tsv")
    told = set()
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if "\trule-log-shell-rules\terror\t" in ln:
                    cols = ln.rstrip("\n").split("\t")
                    if len(cols) > 6 and cols[6] == sid:
                        told.add(cols[5])
    except OSError:
        pass
    for rel, kind in broken:
        detail = f"{kind}-{hashlib.sha256(rel.encode('utf-8', 'replace')).hexdigest()[:8]}"
        if detail not in told:
            hook_fail.record("rule-log-shell-rules", detail, raw)


def shell_output(data):
    """명령이 낸 글. 실패한 명령은 error 에 온다."""
    said = data.get("error") if data["hook_event_name"] == "PostToolUseFailure" else data.get("tool_response")
    if isinstance(said, dict):
        said = "\n".join(x for x in (said.get("stdout"), said.get("stderr")) if isinstance(x, str))
    return said if isinstance(said, str) else ""


def shell_rules(data, raw):
    """보일 글. 볼 것이 없으면 빈 글, 이 훅이 안 도는 곳이면 None."""
    session, given, cwd = data.get("session_id"), data.get("tool_input"), data.get("cwd") or os.getcwd()
    command = given.get("command") if isinstance(given, dict) else None
    if not (isinstance(session, str) and session and isinstance(command, str) and data.get("hook_event_name") in SHELL_EVENTS):
        return None
    import rule_match
    repo = Repo(cwd, SHELL_GIT_BUDGET)
    if not repo.has_harness() or not rule_match.switched_on(repo.root):
        return None
    rules, broken = rule_match.read_rules(repo.root)
    if broken:
        report_broken(data, raw, broken)
    found = rule_match.matches(repo.root, cwd, command, shell_output(data), rules, repo.ignored) if rules else []
    agent = data.get("agent_id")
    # 이미 다 실렸으면 git 상태를 읽지 않고 끝낸다. 잠근 뒤에 다시 본다
    if not found or {rel for rel, _, _ in found} <= segment(session, agent, repo.name)[0]:
        return ""
    common = base(data, repo, "실림", "hook")
    with locked():
        seen, used = segment(session, agent, repo.name)
        text, shown = rule_match.choose([x for x in found if x[0] not in seen], used)
        rows = []
        for rel, reason, trigger, chars in shown:
            row = dict(common)
            row.update(file=rel, reason=reason, trigger=trigger, chars=chars)
            if agent:
                row.update(agent=data.get("agent_type") or "?", agent_id=agent)
            rows.append(row)
        if rows:
            append(rows)   # 못 적으면 예외로 나가 아무것도 안 보인다
    return text


def show_rules(data, raw):
    start = time.monotonic()
    text = shell_rules(data, raw)
    if text is None:
        return
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": data["hook_event_name"], "additionalContext": text}}, ensure_ascii=False), flush=True)
    import hook_fail
    hook_fail.log("rule-log-shell-rules", "notice" if text else "clean", "", raw, ms=max(1, int((time.monotonic() - start) * 1000)))


# loaded · after-compact · deny ─────────────────────────────────────────

def file_chars(path):
    """파일의 글자 수. 없거나 폴더거나 UTF-8 이 아니라서 못 재면 None."""
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return len(f.read())
    except (OSError, ValueError):
        return None


def loaded(data):
    path = data.get("file_path")
    if not isinstance(path, str) or ".claude/rules/" not in path:
        return
    repo = Repo(data.get("cwd") or os.getcwd())
    rel = repo.relative(path)
    if rel is None or ".claude/rules/" not in rel or not repo.has_harness():
        return
    row = base(data, repo, "실림", "hook")
    row["file"] = rel
    if data.get("load_reason"):
        row["reason"] = data["load_reason"]
    trigger = repo.relative(data.get("trigger_file_path"))
    if trigger:
        row["trigger"] = trigger
    if data.get("agent_id"):
        row["agent"] = data.get("agent_type") or "?"
        row["agent_id"] = data["agent_id"]
    chars = file_chars(os.path.join(repo.root, rel))
    if chars is not None:
        row["chars"] = chars
    append([row])


def stage_and_skills(path):
    """대화 기록 → (마지막 단계 줄 또는 None, 스킬 이름 목록). 줄마다 읽어 기록 전체를 메모리에 올리지 않는다."""
    stage, skills = None, []
    if not isinstance(path, str):
        return stage, skills
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if '"assistant"' not in ln:
                    continue
                try:
                    msg = json.loads(ln).get("message")
                except (ValueError, AttributeError):
                    continue
                if not isinstance(msg, dict) or msg.get("role") != "assistant":
                    continue
                content = msg.get("content")
                parts = [{"type": "text", "text": content}] if isinstance(content, str) else content
                for p in parts if isinstance(parts, list) else ():
                    if not isinstance(p, dict):
                        continue
                    if p.get("type") == "text" and isinstance(p.get("text"), str):
                        for line in p["text"].splitlines():
                            if line.strip().startswith(STAGE_MARK):
                                stage = line.strip()[:200]
                    elif p.get("type") == "tool_use" and p.get("name") == "Skill":
                        name = (p.get("input") or {}).get("skill") if isinstance(p.get("input"), dict) else None
                        if isinstance(name, str) and SKILL_NAME.fullmatch(name):
                            skills.append(name)
    except OSError:
        pass
    recent = []
    for name in reversed(skills):   # 겹치면 하나로, 뒤의 다섯까지
        if name not in recent:
            recent.append(name)
        if len(recent) == RELOAD_SKILLS:
            break
    return stage, list(reversed(recent))


def rule_body(repo, rel):
    """레포 안 규칙 파일의 본문. 레포 밖 · 링크 · 못 읽는 파일이면 None. 상한보다 길게는 읽지 않는다."""
    rel = repo.relative(os.path.join(repo.root, rel)) if isinstance(rel, str) and not os.path.isabs(rel) else None
    if not rel:
        return None
    path = repo.root
    for part in rel.split(os.sep):   # 길 위 폴더와 파일 어느 것도 링크면 따라가지 않는다
        path = os.path.join(path, part)
        if os.path.islink(path):
            return None
    root = os.path.realpath(repo.root)
    if not os.path.realpath(path).startswith(root + os.sep) or not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read(RELOAD_LIMIT + 1)
    except OSError:
        return None


def plain_file(repo, rel):
    """레포 기준 경로가 싣기 좋은 꼴이고, 길 위에 링크가 없는 레포 안 파일이면 True."""
    if len(rel) > WORK_PATH or not rel.isprintable() or os.path.isabs(rel) or rel.split(os.sep)[0] == os.pardir:
        return False
    path = repo.root
    for part in rel.split(os.sep):
        path = os.path.join(path, part)
        if os.path.islink(path):
            return False
    return os.path.isfile(path)


def open_works(repo):
    """진행 중인 작업(끝나지 않은 step 이 있는 상태 파일) → [(상태 파일, 설계서 또는 None)]. 레포 기준 경로, 폴더 이름순."""
    works = []
    try:
        for name in sorted(os.listdir(os.path.join(repo.root, "phases"))):
            state = os.path.join("phases", name, "index.json")
            if not plain_file(repo, state):
                continue
            try:
                with open(os.path.join(repo.root, state), encoding="utf-8") as f:
                    data = json.load(f)
            except (OSError, ValueError, RecursionError):
                continue
            steps = data.get("steps") if isinstance(data, dict) else None
            if not isinstance(steps, list) or all(s.get("status") == "completed" for s in steps if isinstance(s, dict)):
                continue
            docs, design = data.get("docs"), None
            if isinstance(docs, str) and docs:
                doc = os.path.normpath(os.path.join(docs, "DESIGN-DOC.md"))
                design = doc if plain_file(repo, doc) else None
            works.append((state, design))
    except Exception:  # 자리를 못 찾아도 다른 글은 싣는다
        return []
    return works


def works_text(works):
    """위치 줄. 없으면 빈 글."""
    if not works:
        return ""
    out = [f"이어 갈 작업: {state}" + (f" · 설계서 {design}" if design else "") + "\n"
           for state, design in works[:RELOAD_WORKS]]
    if len(works) > RELOAD_WORKS:
        out.append(f"이어 갈 작업이 그 밖에 {len(works) - RELOAD_WORKS}개 있다.\n")
    out.append("이 파일을 읽고 이어 간다.\n")
    return "".join(out)


NAMES_HEAD = f"{RELOAD_LIMIT:,}자를 넘어 이름만 싣는다. 고치기 전에 이 파일을 읽는다.\n"


def others_line(n):
    return f"그 밖에 {n}개: 상한을 넘어 이름도 싣지 못했다. 압축 전에 실렸던 규칙 파일이 더 있다.\n"


def stage_docs_line(path):
    """지금 단계에서 다시 읽을 글의 경로 줄(하네스 레포 ADR-119). 단계가 없거나 못 얻으면 빈 글."""
    try:
        import stage_reread   # 단계와 글의 짝은 막는 훅 한 곳에만 있다
        docs = stage_reread.needed(path)
    except Exception:
        return ""
    return f"지금 단계의 글: {' · '.join(docs)} — 파일을 고치거나 커밋하기 전에 읽기 도구로 통째로 읽는다.\n" if docs else ""


def reload_text(mark, stage, docs, skills, places, bodies, names, others=0):
    out = [f"[압축 뒤 다시 싣기] 표식 {mark}\n"]
    if stage:
        out.append(f"지금 단계: {stage}\n")
    if docs:
        out.append(docs)
    if skills:
        out.append(f"쓰던 스킬: {', '.join(skills)} — 이 스킬의 글을 다시 읽고 이어 간다.\n")
    if stage:
        out.append("규칙 판정: 계획 승인 앞에 한 번, 마지막 구현 step 뒤 리뷰 앞에 한 번 `rule-judge`를 부른다. "
                   "구현 판정에 어김이 있었으면 고친 규칙만 리뷰 끝에 한 번 더 부른다.\n")
    if places:
        out.append(places)
    if bodies:
        out.append("압축 전에 실렸던 규칙 파일의 본문이다. 이 파일들을 고칠 때 이 규칙을 따른다.\n")
    for head, body in bodies:
        out.append(f"--- {head}\n{body}" + ("" if body.endswith("\n") else "\n"))
    if names or others:
        out.append(NAMES_HEAD)
        out += [f"- {head}\n" for head in names]
    if others:
        out.append(others_line(others))
    return "".join(out)


def names_fit(base_len, names):
    """본문까지의 글 길이가 base_len 일 때 상한 안에 낼 수 있는 이름 수. 다 못 내면 「그 밖에 N개」 줄 자리를 남긴다."""
    lines = [len(f"- {h}\n") for h in names]
    head = len(NAMES_HEAD) if names else 0
    if base_len + head + sum(lines) <= RELOAD_LIMIT:
        return len(names)
    used, k = base_len + len(NAMES_HEAD), 0
    while k < len(names) and used + lines[k] + len(others_line(len(names) - k - 1)) <= RELOAD_LIMIT:
        used += lines[k]
        k += 1
    return k


def compact_only(data, repo):
    """다시 실은 글 없이 압축만 있었다는 0자 줄. 이 줄이 없으면 사라진 규칙을 segment 가 이미 실린 것으로 센다."""
    row = base(data, repo, "다시 실음", "hook")
    row.update(mark=secrets.token_hex(3), chars=0, files=0, names=0, bodies=[])
    append([row])


def after_compact(data):
    session = data.get("session_id")
    repo = Repo(data.get("cwd") or os.getcwd())
    if not session:
        return
    this = now()
    last = this.replace(day=1) - datetime.timedelta(days=1)
    files, lost = {}, False   # 지금 레포의 규칙 · 어느 레포든 압축으로 사라진 규칙이 있나
    for month in (last, this):
        for r in review_status.transcript(os.path.join(log_dir(), month.strftime("%Y-%m") + ".jsonl")):
            if not isinstance(r, dict) or r.get("session") != session or r.get("at") != "실림" or "agent" in r:
                continue
            if r.get("reason") in RELOAD_REASONS and isinstance(r.get("file"), str) and r["file"]:
                lost = True
                if r.get("repo") == repo.name:
                    files[r["file"]] = files.get(r["file"]) or r.get("trigger")
    if not repo.has_harness():
        return compact_only(data, repo) if lost else None
    stage, skills = stage_and_skills(data.get("transcript_path"))
    docs = stage_docs_line(data.get("transcript_path"))
    works = open_works(repo)
    places = works_text(works)
    mark = secrets.token_hex(3)
    cands = []   # 실린 차례대로 (경로, 머리, 본문). 냄새 목록은 길어서 맨 뒤에 둔다. 앞에 두면 뒤의 규칙이 이름만 남는다
    for name, trigger in sorted(files.items(), key=lambda f: os.path.basename(f[0]) == SMELLS):
        body = rule_body(repo, name)
        if body is not None:
            cands.append((name, f"{name} ({trigger})" if trigger else name, body))
    # 본문은 뒤에 남은 파일들의 이름 줄까지 다 들어갈 때만 넣는다. 그래서 못 실은 파일은 늘 이름으로 남는다(AC-6)
    bodies, names, body_files = [], [], []
    for i, (name, head, body) in enumerate(cands):
        rest = names + [h for _, h, _ in cands[i + 1:]]
        base_len = len(reload_text(mark, stage, docs, skills, places, bodies + [(head, body)], []))
        if base_len + (len(NAMES_HEAD) if rest else 0) + sum(len(f"- {h}\n") for h in rest) <= RELOAD_LIMIT:
            bodies.append((head, body))
            body_files.append(name)
        else:
            names.append(head)
    if not (stage or docs or skills or places or bodies or names):
        return compact_only(data, repo) if lost else None
    shown = names_fit(len(reload_text(mark, stage, docs, skills, places, bodies, [])), names)
    dropped = len(names) - shown
    text = reload_text(mark, stage, docs, skills, places, bodies, names[:shown], dropped)
    sys.stdout.write(text)
    sys.stdout.flush()
    # 아래에서 못 써도 낸 글은 그대로다
    row = base(data, repo, "다시 실음", "hook")
    row.update(mark=mark, chars=len(text), files=len(bodies), names=shown, bodies=body_files)
    if dropped:
        row["dropped"] = dropped
    if works:
        row["works"] = min(len(works), RELOAD_WORKS)
    append([row])


def assign_unsafe(sp, toks):
    """맨 앞에서 이어지는 대입 낱말(strip_prefix 가 떼는 앞말 사이 포함)의 값에 ASSIGN_STOP 글자가 있으면 True.
    값에 빈칸이 들 수 있는 꼴(배열 · 백틱 · $(…) · ${…})이라 strip_prefix 뒤 첫 낱말이 값의 조각일 수 있다 — 셸을 풀어 읽지 않고 안 쓴다."""
    for tok in toks:
        if sp.ENV_ASSIGN.match(tok):
            if any(c in tok.split("=", 1)[1] for c in ASSIGN_STOP):
                return True
        elif tok not in sp.PREFIX_WORDS:
            return False
    return False


def command_name(command):
    """Bash 명령 → 프로그램 이름(+ 정해 둔 하위 명령). 못 가르면 None. 가린 글에서만 낱말을 읽는다."""
    import shell_parse as sp   # 거절 때만 쓰므로 여기서 불러온다
    segs = [m.split() for _, m in sp.segments(command)]
    if segs and sp.strip_prefix(segs[0])[:1] == ["cd"]:
        segs = segs[1:]
    if not segs or assign_unsafe(sp, segs[0]):
        return None
    toks = sp.strip_prefix(segs[0])
    while toks and toks[0] in CMD_PREFIX:
        toks = toks[1:]
        if (toks and toks[0].startswith("-")) or assign_unsafe(sp, toks):
            return None
        toks = sp.strip_prefix(toks)
    if not toks:
        return None
    # 자르기 전 낱말을 먼저 본다 — 리다이렉트(>f · <f) · 이름+=값 · 옵션(time -p 의 -p 포함)이면 끝 조각이 남지 않게 안 쓴다
    raw = toks[0]
    if raw.startswith("-") or any(c in raw for c in "<>=") or not COMMAND_WORD.fullmatch(raw):
        return None
    program = raw.rsplit("/", 1)[-1]
    if not PROGRAM.fullmatch(program):
        return None
    if len(toks) > 1 and toks[1] in SUBCOMMANDS.get(program, ()):
        return f"{program} {toks[1]}"
    return program


def deny_extra(data, detail):
    """거절 줄에 더하는 칸. 훅 입력이 없으면 detail 만 남는다."""
    extra = {}
    tool = data.get("tool_name")
    if isinstance(tool, str) and TOOL_NAME.fullmatch(tool):
        extra["tool"] = tool
        tool_input = data.get("tool_input")
        command = tool_input.get("command") if isinstance(tool_input, dict) else None
        if tool == "Bash" and isinstance(command, str):
            name = command_name(command)
            if name:
                extra["cmd"] = name
    if DENY_DETAIL.fullmatch(detail):
        extra["detail"] = detail
    call = data.get("tool_use_id")
    if isinstance(call, str) and CALL_ID.fullmatch(call):
        extra["call"] = call
    return extra


def deny(data, hook, detail):
    cwd = data.get("cwd")
    if not isinstance(cwd, str) or not os.path.isdir(cwd):
        cwd = os.getcwd()
    if detail.startswith("deny:"):
        rule = detail[len("deny:"):]
    else:
        rule = f"{hook}/{detail}" if DETAIL.fullmatch(detail) else hook
    repo = Repo(cwd, DENY_GIT_BUDGET)
    branch = repo.branch()   # git status 보다 먼저. 큰 레포에서 status 가 시간을 다 써도 이 칸은 남는다
    row = base(data, repo, "거절", "hook")
    row["rule"], row["result"] = rule, "거절"
    if HOOK_ID.fullmatch(hook):   # 고쳐 쓰지 않는다. 훅 기록의 훅 칸과 글자가 같아야 둘을 이을 수 있다
        row["hook"] = hook
    if branch:
        row["branch"] = branch
    row.update(origin_column())
    row.update(stage_columns())
    row.update(track_column())
    try:
        row.update(deny_extra(data, detail))
    except Exception:  # 새 칸을 못 뽑아도 거절 줄은 지금 칸으로 남긴다
        pass
    append([row])


def signal_word(prompt):
    for word in SIGNAL_WORDS:
        if re.search(rf"(?<![{SIGNAL_EDGE}]){re.escape(word)}(?![{SIGNAL_EDGE}])", prompt):
            return word
    return None


def signal(data):
    """사람이 친 프롬프트의 되풀이 낱말 하나만 적는다. 프롬프트 글은 쓰지 않는다(R-1). 하네스 설정이 없어도 돈다."""
    import prompt_kind   # signal 때만 쓴다
    prompt = data.get("prompt")
    if not isinstance(prompt, str) or prompt_kind.kind(prompt) == 0:
        return
    word = signal_word(prompt)
    if not word:
        return
    cwd = data.get("cwd")
    if not isinstance(cwd, str) or not os.path.isdir(cwd):
        cwd = os.getcwd()
    repo = Repo(cwd, DENY_GIT_BUDGET)   # 레포 이름만. git 상태는 읽지 않는다
    append([{"t": now().isoformat(timespec="seconds"), "repo": repo.name, "session": data.get("session_id"),
             "at": "신호", "signal": word, **harness_column(), **dir_column()}])


def main(argv, raw, errors):
    """삼킨 오류는 errors 에 담는다."""
    mode = argv[0] if argv else ""
    try:
        data = json.loads(raw)
    except ValueError as e:
        errors.append(e)
        data = {}
    if not isinstance(data, dict):
        data = {}
    try:
        if mode == "judge":
            judge(data, errors)
        elif mode == "loaded":
            loaded(data)
        elif mode == "after-compact":
            after_compact(data)
        elif mode == "deny" and len(argv) == 3:
            deny(data, argv[1], argv[2])
        elif mode == "signal":
            signal(data)
        elif mode == "observe":
            observe(data, raw)
        elif mode == "sweep":
            sweep(data)
        elif mode == "shell-rules":
            show_rules(data, raw)
    except CannotWrite as e:
        errors.append(e)
        if mode in ("judge", "observe"):
            print(json.dumps({"systemMessage": str(e)}, ensure_ascii=False))
        elif mode == "deny":
            sys.stderr.write(f"{e}\n")


if __name__ == "__main__":
    raw, errors = "", []
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
        main(sys.argv[1:], raw, errors)
        sys.stdout.flush()
    except Exception as e:  # 훅은 세션을 막지 않는다
        errors.append(e)
    if errors and sys.argv[1:2] and sys.argv[1] in FAIL_MODES:
        try:
            import hook_fail
            hook_fail.record("rule-log-" + sys.argv[1], type(errors[0]).__name__, raw)
        except Exception:
            pass
    sys.exit(0)
