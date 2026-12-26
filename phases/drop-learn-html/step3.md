# Step 3: run-three-skills-for-real

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「결정」의 「학습용과 주간 복습」 · 「온보딩」 줄 · 「수용 조건」의 학습용을 빼는 줄
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「테스트 전략」
- `plugins/claude-harness/skills/tutorial/SKILL.md` · `plugins/claude-harness/skills/request-map/SKILL.md` · `plugins/claude-harness/skills/ledger-audit/scripts/audit_path.py`

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-9 — 실제로 돌고, 화면이 넘어가고, 새 막힘이 없다. 부품을 옮긴 뒤에도 세 스킬이 실제로 도는지 리뷰 앞에서 본다

## 작업

검증 세션이 한다. 저장 폴더는 임시 설정으로 바꿔, 쌓인 결과 폴더에 쓰지 않는다.

1. 새 맥락 에이전트에게 고친 `tutorial/SKILL.md`만 주고, 작은 시험 레포로 한 장을 만들게 한다. `part_check.py`의 종료 코드를 적는다
2. 만든 HTML을 Aside로 열어 다음 · 이전으로 장이 넘어가는지, 단계 그림이 자라는지, 왼쪽 지도가 보이는지 본다. Aside가 안 되면 멈추지 않고 「화면 못 봄: 이유」를 적는다. 다른 브라우저로 넘어가지 않는다
3. `request-map`은 저장 경로와 넣을 틀 경로가 실제로 있는지, `ledger-audit`은 `audit_path.py`를 임시 레포로 돌려 본다
4. 읽는 양 앞뒤를 `wc -c`로 잰다: `explain` 폴더 합, `tutorial`이 읽는 글 합
5. 옮긴 두 스킬의 글로 글 시험(`test-reader`)을 앞뒤 같은 과제로 돌린다

## Acceptance Criteria

- 위 다섯의 명령 · 종료 코드 · 숫자가 이 step의 `summary`에 있다
- 앞에 없던 막힘이 0이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 아키텍처 체크리스트 대조: `ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」.
3. 결과는 검증 세션이 `phases/drop-learn-html/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `docs/plans/` · `phases/*/`)은 고치지 않는다. 옛 이름을 셀 때 이 파일들을 뺀다.
- `~/.claude` 아래와 `~/.local/share/claude-harness` 아래를 읽거나 고치지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `plugins/claude-harness/hooks/**`는 다른 트랙의 파일이라 고치지 않는다.
