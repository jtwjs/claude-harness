# Step 5: review-fix-2

## 읽어야 할 파일

- `plugins/claude-harness/scripts/catalog_card.py` 개념 블록 파싱 · `repo` 꼴 · `plugins/claude-harness/docs/learning-level.md` 「카드 꼴」 `repo` 줄 · 「보내기」
- `hooks/tests/catalog-card.sh` — 새 케이스 둘(`cc-first-block-no-name` · `cc-repo-dot-git`). 고치지 않는다

## 의도

- 채우는 수용 조건: AC-2(새 맥락 리뷰 2회차 e3868fb-1과 🟢 셋) — 첫 개념의 `name` 줄이 빠진 카드와 `.git`이 붙은 `repo`를 검사가 통과시키지 않게 하고, `repo` 없음 길의 결과 줄을 하나로 정한다

## 작업

- `catalog_card.py`:
  - 개념 블록이 아직 하나도 없을 때 `slug` · `tech` · `area` · `keywords` 줄을 만나면 `card: 개념 블록: name 줄 없이 <칸>` 꼴로 걸린다(블록 안 첫 칸 하나만 적어도 된다)
  - `repo` 값이 `.git`으로 끝나거나, 마디가 `.` · `..`이면 꼴 틀림으로 건다
- `learning-level.md` 「카드 꼴」 `repo` 줄:
  - 「레포가 여럿이면 첫 레포」를 「작업 지시(또는 스킬 인자)에 처음 나온 레포」로
  - 원격이 없거나 git이 아니면: 「카드를 검사하지도 보내지도 않는다」를 넣어, 결과 줄이 「카드 저장소로 못 보냄: repo 없음」 하나가 되게 한다
- `learning-level.md` 「보내기」의 「이름이 둘이라 거절됐을 때 `[ref]`로 한 번 다시」 줄: 「`ListAgents`를 본 뒤 상태가 바뀌어 거절됐을 때만」으로 범위를 적는다(지우지 않는다)
- 그 밖 줄은 고치지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 이 step은 빈 값을 새로 다루지 않는다
  - 비정상 입력: `cc-repo-dot-git`
  - 실패 경로: `cc-first-block-no-name`
  - 상태 전이: 해당 없음: 상태 없음
  - 동시성: 해당 없음: 파일을 쓰지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lcd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
