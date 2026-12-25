# Step 4: plan-review-gates

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-design-led-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-9, AC-10, AC-13
- docs/plans/plugin-tmp-design-led-2026-12-25/ARCHITECTURE.md: 「상세 설계」의 승인 확인
- plugins/claude-harness/skills/sdd/references/plan.md: §3-b
- plugins/claude-harness/skills/sdd/references/review.md: 머리의 차례 줄 · 「체크리스트」 · 「결과」

## 의도

- 채우는 수용 조건: AC-9, AC-10, AC-13. 승인 없는 시안이 구현으로 가지 않는다

## 작업

- `plugins/claude-harness/skills/sdd/references/plan.md` §3-b 첫 문단의 첫 문장을 바꾼다: 「새 화면이나 새 상태가 생기거나 배치 · 동작이 바뀌는 작업이면, step을 쪼개기 전에 `.claude/design/checkpoints/`에서 「보는 법」의 볼 탭이 `작업: <이번 기능>`인 것 중 번호가 가장 큰 것을 열어 `verdict:`를 본다. `승인`이면 시안을 읽고, 계획 승인에 그 파일 이름과 `verdict: 승인`을 옮겨 적는다. 그 밖(없음 · 빈칸 · `변경`)이면 쪼개지 않고 시안 평가 글로 돌아간다. 시안 없이 가기로 했으면 §5 승인의 결정 세 묶음 ①에 `시안 없음: <이유>`를 올리고 쪼갠다. 화면이 없는 작업과, 문구 · 색 한 곳처럼 diff를 한 문장으로 말할 수 있는 수정은 보지 않는다.」 뒤 문장(「결정(권한·상태·데이터)은 …」)은 둔다
- 같은 절 마지막 줄 아래에 한 줄을 더한다: 「같은 칸에 스타일 정본도 적는다: 디자인 장부(`.claude/rules/design.md`)와 그 「색 · 글자 · 간격 값을 어디서 읽나」 칸이 가리키는 파일, 이 기능 브리프의 「권한 · 상태 · 데이터 · 폼 · 반응형 · 인터랙션」 절. 장부가 없으면 `.claude/design/DESIGN.md`가 있는지 보고 있으면 적는다. 보드에 안 그려진 것(오류 문구 · 포커스 · 닫기 · 기다림)은 이 글들이 정한다」
- `plugins/claude-harness/skills/sdd/references/review.md`: 머리 「차례」에서 체크리스트 앞에 「화면 대조(디자인 트랙만)」를 넣는다. 「체크리스트」 절 첫머리에 한 줄을 더한다: 「🎨 디자인 트랙이면 체크리스트 앞에 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-reconcile.md`를 읽고 화면 대조를 돈다. 그 대조표와 `올린 것` · `올릴 것` 줄을 「결과」에 붙이고 PR 본문 「리뷰 결과」로 옮긴다. 못 돌렸으면 `화면 대조 미실행: <이유>`라고 쓴다」

**앞 step 글의 덧고침 셋** (같은 커밋)

- `plugins/claude-harness/skills/sdd/references/design-reconcile.md` §1: 「화면을 실행(개발 서버 또는 스토리) → **Playwright 스크린샷**. 시안과」 → 「화면을 실행(개발 서버 또는 스토리) → 사용자 지침이 정한 브라우저 도구로 **스크린샷**을 뜬다. 정한 도구가 없으면 Playwright로 뜬다. 시안과」. 까닭: 브라우저 도구를 사용자 지침이 정한 레포가 있다(정함: 지휘 · 2026-12-25)
- 같은 파일 §4 목록 끝에 한 줄: ``- 맞는 칸이 없으면 결정마다 `올릴 것: 맞는 칸 없음 · <결정>` ``
- `plugins/claude-harness/skills/sdd/references/design-critique.md` 실사용자 줄의 마지막 문장: 「그 답을 받은 뒤 과업 이름만 넘겨 처음부터 끝까지 지나가 보게 한다」 → 「그 답을 받은 뒤 대상 사용자 한 줄과 과업 이름만 넘겨, 그 사용자로 처음부터 끝까지 지나가 보게 한다」. 까닭: 누가 쓰는 화면인지 모르면 과업을 지나가는 눈이 정해지지 않는다(정함: 사용자(AI 추천 수용) · 2026-12-25)

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)
- 줄 번호를 믿지 말고 글자로 찾는다. 자리가 글자와 안 맞으면 고치지 말고 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(이 레포의 `verify.test`)
- 새 맥락 에이전트가 글을 따라간 결과가 AC-9 · AC-10 · AC-13과 같다(step 6)

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 돌리지 않는다
2. ARCHITECTURE의 불변 규칙과 맞대 본다
3. 결과는 검증 세션이 `phases/design-procedure/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 이름을 일괄 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 기록을 쓰지 않는다
- 장부 크기 숫자 · 「2초」 · 기획 장부의 자리를 쓰지 않는다
