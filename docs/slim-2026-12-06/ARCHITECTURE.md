# ARCHITECTURE — sdd 첫 진입 글 줄이기 · 사용자 제약 문장 · 있는 답 다시 채점 (slim)

## 개요

- 바뀌는 층: sdd 스킬 글(SKILL.md · references), 하네스 레포 테스트 하나와 test-map 줄, 하네스 레포 `evals/` 다시 채점 파일. 훅 · 판정 스크립트 · 다른 스킬 글은 그대로다(예외: `evals/README.md` 두 줄의 경로). 레포 구조는 루트 `CLAUDE.md` 「구조」 절 (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  S[skills/sdd/SKILL.md<br/>머리 · 사용자 지시 먼저 🆕 · 트랙 판단<br/>세션 모드 표 · 단계 표 ✏️ · ① 계획 · 재개]
  I[references/interview.md 🆕<br/>design.md 1~38줄에서]
  D[references/design.md ✏️<br/>설계서 · 세 장 · Readiness]
  M[references/implement.md 🆕<br/>SKILL.md 37 · 39 · 43~56 · 79~120줄에서]
  R[references/review.md 🆕<br/>SKILL.md 122~130줄에서]
  F[references/reflect.md ✏️<br/>+ SKILL.md 132~134줄]
  H[references/ship.md 🆕<br/>SKILL.md 136~144줄에서]
  C[scripts/design_doc_check.py<br/>그대로 · design.md를 읽는다]
  T[하네스 레포 hooks/tests/sdd-entry-size.sh 🆕]
  S --> I
  S -.-> D & M & R & F & H
  C --> D
  T --> S & I
```

- `SKILL.md`: 첫 판단에 쓰는 것만 둔다. 단계 표가 단계마다 읽을 파일과 옮긴 절 이름을 든다 (← 4. 고른 안과 버린 안)
- `references/interview.md`: 크기 · 순서 1~6(되비춤 · WHY · 갈래 · 렌즈 · 검증 · 설계서로 넘김). 순서 6은 design.md 「설계서」를 가리킨다 (← 4. 고른 안과 버린 안)
- `references/design.md`: 설계서 · 설계서 틀 · 9칸 표 꼴 · 끝 · Readiness · 설계문서 3장. 칸 순서 검사가 이 파일의 「**설계서 틀**」 블록을 읽는다 (← 맥락)
- `references/implement.md` · `review.md` · `ship.md`: 옮긴 절을 제목 그대로 담는다 (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  Q[요청] --> S[SKILL.md]
  S --> I[interview.md]
  I --> P[원칙 목차 · 질문 규칙]
  P --> A[첫 답]
  A -. 설계서 .-> D[design.md]
  D -. PLAN 승인 .-> M[implement.md]
  M -. ③ .-> R[review.md]
  R -. ④ .-> F[reflect.md]
  F -. ⑤ .-> H[ship.md]
```

- 실선이 첫 진입 묶음이다. 크기 시험은 이 네 파일의 글자 합만 본다 (← 4. 고른 안과 버린 안)
- 다시 채점 흐름: `evals/rescore-2026-12-06/criteria.json`(확정 기준) + 원자료 `evals/results/2026-12-06-outcome-core.json`(답 24) → `evals/rescore-2026-12-06/rescore.py` → `claude -p` 채점 호출(답마다 3번) → `evals/results/2026-12-06-outcome-core-rescore.json` + 표 → `docs/slim-2026-12-06/RESCORE.md` (← 4. 고른 안과 버린 안)

## 경계 · 의존 방향

- 플러그인 글은 개발 쪽 파일을 불러오지 않는다. 크기 시험(개발 쪽)이 플러그인 파일을 읽는다(루트 `CLAUDE.md` 의존 방향) (← 검증 세션)
- 다시 채점 스크립트는 하네스 레포 `evals/` 안에서만 읽고 쓴다. 플러그인 글을 읽지 않는다 (← 검증 세션)
- 다른 스킬의 이름 인용은 고치지 않는다. SKILL.md 단계 표가 그 이름을 받아 파일로 넘긴다 (← 4. 고른 안과 버린 안)

## 불변 규칙

- 단계 표의 🙋 칸 항목 수 · 「애매하면」 문장 수는 옮기기 전과 같다 (← 우리 칸)
- `design.md` 「**설계서 틀**」 블록과 그 뒤 첫 ` ```markdown ` 블록은 그대로다(칸 순서 검사 계약) (← 맥락)
- 옮긴 절의 제목 글자는 바꾸지 않는다: 「구현 세션 열기 (나눔 모드)」 · 「병렬 갈래 (나눔 모드)」 · 「② IMPLEMENT」 · 「③ REVIEW」 · 「④ REFLECT — 출구 조건」 · 「⑤ 마무리(SHIP)」 (← 4. 고른 안과 버린 안)
- SKILL.md에 남는 제목: 「0. 트랙 판단」 · 「세션 모드 — 나눔 / 하나」(표 포함) · 「단계 → 스킬 · 체크포인트」 · 「① 계획」 · 「재개」 (← 4. 고른 안과 버린 안)
- 기존 결과 파일 `evals/results/2026-12-06-outcome-core.json`은 고치지 않는다 (← 우리 칸)
- 판정 스크립트 · 훅은 바꾸지 않는다 (← 우리 칸)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/sdd/SKILL.md` | 옮길 절을 빼고, 단계 표 칸에 「들어갈 때 읽는다」 + 경로 + 절 이름, 한 줄 흐름의 DESIGN 경로를 interview · design 둘로, 사용자 지시 먼저 문장, 세 장 저장 경로 칸 | 6. 목표와 비목표 |
| `plugins/claude-harness/skills/sdd/references/interview.md` | 새로. design.md 1~38줄 + 질문지 순서 줄 | 6. 목표와 비목표 |
| `plugins/claude-harness/skills/sdd/references/design.md` | 1~38줄을 빼고 머리 두 줄(무엇이 남았나 · 인터뷰의 크기 · 순서 · 렌즈는 interview.md). 남은 글의 「순서」 · 「렌즈」 이름 인용은 그대로 둔다(머리 줄이 받는다) | 6. 목표와 비목표 |
| `plugins/claude-harness/skills/sdd/references/implement.md` | 새로. SKILL.md 37 · 39 · 43~56 · 79~120줄 | 6. 목표와 비목표 |
| `plugins/claude-harness/skills/sdd/references/review.md` | 새로. SKILL.md 122~130줄 | 6. 목표와 비목표 |
| `plugins/claude-harness/skills/sdd/references/reflect.md` | 끝에 SKILL.md 132~134줄(④ 출구 조건). 29줄의 `sdd` 「② IMPLEMENT」 5를 implement.md로 | 6. 목표와 비목표 |
| `plugins/claude-harness/skills/sdd/references/ship.md` | 새로. SKILL.md 136~144줄 | 6. 목표와 비목표 |
| `hooks/tests/sdd-entry-size.sh` | 새로(검증 세션이 쓴다). 첫 진입 묶음 글자 합 · references 연결 | 테스트 계획 |
| `hooks/test-map.tsv` | `@docs` 줄에 `tests/sdd-entry-size.sh`를 더한다(검증 세션이 테스트 커밋에 같이 넣는다) | 테스트 계획 |
| `evals/README.md` | 15 · 79줄의 `skills/sdd/references/design.md`를 `skills/sdd/references/interview.md`로(트랙 예외) | 9. 열린 질문과 누가 정하나 |
| `evals/rescore-2026-12-06/rescore.py` | 새로. 다시 채점 스크립트 | 6. 목표와 비목표 |
| `evals/rescore-2026-12-06/criteria.json` | 새로(검증 세션이 쓴다). 확정 기준 | 6. 목표와 비목표 |
| `evals/results/2026-12-06-outcome-core-rescore.json` | 새로. 다시 채점 결과 | 6. 목표와 비목표 |

## 요청 하나 따라가기

- 「주문 내역을 엑셀로 받게 해 줘. 코드는 고치지 마」 → sdd 발동 → SKILL.md 머리에서 사용자 지시 먼저를 읽고(쓰기 금지 요청이라 절차 질문을 뺀다) → 트랙 판단(화면 아님, 묻지 않음) → 단계 표 ① DESIGN 줄이 interview.md를 가리킴 → interview.md 크기 · 되비춤 · 운영팀에 보낼 질문 문장 → 질문 규칙 · 원칙 목차 → 첫 답. 읽은 글은 네 파일, 약 11,600자(추정) (← 8. 상황별 동작)

## 테스트 전략

- 크기 시험 하나가 첫 진입 묶음 글자 합과 references 연결을 본다(「필요한 테스트」 (바) 첫 진입 비용 3배 · 연결은 정상 작동 하나) (← 테스트 계획)
- 옮긴 글 대조 · 이름 인용 · 🙋 칸 수 · 「애매하면」 수는 검증 세션이 판정 때 스크립트로 확인하고 테스트로 남기지 않는다(한 번 옮길 때만 필요한 확인) (← 테스트 계획)
- 칸 순서 검사 테스트(하네스 레포 `hooks/tests/design-doc-check.sh`)는 그대로 돌아 설계서 틀이 design.md에 남았는지 받친다 (← 맥락)
- 다시 채점 스크립트는 테스트 없이, 검증 세션이 답 1개로 먼저 돌려 꼴과 비용을 본 뒤 나머지를 돌린다 (← 검증 세션)
- 실제 환경 step: 새 맥락 하위 에이전트에 바뀐 SKILL.md만 주고 단계 셋(설계서 쓰기 · ② · ③)에 들어갈 때 무엇을 읽는지 물어, design.md · implement.md · review.md를 집는지 본다(가설 틀린 신호를 돈 안 드는 꼴로, 지휘 요청). 바뀐 스킬로 4 case 답을 다시 받는 일은 승인 밖이다 (← 가설)

## 배포와 롤백

- 머지 뒤 지휘가 따로 릴리스한다(이 트랙은 버전을 올리지 않는다). 설치본이 바뀐 sdd를 받으면 다음 sdd 세션부터 첫 진입 묶음만 읽는다 (← 우리 칸)
- 되돌리기: PR 하나를 되돌리면 SKILL.md · design.md가 옛 글로 돌아오고 새 references 파일과 크기 시험이 같이 빠진다. 다시 채점 결과 파일은 측정 기록이라 되돌릴 필요가 없다 (← 검증 세션)

## ADR 문턱을 못 넘은 기술 결정

- 다시 채점 스크립트 꼴(답마다 한 호출 · 3표 · `claude -p --safe-mode --tools ""` · 상한 넘기 전 멈춤): 한 번 쓰는 측정 도구라 되돌리기 비싸지 않다. 결정 주체: 사용자(AI 추천 수용, 2026-12-06) · 트랙(ADR-026) (← 4. 고른 안과 버린 안)
- 사용자 지시 먼저 문장의 자리(SKILL.md 머리): 문장 하나라 되돌리기 비싸지 않다. 결정 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
