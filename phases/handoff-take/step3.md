# Step 3: register-hook

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「코드 지도」의 `plugins/claude-harness/hooks/hooks.json` 행 · 「불변 규칙」의 R-4 · R-7
- plugins/claude-harness/hooks/hooks.json: `SessionStart` · `UserPromptSubmit`
- docs/after-install.md: 「레포 밖 설정」 · 「훅이 도는 곳」
- plugins/claude-harness/hooks/handoff-take.sh

## 의도

- 채우는 수용 조건: AC-10. 훅이 세션 시작과 프롬프트에 실제로 불린다

## 작업

- `plugins/claude-harness/hooks/hooks.json`: `SessionStart`의 첫 묶음(matcher 없음)에서 `conductor-context.sh` 다음에, `UserPromptSubmit`의 첫 묶음에서 `rule_log.py signal` 다음에 `bash \"${CLAUDE_PLUGIN_ROOT}/hooks/handoff-take.sh\"`를 더한다. `timeout`은 10이다. `statusMessage`는 달지 않는다. 프롬프트마다 화면에 글이 뜨지 않게 한다
- `docs/after-install.md` 두 곳
  - 「`conductor.json`을 읽는 것」 줄: `conductor-context` 다음에 `handoff-take`를 더한다
  - 「모든 레포에서 도는 훅」 목록: `conductor-context`(지휘 자리일 때만 출력) 줄 다음에 `- `handoff-take`(지휘 자리일 때만. 관측 도구가 넘긴 줄을 차례가 시작될 때 한 번 싣는다)`를 더한다
- 버전 1.17.0(지휘, 2026-12-30): `.claude-plugin/marketplace.json` · `plugins/claude-harness/.claude-plugin/plugin.json`은 구현 세션이, `.claude/harness.json`의 `harness.version`은 검증 세션이 넘기기 전에 고친다. 셋 밖에 `1.16.0`이 든 파일은 `kits/`의 잠금 파일뿐이고 다른 패키지의 판이라 고치지 않는다(2026-12-30에 `git grep`으로 봄)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `python3 -c "import json; h=json.load(open('plugins/claude-harness/hooks/hooks.json'))['hooks']; print([sum('handoff-take.sh' in x['command'] for g in h[e] for x in g['hooks']) for e in ('SessionStart','UserPromptSubmit')])"`가 `[1, 1]`을 낸다
- `grep -c handoff-take docs/after-install.md`가 2다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/handoff-take/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- 셋째 PR의 일(훅 기록의 여덟째 · 아홉째 칸 · 게이트 줄 · `records.json` · 받은 사실을 쓴 기록)은 하지 않는다.
