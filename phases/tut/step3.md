# Step 3: real-env-tutorial

## 읽어야 할 파일

- docs/tut-2026-12-06/PRD.md 「수용 조건」 · DESIGN-DOC.md 「테스트 계획」
- plugins/claude-harness/skills/tutorial/SKILL.md (이 글대로 실제로 만든다)

## 의도

- 채우는 수용 조건: AC-1 ~ AC-9를 실제 환경에서 본다. 리뷰 앞 실제 환경 step(하네스 레포 ADR-037). 사람이 볼 것 둘(Why → What → How 순서 · 두 렌즈 차이)의 재료를 만든다

## 작업

검증 세션이 돈다(구현 세션에 넘기지 않는다). 대상은 공개 레포인 이 하네스 레포 자신이다. 회사 코드 · 비공개 레포는 쓰지 않는다.

1. 시작 전 대상 레포 상태를 남긴다: `git status --porcelain | wc -l` · `git rev-parse --short HEAD`
2. `skills/tutorial/SKILL.md`대로 학습용 튜토리얼을 만든다(저장은 `learn_path.py new tutorial-claude-harness-learn`)
3. 같은 레포로 포트폴리오용을 만든다(`learn_path.py new tutorial-claude-harness-portfolio`)
4. 끝난 뒤 대상 레포 상태를 다시 본다. 1과 같아야 한다(AC-1)
5. 두 HTML을 로컬 서버로 연다(`python3 -m http.server --bind 127.0.0.1` 를 저장 폴더에서). 브라우저 확장은 `file://`를 못 연다(앞 트랙 실측)
6. 브라우저에서 본다: 왼쪽 지도 행 수 = 장 수 · 체크 칸 눌림 · 장 끝 체크 화면(AC-2) / → 키 · 다음 단추로 화면 하나씩 넘어가고, 아키텍처 지도 · 요청 추적 화면은 그림이 먼저 자란 뒤 다음 화면으로 간다 · 전체 보기 토글(AC-9) / 장 순서 · 잇는 줄 · 문제 → 사례 → 안쪽 동작 · 학습용 12살 단락(AC-3) / 띠 넷 · 연결 표시 · 주장 표시(AC-4) / 요청 추적 단계 파일:줄 · 기다림/큐 · 변형 · 실패 · 위조 질문(AC-5) / 포트폴리오용 12살 없음 · 결정 카드 · 기록 없음 칸 · 가리기 안내(AC-6) / 콘솔 오류 0 · 네트워크 외부 요청 0
7. 셈: 노드 수(12개 이하 가정) · 「안 읽은 곳」 줄 수(장 3~5개로 덮었나 가정) · `wc -m` 글자 수 · 읽은 파일 수(비용 미측정 칸)
8. AC-7 · AC-8은 글을 읽어 본다: 두 SKILL.md 설명 첫 줄 · README 줄 · 가리키는 경로

## Acceptance Criteria

- 위 1~8의 명령과 결과를 `summary`에 남긴다. 깨진 것을 찾으면 수정 step을 만든다
- tdd: false · kind: measure — 실행해 보는 step이라 바꿀 파일이 없다

## 검증 절차

1. 검증 세션이 위 작업을 실제로 돌린다.
2. 결과는 `phases/tut/index.json`의 step 3 `summary`에 적는다. 두 HTML 경로는 지휘 보고의 「사람이 볼 것」에 옮긴다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 만든 HTML은 레포에 커밋하지 않는다.
