# Step 5: skill-text

## 읽어야 할 파일

- CLAUDE.md, docs/wrv-2026-12-14/{PRD,ARCHITECTURE,ADR}.md (ADR-058 결정 1~8)
- `plugins/claude-harness/skills/explain/SKILL.md` (특히 「학습용」 절의 「저장과 결과 줄」 · 범위 · 보고 형식 · 재시도 상한 · 기본값 줄 꼴)
- `plugins/claude-harness/skills/explain/assets/weekly-template.html` (step 4 결과)
- `plugins/claude-harness/.claude-plugin/plugin.json` · `docs/changes/0.70.1.md` (버전 · 바뀐 것 꼴)

## 의도

- 채우는 수용 조건: AC-10의 전제 — 사람(노트 쪽 루틴)이 `/explain <목록 파일> 주간 복습으로`를 부르면 에이전트가 글만 읽고 주간 복습 한 장을 만들 수 있게 한다
- tdd: false — 스킬 글 · 버전 · 바뀐 것 기록만 바뀐다. 돌릴 동작은 step 6 실제 환경에서 본다

## 작업

- `SKILL.md`
  - frontmatter `description`과 `argument-hint`에 「주간 복습으로」(주제 목록 파일을 받는다)를 더한다. description은 지금 길이 안팎으로
  - 「학습용」 절 뒤에 「주간 복습 (「주간 복습으로」일 때)」 절을 새로 둔다. 담을 것: 받는 것(주제 목록 파일 경로, 꼴은 ADR-058 결정 1을 가리킨다) · 틀(`assets/weekly-template.html`을 복사해 채움 자리만 채운다) · 장 차례(표 → 갈래 카드 전부 → 퀴즈 전부) · 카드 채우기(핵심 1~2줄, 후 줄이 있으면 원문 그대로, 헷갈린 곳 한 줄, 그림 0~1장 · 비유 그림 없음) · 문항(주제마다 객관식 2, 틀린 · 교정 기록이 있으면 첫 문항 오답 보기에서 쓴다, `data-layer`는 갈래 값) · 이스케이프 · 비밀값 줄은 학습용 줄을 가리킨다 · 저장(`learn_path.py new weekly-review-<week 소문자>`, `<body data-area="복습">`) · 검사(`learn_check.py <경로> --topics <목록 파일>`, 고침 · 종료 코드 처리는 학습용 6과 같다) · 렌더 점검은 부르지 않는다(ADR-058 결정 8)
  - 새 절에도 범위 · 보고 형식 · 재시도 상한 · 애매할 때 기본값을 따로 적는다. 범위: 읽는 것은 목록 파일과 저장 폴더(읽기만), 쓰는 것은 저장 경로 HTML 하나. 보고 형식: `학습용: <경로>` 한 줄(학습용과 같다). 기본값: 목록 파일이 없거나 꼴이 틀리면 만들지 않고 오류 한 줄 · 그림을 넣을지 애매하면 넣지 않는다 · 목록 밖 주제를 더하지 않는다
  - 「저장과 결과 줄」 2의 `data-area` 값 줄에 「주간 복습은 `복습`」을 더한다. 학습용 값 목록은 바꾸지 않는다
  - 「저장과 결과 줄」 6 · 범위 줄이 학습용 검사 갈래를 말하는 곳에 `title` 갈래(ADR-058 결정 3)를 한 줄 더한다
  - 강조어(전부 대문자 경고 · 굵은 글씨 남발) 대신 평범한 문장으로 쓴다. 규칙 정본 값(갈래 이름 목록 · 셈 규칙)은 ADR-058을 가리키고 옮겨 적지 않는다. 다른 ADR을 가리킬 때 앞에 「하네스 레포」를 붙인다(플러그인 글에서 개발 쪽 파일을 가리킬 때의 규칙, 루트 CLAUDE.md 구조 절)
- `plugins/claude-harness/.claude-plugin/plugin.json` 버전 0.70.1 → 0.71.0. `docs/changes/0.71.0.md`를 `docs/changes/0.70.1.md` 꼴로 쓴다(바뀐 것 · 이유 · 사용자 영향 한두 줄씩. 사람 이름 · 홈 경로 없음)
- 바꾸지 않는 것: 학습용 절의 다른 줄, `references/*.md`, 스크립트, 틀

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 시작 sha>` 통과 — 검증 세션이 판정한다(`plugin.json`이 바뀌어 전체가 돈다)
- tdd: false 이유: 글 · 버전만 바뀐다. 「필요한 테스트」 기준에 맞는 새 테스트가 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 검증 세션이 새 절에 범위 · 보고 형식 · 재시도 상한 · 기본값 네 줄이 있는지, ADR-058 결정 1~8이 글에 다 닿는지 대조한다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wrv/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `docs/glossary.md`는 검증 세션이 고쳤다. 고치지 않는다.
