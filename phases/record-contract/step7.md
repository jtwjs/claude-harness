# Step 7: project-hook-text

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「상황별 동작」의 프로젝트 훅이 든 행 · 「수용 조건」의 AC-16 · AC-54
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「코드 지도」의 프로젝트 훅의 글 행

## 의도

- 채우는 수용 조건: AC-54, AC-16의 부르는 쪽. 프로젝트가 만든 훅이 하네스의 훅 기록에 줄을 남기는 법을 글로 낸다

## 작업

- 새 파일 `plugins/claude-harness/docs/project-hooks.md`. 아래 글을 글자 그대로 쓴다(앞뒤 울타리는 뺀다). 두 예는 검증 세션이 돌려 본 것이다. 고칠 것이 보이면 고치지 않고 알린다
- `templates/`와 `skills/harness-init/`은 고치지 않는다

`````markdown
# 프로젝트 훅이 기록을 남기는 법

프로젝트가 만든 훅(`.claude/settings.json`에 등록한 훅)이 하네스의 훅 기록에 줄을 남기는 법이다. 줄이 남으면 관측 도구가 그 훅이 돈 횟수와 막은 횟수를 센다. 안 남겨도 훅은 그대로 돈다.

## 기록 함수를 찾는 법

- 훅 프로세스에는 `claude-harness` 명령도 `CLAUDE_PLUGIN_ROOT`도 없다. `~/.config/claude-harness/plugin-root` 파일을 읽는다. 하네스의 세션 시작 훅이 그 파일에 플러그인 폴더의 경로 한 줄을 적는다
- 판이 다른 세션이 같이 돌면 마지막에 시작한 세션의 판을 가리킨다. 그래서 경로를 다른 곳에 적어 두지 않고 훅이 돌 때마다 읽는다
- 파일이나 폴더가 없으면 조용히 넘어간다. 하네스를 안 깐 컴퓨터에서도 막기와 통과가 같아야 한다

## 셸 훅

`hook_log_on_exit`을 부른 뒤에 입력을 읽는다. 끝나기 전에 `HOOK_RESULT`를 정한다. 줄은 훅이 끝날 때 하나 남는다. `blocked`면 규칙 기록에 거절 줄도 남는다.

```bash
#!/usr/bin/env bash
root=$(cat "$HOME/.config/claude-harness/plugin-root" 2>/dev/null) || root=""   # set -e 를 켠 훅에서도 여기서 끝나지 않게 한다
case "$root" in /*) [ -f "$root/hooks/lib/hook-log.sh" ] && . "$root/hooks/lib/hook-log.sh" ;; esac
command -v hook_log_on_exit >/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit block-sample

HOOK_INPUT=$(cat)
case "$HOOK_INPUT" in
  *sample-word*) HOOK_RESULT=blocked; HOOK_DETAIL=sample-word; echo "sample-word는 쓰지 않는다" >&2; exit 2 ;;
esac
HOOK_RESULT=pass
exit 0
```

## 파이썬 훅

셸을 거쳐 같은 함수를 부른다. 판정을 끝낸 뒤, 종료하기 바로 앞에 부른다.

```python
#!/usr/bin/env python3
import os, subprocess, sys, time

STARTED = time.monotonic()
LOG = '. "$1" && hook_log_on_exit "$2" && HOOK_INPUT=$(cat) && HOOK_RESULT=$3 HOOK_DETAIL=$4 HOOK_MS=$5'


def harness_log(raw, result, detail=""):
    try:
        with open(os.path.expanduser("~/.config/claude-harness/plugin-root"), encoding="utf-8") as f:
            root = f.read().strip()
        lib = os.path.join(root, "hooks/lib/hook-log.sh")
        if os.path.isabs(root) and os.path.isfile(lib):
            ms = str(int((time.monotonic() - STARTED) * 1000) or 1)
            subprocess.run(["bash", "-c", LOG, "project-hook", lib, "block-sample", result, detail, ms], input=raw,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
    except Exception:
        pass   # 기록을 못 남겨도 훅의 판정은 그대로다


raw = sys.stdin.buffer.read()
if b"sample-word" in raw:
    harness_log(raw, "blocked", "sample-word")
    print("sample-word는 쓰지 않는다", file=sys.stderr)
    sys.exit(2)
harness_log(raw, "pass")
```

## 적는 값

- 훅 이름: 영문 소문자 · 숫자 · `-`로 80자까지. 두 예의 `block-sample` 자리다. 이름을 바꾸면 다른 훅으로 센다
- 결과: 플러그인 폴더의 `records.json`에 있는 낱말만 쓴다. 막았으면 `blocked`, 보고 통과시켰으면 `pass`, 볼 것이 아니어서 넘어갔으면 `skip`, 훅이 오류로 판정을 못 했으면 `error`다
- 상세: 막은 까닭의 짧은 이름이다. 60자까지다. 영문자로 시작하고 영문 · 숫자 · `-` · `_`만 쓴다. 명령 · 경로 · 사용자의 글을 넣지 않는다. 기록은 지워지지 않는다
- 출처 칸은 하네스가 `project`로 적는다. 훅이 정하지 않는다

## 약속하지 않는 것

- 셸을 거치지 않고 부르는 길은 아직 없다. 다른 언어의 훅도 파이썬 예처럼 `bash`를 거친다
- 플러그인 폴더 안의 다른 파일과 명령은 약속이 아니다. 판이 바뀌면 달라질 수 있다. 두 예에 나온 `hook-log.sh`의 `hook_log_on_exit`과 `HOOK_INPUT` · `HOOK_RESULT` · `HOOK_DETAIL` · `HOOK_MS`만 쓴다
- 그 컴퓨터에서 하네스가 켜진 세션을 한 번도 열지 않았으면 줄이 남지 않는다
`````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 파일의 글이 위 글과 같다(검증 세션이 견준다)
- `python3 scripts/hook-scenes.py`에서 검증 세션이 더한 AC-54의 장면이 통과한다. 장면은 글에서 두 예를 뽑아 그대로 돌린다
- 글에 적은 결과 낱말 넷이 `records.json`에 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다(`--records`도 같다).
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
