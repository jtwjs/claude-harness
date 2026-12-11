# Step 9: review-fixes-2

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/opl-2026-12-11/ADR.md`(D2 · D6 · D8)
- 고칠 파일(`plugins/claude-harness/` 아래): `skills/sdd/references/design.md`(「설계서 순서」 4) · `skills/harness-doctor/SKILL.md`(§5 「매칭 폭탄」 표 아래 줄) · `skills/harness-init/SKILL.md`(§4 「장부」 8번) · `agents/ledger-reviewer.md`(입력 표 `LEDGER` 행) · `templates/stacks/ops/ledger/operations.md`(「되돌리기」 배우는 칸)

## 의도

- ③ REVIEW 2회차 새 맥락 code-reviewer 🟡 1 · 🟢 4를 글로 고친다. 1회차 지적 넷은 닫혔다
- tdd: false — 스킬 · 에이전트 · 템플릿 글 변경이다

## 작업

1. sdd `design.md` 「설계서 순서」 4(🟡 열리지 않는 경로): 입력 구절의 「그 층 틀 `templates/stacks/<층>/ledger/`」를 「그 층 틀 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/<층>/ledger/`」로 바꾼다. 설치한 레포에도 하네스 레포 루트에도 `templates/`가 없다
2. harness-doctor §5 표 아래 줄(🟢 근거 표기): 「하네스 레포 ADR-055 D6」을 「하네스 레포 ADR-055 D2 · D8」로 바꾼다. 멈춤 절과 코드 리뷰를 정한 결정은 D2 · D8이다
3. harness-init §4 「장부」 8번(🟢 승인 순서 표현): 「깐 층마다」를 「초안을 만든 층마다」로, 「다 쓴 뒤 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/ledger-lenses.md`로」를 「초안을 다 만든 뒤 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/ledger-lenses.md`로」로 바꾼다. 다른 글자는 두지 않는다
4. `ledger-reviewer.md` 입력 표 `LEDGER` 행(🟢 초기 설정은 레포 밖 초안 경로를 넘긴다): 설명을 「장부 경로들. 초기 설정은 승인 전 초안 경로(레포 밖)를 넘긴다(예: …)」로 넓힌다. 예시는 그대로 둔다. description · 도구 · 출력 계약은 바꾸지 않는다
5. 운영 장부 틀 「되돌리기」 배우는 칸(🟢 옮기며 빠진 줄): 「- 되돌리는 법: 장애 때 처음 되돌려 보고 안 되는 것을 안다」를 옛 BE 줄 「- 되돌리는 법: 앱을 되돌렸는데 스키마가 앞서 있어 옛 앱이 뜨지 않는다」로 바꾼다. 행 제목 「되돌리는 법(옛 앱이 새 스키마에서 도나)」과 맞추고, 「해 봤나」 행과 겹치지 않게 한다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 1~5가 글에 있고 바뀐 문장 밖 diff가 0이다. `grep -rnoE` 로 플러그인 skills · agents에서 접두 없는 `templates/` 경로가 옛 배치 설명 한 곳(harness-init §0) 말고 없다
- 그 뒤 검증 세션이 고친 곳만 보는 새 맥락 code-reviewer를 PR 머리에서 다시 부른다(3회차, 마지막)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/opl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글에서 ADR을 가리킬 때는 「하네스 레포 ADR-055 Dn」처럼 앞에 「하네스 레포」를 붙인다.
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `ledger-reviewer`의 description · 출력 계약은 바꾸지 않는다.
- 쌓기만 하는 기록(`docs/` · `phases/*/`)은 고치지 않는다. `.claude/rules/` · `CLAUDE.md`는 고치지 않는다. push하지 않는다.
