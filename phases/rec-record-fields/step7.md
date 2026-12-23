# Step 7: record-scenes-version

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-6 · AC-7 · AC-8 · AC-10 · AC-13
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-6 · R-7 · R-8 · R-9 · 「코드 지도」의 버전 파일 셋 · 「테스트 전략」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 리뷰 지적의 규칙 이름 남기기 · 캐시에서 읽은 토큰 칸
- scripts/hook-scenes.py: 머리 주석 · `rvw-` 장면 · 규칙 기록 장면 · 준비 함수

## 의도

- 채우는 수용 조건: AC-5 · AC-6 · AC-7 · AC-8 · AC-10 · AC-13 — 새 칸을 장면 표로 잠그고 버전을 올린다

## 작업

- 바꿀 파일: `scripts/hook-scenes.py`와 버전 파일 셋
- 장면을 더한다. 기대 값은 PRD 수용 조건의 Then 그대로다
  - AC-5: 번호 지적 셋(`규칙 <있는 id>` · `규칙 없음` · 표시 없음) → 리뷰 줄의 `rules`에 앞 둘, 셋째는 `new`에만, `ruleIds` ≥ 1
  - AC-6: 이름이 붙은 번호를 닫는 다음 보고 → `open`에서 사라지고 첫 리뷰 줄의 `rules`에는 남는다
  - AC-7: 레포에 없는 id → `unknown`에 그 번호. 올린 체크의 상태가 표시 없는 같은 보고와 같다
  - AC-8: 규칙 폴더에 id 붙은 규칙이 없는 레포 → `ruleIds` 0
  - 규칙 파일이 깨진 장면 → `rules`만 있고 `unknown` · `ruleIds`가 없다. 장부와 체크는 그대로다
  - AC-10: 캐시 읽음 > 0 · 0 · 사용량 칸 없음 세 판정 → `cache_read` 값 · 0 · 칸 없음. `tokens`는 고치기 전 계산과 같다. 옛 줄 하나를 같이 둔 기록 폴더를 읽어 「기록 없음」과 0이 갈리는 표를 스크래치에서 낸다
- 틀과 다른 꼴의 장면도 넣는다(non-obvious-patterns.md 「글자로 구조를 읽는 판정」): 냄새 표시 뒤의 규칙 표시 · id 둘을 ` · `로 이은 것 · 본문 중간에 「규칙」 낱말이 나오는 지적(표시로 읽지 않는다)
- 장면 도구가 파일 내용을 견주는 법(`file_has`)으로 못 보는 것은 「미확인」으로 적는다
- 버전 파일 셋을 0.137.0으로 올린다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `python3 scripts/hook-scenes.py` 종료 0, `--self-check` 종료 0
- 버전 파일 셋의 버전이 모두 0.137.0이다

## 검증 절차

1. 이 세션(하나 모드)이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」, `.claude/rules/non-obvious-patterns.md`.
3. 결과는 판정 뒤 `phases/rec-record-fields/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 컴퓨터의 실제 리뷰 장부(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 머지를 통과 · 멈춤으로 가르는 기준을 바꾸지 않는다. 가드가 놓치는 길을 새로 찾으면 레포 글에는 개수만 적고 내용은 지휘에 메시지로 보낸다.
