# Step 8: review-fixes

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/opl-2026-12-11/{PRD,ARCHITECTURE,ADR}.md`
- 고칠 파일(`plugins/claude-harness/` 아래): `skills/harness-init/SKILL.md`(§0 업그레이드 「장부」 행 · §4 「장부」 8번) · `skills/sdd/references/design.md`(「설계서 순서」 4) · `skills/harness-doctor/SKILL.md`(§5 「매칭 폭탄」 행 · 7-a) · `agents/code-reviewer.md`(절차 3 「장부 멈춤 절」 줄) · `templates/stacks/ops/ledger/operations.md`(「되돌리기」 배우는 칸)
- 참고(고치지 않음): `agents/ledger-reviewer.md`(입력 다섯) · `templates/stacks/be/ledger/backend-data.md` · `backend-ops.md` · `templates/stacks/fe/ledger/frontend.md`의 「규칙 따름: `operations.md` …」 줄
- 이 파일들을 읽는 기존 테스트(고치지 않는다, 계속 통과해야 한다): `hooks/tests/secret-scan.sh`(harness-init §0 표 CI 행 · `.gitignore` 행 · 「CI는 다시 하지 않는다」) · `hooks/tests/design-doc-check.sh`

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-6 · AC-7을 실제 설치 · 업그레이드에서 깨지지 않게 고친다(③ REVIEW 1회차 새 맥락 code-reviewer 🟡 3 · 확인 필요 1 · 🟢 중 실제 환경에서 깨지는 것)
- tdd: false — 스킬 · 에이전트 · 템플릿 글 변경이다

## 작업

1. harness-init §4 「장부」 8번(🟡 승인 전 쓰기와 에이전트 입력이 부딪힘): 장부 초안을 레포 밖 세션 임시 폴더에 먼저 쓰고, 그 경로를 `LEDGER`로 넘겨 `ledger-reviewer`를 부른다. 결과를 쓰기 승인 diff와 같이 보이고, 🙋 승인 뒤에만 레포 `.claude/rules/`에 쓴다. 승인 전에는 레포에 아무 파일도 쓰지 않는다(트랙 판단: 레포에 먼저 쓰고 되돌리는 방법은 「승인 전에는 쓰지 않는다」를 어겨 버렸다)
2. sdd `design.md` 「설계서 순서」 4(🟡 입력 누락): `ledger-reviewer`를 부르는 문장에 입력을 한 구절로 붙인다 — 층 · 레포 장부 경로 · `${CLAUDE_PLUGIN_ROOT}/templates/stacks/<층>/ledger/checkpoints.md` · 그 층 틀(`templates/stacks/<층>/ledger/`) · 범위
3. harness-doctor §5 「매칭 폭탄」(🟡 장부를 references로 내리라고 권고함): 표 바로 아래에 한 줄 — 장부(`frontend*.md` · `backend*.md` · `operations.md`)는 이 권고에서 빼고 바이트만 적는다. 장부를 `references/`로 옮기면 `paths:` 자동 실림과 코드 리뷰 멈춤 절이 꺼진다(하네스 레포 ADR-052 D6 · ADR-055 D6). 표 행 안에는 꼬리표를 달지 않는다
4. harness-doctor 7-a(🟢 팩 없는 레포에서 운영 장부 줄을 건너뜀): 「층 팩은 아래도 본다」 목록 안의 운영 장부 문장(「팩과 상관없이 `operations.md`가 없으면 ⚠️」)과 「미정」 줄의 운영 부분을 목록 밖으로 뺀다. 목록 뒤에 「팩과 상관없이(팩 없는 레포 포함)」로 시작하는 두 줄을 둔다: 운영 장부가 없으면 ⚠️ 「장부 없음」(운영) · 있으면 「미정」 수와 「배포 전」 수를 따로 적는다. 목록 안 「미정」 줄은 프론트 · 백엔드만 남긴다
5. code-reviewer 절차 3 「장부 멈춤 절」 줄(확인 필요 — 도구마다 glob 뜻이 다름): 「`paths:` 일치는 Claude Code 규칙으로 본다. 슬래시 없는 꼴은 어느 폴더의 같은 이름 파일에도 맞는다(예: `Dockerfile*`는 `api/Dockerfile`에도 맞는다). git pathspec · 셸 glob으로 맞춰 보지 않는다」 한 구절을 더한다
6. harness-init §0 업그레이드 「장부」 행(🟢 설치본에 없는 ADR을 가리킴 · 멈춤 절 더하기 없음)
   - 「하네스 레포 ADR-055 D1의 6곳」을 설치본에서 읽히는 자리로 바꾼다: 「새 BE · FE 틀의 「규칙 따름: `operations.md` …」 줄이 가리키는 칸」
   - 한 문장 더: 이미 깐 BE · FE 장부에 틀의 「멈춤」 절이 없으면 그 절을 보여 주고 🙋 승인 뒤 더한다. 다른 문장 · 다른 행은 바꾸지 않는다
7. 운영 장부 틀 「되돌리기」 배우는 칸(🟢 옮기며 빠진 줄): 「- 순서(화면): 새 화면이 아직 없는 API · 컬럼을 불러 배포 사이에 오류가 난다」 한 줄을 더한다(옛 BE 「배포와 되돌리기」 배우는 칸 줄)
8. harness-init §4 「장부」 7번(구현 세션 짚음 — 1번을 고친 뒤 7번 「위 표의 틀을 레포 사본으로 쓴다」가 8번 「승인 전 레포에 쓰지 않는다」보다 앞서 읽힌다): 7번 첫 문장을 「쓰기: 위 표의 틀로 장부 초안을 만든다(쓰는 자리와 승인은 8번)」로 바꾼다. 7번의 나머지 문장(`paths:` 채우기 · 같은 이름 파일 · 운영 장부 `paths:`)은 그대로 둔다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 1~7이 글에 있고, harness-init 8번에 「승인 전 레포에 쓰지 않음」이 남아 있고, 바뀐 문장 밖 diff가 0이다
- 그 뒤 검증 세션이 고친 곳만 보는 새 맥락 code-reviewer를 PR 머리에서 다시 부른다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/opl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글에서 ADR을 가리킬 때는 「하네스 레포 ADR-055 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `ledger-reviewer`의 출력 계약(❌ 세는 법)은 바꾸지 않는다(리뷰 🟢이지만 설계 결정이라 후속).
- 쌓기만 하는 기록(`docs/` · `phases/*/`)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다. `.claude/rules/` · `CLAUDE.md`는 고치지 않는다.
