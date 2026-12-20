# Step 3: doctor-init-version

`tdd: false`. 사유: ADR-072(이 레포는 테스트를 두지 않는다).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/harness-doctor/SKILL.md
- plugins/claude-harness/skills/harness-init/SKILL.md: 「공통 규칙」 행 · 까는 목록 · 「조건부」
- plugins/claude-harness/templates/stacks/README.md와 팩의 `pack.md` 네 개: 「복사할 규칙」
- plugins/claude-harness/scripts/rule_index.py
- phases/rul-index/line-map.md: step 2가 새로 만든 파일

## 의도

- 채우는 수용 조건: AC-6의 `harness-doctor` 몫, AC-17의 크기 기준
- 새 파일을 만들어도 까는 목록에 없으면 깐 프로젝트에 안 간다. 규칙이 가리키는 `references/` 파일도 같다

## 작업

- `harness-doctor`에 규칙 검사 절 하나를 더한다. `python3 "$(claude-harness root)/scripts/rule_index.py" check`를 한 번 돌리고, 오류는 🔴, 알림은 ⚠️로 줄을 그대로 싣는다. 고치지 않는다. 종료 2면 「확인 못 함」과 까닭이다
- `harness-doctor` 7-a의 「린트가 막는 것 · 못 막는 것」 줄을 뺀다. 그 절이 규칙에서 없어졌고 `check`가 실제 설정으로 본다
- `harness-doctor` §5의 개별 파일 기준을 4KB로 맞춘다. 같은 크기를 `check`도 알리므로 두 번 적지 않게 한 곳에서만 센다. 상시 로드량의 ≈10KB는 다른 기준이라 그대로 둔다
- `harness-init`의 까는 목록에 `secrets.md`(모든 레포)와 공통 `references/functional-design.md`(`functional-programming.md`를 까는 레포)를 더한다. 「스택 팩」 절은 규칙과 같은 법으로 `templates/stacks/<팩>/references/*.md`와 공통 층의 `references/*.md`를 `.claude/references/`에 복사한다. 규칙을 안 깔면 그 규칙만 가리키는 설명 파일도 안 깐다(`fsd.md` ↔ `fsd-layout.md`)
- 같은 절의 모노레포 문장: 규칙 `paths:`의 모든 glob에 root를 붙일 때 장치의 `@` glob에도 똑같이 붙인다고 더한다. 안 붙이면 맞는 파일이 없어 장치가 모두 「모름」이 된다
- 업그레이드 행의 기본 규칙 이름에도 `secrets.md`를 더한다
- `templates/stacks/README.md`의 옮김표는 파일이 옮겨졌을 때만 더한다. 스택 팩의 폴더 설명이 있으면 `references/`를 한 줄 더한다. 크기 문장은 4KB 하나인지 본다
- 버전을 0.98.0으로 올린다: `plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`. 변경 기록이 있으면 같이 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -rn '린트가 막는 것' plugins/claude-harness` 0건
- 새로 만든 파일 이름이 모두 `harness-init`의 까는 목록에 있다
- 버전 셋이 같다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, `harness-doctor`의 새 절대로 kit 사본에서 명령을 한 번 돌린다
2. 결과는 검증 세션이 `phases/rul-index/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 규칙 파일(`templates/**/rules/` · `templates/**/ledger/` · `*.tmpl` · `.claude/rules/` · `CLAUDE.md`)을 고치지 않는다
- 켜진 장치의 글을 머리로 옮기는 일은 PR 6의 몫이다. `harness-init`에 넣지 않는다
- 새 테스트 파일을 만들지 않는다(ADR-072)
