# Step 5: check-real

## 읽어야 할 파일

- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「PR 3」

## 의도

- 새 글과 새 린트가 kit 밖의 레포에서도 도는지, 새 글에서 옛 뜻이 빠지지 않았는지 본다.
- `tdd: false`의 까닭: 이 레포는 step을 모두 `tdd: false`로 돈다(ADR-072). 재기만 한다.

## 작업

1. 승인받은 새 글과 커밋한 글을 글자로 견준다.
2. 임시 레포에 린트 틀을 깔고 실제 ESLint로 본다: 옛 꼴의 E2E 스펙(`test.describe` · 이름에 상황)이 막히는지, 새 꼴이 통과하는지, 옛 `e2eFolders` 설정이 어떤 오류를 내는지, `--suppress-rule`로 옛 위반이 묶이는지.
   - 린트 네 벌을 저마다, 일부러 어긴 스펙 하나와 맞게 쓴 스펙 하나로 돌린다. `test`나 `test.describe`를 `@playwright/test`에서 바로 가져온 스펙이 걸리는지도 본다. 안 걸리면 「못 잡는 것」으로 적는다
   - 이미 E2E를 쓴 레포가 업그레이드할 때 무엇이 빨개지고 어떻게 옮기는지가 `harness-init`에 있는지 본다. 없으면 글자를 지휘에 보낸다
3. 세 kit의 E2E를 실제 브라우저(헤드리스 chromium)로 돌린다. 포트가 같은 두 웹 kit은 차례로 돌린다. 고치기 전과 테스트 수를 견주고, 이름은 옮긴 짝을 하나씩 본다. HTML 보고서의 층이 보이는지는 줄 보고서 출력으로 본다.
4. `design-reviewer`를 「맞대기」로, `rule-auditor`를 바뀐 규칙 글에, `test-reader`를 `harness-init`에 부른다. 리뷰 앞에 돌리고, 고칠 글자는 한 번에 모아 지휘에 보낸다.
5. 브랜치를 push한 뒤 `bash scripts/local-verify.sh`.

## Acceptance Criteria

- 1~4의 명령과 결과가 `summary`에 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다. 구현 세션은 테스트(`pnpm test` · `pnpm test:e2e` · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 서식 검사는 돌려도 된다. kit은 Node 24로 돌린다: `PATH="$HOME/.nvm/versions/node/v24.22.3/bin:$PATH"`
2. 결과는 검증 세션이 `phases/stale-rules-e2e/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 검증 세션에 알린다.
- 구현 세션은 테스트 파일(`*.test.*` · `*.spec.*`)을 고치지 않는다.
- `docs/plans/`와 `phases/`의 글은 고치지 않는다. 옛 글자를 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
