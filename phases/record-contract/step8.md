# Step 8: terms-and-version

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「용어」의 받은 사실을 쓴 기록 · 기록 칸의 정본
- plugins/claude-harness/docs/terms.md (통째로)

## 의도

- 채우는 수용 조건: 없음. 새 용어를 한 장에 두고, 지휘가 낸 버전을 적는다

## 작업

- `plugins/claude-harness/docs/terms.md`: `| 받은 표시 |` 행 다음에 아래 세 행을 글자 그대로 더한다

  `| 게이트 줄 | 훅 기록에서 출처 칸이 `gate`인 줄. 구현 시작 관문 · 테스트 판정 둘 · 검증 명령이 끝날 때 한 줄씩 남긴다 |`

  `| 기록 칸의 정본 | 훅 기록 · 규칙 기록 · 받은 표시 · 받은 사실을 쓴 기록의 칸과 결과 낱말의 뜻을 적은 플러그인 폴더의 `records.json`. 다른 도구가 이 파일을 보고 기록을 읽는다 |`

  `| 받은 사실을 쓴 기록 | 지휘가 맡긴 일마다 받은 사실 번호와 안 쓴 번호 · 틀린 번호를 적은 한 줄. 하네스 폴더의 `fact-use.jsonl`에 쌓인다. 사실의 글은 담지 않는다 |`
- 버전 1.17.0을 1.18.0으로 올린다. 자리는 셋이다(찾은 글자 `1\.17\.0`, 설계 세트 밖): `.claude-plugin/marketplace.json` · `.claude/harness.json`의 `harness.version` · `plugins/claude-harness/.claude-plugin/plugin.json`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat`: `terms.md`는 더한 줄 3 · 지운 줄 0이고, 버전 파일 셋은 1 · 1이다
- `git grep -n '1\.17\.0' -- . ':!docs/plans' ':!phases'`가 0줄이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`와 `scripts/records-check.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 새 main을 받다가 이 파일들이 충돌하면 풀지 않고 알린다. 다른 트랙도 고칠 수 있다.
