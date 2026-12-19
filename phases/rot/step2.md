# Step 2: sdd-lifecycle-text

## 읽어야 할 파일

- CLAUDE.md, docs/rot-2026-12-19/{PRD,ARCHITECTURE,ADR}.md (ADR-074), DESIGN-DOC.md 「10. 상세 설계」
- `plugins/claude-harness/skills/sdd/references/ship.md` · `plugins/claude-harness/skills/sdd/SKILL.md`(한 줄 흐름 · ⑤ 행) · `plugins/claude-harness/skills/sdd-plan/SKILL.md`(7줄 · §4 · §5)
- `docs/changes/0.88.0.md` — 변경 기록 꼴

## 의도

- 채우는 수용 조건: AC-7 — sdd를 도는 세션이 글만 읽고 만들기 · 복사 · 지우기를 같은 순서로 한다

## 작업

- `ship.md`: 「PR 전 전체 테스트」 줄 앞에 걸음 하나를 더한다. 담을 내용:
  1. 때: 회고와 커밋이 끝나고 push하기 전. 병렬 갈래면 모든 phase를 합친 뒤 검증 세션이 한 번에 한다
  2. `python3 "$(claude-harness root)/skills/sdd/scripts/phases_archive.py" <이 PR의 묶음…>`. 종료 0이 아니면 지우지 않고 출력과 함께 멈춘다
  3. `git rm -r -q phases/<묶음>`만 담은 커밋을 만든다. 기준 브랜치에는 `phases/`가 들어가지 않는다
  4. PR을 연 뒤 고칠 것이 생기면 지운 커밋을 `git revert`로 되돌리고, 수정 step을 돈 뒤 1~3을 다시 한다
  5. 한 작업이 PR을 여러 개 내면 PR마다 묶음을 따로 만들고 그 PR에서 지운다
  - 근거는 「하네스 레포 ADR-074(`phases/`는 한 작업 동안만 둔다)」로 적는다
- `sdd/SKILL.md`: 한 줄 흐름의 ⑤와 단계 표 ⑤ 행에서 `commit`과 `pr-write` 사이에 「`phases/` 복사 · 지우는 커밋」을 넣는다. 다른 줄은 고치지 않는다
- `sdd-plan/SKILL.md`: §4에 한 줄 — 「`phases/{task}/`는 계획 커밋에 넣고, 마무리 PR 전에 복사한 뒤 지운다(`ship.md`, 하네스 레포 ADR-074). 오래 남길 내용은 여기가 아니라 `docs/`에 적는다」
- 버전 0.88.0 → 0.89.0: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json`의 플러그인 항목 · `docs/changes/0.89.0.md`(생명주기 · 복사 스크립트 · 개발 쪽 변경 한 줄 · 업그레이드 영향: 이미 기준 브랜치에 쌓인 `phases/`는 저절로 지워지지 않는다). `.claude/harness.json`의 버전은 검증 세션이 맞춘다
- sdd의 다른 단계 글은 고치지 않는다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 이 step은 `tdd: false`다. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 step 5에서 검증 세션이 실제로 돌린다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 판정 스크립트와 `verify.test`를 돌리지 않는다
2. ARCHITECTURE 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/rot/index.json`에 적는다

## 금지사항

- `phases/rot/` · `.claude/` · `CLAUDE.md` · `docs/rot-2026-12-19/`를 고치지 않는다. 커밋은 경로를 지정한다(`git commit -am` 금지)
- 진짜 데이터 폴더(`~/.claude/harness-data/`)를 읽거나 쓰지 않는다. 돌려 볼 때는 `CLAUDE_HARNESS_DATA`를 임시 폴더로 준다
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. push하지 않는다
- 레포에 사람 이름 · 홈 절대 경로 · 회사 식별자를 쓰지 않는다
