# Step 2: reload-work-locations

`tdd: false` — 이 레포에는 테스트가 없다(ADR-072(훅 · 규칙 재설계 전까지 테스트를 두지 않는다)). 수용 조건은 실행 출력으로 본다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-carryover-2026-12-23/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-3, AC-4, AC-5
- docs/plans/pmt-carryover-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-3, R-4, R-5, R-7 · 「코드 지도」의 `hooks/lib/rule_log.py` · 「상세 설계」의 「압축 뒤 훅」
- docs/hook-authoring.md 「지금 훅을 고칠 때」
- plugins/claude-harness/hooks/lib/rule_log.py (통째로. `RELOAD_LIMIT` · `reload_text` · `names_fit` · `after_compact` · `Repo`)
- plugins/claude-harness/skills/sdd/references/plan.md 「산출물」의 `index.json` 꼴(상태 파일의 칸)
- .claude/rules/non-obvious-patterns.md의 링크 줄(「저장 폴더 안 링크를 막을 때는 … `is_symlink()`로 본다」)

## 의도

- 채우는 수용 조건: AC-3, AC-4, AC-5 — 압축 뒤 세션이 이어 갈 파일의 자리를 본다

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py` 한 파일만 고친다
- 새 함수 하나: 레포 최상위의 `phases/*/index.json`을 읽어 진행 중인 작업을 돌려준다
  - 진행 중 = `steps`가 목록이고, 그 안에 `status`가 `completed`가 아닌 것이 하나라도 있다
  - 차례는 작업 폴더 이름순이다
  - 돌려주는 것: 작업마다 (상태 파일의 레포 기준 경로, 설계서의 레포 기준 경로 또는 없음). 설계서는 `docs` 칸이 글자이고, 그 폴더가 레포 안이고, 그 안에 `DESIGN-DOC.md` 파일이 있을 때만 싣는다
  - 건너뛰는 것: JSON이 아닌 파일 · `steps`가 목록이 아닌 파일 · `phases`나 작업 폴더나 상태 파일이 링크인 것 · `docs` 칸이 절대 경로이거나 `..`으로 레포 밖을 가리키는 것(그때는 상태 파일만 싣는다)
  - 예외가 나면 빈 목록이다(R-7)
- `reload_text`에 위치 줄을 받는 인자를 더한다. 자리는 「지금 단계」 · 「쓰던 스킬」 · 「규칙 판정」 줄 다음, 규칙 글 앞이다
  - 꼴: `이어 갈 작업: <상태 파일> · 설계서 <설계서>` 또는 `이어 갈 작업: <상태 파일>`. 작업마다 한 줄이고 셋까지다(R-5)
  - 넷 이상이면 셋 뒤에 `이어 갈 작업이 그 밖에 N개 있다.` 한 줄
  - 위치 줄이 하나라도 있으면 그 뒤에 `이 파일을 읽고 이어 간다.` 한 줄
- `after_compact`: 위치 줄을 먼저 만들고, 규칙 글 본문을 넣을지 가르는 셈과 `names_fit`에 넘기는 길이에 위치 줄을 넣는다. 전체가 `RELOAD_LIMIT`을 넘지 않는다(R-3). 넘칠 때 줄어드는 것은 규칙 글이다
- 지금은 단계 · 스킬 · 규칙 글이 다 없으면 아무것도 안 낸다. 위치 줄이 있으면 그것만으로도 낸다
- 진행 중인 작업이 없으면 출력은 고치기 전과 글자가 같다(표식 여섯 글자만 다르다, R-4)
- 기록의 「다시 실음」 줄에 실은 작업 수 칸 `works`를 더한다. 0이면 칸을 넣지 않는다
- 파일 머리 주석의 `after-compact` 설명에 위치 줄을 한 구절 더한다
- 가린 샘플(훅 입력): `{"session_id":"s-0001","transcript_path":"/tmp/x/t.jsonl","cwd":"/tmp/x/repo","hook_event_name":"SessionStart","source":"compact"}`
- 가린 샘플(상태 파일 `phases/demo-task/index.json`): `{"project":"demo","phase":"demo-task","docs":"docs/plans/demo-2026-01-01","after":[],"steps":[{"step":1,"name":"a","status":"completed","tdd":false},{"step":2,"name":"b","status":"pending","tdd":false}]}`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`.claude/harness.json`의 `verify.test`)
- 아래는 모두 임시 폴더에 `git init`한 레포(원격 없음)에 `.claude/harness.json`(`{}`)을 두고, `HOME`과 훅 기록 자리를 임시 폴더로 돌려 `python3 plugins/claude-harness/hooks/lib/rule_log.py after-compact`에 위 입력(`cwd`는 그 레포)을 넣어 본다
- AC-3: 위 상태 파일과 `docs/plans/demo-2026-01-01/DESIGN-DOC.md`가 있으면 표준 출력에 `phases/demo-task/index.json`과 `docs/plans/demo-2026-01-01/DESIGN-DOC.md`가 든 줄이 한 줄 있다
- AC-4: `phases`가 없거나 모든 step이 `completed`면, 고치기 전 판(`git stash` 대신 `git show origin/main:plugins/claude-harness/hooks/lib/rule_log.py`로 꺼낸 사본)의 출력과 표식 줄을 뺀 글자가 같다. 둘 다 빈 출력이면 같다고 본다
- AC-5: 다시 싣는 글이 8,000자를 넘게 만든 레포(실린 규칙 파일 기록이 든 임시 기록과 큰 규칙 파일)에서 출력의 글자 수가 8,000 아래이고 위치 줄이 있다
- 진행 중인 작업 넷이면 위치 줄이 셋이고 「그 밖에 1개」 줄이 있다
- 설계서가 없으면 위치 줄에 「설계서」가 없다
- `phases/demo-task`가 링크면 그 작업의 줄이 없다
- JSON이 아닌 상태 파일이 있어도 종료 0이고 다른 작업의 줄은 나온다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/pmt-carryover-2026-12-23/ARCHITECTURE.md`의 경계 규칙, `.claude/rules/`의 판정.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/compact-carryover/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: AC-5의 재료(8,000자를 넘는 글)를 임시 기록으로 만들 수 없으면 blocked로 그 까닭을 낸다. 기록 꼴을 짐작해 `~/.claude` 아래의 실제 기록을 읽지 않는다
