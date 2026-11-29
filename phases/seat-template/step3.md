# Step 3: seat-docs

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/seat-template-2026-11-29/{PRD,ARCHITECTURE,ADR}.md`
- `plugins/claude-harness/docs/principles/write-for-agents.md`
- 아래 「작업」의 네 파일과 `plugins/claude-harness/skills/harness-init/scripts/{seat_setup,seat_check}.py`

## 의도

- 채우는 수용 조건: AC-21, AC-22(새 스킬 0 · 새 훅 0 · 개인 경로)
- 이유: 스크립트를 언제, 어떤 순서로 부르고 어디서 사람의 승인을 받는지 스킬이 알려야 한다.
- `tdd: false`: 글만 바뀐다. ADR-028은 문구만 보는 테스트를 두지 않는다. 리뷰에서 수용 조건과 대조한다.

## 작업

대문자 경고 · 굵은 글씨 같은 강조 대신 평범한 문장으로 쓴다. 명령은 `${CLAUDE_PLUGIN_ROOT}` 절대 경로로 적는다. 스크립트의 출력 형식은 옮겨 적지 않고, 종료 코드마다 할 일만 적는다. 개인 경로와 세컨드브레인 폴더 구조는 쓰지 않는다.

- `skills/harness-init/SKILL.md`
  - description에 지휘 자리를 까는 말을 더한다. 상시 실리는 글이라 짧게 쓴다.
  - 업그레이드 모드(§0) 앞에 「지휘 자리 모드」 절을 둔다. 사용자가 지휘 자리를 깔아 달라고 할 때만 들어가고, 이 절만 하고 끝낸다. 애매하면 레포에 깔지 지휘 자리를 깔지 묻는다.
  - 순서: 세 값 묻기(지휘 폴더는 지금 폴더를 추천, 설정에 있는 값은 다시 묻지 않고 보여 준다) → `plan` → 종료 1이면 물을 것을 하나씩 묻고 승인받은 플래그만 붙여 다시 `plan` → 계획 전체를 보여 주고 승인 → 같은 인자와 확인값으로 `apply` → 새 세션 안내
  - 범위(스크립트 밖에서 파일을 직접 고치지 않는다), 보고 형식, 재시도 상한, 애매할 때 기본값(쓰지 않고 묻는다)을 적는다. 자리 바꾸기를 거절하면 바로 끝낸다. 확인값이 다르면 계획을 다시 보여 주고 승인받는다. 종료 3이면 쓴 것과 못 쓴 것을 알리고 원인을 고친 뒤 `plan`부터 다시 한다.
  - 새 세션 안내: 폴더 신뢰와 외부 문서 승인 창은 사람이 누른다. 외부 문서를 승인하지 않으면 원칙과 지휘 규칙을 못 읽을 수 있다. 연결 확인은 새 세션에서 `/harness-doctor`로 한다.
  - 레포 설치의 마지막(§7)에 `hub` 확인을 더한다. 허브가 없으면 지휘에 「허브 만들기」를 알리라고 안내한다. 「확인 못 함」도 그대로 알린다. 어떤 결과든 레포 설치는 막지 않고, 레포에 세컨드브레인 경로를 쓰지 않는다. 허브 파일은 열지 않는다.
- `skills/harness-doctor/SKILL.md`: §9 뒤에 「§10 지휘 자리 연결」을 더한다. `links`를 돌려 ⚠️와 고칠 방법을 그대로 싣고, 「건너뜀」이면 「해당 없음」으로 적는다. 이 검사는 보드를 한 번 실행한다고 알린다. 첫머리의 「§0~§9」도 맞춘다. description은 바꾸지 않는다.
- `skills/conductor/references/seat.md`: 설정 예시에 `secondBrain.path`를 더한다. 연결 목록의 자리와 네 칸을 적는다(정본은 ADR-029). 연결 목록을 고치면 지휘 자리 모드를 다시 돌려야 한다. 칸이 없으면 지금과 똑같이 동작한다.
- 루트 `README.md`: `harness-init` 행과 `~/.claude/conductor.json` 행의 설명만 맞춘다.

## Acceptance Criteria

- `verify.$step.test` 통과(`readme-index` · `plugin-paths` 포함)
- 새 `SKILL.md` 0개, `plugins/claude-harness/hooks/hooks.json` 무변경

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
