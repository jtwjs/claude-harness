# Step 15: review-round-1-doc

## 읽어야 할 파일

- CLAUDE.md
- `plugins/claude-harness/skills/harness-init/SKILL.md`: 2-b의 첫 문단과 §4 6번
- `plugins/claude-harness/templates/.claude/rules/testing.md`: §1

## 의도

- 글 리뷰 1회차의 지적을 고친다. 글자는 사용자가 승인했다(2026-12-31). 아래 글자를 그대로 넣고 다른 줄은 고치지 않는다

## 작업

1. `harness-init/SKILL.md` 2-b 첫 문단의 끝 문장 「일부러 어긴 테스트를 넣어 막히는지 본 뒤 지운다」 뒤에 더한다:

   ```
   . 기존 레포면 여기서는 찾고 묻기만 하고, 깔 파일과 린트 설정에 더할 글을 §4 6번의 승인 화면에 같이 보인 뒤 승인을 받고 깐다. 세 층 규칙을 거절하면 별명과 린트도 깔지 않는다
   ```

2. `testing.md`의 `test-name-layers`에서 「단위 테스트든 통합 테스트든 같다.」 뒤에 더한다:

   ```
    E2E(`@playwright/test`를 가져오거나 `e2e/` 폴더에 둔 테스트)에는 이 줄과 `test-it-only` · `test-condition-in-context` · `test-describe-target`을 걸지 않는다. E2E의 제목은 `e2e.md`가 있으면 그 규칙을 따른다.
   ```

3. `testing.md`의 `test-it-only`에서 「E2E(`@playwright/test`를 가져오거나 `e2e/` 폴더에 둔 테스트)는 Playwright의 `test`를 쓴다」를 「E2E는 Playwright의 `test`를 쓴다」로 바꾼다

- 테스트 파일: 없음
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## Acceptance Criteria

- 세 줄이 위 글자와 같고, 두 파일의 바뀐 줄이 셋뿐이다
- `rule_index.py --template check`가 오류 0 · 알림 0이다
- 옛 테스트가 있는 기존 레포에서 글을 따라 하면, 승인 전에 쓴 파일이 0개이고, 세 층 규칙을 거절하면 별명과 린트가 남지 않는다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 타입 검사 · 린트는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-test-dci/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리의 내용을 쓰지 않는다
- 의존성 판을 올리지 않는다
