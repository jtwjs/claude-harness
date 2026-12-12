# ARCHITECTURE — elf

기존 구조 그대로 — 바뀌는 층: 없음. 구조는 루트 [CLAUDE.md](../../CLAUDE.md) 「구조」 절과 하네스 레포 `docs/anl-2026-12-12/ARCHITECTURE.md`(렌더 점검)를 따른다. (← 3. 전체 구조)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/explain/scripts/learn_shot.py` | base64를 푼 바이트의 머리로 형식(PNG · JPEG)을 가리고, 끝까지 온전한지 본다. 모두 온전하면 `NN-<id>.png` · `.jpg`로 쓰고, 하나라도 아니면 그림을 쓰지 않고 종료 3. 독스트링의 「PNG」를 「그림」으로 | (← 4. 고른 안과 버린 안) |
| `hooks/tests/explain-learn-shot.sh` | 그림 수 · 높이 재기를 형식대로(PNG IHDR · JPEG SOF), 정상 케이스에 이름 끝 = 내용 형식, 새 케이스 `learn_shot_broken_image_exit3` | (← 테스트 계획) |
| `plugins/claude-harness/skills/explain/SKILL.md` | 퀴즈 칸 분모 줄 · 대상별 층 표 아래 코드 없음 줄 · 장 밀도 400자 셈 · 「~같다」 줄 · 렌더 「PNG」 → 「그림」 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/references/learn-look.md` | 문항 칸 `data-n` 줄에 「지운 빈 번호는 다시 매기지 않는다」 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/references/figure-kinds.md` | 「6. 다 그린 뒤 점검」 3 · 렌더 뒤 4에 큰 사물 자리 한 줄 · 「PNG」 → 「그림」 | (← 4. 고른 안과 버린 안) |

## 요청 하나 따라가기

`learn_shot.py <학습용 HTML>` → Aside REPL이 그림마다 `ANLPNG i <base64>` 한 줄 → 스크립트가 셋을 모두 풀어 머리 · 끝을 본다 → 모두 온전하면 형식대로 이름 지어 쓰고 경로 셋 · 종료 0 / 하나라도 깨지면 아무것도 쓰지 않고 「렌더 점검 못 함: Aside 실패 · 그림 <id> 깨짐」 · 종료 3. (← 8. 상황별 동작)

## 불변 규칙

- 종료 코드의 뜻(0 그림 경로 · 2 인자 · 파일 · 렌더 실패 · 3 렌더 점검 못 함)은 ADR-057 결정 5 그대로다 (← 우리 칸)
- 표준 파이썬만 · 임시 폴더 하나에만 쓴다 · 입력 HTML은 고치지 않는다 (← 우리 칸)

## 테스트 전략

- 깨진 그림 케이스는 가짜 Aside로 어느 컴퓨터에서나 돈다. 정상 · 잘림 · 높이 상한 케이스는 Aside가 되는 컴퓨터에서만 돈다(anl 건너뜀 규칙 그대로) (← 테스트 계획)
- 잘림 테스트가 실제로 잡는지는 창 높이 1000 고정 변이로 검증 세션이 확인한다 (← 테스트 계획)
- 스킬 글 줄은 테스트 없이 grep 대조와 새 판(새 맥락 에이전트) 측정으로 본다 (← 테스트 계획)

## phase 나눔

- phase 하나(`phases/elf`). step 1(렌더 그림 형식) · 2(스킬 글)는 구현 세션이 차례로 맡는다. step 3(새 판) · 4(렌더 반복)는 측정이라 검증 세션이 맡는다. 동시에 도는 phase는 없다 (← 검증 세션)

## 배포와 롤백

- 패치 버전(0.70.1)으로 나간다. 되돌리기는 이 PR revert 하나다. 렌더 그림 이름 끝은 `.png`로 돌아간다 (← 검증 세션)

## ADR 문턱 밖 결정

- review-gap · no-repo-code · like-from-figure · count-all-outside · layout-line · image-kind: 설계서 「고른 안과 버린 안」 그대로. 주체: 검증 세션(지시문이 판정을 맡김). 되돌리기 싸서 ADR로 올리지 않는다 (← 4. 고른 안과 버린 안)
