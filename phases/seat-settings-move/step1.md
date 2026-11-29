# Step 1: seat-effort-wording

브랜치 `feature/seat-settings-move`(PR 1).

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`, `docs/seat-settings-move-2026-11-30/{PRD,ARCHITECTURE}.md`
- `hooks/tests/test_seat_setup.py`(검증 세션이 고친 테스트. 구현 세션은 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-8
- 이유: 새 지휘 자리가 정한 effort와 문구로 시작한다. 있는 자리의 값은 그대로 둔다.
- AC-4(ADR-019 「갱신」 줄)는 검증 세션이 문서 커밋에서 채운다. AC-9는 검증 세션이 확인한다.

## 작업

`plugins/claude-harness/templates/seat/`의 두 파일만 바꾼다.

1. `.claude/settings.json`: `effortLevel`을 `xhigh`에서 `high`로 바꾼다.
2. `CLAUDE.md.tmpl`: 「결정은 GitHub 이슈와 ADR에 남긴다.」를 아래 글로 바꾼다. 같은 줄 뒤의 「대화 기억으로 상태를 잇지 않는다.」는 그대로 둔다.

   > 레포의 설계 결정은 GitHub 이슈와 ADR에 남긴다.

지킬 것

- 승인된 글이다. 한 글자도 바꾸지 않는다.
- `seat_setup.py`와 「설계서는 이 폴더의 …」 줄은 이 step에서 바꾸지 않는다.

## Acceptance Criteria

- `bash hooks/test.sh --since HEAD` 통과(`.claude/harness.json`의 `verify.$step.test`, `{since}`는 커밋 전이라 `HEAD`). `verify.typecheck` · `verify.build`는 설정에 없다.
- 엣지 5축(있는 테스트의 기대값만 바꾼다. 새 테스트는 만들지 않는다):
  - 빈 값·경계: `test_empty_folder_creates_everything` · `test_without_second_brain`
  - 비정상 입력: 해당 없음: 입력 처리를 바꾸지 않는다
  - 실패 경로: 해당 없음: 쓰기 순서와 멈춤 조건을 바꾸지 않는다
  - 상태 전이: `test_human_files_are_preserved`(있던 `xhigh`가 남고 알림이 나온다)
  - 동시성: 해당 없음: 확인값 계산을 바꾸지 않는다
- 문구 AC는 테스트를 만들지 않는다(ADR-028 결정 7). 검증 세션이 파일을 승인된 글과 비교한다.

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 바뀐 파일이 위 두 파일뿐인지 본다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/seat-settings-move/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일과 `.claude/harness.json` 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 지난 기록의 `xhigh`도 그대로 둔다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 추가하는 줄에 사람 이름, 실제 경로, 세컨드브레인 폴더 이름, 비공개 레포 이름, 작업 도구 이름을 넣지 않는다. 커밋하기 전에 추가한 줄을 확인한다.
- 이 step만의 멈춤 조건: 위 두 파일 말고 다른 파일을 바꿔야 하거나 승인된 글을 바꿔야 하면 blocked.
