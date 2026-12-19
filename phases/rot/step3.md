# Step 3: root-cleanup

## 읽어야 할 파일

- CLAUDE.md, docs/rot-2026-12-19/{PRD,ARCHITECTURE,ADR}.md (ADR-074), DESIGN-DOC.md 「10. 상세 설계」
- `scripts/local-verify.sh` · `BACKLOG.md` · `README.md` 141줄
- `dotfiles/.gitignore` 12줄(`!/phases/`) — 보기만 하고 고치지 않는다

## 의도

- 채우는 수용 조건: AC-1 · AC-5 · AC-8 — main에 지금 모습만 남기고, 잊은 지우기를 PR 전에 잡는다

## 작업

- 커밋 1: 지금 추적하는 `phases/` 중 `phases/rot/`만 남기고 63폴더를 `git rm -r`로 지운다. 기록은 검증 세션이 이미 데이터 폴더로 복사하고 바이트로 확인했다
- 커밋 2: `git mv BACKLOG.md docs/BACKLOG.md` 뒤 DESIGN-DOC 「10. 상세 설계」 표의 「harness-studio 지표 후보 7」 행을 뺀다. 남는 14행은 글자를 그대로 둔다. 예외 하나: 「레포 전용 검증 스킬」 행의 `phases/*/index.json`을 `~/.claude/harness-data/phases/<레포>/*.json`으로 바꾼다
  - 표 아래 주석에서 빠진 행(`evals/` · 품질 골든셋)을 말하는 첫 문단은 지우고, 「지표 후보는 harness-studio `docs/metric-candidates.md`로 옮겼다(ADR-074)」 한 줄을 둔다
- 커밋 3: `scripts/local-verify.sh`에서 `exec` 앞에 검사를 넣는다. `git ls-files phases` 출력이 비어 있지 않으면 「phases/가 남았다. 복사하고 지운 뒤 다시 돌린다(ADR-074)」를 stderr에 내고 종료 1. 파이프로 `grep -q`를 쓰지 않고 출력을 변수로 받는다. 머리 설명과 종료 코드 줄도 맞춘다
- 커밋 3에 같이: `README.md` 141줄에서 `phases/{task}/`가 작업하는 동안만 있고 마무리 PR 전에 지워진다는 것이 보이게 고친다
- 커밋 3에 같이: `README.md` 30줄 흐름 그림의 ⑤에서 `commit`과 `pr-write` 사이에 「phases 복사 · 지우기」를 넣는다(`sdd/SKILL.md`와 같은 순서)
- `.claude/observations.md`는 검증 세션이 고친다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 이 step은 `tdd: false`다. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 step 5에서 검증 세션이 실제로 돌린다
- `git ls-files phases | cut -d/ -f2 | sort -u`가 `rot` 한 줄이다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 판정 스크립트와 `verify.test`를 돌리지 않는다
2. ARCHITECTURE 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/rot/index.json`에 적는다

## 금지사항

- `phases/rot/` · `.claude/` · `CLAUDE.md` · `docs/rot-2026-12-19/`를 고치지 않는다. 커밋은 경로를 지정한다(`git commit -am` 금지)
- 진짜 데이터 폴더(`~/.claude/harness-data/`)를 읽거나 쓰지 않는다. 돌려 볼 때는 `CLAUDE_HARNESS_DATA`를 임시 폴더로 준다
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. push하지 않는다
- 레포에 사람 이름 · 홈 절대 경로 · 회사 식별자를 쓰지 않는다
