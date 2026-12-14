# Step 1: title-check

## 읽어야 할 파일

- CLAUDE.md, docs/wrv-2026-12-14/{PRD,ARCHITECTURE,ADR}.md
- `plugins/claude-harness/skills/explain/scripts/learn_check.py` (갈래 목록 `BRANCHES` · `check()` · 줄 꼴 「<갈래>: …」)
- `plugins/claude-harness/skills/explain/assets/learn-template.html` 6줄(`<title>`)과 512줄(`<h1>`)
- 테스트: `hooks/tests/explain-learn-check.sh` (이 step 테스트는 검증 세션이 여기에 더한다)
- 옛 테스트: 같은 파일의 `learn_check_template_only_analogy`(학습용 틀을 그대로 넘기면 analogy 줄만)는 이 step에서 「analogy 줄과 title 줄만 · 틀 제목 자리는 주석 꼴이 아님」으로 검증 세션이 고쳤다

## 의도

- 채우는 수용 조건: AC-6(학습용 꼴 부분), AC-9 — 학습용 HTML 탭 제목에 `<!-- 채움: 제목 -->`이 남는 버그(2026-12-13 실제 파일)를 저장 전 검사가 잡게 한다. 학습용 나머지 갈래는 그대로다

## 작업

- `learn_check.py`에 갈래 `title`을 더한다. 자리: `BRANCHES`에서 `chars` 앞(맨 앞). docstring 갈래 목록에도 한 줄
  - `<title>` 요소가 문서에 있고, 그 글(앞뒤 공백 뗌)이 비었거나 「채움」을 담으면 줄 하나: `title: <title> 비었거나 채움 글이 남음`
  - `<title>` 요소가 없으면 줄을 내지 않는다(ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」 첫 줄)
  - `<title>` 안 `<!-- … -->`는 HTML 규칙상 주석이 아니라 글자다. 지금 `TreeBuilder`(HTMLParser)가 `<title>` 안 주석을 글로 주는지 주석으로 버리는지 확인하고, 어느 쪽이든 「채움」이 남은 `<title>`을 잡게 한다(예: `handle_comment`로 받거나, `<title>` 안 글을 원문으로 본다). `TreeBuilder` · `Node`의 기존 동작은 바꾸지 않는다 — `learn_shot.py`가 불러 쓴다
- `learn-template.html` 6줄 `<title>` 자리 글을 512줄 `<h1>` 자리 글과 다른 글로 바꾼다. 예: `<title>채움: 탭 제목(h1 제목과 같은 글)</title>`. 주석 꼴로 두지 않는다(`<title>` 안 주석은 글자로 보인다). 틀의 다른 곳은 건드리지 않는다
- 종료 코드 뜻은 그대로다(ADR-054 결정 1 · 3)

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 테스트 커밋>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_check_title_empty_fails`
  - 비정상 입력: 해당 없음: 제목 글은 아무 글이나 된다. 걸리는 것은 빈 값과 채움 글뿐이다
  - 실패 경로: `learn_check_title_placeholder_fails` (2026-12-13 W50 파일의 실제 꼴 `<title><!-- 채움: 제목 --></title>`)
  - 상태 전이: `learn_check_title_filled_passes` (채운 제목은 통과 · `<title>` 없는 기존 견본도 통과)
  - 동시성: 해당 없음: 파일 하나를 읽기만 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/wrv-2026-12-14/ARCHITECTURE.md` 「불변 규칙」 넷째 줄(학습용 갈래 · 줄 글 · 종료 코드 그대로, 더하는 것은 `title` 하나).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wrv/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 학습용 틀의 `<script>` · 다른 채움 자리를 바꾸지 않는다. 바꿔야 한다고 보면 멈추고 검증 세션에 보낸다.
