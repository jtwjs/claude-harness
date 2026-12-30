# Step 9: review-fixes-2

`tdd: false`(사유: 하네스 레포 ADR-072).

## 읽어야 할 파일

- plugins/claude-harness/hooks/lib/work_log.py · plugins/claude-harness/scripts/session_open.py의 `_can_follow`와 `_with_track` · plugins/claude-harness/records.json의 `work-log`

## 의도

- 2회차 코드 리뷰와 검증 리뷰의 제안 가운데 동작을 바꾸지 않는 것만 고친다. 글과 주석만 바뀐다

## 작업

- `work_log.py` 머리
  - 보안 지적 체크-2-1. 내용은 레포 밖의 원문 파일에서 읽는다
  - 「쓰기」 줄의 「쓰다 끊긴 줄은 고치지 않고 읽는 쪽이 건너뛴다」 뒤에 「끊긴 줄에는 줄바꿈이 없어 바로 다음 줄 하나도 같이 못 읽는다」를 더한다
- `records.json`의 `work-log` `means`: 「JSON으로 안 읽히는 줄은 읽는 쪽이 건너뛴다」 뒤에 「끊긴 줄 바로 다음의 한 줄도 같이 안 읽힐 수 있다」를 더한다. 판 번호는 이 PR이 이미 올렸으니 그대로 둔다
- `session_open.py`
  - 알리는 글: 「설정의 틀이 & 나 ; 로 끝나거나 끝에 주석이 있어서」를 「설정의 틀 뒤에 글을 이을 수 없어서(끝의 & · ; · 주석이나, bash가 문법을 못 읽은 때)」로
  - `&`나 `;`를 따로 보는 줄의 주석: bash가 스스로 거절하지만 zsh와 뜻이 갈리는 끝이라 먼저 본다고 고친다. 코드는 그대로다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 장면: `wlg-` · `wls-` · `opn-`과 전체 장면이 통과한다
- 코드의 동작이 바뀌는 줄은 알리는 글 하나뿐이다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py` · `phases/` · `docs/plans/`는 검증 세션이 쓴다.
- 이 레포는 공개다. 커밋 메시지에 보안 지적의 내용을 쓰지 않는다.
