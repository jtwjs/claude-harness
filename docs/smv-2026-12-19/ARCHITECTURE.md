# ARCHITECTURE — smv

> 원문은 같은 폴더 `DESIGN-DOC.md`다. 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다.

## 개요

`dotfiles/`에 상태판 프로그램을 더하고 동기화 목록에 한 칸을 더한다. 플러그인은 바뀌지 않는다. (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph D[dotfiles/]
    SP[herdr/seat/seat.py 새로]:::new
    HC[herdr/seat/HERDR-CHECK.md 새로]:::new
    SY[sync.sh 목록 바뀜]:::chg
    CT[herdr/config.toml 그대로]
  end
  SP --> SY --> M[이 맥<br/>~/.config/herdr/seat/seat.py]
  CT -- 탭 줄이 부름 --> M
  ST[harness-studio 전부 지움]:::del
  classDef new fill:#dfd
  classDef chg fill:#ffd
  classDef del fill:#fdd
```

- `dotfiles/herdr/seat/`: 상태판의 정본. 깔리는 경로와 꼴이 같다 (← 4. 고른 안과 버린 안)
- `dotfiles/sync.sh`: 까는 유일한 길. 상태판용 코드를 따로 두지 않는다 (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  G[트랙 브랜치의 git 이력] --> T[트랙 단계 판정]:::chg
  P[트랙의 phases/*/index.json] --> T
  T --> B[상태판 트랙 줄]
  classDef chg fill:#ffd
```

## 경계 · 의존 방향

- 상태판은 플러그인 파일을 불러오지 않는다. 트랙의 `phases/` 꼴만 읽는다 (← 맥락)
- 환경(`dotfiles/`)은 도구(harness-studio)가 없어도 그대로 돈다 (← 4. 고른 안과 버린 안)

## 상태 관리 규약

- 상태판은 트랙 폴더에 쓰지 않는다. git은 `--no-optional-locks`로 읽는다 (← 검증 세션)

## 불변 규칙

- 깔리는 자리 `~/.config/herdr/seat/seat.py`를 바꾸지 않는다. 트랙 여는 명령이 이 경로를 부른다 (← 우리 칸)
- git이 실패하면 「마무리」로 보이지 않는다 (← 8. 상황별 동작)
- 지난 기록의 글자를 지우지 않는다. 덧붙이기만 한다 (← 10. 상세 설계)
- 새 상태판이 뜨는 것을 보기 전에는 harness-studio를 지우지 않는다 (← 4. 고른 안과 버린 안)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `dotfiles/herdr/seat/seat.py` | 새로. 「마무리」 판정 · 주석 2줄 | 10. 상세 설계 |
| `dotfiles/herdr/seat/HERDR-CHECK.md` | 새로. 버린 문서를 가리키는 말 | 10. 상세 설계 |
| `dotfiles/sync.sh` | `CONFIG_FILES`와 그 위 주석 | 10. 상세 설계 |
| `dotfiles/README.md` · `dotfiles/docs/glossary.md` | 상태판의 자리 · 진행판 표 쓰는 법 | 10. 상세 설계 |
| `.claude/rules/dotfiles-non-obvious-patterns.md` | 40 · 41줄 끝의 경로 | 10. 상세 설계 |
| `docs/mrg-2026-12-18/` · `docs/rot-2026-12-19/` · `docs/retro/` | 25곳에 덧붙임 | 10. 상세 설계 |
| harness-studio 전부 | 지운다(다른 PR) | 10. 상세 설계 |

## 요청 하나 따라가기

트랙이 묶음을 지우고 PR을 기다린다: 상태판이 그 폴더의 `phases/`를 본다 → 읽을 `index.json`이 없다 → 브랜치가 갈라진 뒤의 커밋에서 생긴 `phases/<묶음>/index.json`을 찾는다 → 지금 HEAD에 없다 → 「마무리」를 그린다. (← 10. 상세 설계)

## 테스트 전략

- 새 테스트를 두지 않는다(ADR-072). 수용 조건은 임시 복제본과 임시 HOME에서 돌려 출력으로 남긴다 (← 테스트 계획)
- `dotfiles/tests/`에 남아 있는 동기화 테스트 67개는 `sync.sh`를 고친 뒤 한 번 돌린다. 고치기 전 67개 통과(2026-12-19) (← 검증 세션)

## 배포와 롤백

- 배포: 첫 PR 머지 → 승인 뒤 `sync.sh --yes` 한 번 더 → 지휘가 화면 확인 → 승인 뒤 harness-studio 지우기 PR (← 12. 배포와 롤백)
- 롤백: 백업의 `seat.py`를 제자리로 복사하고 첫 PR을 되돌린다. harness-studio는 a8e922f에서 되살린다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- harness-studio에는 `phases/`를 만들지 않는다. 비울 레포에 작업 파일을 더하지 않으려는 것이다. 지우기는 이 문서의 목록과 AC-7로 확인한다. 결정 주체: 검증 세션(AI) (← 검증 세션)
