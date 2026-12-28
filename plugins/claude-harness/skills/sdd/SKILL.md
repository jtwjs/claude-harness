---
name: sdd
description: 새 기능을 만들거나 버그를 고쳐 달라는 말("~기능 추가해줘"·"~버그 고쳐줘"·"과제로 잡아 진행하자", PRD 없는 막연한 과제 포함)에 코드·git을 보기 전에 먼저 부른다 — 계획 → 구현 → 리뷰 → 회고 → 마무리를 잇고 사람 체크포인트에서만 멈춘다. 단순 수정·개념 질문은 아니다. 부르는 쪽은 모델이다.
disable-model-invocation: false
---

SDD 단계를 순서대로 이어 진행하는 오케스트레이터. 각 단계를 해당 스킬/에이전트/참조 문서에 위임하고, **위임 구간은 자동으로 진행하되 사람 체크포인트에서만 멈춘다.** (단계 하나만 하려면 「단계로 바로 들어가기」.)

범위: 새 기능 · 버그 수정을 ① 계획부터 ⑤ 마무리까지 잇는다. 단순 수정 · 개념 질문은 맡지 않는다. 보고 형식은 step 사이 한 줄(「② IMPLEMENT」)과 ⑤ 마무리 보고, 재시도 상한은 「② IMPLEMENT」, 애매할 때 기본값은 멈추고 묻는 것이다.

**원칙**: 판단 전에 `${CLAUDE_PLUGIN_ROOT}/docs/principles/INDEX.md`를 보고, 쓰는 원칙은 원문을 읽는다.

**사용자 지시가 먼저다**: 사용자 지시가 이 스킬의 절차보다 앞선다. 결과물의 내용도 사용자가 할 일도 안 바뀌는 절차는 AI가 정하고, 했다고만 말한다. 새 지시가 승인된 설계나 계획과 어긋나면, 따르기 전에 어긋난 두 곳을 보이고 어느 쪽으로 갈지 묻는다. 지휘 없이 혼자 도는 세션도 같다. 트랙 세션이면 되묻는 곳은 공통 글(`${CLAUDE_PLUGIN_ROOT}/docs/track-common.md`) 「진행 방식」을 따른다. 스킬이 정한 질문(크기 · 트랙 · 참고 자료 · 🙋)은 평소 그대로 묻는다. 사용자에게 보이는 답에는 내부 이름(절 이름 · 단계 번호 · 스크립트 이름 · 라벨)을 쓰지 않는다. 세션 사이 메시지 · 레포 문서 · 단계 표와 참고 문서가 정한 보고 형식(재개 현황 · Readiness 표 · 마무리 보고)은 이 줄 밖이다. 사용자가 파일 쓰기나 명령 실행을 막았으면, 절차 질문(크기 · 트랙 · 참고 자료 · 저장 경로)을 빼고 하지 못한 절차를 「원래라면」으로 적지 않는다. 다른 사람만 아는 빈칸은 그 사람에게 바로 보낼 질문 문장으로 쓴다.

> **한 줄 흐름**
> **코어 트랙** — ① 계획: DESIGN(`references/interview.md` 인터뷰 — 왜부터 캐물어 → `references/design.md` 설계서 → 🙋 설계 확정 → PRD·ARCHITECTURE·ADR → 시작 관문 → 카탈로그(`design` 카드) → Readiness 채점) → PLAN(계획 글 분해 · 빈칸은 그 자리에서 → 규칙 판정 → 🙋 계획 승인) → ② **IMPLEMENT(step마다 테스트 먼저 → 구현 → 판정 스크립트 둘)** → ③ 규칙 판정(어김을 고쳤으면 리뷰 끝에 그 규칙만 다시 판정) → 체크리스트 → 새 세션 리뷰(`code-reviewer` · `design-reviewer`) → ④ REFLECT(회고 1장 → 하네스 되돌림 → 지식 정리) → ⑤ 마무리(세 줄 요약 → `changeset` → `commit` → 보고에 올릴 것과 PR에 옮길 안 고친 지적 뽑기 → 🙋 마무리 → `phases/`를 지우는 커밋 → `pr-write` → 설계 세트를 PR에서 확인 · 지우는 커밋 → 카탈로그(`review` · `retro` 카드) → 올릴 것 보내기(혼자이고 지식 저장소가 있을 때만))
> **디자인 트랙** — 위 흐름에 셋이 끼어든다: DESIGN에 시안 그리기 글(→ 레포 캔버스에 시안) → 시안 평가 글(시안 평가 루프), REVIEW에 화면 대조 글. PLAN은 계획 글이 레포 캔버스를 읽는다

```mermaid
flowchart LR
  D[설계] --> D1{{🙋 설계 확정}} --> P[계획] --> J1[규칙 판정] --> P1{{🙋 계획 승인}} --> I[구현] --> J2["규칙 판정(어김을 고쳤으면 리뷰 끝에 그 규칙만 다시 판정)"] --> V[리뷰] --> F[회고] --> S{{🙋 마무리}} --> PR[PR]
  D1 --> C1([카탈로그: design 카드])
  PR --> C2([카탈로그: review · retro 카드])
```

🙋는 혼자 도는 세션이 멈추는 곳이다. 나눔 모드는 아래 단계 표를 따른다. 단계마다 만드는 쪽과 읽는 쪽은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/flow.md`에 있다. 흐름을 고칠 때만 읽는다.

## 0. 트랙 판단

**사용자에게 보이는 화면을 만들거나 고치는 작업인가?**

| 답 | 트랙 | 무엇이 달라지나 |
|---|---|---|
| 예 (UI·화면. 크기가 「작다」면 뺀다) | **디자인 트랙** | DESIGN에 시안 그리기 글 → 시안 평가 글, REVIEW에 화면 대조 글 **세 글**. PLAN은 계획 글 §3-b가 레포 캔버스를 읽는다 |
| 아니오 | **코어 트랙** | 아래 5단계 그대로 |

애매하면 묻는다. 서버 내부 로직이어도 **운영 화면·대시보드가 딸려 오면 디자인 트랙**이다.

병렬 트랙(worktree 세션 2개 이상)이면 지휘 세션 하나는 `conductor`로 돈다. 트랙 세션은 아래 두 모드 중 하나로 이 흐름을 돈다.

### 세션 모드 — 나눔 / 하나

플러그인 낱말(트랙 worktree · 세 장 · 설계 세트 등)의 뜻은 `${CLAUDE_PLUGIN_ROOT}/docs/terms.md`에 있다. 이 스킬의 참조 글에서 모르는 낱말이 나오면 그 장을 연다.

| 모드 | 언제 | 누가 무엇을 |
|---|---|---|
| 나눔 | 지휘가 검증 세션을 연 트랙. 구현 세션은 검증 세션이 연다 | 검증 세션: 설계서부터 ① 계획 · ③ REVIEW · ④ REFLECT · ⑤ 마무리 + step마다 테스트 + 구현 세션을 열고 닫는다. 구현 세션: ② IMPLEMENT의 구현만. 테스트는 실행하지 않는다 |
| 하나 | 지휘 없이 혼자 도는 작업 · 지휘가 세션 하나로 맡긴 작은 일 | 한 세션이 ①~⑤를 이 흐름 그대로. 크기가 「작다」면 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md` 「작은 일의 길」대로 |

나눔 모드의 차례 · 테스트 실행 경계 · 병렬 갈래 · 구현 세션 열기는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md`에 있다.

나눔 모드의 검증 세션은 사용자에게 직접 묻지 않는다. 허락만 예외다(`conductor` §1 「트랙이 직접 묻는 허락」). 사용자가 이 세션에 직접 친 지시가 앞서 정한 것과 어긋나 되묻는 것도 예외다(공통 글 「진행 방식」). 질문은 설계서 「9. 열린 질문」 표에 적어 지휘에 보고한다. 구현 세션은 세션을 열지 않는다.

## 단계 → 스킬 · 체크포인트 (🤖 자동 위임 / 🙋 여기서만 승인 대기)

단계 글은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/`에 있고 Read로 읽어 그대로 따른다. 경로로 읽은 단계 글 본문의 `CLAUDE_PLUGIN_ROOT` 변수 자리는 치환되지 않고 셸에도 그 변수가 없다. 읽을 문서는 `claude-harness root` 출력으로 바꿔 읽는다. 스크립트 줄은 이미 `$(claude-harness root)`를 거친다. `commit` · `pr-write`는 Skill 도구로 부른다.

| 단계 | 맡는 것 | 🙋 체크포인트 |
|---|---|---|
| ① 계획 · DESIGN | 들어갈 때 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md`를 읽고 그 순서대로 묻는다. 설계서를 쓸 때 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design.md`를 읽는다. `docs/plans/<기능-날짜>/`에 PRD·ARCHITECTURE·ADR이 없거나 과제가 막연하면 **그 두 파일의 절차대로** 만든다. 세 장이 이미 있으면 Readiness만 돈다. 나눔 모드도 같은 절차를 검증 세션이 돈다. 설계서는 `docs/plans/<기능-날짜>/DESIGN-DOC.md`에 처음부터 쓴다. 🎨 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-brief.md` → 레포 캔버스에 시안 → `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-critique.md` | **🙋 설계 확정**: 설계서 검수와 최종본 승인을 한 번에 받는다. 세 장 저장 경로는 따로 묻지 않고 같은 화면에 추천 경로로 보인다 · 🎨 브리프 승인 · 🎨 critique 결정 질문(회차당 ≤5) · 🎨 시안 `verdict`. 나눔 모드: 설계서 9칸 질문 · 최종본 승인은 지휘를 거쳐 사용자. Readiness ❌는 지휘 확인 |
| ① 계획 · PLAN | 들어갈 때 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/plan.md`를 읽고 따른다 — step 분해와 step마다 `tdd` 판정. step의 `⚠️`·`TBD`는 §2가 그 자리에서 캐묻는다. 세 장이 이미 있어 PLAN만 필요하면 바로 부른다. 승인 앞에 규칙 판정(계획)을 한 번 부른다. 🎨 §3-b가 캔버스 작업 탭을 읽는다 | **🙋 계획 승인**: Readiness 채점 결과 · 범위 · step 계획(미해결 `⚠️` 0개) · 이해한 바 세 줄(혼자일 때) · 결정 세 묶음(사람이 정할 것 · 설계에 없던 제안 · 스스로 정하고 알리는 기술 선택) · `design` 카드의 결과 줄을 한 번에 보인다 · 🎨 DS 신규 컴포넌트 승인. 나눔 모드: step 계획은 지휘 확인(사람 아님) |
| ② IMPLEMENT 🤖 | 들어갈 때 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md`를 읽고, 나눔 모드면 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/split-mode.md`(「구현 세션 열기」 · 「병렬 갈래」)도 읽는다. 나눔 모드 구현 세션은 시작할 때 둘 다 읽는다. 앞 파일의 「② IMPLEMENT」 절 순서대로 step마다 테스트 먼저 → 구현 → 판정 스크립트 둘. 나눔 모드는 테스트 · 판정을 검증 세션이, 구현을 구현 세션이 쓴다 | 없음. 나눔 모드: 구현 세션이 막힘을 알림(검증 세션 재판정이 먼저, 그래도 갈리면 사람) |
| ③ REVIEW | 들어갈 때 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md`를 읽고 그 순서대로 돈다: 규칙 판정(구현)(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/rule-judgment.md`. 어김을 고쳤으면 리뷰 끝에 그 규칙만 다시 판정) → 🎨 화면 대조(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-reconcile.md`) → 「체크리스트」 → 「새 세션 리뷰」 🤖(무엇을 부를지는 스크립트가 바뀐 종류로 정한다. 두 모드가 같다). | 없음. 리뷰 결과는 마무리에서 보인다 · 🎨 reconcile 통과 판정(「화면」 탭 반영) · 🎨 접근성 때문에 승인받은 모양을 바꿀 때 |
| ④ REFLECT | 들어갈 때(커밋 전, 사람이 자리에 있을 때) `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/reflect.md`를 읽고 그 순서대로 돈다. 출구 조건(「④ REFLECT — 출구 조건」)도 그 파일에 있다 | 없음. 규칙 후보 · 장치 제안 · 승격 후보 · 출구 조건은 마무리에서 보인다. 나눔 모드: 규칙 후보 · 출구 조건은 지휘 보고에 싣고, harness-gaps 승격과 장치 제안만 지휘에 결정 요청 |
| ⑤ 마무리(SHIP) | 들어갈 때 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md`(「⑤ 마무리(SHIP)」)를 읽고 세 줄 요약 → `${CLAUDE_PLUGIN_ROOT}/skills/changeset/SKILL.md`(릴리스 도구가 있고 사용자 영향 시) → `commit` → 보고에 올릴 것과 PR에 옮길 안 고친 지적 뽑기 → (세션 하나 모드면 마무리 멈춤) → `phases/`를 지우는 커밋 → `pr-write` → 설계 세트를 PR에서 확인 · 지우는 커밋 → 카탈로그(`review` · `retro` 카드) → 올릴 것 보내기(혼자이고 지식 저장소가 있을 때만) | **🙋 마무리**: 리뷰 결과 · 회고 초안 · PR 글을 push하기 전에 한 번에 보인다. 나눔 모드: 없음 |

세션 하나 모드는 설계 확정 · 계획 승인 · 마무리 세 곳에서만 멈춘다(🎨 제외). 크기가 「작다」면 이 세 곳에서 멈추지 않는다. 예외로 그때 바로 멈추는 것은 셋이다: 파괴적인 변경 · 같은 판정의 두 번 실패 · 리뷰 3회차 뒤 남은 지적. 이 예외는 나눔 모드에도 같다. 빈칸을 묻는 질문 · 어긋난 지시를 되묻는 질문 · 의도 카드는 멈춤으로 세지 않는다. 머지는 사용자가 따로 정한다.

이 표와 예외 밖에서 멈췄다면 스킬 쪽이 틀린 것이다 — 표에 넣거나 스킬을 고친다.

### 단계의 시작과 끝

흐름을 이끄는 세션이 단계마다 시작할 때와 끝날 때 대화에 한 줄씩 쓴다. 나눔 모드면 검증 세션만 쓴다. 다른 글과 섞지 않고 단독 줄로 쓴다.

```
단계 시작: <단계> · <작업 이름>
단계 끝: <단계> · <작업 이름>
```

- 단계 이름은 여섯이다: 설계 · 계획 · 구현 · 리뷰 · 회고 · 마무리
- 세션이 바뀌거나 대화가 요약된 뒤 이어 가면 시작 줄 끝에 ` · 이어서`를 붙인다. 대화가 요약된 뒤에는 훅(`stage-reread`)이 마지막 단계 줄로 다시 읽을 글을 정하니, 단계가 바뀌면 줄을 바로 쓴다

단계마다 아래가 맞을 때만 `단계 끝:` 줄을 쓴다.

| 단계 | 완료 기준 |
|---|---|
| 설계 | 설계서 최종본이 승인됐고, 세 장을 쓴 뒤 구현 시작 관문(`gate.py`)이 종료 0이고, Readiness 채점에 ❌가 없거나 남긴 까닭이 적혀 있다. 크기가 「작다」면 수용 조건을 적어 보인 것으로 끝나고, 뒤의 단계 줄은 쓰지 않는다 |
| 계획 | 계획이 승인됐고, step 파일의 미해결 `⚠️`가 0개다 |
| 구현 | 모든 step의 `status`가 `completed`다 |
| 리뷰 | `references/review.md`가 부르라고 한 리뷰가 다 끝났고, 고치지 않은 🔴 · 🟡 · 확인 필요마다 사람의 답이나 안 고친 이유가 적혀 있다 |
| 회고 | `references/reflect.md` 「④ REFLECT — 출구 조건」이 맞는다 |
| 마무리 | PR이 열렸고, 지운 설계 세트가 세트를 지운 커밋의 메시지에 적은 sha에서 읽히고, 마무리 보고를 냈다. 지울 세트가 없으면 가운데 것은 보지 않는다. `references/ship.md` 「지우지 않고 알리는 때」에 걸렸으면 그 까닭을 마무리 보고에 적은 것으로 가운데 것을 채운다. 원격이나 PR을 안 쓰는 레포면 PR도 보지 않는다 |

### ① 계획

DESIGN과 PLAN은 한 단계지만 게이트가 둘이다 — 묻는 것이 다르다("무엇을 왜"가 굳었나 / "어떻게 쪼갰나").
🔴 **절차를 건너뛰고 세 장을 바로 쓰지 않는다** — 질문 규칙(`${CLAUDE_PLUGIN_ROOT}/docs/principles/ask-questions.md`)과 Readiness가 빠진다.
⚠️ PRD의 **수용 조건**이 각 step의 **먼저 쓰는 테스트**의 입력이다. 여기가 비면 뒤가 전부 빈다.

## 단계로 바로 들어가기

사람이 단계 하나만 하자고 하면(설계 · 계획 · 리뷰 · 시안 그리기 · 시안 평가 · 화면 대조) 처음부터 돌지 않고 그 단계 글부터 Read로 읽는다.

| 단계 | 읽을 글 | 그 단계가 읽는 앞 결과 |
|---|---|---|
| 설계 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md`, 이어서 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design.md` | 없음. 받은 요청에서 시작한다 |
| 계획 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/plan.md` | 세 장(PRD · ARCHITECTURE · ADR) |
| 리뷰 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` | 커밋한 변경. 세 장은 있으면 읽는다 |
| 시안 그리기 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-brief.md` | 세 장 |
| 시안 평가 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-critique.md` | 시안(레포 캔버스) |
| 화면 대조 | `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-reconcile.md` | 승인된 시안과 구현 화면 |

- 설계만 시켰으면 위 「단계의 시작과 끝」의 설계 완료 기준에서 Readiness 채점 결과(크기가 「작다」면 수용 조건)를 보고하고 멈춘다. 계획으로 넘어가지 않는다
- 리뷰만 시켰으면 지적을 보고하고 멈춘다. 고치기 · 커밋 · push는 사용자가 시켰을 때만 한다. 커밋하지 않은 변경이 있으면 리뷰 스크립트가 멈추니, 커밋해도 되는지 먼저 묻는다. 커밋하지 말라면 새 세션 리뷰는 부르지 않고 체크리스트만 돌린 뒤, 안 부른 까닭을 보고에 적는다. push하지 않으면 `review.md` 「push를 마무리 멈춤 뒤에 하는 때」처럼 한 번만 부른다. 안 고친 이유에는 「리뷰만 시킴」(가린 보안 지적이면 `"안 고침"`)을 쓰고, 보고하면 리뷰가 끝난 것이다. PR 본문이나 회고 초안에 적으라는 결과도 보고에 적고, 올리기 전 글 시험은 하지 않는다. 세 장이 없어도 리뷰한다. 그때 체크리스트에서 세 장과 견주는 축은 「해당 없음: 설계 문서 없음」으로 적고 리뷰어에게 넘기는 `CHECKED`에서는 빼고, `phases/`가 없으면 회차 기록 대신 보고에 적는다
- 리뷰 말고는, 앞 결과가 없으면 무엇이 없는지 한 줄로 알리고 앞 단계로 간다. 관문(설계 확정 · 계획 승인)은 건너뛰지 않는다
- 단계가 애매하면 묻는다

## 재개

중단 지점(`phases/{task}/index.json`의 step status와 마지막 테스트 커밋)을 읽고 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md` 「② IMPLEMENT」의 그 자리부터 잇는다. 디버깅이 필요하면 `root-cause-debugger`. 원인이 확정되면 그 원인 한 줄이 ④ REFLECT 회고의 「막힌 지점」 첫 줄이 된다. 출력의 「들여온 변경의 리뷰」 줄도 그 원인 줄 바로 아래에 그대로 옮긴다.

이어 가기 전에 현황을 **recall 출력 계약**으로 낸다: 요약 ≤5줄 · step마다 상태 태그(`index.json`의 status 그대로) · 반복 문제 ≤5(같은 판정 실패가 되풀이된 것) · 다음 수 1개.
