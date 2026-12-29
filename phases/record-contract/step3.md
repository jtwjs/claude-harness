# Step 3: gate-lines

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「상황별 동작」의 게이트가 든 행 · 「수용 조건」의 AC-17 · AC-18
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-10 · 「상세 설계」의 게이트 줄
- plugins/claude-harness/records.json: 게이트 이름과 결과 낱말
- plugins/claude-harness/hooks/lib/hook_fail.py
- plugins/claude-harness/skills/sdd/scripts/gate.py · tests_pass.py · tests_unchanged.py (통째로)
- plugins/claude-harness/scripts/local_verify.py (통째로)

## 의도

- 채우는 수용 조건: AC-17 · AC-18 · AC-55. 도구가 게이트를 「기록 없음」이 아니라 숫자로 보인다

## 작업

- 스크립트 넷이 끝날 때마다 훅 기록에 한 줄을 남긴다. `hook_fail.log`를 부르고 출처는 `gate`다. 끝나는 길마다 부르지 말고, `main`을 감싸는 한 자리에서 부른다
- 결과

  | 게이트 | `pass` | `blocked` | `skip` | `error` |
  |---|---|---|---|---|
  | `gate` | 종료 0 | 종료 2이고 열린 결정 · 글이 다름 · 기준선이 하나라도 있음 | ADR · PRD가 둘 다 없음(상세 `nodocs`) | 인자 오류 · 견주다 오류만 있음 |
  | `tests-pass` | 종료 0. 명령을 부르지 않은 「이미 통과」면 상세 `cached` | 종료 1 | 없음 | 종료 2 |
  | `tests-unchanged` | 종료 0 | 종료 1 | 없음 | 종료 2 |
  | `local-verify` | 종료 0 | 검증 실패 · 커밋 안 된 변경 · 검증 중 머리나 트리가 바뀜 | PR CI가 있음(상세 `prci`) | 그 밖의 종료 1 |

- 예상 못 한 예외와 `Ctrl-C`로 끝나도 `error` 한 줄을 남기고, 예외는 전과 똑같이 밖으로 나간다
- 상세는 위 표의 낱말뿐이다. 경로 · 명령 · 파일 이름 · 까닭의 글을 적지 않는다(R-2)
- 세션 칸은 환경 변수 `CLAUDE_CODE_SESSION_ID`의 값이다. 없으면 빈다. 레포 칸은 게이트가 본 레포의 폴더 이름이다(훅 기록의 규칙과 같다). 시간 칸은 시작부터 끝까지다. 부른 번호 칸은 빈다
- 출력 · 오류 출력 · 종료 코드는 전과 같다(R-10). 기록을 못 써도 같다
- 식별자 훅 둘(`plugins/claude-harness/hooks/identifier-check.sh` · `identifier-pre-push.sh`)이 결과를 `error`로 적으면서 막는 길에서만 상세에 `blocked`를 적는다. `identifier-check`는 종료 2일 때, `identifier-pre-push`는 git이 push를 멈추는 때(0이 아닌 종료)다. 지나간 줄의 상세는 빈 채로 둔다. 결과 낱말 · 종료 코드 · 알림 글 · 거절 줄은 바꾸지 않는다. `records.json`의 `error` 뜻에도 「막은 줄이면 상세가 `blocked`다. 1.20.0 앞의 줄은 가를 수 없다」를 더한다. 이 일은 게이트와 따로 커밋한다
- 플러그인 폴더에 `__pycache__`를 남기지 않는다. 플러그인 밖의 파일을 불러오지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`에서 검증 세션이 더한 장면이 통과한다: 위 표의 칸마다 하나 · 기록 폴더를 못 쓸 때 출력과 종료 코드가 같음 · 세션 변수가 없을 때 세션 칸이 빔 · 줄에 레포 경로와 명령 글이 없음 · 식별자 훅이 검사를 못 해서 막은 줄과 지나간 줄의 상세
- 검증 세션이 고치기 전후의 네 스크립트를 같은 입력으로 돌려 출력 · 오류 출력 · 종료 코드를 글자로 견준다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다(`--records`도 같다).
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
