# Step 8: measure-fixes

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/DESIGN-DOC.md` 「최종 장부 구성(답 반영)」 · 「9. 열린 질문」 질문 8
- `phases/bdl/index.json` step 7 요약(실측에서 글이 막힌 곳)
- 고칠 파일: `plugins/claude-harness/templates/stacks/be/ledger/{backend,backend-data,backend-ops,checkpoints}.md` · `fe/ledger/{frontend,checkpoints}.md` · `stacks/ledger-lenses.md`

## 의도

- step 7 실측에서 새 맥락 에이전트가 글을 잘못 읽거나 망설인 곳 중, 사용자 결정 없이 고칠 수 있는 넷을 고친다(트랙 판단). 질문 8(장부 크기)은 이 step에 넣지 않는다
- 채우는 수용 조건: AC-6 · AC-10 · AC-11 · AC-12 보강
- tdd: false — 템플릿 글 변경이다

## 작업

1. 장부 틀 네 파일(`backend.md` · `backend-data.md` · `backend-ops.md` · `frontend.md`)의 「적는 법」 단락에 같은 문장 둘을 더한다:
   - 「레포가 일부러 하지 않기로 한 것(예: 인증을 두지 않음)은 「해당 없음」이 아니라 결정과 이유로 적는다. 「해당 없음」은 그 묶음이 다루는 일이 레포에 없을 때만 쓴다.」
   - 「「미정」 행의 주체 · 짝 테스트 칸은 비운다. 한 행 안에서 일부만 못 정했으면 결정 칸 끝에 「미정: …」을 덧붙인다.」
   - 네 파일 문장은 글자까지 같게 쓴다
2. `be/ledger/checkpoints.md`의 「구조 문서(요구사항 · 아키텍처)를 따르고…」 줄과 `fe/ledger/checkpoints.md`의 「구조 문서의 결정을 다시 쓰지 않았다」 줄 앞에 「구조 문서가 있으면」을 붙인다(기존 갈래에는 구조 문서를 받는 단계가 없다)
3. `ledger-lenses.md` 「성능」 행 백엔드 칸 맨 앞에 `backend.md` 「첫 칸 다섯 질문」을 더한다(규모 추정 · 병목이 숫자 목표의 자리다)
4. 배우는 칸 주석을 뺀 바이트를 네 틀 파일마다 재서 보고한다. 백엔드 세 파일은 4096 아래여야 한다. 넘으면 더한 문장을 줄이고, 그래도 넘으면 멈추고 알린다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 1~3이 글에 있고, 네 틀의 더한 문장이 같다. 백엔드 세 틀이 주석을 빼고 4096바이트 아래다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 실측 대상 레포의 이름 · 경로 · 내용을 쓰지 않는다(이 step 파일에도 없다). `harness-init` · `paths:` 주석은 이 step에서 고치지 않는다(질문 8 몫).
