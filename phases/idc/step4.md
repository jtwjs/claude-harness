# Step 4: leak-fixes

## 읽어야 할 파일

- CLAUDE.md, docs/idc-2026-12-16/{PRD,ARCHITECTURE,ADR}.md — ADR-061 결정 4 · 5 · 7의 「리뷰 반영 2026-12-16」 문장이 이 step의 계약
- docs/idc-2026-12-16/DESIGN-DOC.md 「8. 상황별 동작」 리뷰 반영 세 줄 · 「10. 상세 설계」 push 범위 · gh 쓰기 글 읽기 줄
- `plugins/claude-harness/hooks/lib/identifier_check.py` — `push_targets`(175-201행) · `mask_quotes`(76-108행) · `VALUE_OPT`(166-170행) · `check_gh_text`(304-315행) · `scan_log`(229-280행) · `report`(362-371행)
- 이 step 테스트: `hooks/tests/identifier-check.sh` 끝 「step 4」 묶음(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-1(push할 커밋을 다 본다 — 태그 push 포함) · AC-4(pr-write 본문을 빠짐없이 본다) · AC-12(알림에 낱말 원문 없음) — 새 맥락 code-reviewer가 재현한 새는 길 셋(009af26-2 · -3 · -4)을 막는다. 새 수용 조건은 없다

## 작업

`plugins/claude-harness/hooks/lib/identifier_check.py`만 바꾼다.

1. 태그 push(ADR-061 결정 4): push 인자에 `--tags`가 있으면 rev-list 대상에 `--tags`를 더한다. `--tags`만이고 refspec이 없으면 대상은 `["--tags"]`다(지금은 `[]`로 건너뛴다). `--all`/`--mirror`와 같이 오면 `--branches`와 `--tags`를 둘 다 넣는다
2. 값 빼기 범위(ADR-061 결정 5): 값 글자를 지우는 옵션(`--body-file` · `-F` · `cd` · `-C` · `-R` · `--repo`)은 명령의 실제 옵션만이다. 따옴표 · `$(…)` · heredoc 본문(`<<'EOF'` 또는 `<<EOF` 다음 줄부터 끝 표시 줄까지) 안 글자에 든 같은 낱말은 지우지 않는다. 지금 `mask_quotes`는 `"$(…)"` 안 따옴표를 바깥 따옴표가 닫힌 것으로 읽어, 본문의 `"git -C <경로>"`가 따옴표 밖 옵션처럼 지워진다. 고치는 방법은 구현 선택이다. 예: heredoc 본문 줄과 `$(…)` 구간을 먼저 가린 뒤 `VALUE_OPT`를 찾는다. 또는 `words_of`로 나눈 gh · cd · git 조각의 실제 옵션 토큰 값만 원문 위치에서 지운다. 지운 값은 지금처럼 같은 길이 공백으로 바꿔 「명령 N째 줄」 번호를 그대로 둔다
3. 자리 가리기(ADR-061 결정 7): 걸린 자리 글(push의 `<파일>:<줄>` · `<파일> (파일 경로)`)에 목록 낱말(NFC · 대소문자 무시)이나 홈 경로가 들면, 알림에 쓸 때 그 구간을 `…`로 바꾼다. 커밋 짧은 해시 · 줄 번호 · 「목록 N째 줄」은 그대로 둔다
- 고정할 규칙: 알림 · 훅 기록에 낱말 원문을 쓰지 않는다. 명령 안 우회 접두어를 만들지 않는다. 표준 라이브러리만 쓴다
- 가린 샘플(pr-write 꼴 본문, 값은 가짜):

  ```text
  gh pr create --title t --body "$(cat <<'EOF'
  ## 모델이 검증한 것
  - 돌린 명령: "git -C /tmp/fake/Users/qelvin/project log" 통과
  EOF
  )"
  ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 목록 없음 · 빈 목록 경계는 step 1 테스트가 지킨다
  - 비정상 입력: `idc-gh-quoted-path-in-heredoc`
  - 실패 경로: `idc-push-tags` · `idc-push-path-word-not-in-stderr`
  - 상태 전이: 해당 없음: 커밋 기록 상태는 step 1 테스트가 본다
  - 동시성: 해당 없음: 훅은 상태를 쓰지 않는다
- step 1 · 2 테스트가 그대로 통과한다(특히 `idc-gh-body-file-path-home-pass` — 실제 옵션 `--body-file` 값은 계속 지운다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다(`python3 -m py_compile`은 돌려도 된다).
2. 아키텍처 체크리스트 대조 — `docs/idc-2026-12-16/ARCHITECTURE.md` 경계 · 불변 규칙.
3. 결과는 검증 세션이 `phases/idc/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 실제 목록 파일)를 읽지 않는다.
- 실제 사람 이름 · 회사 이름 · 홈 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
- `git commit … && git push`(한 호출 안 커밋 + push)는 이 step 범위가 아니다. 사람 결정을 기다린다.
