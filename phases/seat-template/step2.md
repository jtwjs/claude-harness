# Step 2: seat-check

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/seat-template-2026-11-29/{PRD,ARCHITECTURE,ADR}.md`
- `plugins/claude-harness/skills/harness-init/scripts/seat_setup.py`(step 1 결과. 읽기 · 비교 함수를 불러 쓴다)
- `plugins/claude-harness/hooks/lib/conductor.py`
- `plugins/claude-harness/hooks/conductor-context.sh:44-47`(origin 주소에서 `owner/repo`를 뽑는 정규식)
- `hooks/tests/test_seat_check.py`(검증 세션이 쓴 테스트. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-17~AC-20
- 이유: 연결이 끊겨도 세션은 평소처럼 열려서 아무도 모른다. 끊긴 곳과 고칠 방법을 보여 줘야 한다.

## 작업

`plugins/claude-harness/skills/harness-init/scripts/seat_check.py`를 만든다. 파일을 쓰지 않는다. 명령과 종료 코드는 ARCHITECTURE 「스크립트 계약」이 정본이다.

- `links [<폴더>]`: 폴더 기본값은 지금 폴더다. 설정이 없거나 깨졌거나, 폴더가 지휘 자리가 아니거나, `secondBrain` 칸이 없으면 `건너뜀: <이유>`를 내고 종료 0이다. 지휘 자리 판정은 `conductor.is_seat`을 쓴다.
  - 세컨드브레인 경로 → 연결 목록 → 칸마다 대상이 있는지 · 실제로 연결됐는지를 본다. 경로나 연결 목록을 읽을 수 없으면 그 ⚠️만 내고 끝난다. 나머지는 하나가 끊겨도 끝까지 본다.
  - 이상이 없는 연결은 `✅ <칸>: <값>`, 끊긴 연결은 `⚠️ <칸>: <값> — <무엇이 끊겼나>. 고칠 방법: <한 줄>`을 낸다. 세컨드브레인 경로의 칸 이름은 `secondBrain.path`, 연결 목록 파일은 `연결 목록`으로 적는다. 연결 하나에 ⚠️는 한 줄이다. 연결 목록에 칸이 없으면 `연결 안 함: <칸>`을 낸다. ⚠️로 세지 않는다.
  - 남은 연결은 `알림: `으로 낸다. ⚠️로 세지 않는다.
  - 보드는 훅에 적힌 명령이 아니라 연결 목록의 보드를 지휘 폴더에서 직접 한 번 돌린다. 훅 명령은 실패해도 종료 0이라 실패를 가린다. 15초를 넘기면 자식 프로세스까지 끝내고 ⚠️를 낸다. 제한은 테스트에서 줄일 수 있게 `CLAUDE_SEAT_BOARD_TIMEOUT`(초, 기본 15)으로 읽는다. 보드의 출력은 옮기지 않는다.
- `hub <레포 폴더>`: 설정이 없거나 깨졌거나 `secondBrain`이나 `hubs` 칸이 없으면 `건너뜀: <이유>`, 종료 0이다.
  - 있으면 `허브 있음: <owner>/<repo>`(종료 0), 없으면 `허브 없음: <owner>/<repo>`와 지휘에 「허브 만들기」를 알리라는 한 줄(종료 1), 판정할 수 없으면 `확인 못 함: <이유>`(종료 2)를 낸다.
  - 판정할 수 없는 경우: origin이 GitHub가 아니다 · 세컨드브레인이나 연결 목록이나 허브 폴더를 읽을 수 없다(`hubs` 값이 절대 경로이거나 `..`가 있는 경우 포함) · 맞는 허브를 찾지 못했는데 읽지 못한 마크다운이 있다.
  - 허브 폴더 아래 `.md`를 본다. 점으로 시작하는 폴더는 빼고 깊이는 제한하지 않는다. 맨 첫 줄이 `---`인 파일에서 다음 `---` 전까지만 맨 위 설정으로 본다. 닫는 `---`가 없으면 맨 위 설정이 없는 것으로 본다. 들여쓰지 않은 `repo:`만 센다. 따옴표와 뒤에 붙은 ` # 주석`은 벗기고, 대소문자를 구분하지 않고 비교한다. 파일 이름과 다른 칸은 보지 않는다(ADR-029 Q7).
  - 허브의 경로 · 내용 · 다른 레포의 값은 어떤 경우에도 출력하지 않는다.

## Acceptance Criteria

- 개발 중: `python3 -m unittest hooks/tests/test_seat_check.py`
- 판정: `verify.$step.test`
- 엣지 5축:
  - 빈 값·경계: `test_without_config_or_second_brain_is_skipped`, `test_empty_repo_value_is_not_a_hub`
  - 비정상 입력: `test_body_and_comment_repo_lines_do_not_count`
  - 실패 경로: `test_each_broken_link_has_a_fix`, `test_failing_or_slow_board_is_reported`, `test_missing_second_brain_is_reported`, `test_unreadable_origin_is_not_a_missing_hub`
  - 상태 전이: `test_healthy_seat_passes`, `test_missing_hub_tells_the_conductor`
  - 동시성: 해당 없음: 파일을 쓰지 않는다

## 검증 절차

1. 위 AC 명령을 실행한다. 이 레포에는 typecheck · build 명령이 없다(`.claude/harness.json`의 `verify`에 `test`만 있다).
2. `docs/seat-template-2026-11-29/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」과 대조한다.
3. 결과는 검증 세션이 판정 스크립트를 돌린 뒤 `phases/seat-template/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `.claude/harness.json`과 `hooks/test-map.tsv`도 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽거나 쓰지 않는다. 레포 안 `.claude/`는 예외다. 실제 지휘 폴더는 고치지 않고, 지시문이 허용한 설계서만 읽는다. 세컨드브레인은 읽지도 고치지도 않는다. 직접 돌려 볼 때는 임시 `HOME`과 `CLAUDE_CONDUCTOR_CONFIG`를 쓴다.
- 레포에 사람 이름 · 실제 경로 · 세컨드브레인 폴더 이름을 쓰지 않는다. 재귀 강제 삭제 명령을 쓰지 않고, 임시 폴더는 그대로 둔다.
- 멈춤 조건: 문서에 없는 설계 결정(스키마 · API 계약 · 에러 처리 · 삭제 · 보안)이 필요하면 추측하지 말고 blocked로 알린다.
