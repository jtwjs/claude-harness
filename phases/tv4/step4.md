# Step 4: real-env-tutorial

## 읽어야 할 파일

- docs/tv4-2026-12-07/PRD.md 「수용 조건」 · DESIGN-DOC.md 「테스트 계획」 · 「8. 상황별 동작」
- plugins/claude-harness/skills/tutorial/SKILL.md (이 글대로 실제로 만든다)

## 의도

- 채우는 수용 조건: AC-1 ~ AC-8 · AC-11 · AC-12를 실제 환경에서 본다. AC-10(v4와 나란히)은 사람이 볼 것의 재료를 만든다. 리뷰 앞 실제 환경 step(하네스 레포 ADR-037)

## 작업

검증 세션이 돈다(구현 세션에 넘기지 않는다). 입력은 지휘가 넘긴 견본 대상 레포 폴더(git 레포 아님)와 제품 재료 사본 폴더다. 두 경로 · 재료 내용 · 결과 HTML은 레포에 적지 않고 커밋하지 않는다(공개 레포). `summary`에도 경로 대신 「견본 대상 레포」 · 「제품 재료 사본 6개」로 쓴다.

1. 시작 전 견본 대상 레포 상태를 남긴다: 파일 수와 가장 늦은 수정 시각(`find <폴더> -type f | wc -l` · `find <폴더> -type f -newer <이 step 시작 표식 파일> | wc -l`이 0인지 끝에 본다)
2. 바뀐 `skills/tutorial/SKILL.md`대로 포트폴리오용 튜토리얼을 만든다. 제품 재료 사본 6개를 같이 준다. 저장은 `learn_path.py new tutorial-<레포 이름>-portfolio`가 낸 경로다
3. 끝난 뒤 1과 같아야 한다(대상 레포는 읽기만)
4. 결과 HTML과 바뀐 explain 학습용 틀(`skills/explain/assets/learn-template.html`의 복사본)을 로컬 서버로 연다(`python3 -m http.server --bind 127.0.0.1`을 저장 폴더에서. 브라우저 확장은 `file://`를 못 연다)
5. 브라우저에서 본다
   - AC-1: 1장 화면 순서 · 2장이 아키텍처 지도 한 화면
   - AC-2: 결정 카드 · 안쪽 동작 화면마다 하나 · 2단. 카드 둘 쌓인 화면 0(`document.querySelectorAll('.slide')`마다 `.dcard` 수 ≤ 1)
   - AC-3: `· 끝` 화면 0 · 장마다 `.ch-foot` 하나 · 「↑ 전체 지도」 누르면 전체 지도 화면
   - AC-4: 전체 지도 화면에 장 흐름 그림 · 한 줄 이야기 · 장 카드 보임, `#map ol.map` 안 보임, 장 카드 눌러 그 장 첫 화면, 왼쪽 지도 칸 행 수 = 장 수 · `input[type=checkbox]` 0
   - AC-5: 띠 셋 · 노드가 띠마다 있음(없으면 「없음」) · 연결 표 행마다 다섯 칸
   - AC-6: 끝 회수 화면 질문 수 = 지도 행 수 · 링크가 그 장으로 감. 기록 없음 질문 모음 항목 수 = 결정 카드 안 `.no-record` 수
   - AC-7: HTML 안 절대 경로 · 홈 경로 0(`grep -cE '/Users/|/home/|~/'`) · 제품 재료 출처에 「레포 밖」 · 표지 가리기 안내에 「레포 밖 재료」
   - AC-8: explain 학습용 틀에서 체크 칸 0 · 층 끝 단추가 도착 표 한 줄을 채움 · 콘솔 오류 0
   - AC-11: 창 폭 860px 이하로 2단 · 큰 지도 · 장 카드가 한 단, 가로 넘침 0(`document.documentElement.scrollWidth <= innerWidth`)
   - AC-12: 아키텍처 지도 · 전체 지도 그림 `data-steps` 없음, 요청 추적 · 1장 「사용자 길」 같은 순서 그림은 → 키로 단계가 자란 뒤 다음 화면
   - 공통: 두 HTML 모두 콘솔 오류 0 · 외부 요청 0
6. 셈: 화면 수 · 장 수 · 결정 카드 수 · 「기록 없음」 수 · `wc -m` 글자 수 · 노드 수(12개 이하) · 「안 읽은 곳」 줄 수. v4 견본의 같은 셈(화면 31 · 장 5)과 나란히 적는다
7. AC-10 재료: 결과 HTML 경로와 v4 견본 경로를 지휘 보고 「사람이 볼 것」에 옮긴다(보고는 세션 메시지라 경로를 써도 된다)

## Acceptance Criteria

- 위 1~7의 명령과 결과를 `summary`에 남긴다. 깨진 것을 찾으면 수정 step을 만든다
- tdd: false · kind: measure — 실행해 보는 step이라 바꿀 파일이 없다

## 검증 절차

1. 검증 세션이 위 작업을 실제로 돌린다.
2. 결과는 `phases/tv4/index.json`의 step 4 `summary`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 만든 HTML · 제품 재료 · 그 경로는 레포에 커밋하지 않는다. 견본 대상 레포 · 재료 폴더에는 쓰지 않는다.
