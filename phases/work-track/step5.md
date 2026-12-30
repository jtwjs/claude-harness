# Step 5: session-open-track

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-37 ~ AC-43 · AC-49 ~ AC-51 · AC-56 · AC-59
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-9 · R-11 · R-12 · 「요청 하나 따라가기」의 새 트랙 · 「상세 설계」의 「여는 한 줄」 · 「트랙 파일」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-138의 「트랙 이름의 자리와 때」 · 「트랙의 한 줄 이름」
- plugins/claude-harness/scripts/session_open.py
- plugins/claude-harness/hooks/lib/track_file.py · plugins/claude-harness/hooks/lib/work_log.py(앞 step에서 만든 것)
- plugins/claude-harness/skills/conductor/references/seat.md: 「세션 종류」의 표(조사 · 1회용 세션의 이름)

## 의도

- 채우는 수용 조건: AC-37 ~ AC-43 · AC-49 ~ AC-51 · AC-56 · AC-59

## 작업

- `plugins/claude-harness/scripts/session_open.py`의 `render`가 선택 인자 `--title <글>`을 받는다. `USAGE`와 머리 주석도 고친다. 종료 코드의 뜻과 `show` · `set`은 그대로다
- 지시문이 `없음`이거나 조사 · 1회용 세션이면 지금과 글자까지 같은 줄을 낸다. 그때 `--title`이 있으면 「트랙」 줄을 안 남긴다고 표준 오류에 한 줄을 낸다
  - 조사 · 1회용: 세션 이름에서 레포 이름(본 클론의 폴더 이름이나 원격 레포 이름)과 `-`를 뗀 글이 `scout-`나 `tmp-`로 시작한다. 레포 이름이 둘 다 안 맞으면 이름에 `-scout-`나 `-tmp-`가 있는지로 본다. 도는 트랙의 이름을 잘못 지우지 않는 쪽으로 틀린다
- 그 밖에는 한 줄에 이 차례를 잇는다: 앞 이름을 셸 변수에 받으며 새 이름을 적는다 → 설정의 틀을 채운 글(지금 내는 줄 그대로) → 종료 코드를 받아 둔다 → 실패면 앞 이름으로 되돌리고, 성공했고 이름도 적었고 `--title`이 있으면 「트랙」 줄을 붙인다 → 받아 둔 종료 코드로 끝난다
  - 셸에 드러나는 글을 짧게 하려고 `plugins/claude-harness/hooks/lib/track_file.py`에 명령줄을 더한다: `open <폴더> <레포>-<트랙>`은 앞 이름을 표준 출력에 내고 새 이름을 적는다. 적었으면 종료 0이다. 못 적었으면 앞 이름을 지우고, 표준 오류에 까닭 한 줄을 내고 종료 1이다. `back <폴더> <앞 이름>`은 되돌린다. 빈 글이면 지운다. 못 되돌리면 표준 오류에 한 줄이다. 앞 이름이 없거나 꼴이 다르면 `open`은 빈 줄을 낸다
  - 새 이름을 못 적은 채 여는 명령이 실패해도 앞 이름으로 되돌린다
  - 「트랙」 줄은 `plugins/claude-harness/hooks/lib/work_log.py`의 명령줄 `track <폴더> <한 줄 이름>`으로 붙인다. 이름을 못 적어 안 붙이는 때와 기록에 못 쓴 때는 표준 오류에 한 줄이고, 그 줄에 한 줄 이름을 싣지 않는다
  - 앞뒤에 붙인 것이 실패해도 여는 명령은 돌고, 끝의 종료 코드는 여는 명령의 것이다. `set -e`가 켜진 셸에서도 같다
  - 폴더 · 이름 · 한 줄 이름은 `shlex.quote`로 감싼다. bash 3.2와 zsh에서 같은 뜻인 글자만 쓴다. 변수 이름은 `__cho_`로 시작한다
- 틀의 끝이 `&`나 `;`면(뒤의 빈칸은 뺀다) 이름 적기와 여는 명령만 잇고, 되돌리기와 「트랙」 줄을 못 붙인다고 표준 오류에 한 줄을 낸다. `&&`로 끝나는 틀은 지금도 못 쓰는 틀이라 따로 다루지 않는다
- `render`는 여전히 아무것도 쓰지 않는다. 이름은 그 줄을 부를 때만 바뀐다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 장면: 지어낸 틀(성공 · 종료 7로 실패 · 도는 동안 훅을 부르는 것 · `&`로 끝남 · `;`로 끝남)로 낸 줄을 bash와 zsh에서 불러 AC-37 ~ 43 · 49 ~ 51 · 56의 Then을 본다. 실제 여는 도구는 부르지 않는다
- 검증 세션의 장면: 이름을 적을 수도 지울 수도 없는 폴더에서도 지어낸 틀이 불리고 종료 코드가 같다 · 한 줄 이름에 작은따옴표 · `$(…)` · 백틱이 있어도 풀리지 않는다
- 지금 있는 `session_open` 장면이 그대로 통과한다. 지시문이 있는 줄의 글자를 통째로 견주던 장면은 검증 세션이 먼저 고친다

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
