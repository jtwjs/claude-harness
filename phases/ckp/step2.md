# Step 2: names-command

## 읽어야 할 파일

- CLAUDE.md, docs/ckp-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-068 결정 1 ~ 3이 이 step의 계약)
- docs/ckp-2026-12-17/DESIGN-DOC.md 「10. 상세 설계」의 `names` 항목 · 「11. 공통 관심사」
- `plugins/claude-harness/scripts/catalog_card.py` `to`(지휘 설정을 읽는 꼴) · `SLUG_RE`
- `plugins/claude-harness/skills/harness-init/scripts/seat_check.py` `front_repos`(머리말만 줄 단위로 읽는 선례). 불러오지 않고 꼴만 본다
- 이 step 테스트: `hooks/tests/catalog-card.sh`의 `cc-names-*` 케이스(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-3 · AC-4 — 세션이 저장소 글을 보지 않고 이미 쓰인 개념 이름만 받는다

## 작업

- `plugins/claude-harness/scripts/catalog_card.py`만 고친다. 새 명령 `names`(인자 없음)와 머리 설명 · 사용법 글
  1. 지휘 설정에서 `secondBrain.path`(앞의 `~`를 푼다)와 `secondBrain.catalog`를 읽는다
  2. `catalog`가 절대 경로이거나 `..` 마디가 있으면 종료 1이다. 저장소 폴더에서 그 패턴(`*` · `**`)에 맞는 폴더를 찾는다. 링크를 풀었을 때 저장소 밖인 폴더는 뺀다
  3. 폴더 바로 아래 `*.md`만 본다. 하위 폴더 · 링크 파일(`is_symlink()`)은 뺀다
  4. 머리말만 읽는다: 첫 줄 `---`부터 다음 `---`까지. 닫는 줄이 없으면 머리말이 없는 것이다. 머리말 `tags`에 `kind/catalog-entry`가 없으면 뺀다. `tags`는 `[a, b]` 꼴과 `- a` 줄 꼴을 다 받는다
  5. `concepts` 목록의 항목마다 `slug`와 `name`을 읽는다. 값의 따옴표를 벗긴다. `SLUG_RE`에 안 맞는 `slug`는 뺀다. `name`은 한 줄로 만들고 탭 · 제어 문자를 빈칸으로 바꾼다. `name`이 없으면 빈 글자다
  6. `slug<탭>name`을 한 줄에 하나, `slug` 순으로 stdout에 낸다. 같은 `slug`는 한 번만 낸다
- 종료: 이름이 하나 이상이면 0. 아래는 1이고 stderr에 이유 한 줄, stdout은 비운다: 설정 없음 · 깨짐, `path` · `catalog` 칸이 없음 · 문자열 아님 · 빈 값, 저장소 폴더 없음, 패턴이 틀림, 맞는 폴더 없음, 이름 0개
- 이유 글에 설정 경로 · 저장소 경로 · 파일 이름을 넣지 않는다. 이 줄은 PR 본문까지 갈 수 있다
- 못 읽는 카드 파일(권한 · 글자 깨짐)은 건너뛰고 나머지를 낸다
- `to`의 출력 · 종료 코드 · 이유 글은 바꾸지 않는다
- 표준 라이브러리만 쓴다. Python 3.9에서 돌아야 한다. 저장소에 쓰지 않는다

가린 샘플 — 카드 파일의 머리말:

```
---
tags: [kind/catalog-entry, topic/x]
source_kind: sdd
repo: acme/widget
concepts:
  - name: 멱등 저장
    slug: idempotent-write
    tech: [PostgreSQL]
    category: [저장소]
    area: [데이터]
    keywords: [upsert]
  - name: 큐 재시도
    slug: queue-retry
    tech: [Kafka]
    category: [메시징 큐]
    area: [운영]
    keywords: [재시도]
---
본문
```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 정상 작동: `cc-names-lists-concepts` — 깊이가 다른 두 허브의 카탈로그에서 카드 머리말의 개념만 `slug<탭>name`으로, 겹치지 않게 나온다. 본문 · 태그 없는 파일 · 하위 폴더 · 패턴 밖 파일의 이름은 없다(AC-3)
- 엣지 5축:
  - 빈 값·경계: `cc-names-empty-exit1` — 카드가 없어 이름이 0개면 종료 1, 이유 한 줄, stdout 빔(AC-4)
  - 비정상 입력: `cc-names-outside-store` — 패턴이 절대 경로이거나 `..`이 있거나, 링크 폴더 · 링크 카드가 저장소 밖을 가리키면 그 글자가 나오지 않는다(AC-4)
  - 실패 경로: `cc-names-no-setting` — `catalog` 칸이 없거나 맞는 폴더가 없으면 종료 1, 이유 한 줄, stdout 빔, 이유에 저장소 경로 없음(AC-4)
  - 상태 전이: 해당 없음: 상태가 없다
  - 동시성: 해당 없음: 읽기만 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/ckp-2026-12-17/ARCHITECTURE.md` 경계 · 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ckp/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 실제 지식 저장소를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 구현한 명령을 실제 설정으로 돌려 보지 않는다(실제 저장소 확인은 step 5에서 검증 세션이 한다).
- 공개 레포다. 사람 이름 · 개인 경로 · 지식 저장소 이름을 쓰지 않는다.
