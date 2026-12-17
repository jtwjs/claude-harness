# Step 3: version-0-79-0

## 읽어야 할 파일

- CLAUDE.md(「검증」 버전을 올리는 PR), docs/cin-2026-12-17/DESIGN-DOC.md 「12. 배포와 롤백」
- `docs/changes/0.78.0.md`(꼴)
- `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`(지금 0.78.0)
- `hooks/tests/version-drift.sh`(버전 파일끼리 맞는지 보는 테스트)

## 의도

- 채우는 수용 조건: 없음(배포 준비). 버전이 맞아야 `version-drift` 테스트와 PR 전 전체 검증이 돈다
- `tdd: false` 이유: 버전 글자와 변경 기록만 바뀐다. 맞는지는 기존 `version-drift` 테스트가 본다

## 작업

- 0.78.0 → 0.79.0: `plugins/claude-harness/.claude-plugin/plugin.json` `version` · `.claude-plugin/marketplace.json` 플러그인 항목 `version`(맨 위 마켓플레이스 `version`은 그대로) · `.claude/harness.json` `harness.version`
- 새 파일 `docs/changes/0.79.0.md`. `0.78.0.md` 꼴로 짧게:
  - 입구 다섯(`review` · `design` · `adr` · `pitfall` · `root-cause`)이 학습 카드를 낸다(하네스 레포 ADR-067). 정본은 `docs/learning-level.md` 「입구 카드」
  - `sdd` 마무리는 `sdd` 카드 다음 입구 카드를 낼 때인지 보고 카드마다 「보내기」를 돈다
  - `code-reviewer` · `root-cause-debugger` 보고 끝에 「카드 재료」 칸. 카드는 부른 세션이 쓰고 보낸다
  - `docs/learning-lists.md` `source_kind`에 다섯 값
  - 업그레이드 영향: 지휘 설정에 `secondBrain.session`이 없으면 지금처럼 보내지 않고 결과 줄만 단다. 저장소 쪽은 새 `source_kind` 다섯을 처음 받는다
  - 이 레포 `.claude/harness.json` 버전을 플러그인과 같이 올린다(이번 PR)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. `plugin.json`이 바뀌어 표가 전체를 돈다
- 엣지 5축: `tdd: false` step이라 두지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다.
2. 버전 세 곳이 같은지 `grep -n '0.79.0' plugins/claude-harness/.claude-plugin/plugin.json .claude-plugin/marketplace.json .claude/harness.json`로 본다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/cin/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(`docs/changes/` 의 지난 파일 · 회고 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 릴리스 스크립트(`scripts/release.sh`)를 돌리지 않는다. 태그 · 릴리스는 머지 뒤 사람 몫이다.
