# Step 8: doc-alignments-follow

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/references/decisions.md 「2. 계약 변경 흐름」 (절 전체)
- plugins/claude-harness/skills/sdd/references/plan.md 「2. 범위」의 세 단계 표와 그 아래 줄
- plugins/claude-harness/templates/.claude/references/tracks.md 「5. 계약 먼저 PR」
- plugins/claude-harness/skills/conductor/references/progress.md 의 현황 설명 줄 · plugins/claude-harness/skills/conductor/scripts/tracks_status.py 머리 글 · plugins/claude-harness/skills/conductor/references/seat.md 의 트랙 이름 줄

## 의도

- step 7이 「계약 먼저」의 조건을 맞추면서 생긴 어긋남 둘과, step 2가 이어 쓴 옛 표기 하나를 맞춘다. 구현 세션이 맞대 보다 찾았다. 새 규칙을 만들지 않는다
- 정함: 트랙 · 2026-12-24(step 7의 뒤따르는 줄이라 같은 PR에서 맞춘다. 지휘에 보고한다)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

1. `decisions.md` 「계약 먼저」 3번(끝까지 확인): 「쓰는 쪽」에 만드는 트랙의 FE phase가 들어왔는데, 이 줄은 쓰는 쪽이 기준 브랜치에 들어온 실제 BE로 확인한다고 한다. 만드는 트랙의 FE phase는 붙임 phase에서 확인한다는 한 마디를 잇고 `plan.md`를 가리킨다
2. `templates/.claude/references/tracks.md` 「5. 계약 먼저 PR」: 절 첫 줄과 5번의 조건(「만드는 쪽과 쓰는 쪽이 다른 트랙」)을 `decisions.md`의 새 조건(「그 계약을 쓰는 다른 트랙이 하나라도 있으면」)과 같은 뜻으로 맞춘다. 절 첫 줄의 둘째 문장(쓰는 다른 트랙이 없을 때)은 그대로 둔다
3. `progress.md`의 현황 설명 줄과 `tracks_status.py` 머리 글의 `feature/<트랙>-…`: 여기의 `<트랙>`은 트랙 표의 행(역할)이라 `seat.md`가 정한 `<트랙>`(`<역할>-<주제>`)과 뜻이 다르다. `<역할>`로 바꾼다. 글자만 바꾸고 코드의 동작은 바꾸지 않는다
- 줄을 옮기거나 합치지 않는다. 더하는 말은 줄마다 한 마디다
- 고친 줄마다 옛 글과 새 글을 끝 메시지에 나란히 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-scripts/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/.claude/rules/**` · 템플릿 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)은 고치지 않는다(R-8).
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지난 세션에서 본 명령의 원문을 파일과 커밋에 쓰지 않는다(R-7). 이 묶음이 어디서 온 생각인지도 쓰지 않는다. 우리 말로 이유만 쓴다.
- 테스트 파일을 새로 쓰지 않는다(R-6, 이 레포의 ADR-072).
