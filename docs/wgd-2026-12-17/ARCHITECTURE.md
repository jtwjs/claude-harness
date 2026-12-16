# ARCHITECTURE — wgd: 워크트리 경계 가드 · 프롬프트 파일 통째 읽기

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(2판 최종본) · [PRD.md](PRD.md). 기술 결정은 [ADR.md](ADR.md) ADR-064. 줄 번호는 11b91f8(0.76.1) 기준이다 (← 검증 세션)

## 개요

플러그인 PreToolUse 훅 둘을 더한다. 둘 다 셸 껍데기가 먼저 「링크된 워크트리에서 연 세션인가」를 git 한 번으로 보고, 아니면 python3을 띄우지 않고 끝난다. 워크트리 세션이면 python 본체가 판정한다. 셸 명령 읽기는 `identifier_check.py`의 가림 함수를 가져다 쓰고, 판정이 애매하면 통과시킨다 (← 3. 전체 구조 · 4. 고른 안과 버린 안)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  subgraph CC[Claude Code]
    T[도구 호출 Write · Edit · Bash · Read]
  end
  subgraph Hooks[플러그인 hooks/ · 이번에 더함 ★]
    G[worktree-guard.sh ★<br/>워크트리 판별 · 결과 기록]
    W[whole-read.sh ★<br/>워크트리 판별 · 결과 기록]
  end
  subgraph Lib[hooks/lib/]
    GP[worktree_guard.py ★<br/>쓰기 대상 판정]
    WP[whole_read.py ★<br/>일부 읽기 판정 · 기록]
    WS[worktree_session.py ★<br/>안 폴더 · 경로 풀기 · 명령 조각]
    IC[identifier_check.py<br/>mask_quotes · strip_prefix 그대로]
    HL[hook-log.sh 그대로]
  end
  T --> G --> GP
  T --> W --> WP
  GP --> WS
  WP --> WS
  WS --> IC
  G --> HL
  W --> HL
```

- `worktree-guard.sh` · `whole-read.sh`: 훅 입구. `CLAUDE_PROJECT_DIR`(없으면 지금 폴더)에서 `git rev-parse --path-format=absolute --git-dir --git-common-dir`를 한 번 부르고, 두 값이 같거나 git이 실패하면 `notworktree`로 끝난다. 워크트리 세션이면 python3이 있는지 보고 본체에 표준 입력을 넘긴다. 종료 코드를 그대로 돌려주고 훅 기록 한 줄을 남긴다 (← 10. 상세 설계)
- `worktree_session.py`: 두 본체가 같이 쓴다. 안 폴더 목록(세션 워크트리 + `git worktree list --porcelain`의 링크된 워크트리, 본 클론 뺌) · 경로 풀기(`~` 펼침 · 조각 폴더 기준 · 정규화 · 실제 경로) · 명령을 조각(구분자 포함)과 낱말 · 리다이렉트 대상으로 나누기 (← 10. 상세 설계)
- `worktree_guard.py`: Write · Edit `file_path`와 Bash 쓰기 꼴의 대상을 안 폴더 · 예외 폴더와 견준다 (← 10. 상세 설계)
- `whole_read.py`: Read 줄 범위와 Bash 일부 읽기 꼴이 프롬프트 파일을 가리키는지 보고, 통째 읽기 기록과 견준다. 통째 읽기(Read 줄 범위 없음 · 파이프 없는 `cat`)를 기록에 적는다 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  IN[훅 입력 JSON<br/>session_id · cwd · tool_name · tool_input] --> SH{셸: git-dir ≠ common-dir}
  SH -- 같음 · 실패 --> P0[종료 0 notworktree]
  SH -- 다름 --> PY[python 본체]
  WT[(git worktree list)] --> PY
  PY -- 가드 --> J1{밖 · 예외 아님?}
  J1 -- 예 --> B1[종료 2 · stderr 안내]
  J1 -- 아니오 · 못 풂 --> P1[종료 0]
  PY -- 통째 읽기 --> J2{프롬프트 파일 일부 · 기록 없음 · 상한 이하?}
  REC[(TMPDIR/claude-harness-whole-read/session_id)] <--> J2
  J2 -- 예 --> B2[종료 2 · stderr 안내]
  J2 -- 아니오 --> P2[종료 0]
```

## 경계 · 의존 방향

- 새 파일은 모두 플러그인 `hooks/` 안이다. 개발 쪽 파일(`hooks/tests/` · `scripts/`)을 불러오지 않는다 (← 우리 칸)
- `worktree_session.py`는 `identifier_check.py`에서 `mask_quotes` · `strip_prefix`만 가져다 쓴다. `identifier_check.py`는 바꾸지 않는다 (← 검증 세션)
- 두 본체는 서로 부르지 않는다. 같이 쓰는 것은 `worktree_session.py` 하나다 (← 검증 세션)

## 상태 관리 규약

- 가드는 상태가 없다. 호출마다 git으로 안 폴더를 다시 읽는다 (← 검증 세션)
- 통째 읽기 기록: `${TMPDIR:-/tmp}/claude-harness-whole-read/<session_id>` 한 파일, 한 줄에 실제 경로 하나. `session_id`가 `[A-Za-z0-9_-]{1,128}`가 아니면 기록을 읽지도 쓰지도 않고 통과시킨다. 적기는 덧붙이기만 한다. 지우는 일은 없다(임시 폴더 정리에 맡긴다) (← 4. 고른 안과 버린 안 · 검증 세션)

## 불변 규칙

- 워크트리 세션이 아니면 두 훅은 python3을 띄우지 않고 종료 0 · 출력 없음이다 (← 4. 고른 안과 버린 안)
- 판정이 애매하면 통과다: 풀 수 없는 경로 · 가림이 못 닫힘(끝 표시 없는 heredoc 포함) · 파일을 특정할 수 없는 명령 · 본체 예외는 종료 0이다. 본체 예외는 stderr 한 줄을 남긴다 (← 4. 고른 안과 버린 안)
- 막을 때는 종료 2와 stderr 안내다. 명령 안 우회 접두어는 없다 (← 4. 고른 안과 버린 안)
- 훅 기록에는 결과와 걸린 종류만 남기고 경로 원문은 남기지 않는다 (← 8. 상황별 동작)
- 읽기는 막지 않는다(가드). 통째 읽기는 막지 않는다(통째 읽기 훅) (← 6. 목표와 비목표)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/hooks/worktree-guard.sh` | 새로. 워크트리 판별 · python 본체 호출 · 훅 기록 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/whole-read.sh` | 새로. 같은 꼴 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/lib/worktree_session.py` | 새로. 안 폴더 · 경로 풀기 · 명령 조각 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/lib/worktree_guard.py` | 새로. 쓰기 대상 판정 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/lib/whole_read.py` | 새로. 일부 읽기 판정 · 기록 | (← 10. 상세 설계) |
| `plugins/claude-harness/hooks/hooks.json` | PreToolUse `Bash`에 두 훅, `Write|Edit`에 가드, 새 `Read` matcher에 통째 읽기 | (← 10. 상세 설계) |
| `hooks/tests/worktree-guard.sh` · `hooks/tests/whole-read.sh` | 새로. 테스트 | (← 테스트 계획) |
| `hooks/test-map.tsv` | 새 파일 줄 · `@hooks`에 새 테스트 | (← 검증 세션) |
| `README.md` | 훅 표 두 줄 · 훅 개수 줄 | (← 10. 상세 설계) |
| `docs/glossary.md` | 「워크트리 세션」 · 「프롬프트 파일」 | (← 검증 세션) |
| 버전 파일 · `docs/changes/0.77.0.md` | 0.77.0(새 기능) | (← 12. 배포와 롤백) |

## phase 나눔

phase 하나(`phases/wgd/`), 구현 세션 하나, 동시에 도는 phase 없음. 두 훅이 `hooks.json` · `test-map.tsv` · README를 같이 고쳐서, 나누면 합칠 때 같은 줄이 겹친다. step은 공통 판별 + 가드 Write/Edit → 가드 Bash → 통째 읽기 Read → 통째 읽기 Bash → 문서 → 실제 환경 순이다 (← 검증 세션)

## 요청 하나 따라가기

트랙 워크트리 세션이 Bash `echo x > <본 클론>/a.txt`를 부른다 → `worktree-guard.sh`가 `CLAUDE_PROJECT_DIR`에서 git-dir ≠ common-dir를 보고 워크트리 세션으로 판정 → `worktree_guard.py`가 입력을 읽고 `worktree_session.py`로 명령을 조각 하나 · 리다이렉트 대상 `<본 클론>/a.txt`로 나눈다 → 대상을 실제 경로로 풀면 안 폴더(세션 워크트리 · 같은 레포 링크된 워크트리)와 예외 폴더 어디에도 없다 → stderr 안내와 종료 2 → 훅 기록 `blocked redirect` → Claude Code가 명령을 실행하지 않고 안내를 세션에 돌려준다 (← 8. 상황별 동작)

## 테스트 전략

- 훅 테스트(`hooks/tests/*.sh`, `hooks/test.sh`가 source): 임시 폴더에 git 레포 · `git worktree add` 링크된 워크트리 · git 아닌 폴더 · 가짜 HOME · 가짜 `TMPDIR` · 가짜 훅 기록을 만들고, 훅에 Claude Code 훅 입력 JSON을 넣어 종료 코드 · stderr를 본다. `CLAUDE_PROJECT_DIR`을 세션 폴더로 준다. 실제 `~/.claude`를 읽지 않는다 (← 테스트 계획)
- 실제 환경 step: 이 트랙 워크트리에서 플러그인 폴더를 실은 진짜 Claude Code 세션(작은 유료 실측)과 git 아닌 폴더 세션으로 막힘 · 통과 장면을 돌려 출력을 남긴다. 가장 큰 SKILL.md를 Read 한 번으로 읽어 크기 상한 가정을 본다 (← 테스트 계획 · 검증 세션)

## 배포와 롤백

- 배포: 0.77.0(새 기능, minor). 플러그인을 업데이트하면 바로 켜진다. 워크트리 세션이 아니면 바뀌는 것이 없다 (← 12. 배포와 롤백)
- 롤백: `hooks.json`에서 두 훅 줄을 지운 버전을 낸다. 데이터 변경이 없다. 통째 읽기 기록은 임시 파일이라 남아도 해가 없다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 셸 가림은 새로 짜지 않고 `identifier_check.mask_quotes` · `strip_prefix`를 가져다 쓴다. 대안: 새로 짜기(리뷰 세 회차를 거친 꼴을 버린다) · 공통 모듈로 옮기기(`identifier_check.py`를 고쳐 외과적 수정을 넘는다). 결정 주체: 검증 세션(트랙이 정함) (← 검증 세션)
- 「덜 가림」 방향을 가드 쪽에서 맞춘다: 끝 표시를 못 찾은 heredoc이 있으면 그 명령의 쓰기 판정을 하지 않고 통과시킨다. 결정 주체: 검증 세션(질문 5 답에서 나옴) (← 검증 세션)
- git 쓰기 하위 명령: `add` · `am` · `apply` · `checkout` · `cherry-pick` · `clean` · `commit` · `merge` · `mv` · `pull` · `rebase` · `reset` · `restore` · `revert` · `rm` · `stash` · `switch`. `push` · `fetch` · `branch` · `tag` · `worktree`는 판정하지 않는다(파일을 바꾸지 않거나 `sdd` 절차가 쓴다). 결정 주체: 검증 세션 (← 검증 세션)
- 크기 상한 60,000바이트[가정], 실제 환경 step 실측으로 맞춘다. 결정 주체: 검증 세션(질문 11 답의 「실측으로 맞춘다」) (← 9. 열린 질문과 누가 정하나)
- 통째 읽기 기록을 대화 기록(`transcript_path`)에서 찾지 않고 임시 파일에 적는다. 대안: 호출마다 대화 기록을 읽기(수 MB를 매번 읽는다). 결정 주체: 검증 세션 (← 검증 세션)
