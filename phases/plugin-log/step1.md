# Step 1: remove-stop-gate

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-log-2027-01-02/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-6 · 「코드 지도」의 `hooks/hooks.json` · `hooks/stop-gate.sh` · `hooks/lib/transcript_reads.py` · `templates/.claude/harness.json` · `docs/after-install.md`
- .claude/rules/non-obvious-patterns.md: local-docs-old-path-in-plugin, local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-1. 아무 레포도 켜지 않은 훅이 차례가 끝날 때마다 돈다. 훅과 그 설정 · 설명을 지운다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

- 쓰이는 곳: `git grep -nE 'stop[-_]?gate|stopGate' -- ':!docs/plans' ':!phases'`로 찾은 파일은 일곱이다. 아래 여섯을 이 step에서 고치고, 일곱째 `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 커밋한다
- `plugins/claude-harness/hooks/stop-gate.sh`와 `plugins/claude-harness/hooks/lib/stop_gate.py`를 `git rm`으로 지운다
- `plugins/claude-harness/hooks/hooks.json`에서 `"Stop"` 묶음을 통째로 지운다. 빈 묶음을 남기지 않는다. 앞 묶음 뒤의 쉼표도 뺀다. 다른 줄의 꼴은 그대로 둔다
- `plugins/claude-harness/hooks/lib/transcript_reads.py`의 `impl_mark`는 남긴다. `stage_reread.py`가 쓴다. 머리 글만 고친다

`plugins/claude-harness/hooks/lib/transcript_reads.py`

지금

````text
구현 세션인지(impl_mark)는 stage_reread.py 와 stop_gate.py 가 같이 쓴다.
````

새 글자

````text
구현 세션인지(impl_mark)는 stage_reread.py 가 쓴다.
````

- `plugins/claude-harness/templates/.claude/harness.json`의 `hooks` 칸에서 `"stopGate": false,` 줄을 지우고, `$comment`의 앞부분을 뺀다. 「지금」은 그 줄의 일부다

`plugins/claude-harness/templates/.claude/harness.json`

지금

````text
stopGate: 참이면 차례가 끝날 때 바뀐 파일이 있으면 verify.typecheck 를 돌려 오류면 한 번 막고, 바뀐 부분 테스트(verify.$step.test)의 실패는 알리기만 한다(stop-gate 훅). shellRules:
````

새 글자

````text
shellRules:
````

- `docs/after-install.md`에서 아래 줄을 지운다

````text
- `stop-gate`(`harness.json`의 `hooks.stopGate`가 `true`일 때만)
````

- 하던 확인: 차례가 끝날 때의 타입 검사와 바뀐 부분 테스트 → 필요 없음: 켠 레포가 없고 두 달 기록에서 돈 적이 0번이다(사용자가 지우기로 정함, PRD 「결정」)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`. typecheck와 build는 이 레포에 없다)
- `git grep -nE 'stop[-_]?gate|stopGate' -- ':!docs/plans' ':!phases'`가 0줄
- `python3 -c "import json; assert 'Stop' not in json.load(open('plugins/claude-harness/hooks/hooks.json'))['hooks']"` 종료 0
- 장면 `hlr-*` · `reg-files` 어긋남 0

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `hook-scenes.py`와 판정 스크립트를 돌리지 않는다
2. `docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md` 「불변 규칙」과 바뀐 줄을 견준다
3. 결과는 검증 세션이 `phases/plugin-log/index.json`의 이 step에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션만 고친다
- `dotfiles/**`와 `track_ledger.py`를 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외이고, 거기서도 고치지 않는다
- 적힌 새 글자를 다듬지 않는다. 「지금」의 글자가 그 파일에 정확히 한 번 나오지 않으면 멈추고 알린다
