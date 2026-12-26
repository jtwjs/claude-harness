# Step 5: shared-reread

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면과 지난 명령 견주기로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「해석 모듈」
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다
- plugins/claude-harness/hooks/lib/transcript_reads.py · plugins/claude-harness/hooks/lib/stage_reread.py의 `unread` · plugins/claude-harness/hooks/lib/worktree_read_first.py의 `unread`

## 의도

- 채우는 수용 조건: AC-12 — 글을 읽었는지 보는 훅 둘이 기다렸다 다시 읽는 틀을 따로 갖고 있다

## 작업

- `transcript_reads.py`에 `reread(path, look)`을 더한다. `look(path)`은 `(끝났나, 값)`을 낸다
  - 경로가 글자가 아니거나 비었으면 None이다
  - 처음 한 번 보고, `RETRIES`번까지 `WAIT`만큼 기다렸다 다시 본다. 파일 크기가 그대로면 다시 읽지 않는다
  - 끝났으면 바로 그 값을, 끝까지 안 끝났으면 마지막 값을 돌려준다. `OSError`면 None이다
- 두 훅의 `unread`가 이것을 쓴다. 다른 점은 `look`에 남긴다: 압축 뒤 다시 읽기는 압축이 있었는지와 지금 단계를 볼 때마다 다시 보고, 빠진 글이 하나라도 있으면 막는다. 워크트리 규칙은 글 하나를 읽었는지만 본다
- 막는 조건 · 알림 글자 · 기록의 훅 이름 · 기다리는 횟수와 시간은 그대로다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- `git grep -n "time.sleep" -- plugins/claude-harness/hooks/lib`에 `stage_reread.py`와 `worktree_read_first.py`가 없다
- 두 훅의 장면이 고치지 않고 모두 통과한다(검증 세션)

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트 · 지난 명령 견주기를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-shell-parse/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름을 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 정규식과 막는 범위는 이 step이 적은 것 말고 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
