# ARCHITECTURE — hgf

> 설계서 `docs/hgf-2026-12-10/DESIGN-DOC.md` 최종본에서 뽑았다. 줄 끝 `(← 칸 이름)`은 설계서 출처다.

## 개요

기존 구조 그대로다. 바뀌는 층은 판정 기록 훅(프롬프트 시점 훅)과 원장 쓰기 스크립트 둘이다. 구조는 루트 `CLAUDE.md` 「구조」 절을 따른다. (← 검증 세션)

## 계층 배치

```mermaid
flowchart LR
  CLI[Claude Code CLI] -->|UserPromptSubmit 입력| H[hypothesis-gate.sh<br/>거름 · 판정 지시 ✱]
  H -->|판정 지시| M[모델]
  M -->|append src=inbox| L[lib/ledger.py ✱]
  L --> J[(원장 jsonl)]
  H -->|state 읽기| L
  H -->|한 줄| G[(훅 기록 tsv)]
```

✱ 이번에 바뀌는 칸

- `hooks/hypothesis-gate.sh`: 입력 꼴을 거름 · Inbox 답 · 사람 셋으로 가르고, 판정 지시를 낸다 (← 3. 전체 구조)
- `hooks/lib/ledger.py`: 줄 칸 · 값을 검사해 원장에 한 줄을 붙인다. 읽기 명령은 그대로다 (← 3. 전체 구조)

## 데이터 흐름 · 요청 하나 따라가기

1. CLI가 훅에 `{"prompt": "Plannotator Inbox: 제목 (msg_x)\n…"}`를 넘긴다 (← 8. 상황별 동작)
2. 훅이 지휘 자리인지 본다. 아니면 무출력으로 끝난다 (← 3. 전체 구조)
3. 거름 파이썬이 종료 코드로 가른다: 0 거름 · 1 사람 · 3 Inbox 답(머리 줄 없음) · 4 Inbox 답(머리 줄 있음) (← 검증 세션)
4. Inbox 답이면 판정 지시의 append 명령 끝에 `src=inbox`를 붙이고 기록 상세에 `inbox:raw` 또는 `inbox:header`를 남긴다 (← 8. 상황별 동작)
5. 모델이 append를 부르면 `ledger.py`가 `src`를 검사해 줄에 `"src":"inbox"`를 넣는다 (← 8. 상황별 동작)

## 경계 · 의존 방향

- 플러그인 훅은 개발 쪽 파일을 불러오지 않는다(루트 `CLAUDE.md` 「구조」) (← 검증 세션)
- 원장 읽는 쪽(`state` · `pending-*` · 사람의 분석)은 `src` 칸을 몰라도 깨지지 않는다 (← 우리 칸)

## 불변 규칙

- 원장은 추가 전용이다. 옛 줄을 고치지 않는다 (← 우리 칸)
- 훅은 어떤 실패에도 exit 0이고 프롬프트를 막지 않는다 (← 우리 칸)
- 프롬프트 원문은 훅 기록 · 원장에 남기지 않는다. 기록 상세에는 꼴 이름(`inbox:raw` · `inbox:header`)만 쓴다 (← 우리 칸)
- 입력이 깨졌거나 판별이 안 되면 사람 프롬프트로 본다 (← 8. 상황별 동작)
- 거를 꼴은 입력 전체가 그 꼴일 때만 거른다. 사람 글이 붙으면 사람 입력이다 (← 4. 고른 안과 버린 안)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/hooks/hypothesis-gate.sh` | plannotator 답 두 꼴 알아보기 · 다른 플러그인 머리 줄 거름 · `[seat]` 거름 · 판정 지시에 `src=inbox` · diff 문구 | 8. 상황별 동작 |
| `plugins/claude-harness/hooks/lib/ledger.py` | 선택 칸 `src`(값 `inbox`) 받기 | 4. 고른 안과 버린 안 |
| `docs/desk-hypothesis-gate-2026-11-12/SDD-SIDE.md` | 줄 형식 `src` · diff 정의 · 지휘 자리 한 줄 | 6. 목표와 비목표 |
| `hooks/tests/ledger-intent.sh` | 거름 · Inbox 답 테스트(plannotator 머리 줄 단정이 nonhuman → inbox로 바뀜) | 테스트 계획 |
| `hooks/tests/ledger-write.sh` | `src` 받기 · 거부 테스트 | 테스트 계획 |

## 테스트 전략

- 훅 테스트는 가짜 지휘 자리 · 임시 원장 · 임시 훅 기록에서 가린 입력을 흘린다(기존 `ledger-intent.sh` 꼴) (← 테스트 계획)
- 필요한 테스트 기준(하네스 레포 ADR-030(피해가 큰 동작의 대표 테스트만 남긴다))에 따라 꼴마다 대표 입력 하나만 둔다 (← 검증 세션)

## 배포와 롤백

- 다음 릴리스에 실려 설치본이 바뀐다. 이미 연 세션은 시작 때의 훅 문구를 계속 쓴다. `src`가 선택 칸이라 옛 문구 세션의 append도 거부되지 않는다 (← 검증 세션)
- 되돌리기: 이 PR을 되돌리면 된다. 원장에 남은 `src` 칸 줄은 옛 `ledger.py`가 읽기에서 무시한다(읽기는 칸을 검사하지 않음) (← 검증 세션)

## ADR 문턱을 못 넘은 기술 결정

- 두 꼴 다 알아보기(`input-shape-both`): 주체 검증 세션(구현 선택) (← 4. 고른 안과 버린 안)
- `[seat]` 거름 규칙(`seat-wake-filter`): 주체 검증 세션 (← 4. 고른 안과 버린 안)
- 거름 종료 코드 3 · 4: 주체 검증 세션 (← 검증 세션)
