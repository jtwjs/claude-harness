# Step 9: rqm-renumber

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/request-map/SKILL.md 「틀과 저장」 2번(고칠 줄)
- plugins/claude-harness/skills/tutorial/assets/tutorial-template.html 의 `href="#ch-N"` · `.badge` 숫자 · 장 번호 글자(고치지 않는다)
- 이 동작을 단언하는 기존 자동 테스트: 없음

## 의도

- 채우는 수용 조건: request-map이 페이지 지도 몫을 지운 뒤 내부 링크가 깨지지 않는다(ADR-050 결정 6)
- 왜: 새 맥락 리뷰 🟡(확인함). request-map 2번은 「id를 `ch-1`~`ch-4`로 다시 붙인다」고만 쓴다. 틀의 `href="#ch-4"` · `"#ch-5"`(3곳)와 `.badge` 숫자 · 「N장」 글자는 글자로 박혀 있다. id만 바꾸면 `#ch-5` 링크 3곳이 깨지고 4번 자리 링크가 엉뚱한 장으로 간다

## 작업

`plugins/claude-harness/skills/request-map/SKILL.md` 「틀과 저장」 2번 줄 끝 문장(「남은 장 칸 넷을 앞에서부터 1~4장으로 쓰고, id를 `ch-1`~`ch-4`로 다시 붙인다.」) 뒤에 한 문장을 더한다.

- 더할 뜻: 장 칸을 가리키는 `href="#ch-N"` · `.badge` 숫자 · 「N장」 글자도 같은 번호로 당긴다
- 같은 줄의 다른 글과 다른 줄은 고치지 않는다

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- request-map SKILL.md에서 `grep -c 'href="#ch-N"'` 가 1 · `grep -c '같은 번호로 당긴다'` 가 1 · `grep -c 'ch-3'` 가 0
- 범위: `git diff --numstat <step 9 시작 sha>` 가 request-map/SKILL.md `1 1` 뿐
- tdd: false 이유: 스킬 글 한 문장이고 「필요한 테스트」에 드는 동작이 없다. request-map 실제 실행은 이 트랙에서 하지 않는다(미확인으로 PR에 적는다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/pgf/index.json`의 step 9에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 틀을 고쳐야 하면 멈춘다.
