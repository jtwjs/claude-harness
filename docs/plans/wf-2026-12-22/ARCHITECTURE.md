# ARCHITECTURE: wf 작업 흐름
<!-- 설계서 지문: 맨 앞 글=39a9da2a · 스펙 카드=071b634b · 전체 구조=64aaa7c0 · 가설=3dc6c271 · 간단히=e06dec5f · 한 줄 요약=2b5eed74 · 문제=224ac0c8 · 맥락=dfe868e6 · 고른 안과 버린 안=908c9b52 · 트레이드오프=eb2b201f · 우리 칸=240fefa7 · 자세히=6025240d · 목표와 비목표=f6bb630e · 대안 비교=3f9fe6eb · 상황별 동작=8859bda5 · 테스트 계획=595f8f3e · 열린 질문과 누가 정하나=b47bdbb6 · 아주 자세히=d9d5794a · 상세 설계=311fe64d · 공통 관심사=73f2fd0a · 배포와 롤백=f929941c -->

## 개요

플러그인 글(스킬 · references · 템플릿 · 플러그인 `docs/`)과, 옛 이름을 고칠 개발 쪽 글(레포 `README.md` · `.gitignore` · `dotfiles/.gitignore` · `docs/design-notes.md` · `docs/absorb-log.md`)을 바꾼다. 훅 · 머지 가드 · CI · kit 린트 설정 · 에이전트 글 · 리뷰어 구조 기준은 바꾸지 않는다. (← 우리 칸)

## 계층 배치

```mermaid
flowchart TD
  subgraph 플러그인
    SDD[skills/sdd/SKILL.md]:::changed
    REF[skills/sdd/references/<br/>plan · design-brief · design-critique<br/>design-reconcile · nielsen-heuristics]:::changed
    PROC[docs/procedures.md]:::changed
    SK[다른 스킬<br/>how · request-map · tutorial · ledger-audit<br/>「쓴 원칙」 아홉 파일]:::changed
    TPL[templates/<br/>code-smells.md · CLAUDE.md.tmpl<br/>.claude/README.md · track-brief.md]:::changed
    INIT[skills/harness-init/<br/>SKILL.md · renames.tsv]:::changed
  end
  subgraph 설치한 레포
    RULE[.claude/rules/code-smells.md]
  end
  SDD -->|Read| REF
  SK -->|가리킴| PROC
  INIT -->|깐다 · 고친다| RULE
  TPL --> INIT
  classDef changed fill:#ffe9a8
```

- 플러그인 `skills/sdd/`: 흐름 정본. 단계 글을 모두 references에 둔다. (← 전체 구조)
- 플러그인 `docs/procedures.md`: 둘 이상의 스킬이 읽는 절차. 스킬은 `${CLAUDE_PLUGIN_ROOT}/docs/procedures.md`의 절 이름으로 가리킨다. (← 4. 고른 안과 버린 안)
- 플러그인 `templates/`: init이 프로젝트에 까는 틀. 이 레포 자신의 규칙은 바꾸지 않는다. (← 우리 칸)

## 데이터 흐름

```mermaid
flowchart LR
  A[세션 시작] --> B[CLAUDE.md · 조건 없는 규칙 실림]
  B --> C[code-smells.md 실림]:::changed
  D[압축] --> E[디스크에서 다시 실림]
  E --> C
  F[sdd 단계 진입] --> G[references 글 Read]:::changed
  classDef changed fill:#ffe9a8
```

## 경계 · 의존 방향

- 플러그인 글은 개발 쪽 파일(레포 맨 위 `docs/` · `scripts/` · `evals/`)을 부르지 않는다. 공용 절차 글을 플러그인 `docs/`에 두는 까닭이다. (← 검증 세션)
- 에이전트 글은 바꾸지 않는다. 「증명 규칙」은 `skills/sdd/references/review-criteria.md`에 그대로 둔다. (← 4. 고른 안과 버린 안)

## 상태 관리 규약

해당 없음. 쌓이는 기록이 없다. (← 검증 세션)

## 불변 규칙

- R-1: 훅 · 머지 가드 · CI · kit 린트 설정 · 에이전트 글 · 리뷰어 구조 기준은 바꾸지 않는다. (← 우리 칸)
- R-2: 이 레포 자신의 `CLAUDE.md` · `.claude/rules/`는 바꾸지 않는다. (← 우리 칸)
- R-3: 옮긴 단계 스킬 넷의 옛 이름 · 옛 경로는 쌓기만 하는 기록 · 설계 세트 · renames.tsv 옛 이름 칸 밖에서 0줄이다. (← 테스트 계획)
- R-4: 냄새 목록을 CLAUDE.md 틀에 옮겨 적지 않는다. (← 4. 고른 안과 버린 안)
- R-5: 레포 · PR · 커밋에 사람 이름 · 개인 경로 · 인사이트 출처를 쓰지 않는다. 지시문이 고른 두 낱말도 쓰지 않는다. (← 우리 칸)
- R-6: 스킬 설명의 부르는 주체 문장은 설명 끝에 하나만 둔다. (← 4. 고른 안과 버린 안)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `skills/sdd-plan/SKILL.md` → `skills/sdd/references/plan.md` | 옮기고 frontmatter를 뺀다. 계획 승인 칸 4 · 5를 바꾸고, 회고 규칙 셋 중 계획 몫을 넣는다 | 10. 상세 설계 |
| `skills/design-brief/SKILL.md` → `skills/sdd/references/design-brief.md` | 옮기고 frontmatter를 뺀다 | 10. 상세 설계 |
| `skills/design-critique/SKILL.md` → `skills/sdd/references/design-critique.md` | 옮기고 frontmatter를 뺀다 | 10. 상세 설계 |
| `skills/design-critique/references/nielsen-heuristics.md` → `skills/sdd/references/nielsen-heuristics.md` | 옮긴다(원래 frontmatter가 없는 글) | 10. 상세 설계 |
| `skills/design-reconcile/SKILL.md` → `skills/sdd/references/design-reconcile.md` | 옮기고 frontmatter를 뺀다 | 10. 상세 설계 |
| `skills/sdd/SKILL.md` | 단계 표의 경로를 바꾸고, 「단계로 바로 들어가기」를 「재개」 옆에 둔다 | 8. 상황별 동작 |
| `skills/sdd/references/*.md`(design · flow · interview · implement · review · ship) | 옛 이름을 새 경로로 고친다. implement · ship에 보고 세 칸, review에 「올리기 전 글 시험」 세 줄과 리뷰 몫 규칙 | 테스트 계획 |
| `docs/procedures.md`(플러그인) | 새로 만든다: 「안 읽은 곳 적기」 · 「둘 자리 찾기」 | 4. 고른 안과 버린 안 |
| `skills/how · request-map · tutorial · ledger-audit` | 공용 절차 글을 가리키게 고친다. tutorial은 `assets/tutorial-template.html` 주석도 | 테스트 계획 |
| 「쓴 원칙」 아홉 파일 | 그 줄을 지운다. how 30행의 「`쓴 원칙:` 줄」 기준도 고친다 | 맥락 |
| 스킬 27개 `SKILL.md`(옮긴 넷은 빠져 23개) | 설명 끝에 부르는 주체 한 문장 | 4. 고른 안과 버린 안 |
| `templates/.claude/rules/code-smells.md` | 머리의 `paths:` 줄을 지운다 | 10. 상세 설계 |
| `templates/CLAUDE.md.tmpl` | 35행을 「조건 없는 파일은 늘 실린다」로 맞춘다 | 맥락 |
| `skills/harness-init/SKILL.md` | 211행 냄새 파일 설명 줄을 맞추고, 289행 「`paths:`를 반드시 단다」의 예외에 냄새 파일을 더한다 | 10. 상세 설계 |
| `skills/harness-doctor/SKILL.md` | 「상시 로드량」 합에서 냄새 파일을 빼는 예외 한 줄 | 10. 상세 설계 |
| `evals/trigger/run_trigger.py` · `evals/trigger/README.md` | 플러그인 폴더 옵션을 더한다(주면 그 폴더를 싣고 설치본 claude-harness를 `enabledPlugins` 설정으로 끈다. 세션 시작 기록의 플러그인 목록으로 하나만 실렸는지 본다) | 10. 상세 설계 |
| `skills/harness-init/references/renames.tsv` | 네 줄을 더하고 5 · 15줄의 「지금」 칸을 고친다 | 10. 상세 설계 |
| `templates/.claude/references/track-brief.md` · `skills/conductor/references/doorbell.md` | 보고 칸을 세 칸에 맞춘다 | 9. 열린 질문 4 |
| `templates/.claude/README.md` · 레포 `README.md`(65행 스킬 수 포함) · `.gitignore` · `dotfiles/.gitignore` · `templates/.gitignore.append` · `skills/conductor/references/why.md` · `docs/design-notes.md` | 옛 이름을 고친다 | 9. 열린 질문 6 |
| `skills/absorb/SKILL.md` · `docs/absorb-log.md` · `skills/conductor/references/dispatch.md` | 지시문이 고른 낱말을 빼고 작업 내용만 남긴다 | 6. 목표와 비목표 |
| 발동 재기 결과 · 설명 전후 글 | 레포 밖 스크래치에 원자료, PR 본문에 요약과 전후 표 | 테스트 계획 |
| 버전 파일 셋 | 0.110.0 | 6. 목표와 비목표 |

## 요청 하나 따라가기

사용자가 「시안 평가만 다시 해 줘」라고 한다 → sdd가 「단계로 바로 들어가기」를 본다 → 시안 평가가 읽는 앞 결과(시안)가 있나 본다 → 있으면 `skills/sdd/references/design-critique.md`를 Read로 읽고 그대로 돈다 → 없으면 「시안이 없다」고 알리고 시안 그리기(`design-brief.md`)로 간다. (← 8. 상황별 동작)

## 상세 설계

- 옮긴 글 안의 `${CLAUDE_PLUGIN_ROOT}/skills/<옛 스킬>/SKILL.md` 꼴 경로는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/<새 글>.md`로 바꾼다. `§N` 절 번호는 그대로 둔다. (← 10. 상세 설계)
- sdd SKILL.md의 「단계 스킬은 … 사람만 부르게 닫혀 있어 Skill 도구로 부르면 오류가 난다」 문단은 「단계 글은 references에 있고 Read로 읽는다」로 바꾼다. `CLAUDE_PLUGIN_ROOT` 치환 안내는 references 글에도 같아 남긴다. (← 검증 세션)
- 「단계로 바로 들어가기」의 넷은 계획 · 시안 그리기 · 시안 평가 · 화면 대조다. 앞 결과는 세 장 · 승인된 시안 · 구현 화면 가운데 그 단계가 읽는 것이다. 없으면 무엇이 없는지 알리고 앞 단계로 간다. (← 8. 상황별 동작)
- renames.tsv 새 네 줄: 옛 이름 칸은 `sdd-plan` · `design-brief` · `design-critique` · `design-reconcile`, 「지금」 칸은 설계서 「10. 상세 설계」의 네 글이다. (← 10. 상세 설계)
- 계획 승인 칸의 새 차례: 1 Readiness · 2 범위 · 3 task와 step · 4 이해한 바 세 줄(혼자일 때) · 5 결정 세 묶음(사람이 정할 것 · 설계에 없던 제안 · 스스로 정하고 알리는 기술 선택) · 6 카탈로그 · 7 규칙 판정 어김. 묶음 ① · ②는 추천과 함께 사람(나눔 모드면 지휘)에게 묻고, ③은 알리기만 한다. 같은 목록을 PR 본문 「결정 기록」에 옮긴다. (← 4. 고른 안과 버린 안)
- 완료 보고 세 칸: 확인한 것(돌린 것과 결과를 숫자로) · 못 본 것(아직 확인 못 한 범위) · 다음 관문(사람이 보고 나서야 넘어갈 단계). 구현 끝 메시지와 ⑤ 마무리 보고에 둔다. (← 4. 고른 안과 버린 안)
- 부르는 주체 판정: 모델이 부르는 스킬(`disable-model-invocation` 없음)은 「부르는 쪽은 모델이다.」, 사람만 부르는 스킬은 「부르는 쪽은 사람이다(`/이름`).」, 다른 스킬이 경로로 읽기만 하는 스킬은 「부르는 쪽은 <부모 스킬>이다.」. changeset은 「부르는 쪽은 commit · sdd다.」다. (← 9. 열린 질문 2)

## 공통 관심사

- 보안 · 개인정보: 실측 원자료는 레포 밖 스크래치에 둔다. PR 본문에는 숫자와 지운 출력만 싣는다. 개인 경로 · 세션 id를 지운다. (← 11. 공통 관심사)
- 비용: 발동 240호출(설명이 바뀌는 모델 호출 6스킬 × 20문항 × 1회 × 전후)에 같은 옵션으로 기준 커밋(`adfbd430`)을 재는 전 120호출을 더해, 참고 값 120호출까지 모두 360호출 · 냄새 세션 3(전 1 · 후 1 · 압축 1, 실패 때 1 더). 한 스킬이라도 2문항 넘게 갈리면 그 스킬만 전 · 후 둘 다 3회로 다시 잰다. 3회 평균으로도 2문항 넘게 떨어지면 그 스킬의 주체 문장을 뺀다. (← 우리 칸)
- 운영: 늘 싣는 냄새 파일만큼 설치한 레포의 모든 세션 첫 턴이 는다. AC-5로 잰다. (← 11. 공통 관심사)

## 테스트 전략

새 테스트를 쓰지 않는다(ADR-072). step마다 `tdd: false`. 검사는 문법 검사 · `local-verify.sh` · 옛 이름 검색 · 실측 세션 · 올리기 전 글 시험(본문 절차가 바뀐 절차 글 13개)이다. (← 테스트 계획)

## 배포와 롤백

- 배포: 버전 0.110.0 머지 뒤 설치본이 받는다. 이미 깐 레포는 init · doctor를 돌 때 renames.tsv와 규칙 비교로 바뀐다. (← 12. 배포와 롤백)
- 롤백: 이 PR 하나를 되돌린다. 이미 새 냄새 머리를 고른 레포는 규칙 비교를 다시 돌아야 옛 머리로 간다. (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 공용 절차 글: 되돌리기 싸다(글 다섯 곳). 주체: 검증 세션. (← 4. 고른 안과 버린 안)
- 질문 세 묶음: 계획 승인 칸 하나라 되돌리기 싸다. 주체: 지휘(AI 추천 수용). (← 4. 고른 안과 버린 안)
- 부르는 주체 표기: 설명 끝 한 문장이라 되돌리기 싸다. 주체: 지휘(AI 추천 수용). (← 4. 고른 안과 버린 안)
