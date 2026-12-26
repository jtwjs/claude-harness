# Step 7: read-every-text

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/scripts/next_adr.py

## 의도

- 채우는 수용 조건: AC-13. 대상 레포가 글을 바이너리로 표시하면(`.gitattributes`의 `-diff`) git이 그 글을 말없이 건너뛴다. 못 본 것이 「없음」으로 세어져 이미 쓴 번호가 다시 나간다(코드 리뷰 9b70cbc-1)

## 작업

`tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072).

`plugins/claude-harness/skills/conductor/scripts/next_adr.py`

1. `from_base`의 `git grep`에서 `-I`를 `-a`로 바꾼다
2. `from_prs`의 `git diff`에 `--text`를 더한다

다른 줄은 고치지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 임시 레포의 `docs/`에 번호가 든 글을 두고 `.gitattributes`에 `*.md -diff`를 적어도, 기준 브랜치와 열린 PR의 번호를 모두 찾는다

## 검증 절차

1. 검증 세션이 속성이 있을 때와 없을 때, 그리고 실제 원격에서 돌려 본다
2. 결과를 `phases/numbers-by-command/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- 훅 우회 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
