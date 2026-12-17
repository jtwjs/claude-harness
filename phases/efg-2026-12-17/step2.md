# Step 2: canon-layout-text

## 읽어야 할 파일

- CLAUDE.md, docs/efg-2026-12-17/{PRD,ARCHITECTURE}.md · `docs/efg-2026-12-17/DESIGN-DOC.md` 「8. 상황별 동작」 · 「10. 상세 설계」
- `plugins/claude-harness/skills/explain/SKILL.md:83` — 「실물 그림」 줄
- `plugins/claude-harness/skills/explain/references/figure-kinds.md` — 「고르는 규칙」(5-13줄) · 「실물 단계 그림」(274-318줄)
- `plugins/claude-harness/skills/explain/assets/learn-template.html:555` — 큰 그림 실물 장의 채움 주석

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 — 정석 배치와 런타임 순서 줄이 세 파일에 같은 뜻으로 있다

## 작업

- `SKILL.md` 실물 그림 줄
  - 「큰 그림 칸은 주제 전체 흐름, 개념 층은 …, 원리 층은 … 하나를 그린다.」 뒤에 잇는다: 분야에 정석 그림이 있으면(이벤트 루프 · TCP 핸드셰이크 · React 렌더 단계 등) 큰 그림 실물 장을 그 배치로 그린다. 상자 이름과, 값이 옮겨 가는 방향을 정석의 상자 · 화살표와 맞춘다. 정석 그림이 없거나 있는지 애매하면 이 규칙 없이 지금대로 그리고, 정석을 지어내지 않는다
  - 같은 줄에 잇는다: 마지막 코드 줄 뒤에도 런타임이 값을 옮기면(큐를 비우고 다시 도는 단계 등) 순서 줄로 이어 그린다
  - 꼴은 지금처럼 `figure-kinds.md` 「실물 단계 그림」을 가리킨다. 꼴을 여기 다시 적지 않는다
- `figure-kinds.md` 「고르는 규칙」 첫 불릿 바로 뒤에 새 불릿 하나: 위와 같은 정석 배치 규칙. 정석의 이름과 이 레포 코드의 이름이 다르면 상자 이름은 정석, 코드 이름은 값 조각이나 단계 글에 쓴다는 문장을 더한다
- `figure-kinds.md` 「실물 단계 그림」의 「코드가 없는 대상」 불릿 바로 뒤에 새 불릿 둘
  - 런타임 순서 줄: 마지막 코드 줄 뒤에도 런타임이 값을 옮기면 `.ln` 순서 줄을 코드 줄 뒤에 잇는다. `data-n`은 코드 줄에 이어 매긴다. 줄마다 단계 하나를 켠다. 글은 「<움직이는 쪽>: <동작>」으로 쓴다(예 「이벤트 루프: Microtask Queue를 다 비운다」). 되풀이되는 흐름이면 마지막 줄에 몇 번 줄로 돌아가는지 쓴다. `.code-k`에 코드 줄과 런타임 줄의 범위를 적는다. 코드가 끝나면 값도 멈추는 대상에는 더하지 않는다
  - 상자 자리: 상자는 문서에 쓴 차례로 위에서 아래로 쌓인다. 정석이 상자를 옆으로도 놓으면 `.tr-zones`에 `style="grid-template-columns: repeat(2, minmax(0, 1fr))"`를 단다. 이때 상자는 왼쪽 위부터 가로로 놓인다(예: 이벤트 루프는 Call Stack · Web API · Microtask Queue · Task Queue 차례)
- `figure-kinds.md` 276줄 예시의 「Macrotask Queue」를 「Task Queue」로 바꾼다(같은 상자를 두 이름으로 부르지 않게). 그 줄의 다른 글은 그대로다
- 틀 555줄 주석 안에 두 문장을 더한다: 분야에 정석 그림이 있으면 그 배치로 그린다 · 코드가 끝난 뒤 런타임 단계는 순서 줄로 잇는다. 주석 밖 HTML · CSS · JS는 건드리지 않는다
- 스킬 글 규칙: 강조 낱말(대문자 경고 · 굵은 글씨) 대신 평이한 문장으로 쓴다. 한 문장에 사실 하나를 쓴다. 바꾼 줄 밖은 건드리지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 시작 커밋>` 통과 — 검증 세션이 판정한다
- `git diff <이 step 시작 커밋> -- plugins/claude-harness/skills/explain/scripts` 가 비어 있다 — 검증 세션이 본다
- tdd: false — 이유: 규칙 글과 틀 주석만 바뀐다. 「필요한 테스트」 기준에 맞는 새 테스트가 없다. AC-1 · AC-2는 검증 세션이 글을 대조하고, AC-3은 사본으로 검사를 돌려 본다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. `docs/efg-2026-12-17/ARCHITECTURE.md` 「불변 규칙」 · 「코드 지도」 대조.
3. 결과는 검증 세션이 `phases/efg-2026-12-17/index.json`에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 버전 파일 · `docs/changes/`는 검증 세션이 맡는다. 고치지 않는다.
- 이 step만의 멈춤 조건: 비유 그림 관문 · 실물 그림 필수 자리 · 12살 단락 규칙 · `learn_check.py`를 고쳐야 할 것 같으면 고치지 않고 검증 세션에 알린다.
