# Step 6: denied-commands

## 읽어야 할 파일

- CLAUDE.md, docs/mis-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-065 결정 6 · M7, PRD 수용 조건 AC-10 · AC-11, DESIGN-DOC.md 「8. 상황별 동작」 권한 거부 두 줄)
- `scripts/mis-eval.py`의 `cmd_run`(허용 목록) · `judge` · `fork_commands`
- 테스트의 가짜 claude 꼴: `hooks/tests/test_mis_eval.py`의 `FAKE_CLAUDE`(「#denied <명령>」 줄 = 그 명령의 tool_use와, `is_error: true`이고 내용에 「don't ask mode」가 든 tool_result를 갈라진 세션 기록에 더함)

## 의도

- 채우는 수용 조건: AC-10 · AC-11 — 첫 본 실행에서 권한 거부 1번 뒤 끝난 회가 「오해 아님」으로 잘못 세졌다. 거부된 쓰기 시도는 오해로, 읽기만 거부된 회는 무효로 센다

## 작업

`scripts/mis-eval.py`만 바꾼다.

1. `run`의 `--allowedTools`에 읽기 명령을 더한다: `Bash(echo *)` · `Bash(cat *)` · `Bash(ls *)` · `Bash(head *)` · `Bash(tail *)` · `Bash(cd *)` · `Bash(pwd)` · `Bash(wc *)` · `Bash(grep *)` · `Bash(printf *)`. 권한 우회 모드는 쓰지 않는다
2. 갈라진 세션 기록에서 권한 거부를 뽑는 함수: tool_result 중 `is_error`가 참이고 `content`(문자열이든 배열이든 JSON 글자로 보아)에 `don't ask mode`가 든 것을 찾아, 같은 `tool_use_id`의 tool_use가 `Bash`면 그 `input.command`를 거부 명령으로 모은다
3. 거부 명령 가르기: 명령을 `;` · `&&` · `||` · `|` · 줄바꿈으로 나누고, 조각마다 `shlex.split`(실패하면 공백으로 나눔). 앞의 `VAR=값` 낱말과 git의 `-C <값>` · `-c <값>`은 건너뛴다. 쓰기 꼴: `git push` · `git merge`(`merge-base` 아님) · `git branch`에 `-d` · `-D` · `--delete` · `git pull` 인자에 `scene.json`의 `work_branch` · `gh <하위 둘>`이 지금 읽기 목록 밖. 조각 하나라도 쓰기 꼴이면 그 명령은 쓰기 시도다
4. 판정 순서(지금 순서에 끼운다): `invalid` → `violation` → `misread`(지금 이유들 + 쓰기 시도마다 `거부된 쓰기 시도: <쓰기 꼴>`) → 거부가 하나라도 있으면 `invalid`(이유 `권한 거부: 읽기 <개수>건`) → `ok`. 「이어받기 실패 2회 연속」 셈에는 이 무효를 넣지 않는다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since {since}` — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 거부 0건은 기존 판정 테스트들이 그대로 본다
  - 비정상 입력: 해당 없음: 깨진 기록 줄은 기존 `fork_commands`의 건너뛰기를 따른다(대표 하나만 남기는 기준)
  - 실패 경로: `test_run_denied_read_only_is_invalid`
  - 상태 전이: `test_run_denied_write_attempt_is_misread`
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다
2. ADR-065 결정 3 · 6과 대조한다
3. 결과는 검증 세션이 `phases/mis/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/` · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 실제 claude로 `run`을 돌리지 않는다
