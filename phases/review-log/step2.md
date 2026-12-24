# Step 2: omitted-and-held

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/review-log-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · AC-7 · AC-8
- docs/plans/review-log-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-3 · R-4 · R-5 · R-7 · 「코드 지도」의 `review_trace.py` · `review_status.py` · 「상세 설계」의 칸 표(`omitted` · `held`)와 「뺀 지적 줄」 · 「`held`」
- docs/plans/review-log-2026-12-25/ADR.md: ADR-121의 「뺀 지적 줄」 · 「검증이 반박한 크리티컬」
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/review_status.py (통째로. `closed_reasons()` · `closed_column()` · `findings()` · `new_findings()` · `settle()`이 따라야 할 패턴이다)
- plugins/claude-harness/hooks/lib/review_trace.py (step 1에서 만든 파일)
- scripts/hook-scenes.py: `omt-` · `hld-` · `old-`로 시작하는 장면 · `rvt-bad-bytes`와 그 준비 함수(검증 세션이 쓴 기대 값이다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-5의 깨진 바이트 · AC-6 · AC-7 · AC-8. 리뷰어가 쓴 뺀 지적 줄을 리뷰 줄의 `omitted`로 옮기고, 검증이 닫으려 했으나 남긴 🔴를 검증 줄의 `held`로 남긴다. 새 지적의 수와 장부를 읽는 두 곳의 답은 그대로다

## 작업

- `plugins/claude-harness/hooks/lib/review_trace.py`: `columns()`가 `omitted` 칸도 낸다. 자리는 `read` 뒤다. 줄의 꼴 · 낱말 목록 · 여러 줄 · 수 0 · 틀린 낱말 · 틀린 꼴 · 같은 `종류:까닭` 두 번의 처리는 ARCHITECTURE 「상세 설계」의 「뺀 지적 줄」을 글자 그대로 따른다. 줄이 없으면 칸을 빼고, `-`면 빈 목록이다
- `plugins/claude-harness/hooks/lib/review_status.py`
  - 지적을 찾는 두 곳(`findings()` · `new_findings()`)이 뺀 지적 줄을 결과 줄 · 까닭 줄처럼 건너뛴다(R-5)
  - `main()`: 역할이 검증일 때만 `held` 칸을 만든다. 따로 감싼 `try` 안에서 만들고, 자리는 새 칸들의 맨 뒤다. 넣는 번호와 값은 ARCHITECTURE 「상세 설계」의 「`held`」를 글자 그대로 따른다. 까닭 낱말은 이미 있는 `closed_reasons()`로 읽는다
  - 남은 지적 · 닫는 번호 · 올리는 체크는 한 글자도 바꾸지 않는다. `settle()`의 결과가 지금과 같아야 한다
  - 머리 주석에 `omitted`와 `held`를 적는다
- `pr_merge_ok.py` · `review_call.py`는 고치지 않는다(R-3)
- 대화 기록에 UTF-8이 아닌 바이트가 든 줄이 있어도 훅이 멈추지 않게 한다(AC-5). 지금은 `review_status.py`의 `transcript()`가 그 줄에서 예외를 내, 리뷰 줄 저장과 체크 올리기가 둘 다 빠진다. 그 줄은 깨진 줄로 건너뛰고 뒤의 줄은 그대로 읽는다. `review_trace.py`의 읽기도 같다. 장면은 `rvt-bad-bytes`다
- 가린 샘플: 보고 글의 끝(번호와 커밋은 가짜다)

  ```
  - [aaaaaaa-3] 🟡 규칙 없음 a.py:3 — 하나
  REVIEW-OMITTED correctness:unchanged=2,smell:decided=1
  REVIEW-RESULT aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa resolved=aaaaaaa-1,aaaaaaa-2
  REVIEW-CLOSED aaaaaaa-1=refuted,aaaaaaa-2=fixed
  ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`가 어긋남 0 — 검증 세션이 돌린다. `omt-` · `hld-` · `old-`로 시작하는 장면과 `rvt-bad-bytes`가 이 step의 수용 조건이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 장면 검사와 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — 불변 규칙 R-1 · R-3 · R-5 · R-7.
3. 결과는 검증 세션이 `phases/review-log/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 · 버전 파일 셋 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 끝 훅 스크립트를 셸에서 직접 부르지 않는다. 직접 부르면 가드가 막는다.
- tdd: false — 이 레포는 테스트 파일을 두지 않는다(하네스 레포 ADR-072). 장면은 검증 세션이 먼저 써서 넘긴다.
