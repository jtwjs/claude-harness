# Step 8: review-fixes-1

`tdd: false`(사유: 하네스 레포 ADR-072. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/scripts/session_open.py · plugins/claude-harness/hooks/lib/work_log.py
- plugins/claude-harness/skills/conductor/references/dispatch.md: 「트랙 세션 열기」
- plugins/claude-harness/skills/sdd/references/flow.md: 표의 트랙 파일 줄과 작업 기록 줄

## 의도

- 첫 리뷰의 지적과 글 시험에서 나온 흐름 표의 틀린 곳을 고친다. 채우는 수용 조건: AC-41 · AC-47 · AC-56

## 작업

- `session_open.py`의 `_with_track`: 틀을 채운 명령의 뒤에 글을 이으면 줄 전체가 문법 오류가 되는 틀(끝의 주석 등)도, `&`나 `;`로 끝나는 틀과 같이 다룬다. 이름 적기와 여는 명령만 잇고 표준 오류에 한 줄로 알린다
  - 셸 글을 풀어 읽어 `#`을 찾지 않는다. 이어 붙일 꼴(`{ <명령>; } && …`)을 `bash -n -c`로 돌려 문법만 본다. 명령은 실행되지 않는다. bash를 못 부르거나 끝나지 않으면(시간 제한을 둔다) 이어 붙이지 않는 쪽으로 간다. 세션이 열리는 것이 먼저다
  - `&`나 `;`로 끝나는지 보는 지금의 검사는 그대로 둔다. zsh에서는 `{ …&; }`가 문법 오류가 아니다
  - 알리는 글과 파일 머리의 그 줄을 주석까지 맞게 고친다
- `work_log.py`: 보안 지적 0a1669b-2. 내용은 레포 밖의 원문 파일에서 읽는다
- `dispatch.md`
  - 한 줄 이름(`--title`): 「비밀값 · 사람 이름 · 회사 이름 · 작은따옴표는 쓰지 않는다」를 「비밀값 · 사람 이름 · 회사 이름 · 대화 글 · 명령 원문 · 작은따옴표는 쓰지 않는다」로
  - 3번: 「명령 틀이 `&`나 `;`로 끝나면」을 「명령 틀이 `&`나 `;`로 끝나거나 끝에 주석이 있으면」으로
- `flow.md`
  - 트랙 파일 줄의 읽는 쪽: 「작업 기록을 쓰는 `work_log.py`」를 「작업 기록에 넘기는 `stage_file.py`와 `work_log.py`」로
  - 작업 기록 줄의 쓰는 쪽: 「단계 파일을 쓰는 것 모두(`stage_file.write`) · 트랙 세션을 여는 쪽」을 「단계가 바뀌거나 할 일 · 이유를 받은 `stage_file.write` · 트랙 세션을 여는 쪽이 부르는 한 줄. 줄은 `work_log.py`가 만든다」로

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 장면: `opn-comments` · `wlg-keys`가 통과하고, `opn-tails` · `opn-not-comment` · `wlg-plain`과 나머지 장면이 그대로 통과한다
- 글 두 장에서 위에 적은 줄만 바뀐다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/work-track/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py` · `phases/` · `docs/plans/`는 검증 세션이 쓴다.
- `~/.claude` 아래와 `~/.config/claude-harness`를 읽거나 쓰지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다. 커밋 메시지에 보안 지적의 내용을 쓰지 않는다.
