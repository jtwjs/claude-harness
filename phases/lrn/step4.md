# Step 4: live-learn-html

## 읽어야 할 파일

- CLAUDE.md, docs/lrn-2026-12-06/{PRD,ARCHITECTURE,ADR}.md
- plugins/claude-harness/skills/explain/SKILL.md 「학습용」 절 · references/learn-look.md · assets/learn-template.html (step 1~3 결과)
- plugins/claude-harness/skills/sdd/scripts/gate.py (예시 학습용 대상)

## 의도

- 채우는 수용 조건: AC-1 ~ AC-7 · AC-10 · AC-11을 실제 브라우저 화면으로 본다(하네스 레포 ADR-037(리뷰 앞에 실제 환경 step)). AC-8 · AC-9는 앞 step AC 명령이 덮는다

## 작업

검증 세션이 돈다(구현 세션에 넘기지 않는다). 바꿀 파일이 없다. 실행한 명령과 결과를 `summary`에 남긴다.

1. 임시 폴더를 만든다(`mktemp -d`). 그 폴더를 저장 폴더로 쓰는 설정 파일을 두고 `CLAUDE_EXPLAIN_LEARN_CONFIG`로 가리킨다. 사용자의 실제 학습 폴더에 쓰지 않는다
2. 고친 `SKILL.md` 학습용 절을 그대로 따라 `gate.py` 학습용 HTML 하나를 만든다. 저장 경로는 `learn_path.py new <slug>`가 낸 경로다
3. 같은 파일에서 퀴즈 칸 · 결과 줄 · 지도 체크 칸 · 도착 표를 뺀 사본을 하나 만든다(AC-11)
4. 헤드리스 크롬으로 파일을 그대로 연다(`file://`, 서버 없음). 움직임 줄이기를 켜고 화면을 찍는다
   - 1280×900: 첫 장(표지) · 전체 지도 · 도착 표 · 층마다 그림 카드 장 · 원리 층 그림 카드 단계 1부터 끝까지 · 고장 단계 · 체크포인트를 누른 뒤 · 퀴즈를 하나 틀리게 푼 뒤 해설과 그림 보기 · 퀴즈로 돌아가기 · 전체 보기 · 결과 줄
   - 390 폭: 첫 장 · 원리 층 그림 카드 장 · 가로 넘침 수(`scrollWidth > clientWidth`인 요소 수)
   - → 키로 넘겨 그림이 먼저 자라고 다 자란 뒤 다음 장으로 가는지 본다
5. 콘솔 오류 수를 센다: 원본과 사본 둘 다. 사본은 장을 끝까지 넘기며 센다
6. 외부 요청 0을 본다: 파일 안 `http` 자원 줄 수(`src` · `href` · `@import` · `url(`)
7. 층마다 그림 카드 수를 센다(비포 0개와 견준다)
8. 찍은 화면은 임시 폴더에 둔다. 레포에 넣지 않는다. 실패를 찾으면 수정 step을 만든다

## Acceptance Criteria

- 측정 전용(`kind: "measure"`) — 바뀐 파일 0이 정상
- `summary`에 남길 것: 실행한 명령(백틱) · 층마다 그림 카드 수 · 콘솔 오류 수(원본 · 사본) · 외부 자원 줄 수 · 390 폭 가로 넘침 수 · AC별 본 화면과 결과(✅ / ❌)
- tdd false 이유: 측정 step

## 검증 절차

1. 검증 세션이 위 작업을 실행한다.
2. 아키텍처 체크리스트 대조 — 결과 HTML이 `docs/lrn-2026-12-06/ARCHITECTURE.md` 불변 규칙(id · 문항 꼴 · 결과 줄 꼴)을 지키는지.
3. 결과를 `phases/lrn/index.json`의 이 step에 적는다. 실패를 찾으면 `summary`에 「실패 찾음 → step N」을 적고 수정 step을 더한다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 사용자 학습 폴더 · 지식 저장소에 써야만 돌릴 수 있으면 멈추고 지휘에 묻는다
