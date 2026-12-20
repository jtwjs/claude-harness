# Step 5: docs-version

## 읽어야 할 파일

- docs/plans/ldg-2026-12-20/PLAN.md 전부 · ADR.md
- plugins/claude-harness/docs/principles/write-for-agents.md
- plugins/claude-harness/skills/conductor/SKILL.md와 references/session-end.md · decisions.md · seat.md · dispatch.md · doorbell.md

## 의도

- 지휘가 진행판과 이어받기를 손으로 쓰지 않고 명령 넷을 쓰게 한다

## 작업

- `references/ledger.md`를 새로 쓴다: 언제 어느 명령을 부르나(종류 다섯) · `done`이 멈추는 때와 고르는 법 · `--without`을 쓰는 때 · 덜 적음이 보이면 할 일 · 이미 돌던 트랙을 옮길 때 `--at` · 트랙은 장부에 쓰지 않는다. 범위 · 보고 형식 · 다시 시도 횟수(덜 적음은 한 번 다시 부르고, 또 실패하면 출력과 함께 사용자에게 알린다) · 애매할 때 기본값(끝내지 않고 연 채로 둔다)을 적는다. 명령 도움말을 되풀이하지 않는다
- `SKILL.md` 「상황 → 절」 표에 한 행: 트랙을 열었다 · 막혔다 · 부탁을 그 차례에 못 끝냈다 · 나중에 잴 것이 생겼다 · 트랙이 끝났다
- `session-end.md`: 「진행 기록 파일에 적고」를 날짜 없는 약속 줄로 바꾼다. 「작업의 끝」에 `done`을 넣는다. 대기 줄을 적으면 그 약속을 닫는다. PR마다 머지 뒤 `done --check`
- `decisions.md` 「끝난 문서는 치운다」의 「진행판」을 지금 남는 문서 이름으로 바꾼다
- `seat.md`: 시작 훅이 넣는 것에 장부 현황을 더하고, 손댈 것 없는 레포는 한 줄로 모인다고 고친다
- `dispatch.md`: 트랙을 열 때 `add 트랙` 한 줄
- `plugins/claude-harness/templates/seat/CLAUDE.md.tmpl`: 「진행판」 낱말만 고친다. 다른 글자는 건드리지 않는다
- `README.md`: `conductor` 스킬과 `conductor-context` 훅 설명 줄
- 버전 0.104.0: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`
- 강조하는 말과 🔴 없이 평범한 문장으로 쓴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -rnE '진행판|진행 기록|이어받기' plugins/`에 손으로 쓰라는 줄이 0
- `git diff --numstat`로 `CLAUDE.md.tmpl`이 1줄 더하고 1줄 지움
- `tdd: false` 사유: ADR-072

## 검증 절차

검증 세션이 옛 글과 새 글을 나란히 보고, 새 맥락 에이전트 하나에 글만 주어 임시 자료로 돌려 본다.

## 금지사항

- step 1의 금지사항과 같다.
