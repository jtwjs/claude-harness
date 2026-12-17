# Step 1: check-form

## 읽어야 할 파일

- CLAUDE.md, docs/ckp-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-068 결정 4가 이 step의 계약)
- docs/ckp-2026-12-17/DESIGN-DOC.md 「10. 상세 설계」의 `check` 항목
- `plugins/claude-harness/scripts/catalog_card.py` `check`(개념 블록 읽기 · `FIELDS` · `concepts.append`)
- 이 step 테스트: `hooks/tests/catalog-card.sh`(검증 세션이 커밋한다). 기본 카드의 두 개념에 `form` 줄이 들어간다

## 의도

- 채우는 수용 조건: AC-1 · AC-2 — 종류가 빠지거나 틀린 카드가 보내기 전에 걸린다

## 작업

- `plugins/claude-harness/scripts/catalog_card.py`만 고친다
  - 개념 블록 칸에 `form`을 더한다. 값 목록은 파일 위쪽 상수 하나(`FORMS`)로 둔다. 값은 ADR-068 D5를 따른다
  - 칸이 없거나 비면 지금 다른 칸과 같은 글(`개념 N(<name>): form 없음`)로 걸린다
  - 값이 둘 밖이면 `개념 N(<name>): form 은 지식 · 패턴 중 하나 (<값>)`으로 걸린다. 종료 1이다
  - 한 블록에 두 번 나오거나 `name` 줄 앞에 나오면 지금 다른 칸과 같이 걸린다
  - 출력 JSON의 개념마다 `"form": "<값>"`을 싣는다. `new`에는 넣지 않는다
- 열쇠 줄 · 작업 요약 · 「내 한 줄」 검사와 `to`는 바꾸지 않는다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 레포 `verify`에 typecheck · lint · build는 없다
- 정상 작동: `cc-form-in-json` — `form`이 지식 · 패턴인 두 개념의 카드는 종료 0이고 JSON의 개념마다 그 값이 있다(AC-1)
- 엣지 5축:
  - 빈 값·경계: `cc-form-missing` — `form` 줄이 없으면 종료 1, `card:` 줄에 `form`(AC-2)
  - 비정상 입력: `cc-form-unknown-value` — `form` 값이 둘 밖이면 종료 1, `card:` 줄에 `form`(AC-2)
  - 실패 경로: 해당 없음: 새로 생기는 실패 길이 없다(위 두 축이 다 본다)
  - 상태 전이: 해당 없음: 상태가 없다
  - 동시성: 해당 없음: 읽기만 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/ckp-2026-12-17/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ckp/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포다. 사람 이름 · 개인 경로 · 지식 저장소 이름을 쓰지 않는다.
