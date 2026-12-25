# Step 6: review-fixes

## 읽어야 할 파일

- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: `describe_rows` · `cmd_find` · `find_row`
- plugins/claude-harness/skills/conductor/references/ledger.md: 「언제 무엇을 부르나」 표
- plugins/claude-harness/skills/conductor/references/session-end.md: 「작업의 끝」 2번(0.147.0에서 바뀜)

## 의도

- 채우는 수용 조건: PRD 위험 R-6(손으로 고친 장부에서도 `find`가 멈추지 않는다)
- 첫 리뷰의 지적과, main의 새 글과 맞추는 일을 한 번에 고친다. step 5(버전)보다 먼저 한다

## 작업

1. `track_ledger.py`의 `describe_rows`: 번호가 겹쳐 「지금 판정」으로 잡힌 줄에 「글」이 없으면 `KeyError`로 죽는다. 글이 없으면 글 자리에 `(글 없음)`을 낸다. 같은 함수에서 「글」 칸을 바로 꺼내는 다른 자리도 같은 까닭으로 죽을 수 있는지 보고, 죽을 수 있는 자리만 고친다
2. `ledger.md` 표의 「부탁 · 약속을 다른 줄에 합친다」 칸 끝에 덧붙인다: `. 대기함의 대기 줄로 보낸 약속도 장부의 다른 줄로 옮긴 것이 아니니 `close <번호> "대기 줄 <키>"`로 닫는다`. `session-end.md` 「작업의 끝」 2번과 같은 말이다

- 그 밖의 동작은 바꾸지 않는다
- `tdd: false` 사유: 이 레포는 테스트 파일을 두지 않는다(ADR-072). 검증 세션이 장면을 먼저 커밋했다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 `ldg-find-twin`을 포함해 `ldg-` 장면이 모두 어긋남 0(검증 세션이 돌린다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` · `phases/` · `docs/plans/` 수정 금지
- `~/.claude` 아래와 실제 지휘 자리의 장부를 읽지 않는다. 손으로 부를 때는 임시 폴더에 지어낸 장부를 만든다
- 이 레포는 공개돼 있다. 사람 이름 · 실제 경로 · 실제 장부의 글을 쓰지 않는다
