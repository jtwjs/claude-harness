# Step 2: merge-guard-record

`tdd: false`(사유: 이 레포는 테스트를 두지 않는다, ADR-072. 동작은 step 4의 장면으로 잠근다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hkf-guard-fixes-2026-12-23/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-3 ~ AC-9 · AC-11 ~ AC-14
- docs/plans/hkf-guard-fixes-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-3 ~ R-8 · 「코드 지도」의 `pr_merge_ok.py` · 「상세 설계」(볼 폴더 정하기 · 장부 읽기 · 체크마다 기록 확인 · 이유 글 · 시간 상한)
- docs/plans/hkf-guard-fixes-2026-12-23/ADR.md: ADR-112 리뷰 기록 확인 · ADR-112 장부를 찾는 자리
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/pr_merge_ok.py (고칠 파일. 통째로 읽는다)
- plugins/claude-harness/hooks/lib/review_status.py (읽기만. `LEDGERS` · `FIRST` · `VERIFY` · `ledger_path` · `carries` · `main`이 장부에 줄을 쓰는 곳)
- plugins/claude-harness/hooks/lib/conductor.py (읽기만. `repos()`)
- plugins/claude-harness/hooks/lib/review_kind.py (읽기만. 체크 이름 상수 · `VERIFY_RAN`)

## 의도

- 채우는 수용 조건: AC-3 ~ AC-9 · AC-11 ~ AC-14. 머지 가드 판정기가 필요한 리뷰 체크마다 장부 기록을 본다

## 작업

- 바꿀 파일은 `plugins/claude-harness/hooks/lib/pr_merge_ok.py` 하나다
- docstring의 「조건:」 목록에 6번 줄을 더한다. 줄 꼴은 다른 번호와 같게 `  6. …`로 시작하고, 글에 「리뷰 기록」 낱말이 있어야 한다(장면 검사가 번호 줄을 읽는다). 조건 5 줄의 글은 바꾸지 않는다
- 새 판정 함수: 필요한 체크 목록 · PR 응답 · 이미 알아낸 기본 브랜치 판정 결과를 받아, 못 채운 것마다 이유 토막의 목록을 돌려준다. 빈 목록이면 통과다. 이유 토막의 글은 ARCHITECTURE 「상세 설계」의 「이유 글」 표를 따른다. 모든 토막이 「리뷰 기록」으로 시작한다(R-7)
- 부르는 자리: `main()`에서 `review_lacks`가 빈 목록을 낸 뒤, CI 체크를 보기 전이다. 필요한 체크가 없으면 부르지 않는다(R-4 · R-5)
- owner와 레포 이름은 PR 응답의 주소에서 얻는다(지금 있는 `PR_URL` 식). 명령의 `-R` 값에 기대지 않는다
- 볼 폴더는 늘 하나다(R-6). 순서는 ARCHITECTURE 「볼 폴더 정하기」 그대로다
- 장부 파일은 판정기가 직접 읽는다. `review_status.load`를 쓰지 않는다. 링크 · 없음 · 깨짐을 가른다. 링크 확인은 파일을 열기 전에 한다
- 역할 값은 `review_status.FIRST` · `review_status.VERIFY`를 쓴다. 장부 자리는 `review_status.ledger_path`, 이어 적기 판정은 `review_status.carries`를 부른다. `review_status.py`는 고치지 않는다(R-1)
- 기본 브랜치: `review_lacks` 안의 gh 호출을 새로 늘리지 않는다(R-8). 검증 ②에 필요한 「기준 브랜치가 기본 브랜치인가」는 그 호출의 결과를 받아 쓴다. 호출이 없었으면(체크 설명이 「이 커밋에서 돌았다」) 모르는 것이라 통과시키지 않는다. `review_lacks`의 지금 이유 글과 판정은 바꾸지 않는다
- 시간 상한: ARCHITECTURE 「시간 상한」 그대로다. 환경 변수 이름과 기본값은 그 칸의 것을 쓴다. 알람은 `carries`가 잡는 예외 계열(`OSError` · `RuntimeError` · `ValueError` · `subprocess.SubprocessError`)이 아닌 것으로 끝낸다. 상한을 넘으면 `report`로 끝난다
- 장부를 읽거나 판정하다 난 예상 밖 예외도 종료 0이 되지 않게 한다(R-3). 새 판정 함수 호출을 감싸 「리뷰 기록을 못 읽었다」로 `report`한다
- 이유 글에 폴더 경로를 넣지 않는다(R-7)
- 고정할 규칙(CLAUDE.md 「구조」에서 그대로): 「플러그인의 훅과 스크립트는 개발 쪽 파일을 불러오지 않는다(import · source)」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat <넘김 sha> -- plugins/claude-harness/hooks/lib/review_status.py plugins/claude-harness/hooks/deny-patterns.yaml` 출력이 비었다
- `git diff --name-only <넘김 sha>`가 `plugins/claude-harness/hooks/lib/pr_merge_ok.py` 하나다
- `verify.test`는 문법 검사뿐이다. 수용 조건의 동작은 step 4의 장면으로 검증 세션이 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사를 돌려도 된다.
2. 아키텍처 체크리스트 대조: ARCHITECTURE 「불변 규칙」 R-1 · R-3 ~ R-8.
3. 결과는 검증 세션이 `phases/hkf-guard-fixes/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 금지. 장면 검사 파일(`scripts/hook-scenes.py`)은 step 4에서만 고친다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 실제 장부 파일(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)도 읽지 않는다. 꼴은 아래 가린 샘플을 쓴다.
- 이 step만의 멈춤 조건: `review_status.py`를 고쳐야만 된다고 보면 고치지 않고 blocked로 알린다.

## 가린 샘플: 장부 파일의 꼴

코드 장부와 글 장부가 같은 꼴이다. 맨 위 키는 브랜치 이름이다. 값은 지어낸 것이다.

```json
{
 "feature/sample": {
  "open": {},
  "reviews": [
   {"sha": "1111111111111111111111111111111111111111", "role": "first", "new": 2, "resolved": 0, "posted": true},
   {"sha": "1111111111111111111111111111111111111111", "role": "verify", "new": 0, "resolved": 0, "posted": true},
   {"sha": "2222222222222222222222222222222222222222", "role": "first", "new": 0, "resolved": 2, "posted": true}
  ],
  "verified": "1111111111111111111111111111111111111111"
 }
}
```

- `open`: 남은 지적. 번호 → 글. 비면 `{}`다
- `posted`: 올릴 체크가 모두 올라갔을 때만 있다. 없는 줄도 있다
- `verified`: 검증이 돈 커밋. 검증이 한 번도 안 돌았으면 키가 없다
- `role`의 실제 글자는 이 샘플이 아니라 `review_status.FIRST` · `review_status.VERIFY`를 따른다
- 글 장부의 줄은 `role`이 늘 첫 리뷰 값이다
