# Step 5: scripts-write-stage

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · AC-12 · AC-16 · AC-22 · AC-23
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「상황별 동작」에서 「흐름의 스크립트」와 「테스트 판정」이 든 줄
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-6
- plugins/claude-harness/hooks/lib/stage_file.py: `by_script`
- plugins/claude-harness/skills/sdd/scripts/의 judge_call.py · review_call.py · observe_call.py · tests_pass.py · tests_unchanged.py

## 의도

- 채우는 수용 조건: AC-6 · AC-16 · AC-22 · AC-23 · AC-12의 스크립트 쪽. 에이전트가 명령을 잊어도 꼭 도는 스크립트가 단계를 적는다

## 작업

- 스크립트마다 레포의 맨 위 폴더를 구한 바로 뒤에 `stage_file.by_script`를 한 번 부른다. 자기 일이 뒤에서 멈춰도 단계는 적힌다

  | 스크립트 | 적는 단계 |
  |---|---|
  | `judge_call.py 계획` | 계획 |
  | `judge_call.py 구현`(`--only`도 같다) | 리뷰 |
  | `review_call.py`(`--kinds`도 같다) | 리뷰 |
  | `observe_call.py` | 회고 |
  | `tests_pass.py` · `tests_unchanged.py` | 구현 |

- `gate.py` · `local_verify.py`에는 넣지 않는다. 여러 단계에서 돌아 단계를 말해 주지 않는다
- 스크립트의 표준 출력 · 표준 오류 · 종료 코드는 글자까지 전과 같다. `judge_call.py`와 `review_call.py`의 출력은 에이전트에게 그대로 넘어간다
- `hooks/lib`를 불러오는 법은 스크립트마다 이미 쓰는 꼴을 따른다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면: 스크립트마다 여섯 단계에서 한 번씩 돌린 뒤의 단계 파일이 R-4와 같음 · 「리뷰 · conflict」에서 `review_call.py`를 다시 돌려도 표시가 남음 · 단계 파일이 없음 · 틀림 · 깨짐 · 쓸 수 없음의 네 꼴에서 출력과 종료 코드가 단계가 맞을 때와 같음 · 스크립트 뒤에 돈 훅의 줄이 그 단계임

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/stage-columns/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 단계를 못 적거나 못 읽거나 틀려도 훅 · 스크립트 · 게이트의 판정과 종료 코드를 바꾸지 않는다(R-1). 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-2). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
