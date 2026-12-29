# Step 2: take-handoff-hook

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/hook-authoring.md (훅을 만들기 전에 통째로 읽는다)
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」의 넘길 줄 · 넘겨받는 훅 · 받은 표시가 든 행 모두 · 「수용 조건」의 AC-10 ~ AC-14 · AC-25 · AC-30 · AC-31 · AC-32 · AC-35 · AC-42
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-4 · R-5 · R-7 · R-8 · R-13 · 「상세 설계」의 「넘길 줄 파일의 자리」부터 「같은 이름 `rule_ver`의 뜻」까지
- docs/plans/plugin-observe-2026-12-29/ADR.md: 넘길 줄을 지휘 세션에 넣는 방식
- plugins/claude-harness/hooks/conductor-context.sh (지휘 자리에서만 도는 훅의 꼴. 껍데기의 꼴을 따른다)
- plugins/claude-harness/hooks/lib/conductor.py (`is_seat()`)
- plugins/claude-harness/hooks/lib/hook-log.sh (`hook_log_on_exit()`)
- plugins/claude-harness/hooks/lib/rule_log.py: `append()` · `harness_column()`
- plugins/claude-harness/hooks/lib/paths.py: `handoff_taken_file()`
- scripts/hook-scenes.py: 머리 글 · `fake()` · `seat_fake_json`이 부르는 준비 함수 · 장면마다 지우는 환경 변수의 정규식

## 의도

- 채우는 수용 조건: AC-10 ~ AC-14 · AC-25 · AC-30 · AC-31 · AC-32 · AC-35 · AC-42. 지휘 자리의 훅이 넘길 줄을 한 번만 싣는다

## 작업

- 새 파일 `plugins/claude-harness/hooks/handoff-take.sh`: 껍데기. `hook_log_on_exit handoff-take`를 쓰고, 입력을 읽어 `HOOK_INPUT`에 두고, 판정 파일을 `python3 -I`로 부른다. 판정 파일이 낸 결과 낱말과 상세를 `HOOK_RESULT` · `HOOK_DETAIL`에 넣고, 문맥 글만 표준 출력에 낸다. 늘 종료 0이다. 머리 주석은 `docs/hook-authoring.md`의 틀로 채운다(ADR-136)
- 새 파일 `plugins/claude-harness/hooks/lib/handoff.py`: 판정. 표준 라이브러리만 쓴다. 상수(글자 꼴 · 한 번에 싣는 20줄 · 잠금을 기다리는 시간)는 파일 위에 모은다
  - `source_file(env) -> str`: 넘길 줄 파일의 자리. 빈 글자인 변수는 없는 것으로 본다. 상대 경로면 오류다. 링크를 풀지 않는다
  - `one_shot(env) -> bool`: 한 번 묻고 끝나는 실행인가
  - `parse(line: bytes) -> dict | None`: 값의 꼴을 본다. 「거절」 칸이 어긋나면 `None`, 「가림」 칸이 어긋나면 그 값만 비운다. 정규식은 `fullmatch`에 `re.ASCII`로 건다. 참 · 거짓(`True`)을 숫자 1로 받지 않는다
  - `render(rows, bad, left) -> str`: 싣는 글
  - `take(...)`: 아래 차례
- 차례는 ARCHITECTURE의 「넘겨받는 훅의 차례」 그대로다: 지휘 자리 → 한 번 묻고 끝나는 실행 → 파일 읽기 → 안 받은 줄 고르기 → 꼴 보기 → 받은 표시 쓰기 → 싣기
- 고정할 규칙
  - 표시를 쓴 것이 확인된 뒤에만 싣는다(R-5). 쓰기가 덜 됐으면 싣지 않는다
  - 받은 표시 파일은 볼 줄(줄바꿈으로 끝난 줄)이 하나라도 있을 때만 연다. 그 앞에서 끝나는 길에서는 파일도 폴더도 만들지 않는다
  - 잠금은 받은 표시 파일에 `fcntl.flock`으로 건다. 받은 표시를 읽는 일은 잠금 안에서 한다. 잠금 밖에서 읽은 값으로 고르면 두 지휘 세션이 같은 줄을 싣는다. 2초 안에 못 잡으면 `error`로 끝난다
  - 받은 표시 파일이 링크이거나 보통 파일이 아니거나 못 읽으면 싣지 않고 `error`다. 받은 것이 없다고 보지 않는다. 새로 만들면 권한은 0600, 폴더는 0700이다. 있던 끝 줄이 줄바꿈 없이 끊겼으면 줄바꿈을 먼저 붙이고 덧붙인다. 깨진 표시 줄은 건너뛰어 읽는다
  - 줄은 바이트로 다룬다. 지문은 그 바이트에서 끝의 줄바꿈 한 글자만 뺀 것으로 센다. `\r`도 다듬지 않는다. 빈 줄(바이트 0개)은 줄로 세지 않는다
  - 지금 하네스 판은 `harness_column()`과 같은 길로 읽는다. 못 읽으면 표시에 `harness` 키를 빼고, 옛 「꼴 다름」 표시를 같은 판으로 본다
  - 「꼴이 다른 줄 N」의 N은 처음 본 줄만 센다. 옛 판의 표시가 있던 줄이 여전히 꼴이 다르면 N에 넣지 않고 지금 판의 표시만 적는다
  - 20줄 상한은 싣는 줄에만 건다. 넘친 줄에는 표시를 쓰지 않는다. 글 끝에 「남은 줄 M. 다음 차례에 이어 싣는다」를 붙인다
  - 표시와 훅 기록에 줄의 글을 담지 않는다(R-2). 오류의 상세는 종류 이름만 적는다
- 싣는 글
  - 머리는 ARCHITECTURE의 「싣는 글의 머리」 글자 그대로다. 꼴이 다른 줄만 있으면 머리의 `N줄` 문장 대신 「[관측 화면에서 넘어온 줄] 꼴이 다른 줄 N. 글은 싣지 않았다」 한 줄이다. 둘 다 있으면 머리와 줄들 아래에 「꼴이 다른 줄 N. 글은 싣지 않았다」를 붙인다
  - 한 줄의 꼴: `- 규칙 보자 · 훅 block-sample · 레포 sample-repo · 상태 harm-heavy · 2026-12-01 ~ 2026-12-29 · 막음 5 · 돎 40 · 다시 막힘 2 · 세션 3 · 도움 1 · 방해 4 · 규칙 버전 0123456789ab · 번호 h-0001`. 「판정 틀림」이면 `번호` 앞에 `부른 번호 <call>`이 든다. `rule_ver`가 없으면 그 조각을 뺀다. `basis`의 값이 없거나 꼴이 어긋나면 `모름`이다. `판정 틀림`이고 `훅`이면 끝에 ` · 수는 그 훅 전체를 센 값`을 붙인다. `repo`가 싣는 꼴 밖이면 `레포 이름은 넘길 줄 파일에서 번호로 본다`를 그 자리에 둔다
  - 출력은 `hookSpecificOutput`의 `additionalContext`다. `hookEventName`은 입력의 값이고, `SessionStart` · `UserPromptSubmit`이 아니면 아무것도 하지 않는다(결과 `skip`, 상세 `event`)
- 훅 기록의 결과 낱말: 지휘 자리 아님 `noseat` · 한 번 묻고 끝나는 실행 `skip`(상세 `oneshot`) · 파일 없음 `nofile` · 새로 실을 것 없음 `clean` · 실음 `shown`(상세 `rows=2 bad=0 left=0` 꼴) · 못 읽음 · 못 씀 · 잠금 못 잡음 `error`(상세 종류 이름) · 파이썬 없음 `nopython`. 새 낱말을 만들지 않는다
- 가린 샘플(넘길 줄 한 줄): `{"v":1,"id":"h-0001","t":"2026-12-29T10:00:00+09:00","act":"규칙 보자","rule":"block-sample","kind":"훅","rule_ver":"<0-9a-f 64자>","repo":"sample-repo","state":"harm-heavy","basis":{"from":"2026-12-01","to":"2026-12-29","blocked":5,"ran":40,"again":2,"sessions":3,"help":1,"harm":4}}`
- 장면은 `scripts/hook-scenes.py`에 더한다. 기대 값과 준비 함수는 검증 세션이 넘기기 전에 커밋한다. 아래 목록이 그 장면이다
  - AC-10(프롬프트 입력 · 세션 시작 입력 하나씩) · AC-11 · AC-12 · AC-13 · AC-14 · AC-25 · AC-30 · AC-31 · AC-32 · AC-35 · AC-42
  - 상황별 동작: 파일 없음은 훅 기록에 줄 하나 · 받은 표시를 못 씀(폴더 쓰기 금지)은 출력 없음과 `error` · 넘길 줄 파일이 폴더이면 `error` · 같은 `id` 둘 · 지금 판을 못 읽으면 옛 표시를 같은 판으로 봄 · 잠금을 다른 프로세스가 쥔 동안은 싣지 않음 · 두 훅을 동시에 돌리면 싣는 쪽은 하나 · 21줄이면 20줄과 남은 줄 1, 다시 돌리면 1줄
  - 꼴: 칸마다 어긋난 줄 하나씩 · `rule_ver` 없는 줄은 실림 · 모르는 키가 든 줄은 실리고 그 키는 안 보임 · `훅/상세` 꼴의 `rule`은 실림 · 상태 열쇠나 시각 뒤에 지시 글이 붙은 줄은 안 실림 · `from`에 지시 글이 든 줄은 그 값만 `모름`이고 글은 안 보임 · 레포 이름이 빈칸이 든 글이면 줄은 실리고 이름은 안 보임 · 수가 객체면 그 수만 `모름` · 받은 표시 파일이 링크거나 못 읽으면 안 실리고 `error` · 깨진 표시 줄은 건너뜀 · 환경 변수가 빈 글자 · 상대 경로
  - 장면을 돌리는 세션의 `CLAUDE_CODE_ENTRYPOINT` · `PLAYBACK_DATA_DIR` · `XDG_STATE_HOME`이 새지 않게 장면마다 지운다
  - 「받은 표시를 쓴 뒤 훅이 죽었다」는 장면으로 두지 않는다. 표시를 쓴 뒤 싣기 전에 멈추는 자리를 만들려면 훅에 시험용 갈래를 넣어야 한다. 순서는 검증 세션이 코드로 읽는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `python3 scripts/hook-scenes.py` 종료 0이고 위 장면이 모두 출력에 통과로 나온다
- `python3 scripts/undo-check.py`가 시키는 대로 부분을 지운 사본이 장면을 실패시킨다. 손으로 지울 것: 지휘 자리 판정 · 한 번 묻고 끝나는 실행 판정 · 표시 먼저 · 잠금 · 줄바꿈 없는 끝 줄 · 판이 다른 표시

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/handoff-take/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- 셋째 PR의 일(훅 기록의 여덟째 · 아홉째 칸 · 게이트 줄 · `records.json` · 받은 사실을 쓴 기록)은 하지 않는다.
- 넘길 줄 파일을 쓰거나 고치지 않는다. 도구의 서버에 묻지 않는다. 파일을 지켜보지 않는다.
- 이 step만의 멈춤 조건: 넘길 줄의 꼴을 바꿔야 풀리는 일이 나오면 `blocked`로 알린다. 다른 레포와의 계약이다.
