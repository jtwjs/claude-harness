# Step 3: stops-and-marks

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ADR.md`의 D4 · D5 · D10
- `docs/plans/flw-2026-12-19/DESIGN-DOC.md`의 「혼자일 때 멈춤」과 「강의에서 더하는 넷」
- 앞 step이 고친 `reflect.md` · `ship.md` · `body-template.md`

## 의도

- 채우는 수용 조건: AC-5, AC-6, AC-7. 멈춤을 세 곳으로 모으고, 스스로 정한 것과 못 본 것을 먼저 보인다.
- tdd가 false인 이유: ADR-072.

## 작업

경로는 `plugins/claude-harness/` 아래다.

1. 혼자일 때(세션 하나 모드) 멈춤 셋. 정본은 `skills/sdd/SKILL.md`의 단계 표다.

   | 멈춤 | 한 번에 보이는 것 |
   |---|---|
   | 설계 확정 | 설계서 검수와 최종본 승인 |
   | 계획 승인 | Readiness 채점 결과, 범위, step 계획, 스스로 정한 것 |
   | 마무리 | 리뷰 결과, 회고 초안(규칙 후보 · 되풀이된 일 · 출구 조건), PR 글. push하기 전이다 |

   - 단계 표의 멈춤 칸을 이에 맞춘다. 화면 작업(🎨)의 멈춤과 나눔 모드의 글은 남긴다. 나눔 모드의 PR에는 사람이 멈추는 곳을 새로 만들지 않는다.
   - 그때 멈추는 예외 셋도 표 아래 한 줄로 적는다: 파괴적인 변경, 같은 판정의 두 번 실패, 리뷰 3회 뒤 남은 지적. 빈칸을 묻는 질문은 멈춤으로 세지 않는다. 머지는 사용자가 따로 정한다.
   - `skills/sdd/references/design.md`의 착수 질문과 `skills/sdd-plan/SKILL.md` §2 · §5를 계획 승인 한 번으로 맞춘다. Readiness에 ❌가 있으면 그 항목은 지금처럼 그 자리에서 묻는다.
   - `skills/sdd/references/review.md`와 `reflect.md`는 혼자일 때 따로 멈추지 않고 마무리로 모은다고 적는다. 규칙 한 줄은 마무리에서 승인받은 뒤에 적용하고 커밋한다.
   - `skills/sdd/references/ship.md`에 마무리 멈춤의 자리와 보일 것을 적는다. `skills/commit/SKILL.md`의 「REVIEW 최종 판정이 승인을 겸한다」는 「`sdd` 마무리에서 불렸으면 묻지 않는다. push와 PR 전에 마무리에서 멈춘다」로 맞춘다.
2. 단계의 시작과 끝. `skills/sdd/SKILL.md`에 한 번만 적는다.
   - 꼴: `단계 시작: <단계> · <작업 이름>` / `단계 끝: <단계> · <작업 이름>`
   - 단계 이름 여섯: 설계 · 계획 · 구현 · 리뷰 · 회고 · 마무리
   - 흐름을 이끄는 세션만 쓴다. 나눔 모드면 검증 세션이다. 단독 줄로 쓴다.
   - 세션이 바뀌거나 대화가 요약된 뒤 이어 가면 시작 줄 끝에 ` · 이어서`를 붙인다.
3. 스스로 정한 것. `skills/sdd-plan/SKILL.md` §5에서 계획을 올릴 때 목록을 붙인다. 한 줄과 있으면 이슈 댓글 번호만 적는다. 지휘가 있으면 지휘가 보고, 혼자면 계획 승인에서 사용자가 본다. 없으면 「없음」이다. 같은 목록이 PR 「결정 기록」으로 간다.
4. 구현 세션의 「못 본 것」. `skills/conductor/references/doorbell.md`의 끝 메시지를 `step N 구현 끝 · 못 본 것: <한 줄 또는 없음>`으로 바꾸고, `skills/sdd/references/implement.md` 4번을 맞춘다.
   - 테스트를 안 돌린 것은 늘 그러므로 적지 않는다.
   - 확인을 떠넘기거나 반대 증거를 설명으로 넘기면 검증 세션이 「확인 필요」로 다룬다. 검증 세션이 직접 확인하면 푼다. 못 풀면 PR 「못 본 것」에 적는다.
5. 레포 루트 `README.md`: 이번 변경으로 틀리게 되는 줄만 고친다. 흐름 그림의 🙋 자리와 「phases 복사」, 문서 표의 회고 자리다. 그 밖의 정리는 하지 않는다.
6. step 1에서 남은 글: `skills/sdd-plan/SKILL.md`의 「마무리 PR 전에 복사한 뒤 지운다」에서 복사를 뺀다. `track-brief.md`의 보고 줄과 `doorbell.md`의 「마무리 PR이면 설계 세트 줄」을 「세트를 지운 PR이면」으로 바꾼다. 이제 PR마다 세트를 지운다.
7. 판정에서 나온 고침 셋
   - `skills/sdd-plan/SKILL.md` §0: `sdd`에서 이어 왔으면 작업 폴더를 묻지 않는다. 따로 불렸고 폴더를 모르면 묻는다. `task` 이름은 세션이 정하고 계획 승인에서 같이 보인다.
   - `skills/changeset/SKILL.md` 끝 줄: `sdd` 마무리에서 불렸으면 안내하고 멈추지 않고 커밋으로 이어 간다. 따로 불렸을 때는 지금 그대로다.
   - `skills/sdd/references/design.md`의 세션 하나 모드 단락: 번호 목록 6과 7 사이에서 목록 뒤로 옮긴다. 열린 질문이 없으면 검수와 승인을 한 번에 받는다. 질문이 있으면 같은 화면에서 답을 받고, 다 닫힌 최종본으로 승인을 받는다. 이 둘은 설계 확정 한 멈춤의 이어짐이다. 「화면」 절의 규칙(질문이 남은 판은 승인 버튼 없이 연다)과 어긋나지 않게 쓴다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 단계 표에서 혼자일 때의 멈춤(🎨 제외)을 세면 셋이고, `design.md` · `sdd-plan` · `review.md` · `reflect.md` · `ship.md` · `commit`에 다른 멈춤이 없다
- `grep -rn '단계 시작:' plugins/claude-harness/skills` 결과가 `sdd/SKILL.md` 한 파일이다
- `grep -rn '구현 끝' plugins/claude-harness/skills` 결과에 옛 꼴이 없다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 혼자일 때의 길을 처음부터 끝까지 읽으며 멈춤을 센다.
2. 결과는 검증 세션이 `phases/flw-retro-pr/index.json`에 적는다.

## 금지사항

- 이해한 바 먼저 말하기(묶음 5), 규칙 판정의 자리(묶음 6), 트랙 보고 틀의 회고 두세 줄(묶음 3)은 넣지 않는다.
- 규칙 파일과 소유 경로 밖을 고치지 않는다. 예외는 위 5번의 `README.md`뿐이다(지휘 허락, 2026-12-19).
- hook 우회, 요청 범위 밖 수정 금지. `~/.claude` 아래를 읽지 않는다.
