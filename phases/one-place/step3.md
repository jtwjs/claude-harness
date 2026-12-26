# Step 3: fix-clashing-docs

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9 · AC-10
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-5 · 「코드 지도」의 PR 5
- plugins/claude-harness/skills/sdd/references/reflect.md
- plugins/claude-harness/agents/incident-judge.md
- plugins/claude-harness/skills/sdd/references/ship.md
- plugins/claude-harness/skills/conductor/references/seat.md
- plugins/claude-harness/skills/sdd/references/interview.md
- plugins/claude-harness/skills/sdd/references/human-card.md
- docs/design-notes.md
- scripts/release.sh
- plugins/claude-harness/skills/harness-gaps/SKILL.md

## 의도

- 채우는 수용 조건: AC-9 · AC-10. 서로 다른 말을 하는 글과 낡은 글을 고친다

## 작업

- `tdd: false`. 까닭: 이 레포는 플러그인에 새 테스트를 두지 않는다(하네스 레포 ADR-072)
- 훅과 규칙 틀은 고치지 않는다. `docs/design-notes.md`의 표를 빼는 일은 `scripts/release.sh`의 안내 두 자리와 같이 가야 한다. 지휘가 그 두 자리를 이 트랙에 맡겼다
- 아래 「지금 글자」를 그 파일에서 찾아 「새 글자」로 바꾼다. 줄 안의 일부면 나머지는 그대로 둔다. 찾은 곳이 하나가 아니면 고치지 않고 멈춰 알린다
- 새 글자를 다듬지 않는다. 이상하면 멈춰 알린다

### 3-1. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금 글자:

`````text
공유(팀에 안 퍼짐)
`````

새 글자:

`````text
공유(팀에 안 퍼짐). 사고면 아래 「사고 원인 판정」의 갈래를 괄호로 붙인다(예: `맥락(안 실림)`)
`````

### 3-2. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금 글자:

`````text
한 줄(「감사 못 함」 · 
`````

새 글자:

`````text
한 줄(「사고 판정 못 함」 · 「감사 못 함」 · 
`````

### 3-3. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금 글자:

`````text
그 갈래가 원인 칸이다. 장치로
`````

새 글자:

`````text
나온 갈래는 회고의 「원인 축」 줄에 적는다. `TRANSCRIPT`는 회고를 쓰는 세션이 만든다: 사고가 난 세션의 대화 기록(`~/.claude/projects/` 아래 작업 폴더 이름의 폴더에 있는 `<세션 id>.jsonl`)에서 사고 앞뒤 줄만 임시 폴더의 파일로 떼어 그 경로를 준다. 레포에는 두지 않는다. 기록을 못 찾거나 못 떼면 부르지 않고 회고에 「사고 판정 못 함: <이유>」를 적은 뒤 「사고」 줄로 간다. 장치로
`````

### 3-4. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금 글자:

`````text
못 잡는 것은 규칙 후보 줄에 넣지 않는다.
`````

새 글자:

`````text
못 잡는 것은 규칙 후보 줄에 넣지 않는다. 규칙 파일이 장치 이슈를 열라고 해도, 이슈는 사용자가 승인한 뒤에만 연다. 세션 하나 모드는 마무리 멈춤에서 묻고, 나눔 모드는 보고의 회고 칸으로 지휘에 넘긴다.
`````

### 3-5. `plugins/claude-harness/agents/incident-judge.md`

지금 글자:

`````text
이 판정은 「왜 났나」의 원인 칸이다.
`````

새 글자:

`````text
이 판정은 「왜 났나」다. 회고 세션이 갈래를 회고의 「원인 축」 줄에 적는다.
`````

### 3-6. `plugins/claude-harness/skills/sdd/references/ship.md`

지금 글자:

`````text
이슈 글: 지식 저장소가 없고 올릴 설계 가설이 있을 때만. 꼴은 아래 「올릴 것」에 있다
`````

새 글자:

`````text
이슈 글: 지식 저장소가 없고 올릴 설계 가설이 있을 때(꼴은 아래 「올릴 것」)와, 회고에 새 장치를 제안했을 때(막을 실수 · 장치 · 못 잡는 것. 공개 레포의 막는 훅 · 가드는 못 잡는 것의 개수만)
`````

### 3-7. `plugins/claude-harness/skills/conductor/references/seat.md`

지금 글자:

`````text
트랙 보고에 붙은 출력으로만 판정한다) ·
`````

새 글자:

`````text
트랙 보고에 붙은 출력으로만 판정한다. 사용자나 트랙에 넘길 명령이 도는지 한 번 돌려 보는 것은 된다. 파일이나 밖을 바꾸는 명령은 돌려 보지 않는다) ·
`````

### 3-8. `plugins/claude-harness/skills/sdd/references/interview.md`

지금 글자:

`````text
> 이력: 2026-10-11 grilling+why-logictree 합침 → why-plan. 2026-10-16 why-plan을 둘로 — 범용 부분은 `why` 스킬, 세 장 절차는 이 파일(sdd 내장). 실측 30일 sdd 세션 8건 중 별도 스킬 호출 0건이라 호출 한 단계를 없앴다.
`````

새 글자: 없음. 이 문단과 뒤의 빈 줄 하나를 지운다

### 3-9. `plugins/claude-harness/skills/sdd/references/human-card.md`

지금 글자:

`````text
https://github.com/jtwjs/claude-harness/blob/2ea4ec93eeaa085f131616d820d40bd6c4e5ec10/phases/rul-index/line-map.md
`````

새 글자:

`````text
https://github.com/<owner>/<repo>/blob/<sha>/phases/<묶음>/line-map.md
`````

### 3-10. `plugins/claude-harness/skills/sdd/references/human-card.md`

지금 글자:

`````text
https://github.com/jtwjs/claude-harness/pull/276
`````

새 글자:

`````text
https://github.com/<owner>/<repo>/pull/<번호>
`````

### 3-11. `docs/design-notes.md`

지금 글자:

`````text
(코드가 import하지 않는 폴더 — 예: `_brain/` — 만 예외)
`````

새 글자:

`````text
(코드가 import하지 않는 폴더만 예외)
`````

### 3-12. `docs/design-notes.md`

지금 글자:

`````text
- 스킬을 늘리거나 줄인 릴리스마다 `claude plugin details`로 재서 아래 표에 한 줄 남긴다.

| 버전 | 스킬 + 에이전트 | 상시(토큰) | 컴포넌트당 |
|---|---|---|---|
| 0.5.0 | 25 + 4 | 4,839 | 166.9 |
| 0.6.0 | 26 + 4 | 5,074 | 169.1 |
| 0.7.0 | 27 + 4 | 5,221 | 168.4 |
| 0.8.0 | 27 + 4 | 5,120 | 165.2 |
| 0.9.0 | 26 + 4 | 3,994 | 133.1 |
| 0.23.0 | 25 + 4 | 4,748 | 163.7 |
| 0.53.0 | 25 + 5 | 4,301 | 143.4 |
| 0.54.0 | 25 + 5 | 4,301 | 143.4 |
| 0.56.0 | 25 + 5 | 4,301 | 143.4 |
| 0.57.0 | 25 + 5 | 4,301 | 143.4 |
| 0.58.0 | 26 + 5 | 4,492 | 144.9 |
| 0.59.0 | 26 + 5 | 4,492 | 144.9 |
| 0.60.0 | 26 + 5 | 4,492 | 144.9 |

0.10.0~0.22.1은 재지 않았다(재기 시작 2026-10-17). 0.23.0에서 컴포넌트당 180토큰을 넘는 것: `plannotator-visual-explainer` ~290 · `harness-init` ~250 · `explain-diff-html` ~230 · `harness-run` ~220 · `sdd`·`test-writer` ~210 — `description` 다듬기 후보
`````

새 글자:

`````text
- 지금 값은 `scripts/release.sh`가 릴리스 끝에 내고, 180토큰을 넘는 것은 `harness-doctor` 검사 5가 알린다. 여기에 값을 옮겨 적지 않는다.
`````

### 3-끝. `scripts/release.sh`

지휘가 이 두 줄을 이 트랙에 맡겼다. 다른 줄은 고치지 않는다. 값은 화면에 계속 나온다.

지금 글자(주석):

`````text
# 설치본 Always-on 을 읽어 design-notes §3 표에 넣을 한 줄을 제안만 한다 — 읽기 전용, 파일은 고치지 않는다
`````

새 글자:

`````text
# 설치본 Always-on 을 읽어 화면에 낸다 — 읽기 전용, 파일은 고치지 않는다
`````

지금 글자(안내):

`````text
  printf '  design-notes §3 표에 넣을 줄(직접 붙인다):\n  | %s | %s + %s | %s | %s |\n' "${v:-?}" "${s:-?}" "${a:-?}" "$tok" "$per"
`````

새 글자:

`````text
  printf '  버전 %s · 스킬 %s + 에이전트 %s · 상시 %s tok · 하나당 %s tok\n' "${v:-?}" "${s:-?}" "${a:-?}" "$tok" "$per"
`````

### 3-끝 둘째. `plugins/claude-harness/skills/harness-gaps/SKILL.md`

근거로 가리키던 표가 없어져서, 출처를 잃는 숫자를 뺀다.

지금 글자:

`````text
실측(하네스 레포 `docs/design-notes.md` §3) — 스킬 하나당 **70~150토큰이 고정비**로 붙고 15개면 그것만 ~1,600이다.
`````

새 글자:

`````text
스킬마다 `description`만큼이 **매 세션 고정비**로 붙는다(하네스 레포 `docs/design-notes.md` §3).
`````

### 보충. 구현 세션이 짚은 네 자리

앞의 새 글자를 넣은 뒤의 글에서 찾는다.

`plugins/claude-harness/skills/sdd/references/reflect.md`

지금 글자:

`````text
나눔 모드는 보고의 회고 칸으로 지휘에 넘긴다.
`````

새 글자:

`````text
나눔 모드는 보고의 회고 칸으로 지휘에 넘기고, 지휘가 사용자 승인을 받아 연다.
`````

`plugins/claude-harness/skills/sdd/references/reflect.md`

지금 글자:

`````text
규칙 후보 · harness-gaps 승격 후보 · 출구 조건을 모아 마무리 멈춤(
`````

새 글자:

`````text
규칙 후보 · 장치 제안 · harness-gaps 승격 후보 · 출구 조건을 모아 마무리 멈춤(
`````

`plugins/claude-harness/skills/conductor/references/seat.md`

지금 글자:

`````text
파일이나 밖을 바꾸는 명령은 돌려 보지 않는다)
`````

새 글자:

`````text
파일이나 밖을 바꾸는 명령과 테스트 · 린트는 이때도 돌려 보지 않는다)
`````

`scripts/release.sh`(머리 주석. 지휘가 맡겼다)

지금 글자:

`````text
상시 비용 표 한 줄 제안
`````

새 글자:

`````text
상시 비용 출력
`````

### 보충 둘째. 새 문장과 맞추는 세 자리

`plugins/claude-harness/skills/sdd/references/reflect.md`

지금 글자:

`````text
harness-gaps 승격만 지휘에 결정을 요청한다.
`````

새 글자:

`````text
harness-gaps 승격과 장치 제안만 지휘에 결정을 요청한다.
`````

`plugins/claude-harness/skills/sdd/SKILL.md`

지금 글자:

`````text
harness-gaps 승격만 지휘에 결정 요청
`````

새 글자:

`````text
harness-gaps 승격과 장치 제안만 지휘에 결정 요청
`````

`plugins/claude-harness/docs/track-common.md`

지금 글자:

`````text
막힌 지점이 없으면 「막힌 지점 없음」 한 줄이다
`````

새 글자:

`````text
막힌 지점이 없으면 「막힌 지점 없음」 한 줄이다. 다음 후보에 장치 제안이 있으면 지휘가 사용자 승인을 받아 이슈로 연다
`````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git grep -n '원인 칸' -- 'plugins/**/*.md'`: 0줄. 읽은 파일 수도 적는다
- `git grep -nE 'claude-harness/(blob|pull)/' -- plugins/claude-harness/skills/sdd/references/human-card.md`: 0줄
- `scripts/release.sh`의 `always_on` 함수만 떼어 돌린 출력에(dry-run은 main 밖에서 멈춘다) 버전 · 스킬 수 · 에이전트 수 · 상시 토큰 · 하나당 토큰이 나온다. 검증 세션이 돌린다
- `git grep -n 'design-notes' -- scripts`: 0줄
- `git diff --name-only`에 위 파일만 있다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 문법 검사와 찾기만 돌린다
2. 결과는 검증 세션이 `phases/one-place/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 규칙 파일(`.claude/rules/**` · `CLAUDE.md` · 규칙 틀) 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/*/` · ADR 본문)은 고치지 않는다. 0줄을 셀 때도 뺀다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서(`~/.claude/plugins/`)는 예외다
