# Step 5: docs-rejudge

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ins-rule-loop-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12 · AC-16 · 「상황별 동작」
- docs/plans/ins-rule-loop-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-7 · R-9 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「리뷰 글의 다시 판정(첫째 phase)」 · 「요청 하나 따라가기」
- docs/plans/ins-rule-loop-2026-12-22/ADR.md: ADR-095 고친 뒤 다시 판정
- 바꿀 파일: plugins/claude-harness/skills/sdd/references/review.md · plugins/claude-harness/skills/sdd/references/implement.md · plugins/claude-harness/skills/sdd/SKILL.md · plugins/claude-harness/agents/rule-judge.md
- 훅을 고치는 step이면 docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-12 · AC-16 — 세션이 다시 판정을 언제 몇 번 부르고 무엇을 넘기는지 글이 말한다
- tdd: false. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 확인은 아래 명령을 실제로 돌린 출력이다

## 작업

- 먼저 `grep -rnE '다시 부르지 않|한 번 부른|once per phase|once after' plugins/claude-harness/skills/sdd plugins/claude-harness/agents/rule-judge.md`로 판정 횟수 · 차례를 말하는 줄을 찾는다. 아래에 없는 줄이 나오면 같은 뜻으로 고치고 끝 메시지에 적는다
- `review.md` 「규칙 판정」: 「고친 뒤 다시 부르지 않는다」는 뜻의 줄을 고친다. 계획 판정은 지금처럼 다시 부르지 않는다. 구현 판정은 어김이 난 규칙 가운데 고친 것만 리뷰 단계의 마지막에 한 번 다시 부른다고 적는다
- `review.md`에 다시 판정 절차를 더한다(리뷰 단계의 마지막, 회고에 들어가기 바로 앞. 두 모드가 같다): ① 구현 판정에 어김이 없었으면 부르지 않는다 ② 회차 기록에서 구현 판정의 어김 가운데 고친 것으로 남은 규칙 id를 모은다. 안 고치기로 한 id는 뺀다. 지워서 고친 id는 넣는다. 모은 것이 없으면 부르지 않는다 ③ `python3 "$(claude-harness root)/skills/sdd/scripts/judge_call.py" 구현 --base <기준> --only <id…>`의 글을 그대로 `rule-judge`에 준다. 종료 2면 부르지 않고 출력을 리뷰 결과에 적는다 ④ 답에 어김이 있으면 더 부르지 않고 PR 본문 「사람이 볼 것」에 체크하지 않은 줄(`- [ ] 다시 판정에서도 어김: <id> <자리>`)을 넣는다 ⑤ 답 없이 끝나도 또 부르지 않는다 ⑥ 그 뒤에 코드를 또 고쳐도(PR 뒤 리뷰 포함) 다시 부르지 않는다
- `review.md`의 글은 범위 · 보고(어디에 적나) · 재시도 상한(0회) · 기본값(애매하면 부르지 않고 리뷰 결과에 한 줄)을 말한다. 굵은 글씨 · 대문자 강조를 더하지 않고 평범한 문장으로 쓴다
- `implement.md`: 「규칙 판정(구현)을 한 번 부른다」 줄은 그대로 두고, 그 줄 끝에 다시 판정은 `review.md` 「규칙 판정」을 따른다는 한 구절만 더한다
- `skills/sdd/SKILL.md`: 한 줄 흐름 · mermaid · 단계 표의 ③ REVIEW 칸에서 판정 차례를 말하는 곳에 「(어김을 고쳤으면 리뷰 끝에 그 규칙만 다시 판정)」을 한 번씩만 더한다. mermaid에는 `V[리뷰]` 뒤에 `J3[다시 판정]` 노드를 넣지 않는다(늘 도는 단계가 아니다). 다른 줄은 건드리지 않는다
- `agents/rule-judge.md`: frontmatter `description`(영어)의 부르는 때를 「…once after the last implementation step, before review, and once more at the end of review for rule ids that were violated and then fixed」 뜻으로 고친다. 본문에 두 줄을 더한다: 부른 글의 `NTH:` 줄은 읽지 않고 답에 옮기지 않는다 / `TARGET`이 `- 없음`이고 `DIFF`가 `없음`이면 값이 빠진 것이 아니다. 받은 id를 모두 `해당없음`으로 답한다
- 둘째 phase의 것(되풀이 어김 때 감사 · 지운 PR의 규칙 검사 · `--removed`)은 어느 글에도 적지 않는다(R-9)
- 걸리는 규칙 id: 없음(규칙 목록 스크립트로 확인함)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포의 `verify`는 이것 하나다)
- `bash scripts/syntax-check.sh` 통과
- `grep -rn '다시 부르지 않는다' plugins/claude-harness/skills/sdd/references/review.md`의 남은 줄이 계획 판정 · 모름 · 다시 판정 뒤를 말하는 줄뿐이다
- `grep -rnE 'removed|감사 먼저' plugins/claude-harness/skills/sdd plugins/claude-harness/agents/rule-judge.md` 가 이 step이 더한 줄에서 0건이다
- 검증 세션이 `- [ ] 다시 판정에서도 어김: a-rule src/a.ts:1` 줄을 「사람이 볼 것」 절에 넣은 PR 본문을 plugins/claude-harness/hooks/lib/pr_merge_ok.py의 남은 항목 세는 함수에 넣어 1 이상을 확인한다(AC-16)
- 검증 세션이 글만 받은 새 맥락 에이전트로 임시 레포에서 따라가 보게 한다(AC-12의 첫째 phase 몫)

## 검증 절차

1. 검증 세션이 위 AC 명령을 원격 없는 임시 레포에서 돌리고 출력과 종료 코드를 본다. 구현 세션은 문법 검사만 돌린다.
2. ARCHITECTURE 「불변 규칙」의 R-4 · R-7 · R-9 과 「경계·의존 방향」을 대조한다.
3. 결과는 검증 세션이 `phases/ins-rule-loop-1/index.json`의 이 step에 적는다: 성공 `completed` + `summary` · 판정 상한을 넘으면 `error` + `error_message` · 판단 불가면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 새 테스트 파일 · 새 훅 · 새 에이전트 · 새 스크립트 파일을 만들지 않는다. 「바꿀 파일」 밖의 파일을 고치지 않는다. 규칙 틀(`plugins/claude-harness/templates/.claude/rules/`)과 이 레포의 `.claude/rules/` · 버전 파일은 고치지 않는다.
- 커밋 글과 코드 주석에 사람 이름 · 홈 폴더 경로를 쓰지 않는다. 실제 규칙 기록 폴더에 줄을 쓰지 않는다(시험은 `CLAUDE_HARNESS_RULE_LOG`를 임시 폴더로 돌린다).
