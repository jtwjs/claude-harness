# Step 10: review-fix-page-api

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-1 · AC-3 · AC-4) · `docs/tpf-2026-12-10/ARCHITECTURE.md`
- `plugins/claude-harness/skills/tutorial/scripts/page_api.py`(`scan` · `occurrences` · `Repo.kind` · `walk` · 가져온 곳 풀기)
- 검증 세션이 넘긴 테스트 `hooks/tests/tutorial-page-api.sh` 끝 네 케이스

## 의도

- 새 맥락 리뷰 1회차(리뷰한 커밋 c54f8d7)의 🟡 3개와 🟢 2개를 고친다. 검증 세션이 리뷰어 명령을 다시 돌려 모두 재현했다.

## 작업

1. **JSX 글 속 따옴표** ([c54f8d7-1] · `scan`): `'` · `"` 문자열을 이렇게 가린다.
   - 따옴표 바로 앞 글자가 이름 글자(`[A-Za-z0-9_$]`)면 문자열 시작이 아니다(`Don't` · `it's`). JS에서 이름 바로 뒤에 문자열이 올 수 없어서 코드 문자열을 놓치지 않는다.
   - `'` · `"` 문자열이 닫히지 않고 줄이 끝나면 문자열이 아니었던 것으로 보고, 지운 범위를 되돌린다. 따옴표는 보통 글자로 둔다(백틱은 지금처럼 여러 줄).
2. **큰 페이지 시간** ([c54f8d7-2] · `occurrences`): `.` 뒤 이름마다 앞쪽 전체를 정규식으로 훑는 곳을, 자리 `j`에서 뒤로 이름 글자를 세는 반복으로 바꾼다. 같은 꼴의 「앞쪽 전체 자르기 + `$` 정규식」이 다른 곳에도 있으면 같이 바꾼다.
3. **API 함수 안의 다른 API** ([c54f8d7-3] · `walk`): 판정이 api인 정의는 API로 적는다(지금처럼). 그리고 멈추지 않고 그 정의 본문의 이름도 따라간다. 단 판정이 client(감싸기)인 대상은 API 정의 안에서는 따라가지 않는다. 그래야 공용 `get` · 인스턴스 안의 토큰 갱신 같은 글자 주소 호출이 모든 API에 붙지 않는다. 순환 막기는 지금 장치(`seen` 류)를 그대로 쓴다.
4. **절대 경로 가져오기** (🟢 · AC-4): 가져온 곳 글자가 `/`로 시작하면 풀지 않고 `unresolved`에 `<페이지>: (절대 경로)`로 낸다. 가져온 곳 글자를 그대로 옮기지 않는다.
5. **스킬 글**: `plugins/claude-harness/skills/tutorial/references/page-map.md` 규칙 7 덧붙임 줄에 「API 함수 안에서 부르는 다른 API도 따라간다(감싸기 쪽은 빼고)」를 더한다. 「API 함수 · 요청 클라이언트를 부르는 줄에서 멈춘다」는 「요청 클라이언트를 부르는 줄에서 멈춘다」로 고친다.
6. **주석 겹말** (🟢): `plugins/claude-harness/skills/explain/scripts/learn_path.py` 22줄 「짝 HTML HTML」 → 「짝 HTML」.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 10 시작 sha>` 통과 — 검증 세션이 판정한다. 앞 6케이스도 그대로 통과해야 한다
- 엣지 5축:
  - 빈 값·경계: `page_api_large_page_not_quadratic`(85KB 페이지 10초 안)
  - 비정상 입력: `page_api_jsx_apostrophe_not_string` · `page_api_absolute_import_hidden`
  - 실패 경로: 해당 없음
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음
- 그 밖 테스트 이름: `page_api_api_def_inner_calls_followed`

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다. 견본 앱에 다시 돌려 페이지마다 연관 수 변화를 본다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 10에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 견본 레포 이름 · 경로 · 견본 안 이름을 코드 · 주석에 쓰지 않는다.
