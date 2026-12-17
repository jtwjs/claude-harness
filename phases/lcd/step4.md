# Step 4: review-fix-1

## 읽어야 할 파일

- docs/lcd-2026-12-17/DESIGN-DOC.md 「8. 상황별 동작」(리뷰 뒤 더한 줄: 레포 여럿 · 원격 없음 · 세션 이름 빈칸)
- `plugins/claude-harness/scripts/catalog_card.py` 전체 · `plugins/claude-harness/docs/learning-level.md` 「카드 꼴」 · 「보내기」 · `plugins/claude-harness/templates/.claude/references/track-brief.md:71`
- `hooks/tests/catalog-card.sh` — 새 케이스 셋(`cc-repo-ssh-form` · `cc-block-field-twice` · `cc-empty-name-tech`). 고치지 않는다

## 의도

- 채우는 수용 조건: AC-1 · AC-2(새 맥락 리뷰 fc07928-1 · 2 · 3 · 4와 🟢 둘) — 검사가 고장 난 개념 블록과 SSH 꼴 `repo`를 통과시키지 않게 하고, 글의 빈칸(재시도 상한 · offline 한 줄 · 레포 여럿 · 세션 이름 빈칸)을 메운다

## 작업

- `catalog_card.py`:
  - `repo` 꼴을 `^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$`로 좁힌다
  - 개념 블록에서 `name` 줄이 연 블록 안에 `slug` · `tech` · `area` · `keywords` 중 같은 칸이 두 번 나오면 `card: 개념 N(…): <칸> 칸이 두 번 — name 줄이 빠졌나` 꼴로 걸린다(칸 이름을 글자 그대로 넣는다)
  - `name` 값이 비면 `card: 개념 N: name 값 없음`
  - `tech`를 `_split`한 결과가 비면(값이 쉼표뿐) `card: 개념 N(…): tech 값 없음`
- `learning-level.md` 「카드 꼴」 열쇠 줄 항목:
  - `repo`: 대체 규칙을 「`git remote get-url origin`을 `:`와 `/`로 나눈 끝 두 마디(`.git` 뺌)」로. 레포가 여럿이면 첫 레포. 원격이 없거나 git이 아니면 `repo`를 지어내지 않는다 — 카드는 결과에만 싣고 「카드 저장소로 못 보냄: repo 없음」을 단다
  - `session`: 이름에 빈칸이 있으면 빈칸을 `-`로 바꿔 쓴다
- `learning-level.md` 「보내기」:
  - 1: 종료 2도 한 번만 다시 돌린다. 또 2면 보내지 않고 「카드 검사 걸림: <stderr 한 줄>」
  - 3: 「줄 수와 상관없이 `offline`이 아닌 줄이 정확히 하나일 때만 보낸다(하나뿐이면 이름으로, 둘 이상이면 `이름 [ref]`로). 그 밖이면 못 보냄」으로
- `track-brief.md:71`: 「⑤를 거치지 않았으면 같은 형식으로 지금 쓰고 `learning-level.md` 「보내기」대로 보낸다」로
- 그 밖 줄은 고치지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `cc-empty-name-tech`
  - 비정상 입력: `cc-repo-ssh-form`
  - 실패 경로: `cc-block-field-twice`
  - 상태 전이: 해당 없음: 상태 없음
  - 동시성: 해당 없음: 파일을 쓰지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lcd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
