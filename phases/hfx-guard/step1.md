# Step 1: scene-runner

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hfx-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-19 · AC-20 · 「상황별 동작」에서 이 step의 줄
- docs/plans/hfx-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-9 · 「코드 지도」의 `scripts/hook-scenes.py`(새로) · `scripts/local-verify.sh` · 「상세 설계」의 「장면 · 사본 검사」
- docs/hook-authoring.md (훅을 만들거나 고치는 step이면 먼저 읽는다)
- .claude/rules/non-obvious-patterns.md
- scripts/syntax-check.sh (개발 쪽 스크립트의 머리 주석 · 종료 코드 꼴)
- scripts/local-verify.sh
- .github/workflows/kits.yml (백엔드 틀 둘을 견주는 선례)

## 의도

- 채우는 수용 조건: AC-19 · AC-20 — 뒤 step의 고침을 재는 검사가 먼저 있어야 한다

## 작업

- `scripts/hook-scenes.py`를 만든다. 인자 없이 돌리면 장면 표와 사본 짝을 모두 돌리고, 마지막 줄에 `장면 N개 · 사본 짝 M개 · 어긋남 K`를 찍는다. 어긋남이 0이면 종료 0, 아니면 어긋난 줄마다 한 줄씩 찍고 종료 1이다
- 장면 표는 파일 안의 파이썬 목록 `SCENES`다. 한 줄은 dict 하나다
  - `id`(짧은 이름) · `ac`(「AC-N」) · `setup`(준비 함수 이름) · `argv`(실행할 명령 목록) · `stdin`(넣을 글, 없으면 빈 글) · `cwd` · `env`(더할 환경 변수, 없으면 빈 dict)
  - `expect`: `rc`(종료 코드) · `err_has`(표준 오류에 있어야 할 글 목록) · `err_lacks`(없어야 할 글 목록) · `out_has` · `out_lacks`(표준 출력) · `log`(훅 기록 마지막 줄의 결과 칸, 안 보면 None). 적지 않은 키는 견주지 않는다
  - `argv` · `stdin` · `cwd` · `env` 값 안의 `{hooks}`(플러그인 hooks 폴더 절대 경로) · `{home}`(가짜 홈) · `{words}`(가짜 목록 파일)와 준비 함수가 돌려준 이름(`{repo}` 등)을 바꿔 넣는다
- 준비 함수는 임시 폴더 하나(`tempfile.TemporaryDirectory`) 아래에 가짜 홈 · 가짜 목록 파일(낱말 하나 `zzsecretword`) · 스크래치 레포를 만들고, 장면이 쓸 이름 dict를 돌려준다. 이 step에서는 둘만 만든다
  - `plain`: 원격 없는 레포. 지난 커밋 셋의 더한 줄에 가짜 홈 경로가 있다 → `repo`
  - `remote`: 맨몸 원격과 그 클론. main은 원격에 올라가 있고 그 트리의 `a.md`에 가짜 홈 경로 줄이 있다. 브랜치 `moved`(그 줄을 `b.md`로 옮긴 커밋) · `fresh`(원격에 없는 가짜 홈 경로 줄을 더한 커밋) · `pathword`(원격에 있는 줄과 같은 줄을 더했고 새 파일 이름에 목록 낱말이 있는 커밋)가 로컬에만 있다 → `repo` · `bare` · 브랜치마다 sha
- 격리: 훅을 실행할 때 환경은 `HOME`=가짜 홈 · `CLAUDE_HARNESS_HOOK_LOG`=임시 폴더 안 파일 · `GIT_CONFIG_GLOBAL`=`/dev/null` · `GIT_CONFIG_NOSYSTEM`=1로 두고, 부르는 쪽의 `GIT_ASKPASS` · `GIT_CONFIG_COUNT` · `GIT_CONFIG_KEY_*` · `GIT_CONFIG_VALUE_*` · `GIT_CONFIG_PARAMETERS` · `GIT_DIR` · `GIT_WORK_TREE`는 지운다. 이름 검사가 목록 파일을 찾는 환경 변수는 `plugins/claude-harness/hooks/identifier-check.sh` 머리에서 확인해 가짜 목록으로 돌린다
- 이 step의 장면은 표본 둘만 넣는다(지금 동작 그대로): `plain`에서 `git log --oneline | grep -c push`를 `--hook off`로 이름 검사 본체(`{hooks}/lib/identifier_check.py {words} --hook off`)에 넣으면 종료 2 · 표준 오류에 「정해진 꼴이 아니다」 / 위험 명령 훅에 `cat .env`를 넣으면 종료 2. 나머지 장면 줄은 검증 세션이 step마다 더한다
- 훅 입력 꼴(가린 샘플): `{"tool_name":"Bash","tool_input":{"command":"<명령>"},"cwd":"<폴더>","session_id":"s-0001"}`
- 사본 짝은 파일 안의 목록 `COPIES`다. 셋을 넣는다
  - 프론트 틀 둘: `kits/react-vite`와 `kits/fullstack/apps/web`(같은 뼈대라고 `kits/README.md`가 적은 둘)의 같은 이름 파일을 줄마다 견준다. 허용하는 차이는 kit 이름과 kit 경로가 든 줄뿐이다(견주기 전에 두 kit 이름을 같은 표시로 바꾼다). 지금 다른 파일은 넷이고 차이는 경로와 이름뿐이다. 그 밖의 차이가 나오면 고치지 말고 멈추고 알린다
  - kit 버전 인용: `kits/README.md`가 인용한 `kits-vX.Y.Z`가 `git tag -l 'kits-v*'`의 가장 높은 버전과 같다. 태그가 하나도 없으면(얕은 클론) 이 짝은 「건너뜀」으로 찍고 어긋남으로 세지 않는다
  - 머지 조건 글: 판정 정본 `plugins/claude-harness/hooks/lib/pr_merge_ok.py`가 내는 조건 이름들이 `.claude/rules/non-obvious-patterns.md`의 「머지 조건을 바꾸면」 줄이 든 글들(conductor SKILL · `conductor/references/decisions.md` · `conductor/references/seat.md` · 템플릿 `track-brief.md` · `block-dangerous-bash.sh` 주석)에 모두 있다. 조건 이름은 코드에서 읽고 글에 따로 적지 않는다. 이 글들은 읽기만 하고 고치지 않는다
- `--self-check` 인자를 둔다: 장면 표의 첫 줄 기대 종료 코드를 틀리게 바꾼 사본과, 프론트 틀 한쪽 파일에 허용 밖 한 줄을 더한 사본으로 각각 돌려, 둘 다 어긋남을 잡는지 본다. 둘 다 잡으면 종료 0, 하나라도 못 잡으면 종료 1이다(AC-19의 뒤 둘)
- `scripts/local-verify.sh`: `exec python3 plugins/claude-harness/scripts/local_verify.py` 줄 바로 앞에 장면 · 사본 검사를 부르는 줄 하나를 더한다. 그 검사가 종료 0이 아니면 그 자리에서 종료 1로 끝난다(`set -e`가 이미 켜져 있다). 머리 주석에 한 줄을 더한다. 다른 줄은 고치지 않는다
- 플러그인 파일은 이 step에서 고치지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다. 이 레포의 `verify.test`는 문법 검사뿐이고 `typecheck` · `build`는 없다
- `python3 scripts/hook-scenes.py` 종료 0 · 마지막 줄에 장면 수와 사본 짝 수
- `python3 scripts/hook-scenes.py --self-check` 종료 0
- `tdd: false` — 이 레포는 훅 · 규칙 재설계 전까지 새 테스트를 쓰지 않는다(하네스 레포 ADR-072). 동작은 장면 · 사본 검사가 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. `python3 scripts/hook-scenes.py`는 자기 결과를 보려고 돌려도 된다(판정은 검증 세션이 한다).
2. 아키텍처 체크리스트 대조 — `docs/plans/hfx-2026-12-22/ARCHITECTURE.md`의 「경계 · 의존 방향」 · 「불변 규칙」, `.claude/rules/`의 판정.
3. 결과는 검증 세션이 `phases/hfx-guard/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 장면 표(`scripts/hook-scenes.py`의 `SCENES`)의 기대 값과 준비 함수는 검증 세션이 쓴다. 구현 세션은 고치지 않는다. 틀렸다고 보면 이유를 메시지로 남기고 멈춘다(step 1의 실행기 · 사본 짝 · 표본 장면 둘 · 준비 함수 둘은 구현 세션이 쓴다).
- 고치지 않는 파일: `plugins/claude-harness/hooks/lib/rule_log.py` · `hooks/lib/hook-log.sh` · `hooks/lib/ledger.py` · `hooks/hypothesis-gate.sh` · `scripts/hook-usage.sh` · `plugins/claude-harness/skills/conductor/**` · `skills/sdd/references/**` · `dotfiles/**`. 고쳐야 하면 멈추고 알린다.
- 공개 레포다. 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록 내용을 쓰지 않는다.
- 통째 담기(`git add -A` · `git add .` · `git commit -a`)를 쓰지 않는다. 자기 파일만 경로로 담는다.
- 훅이나 권한에 거절당하면 다른 명령으로 돌려 하지 않고 검증 세션에 알린다.
