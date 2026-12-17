# Step 1: catalog-card-script

## 읽어야 할 파일

- CLAUDE.md, docs/lcd-2026-12-17/{PRD,ARCHITECTURE,ADR}.md, docs/lcd-2026-12-17/DESIGN-DOC.md 「10. 상세 설계」(카드 꼴 · 명령 표 · 출력 JSON)
- `plugins/claude-harness/hooks/lib/conductor.py:19-28` — 설정 경로 규칙(`CLAUDE_CONDUCTOR_CONFIG` 또는 `~/.claude/conductor.json`)과 깨진 설정을 없는 것으로 보는 꼴. 이 파일은 불러오지 않고 같은 규칙을 따른다
- `plugins/claude-harness/scripts/session_open.py` — 같은 폴더의 기존 공용 스크립트(머리 주석 · 사용법 · 종료 코드 꼴)
- `hooks/tests/catalog-card.sh` — 이 step의 테스트(검증 세션이 먼저 커밋한다). 고치지 않는다

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-6 · AC-9 — 카드를 보내기 직전에 기계로 거르고(ADR-066 결정 4), 저장소 세션 이름을 설정에서 읽는다(ADR-066 결정 5)

## 작업

- 새 파일 `plugins/claude-harness/docs/learning-lists.md`: 세 절 `## 기술 카테고리` · `## 문제 분야` · `## source_kind`. 절마다 `- <값>` 줄, 값 뒤 ` — <설명>`은 선택. 값은 아래 그대로(글자 · 가운뎃점 앞뒤 빈칸 포함):
  - 기술 카테고리: `언어 · 런타임` · `프레임워크 · 라이브러리` — FE · BE 꼬리표로 거름(`[프레임워크 · 라이브러리/FE]`) · `저장소` · `실행 환경 · 인프라 · 배포` · `프로토콜 · 형식 · 메시징` · `외부 서비스 · API` · `AI Agent` · `도메인` — 그래픽스 · 3D 등, 도메인별로 안에서 나눔(`[도메인/3D]`) · `구조 패턴` · `알고리즘 · 기법`
  - 문제 분야: `경계` · `데이터` · `상태와 생명주기` · `장애 처리` · `테스트` · `보안` · `성능` · `렌더링` · `화면 배치` · `상호작용` · `빌드와 패키징` · `운영` · `에이전트 지시와 검증` · `디자인 시스템과 컴포넌트` · `측정과 관찰`
  - source_kind: `sdd` · `tutorial` · `request-map` · `ledger-audit`
  - 머리에 한 줄: 목록 밖 값은 카드가 새로 쓸 수 있고 검사가 `new`로 알린다. 키워드는 목록이 없다
- 새 파일 `plugins/claude-harness/scripts/catalog_card.py`(python3 표준 라이브러리만, 실행 권한):
  - `check <파일>` · `check -`(stdin): 글에서 첫째 줄이 `열쇠 `로 시작하는 첫 코드 블록(``` 로 열고 닫음)을 카드로 본다. 없으면 종료 2 · stderr 한 줄(「카드」라는 낱말이 든 이유 한 줄, 예 「카드 없음: 첫 줄이 열쇠 인 코드 블록이 없다」)
  - 목록은 `Path(__file__).resolve().parent.parent / "docs" / "learning-lists.md"`에서 읽는다. 못 읽으면 종료 2
  - 열쇠 줄: `열쇠 ` 뒤를 빈칸으로 나눈 `키=값`. 꼭 있는 키 여덟과 꼴은 DESIGN-DOC 「10. 상세 설계」 열쇠 줄 항목 그대로. 모르는 키는 통과 · 출력에 싣는다
  - 작업 요약: `작업 요약` 줄 다음부터 `목적` 줄 앞까지의 빈 줄 아닌 줄. `source_kind=sdd`면 3줄, 그 밖이면 1 ~ 3줄. 「위와 같」 · 「위 세 줄」 · 「위 요약」이 든 줄이 있으면 걸림
  - 개념 블록: `name` 줄(줄 머리 `name` 뒤 빈칸)이 블록을 연다. 블록마다 `slug` · `tech` · `area` · `keywords` 줄이 꼭 있다. 1 ~ 3개. `slug`는 `^[a-z0-9]+(-[a-z0-9]+)*$`. `tech`는 `, `로 나눈 항목마다 `^(.+?) \[(.+)\]$`, 카테고리는 대괄호 안 전체(꼬리표 포함), 목록 대조는 `/` 앞만. `area` · `keywords`는 `,`로 나눠 앞뒤 빈칸을 뗀 값 1개 이상
  - 「내 한 줄」: `내 한 줄` 줄이 있어야 하고 그 줄 뒤 글(같은 줄 칸 이름 뒤 · 다음 줄들)이 없어야 한다
  - 종료 0: stdout에 JSON 하나(`ensure_ascii=False`). 키: 열쇠 키 전부 · `summary`(줄 목록) · `concepts`(개념마다 `name` · `slug` · `tech`(이름 목록) · `category`(같은 차례 카테고리 목록) · `area` · `keywords`) · `new`(`source_kind` · `category` · `area` 각 목록, 목록 밖 값)
  - 종료 1: 걸린 것마다 stdout에 `card: <무엇>` 한 줄. 무엇에 걸린 키 이름 · 칸 이름(`model` · `repo` · `source_kind` · `작업 요약` · `내 한 줄` 등)을 글자 그대로 넣는다. 걸린 것을 다 모아 한 번에 낸다
  - `to`: 설정 파일(`CLAUDE_CONDUCTOR_CONFIG` 또는 `~/.claude/conductor.json`)의 `secondBrain.session`(빈칸 뗀 글자)을 stdout 한 줄로 내고 종료 0. 파일 없음 · JSON 깨짐 · 칸 없음 · 문자열 아님 · 빈 값이면 stderr 이유 한 줄과 종료 1
  - 그 밖 인자는 사용법 한 줄을 stderr에 내고 종료 2
  - 파일을 쓰지 않는다. 네트워크 · git을 부르지 않는다
- 고정 규칙: 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다(레포 CLAUDE.md 「구조」 — 「플러그인의 훅과 스크립트는 개발 쪽 파일을 불러오지 않는다(import · source)」). `hooks/lib/conductor.py`도 불러오지 않는다(ADR-066, ARCHITECTURE 「경계 · 의존 방향」)
- 가린 샘플(테스트가 쓰는 꼴과 같다):

  ````text
  보고 앞 글
  ```text
  열쇠 source_kind=sdd repo=acme/widget pr=12 issue=- session=widget-abc-verify date=2026-12-17 harness=0.78.0 model=model-x
  작업 요약
  무엇: 위젯 저장을 바꿨다
  왜: 저장이 두 번 됐다
  위험: 낮음 · 사람이 볼 것 0개
  목적 저장을 한 번만
  name      멱등 저장
  slug      idempotent-write
  tech      PostgreSQL [저장소], React [프레임워크 · 라이브러리/FE]
  area      데이터, 장애 처리
  keywords  upsert, 중복 요청
  쉬운 말    같은 요청을 두 번 받아도 한 번만 저장
  새로 알게 된 것 없음
  시행착오 없음
  내 한 줄
  ```
  보고 뒤 글
  ````

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`: 없음(이 레포는 비어 있다)
- `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 step 테스트 묶음은 `tests/catalog-card.sh`
- 엣지 5축(테스트 이름은 `hooks/tests/catalog-card.sh`의 ok 이름):
  - 빈 값·경계: `cc-analysis-card-dash-pass`(pr · issue `-`, 작업 요약 한 줄) · `cc-to-no-setting`
  - 비정상 입력: `cc-repo-no-owner` · `cc-missing-key-model` · `cc-missing-source-kind` · `cc-no-card-exit2`
  - 실패 경로: `cc-summary-same-as-above` · `cc-my-line-filled`
  - 상태 전이: 해당 없음: 상태가 없는 읽기 전용 스크립트
  - 동시성: 해당 없음: 파일을 쓰지 않는다
  - 정상: `cc-valid-card-json` · `cc-unknown-source-kind-new` · `cc-to-reads-setting`

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다(`python3 -m py_compile`).
2. 아키텍처 체크리스트 대조 — `docs/lcd-2026-12-17/ARCHITECTURE.md`의 경계 규칙, 짝 테스트 존재.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lcd/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step에서 스킬 글 · `learning-level.md`는 고치지 않는다(step 2).
