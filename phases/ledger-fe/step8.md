# Step 8: design-template-goals

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD}.md` (설계서 「맥락」 피드백 1판의 설계서 틀 줄이 정본이다. 이 설계서의 `#### 목표` · `#### 비목표`가 본보기다)
- `plugins/claude-harness/skills/sdd/references/design.md` 「설계서 틀」 블록 116줄 근처 (고칠 곳)
- `plugins/claude-harness/skills/sdd/scripts/design_doc_check.py` (`##` · `###`만 읽는다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-12
- 이유: 사용자 결정으로 「6. 목표와 비목표」를 하위 칸 둘로 나눈다. 칸 순서 검사는 `####`를 읽지 않아 검사 코드를 고치지 않아도 된다.
- tdd: false — 설계서 틀 글 변경이다. 틀 블록은 기존 `design-doc-check` 테스트가 이미 읽고, 검사 코드는 바뀌지 않는다

## 작업

1. `design.md` 「설계서 틀」 코드 블록의 `### 6. 목표와 비목표` 줄 바로 아래에 두 줄을 넣는다.
   - `#### 목표                 ← 이번에 하는 것`
   - `#### 비목표               ← 할 수도 있었지만 뺀 것 + 뺀 이유 · 나중에 필요할 수 있는 구성이면 다시 볼 조건(지표 + 숫자, 근거가 없으면 미측정: 방법 / 기한)`
   - `### 6.` 줄의 안내 글은 두 하위 칸으로 나뉜 뜻이 겹치지 않게 「목표와 비목표를 아래 두 하위 칸에」 정도로 줄인다
2. 틀 블록 아래 안내 불렛(「칸 제목 글자 · 급 · 순서는 칸 순서 검사가 읽는 계약이다」 근처)에 한 줄: `####` 하위 칸은 칸 순서 검사가 읽지 않는다. 지금 쓰는 하위 칸은 「6. 목표와 비목표」의 둘이다
3. 이 step은 구현 세션이 단독 커밋 하나로 낸다(설계서 「맥락」: 같은 PR의 별도 커밋). 다른 파일과 섞지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과(`design-doc-check` 포함). 이 레포에는 typecheck · build가 없다
- `python3 plugins/claude-harness/skills/sdd/scripts/design_doc_check.py docs/ledger-2026-12-03/DESIGN-DOC.md` → `칸 순서 통과: 19칸`
- `grep -n '#### 목표\|#### 비목표' plugins/claude-harness/skills/sdd/references/design.md` 2건
- 이 step 커밋의 바뀐 파일이 `design.md` 하나다: `git show --stat --format= HEAD`

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 칸 순서 검사 코드 · 테스트가 바뀌지 않았는지 본다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `design_doc_check.py`도 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 지난 설계서를 새 틀로 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
