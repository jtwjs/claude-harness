# ARCHITECTURE — hfp

> 원문은 같은 폴더 [DESIGN-DOC.md](DESIGN-DOC.md)다. 줄 끝 괄호는 출처 칸이다.

## 개요

- 카드 스크립트 하나를 고친다. 플러그인 훅 둘(식별자 검사 · 위험 명령 차단) 고침은 후속으로 미뤘다(ADR 결정 1 · 2 · 4). 새 층 · 새 파일은 테스트 파일 하나뿐이다. 레포 구조는 그대로다(루트 `CLAUDE.md` 「구조」) (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph hooks[plugins/claude-harness/hooks]
    IDS[identifier-check.sh] --> IDP[lib/identifier_check.py ★<br/>segments · strip_redirects · 변수 표 · heredoc_spans]
    BDB[block-dangerous-bash.sh ★<br/>heredoc 데이터 비움] -. import .-> IDP
    BDB --> YAML[deny-patterns.yaml ★ 주석]
  end
  subgraph scripts[plugins/claude-harness/scripts]
    CC[catalog_card.py ★ to 파일 · skipRepos]
  end
  CC --> CFG[(~/.claude/conductor.json<br/>secondBrain.skipRepos)]
  DOCS[docs/learning-level.md ★ · conductor/references/seat.md ★] --> CC
```

- `identifier_check.py`: 셸 글 읽기(조각 · 가림 · heredoc)의 한 벌. 식별자 훅과 차단 훅이 같이 쓴다 (← 10. 상세 설계)
- `block-dangerous-bash.sh`: 패턴을 맞추기 전에 heredoc 데이터를 비운다. 비우기가 실패하면 원래 명령으로 맞춘다 (← 10. 상세 설계 · 11. 공통 관심사)
- `catalog_card.py`: 카드 파일에서 `repo`를 읽고 지휘 설정 목록과 견준다 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  CMD[Bash 명령 글] --> SEG[segments<br/>리다이렉트 & 는 안 자름]
  SEG --> RED[strip_redirects] --> PT[push_targets] --> LOG[git log 대상]
  SEG --> VAR[글자 변수 표] --> BF[body_files 값 풀기] --> CHK[본문 파일 줄 검사]
  CMD --> HS[heredoc_spans] --> BL[셸 · 경로 명령 없으면 본문 비움] --> GREP[deny 패턴 grep]
```

## 경계 · 의존 방향

- 차단 훅 → `lib/identifier_check.py` 불러오기는 플러그인 안 의존이다. 개발 쪽 파일을 불러오지 않는다 (← 우리 칸)
- `catalog_card.py`는 `hooks/lib/`를 불러오지 않고 설정 파일을 직접 읽는다(지금 규칙 그대로) (← 검증 세션)

## 상태 관리 규약

- 상태 없음. 훅 · 스크립트는 한 번 부를 때마다 입력만 읽는다 (← 검증 세션)

## 불변 규칙

- `mask_quotes`의 결과 글자를 바꾸지 않는다. 식별자 훅의 고르기 · 값 지우기가 이 결과에 기댄다 (← 10. 상세 설계)
- 덜 막는 쪽은 실행되지 않는 글자에만 한정한다. heredoc은 명령 안 모든 명령이 데이터만 다루는 목록에 있을 때만 비우고, 못 푸는 변수는 막는다 (← 11. 공통 관심사)
- 알림 · 이유 글에 변수 값 · 경로 · 레포 이름을 넣지 않는다 (← 11. 공통 관심사)
- `deny-patterns.yaml`의 패턴 글자는 바꾸지 않는다 (← 10. 상세 설계)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/hooks/lib/identifier_check.py` | `segments` 자르기 고침 · `strip_redirects` · 글자 변수 표 · `heredoc_spans` | 10. 상세 설계 |
| `plugins/claude-harness/hooks/block-dangerous-bash.sh` | 인라인 파이썬에 heredoc 데이터 비우기 | 10. 상세 설계 |
| `plugins/claude-harness/hooks/deny-patterns.yaml` | 두 항목 주석의 「지나치게 막는 꼴」 고침 | 10. 상세 설계 |
| `plugins/claude-harness/scripts/catalog_card.py` | `to <파일>` · `skipRepos` | 10. 상세 설계 |
| `plugins/claude-harness/docs/learning-level.md` | 「보내기」 2 | 10. 상세 설계 |
| `plugins/claude-harness/skills/conductor/references/seat.md` | 설정 꼴 · 뜻 줄 | 10. 상세 설계 |
| `hooks/tests/identifier-check.sh`(되돌림 테스트) · `hooks/tests/rm-recursive-force.sh` · `hooks/tests/catalog-card.sh` · `hooks/test-map.tsv` | 수용 조건 테스트 · 표 | 10. 상세 설계 |
| 버전 파일 넷 | 0.83.0 | 12. 배포와 롤백 |

## 요청 하나 따라가기

`git push -u origin HEAD 2>&1 | tail -3` → `segments`가 `|`에서만 잘라 조각 `git push -u origin HEAD 2>&1` · `tail -3` → push 조각에서 `strip_redirects`가 `2>&1`을 지움 → 낱말 `git push -u origin HEAD` → 대상 `HEAD` → `git log HEAD --not --remotes` → 식별자 없음 → 종료 0 (← 8. 상황별 동작)

## 테스트 전략

- 훅은 셸 진입점으로 부른다(`identifier-check.sh` · `block-dangerous-bash.sh`에 훅 입력 JSON). 카드는 `catalog_card.py`를 직접 부른다. 가짜 HOME · 가짜 지휘 설정만 쓴다 (← 테스트 계획)
- 진짜 위험 입력이 막히는 케이스(AC-2 · AC-5 · AC-6 · AC-8)를 통과 케이스와 같은 수준으로 둔다 (← 11. 공통 관심사)

## 배포와 롤백

- 0.83.0. 되돌리면 오탐이 돌아오고 거르기가 사라진다. 설정 칸은 남아도 해가 없다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- redirect-not-refspec: 리다이렉트 빼기 · 조각 자르기 고침. 주체: 트랙(보안 경계를 바꾸지 않는 구현 선택) (← 4. 고른 안과 버린 안)
- 차단 훅이 heredoc 읽기를 식별자 검사 모듈에서 가져다 쓴다(한 벌). 주체: 검증 세션(구현 선택) (← 10. 상세 설계)
