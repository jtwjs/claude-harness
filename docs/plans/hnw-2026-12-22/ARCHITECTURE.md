# ARCHITECTURE: 훅 기록 보존 · 새 훅 넷 · 지휘 장부 줄
<!-- 설계서 지문: 맨 앞 글=9129d843 · 스펙 카드=594df46f · 전체 구조=8ecbb8d9 · 가설=fd7b3e61 · 간단히=e06dec5f · 한 줄 요약=6af3953b · 문제=bf83b42f · 맥락=a0ade920 · 고른 안과 버린 안=3fe88fd2 · 트레이드오프=01c6e928 · 우리 칸=7d2d17f0 · 자세히=6025240d · 목표와 비목표=6caae863 · 대안 비교=13106557 · 상황별 동작=202080cf · 테스트 계획=bacae9e8 · 열린 질문과 누가 정하나=3cb3d041 · 아주 자세히=d9d5794a · 상세 설계=8b043112 · 공통 관심사=a91468ff · 배포와 롤백=9e068895 -->

## 개요

- 훅과 기록 스크립트만 바뀐다. 플러그인의 층(훅 → `hooks/lib` → 레포 밖 기록 파일)은 그대로다. (← 전체 구조)
- 새 훅은 넷이고 그중 둘이 막는다. 막는 훅은 레포 설정에 켠 레포에서만 막는다. (← 11. 공통 관심사)
- phase는 셋이고 PR도 셋이다. 한 검증 세션이 차례로 돌린다. 동시에 도는 phase는 없다. (← 12. 배포와 롤백)

| phase | 폴더 | 하는 일 | 바꿀 파일 | 출처 |
|---|---|---|---|---|
| 1 기록 | `phases/hnw-log/` | 달 파일 · 시험 가르기 · 거절 상세 · 신호 기록 | `hooks/lib/hook-log.sh` · `hooks/lib/rule_log.py` · `hooks/lib/prompt_kind.py`(새) · `hooks/hypothesis-gate.sh`(거름 부분) · `hooks/hooks.json` · 하네스 레포 `scripts/hook-usage.sh` | 4. 고른 안과 버린 안 |
| 2 새 훅 | `phases/hnw-hooks/` | 압축 뒤 다시 싣기 · 결과물 게이트 · 통째 읽기 | `hooks/lib/rule_log.py` · `hooks/stop-gate.sh`(새) · `hooks/lib/stop_gate.py`(새) · `hooks/whole-read.sh`(새) · `hooks/lib/whole_read.py`(새) · `hooks/hooks.json` · `templates/.claude/harness.json` | 4. 고른 안과 버린 안 |
| 3 지휘와 글 | `phases/hnw-seat/` | 짧은 판정 명령 · 옮겨진 노트 찾기 · 규칙 후보 세 줄 | `bin/harness-judged`(새) · `hooks/hypothesis-gate.sh`(명령 글자) · `skills/conductor/scripts/track_ledger.py` · `skills/conductor/references/ledger.md` · `skills/sdd/references/plan.md` · `skills/sdd/references/review.md` | 4. 고른 안과 버린 안 |

경로는 `plugins/claude-harness/` 기준이다. PR마다 버전 파일을 올린다.

## 계층 배치와 각 층의 책임

```mermaid
flowchart TD
  subgraph E[훅 등록 hooks.json]
    E1[PreToolUse Read ★]
    E2[Stop ★]
    E3[UserPromptSubmit ★]
    E4[SessionStart compact]
  end
  subgraph W[훅 껍데기 .sh]
    W1[whole-read.sh ★]
    W2[stop-gate.sh ★]
    W3[hypothesis-gate.sh ●]
  end
  subgraph L[hooks/lib]
    L1[whole_read.py ★]
    L2[stop_gate.py ★]
    L3[prompt_kind.py ★]
    L4[rule_log.py ●]
    L5[hook-log.sh ●]
  end
  F[(레포 밖 기록<br/>훅 기록 · 규칙 기록)]
  E1 --> W1 --> L1
  E2 --> W2 --> L2
  E3 --> W3 --> L3
  E3 --> L4
  E4 --> L4
  L4 --> L3
  W1 --> L5
  W2 --> L5
  L5 --> F
  L4 --> F
```

★ 새로 만든다 · ● 고친다

- 훅 껍데기(`.sh`): 훅 기록 한 줄을 남기고(`hook_log_on_exit`), 판정은 `lib`의 파이썬에 맡긴다. 막을 때 종료 코드와 알림 글을 낸다. (← 검증 세션)
- `hooks/lib`: 판정과 기록. 표준 라이브러리만 쓴다. (← 우리 칸)
- 레포 밖 기록: 쌓기만 한다. 훅은 지우지 않는다. (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  A[훅 입력 JSON] --> B[막는 훅]
  B -- 결과 한 줄 --> C[(훅 기록<br/>달 파일 ●)]
  B -- 막음: 코드 · 호출 id ● --> D[(규칙 기록<br/>달 파일)]
  E[압축 뒤 훅 ●] -- 규칙 본문 · 표식 --> M[모델 컨텍스트]
  E -- 다시 실음 ★ --> D
  P[프롬프트 훅 ★] -- 신호 ★ --> D
  C --> O[관측 도구 · 다른 레포]
  D --> O
  O -. 호출 id · 세션 · 시각 .-> T[(대화 기록)]
```

## 경계·의존 방향

- 플러그인의 훅과 스크립트는 개발 쪽 파일을 불러오지 않는다. 하네스 레포 `scripts/hook-usage.sh`가 플러그인이 쓴 기록을 읽는다. 방향은 지금과 같다. (← 우리 칸)
- `rule_log.py`는 `prompt_kind.py`를 불러 쓴다. `hypothesis-gate.sh`도 같은 파일을 부른다. 사람 프롬프트를 가르는 규칙은 `prompt_kind.py` 한 곳에만 둔다. (← 9. 열린 질문)
- 관측 도구는 기록 파일의 칸 이름에 기댄다. 있는 칸의 이름과 값은 바꾸지 않고 칸만 더한다. (← 10. 상세 설계)

## 상태 관리 규약

- 새 훅은 세션 사이에 상태를 두지 않는다. 결과물 게이트가 한 번 막았는지는 훅 입력의 `stop_hook_active`로 안다. (← 우리 칸)
- 기록 파일은 덧붙이기만 한다. (← 4. 고른 안과 버린 안)

## 불변 규칙

- R-1: 명령 원문과 프롬프트 원문은 어느 기록에도 쓰지 않는다. 칸에 들어가는 글자는 정한 꼴만 통과한다. (← 11. 공통 관심사)
- R-2: 훅은 기록 파일을 지우거나 옮기지 않는다. (← 4. 고른 안과 버린 안)
- R-3: 기록을 못 써도 훅이 하던 판정과 종료 코드는 그대로다. (← 8. 상황별 동작)
- R-4: 새 훅은 문제가 생기면(python3 없음 · 설정 못 읽음 · 예외 · 시간 초과) 지나간다. (← 우리 칸)
- R-5: 결과물 게이트와 통째 읽기는 레포 설정에 그 키가 있을 때만 막는다. (← 4. 고른 안과 버린 안)
- R-6: 결과물 게이트는 테스트 실패로 막지 않는다. 나눔 모드의 구현 세션에서는 테스트를 돌리지 않는다. (← 4. 고른 안과 버린 안)
- R-7: 규칙 기록의 있는 칸(`t` · `repo` · `session` · `at` · `commit` · `dirty` · `source` · `rule` · `result`)과 판정 원장 줄의 칸은 이름과 값을 바꾸지 않는다. (← 10. 상세 설계)
- R-8: 훅 기록 환경변수(`CLAUDE_HARNESS_HOOK_LOG`)가 있고 규칙 기록 환경변수가 없으면, 규칙 기록의 모든 줄은 그 파일 옆 `rule-log` 폴더로 간다. (← 4. 고른 안과 버린 안)
- R-9: 장부 스크립트는 세컨드브레인 밖의 파일을 읽거나 쓰지 않는다. 링크인 노트에는 쓰지 않고 멈춘다. `done` 하위 폴더에서 찾은 노트에도 같다. (← 8. 상황별 동작)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `hooks/lib/hook-log.sh` | 쓰는 자리를 `~/.claude/harness-hook-log/<YYYY-MM>.tsv`로 바꾼다. 크기 재기 · 잠금 · 옮기기와 `HOOK_LOG_MAX`를 지운다. 환경변수가 있으면 지금처럼 그 파일 하나에 쓴다 | 10. 상세 설계 |
| `hooks/lib/rule_log.py` | 기록 폴더를 정하는 함수 하나를 둔다(R-8). 거절 줄에 `tool` · `cmd` · `detail` · `call`을 더한다. `after-compact`가 본문과 표식을 낸다. `signal` 명령을 더한다 | 10. 상세 설계 |
| `hooks/lib/prompt_kind.py` | `hypothesis-gate.sh` 안에 있던 사람 프롬프트 가르기를 그대로 옮긴다. 종료 코드의 뜻(0 거름 · 3 · 4 질문함 답 · 그 밖 사람)도 그대로다 | 9. 열린 질문 |
| `hooks/hypothesis-gate.sh` | phase 1: 안에 든 파이썬 대신 `prompt_kind.py`를 부른다. phase 3: 지시문의 명령을 `harness-judged`로 바꾼다 | 9. 열린 질문 |
| `hooks/stop-gate.sh` · `hooks/lib/stop_gate.py` | 결과물 게이트. 규칙 이름 `[stop-gate]` | 6. 목표와 비목표 |
| `hooks/whole-read.sh` · `hooks/lib/whole_read.py` | 통째 읽기. 규칙 이름 `[whole-read]` | 6. 목표와 비목표 |
| `hooks/hooks.json` | 자기 줄 셋만 더한다: `PreToolUse`(matcher `Read`) · `Stop` · `UserPromptSubmit`의 `rule_log.py signal` | 12. 배포와 롤백 |
| `bin/harness-judged` | 짧은 판정 명령. `ledger.py append`를 부른다 | 9. 열린 질문 |
| `skills/conductor/scripts/track_ledger.py` | `note_file`이 적힌 자리에 없으면 같은 폴더의 `done` 아래를 본다. 찾은 자리의 상대 경로를 같이 돌려준다 | 4. 고른 안과 버린 안 |
| `skills/conductor/references/ledger.md` | 「노트가 옮겨졌으면 적지 못한다」 줄을 새 동작에 맞춘다 | 8. 상황별 동작 |
| `skills/sdd/references/plan.md` · `review.md` | 규칙 후보 세 줄 | 6. 목표와 비목표 |
| `templates/.claude/harness.json` | `hooks` 키와 설명 한 줄. 자기 키 줄만 고친다 | 9. 열린 질문 |
| 하네스 레포 `scripts/hook-usage.sh` | 달 파일 폴더와 옛 두 파일을 같이 읽는다 | 9. 열린 질문 |
| `hooks/lib/ledger.py` · `hooks/lib/paths.py` | 고치지 않는다 | 검증 세션 |

## 요청 하나 따라가기

켠 레포에서 타입 오류를 남긴 채 차례가 끝날 때다. (← 8. 상황별 동작)

1. Stop 이벤트가 `stop-gate.sh`를 부른다. 껍데기가 입력을 읽고 `stop_gate.py`에 넘긴다.
2. `stop_gate.py`가 git 최상위의 `.claude/harness.json`을 읽는다. `hooks.stopGate`가 참이 아니면 `skip:off`로 끝난다.
3. 브랜치 시작점 뒤 바뀐 파일과 커밋 안 한 파일을 모은다. 없으면 `skip:clean`이다.
4. `verify.typecheck`를 120초 제한으로 돌린다. 실패다.
5. 입력의 `stop_hook_active`가 거짓이므로 `{"decision": "block", "reason": "[stop-gate] …"}`를 낸다. 껍데기는 `HOOK_RESULT=blocked` · `HOOK_DETAIL=typecheck`로 끝난다.
6. `hook-log.sh`가 달 파일에 한 줄을 쓰고, `rule_log.py deny`가 규칙 기록에 `rule: stop-gate/typecheck` 줄을 쓴다.
7. 세션이 고치고 다시 끝낸다. 이번에는 `stop_hook_active`가 참이다. 타입 검사가 또 실패해도 막지 않고 `systemMessage` 한 줄만 낸다.

## 상세 설계

### 훅 기록 (← 10. 상세 설계)

- 자리: `${CLAUDE_HARNESS_HOOK_LOG:-$HOME/.claude/harness-hook-log/$(date +%Y-%m).tsv}`. 폴더가 없으면 만든다(본인만 읽는 권한).
- 한 줄의 칸은 그대로다: 시각 · 레포 · 훅 · 결과 · ms · 상세.
- 옛 파일(`harness-hook-log.tsv` · `.1`)은 건드리지 않는다.

### 규칙 기록 (← 10. 상세 설계)

- 폴더: `CLAUDE_HARNESS_RULE_LOG`가 있으면 그 폴더. 없고 `CLAUDE_HARNESS_HOOK_LOG`가 있으면 그 파일이 있는 폴더의 `rule-log`. 둘 다 없으면 `paths.rule_log_dir()`.
- 거절 줄에 더하는 칸. 훅 입력이 없으면(git 훅) 쓰지 않는다.

| 칸 | 값 | 꼴 | 출처 |
|---|---|---|---|
| `tool` | 훅 입력의 `tool_name` | `[A-Za-z_]{1,40}` | 9. 열린 질문 |
| `cmd` | Bash면 프로그램 이름. 프로그램이 `git` · `gh` · `npm` · `pnpm` · `yarn` · `docker` · `kubectl`이고 바로 다음 낱말이 그 프로그램의 하위 명령 목록에 있으면 하위 명령까지 | 프로그램 이름은 `[a-z0-9._-]{1,30}`. 하위 명령은 파일 위에 모은 목록의 낱말만. 안 맞으면 그 낱말을 안 쓴다 | 9. 열린 질문 |
| `detail` | 훅이 넘긴 상세 | `[A-Za-z0-9=+:_-]{1,60}`. 안 맞으면 칸을 안 쓴다 | 9. 열린 질문 |
| `call` | 훅 입력의 `tool_use_id` | `[A-Za-z0-9_-]{1,80}` | 9. 열린 질문 |

- `cmd`를 뽑는 법: 따옴표와 heredoc을 가린 뒤(`identifier_check.py`의 `mask_quotes` · `segments` · `strip_prefix`) 조각을 고른다. 훅이 막은 조각을 넘기면 그 조각이다. 기존 훅은 넘기지 않으므로(이번에 고치지 않는다) 첫 조각이다. 첫 조각이 `cd`면 그다음 조각이다. 앞에 둔 `변수=값`과 `sudo` · `env`는 뺀다. 프로그램 이름은 경로의 마지막 조각이다.
- 하위 명령은 프로그램 이름 바로 다음 낱말이 목록(프로그램마다 파일 위에 모은다)에 있을 때만 남긴다. 다음 낱말이 옵션이거나 목록에 없으면 프로그램 이름만 남긴다. 그래서 옵션의 값이 칸에 들어갈 수 없다.
- `rule` 칸은 지금 규칙 그대로 만든다. `detail` 칸은 따로 더한다.
- 새 줄 `at: "다시 실음"`: `mark`(표식 6자) · `chars`(낸 글자 수) · `files`(본문을 실은 파일 수) · `names`(이름만 낸 파일 수).
- 새 줄 `at: "신호"`: 칸은 `t` · `repo` · `session` · `at` · `signal`(잡힌 낱말 하나. 여럿이면 목록의 앞선 것)뿐이다. `commit` · `dirty` · `source`는 쓰지 않고, git 상태도 읽지 않는다.

### 압축 뒤 다시 싣기 (← 9. 열린 질문)

- 낼 글의 차례: 머리 줄(`[압축 뒤 다시 싣기] 표식 <6자>`) → 지금 단계 → 쓰는 스킬 → 규칙 판정 지침 → 규칙 파일마다 `--- <파일> (<걸린 파일>)`와 본문 → 이름만 내는 파일.
- 지금 단계: 대화 기록(`transcript_path`)의 assistant 글에서 마지막 `단계 시작: …` 줄. 없으면 칸을 안 낸다.
- 쓰는 스킬: 대화 기록의 Skill 도구 호출 이름. 겹치면 하나로, 뒤의 다섯까지. 「이 스킬의 글을 다시 읽고 이어 간다」 한 줄을 붙인다.
- 규칙 판정 지침: 단계 줄이 있을 때 낸다. 「계획 승인 앞에 한 번, 마지막 구현 step 뒤 리뷰 앞에 한 번 `rule-judge`를 부른다」.
- 규칙 본문: 지금처럼 그 세션에서 경로 조건으로 실린 파일. 냄새 목록(`code-smells.md`)은 뺀다. 파일을 실린 차례대로 본다. 넣으면 8,000자를 넘는 파일은 이름만 내고, 뒤의 파일은 들어가면 싣는다. 8,000자에는 앞의 칸들도 든다.
- 표식: `secrets.token_hex(3)`. 낼 때마다 새로 만든다.

### 신호 기록 (← 9. 열린 질문)

- `rule_log.py signal`. UserPromptSubmit에 건다. 어느 레포에서나 돈다. 하네스 설정이 없어도 돈다. 출력은 없다.
- `prompt_kind.py`가 사람이 친 글이라고 볼 때만 본다. 질문함 답도 사람이 친 글로 본다.
- 낱말: `매번` · `또` · `자꾸` · `계속` · `몇 번째` · `아까도`. 낱말 앞뒤가 한글 · 영문 · 숫자면 잡지 않는다. 그래서 「또는」 · 「또한」 · 「계속해」는 안 잡힌다. 조사가 붙은 꼴(「매번은」)도 안 잡힌다. 받아들인다.

### 결과물 게이트 (← 4. 고른 안과 버린 안)

- 켜는 키: `.claude/harness.json`의 `hooks.stopGate: true`.
- 명령: `verify.typecheck`와 `verify."$step".test`. 앱별 꼴이면 앱마다 그 폴더에서 돌린다. 읽는 법은 `skills/sdd/scripts/tests_pass.py`의 앱 목록과 같게 한다. `$step.test`가 없으면 테스트는 돌리지 않는다. 전체 `test`로 대신하지 않는다.
- 브랜치 시작점은 `tests_pass.py`의 `branch_start`와 같은 법으로 찾는다(원격 브랜치, 없으면 로컬 브랜치). `{since}`에 그 값을 넣는다. 못 찾으면 커밋 안 한 파일만 보고, 테스트는 돌리지 않는다.
- 구현 세션: 대화 기록의 첫 사람 프롬프트에 `세션 역할: 구현`이 있으면 테스트를 돌리지 않는다. 대화 기록을 못 읽어도 돌리지 않는다.
- 결과 낱말(훅 기록의 결과 · 상세): `skip`(`off` · `clean` · `noconfig`) · `pass` · `blocked`(`typecheck`) · `warn`(`typecheck-again` · `test` · `timeout`).
- 알림 글은 규칙 이름으로 시작한다. 막을 때는 막힌 것(명령과 출력의 끝 20줄) · 대신 할 일(오류를 고치고 끝낸다) · 여전히 되는 것(한 번 더 끝내면 막지 않는다)을 쓴다.
- `hooks.json`의 timeout은 300초다.

### 통째 읽기 (← 4. 고른 안과 버린 안)

- 키: `.claude/harness.json`의 `hooks.wholeRead`. 레포 기준 패턴 목록이다(`prompts/**`).
- 막는 조건을 모두 채울 때만 막는다: Read 입력에 `limit`이나 1보다 큰 `offset`이 있다 · 파일이 git 최상위 안이고 패턴에 맞는다 · 파일이 30KB 이하다 · 정한 범위가 파일 전체를 덮지 않는다.
- 막는 법: 종료 2와 stderr. 글은 `[whole-read]`로 시작하고, 막힌 것(파일과 받은 `offset` · `limit`) · 대신 할 일(두 칸 없이 다시 읽는다) · 여전히 되는 것(패턴 밖 파일과 30KB를 넘는 파일)을 쓴다.

### 짧은 판정 명령 (← 4. 고른 안과 버린 안)

- 꼴: `harness-judged <h><r><a> [inbox]`. 세 글자는 차례로 hyp · rec · acc이고 `t`나 `f`다. 예: `harness-judged tff`.
- 레포 이름은 지휘 설정이 있으면 지휘 자리 폴더의 이름이다(부르는 폴더와 상관없이 값이 같다. 옛 지시문은 훅이 지휘 자리에서 계산한 값을 박았다). 지휘 설정이 없으면 지금 폴더의 git 최상위 폴더 이름이다. `ledger.py`가 받지 않는 글자면 `unknown`이다.
- 종료 코드와 stderr는 `ledger.py append`의 것을 그대로 낸다. 꼴이 틀리면 종료 2다.
- 훅이 내는 지시문은 `python3 "…/ledger.py" append repo=… hyp=… rec=… acc=…` 자리를 `harness-judged <t|f><t|f><t|f>`로 바꾼다. 질문함 답이면 ` inbox`를 붙인다.
- 옛 세션은 세션 시작 때의 지시문을 계속 쓴다. `ledger.py append`는 그대로 받는다.

### 옮겨진 할 일 노트 (← 4. 고른 안과 버린 안)

- `note_file(rel)`: `<세컨드브레인>/<rel>.md`가 없으면 `<rel의 폴더>/done/<rel의 이름>.md`를 본다. 세컨드브레인 밖 검사는 찾은 파일에도 한다.
- 찾은 자리의 상대 경로를 같이 돌려준다. `vault_plan`의 링크 검사와 `log_line`의 링크는 그 경로를 쓴다. 장부의 「할 일 노트」 칸은 고치지 않는다.

### 규칙 후보 세 줄 (← 6. 목표와 비목표)

| 문장 | 넣을 곳 | 출처 |
|---|---|---|
| 옛 이름이 0줄인지 재는 명령을 쓰기 전에, 새 이름이 옛 이름을 품는지 먼저 본다. 품으면 새 이름 글자를 지우고 센다 | `plan.md`의 「금지사항 명시」 줄 아래 | 10. 상세 설계 |
| 승인 칸 · 표 칸의 이름을 바꾸는 step은 그 이름을 따로 적은 글을 레포 전체에서 찾아 같은 step에 넣는다 | `plan.md`의 「기준을 바꾸면 따로 적은 줄을 한 step에」 줄 아래 | 10. 상세 설계 |
| 시험 독자의 대상은 절차 글이 든 레포를 복제해 만든다. 다른 레포의 기록을 섞지 않는다 | `review.md`의 `test-reader` 대상 줄. 옛 두 줄(「없으면 원격 없는 임시 레포를 쓴다. 절차 글과 대상만 임시 폴더에 복사해 넘긴다」 · 「임시 레포에는 … 가장 작은 꼴을 넣는다」)을 새 문장으로 바꾼다 | 4. 고른 안과 버린 안 |

문장마다 이유 한 구절을 같이 쓴다. `review.md`는 리뷰 기준 글이라 phase 3 PR은 글 리뷰를 받고 사람이 머지한다. PR 본문에 그 글의 diff를 따로 보인다.

## 공통 관심사

- 보안: R-1. `cmd` · `detail` · `signal`은 정한 꼴과 목록만 통과한다. 기록 폴더는 `0700`, 파일은 `0600`이다. (← 11. 공통 관심사)
- 개인정보: 신호 줄에는 낱말 하나뿐이다. 사용자의 말은 대화 기록에만 있다. (← 9. 열린 질문)
- 운영: 훅 기록은 한 달에 약 19MB씩 는다(5일 치로 잰 체감치). 지우는 일은 관측 도구가 한다. 그때까지는 사람이 폴더를 본다. (← 5. 트레이드오프)
- 비용: 결과물 게이트는 켠 레포에서 바뀐 파일이 있는 차례 끝마다 타입 검사 시간을 쓴다. (← 5. 트레이드오프)
- 검증 명령 읽기: `verify`를 읽는 곳이 하나 는다(`stop_gate.py`). 읽는 법을 바꿀 때 같이 볼 곳이 여섯이 된다. 회고에 규칙 후보로 적는다. (← 검증 세션)

## 테스트 전략

- 이 레포에는 테스트가 없다. step은 모두 `tdd: false`다. (← 우리 칸)
- 확인은 수용 조건마다 실행 출력으로 한다. 훅 스크립트에 입력 JSON을 넣어 돌린 출력과, 훅마다 실제 세션에서 한 번 돈 출력 둘 다 낸다. (← 우리 칸)
- 손으로 돌릴 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 파일로 준다. 진짜 기록이 안 바뀐 것을 줄 수로 본다. (← 테스트 계획)
- 실제 세션 확인은 원격 없는 임시 레포에서 한다. 플러그인 폴더를 붙여 새 세션을 연다. 결과물 게이트와 통째 읽기는 그 레포의 설정에 키를 켠다. (← 우리 칸)
- 압축 뒤 다시 싣기는 실제 세션을 압축한 뒤 표식을 되물어 본다. 표식은 낼 때 새로 만들어 요약에 없다. (← 테스트 계획)
- 평소 검증: `bash scripts/syntax-check.sh`. PR 전: `bash scripts/local-verify.sh`. (← 우리 칸)

## 배포와 롤백

- 순서: phase 1 → 2 → 3. PR마다 버전을 올리고, 머지 전에 main을 받아 `hooks.json`과 버전 줄을 맞춘다. (← 12. 배포와 롤백)
- phase 1을 되돌리면 훅은 옛 파일에 다시 쓴다. 달 파일은 남는다. (← 12. 배포와 롤백)
- phase 2를 되돌리면 새 훅 등록이 사라진다. 레포 설정의 `hooks` 키는 남아도 읽는 곳이 없다. (← 12. 배포와 롤백)
- phase 3을 되돌리면 지시문이 옛 명령으로 돌아간다. 그 사이 쌓인 원장 줄은 칸이 같아 그대로 읽힌다. (← 12. 배포와 롤백)
- 새로 연 세션부터 새 훅이 돈다. 떠 있는 세션은 옛 훅과 옛 지시문을 쓴다. (← 검증 세션)

## ADR 문턱을 못 넘은 기술 결정

- 훅 기록 자리는 `~/.claude/harness-hook-log/`다. 경로 계약(`paths.json`)에 넣지 않는다. 훅 기록은 Bash 호출마다 쓰여 계약 파일을 읽는 프로세스 하나를 아낀다. 관측 도구는 이 자리를 계약에서 읽을 수 없어 글자로 안다. 결정 주체: 트랙. (← 9. 열린 질문)
- 사람 프롬프트 가르기는 `prompt_kind.py`로 옮긴다. 판정 훅과 신호 기록이 같은 규칙을 쓴다. 결정 주체: 트랙. (← 9. 열린 질문)
- 결과물 게이트는 껍데기와 파이썬 두 파일로 둔다. 다른 막는 훅과 같은 꼴이라 훅 기록과 거절 줄이 같은 길로 남는다. 결정 주체: 트랙. (← 검증 세션)
- 짧은 판정 명령은 `claude-harness`에 하위 명령으로 넣지 않고 새 파일로 둔다. `claude-harness`는 파일을 쓰지 않는다는 약속이 있다. 결정 주체: 트랙. (← 9. 열린 질문)
