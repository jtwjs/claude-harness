# Step 3: work-log-file

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md(훅 파일을 고칠 때)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-47 · AC-52 · AC-53 · AC-59 · AC-60
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-9 · R-10 · 「상세 설계」의 「작업 기록」 · 「공통 관심사」의 보안
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-138의 「할 일과 이유」
- plugins/claude-harness/hooks/lib/paths.py: `fact_use_file`(자리를 정하는 본보기)
- plugins/claude-harness/skills/sdd/scripts/fact_use.py: `row`(줄의 키 본보기. 잠그고 다 읽는 쓰기는 따르지 않는다)
- plugins/claude-harness/hooks/lib/identifier_check.py: `read_words`(비공개 목록을 읽는 법)
- plugins/claude-harness/hooks/lib/identifier_session.py: `find_list`(목록 자리의 차례)
- plugins/claude-harness/records.json: `fact-use`

## 의도

- 채우는 수용 조건: AC-47 · AC-52 · AC-53 · AC-60의 쓰는 쪽과 AC-59의 칸. 글이 파일에 닿는 길을 한 곳에 둔다

## 작업

- `plugins/claude-harness/paths.json`의 `local`에 `"workLog": "work-log.jsonl"`을 더한다. `plugins/claude-harness/hooks/lib/paths.py`에 `work_log_file()`을 더하고 `LOCAL_KEYS`에 넣는다. 법은 `fact_use_file`과 같다
- 새 파일 `plugins/claude-harness/hooks/lib/work_log.py`. 표준 라이브러리와 같은 폴더의 파일만 쓴다. `python3 -I -S`로 불려도 돌게 자기 폴더를 `sys.path`에 넣는다. 예외를 내지 않고 글도 내지 않는다
  - `clean(text) -> str`: 줄바꿈을 빈칸으로 잇는다 → 비공개 낱말과 열쇠 꼴을 본다 → 120자를 넘으면 자르고 `…`를 붙인다. 걸리면 글 전체가 「가림」이다. 자르기 전의 글로 본다. 120자째까지 남기고 그 뒤에 `…`를 붙인다
  - 비공개 낱말: 자리는 `CLAUDE_PRIVATE_WORDS`, 없으면 `paths.private_list()`다. 읽고 견주는 법은 `identifier_check.read_words`를 쓰고, 다시 짜지 않는다. 환경 변수나 `private_list()`가 준 자리에 파일이 없으면 「목록 없음」이고, 있는데 못 읽거나 줄의 문법이 틀리거나 경로 계약을 못 읽으면 「가림」이다
  - 열쇠 꼴의 목록은 설계서 「10. 상세 설계」가 정본이다. `DESIGN-DOC.md`에서 그 줄만 grep으로 찾아 읽는다. 앞 글자는 낱말의 앞에 올 때만, 뒤에 열쇠만큼 긴 글이 이어질 때만 본다. `task-list` · `disk-usage`처럼 흔한 말을 가리지 않으려는 것이다. 이름은 `GITHUB_TOKEN` · `api_key`처럼 앞에 말이 붙어도 보고, 값을 넣은 꼴(`=` · `:`)일 때만 본다. 「token 칸을 더한다」는 가리지 않는다
  - 넘긴 글이 없으면 비공개 목록을 읽지 않고 `identifier_check`도 불러오지 않는다. 성공 뒤 훅이 이 길을 기다린다
  - `stage_row(repo, branch, track, stage, by, do=None, why=None, session=None) -> bool` · `track_row(repo, track, title, session=None) -> bool`. 둘이 같이 쓰는 키는 `_common(…)`이 사전으로 돌려준다(정본을 견주는 검사가 이 세 함수를 이름으로 찾아 키를 읽는다). 한 줄 이름이 비면 안 쓰고 False다. 줄의 키는 ARCHITECTURE 「작업 기록」의 표가 정본이다. 빈 글은 「할 일 없음」 · 「이유 없음」이다. 세션은 받은 값, 없으면 `CLAUDE_CODE_SESSION_ID`다. 둘 다 없으면 키를 뺀다. `t`는 시간대가 붙은 ISO 8601이다
  - 덧붙이기: `os.open(…, O_WRONLY | O_APPEND | O_CREAT | O_NOFOLLOW, 0o600)` 뒤 줄바꿈까지 든 바이트를 `os.write` 한 번으로 쓴다. 덜 써졌으면 이어 쓰지 않고 False다. 잠금을 걸지도 보지도 않고, 있던 파일을 읽지 않는다. 폴더가 없으면 0700으로 만든다. 보통 파일이 아니면 안 쓴다. 이름 있는 파이프가 놓여 있어도 열다가 멈추지 않게 한다
- `plugins/claude-harness/records.json`: `records`에 `work-log`를 더한다. 종류 둘(단계 · 트랙)과 키의 뜻, 빈 값의 낱말 셋(「할 일 없음」 · 「이유 없음」 · 「가림」), 깨진 줄은 읽는 쪽이 건너뛴다는 것, 1.23.0부터 있다는 것을 적는다. step 2에서 올린 `version` 3은 그대로다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 장면: 비공개 낱말 · 열쇠 꼴 · 120자 뒤에 있는 열쇠 · 못 읽는 목록 · 없는 목록 · 환경 변수로 준 목록마다 남은 글과 표준 출력 · 오류에 원문이 없다
- 검증 세션의 장면: 120자씩 든 줄을 여덟 프로세스가 나란히 500줄씩 쓰면 4,000줄이 모두 온전하고, 줄마다 `os.write`가 한 번이다. 다른 프로세스가 파일을 잠근 동안 쓰면 1초 안에 끝나고 줄이 있다
- 검증 세션의 장면: 파일이 링크 · 폴더 · 이름 있는 파이프 · 쓸 수 없음이면 False이고 멈추지 않는다 · 세션 번호가 있을 때와 없을 때의 키 · 새 파일의 권한이 0600이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/work-track/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록 · 비공개 낱말 목록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 기록을 못 쓰거나 못 읽거나 틀려도 훅 · 스크립트 · 게이트의 판정과 종료 코드를 바꾸지 않는다(R-1 · R-11). 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-2). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 시험에 쓰는 열쇠 꼴의 글은 지어낸 것만 쓰고, 파일에 이어 붙인 한 글자열로 두지 않는다(푸시할 때 비밀값 검사에 걸린다).
