# §7 세션 끝

`conductor` 세션을 끝낼 때 이 순서로 보고 · 정리한다. `§N` · 「절 이름」은 `${CLAUDE_PLUGIN_ROOT}/skills/conductor/SKILL.md` 「상황 → 절」 표에서 파일을 찾는다.

## 7. 세션 끝

1. 열린 `decision` 중 하위 `follow-up`이 남은 것 — 번호 · 남은 후속 수 · 담당 트랙
2. 닫힌 `decision` 중 코멘트에 ADR 번호도 PR 링크도 없는 것(아래 명령) — **0이어야 한다**. 있으면 그 결정을 담은 PR 링크를 남긴다. ADR 파일 링크는 설계 세트를 지우면 끊긴다
3. `blocked` 목록과 무엇을 기다리는지
4. 「지울 worktree」(§4 현황 표 아래) — PR 병합을 확인하고 `git -C <레포> worktree remove`. 지우기 전에 안 올린 변경 수를 본다
5. 지휘가 연 창구 세션(§5 「트랙 세션 열기」) — PR이 병합되면 먼저 그 트랙의 `<레포>-<트랙>-impl`로 시작하는 이름(`-impl2` 포함)이 세션 목록(`ListAgents`)에 남았는지 본다. 남은 것은 모두 닫는다(검증이 죽은 경우의 안전망). 남은 phase worktree(`<트랙 브랜치>-<phase>` 브랜치)도 4번 worktree 정리 대상이다. 그다음 창구 세션을 닫고 4번 worktree 정리. 닫는 방법은 지휘 자리 문서가 정한다. 지휘 자리 문서에 없으면 사용자에게 그 칸을 닫아 달라고 한다. `worktree remove`가 잠금으로 거절되면 잠금을 쥔 pid가 끝났는지 `ps -p <pid>`로 보고 끝났을 때만 `git -C <레포> worktree unlock <경로>`
6. `쓴 원칙: <INDEX 이름|없음> · 바뀐 결정: <원칙을 읽고 달라진 판단 한 줄|없음>` 한 줄

```bash
gh issue list -R <owner>/<repo> --label decision --state closed --json number,comments \
  -q '.[] | select([.comments[].body | test("ADR-[0-9]{3}|/pull/[0-9]+|PR #[0-9]+")] | any | not) | .number'
```
