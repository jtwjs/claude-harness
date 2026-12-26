# ARCHITECTURE: 실제 세션 확인에서 나온 셋 고치기
<!-- 설계서 지문: 맨 앞 글=b700cebf · 기준선=0afd5f0a · 추정 모음=78aefbe8 · 스펙 카드=67d5d4cd · 전체 구조=44a733de · 가설=b51a32f8 · 간단히=e06dec5f · 한 줄 요약=08d20392 · 문제=dcc95f3f · 맥락=41376935 · 고른 안과 버린 안=f713caf8 · 트레이드오프=91ec4204 · 우리 칸=2f4992b4 · 자세히=6025240d · 목표와 비목표=f0721fcf · 대안 비교=8e605132 · 상황별 동작=9286a9a9 · 테스트 계획=eb5dd446 · 열린 질문과 누가 정하나=1ea5702a · 아주 자세히=d9d5794a · 상세 설계=3cf9137c · 공통 관심사=4dea69ec · 배포와 롤백=ac6943ca -->

## 개요

훅 하나의 판정을 파일로 뽑아 두 자리(파일 수정 도구 · 셸의 `git commit`)가 같이 쓴다. 나머지 둘은 절차 글과 점검의 값 하나를 고친다. (← 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  H[hooks.json 등록<br/>바뀜] --> S[tdd-guard.sh<br/>바뀜: 입력 넘기기 · 기록]
  S --> T[lib/tdd_guard.py<br/>새 파일: 판정]
  T --> C[lib/shared_commit.py<br/>호출 나누기만 함수로 뽑음]
  C --> P[lib/worktree_session.py · shell_parse.py<br/>그대로]
```

- `tdd-guard.sh`: 빠른 길 · 파이썬 부르기 · 훅 기록. 판정하지 않는다 (← 10. 상세 설계)
- `lib/tdd_guard.py`: 대상 · 면제 · 선언만 있는 파일 · 짝 찾기 · 커밋에 들어갈 파일 고르기 (← 10. 상세 설계)
- `lib/shared_commit.py`: 커밋에 들어갈 파일을 읽는다. 판정은 그대로다 (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  I[훅 입력 JSON] --> K{도구}
  K -- Write · Edit --> J[파일 하나 판정]
  K -- Bash --> L[git 호출로 나눈다] --> M[커밋에 들어갈 파일] --> J
  J --> O[거절 JSON 또는 결과 이름]
```

- 요청 하나 따라가기: `git add src/a.ts && git commit -m x` → 셸 껍데기가 `commit` 글자를 본다 → 커밋이 가는 폴더의 설정을 읽는다 → `src/a.ts`를 얻는다 → 내용과 짝을 본다 → 짝이 없으면 거절 JSON을 낸다 (← 8. 상황별 동작)

## 경계 · 의존 방향

- 훅은 개발 쪽 파일을 불러오지 않는다. 표준 라이브러리만 쓴다 (← 검증 세션)
- `tdd_guard.py`가 `shared_commit.py`를 부른다. 거꾸로는 없다 (← 검증 세션)

## 상태 관리 규약

상태를 두지 않는다. 훅 기록 한 줄만 남긴다. (← 11. 공통 관심사)

## 불변 규칙

- R-1: 대상 · 면제 · 선언 · 짝 찾기는 `tdd_guard.py`의 함수 한 벌이다. 두 자리가 같이 부른다 (← 4. 고른 안과 버린 안)
- R-2: `Write|Edit`의 결과는 고치기 전과 같다. 알림 글과 기록 이름(`off` · `nocfg` · `badinput` · `ignore` · `paired` · `blocked`)도 같다 (← 기준선)
- R-3: 공유 파일 커밋 훅의 판정은 바뀌지 않는다 (← 4. 고른 안과 버린 안)
- R-4: 판정할 수 없으면 지나간다. 기록에는 통과와 다른 이름을 남긴다 (← 8. 상황별 동작)
- R-5: 훅 기록에 명령 글과 파일 이름을 남기지 않는다 (← 11. 공통 관심사)
- R-6: 셸 명령이 어느 파일에 쓰는지 풀지 않는다. 새 정규식으로 명령을 읽지 않고 있는 함수만 쓴다 (← 우리 칸)
- R-7: 놓치는 길은 레포 글 · 커밋 · PR에 개수만 적는다 (← 검증 세션)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/hooks/hooks.json` | `Bash` 묶음에 `tdd-guard.sh`를 더한다 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/hooks/tdd-guard.sh` | 파이썬 글을 떼어 내고 `lib/tdd_guard.py`를 부른다. 머리 주석을 훅 작성 기준의 틀로 채운다 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/lib/tdd_guard.py` | 새 파일. 판정 본체 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/lib/shared_commit.py` | `main`의 호출 나누기를 함수로 뽑아 같이 쓴다 | (← 검증 세션) |
| `scripts/hook-scenes.py` | 커밋 장면을 더한다(검증 세션) | (← 테스트 계획) |
| `docs/after-install.md` | `tdd-guard`가 도는 때를 고친다 | (← 검증 세션) |
| `plugins/claude-harness/skills/sdd/references/review.md` | 기다리는 절차를 더한다 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/sdd/references/ship.md` | 그 절을 가리키는 한 줄 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/harness-doctor/scripts/doctor.py` | 규칙 합계 줄 수를 뺀다 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md` · `plugins/claude-harness/templates/stacks/fe/rules/testing-fe.md` | `entities/ui`를 `src/entities/<이름>/ui`로 바꾼다. 두 줄 다 고쳐도 된다는 사용자 허락을 받았다(2026-12-26). 그 밖의 규칙 줄은 고치지 않는다 | (← 10. 상세 설계) |
| 버전 파일 셋 | PR 직전에 지휘가 준 번호로 올린다 | (← 검증 세션) |

## 상세 설계

**커밋 판정 순서** (← 8. 상황별 동작)

1. 명령을 git 호출로 나눈다. `git commit`마다 아래를 본다. 미리 보기(`--dry-run` 등)는 보지 않는다
2. 커밋이 가는 폴더의 레포 최상위를 찾는다. 못 찾으면 `unknown`이다
3. 그 최상위의 `.claude/harness.json`을 읽는다. 없으면 `nocfg`, 꺼졌으면 `off`, 깨졌으면 `badinput`이다
4. git 폴더에 `MERGE_HEAD` · `CHERRY_PICK_HEAD` · `rebase-merge` · `rebase-apply` · `REVERT_HEAD` · `SQUASH_MSG` 가운데 하나가 있으면 지나간다. 공유 파일 훅의 목록은 고치지 않고 이쪽에서 둘을 더한다
5. 커밋에 들어갈 파일을 모은다. 있는 함수가 빠뜨리는 꼴과 앞선 `git rm` · `git mv`는 `tdd_guard.py`에서 다룬다. 지운 파일은 뺀다
6. 파일마다 같은 판정 함수를 부른다. 내용은 커밋에 담길 것으로 본다. 이미 담겼고 다시 담지 않으면 색인의 내용, 아니면 폴더의 내용이다
7. 내용의 해시가 이 커밋에서 지운 파일의 옛 해시와 같으면 이름만 바꾼 것이다. 지나간다
8. 아직 없는 파일이 이름으로 담기면 내용을 모르는 것으로 보고 선언 판정을 건너뛴다
9. 짝은 폴더에 있거나 같은 커밋에 들어가면 있는 것이다
10. 짝 없는 파일이 하나라도 있으면 막는다. 파일은 10개까지 보인다

**기록** (← 11. 공통 관심사): 커밋을 본 줄은 상세가 `commit`이다. 결과는 `blocked` · `pass` · `unknown` · `off` · `nocfg` · `badinput` · `error`다. `commit` 글자가 없는 셸 명령은 파이썬을 띄우지 않고 `pass`, 상세는 빈칸이다.

**거절 글** (← 8. 상황별 동작): 지금의 꼴(거절 JSON, 종료 0)을 쓴다. 막힌 파일과 기대 경로 · 대신 할 일 · 여전히 되는 것 셋을 적는다. 아직 없는 파일이 들었으면 「파일을 먼저 만들고 커밋은 다음 명령으로 부른다」를 더한다.

**기다리는 절차** (← 8. 상황별 동작): 10분은 배경 타이머로 잰다. 리뷰가 끝나면 부르는 스크립트를 다시 돌려, 이어 부를 리뷰가 없을 때만 깨끗한지 본다.

**점검** (← 10. 상세 설계): `line_counts`는 `CLAUDE.md`만 센다. `RULES_MAX_LINES`를 지운다.

## 공통 관심사

- 보안: 작업 폴더의 같은 이름 파이썬 파일을 부르지 않게 `python3 -I`로 돌린다 (← 검증 세션)
- 운영: 훅 기록 한 줄이 셸 호출마다 는다. 다른 셸 훅과 같다 (← 5. 트레이드오프)
- 비용: 커밋마다 git을 몇 번 더 부른다. 시간은 미측정: 장면 모음과 임시 레포에서 잼 / 실제 환경 step (← 5. 트레이드오프)

## 테스트 전략

- 새 테스트 파일을 쓰지 않는다. `scripts/hook-scenes.py`에 장면을 더하고 임시 레포에서 직접 돌린다 (← 우리 칸)
- 규칙과 비슷하지만 빼면 안 되는 짝(지우기와 짝 없는 새 코드 · 이름 바꾸고 고침)을 장면으로 둔다 (← 테스트 계획)
- 절차 글은 새 맥락 에이전트로 한 번 시험한다 (← 테스트 계획)

## 배포와 롤백

PR 하나를 되돌리면 원래대로 돌아간다. 옮길 데이터가 없다. 새 번호로 플러그인을 업데이트한 컴퓨터에만 적용된다. (← 12. 배포와 롤백)

## 기술 결정(ADR로 쓰지 않은 것)

- `shared_commit.py`의 호출 나누기를 함수로 뽑는다. 같은 되풀이를 두 번 쓰지 않으려는 것이다. 결정 주체: 트랙 (← 검증 세션)
- 이름만 바꾼 파일은 git의 이름 바꾸기 판정이 아니라 내용 해시로 가른다. 아직 안 담긴 새 이름도 가를 수 있다. 결정 주체: 트랙 (← 10. 상세 설계)
