# Step 8: review-lines

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-text-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/plugin-text-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5 · 「코드 지도」

## 의도

- 채우는 수용 조건: AC-1의 후보 22와 도움말 한 줄. 새 맥락 리뷰의 지적이다
- `tdd: false` 사유: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## 작업

줄 전체를 바꾸지 않는다. 그 줄에서 「지금」 글자만 「새 글자」로 바꾼다. 동작은 바꾸지 않는다.

### `plugins/claude-harness/skills/conductor/references/why.md:14`

지금:

```text
기록은 한 건 = 파일 하나(§5).
```

새 글자:

```text
두 번 넘게 겹친 기록 파일은 한 건 = 파일 하나로 바꾼다(§5).
```

### `plugins/claude-harness/scripts/brief_check.py:260`

지금:

```text
description="채운 트랙 지시문에 틀의 칸이 다 있는지 본다"
```

새 글자:

```text
description="채운 트랙 지시문에 틀의 칸이 다 있고 적힌 이름이 맞는지 본다"
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 검증 세션이 판정한다). 타입 검사와 빌드는 이 레포에 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트 명령과 판정 스크립트를 돌리지 않는다
2. 바뀐 줄이 「작업」의 글자와 같은지 `git diff`로 본다
3. 결과는 검증 세션이 `phases/plugin-text-fix/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 읽기만 한다
- 「작업」에 없는 줄은 고치지 않는다. 어긋난 줄을 더 찾으면 고치지 말고 끝 메시지에 적는다
