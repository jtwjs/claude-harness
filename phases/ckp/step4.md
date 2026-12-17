# Step 4: version-0-81-0

## 읽어야 할 파일

- CLAUDE.md(「검증」 버전을 올리는 PR), docs/ckp-2026-12-17/DESIGN-DOC.md 「12. 배포와 롤백」
- `docs/changes/0.79.0.md`(꼴)
- `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json`(지금 0.80.0)

## 의도

- 채우는 수용 조건: 없음(배포 준비)
- `tdd: false` 이유: 버전 글자와 변경 기록만 바뀐다. 맞는지는 기존 `version-drift` 테스트가 본다

## 작업

- `.claude/harness.json` `harness.version`은 검증 세션이 이 step의 기준 커밋에서 먼저 0.81.0으로 올린다. 구현 세션은 이 파일을 고치지 않는다(판정이 이 파일을 테스트 파일로 센다)
- 0.80.0 → 0.81.0: `plugins/claude-harness/.claude-plugin/plugin.json` `version` · `.claude-plugin/marketplace.json` 플러그인 항목 `version`(맨 위 마켓플레이스 `version`은 그대로)
- 새 파일 `docs/changes/0.81.0.md`. `0.79.0.md` 꼴로 짧게:
  - 학습 카드의 개념 블록에 `form` 칸(`지식` · `패턴`)이 생겼다(하네스 레포 ADR-068). 없거나 다른 값이면 카드 검사가 막는다. 가르는 기준은 `docs/learning-level.md` 「기술 카드」
  - `catalog_card.py names`가 지식 저장소 카탈로그에 이미 쓰인 개념 이름을 낸다. 카드를 쓰는 세션이 같은 개념이면 그 이름을 다시 쓴다(「이름 고르기」)
  - 지휘 설정의 새 칸 `secondBrain.catalog`(저장소 기준 폴더 패턴)
  - 업그레이드 영향: `form`이 없는 카드는 검사에 걸린다. `secondBrain.catalog`가 없으면 새 이름으로 카드를 내고 「이름 목록 못 읽음」 한 줄을 단다
  - 이 레포 `.claude/harness.json` 버전을 플러그인과 같이 올린다(이번 PR)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. `plugin.json`이 바뀌어 표가 전체를 돈다
- 엣지 5축: `tdd: false` step이라 두지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다.
2. `grep -n '0.81.0' plugins/claude-harness/.claude-plugin/plugin.json .claude-plugin/marketplace.json .claude/harness.json`로 세 곳을 본다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ckp/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(`docs/changes/` 의 지난 파일 · 회고 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 릴리스 스크립트(`scripts/release.sh`)를 돌리지 않는다.
