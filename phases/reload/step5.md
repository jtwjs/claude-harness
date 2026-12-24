# Step 5: words-docs-version

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/reload-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-22 · AC-23
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-9 · 「코드 지도」의 `decisions.md` · 틀 `tracks.md` · `SKILL.md` · `terms.md` · `after-install.md` · 버전 파일 셋 · 「상세 설계」의 「막힘 글」
- plugins/claude-harness/skills/conductor/references/decisions.md 126줄 · plugins/claude-harness/templates/.claude/references/tracks.md 77줄
- docs/after-install.md 의 `worktree-read-first` 줄 둘(78줄 · 104줄 근처)
- scripts/release.sh (버전 파일 셋이 어디인지)

## 의도

- 채우는 수용 조건: AC-22 · AC-23 — 두 글의 낱말을 바꾸고, 새 훅을 글에 적고, 버전을 올린다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 확인은 검증 세션이 먼저 커밋한 장면(`scripts/hook-scenes.py`)의 실행 출력으로 한다.

## 작업

- `decisions.md` 126줄. 지금: 「한 세션이 둘 다 맡고 쓰는 다른 트랙이 없으면 그 세션이 같은 PR에서 고친다.」 새 글자: 「한 역할이 둘 다 맡고 쓰는 다른 트랙이 없으면 그 역할이 같은 PR에서 고친다.」 그 줄의 다른 문장은 그대로다
- 틀 `tracks.md` 77줄. 지금: 「한 세션이 둘 다 맡고 그 계약을 쓰는 다른 트랙이 없으면,」 새 글자: 「한 역할이 둘 다 맡고 그 계약을 쓰는 다른 트랙이 없으면,」 그 줄의 나머지는 그대로다
- 다른 글의 「한 세션이」는 세션 모드를 설명하는 말이라 고치지 않는다
- `plugins/claude-harness/skills/sdd/SKILL.md` 「단계의 시작과 끝」의 줄 「세션이 바뀌거나 대화가 요약된 뒤 이어 가면 시작 줄 끝에 ` · 이어서`를 붙인다」를 이렇게 바꾼다: 「세션이 바뀌거나 대화가 요약된 뒤 이어 가면 시작 줄 끝에 ` · 이어서`를 붙인다. 대화가 요약된 뒤에는 훅(`stage-reread`)이 마지막 단계 줄로 다시 읽을 글을 정하니, 단계가 바뀌면 줄을 바로 쓴다」
- `plugins/claude-harness/docs/terms.md`: 「단계 글」 한 줄을 더한다. 뜻: `sdd` 단계마다 들어갈 때 읽는 참조 글이고, 대화가 압축된 뒤에는 `stage-reread` 훅이 다시 읽게 한다. 자리는 그 글의 낱말 차례를 따른다
- `docs/after-install.md`: 훅 목록과 훅 기록 설명의 `worktree-read-first` 줄 아래에 `stage-reread` 줄을 같은 꼴로 더한다(파일 수정 도구는 늘, 셸은 명령에 `commit`이라는 글자가 있을 때만)
- 버전 파일 셋(`plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`)의 0.139.0을 0.140.0으로 바꾼다. 릴리스 스크립트는 돌리지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat <step 시작 커밋> -- plugins/claude-harness/skills/conductor/references/decisions.md plugins/claude-harness/templates/.claude/references/tracks.md` 가 파일마다 `1	1`
- `grep -rn '0\.139\.0' plugins/claude-harness/.claude-plugin/plugin.json .claude-plugin/marketplace.json .claude/harness.json` 이 0줄이고 `0.140.0`이 셋에 있다
- `python3 scripts/hook-scenes.py` 종료 0 — 검증 세션이 돌린다(사본 짝 검사 포함)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/reload-2026-12-24/ARCHITECTURE.md`의 「경계·의존 방향」과 「불변 규칙」.
3. 결과는 검증 세션이 `phases/reload/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지. 이 레포에서 테스트 파일에 해당하는 것은 `scripts/hook-scenes.py`다. 구현 세션은 이 파일을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 커밋하기 전에 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로가 없는지 본다. 이 레포는 공개돼 있다.
