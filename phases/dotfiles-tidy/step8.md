# Step 8: fix-review-round1

`tdd: false` 사유: ADR-072. 새 세션 코드 리뷰 1회차의 경고 둘을 고친다. 둘 다 검증 세션이 임시 홈에서 재현했다.

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md · .claude/rules/dotfiles-non-obvious-patterns.md
- dotfiles/sync.sh의 `same_skill`과 import의 `agents/skills` 반복문
- dotfiles/README.md 「원칙·안전장치」

## 의도

- 스킬 폴더 전체를 링크로 둔 컴퓨터에서도 스킬이 깨지지 않고, 옛 context7 값이 남은 컴퓨터가 멈췄을 때 할 일이 글에 있다.

## 작업

1. `dotfiles/sync.sh` import의 `agents/skills` 반복문에서 `relink`를 정하는 바깥 `if`에 조건 하나를 더한다: `[ ! "$C/skills/$n" -ef "$A/skills/$n" ]`. 두 자리가 같은 폴더면(예: `~/.claude/skills` 전체가 `~/.agents/skills`로 가는 링크) 옮기지도 알리지도 않는다. 줄 끝 주석에 까닭을 짧게 더한다.
   - 까닭: `same_skill`은 같은 폴더를 거절하지만, `||` 뒤에서 레포 사본과 다시 견줘 통과한다. 그러면 원본이 백업으로 옮겨지고 그 자리에 자기를 가리키는 링크가 남는다.
2. `dotfiles/README.md` 「원칙·안전장치」의 「훅·권한·플러그인·상태줄·MCP가 바뀌면」 줄 바로 아래에 한 줄을 더한다. 담을 것:
   - 받기는 이미 있는 MCP 서버의 값을 바꾸지 않고 알리기만 한다.
   - 그래서 레포의 값이 바뀌면 그 변경을 받은 뒤 컴퓨터마다 한 번 손으로 바꾼다. 안 바꾸면 다음 받기가 멈춘다. 그때 멈춤 안내대로 commit하면 레포가 옛 값으로 되돌아간다.
   - context7의 명령: `claude mcp remove --scope user context7` 다음에 `claude mcp add-json --scope user context7 '{"type":"http","url":"https://mcp.context7.com/mcp"}'`
3. 다른 줄은 고치지 않는다. 받기가 MCP 값을 자동으로 바꾸게 하지 않는다(손으로 둔 설정을 덮는 새 동작이라 이번 범위 밖).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `~/.claude/skills` 전체가 링크인 임시 홈에서 반복문을 돌리면 스킬 파일이 읽히고 백업으로 옮긴 것이 0개
- 전에 통과한 임시 홈 여섯 장면이 그대로 통과

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. 임시 홈 장면 · `dotfiles/tests/` · 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/**`) 수정 금지.
- `dotfiles/sync.sh`를 실제 홈에서 돌리지 않는다. `~/.claude` · `~/.agents` · `~/.claude.json`을 고치지 않는다.
- 새 테스트를 쓰지 않는다(ADR-072). 버전 파일 셋은 고치지 않는다.
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 지휘 자리의 내용을 쓰지 않는다.
