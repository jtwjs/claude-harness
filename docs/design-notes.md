# 설계 노트

이 플러그인이 왜 이렇게 생겼는지의 결론만 적는다. 긴 설계 로그(실측·판정 이력)는 레포 밖에 둔다.

## 1. 추측으로 채우지 않는다

- `harness-init`은 명령을 **실제로 돌려서 통과한 것만** `harness.json.verify`에 적는다. 실패한 후보는 뺀다. 이 하네스의 유일한 실패 모드는 "돌지 않는 명령을 적는 것"이다.
- 빈칸은 비워 두지 않고 **이름으로 남긴다** — `ci.test: "deferred"`, `tdd.enabled: false`, `release.tool: null`. 비었다는 사실을 말하지 않으면 조용히 죽는다.
- 스택은 빌드 파일로만 판정한다. 없으면 묻는다.

## 2. 컨텍스트 3층

| 층 | 로드 | 크기 |
|---|---|---|
| `CLAUDE.md` | 매 세션 | ~40줄. CRITICAL + 링크만 |
| `.claude/rules/*.md` | 그 파일을 열 때만(`paths:` 필수) | 상한 없음. 설명은 `references/`에 둔다 |
| `.claude/references/*.md` | rules의 트리거로 직접 열 때만 | 길어도 된다(평소 0) |

판정 한 줄: **"이걸 안 읽고 코드를 쓰면 규칙을 어기게 되나?"** → 예면 `rules/`, 아니오면 `references/`. 폴더별 하위 `CLAUDE.md` 대신 `paths:` glob을 쓴다(코드가 import하지 않는 폴더만 예외).

## 3. 로드 예산

- `paths:` 없는 rules 합계 ≈10KB — `harness-doctor` 검사 5가 잰다. `paths:`는 빈도를 줄이지 크기를 줄이지 않는다.
- 플러그인 상시 비용은 **컴포넌트(스킬·에이전트)당 ≤180토큰**. 상시 비용을 키우는 것은 본문이 아니라 **`description` 길이뿐**이다. 스킬 하나는 공짜가 아니다 — 한 줄로 끝나는 규칙을 스킬로 만들지 않는다.
- 쉬는 스킬을 로드 경로 밖에 모아 두는 폴더(옛 `incubator/`)는 두지 않는다 — 비어 있는 채로 구조 설명에 자리만 차지했다(나간 것: `design-*` 셋은 `skills/`로, `brain-recall`은 전역 CLAUDE.md가 같은 일을 해서 삭제). 쉬는 스킬은 지우고 되살릴 때 git 이력에서 꺼내며, 그때 부르는 쪽(주로 `sdd`)에 호출 지점을 같이 넣는다.
- 지금 값은 `scripts/release.sh`가 릴리스 끝에 내고, 180토큰을 넘는 것은 `harness-doctor` 검사 5가 알린다. 여기에 값을 옮겨 적지 않는다.

## 4. RED → GREEN

- SDD의 RED/GREEN 판정은 검증 세션이 한다(ADR-028) — 테스트 커밋 직전 실행이 **실패해야** 하고(처음부터 초록이면 잡는 것이 없다), 그 뒤 테스트 파일 무변경(`tests_unchanged.py`) · 테스트 통과(`tests_pass.py`)는 스크립트가 종료 코드로 본다. 정본 `sdd` 「② IMPLEMENT」
- `test-writer`(구현 파일을 열지 않고 실패 테스트)·`feature-builder`(테스트 파일을 고치지 않고 통과)는 수동 TDD 도구다. 사람이 엄격한 분리를 원할 때와 REVIEW의 작은 수정에 쓴다.
- 모든 step에 테스트가 붙지는 않는다. 계획 글이 step마다 `tdd: true|false`를 판정하고 `false`면 이유를 적는다.
- 모델 배정: 탐색·판정 에이전트(`test-writer`·`code-reviewer`·`root-cause-debugger`)는 상위 모델, `feature-builder`는 정해진 것을 만드는 일이라 기본 모델. 올리는 근거는 느낌이 아니라 판정에서 거듭 실패한 기록이다.

## 5. 계획은 한 단계, 게이트는 둘

① 계획 = DESIGN → PLAN 한 단계, 게이트 둘(0.22.0, 2026-10-16). DESIGN 절차(인터뷰 → 세 장 → Readiness)는 `plugins/claude-harness/skills/sdd/references/design.md`로 sdd에 내장했다 — 별도 스킬(`why-plan`, 2026-10-11 `grilling`+`why-logictree` 합침)은 30일 sdd 세션 8건 중 호출 0이었고 sdd가 PRD를 인라인으로 썼다. 호출 한 단계를 없애고 절차를 sdd가 직접 읽는다. 범용 부분(WHY·3질문·로직트리·So What/Why So·질문 규칙 정본)은 `why` 스킬로 — 파일을 쓰지 않고 이유·근거만 본다. step 승인 직전의 빈칸은 계획 글 §2가 같은 질문 규칙으로 그 자리에서 캐묻는다(옛 재호출 경로는 실사용 0건이었고, DESIGN이 PLAN 산출물을 고치는 교차를 만들었다). DESIGN·PLAN을 **스킬 하나로 합치지 않은** 근거: 계획 글 단독 호출(30일 37회 vs DESIGN 2회 — PRD가 있는 기능에 step만 추가하는 경우가 대부분) · 게이트가 묻는 것이 다름(Readiness "무엇을 왜가 굳었나" / step 승인 "어떻게 쪼갰나", 디자인 트랙 브리프→시안 승인이 그 사이) · 한 텍스트에 인터뷰와 분해가 같이 있으면 모델이 분해로 서두른다(sdd 인라인 PRD가 그 증거). 결정 주체: 사람(단계는 묶고 스킬·게이트는 둘 · why 분리).

## 7. 코드 뼈대와 AI 환경을 나눈다

- AI 환경(규칙·훅·검증 명령·CI 게이트)의 정본은 이 플러그인의 **스택 팩**(`plugins/claude-harness/templates/stacks/`).
- 코드 뼈대는 이 레포 `kits/`(2026-12 stack-kits에서 옮김, ADR-071) — kit마다 CI로 스스로 초록이어야 한다. 플러그인 캐시 안의 템플릿은 빌드·의존성 갱신을 검증할 수 없어서다.
- 둘은 `project-new`가 잇는다. kit에는 `.claude/`를 넣지 않는다 — 정본이 둘이면 버전이 어긋난다.
- 팩 규칙은 kit에서 **실측한 것**으로 쓴다(예: springdoc 3.x는 Kotlin non-null을 `required`로 옮기지 않는다).

## 8. 플러그인을 나누는 기준

BE/FE 전용 플러그인을 따로 두지 않는다. 절차 스킬은 스택과 무관하게 공통이고 템플릿은 상시 비용이 0이다. 나누는 신호는 **다른 사람이 설치하겠다고 할 때**이고, 그때 팩이 디렉터리 단위라 `git mv` 한 번이면 된다.
