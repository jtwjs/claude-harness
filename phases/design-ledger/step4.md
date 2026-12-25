# Step 4: read-ledger

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-design-led-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-5
- docs/plans/plugin-tmp-design-led-2026-12-25/ARCHITECTURE.md: 「코드 지도」의 첫째 PR
- docs/plans/plugin-tmp-design-led-2026-12-25/ADR.md: 디자인 장부의 자리와 이름
- plugins/claude-harness/skills/ledger-audit/SKILL.md
- plugins/claude-harness/templates/stacks/ledger-lenses.md

## 의도

- 채우는 수용 조건: AC-5. 채점과 설계 인터뷰가 디자인 층을 알아야 한다

## 작업

**1. `plugins/claude-harness/agents/ledger-reviewer.md`**: `LAYER` 뜻 「층 이름: 프론트 · 백엔드 · 운영」 → 「층 이름: 프론트 · 백엔드 · 디자인 · 운영」

**2. `plugins/claude-harness/skills/ledger-audit/SKILL.md`**

- `description`: 「장부 틀(프론트 · 백엔드 · 운영)」 → 「장부 틀(프론트 · 백엔드 · 디자인 · 운영)」
- `argument-hint`: 「백엔드 | 운영」 → 「백엔드 | 디자인 | 운영」
- 「대상 잡기」 2번: 「전체 · 프론트 · 백엔드 · 운영 · 규칙」 → 「전체 · 프론트 · 백엔드 · 디자인 · 운영 · 규칙」
- 「대상 잡기」 3번의 「- 운영: 늘 읽는다.」 앞에 한 줄: `- 디자인: 프론트와 같은 화면 프레임워크 의존성이 있는 앱 폴더가 있으면 읽는다.`
- 「읽기」 층 표의 「운영」 행 앞에: `| 디자인 | `design/ledger/design.md` | `design/ledger/checkpoints.md` |`

**3. `plugins/claude-harness/templates/stacks/ledger-lenses.md`**

- 첫 문장 「프론트 · 백엔드 · 운영 장부 묶음」 → 「프론트 · 백엔드 · 디자인 · 운영 장부 묶음」
- 채점 기준 목록의 `` `ops/ledger/checkpoints.md` `` 앞에 `` `design/ledger/checkpoints.md` · ``를 더한다
- 표의 「운영 장부 묶음」 열 앞에 「디자인 장부 묶음」 열을 더한다(머리 구분 줄도). 이미 있는 줄의 디자인 칸은 「없음」이고, 「오류와 실패」 줄만 `` `design.md` 「화면을 넘는 동작」 ``이다
- 「구조와 API」 줄 바로 뒤에 새 줄:

> | 화면의 모양과 말 | 이 변경이 다른 화면에서도 같아야 하는 모양 · 동작 · 말을 정하나? | 없음 | 없음 | `design.md` 「정본과 범위」 · `design.md` 「화면을 넘는 동작」 · `design.md` 「문구」 · `design.md` 「확인」 | 없음 |

**4. `plugins/claude-harness/skills/sdd/references/interview.md`의 장부 줄**

- 「프론트 · 백엔드 · 배포 · 운영 과제이고」 → 「화면 · 프론트 · 백엔드 · 배포 · 운영 과제이고」
- 이름 목록 `` `backend*.md` · `operations.md` `` → `` `backend*.md` · `design.md` · `operations.md` ``

**5. `plugins/claude-harness/skills/sdd/references/plan.md`의 장부 줄**

- 이름 목록을 4번과 같게 바꾼다
- 「같은 층(프론트 · 백엔드 · 운영)」 → 「같은 층(프론트 · 백엔드 · 디자인 · 운영)」

**6. 덧고침(글 시험 뒤)**: `plugins/claude-harness/skills/ledger-audit/SKILL.md` 「멈춤 위반」에서 「걸린 곳이 없으면 「걸린 곳 없음」이다.」 바로 뒤에 더한다: ` 틀의 「멈춤」 절에 줄이 하나도 없는 층은 「멈춤 줄 없음」으로 쓴다. 찾아봤는데 없는 것과 가른다.`

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)
- 줄 번호를 믿지 말고 글자로 찾는다. 지금 글자가 여기 적힌 것과 다르면 고치지 말고 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(이 레포의 `verify.test`)
- 색 값을 적고 화면 크기를 숫자로 안 적은 가짜 장부를 `ledger-reviewer`가 채점하면 그 두 기준이 ❌다(step 5)

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 돌리지 않는다
2. ARCHITECTURE의 불변 규칙과 맞대 본다
3. 결과는 검증 세션이 `phases/design-ledger/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 이름을 일괄 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 기록을 쓰지 않는다
- 장부 크기 숫자 · 「2초」 · 기획 장부의 자리를 쓰지 않는다
