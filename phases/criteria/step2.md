# Step 2: criteria-templates

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/pmt-handoff-2026-12-23/examples-narrowed.md (통째로)
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「수용 조건」의 AC-38
- 아래 「바꿀 곳」 표의 파일마다 바꿀 줄의 앞뒤 문단
- plugins/claude-harness/templates/.claude/rules/rule-writing.md (통째로. 규칙 줄의 꼴과 4KB 상한)
- .claude/rules/non-obvious-patterns.md 의 「`paths:`로 실리는 규칙 · 장부 틀의 크기는」 줄

## 의도

- 채우는 수용 조건: AC-38 가운데 새 프로젝트에 깔리는 규칙 파일과 장부 파일의 자리. 사용자가 곳마다 직접 고른 글자로만 바꾼다(사용자, 2026-12-23, 질문함의 답)
- 사용자가 고르지 않은 한 곳(번들 규칙 `bundle-lazy-heavy`)은 바꾸지 않는다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 아래 표의 「지금」 글자를 그 파일에서 찾아 「바꿀 글」로 바꾼다. 경로는 `plugins/claude-harness/templates/` 아래다
- **글자를 한 자도 다르게 쓰지 않는다.** 「바꿀 글」은 사용자가 본 글자 그대로다. 조사 · 마침표 · 빈칸도 맞추지 않는다. 앞뒤와 안 이어지거나 「지금」 글자가 파일에 없으면 고치지 않고 멈추고 알린다
- 표에 적은 구절만 바꾼다. 같은 줄의 나머지 글자, 다른 줄, 머리 칸(`paths:` · `checked:` 등)은 건드리지 않는다

| # | 파일 | 지금 | 바꿀 글 |
|---|---|---|---|
| 1 | .claude/rules/non-obvious-patterns.md | `막을 조건을 한 줄로 쓸 수 있고 장치가 간단하면(deny 한 줄 · 훅 패턴 하나 · 린트 규칙 하나 · 테스트 하나 추가) 같은 PR에서 장치를 만들고 여기엔 줄을 쓰지 않는다.` | `막을 조건을 한 줄로 쓸 수 있고 이미 있는 장치에 항목 하나를 더해 막히면 같은 PR에서 그 항목을 더하고 여기엔 줄을 쓰지 않는다.` |
| 2 | .claude/rules/non-obvious-patterns.md | `조건은 분명한데 장치가 크면(새 훅 · 여러 파일) 규칙 후보로 적고 장치 이슈를 연다.` | `조건은 분명한데 새 장치를 만들거나 여러 파일을 고쳐야 하면 규칙 후보로 적고 장치 이슈를 연다.` |
| 3 | .claude/rules/code-smells.md | `도메인 · 정책 코드가 DB · 프레임워크 · UI 같은 세부 구현에 직접 의존한다.` | `도메인 · 정책 코드가 세부 구현(바꿔도 업무 규칙은 그대로여야 하는 것)에 직접 의존한다.` |
| 4 | .claude/rules/typescript.md | `` `a?.b?.c ?? 기본값`이 길게 이어지면 모델이 잘못 잡힌 신호다`` | `` `?.`가 두 번 이상 이어지면 모델이 잘못 잡힌 신호다`` |
| 5 | stacks/be/ledger/backend.md · stacks/be/ledger/backend-data.md · stacks/be/ledger/backend-ops.md · stacks/fe/ledger/frontend.md (네 파일에 같은 문장) | `「상황에 따라」는 쓰지 않는다.` | `정하지 않은 채 두는 말은 쓰지 않는다.` |
| 6 | stacks/be/ledger/checkpoints.md | `중복 금지 같은 업무 규칙이 앱 검사와 DB 제약 두 곳에 있다` | `앱 검사만 두면 동시에 온 두 요청이 함께 통과하는 업무 규칙이 앱 검사와 DB 제약 두 곳에 있다` |

- 바꾸지 않는 곳: `stacks/fe/react-vite/rules/bundle.md`의 `bundle-lazy-heavy` 줄. 사용자가 고르지 않았다
- 사본 찾기: 「지금」 글자마다 `grep -rnF`로 같은 글이 다른 파일(이 레포의 `.claude/rules/` · 다른 스택의 틀 · 장면 · 평가 자료 · `kits/`)에 있는지 본다. 있으면 고치지 않고 파일과 줄을 끝 메시지에 싣는다. 이 레포 자신의 규칙 파일(`.claude/rules/**`)은 이 step에서 고치지 않는다(그 파일의 허락은 받지 않았다)
- 크기: 고친 규칙 파일 셋의 바이트 수를 전후로 싣는다. `rule-writing.md`의 상한(4KB)을 새로 넘는 파일이 있으면 멈추고 알린다(`code-smells.md`는 그 상한을 걸지 않는 파일이다)
- 버전: 플러그인 버전 세 파일을 0.126.0으로 올린다(앞 PR이 올린 세 파일과 같은 곳)
- 레포는 공개다. 사람 이름 · 홈 경로 · 지식 저장소의 내용을 커밋에 넣지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 표의 줄마다(5번은 파일 넷마다): 「지금」 글자가 그 파일에 0번, 「바꿀 글」이 1번 나온다(`grep -cF`). 결과를 표로 싣는다
- `git diff --numstat -- plugins/claude-harness/templates`의 파일이 여덟 개뿐이고, 파일마다 더한 줄 1 · 지운 줄 1이다(`non-obvious-patterns.md`만 2 · 2)
- `git diff -- plugins/claude-harness/templates/stacks/fe/react-vite/rules/bundle.md`의 출력이 비었다
- 사본 찾기의 결과와 규칙 파일 셋의 전후 바이트 수를 싣는다
- 버전 세 파일이 0.126.0이다
- `kits/` 아래 변경이 0줄이다(`git diff --stat -- kits`). kit 사본이 이 틀을 품고 있어 어긋나면 고치지 않고 알린다
