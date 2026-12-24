# Step 8: shared-without-contract

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/templates/.claude/references/tracks.md (통째로)

## 의도

- 채우는 수용 조건: AC-21. API 계약은 `shared`에서 고치는 것이 아니다(사용자, 2026-12-24). `shared`는 같은 파일을 두 곳에서 고치는 것을 막는 자리이고, 계약에 필요한 것은 차례다. 한 장의 `shared` 절과 `tracks.md` 틀의 목록 줄만 맞춘다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

`plugins/claude-harness/docs/worktrees.md` 5절

- 첫 문단의 예에서 API 계약을 뺀다: 「공유 파일 목록에 든 파일은 `shared` 워크트리에서만 고친다. 공유 타입 · 루트 설정이 흔한 예다」
- 「계약을 제공 트랙이 고치는 레포 … 넣으면 제공 트랙의 계약 커밋이 막힌다」 문단을 다음으로 바꾼다: 「API 계약은 공유 파일 목록에 넣지 않는다. 계약에 필요한 것은 고치는 자리가 아니라 차례다. 만드는 쪽이 계약 변경을 먼저 합치고 쓰는 쪽이 받는다(그 레포 `tracks.md` 「계약 먼저 PR」). 목록에 넣으면 만드는 쪽의 계약 커밋이 막힌다」
- 마이그레이션 줄은 그대로 둔다(목록에 경로가 있으면 `shared`에서 먼저)

`plugins/claude-harness/templates/.claude/references/tracks.md`

- 「훅이 보는 목록은 … 이 표와 같게 둔다」 줄: 「이 표와 같게 둔다」를 「이 표에서 고치는 곳이 `shared`인 행과 같게 둔다. 계약 행은 넣지 않는다」로 고친다. 표의 칸 이름이 다르면 그 표의 글자에 맞춘다
- 「계약 먼저 PR」 절과 공유 구역 표의 계약 행은 고치지 않는다(다음 글 PR에서 다룬다)

- 그 밖의 줄은 고치지 않는다. 고친 뒤 두 글에서 「계약」이 든 줄을 다시 읽고, 서로 어긋나는 줄이 남았으면 끝 메시지에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-docs/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
