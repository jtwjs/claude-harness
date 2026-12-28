# Step 8: settle-before-cell

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/pr-shot-2026-12-28/PRD.md: 「상황별 동작」의 「새로 만든 화면이나 상태다」 줄과 AC-1

## 의도

- 채우는 수용 조건: AC-1 · AC-4: 「전」 칸에 무엇을 넣는지 한 기준으로 정한다. 사용자가 2026-12-28에 정했다(AI 추천 수용)

## 작업

모든 경로는 `plugins/claude-harness/` 아래다. 글자는 아래에 적힌 그대로 넣는다. 글이 틀렸다고 보면 고치지 않고 검증 세션에 알린다.

### `skills/pr-write/references/screenshots.md`

「2. 찍는다」의 「전」과 「후」 줄

지금:

~~~~
새 화면이면 「전」을 찍지 않는다
~~~~

바꾼 뒤:

~~~~
고치기 전에 같은 조작으로 볼 수 있던 상태면, 빈 화면이었어도 그 옛 화면을 「전」으로 찍는다. 볼 수 없었으면 찍지 않고 칸에 `없음(신규)`을 쓴다
~~~~

「4. 붙인다」 본보기 표의 두 행

지금:

~~~~
   | 목록 | ![목록 — 전](.claude/reports/list-filter/list-before.png) | ![목록 — 후](.claude/reports/list-filter/list-after.png) |
   | 목록 — 빈 상태 | 없음(신규) | ![목록 — 빈 상태 — 후](.claude/reports/list-filter/empty-after.png) |
~~~~

바꾼 뒤:

~~~~
   | 목록 — 빈 상태 | ![목록 — 빈 상태 — 전](.claude/reports/list-filter/empty-before.png) | ![목록 — 빈 상태 — 후](.claude/reports/list-filter/empty-after.png) |
   | 필터 창 | 없음(신규) | ![필터 창 — 후](.claude/reports/list-filter/filter-after.png) |
~~~~

「4. 붙인다」 본보기 명령의 `--attach` 세 줄

지금:

~~~~
     --attach .claude/reports/list-filter/list-before.png \
     --attach .claude/reports/list-filter/list-after.png \
     --attach .claude/reports/list-filter/empty-after.png
~~~~

바꾼 뒤:

~~~~
     --attach .claude/reports/list-filter/empty-before.png \
     --attach .claude/reports/list-filter/empty-after.png \
     --attach .claude/reports/list-filter/filter-after.png
~~~~

「4. 붙인다」의 끝 문단 첫 구절

지금:

~~~~
「전」을 안 찍어 두었으면 칸에
~~~~

바꾼 뒤:

~~~~
볼 수 있던 「전」을 안 찍어 두었으면 칸에
~~~~

「6. PR 뒤에 화면이 바뀌면」 문단의 끝에 이어서

더하는 글:

~~~~
 누르기 전에 묻거나 확인을 받아야 하면, 그 칸의 옛 그림을 먼저 `못 찍음: 확인 기다림`으로 바꾸고 답을 받은 뒤 찍어 붙인다. 옛 그림을 두면 실제와 다른 화면이 PR에 남는다.
~~~~

### `skills/pr-write/SKILL.md`

4.8단계 「해당하면」 줄의 끝 문장

지금:

~~~~
새 화면이면 `전` 칸에 `없음(신규)`을 적는다
~~~~

바꾼 뒤:

~~~~
고치기 전에 같은 조작으로 볼 수 없던 상태면 `전` 칸에 `없음(신규)`을 적는다
~~~~

### `skills/sdd/references/implement.md`

「화면이 바뀌는 작업이면」 문단의 끝 문장

지금:

~~~~
새 화면만 만들면 찍지 않는다.
~~~~

바꾼 뒤:

~~~~
고치기 전에 같은 조작으로 볼 수 있는 상태가 하나도 없으면 찍지 않는다.
~~~~

### `templates/.github/PULL_REQUEST_TEMPLATE.md`

「스크린샷 (UI 변경 시)」 절의 주석 한 구절

지금:

~~~~
새 화면이면 전 칸에 "없음(신규)"을,
~~~~

바꾼 뒤:

~~~~
고치기 전에 볼 수 없던 상태면 전 칸에 "없음(신규)"을,
~~~~

## Acceptance Criteria

- `tdd: false`. 이 레포의 플러그인에는 테스트가 없다(ADR-072)
- `bash scripts/syntax-check.sh` 종료 0(`verify.test`. 검증 세션이 돌린다)
- `grep -rnE '새 화면이면 [「`]?전[」` ]|새 화면만 만들면' plugins/claude-harness`가 0줄

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행하고, 바뀐 글이 「작업」의 글자와 같은지 본다. 구현 세션은 테스트를 돌리지 않는다.
2. ARCHITECTURE.md 「불변 규칙」과 견준다.
3. 결과는 검증 세션이 `phases/pr-shot/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 사람 이름 · 개인 컴퓨터의 실제 경로 · 특정 브라우저 도구의 이름(Playwright는 뺀다)을 쓰지 않는다. 이 레포는 공개돼 있다.
