# Step 10: name-leftovers

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21
- plugins/claude-harness/skills/sdd/references/implement.md: 「구현 세션 열기」
- plugins/claude-harness/skills/conductor/references/session-end.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/templates/.claude/references/tracks.md (통째로)

## 의도

- 채우는 수용 조건: AC-21. step 9 뒤에 남은 이름 어긋남 셋을 맞춘다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

- `implement.md` 「닫기」 줄의 끝 문장 「`<레포>-<트랙>-impl`로 시작하는 이름으로 찾아 닫는다」를 「위 「이름」 줄의 꼴로 찾아 닫는다」로 바꾼다
- `tracks.md` 틀과 `dispatch.md`에서 역할 워크트리의 브랜치를 `feature/<트랙>-<주제>`로 적은 두 줄(step 9 때 9줄 · 121줄)을 `feature/<역할>-<주제>`로 맞춘다. `dispatch.md`의 다른 `feature/<트랙>-…` 줄과 `progress.md` · 현황 스크립트는 고치지 않는다(셋째 묶음에서 현황 스크립트와 같이 본다)
- `session-end.md`의 닫는 꼴 두 줄(「작업의 끝」 3번의 닫는 순서 · 「못 닫은 세션」): `<레포>-<트랙>`과 글자가 똑같은 이름도 닫는 꼴에 넣는다. 꼬리표 없이 연 세션(세션 하나 모드 · 기능 묶음)의 이름이 그 꼴이다. `web-pay`와 `web-pay-card`는 글자가 달라 섞이지 않는다
- 그 밖의 줄은 고치지 않는다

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
