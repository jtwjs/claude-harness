# Step 2: state

## 읽어야 할 파일

- docs/plans/ldg-2026-12-20/PLAN.md: 2절 · 3절
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py (step 1)
- dotfiles/herdr/seat/seat.py: `# ---- Inbox 자료 읽기` 절 둘, `_utc_epoch` · `_file_sig` · `_read_lines` · `note_mark` (읽기만. 이 PR에서 고치지 않는다)

## 의도

- 완료 조건 2 · 5 · 6

## 작업

1. `plugins/claude-harness/skills/conductor/scripts/inbox_read.py`: seat.py의 Inbox 읽기(`inbox_question_state` · `_inbox_rows` · `inbox_steps` · `inbox_project` · `_load_steps` · `inbox_load`와 그것이 쓰는 작은 함수)를 이름과 반환 꼴 그대로 옮긴다. 다음 PR에서 seat.py가 이것을 불러 쓰고 자기 것을 지운다. 더하는 것은 둘이다
   - 프로젝트마다 `bad`(그 폴더의 못 읽은 줄 수)
   - 통째로 못 읽은 폴더 이름 목록 `failed`
   - Inbox 폴더는 `CLAUDE_CONDUCTOR_INBOX`(시험용) 또는 `~/.plannotator/inbox`
2. `track_ledger.py state [--json]`. 어디서 불러도 된다. 계산(`build_state`)과 글(`render_state`)을 나눈다. 규칙은 계산에만 둔다
   - 내 차례: 지휘 자리와 대상 레포(`conductor.repos()`)를 root로 둔 프로젝트의, 보관 안 한 스레드의 열린 질문(open · picked). 스레드마다 이름과 개수
   - 막힌 것: 안 닫은 막힘. 날짜 지남: 안 닫은 약속 중 날짜 ≤ 오늘(오늘이면 「오늘」). 다음 약속: 날짜가 뒤인 것 + 「날짜 없는 것 n개」. 남은 부탁: 안 닫은 부탁
   - 도는 트랙: 안 닫은 트랙마다 PR과 할 일 status
     - PR: 트랙의 `링크` 레포마다 한 번 `gh pr list -R <레포> --state all --limit 100 --json number,state,headRefName,createdAt,mergedAt,url`. 레포끼리 동시에, 5초 제한. gh는 `CLAUDE_CONDUCTOR_GH`로 바꿔 끼운다(`conductor-context.sh`와 같음). 실패면 모름
     - 고르는 법: 브랜치의 마지막 `/` 뒤가 트랙 이름과 같거나 「트랙 이름-」으로 시작하고, `createdAt`이 트랙 줄 시각 뒤인 것. 100개를 다 받았는데 가장 오래된 것도 트랙 시각 뒤면 빠진 것이 있을 수 있어 모름
     - 할 일: 노트 머리의 `status` 값. 못 읽거나 네 값(`🧊 cold` · `🔥 fire` · `💤 pause` · `✅ done`) 밖이면 모름
   - 놓친 것: `<지휘 폴더>/misses.md` 「## 원장」 표에서 상태 칸이 `열림` · `다시 열림`으로 시작하는 줄 수. 표를 못 찾으면 모름
   - 볼트에 덜 적음: step 3이 채운다. 이 step에서는 자리만 둔다
   - 못 읽은 줄: 장부의 행 번호, Inbox의 개수. 0이면 줄을 안 낸다
   - 주인 하나가 실패해도 나머지 칸은 나온다. 모름과 없음은 늘 다른 글이다
3. 글의 꼴은 PLAN 3절. 칸마다 5개까지, 나머지는 「외 n개」. 항목 글은 60자에서 자른다. 막힘 · 부탁 · 약속에는 닫을 때 쓸 `#번호`를 붙인다. 제어 문자와 줄바꿈은 빈칸으로 바꾼다
4. `--json`: 칸마다 `{"ok": bool, "why": str|null, "items": [...]}`. 글이 쓰는 값이 모두 들어간다
5. 장부가 없으면 `[지휘 장부] 아직 없음` 한 줄, 종료 0. 있는데 못 읽으면 `[지휘 장부] 못 읽음: <이유>`, 종료 1

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 구현 세션이 임시 자료로 돌려 출력을 남긴다: 모두 있는 경우 · Inbox 폴더 없음 · gh 실패 · 깨진 장부 줄 · 지난 약속과 오늘 약속 · 날짜 없는 약속 · 같은 이름의 옛 PR(트랙 시각 앞)이 안 나옴
- 실제 Inbox를 읽기만 해서 `inbox_read.inbox_load`와 seat.py `inbox_load`의 결과가 같은 것을 비교한 출력(내용은 내지 않고 같음/다름과 개수만)
- `tdd: false` 사유: ADR-072

## 검증 절차

검증 세션이 임시 자료로 다시 돌리고 걸린 시간을 잰다.

## 금지사항

- step 1의 금지사항과 같다. seat.py는 이 step에서 고치지 않는다.
