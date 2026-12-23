# claude-harness

레포에서 AI와 일하는 방식을 까는 Claude Code 플러그인이다. 기능 · 버그 작업을 계획 → 구현 → 리뷰 → 회고 → 마무리로 잇고, 정해 둔 곳에서만 사람에게 묻는다.

A Korean-language Claude Code plugin that sets up a spec-first workflow (plan → implement → review → reflect → ship) in your repo.

[![version](https://img.shields.io/badge/dynamic/json?url=https://raw.githubusercontent.com/jtwjs/claude-harness/main/plugins/claude-harness/.claude-plugin/plugin.json&query=$.version&label=version)](https://github.com/jtwjs/claude-harness/pulls?q=is%3Apr+is%3Amerged)
[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

```bash
/plugin marketplace add jtwjs/claude-harness
/plugin install claude-harness@jtwjs-plugins
```

대상 레포에서 `/harness-init`을 한 번 돌리고(새 프로젝트는 `/project-new`), 그다음부터는 "~기능 추가해줘"처럼 말하거나 `/sdd`로 시작한다.

```mermaid
flowchart TD
  A([요청]) --> D["① 계획 · DESIGN<br/>왜 → 설계서"]
  D --> D1{🙋 설계 확정}
  D1 --> P["① 계획 · PLAN<br/>PRD · ARCHITECTURE · ADR → 계획 글: step 분해"]
  P --> P1{🙋 계획 승인}
  P1 --> R["② IMPLEMENT<br/>step마다 테스트 먼저 → 구현 · 판정 스크립트 둘"]
  R -.->|blocked · 재시도 뒤 실패| R1{🙋}
  R --> V["③ REVIEW · 체크리스트 → 새 세션 리뷰"]
  V -->|위반| R
  V --> F["④ REFLECT<br/>회고 → 하네스 되돌림 → 지식 정리"]
  F --> S["⑤ 마무리<br/>세 줄 요약 → changeset → commit → PR 글"]
  S --> S1{🙋 마무리}
  S1 --> S2["phases 지우기 → pr-write → 카탈로그"]
```

`sdd`가 이 흐름을 이어 돌리고, 단계마다 정해 둔 🙋에서만 멈춘다. 🙋 자리의 정본은 [`plugins/claude-harness/skills/sdd/SKILL.md`](plugins/claude-harness/skills/sdd/SKILL.md) 「단계 → 스킬 · 체크포인트」 표다.

필요한 것: git · python3(없으면 훅 14개 중 13개가 꺼지고 `cadence-reminder`도 일부 검사를 건너뛴다 — 경고를 내는 건 `block-dangerous-bash` · `identifier-check`(목록 파일이 있을 때만) · `identifier-pre-push`(push할 때만) · `worktree-guard` · `commit-sweep`(둘 다 워크트리 세션에서만) 다섯뿐) · (선택) gh.

## 폴더 셋의 관계

```
새 맥       dotfiles/sync.sh(받기 전용 clone)  →  ~/.claude 설정 + 플러그인 자동 설치
새 프로젝트  /project-new  →  kits/<kit> 코드 뼈대(degit)  →  /harness-init
기존 레포    /harness-init
```

| 폴더 | 맡는 것 | 어디에 남나 |
|---|---|---|
| `plugins/claude-harness/` | 레포에서 AI와 일하는 방식(스킬 · 에이전트 · 훅 · 템플릿) | 플러그인 + 각 레포의 `.claude/` |
| `dotfiles/` | 내 맥의 Claude Code 환경(전역 CLAUDE.md · 응답 말투 · 상태줄 · 플러그인 목록 · 개인 스킬) | `~/.claude/` |
| `kits/` | 새 프로젝트의 코드 뼈대(kotlin-spring · nextjs · fullstack 등) | 새 레포의 코드 |

경계: 작업 절차(SDD 단계처럼 순서가 있는 것)는 플러그인, 그 밖의 개인 설정은 `dotfiles/`. `dotfiles/`가 하네스 스크립트를 부를 때는 `~/.config/claude-harness/machine.json`의 `syncCheckout`에서 찾는다.

`dotfiles/`는 [claude-dotfiles](https://github.com/jtwjs/claude-dotfiles), `kits/`는 [stack-kits](https://github.com/jtwjs/stack-kits)에서 2026-12에 옮겼다. 옛 히스토리는 그 두 레포에 있다.

## 왜 만들었나

| 문제 | 하네스가 하는 일 | 확인 장치 |
|---|---|---|
| AI가 빈칸을 추측으로 채운다 | 스펙(PRD · 수용 조건)을 먼저 세우고 step으로 쪼갠다 | 수용 조건이 실행 가능한 명령이다 |
| "됐다"는 말과 실제 동작이 다르다 | tdd를 켠 step은 테스트 먼저, 검증 세션이 판정 스크립트로 확인한다 | 테스트 커밋 시점에 실패 · 뒤에 테스트 파일 무변경 · 테스트 통과 |
| 위험한 명령 · 짝 테스트 없는 구현이 섞인다 | 훅이 막거나 알린다 | 아래 훅 표 · `scripts/syntax-check.sh` · 로컬 검증 체크 |

## 무엇이 들었나

스킬 23개(자동 입구 6 · 나머지는 `/이름` 또는 `sdd`가 경로로 읽음) · 에이전트 12개 · 훅 14개.

| 종류 | 이름 | 언제 | 부르는 법 |
|---|---|---|---|
| 자동 입구 | [`sdd`](plugins/claude-harness/skills/sdd/SKILL.md) | 기능을 만들거나 버그를 고칠 때(PRD 없는 막연한 과제 포함) | 자동 · `/sdd` |
| 자동 입구 | [`conductor`](plugins/claude-harness/skills/conductor/SKILL.md) | 병렬 트랙(worktree 세션 2개 이상)의 지휘를 맡길 때. 트랙 · 막힘 · 부탁 · 약속을 지휘 장부에 적고 끝낸다 | 자동 · `/conductor` |
| 자동 입구 | [`slack-writing`](plugins/claude-harness/skills/slack-writing/SKILL.md) | 슬랙 · DM 메시지를 쓰거나 다듬을 때 | 자동 · `/slack-writing` |
| 자동 입구 | [`notion-writing`](plugins/claude-harness/skills/notion-writing/SKILL.md) | 조직에 공유할 문서(제안 · 보고 · 기획)를 쓸 때 | 자동 · `/notion-writing` |
| 자동 입구 | [`commit`](plugins/claude-harness/skills/commit/SKILL.md) | 커밋을 시킬 때 | 자동 · `/commit` |
| 자동 입구 | [`pr-write`](plugins/claude-harness/skills/pr-write/SKILL.md) | PR을 올려 달라고 할 때 | 자동 · `/pr-write` |
| 단계 글 | `sdd` references의 계획 · 시안 그리기 · 시안 평가 · 화면 대조 | 설계 · 시안 · 화면 대조 단계 | `sdd`가 Read로 · 단계 하나는 `sdd`에 그 단계를 말한다 |
| 단계 | [`changeset`](plugins/claude-harness/skills/changeset/SKILL.md) | 릴리스 도구가 changesets이고 사용자 영향이 있을 때 | `sdd` · `commit`이 경로로 · `/changeset` |
| 단계 | [`harness-gaps`](plugins/claude-harness/skills/harness-gaps/SKILL.md) | 같은 지시 · 같은 교정이 반복될 때(문턱은 [승격 규칙](plugins/claude-harness/templates/.claude/rules/promotion.md)) | `sdd` REFLECT가 경로로 · `/harness-gaps` |
| 단계 | [`explain`](plugins/claude-harness/skills/explain/SKILL.md) | 변경 하나를 어떻게 · 왜로 풀어 설명받을 때. 「학습용으로」면 개념 · 원리 · 응용 세 층과 퀴즈가 든 HTML을 로컬 폴더에 쌓는다 | `sdd` 마무리가 경로로 · `/explain` · `/explain <대상> 학습용으로` |
| 슬래시 입구 | [`why`](plugins/claude-harness/skills/why/SKILL.md) | 이유가 흐리거나 주장 · 결정의 근거를 따질 때 | `/why` |
| 슬래시 입구 | [`how`](plugins/claude-harness/skills/how/SKILL.md) | 코드가 어떻게 도는지 · 새 코드를 어느 레이어에 둘지 물을 때 | `/how` |
| 슬래시 입구 | [`harness-init`](plugins/claude-harness/skills/harness-init/SKILL.md) | 레포에 하네스를 처음 깔거나 업그레이드할 때, 지휘 자리를 깔 때 | `/harness-init` |
| 슬래시 입구 | [`project-new`](plugins/claude-harness/skills/project-new/SKILL.md) | kit 보일러플레이트로 새 레포를 만들 때 | `/project-new` |
| 슬래시 입구 | [`harness-doctor`](plugins/claude-harness/skills/harness-doctor/SKILL.md) | 깔린 하네스가 썩었는지 점검할 때 | `/harness-doctor` |
| 슬래시 입구 | [`harness-score`](plugins/claude-harness/skills/harness-score/SKILL.md) | 레포가 AI와 일하기 좋은지 점수를 매길 때 | `/harness-score` |
| 슬래시 입구 | [`no-comments`](plugins/claude-harness/skills/no-comments/SKILL.md) | 주석을 걷고 구조 · 검사로 옮길 때 | `/no-comments` |
| 슬래시 입구 | [`statechart`](plugins/claude-harness/skills/statechart/SKILL.md) | 상태가 바뀌는 시스템을 TLA+로 검사하고 그림으로 볼 때 | `/statechart` |
| 슬래시 입구 | [`reframe`](plugins/claude-harness/skills/reframe/SKILL.md) | 만드는 것을 그 분야 전문가의 말로 다시 볼 때 | `/reframe` |
| 슬래시 입구 | [`sharpen`](plugins/claude-harness/skills/sharpen/SKILL.md) | 과제를 크게가 아니라 깊게 다시 쓸 때 | `/sharpen` |
| 슬래시 입구 | [`absorb`](plugins/claude-harness/skills/absorb/SKILL.md) | 밖에서 온 자료를 지금 자리에 들일지 대조해 판정하고 고른 것만 들일 때 | `/absorb` |
| 슬래시 입구 | [`tutorial`](plugins/claude-harness/skills/tutorial/SKILL.md) | 레포 하나 전체를 Why → What → How로 읽을 때. 학습용 · 포트폴리오용 HTML을 로컬 폴더에 쌓는다 | `/tutorial` · `/tutorial <레포 경로> 포트폴리오용` |
| 슬래시 입구 | [`request-map`](plugins/claude-harness/skills/request-map/SKILL.md) | 기능 하나를 맡아 손대기 전에 요청 길 · 실패 · 위조 단계 · 먼저 알아야 할 것을 볼 때. HTML을 로컬 폴더에 쌓는다 | `/request-map <기능 한 줄> <레포 경로>` |
| 슬래시 입구 | [`ledger-audit`](plugins/claude-harness/skills/ledger-audit/SKILL.md) | 새로 맡은 기존 레포를 장부 칸마다 지금 상태 · 개선할 것으로 파악할 때. 범위를 `규칙`으로 주면 장부 대신 표준 규칙을 코드와 견준다. 레포에는 쓰지 않고 마크다운 한 장을 로컬 폴더에 쌓는다 | `/ledger-audit [레포 경로] [범위] [저장 폴더]` |

| 에이전트 | 언제 |
|---|---|
| [`test-writer`](plugins/claude-harness/agents/test-writer.md) | 사람이 TDD를 엄격하게 할 때, 수용 조건을 실패하는 테스트로 |
| [`feature-builder`](plugins/claude-harness/agents/feature-builder.md) | 실패하는 테스트를 통과시키거나 합의한 작은 수정을 할 때 |
| [`code-reviewer`](plugins/claude-harness/agents/code-reviewer.md) | `sdd` ③ REVIEW에서 코드가 바뀌었을 때. 위험한 코드면 한 번 더 |
| [`root-cause-debugger`](plugins/claude-harness/agents/root-cause-debugger.md) | 원인 모를 버그 · 간헐적 실패의 근본 원인을 찾을 때 |
| [`comment-hunter`](plugins/claude-harness/agents/comment-hunter.md) | `/no-comments`가 범위 안 주석을 걷을 때만 |
| [`ledger-reviewer`](plugins/claude-harness/agents/ledger-reviewer.md) | 초기 설정 마무리 확인 · `/ledger-audit` · sdd 설계가 장부를 처음 쓰거나 고칠 때, 층마다 장부를 채점 |
| [`design-reviewer`](plugins/claude-harness/agents/design-reviewer.md) | sdd 설계서에 큰 결정이 들었을 때, 확정 전에 빈틈을 묻고 세 장을 쓴 뒤 뜻이 바뀐 줄을 찾을 때 · 규칙 글을 줄이거나 옮긴 PR에서 옛 글 · 새 글의 뜻을 맞댈 때 |
| [`rule-judge`](plugins/claude-harness/agents/rule-judge.md) | `sdd`의 계획 승인 전과 구현 뒤, 받은 규칙만 지켰는지 판정할 때 |
| [`test-reader`](plugins/claude-harness/agents/test-reader.md) | 절차 글(에이전트 · 스킬 · references 글)을 바꾼 PR을 올리기 전에, 그 글대로 따라 해 보고 추측한 곳을 찾을 때 |
| [`rule-auditor`](plugins/claude-harness/agents/rule-auditor.md) | 규칙 글을 바꾼 PR의 회고와 지휘의 한 달 감사에서, 규칙 전체의 부딪힘 · 겹침 · 레포와 다름 · 전제 바뀜을 찾고 지울 후보를 낼 때. 지휘가 없는 프로젝트는 규칙 후보를 모을 때 같이 부른다. 글로 막은 규칙이 다시 어겨져 승격 문턱에 닿았을 때도 장치를 제안하기 전에 부른다 |
| [`incident-judge`](plugins/claude-harness/agents/incident-judge.md) | 회고에 사고가 있을 때, 그 사고가 하네스 어느 칸 탓인지 가를 때 |
| [`web-fact-checker`](plugins/claude-harness/agents/web-fact-checker.md) | 회고와 지휘의 한 달 감사에서, 규칙의 기술 사실 줄을 웹 1차 자료와 견줄 때 |

구현 단계의 판정 스크립트는 [`plugins/claude-harness/skills/sdd/scripts/`](plugins/claude-harness/skills/sdd/scripts/)에 있다 — 테스트 무변경 · 테스트 통과 · 구현 시작 관문(ADR-028).

<details>
<summary>훅 14개 — 막는 것 / 알리기만</summary>

| 훅 | 언제 | 막는 것 / 알리기만 |
|---|---|---|
| [`block-dangerous-bash`](plugins/claude-harness/hooks/block-dangerous-bash.sh) | Bash 전 | 막는 것 — 사고 패턴([`deny-patterns.yaml`](plugins/claude-harness/hooks/deny-patterns.yaml)) · owner별 gh 쓰기 계정 · `gh pr merge`는 사람 확인 · 운영 DB 조회 밖 SQL(`guard.prodDb`를 적은 레포) |
| [`identifier-check`](plugins/claude-harness/hooks/identifier-check.sh) | Bash 전 | 막는 것 — `gh` PR/이슈 본문의 목록 패턴 · 홈 경로, `git`과 `push` 글자가 있는 명령에서 아래 push 직전 검사를 건너뛰게 하는 글자(커밋 메시지 · 본문에 적힌 것도 센다. 파일로 넘기면 풀린다). 나가는 커밋은 아래 push 직전 검사 한 곳이 본다. 그 검사가 안 들어간 세션에서는 두 글자가 있으면 원격과 브랜치를 적은 정해진 꼴의 push만 검사해 통과시킨다. 목록 파일이 있을 때만. 자리는 `~/.config/claude-harness/company-patterns`(플러그인 `paths.json` `local.*`) |
| [`identifier-pre-push`](plugins/claude-harness/hooks/identifier-pre-push.sh) | `git push` 직전(git이 부름) | 막는 것 — 나가는 커밋 · 태그 글 · 원격에 새로 생기는 이름의 목록 패턴 · 홈 경로. 올리는 그 브랜치의 원격 최신 파일에 글자까지 같은 줄이 있으면 그 줄은 뺀다(옮긴 줄). `identifier-session`이 넣은 세션에서만 |
| [`worktree-guard`](plugins/claude-harness/hooks/worktree-guard.sh) | Write/Edit · Bash 전 | 막는 것 — 워크트리 세션이 그 워크트리 밖에 쓰기(같은 레포 다른 워크트리 · 임시 폴더 · `~/.claude/projects` · `~/.claude/plans` · 하네스 데이터 폴더는 안), 워크트리 세션에서만 |
| [`commit-sweep`](plugins/claude-harness/hooks/commit-sweep.sh) | Bash 전 | 막는 것 — 워크트리 세션에서 통째로 담는 꼴(`git add -A` · `git add .` · `git commit -a` 등). 다른 세션의 변경이 커밋에 쓸려 들어간다. 경로를 적은 `git add`와 `git commit -m`은 통과, 워크트리 세션에서만 |
| [`tdd-guard`](plugins/claude-harness/hooks/tdd-guard.sh) | Write/Edit 전 | 막는 것 — 짝 테스트 없는 구현 파일(`harness.json` `tdd.include` · `tdd.exclude`) |
| [`auto-format`](plugins/claude-harness/hooks/auto-format.sh) | Write/Edit 뒤 | 알리기만 — 바뀐 파일 포맷(실패해도 막지 않음). 레포에 깔린 prettier · PATH의 ktlint만 쓰고, 없으면 기록에 `notool`을 남긴다 |
| [`cadence-reminder`](plugins/claude-harness/hooks/cadence-reminder.sh) | 세션 시작 | 알리기만 — 회고 · 점검 주기 |
| [`weekly-readiness-check`](plugins/claude-harness/hooks/weekly-readiness-check.sh) | 세션 시작 | 알리기만 — AI-Readiness 점수가 떨어졌을 때 |
| [`prod-db-check`](plugins/claude-harness/hooks/prod-db-check.sh) | 세션 시작 | 알리기만 — `guard.prodDb`를 적은 레포에서 이 가드가 못 막는 것 셋, 그리고 운영 DB 주소를 못 읽을 때 |
| [`identifier-session`](plugins/claude-harness/hooks/identifier-session.sh) | 세션 시작 | 막지도 알리지도 않음 — 목록 파일이 있으면 `identifier-pre-push`를 그 Claude 세션의 환경에 넣는다 |
| [`conductor-context`](plugins/claude-harness/hooks/conductor-context.sh) | 세션 시작 | 알리기만 — 지휘 자리에서 지휘 장부의 현황 · 트랙 현황 · 열린 지휘 이슈 |
| [`hypothesis-gate`](plugins/claude-harness/hooks/hypothesis-gate.sh) | 프롬프트 제출 | 알리기만 — 지휘 자리에서 사람이 친 말과 Inbox 답에만 판정 지시를 컨텍스트에 넣는다. 묻는 것은 셋이다: 가설이 있었나 · 추천에 답했나 · 그대로 받아들였나(프롬프트를 막지 않음) |
| [`rule_log`](plugins/claude-harness/hooks/lib/rule_log.py) | 규칙이 실릴 때 · `rule-judge`가 끝날 때 · 막는 훅이 막을 때 · 대화 압축 뒤 | 알리기만 — 규칙의 실림 · 판정 · 거절을 `~/.config/claude-harness/rule-log/`에 한 줄씩 쌓는다. 압축 뒤에는 실렸던 규칙 파일의 이름을 다시 낸다 |

</details>

## 설치하면 생기는 것

`/harness-init`이 대상 레포에 남기는 것(템플릿은 [`plugins/claude-harness/templates/`](plugins/claude-harness/templates/)):

| 자리 | 담는 것 |
|---|---|
| `CLAUDE.md` | 항상 읽히는 짧은 지침 — 절대 금기 · 검증 명령 · 링크 |
| `.claude/harness.json` | 정본 설정 — 검증 명령 · TDD 범위 · 기준 브랜치 · 릴리스 도구 |
| `.claude/settings.json` | 훅이 꺼진 환경에서도 막히는 `permissions.deny`(이미 있으면 빠진 줄만 승인 뒤 합침) |
| `.claude/rules/` · `.claude/references/` | 경로에 걸릴 때 읽히는 판정 규칙 / 필요할 때 여는 고치는 법 |
| `.claude/rules/frontend.md` | 프론트 팩 레포만. 이 레포의 프론트 구현 방법 결정 장부 — 프론트 파일을 만질 때 실린다 |
| `.claude/README.md` · `.claude/observations.md` | 상황별로 무엇을 부를지 / 반복을 세는 계수기 |
| `.github/` | CI 워크플로 · PR 템플릿 · Dependabot(레포에 없을 때만) |
| `docs/system/` | 관심사마다 지금 모습과 이유를 적은 시스템 문서와 용어집. 계속 두고, 코드를 바꿔 틀려지면 같은 PR에서 고친다 |
| `docs/plans/<기능-날짜>/` · `phases/{task}/` | 작업 하나의 설계서 · PRD · ARCHITECTURE · ADR / step 계획과 기록 · 회고 초안. 둘 다 작업하는 동안만 있다. `phases/`는 마무리 PR 전에 지우고, 설계 세트는 PR에 남았는지 확인한 뒤 지운다. 회고는 PR 본문에 남는다 |

레포 밖 설정(있을 때만 읽는다):

| 파일 | 하는 일 |
|---|---|
| `~/.claude/gh-accounts.txt` | `owner 계정` 한 줄 — 그 owner 레포에 이슈 · PR · 릴리스를 쓰는 gh 명령은 그 계정일 때만 통과 |
| `~/.claude/conductor.json` | 지휘 자리 · 대상 레포 목록 · 세컨드브레인 경로(`conductor`, `conductor-context`, `hypothesis-gate`, `harness-init`, `harness-doctor`) |
| `~/.claude/hypothesis-ledger.jsonl` | `hypothesis-gate`가 시킨 판정의 기록(추가만) |

모든 레포에서 도는 훅: `block-dangerous-bash`(운영 DB 가드만 `harness.json`이 있을 때) · `identifier-check` · `identifier-session` · `identifier-pre-push`(셋 다 목록 파일이 있을 때만) · `worktree-guard` · `commit-sweep`(둘 다 워크트리 세션에서만) · `hypothesis-gate` · `conductor-context`(둘 다 지휘 자리일 때만 출력) · `rule_log`(거절 기록만).

목록 파일을 두면 알아 둘 것:

- Claude 세션의 환경에 git 설정이 들어간다. 사용자의 git 전역 설정과 레포의 설정 · 훅 파일은 고치지 않는다
- 식별자가 아닌데 push가 막히면, Claude 밖에서 새로 연 터미널에서 push한다
- 레포의 git 설정에서 pre-push 이벤트를 꺼 두었어도, 그 레포가 git 설정으로 건 pre-push 훅이 Claude 세션에서는 다시 돈다

`.claude/harness.json`이 있는 레포에서만 도는 훅: `tdd-guard` · `auto-format` · `cadence-reminder` · `weekly-readiness-check` · `prod-db-check` · `rule_log`(판정 · 실림 기록과 압축 뒤 알림).

개인 작업 방식을 기준으로 만든 하네스라 필요한 것만 골라 쓰길 권한다.

## 원칙

입구 스킬은 판단 전에 원칙 목차를 읽고, 쓰는 원칙은 원문을 읽는다 — 목록은 [`plugins/claude-harness/docs/principles/INDEX.md`](plugins/claude-harness/docs/principles/INDEX.md).

## 업데이트 · 끄기

```bash
claude plugin marketplace update jtwjs-plugins && claude plugin update claude-harness@jtwjs-plugins   # 업데이트 뒤 대상 레포에서 /harness-init(업그레이드 모드)
claude plugin disable claude-harness@jtwjs-plugins                                                        # 플러그인 전체 끄기
```

한 레포에서만 끄려면 그 레포의 `.claude/harness.json`을 치운다 — 위 「`.claude/harness.json`이 있는 레포에서만 도는 훅」이 멈춘다.

## 더 보기

- 변경 이력: [머지된 PR 목록](https://github.com/jtwjs/claude-harness/pulls?q=is%3Apr+is%3Amerged) · 설계 근거: [`docs/design-notes.md`](docs/design-notes.md)
- 가져온 것: `how` · `no-comments`(+ `comment-hunter`) · `reframe` · `sharpen` · `statechart`는 PStack(MIT)을 고쳐 썼다. 저작권 표기는 각 SKILL.md 끝에 있다.

<details>
<summary>관리자용</summary>

```bash
# 설치되는 것은 plugins/claude-harness/ 뿐이다(.claude-plugin/marketplace.json source). 나머지 폴더는 개발용이다
bash scripts/syntax-check.sh   # 셸 · 파이썬 · JSON 문법 검사(테스트 없음, ADR-072)
bash scripts/local-verify.sh      # PR 전 평소 검증 → 통과하면 머리 커밋에 local-test 체크
scripts/release.sh --dry-run   # 할 일만 보여 준다
scripts/release.sh             # push → 마켓플레이스 · 플러그인 갱신 → 설치본 확인
```

사전 확인(main, 깨끗한 트리, plugin.json · marketplace.json 버전 일치, 로컬 main = 원격 main, 문법 검사(`bash scripts/syntax-check.sh`) 통과)이 하나라도 어긋나면 아무것도 바꾸지 않고 멈춘다.

</details>
