# Step 4: version-and-check

검증 세션이 돈다. 구현 세션에 넘기지 않는다.

## 의도

- 채우는 수용 조건: AC-8. 앞 세 step의 조건도 합친 글에서 한 번 더 본다.
- tdd가 false인 이유: ADR-072.

## 작업

1. 버전을 0.91.0으로 올린다: `plugins/claude-harness/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`의 플러그인 줄.
2. step 1~3의 AC 명령을 모두 다시 돌려 출력을 `summary`에 적는다.
3. 「회고」와 「복사」를 레포 전체에서 찾아, 새 흐름과 어긋난 글이 남았는지 본다. 소유 경로 밖이면 지휘에 알린다.
4. 이 묶음의 PR 본문을 새 틀로 쓴다. 머지 가드의 Risk Score 정규식에 걸리는지 본다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 두 버전 값이 같다
- PR 본문에 새 절 셋과 「누가」 열, 회고의 다섯 칸이 있다
