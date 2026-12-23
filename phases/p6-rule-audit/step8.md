# Step 8: fix-review-round1

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-3 (제목을 grep으로 찾아 그 줄만 연다)
- plugins/claude-harness/agents/rule-auditor.md: 전체
- plugins/claude-harness/skills/conductor/references/decisions.md: 「규칙 전체 감사」 묶음
- plugins/claude-harness/skills/harness-gaps/SKILL.md: 「8. 규칙 후보 모으기」의 「때.」 문단

## 의도

- 채우는 수용 조건: AC-8 · AC-9 — 새 맥락 글 리뷰 1회차의 지적 여덟 가운데 일곱을 고친다. 맞는 규칙이 「전제 바뀜」으로 나오는 것, 못 잰 감사가 「감사 못 함」으로 읽히는 것, 넘친 지울 후보가 빠지는 것을 막는다(R-3)
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

적힌 글자만 바꾸고 그 줄의 다른 글자는 그대로 둔다. 지금 글자가 파일과 다르면 고치지 않고 다른 곳을 끝 메시지에 적고 멈춘다.

`plugins/claude-harness/agents/rule-auditor.md`

1. 머리 `description`
   - 지금: `sdd reflect after rule-doc changes, and the conductor's monthly audit.`
   - 새 글: `sdd reflect after rule-doc changes, the conductor's monthly audit, and harness-gaps rule-candidate collection when there is no conductor.`
2. 「입력」 표
   - 지금: `이번에 바뀐 줄. 한 달 감사면 「없음」`
   - 새 글: `이번에 바뀐 줄. 한 달 감사와 규칙 후보 모으기의 감사면 「없음」`
3. 「절차」 5
   - 지금: `규칙 줄의 이유 문장이 기대는 것(장치 · 파일 · 구조 · 도구)을 `ROOT` 안에서 찾는다. 지금 없으면 「전제 바뀜」이다.`
   - 새 글: `규칙 줄의 이유 문장이 기대는 것 가운데 레포 안에 있어야 하는 것(장치 · 파일 · 구조)을 `ROOT` 안에서 찾는다. 지금 없으면 「전제 바뀜」이다. 레포 밖에 있는 것이 보통인 것(운영체제 · 셸 · CLI · 외부 서비스)은 찾지 않고 내지 않는다.`
4. 「절차」 6에서 `「모름: 기록 없음 <개수>개」` 가 든 줄 바로 아래에 한 줄을 더한다(들여쓰기는 그 줄과 같다).
   - 새 글: `   - id(`**[id]**` 꼴)가 없는 규칙 줄은 기록과 견줄 수 없다. 후보로도 「모름」 개수로도 세지 않고, 표 아래에 「지울 후보: 못 잼(id 없는 규칙 줄 <개수>개)」 한 줄을 쓴다.`
5. 「내지 않는 것」
   - 지금: `harness-doctor와 문법 검사가 본다.`
   - 새 글: `harness-doctor와 문법 검사가 본다. 규칙 줄의 이유가 기대는 파일이 없어진 것은 여기에 걸리지 않는다. 절차 5의 「전제 바뀜」으로 낸다.`
6. 「출력」 2
   - 지금: `넘치면 표 아래에 나머지의 줄 둘만 한 줄씩 적는다. 낼 것이 없으면 「없음」 한 줄.`
   - 새 글: `넘치면 표 아래에 나머지의 줄 둘만 한 줄씩 적는다. 넘친 줄이 지울 후보면 앞에 「지울 후보」를 붙인다. 표에 낼 행이 없으면 「없음」 한 줄을 쓰고, 절차 6이 낸 표 아래 줄은 그 아래에 그대로 쓴다.`

`plugins/claude-harness/skills/conductor/references/decisions.md` 와 `plugins/claude-harness/skills/harness-gaps/SKILL.md` (두 파일에 같은 글자가 한 번씩 있다)

7. 지금: `표 아래 줄(「지울 후보: 못 잼」 · 「모름: 기록 없음」 · 「근거 없음」)도 같이 보인다.`
   새 글: `표 아래 줄(「지울 후보: 못 잼」 · 「지울 후보: 없음」 · 「모름: 기록 없음」 · 「근거 없음」 · 넘친 줄)도 같이 보인다.`

`plugins/claude-harness/skills/conductor/references/decisions.md`

8. 지금: `「지울 후보」 줄은 마지막으로 쓰인 날을 같이 보이고,`
   새 글: `「지울 후보」 행은 그 규칙이 기록에 마지막으로 판정되거나 거절된 날을 같이 보이고,`

`plugins/claude-harness/skills/harness-gaps/SKILL.md`

9. 지금: `4번의 일곱 칸은 감사 행에 쓰지 않는다.`
   새 글: `「기술 사실」 행은 맞는지 확인하지 않은 줄이라 「웹 확인 안 함」을 붙여 보인다. 4번의 일곱 칸은 감사 행에 쓰지 않는다.`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -c '운영체제' plugins/claude-harness/agents/rule-auditor.md` 가 1이다
- `grep -c 'id 없는 규칙 줄' plugins/claude-harness/agents/rule-auditor.md` 가 1이다
- `grep -rn '넘친 줄)도 같이 보인다' plugins/ | wc -l` 이 2이다
- `grep -rn '마지막으로 쓰인 날' plugins/ | wc -l` 이 0이다
- `grep -c '웹 확인 안 함' plugins/claude-harness/skills/harness-gaps/SKILL.md` 가 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/p6-rule-audit/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 위 아홉 곳 밖의 줄은 다듬지 않는다.
- 규칙 파일 · `README.md` · `phases/` · `docs/plans/` · 버전 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 커밋 글과 고치는 글에 사람 이름 · 홈 경로 · 지휘 자리의 글을 쓰지 않는다.
