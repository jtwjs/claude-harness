# Step 3: sdd-text

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-text-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/plugin-text-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5 · 「코드 지도」

## 의도

- 채우는 수용 조건: AC-1의 후보 13 · 15 · 16 · 17 · 21. 시안 · 화면 대조 · 계획 글이 짝이 되는 글과 같은 일을 시킨다
- `tdd: false` 사유: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## 작업

줄 전체를 바꾸지 않는다. 그 줄에서 「지금」 글자만 「새 글자」로 바꾼다. 줄 번호는 시작 커밋 기준이다.

### `plugins/claude-harness/skills/sdd/references/design-reconcile.md:19`

지금:

```text
고칠 🔴가 남았으면 넘기지도 못한다.
```

새 글자:

```text
고칠 🔴가 남았으면 「미확인」으로 넘기지도 못한다. 3회차 뒤에 남길지는 `review.md` 「상한」에서 사람이 정하고, 결과는 「고칠 것 남음」으로 둔다. 그때 캔버스는 맞추지 않고 작업 탭을 남긴다.
```

### `plugins/claude-harness/skills/sdd/references/design-critique.md:20`

지금:

```text
체크포인트 · as-is 보드도 주지 않는다
```

새 글자:

```text
체크포인트 · as-is 보드(`구현 · 지금 · ` · `이전 · `)도 주지 않는다
```

### `plugins/claude-harness/skills/sdd/references/design-critique.md:25`

지금:

```text
전이표가 없는 화면은 정상 · 로딩 · 빈 · 에러 · 권한 없음)
```

새 글자:

```text
전이표가 없는 화면은 브리프의 `상태:` 줄 ↔ 보드)
```

### `plugins/claude-harness/skills/sdd/references/design-critique.md:78`

지금:

```text
- `verdict: 승인` → 접근성을 안 본 회차였으면
```

새 글자:

```text
- `verdict: 승인` → 탐색 회차였으면 접근성을 보지 않고 `design-brief.md` §5로 돌아가 브리프 승인을 묻고 화면을 그린다. 다른 회차인데 접근성을 안 봤으면
```

### `plugins/claude-harness/skills/sdd/references/design-brief.md:120`

지금:

```text
`verdict: 승인`이 나면 `
```

새 글자:

```text
탐색 회차의 승인이면 §5로 돌아가고, 그 밖의 `verdict: 승인`이면 `
```

### `plugins/claude-harness/skills/sdd/references/plan.md:132~134`

`- **`model`(선택)**`로 시작하는 줄과 그 아래 들여 쓴 두 줄을 지운다. 하던 일: 없음(그 칸을 읽는 코드가 없다). effort를 세션 역할이 정한다는 말은 `dispatch.md` 「트랙 세션 열기」에 있다.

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
