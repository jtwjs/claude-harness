# Step 1: entry-source-kinds

## 읽어야 할 파일

- CLAUDE.md, docs/cin-2026-12-17/{PRD,ARCHITECTURE,ADR}.md
- docs/cin-2026-12-17/DESIGN-DOC.md 「10. 상세 설계」 첫 항목(`learning-lists.md`)
- `plugins/claude-harness/docs/learning-lists.md` 「source_kind」 절(지금 네 줄의 꼴: `- <값> — <설명>`)
- `plugins/claude-harness/scripts/catalog_card.py` `_load_lists`(줄을 `" — "` 앞에서 잘라 값으로 읽는다). 고치지 않는다
- 이 step 테스트: `hooks/tests/catalog-card.sh` 케이스 `cc-entry-source-kinds-known`(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-1 — 입구 다섯의 `source_kind`가 목록 문서에 있어 검사가 `new`로 알리지 않는다

## 작업

- `plugins/claude-harness/docs/learning-lists.md` 「source_kind」 절 끝에 다섯 줄을 더한다. 꼴은 기존 줄과 같다(`- <값> — <설명>`)
  - `review` — 리뷰 지적 카드(`sdd` ③ REVIEW에서 고친 🔴 · 🟡)
  - `design` — 설계 카드(설계서 「고른 안과 버린 안」)
  - `adr` — ADR 카드(ADR 블록)
  - `pitfall` — 비명백 함정 카드(`non-obvious-patterns.md`에 더한 줄)
  - `root-cause` — 버그 원인 카드(`root-cause-debugger`가 확정한 원인)
- 다른 절(기술 카테고리 · 문제 분야)은 고치지 않는다. `catalog_card.py`는 고치지 않는다(ADR-066 계약, 지시문 「꼭 필요할 때만」)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 레포 `verify`에 typecheck · lint · build는 없다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 목록에 값을 더하는 일이라 경계 입력이 없다. 목록 밖 값은 기존 `cc-unknown-source-kind-new`가 본다
  - 비정상 입력: 해당 없음: 꼴 검사는 바뀌지 않는다(기존 `cc-missing-source-kind`)
  - 실패 경로: 해당 없음: 검사 스크립트를 고치지 않는다
  - 상태 전이: 해당 없음: 상태가 없다
  - 동시성: 해당 없음: 읽기만 한다
- 정상 작동: `cc-entry-source-kinds-known` — 다섯 값마다 작업 요약 한 줄 카드가 종료 0이고 `new.source_kind`가 비었다(AC-1)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/cin-2026-12-17/ARCHITECTURE.md` 불변 규칙(카드 꼴 · 검사 스크립트 그대로).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/cin/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포다. 사람 이름 · 개인 경로 · 지식 저장소 이름을 쓰지 않는다.
