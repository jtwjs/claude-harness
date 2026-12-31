# Step 4: check-text

## 읽어야 할 파일

- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「PR 2」

## 의도

- 새 글에서 옛 뜻이 빠지지 않았는지, 글대로 따라 할 수 있는지 본다.
- `tdd: false`의 까닭: 재기만 한다.

## 작업

1. 승인받은 새 글과 커밋한 글을 글자로 견준다.
2. `design-reviewer`를 「맞대기」로, `test-reader`를 바뀐 절차 글마다 부른다. 대상은 캔버스를 커밋한 임시 레포다.
3. 임시 레포에서 「커밋한 캔버스 빼기」의 git 명령을 실제로 돌린다: 뺀 뒤 git이 그 폴더를 무시하는지, 앞 커밋에서 파일을 꺼낼 수 있는지 본다.
4. `bash scripts/syntax-check.sh`. 브랜치를 push한 뒤 `bash scripts/local-verify.sh`.

## Acceptance Criteria

- 1~4의 명령과 결과가 `summary`에 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-canvas/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 글자를 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
