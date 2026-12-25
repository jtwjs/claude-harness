# Step 7: doc-gaps

## 읽어야 할 파일

- plugins/claude-harness/skills/conductor/references/ledger.md · misses.md: 통째로
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: `cmd_close` · `print_carried` · `at_time` · `cmd_find`

## 의도

- 채우는 수용 조건: AC-8. 새 맥락 에이전트가 글을 따라 하다가 이 PR이 바꾼 줄에서 추측한 곳 넷을 메운다

## 작업

`ledger.md`

1. 표의 「옛 판정을 근거로 쓰거나 고치려 한다」 줄 바로 위에 한 줄을 넣는다: `| 명령에 넣을 번호를 모른다 | `find <낱말>`. 글 · 제목 · 트랙 이름에서 찾는다 |`
2. 표의 「부탁 · 약속을 다른 줄에 합친다」 칸 끝에 덧붙인다: `. 「날짜 …는 #N에 없음」이 나오면 그 날짜에 아직 볼 것이 있는지 본다. 있으면 `add 약속 --date`로 그 날짜의 줄을 새로 적는다`
3. 「줄을 닫을 때 「딸린 줄」이 나오면 …」 목록 줄을 바꾼다. 새 글: `- 줄을 글이나 `--dropped`로 닫거나 `done`으로 끝낼 때 「딸린 줄」이 나오면 하나씩 본다. 안 끝난 것은 `add`로 다시 적는다. 글 · 제목 · 트랙은 `find <번호>`에 보인 것을 쓰고, 처음 적은 날은 `--at <날짜>`로 살린다. 안 적으면 부탁받은 일이 표시 없이 사라진다. `--into`로 옮길 때 나오는 「같이 옮겨 감」은 알림일 뿐이라 다시 적지 않는다`

`misses.md`

4. 「옛 꼴에서 옮기기」 8번 끝에 덧붙인다: ` 「고칠 것이 빈 것」이 나오면 열 표의 「고칠 것」 줄대로 채우고 다시 부른다.`

- 적기 전에 코드가 글대로 도는지 본다. `--at`이 날짜만 받는지, `find`가 보이는 것이 다시 적기에 모자라지 않은지. 다르면 글을 코드에 맞추고 끝 메시지에 적는다
- 문장은 뜻을 지키며 줄여도 된다. 코드는 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과

## 금지사항

- 위 네 곳 밖의 글을 고치지 않는다. 시험이 짚은 전부터 있던 빈칸은 PR에 다음 후보로 적는다
- hook 우회(`--no-verify`) · `scripts/hook-scenes.py` · `phases/` · `docs/plans/` 수정 금지
- `~/.claude` 아래와 실제 지휘 자리의 장부를 읽지 않는다
- 이 레포는 공개돼 있다. 사람 이름 · 실제 경로 · 실제 장부의 글을 쓰지 않는다
