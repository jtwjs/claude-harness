# ARCHITECTURE — fep: 하네스 고정 진입점

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(2판 최종본) · [PRD.md](PRD.md) · [ADR.md](ADR.md)의 ADR-062. 줄 번호는 3776bf1(0.73.0) 기준 (← 검증 세션)

## 개요

플러그인에 실행 파일 폴더 `bin/`을 새로 두고 명령 `claude-harness` 하나를 넣는다. 플러그인 글의 스크립트 경로 줄은 `${CLAUDE_PLUGIN_ROOT}` 대신 `$(claude-harness root)`를 거친다. 훅 · 스크립트 동작은 그대로다 (← 1. 한 줄 요약 · 3. 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  CC["Claude Code<br/>켜진 버전의 bin/을 PATH에"]
  BIN["bin/claude-harness<br/>root 한 줄"]:::new
  DOC["skills · agents · templates 글<br/>스크립트 경로 47줄"]:::chg
  SC["skills/*/scripts · scripts/<br/>그대로(local_verify.py 쓰는 법 2줄만)"]
  HK["hooks/hooks.json · 훅<br/>그대로"]
  T["hooks/tests/plugin-entry.sh"]:::new
  CC --> BIN
  DOC --> BIN
  DOC --> SC
  T --> BIN
  T --> DOC
  classDef new fill:#e6f4ea,stroke:#1e8e3e
  classDef chg fill:#fef7e0,stroke:#f9ab00
```

- `bin/claude-harness`: 자기 파일 위치로 플러그인 폴더를 푼다. 읽기만 한다 (← 10. 상세 설계)
- 플러그인 글: 스크립트를 부르는 줄은 `$(claude-harness root)`를 거친다. 문서 가리킴은 `${CLAUDE_PLUGIN_ROOT}` 그대로다 (← 4. 고른 안과 버린 안)
- 훅: `hooks.json`은 Claude Code가 변수를 치환해 지금도 맞다. 바꾸지 않는다 (← 맥락)

## 데이터 흐름

```mermaid
flowchart LR
  L["글의 줄<br/>python3 &quot;$(claude-harness root)/…/gate.py&quot;"] --> SH["Bash 셸"]
  SH --> P["PATH 검색"]
  P --> B["&lt;버전 폴더&gt;/bin/claude-harness"]:::new
  B --> R["&lt;버전 폴더&gt; 한 줄"]
  R --> S["&lt;버전 폴더&gt;/…/gate.py 실행"]
  classDef new fill:#e6f4ea,stroke:#1e8e3e
```

## 경계 · 의존 방향

- 개발 쪽(`hooks/tests/`) → 플러그인. 플러그인 `bin/`은 개발 쪽 파일을 불러오지 않는다 (← 검증 세션, 루트 CLAUDE.md 구조 절)
- `bin/claude-harness`는 플러그인 안 다른 파일을 불러오지 않는다. 자기 위치만 본다 (← 10. 상세 설계)

## 상태 관리 규약

- 상태 없음. 명령은 파일을 쓰지 않고 환경 변수 · 현재 폴더 · 설치 기록을 읽지 않는다 (← 10. 상세 설계)

## 불변 규칙

- `claude-harness root`의 출력은 한 줄, 플러그인 폴더 절대 경로, 끝 `/` 없음. 이 꼴은 다른 레포 글이 기대는 계약이다 (← 4. 고른 안과 버린 안)
- `hooks/hooks.json`의 `${CLAUDE_PLUGIN_ROOT}`는 바꾸지 않는다 (← 맥락)
- 원칙 문서 경로 `${CLAUDE_PLUGIN_ROOT}/docs/principles/`는 그대로다(`hooks/tests/plugin-paths.sh`) (← 맥락)
- 쌓기만 하는 기록(`docs/` 지난 설계 · ADR · 회고 · `phases/*/`)은 고치지 않는다 (← 검증 세션)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/bin/claude-harness` | 새 파일. `root` 하나 · 쓰는 법 · 링크 풀기 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/**/*.md` · `templates/.claude/references/track-brief.md` | 스크립트 경로 45줄을 `$(claude-harness root)`로 | (← 10. 상세 설계) |
| `plugins/claude-harness/scripts/local_verify.py` | 쓰는 법 두 줄(`:7` · `:78`) | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/sdd/SKILL.md` | `:45` 손 치환 지시 줄 | (← 10. 상세 설계) |
| `hooks/tests/plugin-entry.sh` | AC-1 ~ AC-5 테스트(검증 세션이 쓴다) | (← 테스트 계획) |
| `hooks/test-map.tsv` | `bin/*` 줄 · `@docs`에 새 테스트 | (← 10. 상세 설계) |
| `docs/glossary.md` | 「고정 진입점」 한 줄(지휘 허락 뒤) | (← 검증 세션) |
| 버전 파일 셋 · `docs/changes/` | 0.74.0 · 바뀐 것 | (← 12. 배포와 롤백) |

## 요청 하나 따라가기

입력: 다른 레포 세션이 `implement.md`의 판정 줄 `python3 "$(claude-harness root)/skills/sdd/scripts/tests_pass.py"`를 Bash로 부른다. 그 세션은 0.74.0을 불러왔다 (← 검증 세션)

1. 셸이 `$(claude-harness root)`를 먼저 푼다. PATH에서 `<캐시>/claude-harness/0.74.0/bin/claude-harness`를 찾는다 (← 맥락)
2. 명령이 자기 실제 위치에서 한 칸 위 `<캐시>/claude-harness/0.74.0`을 한 줄로 낸다 (← 8. 상황별 동작)
3. 셸이 `python3 "<캐시>/claude-harness/0.74.0/skills/sdd/scripts/tests_pass.py"`를 돈다 (← 3. 전체 구조)
4. 플러그인이 꺼진 레포였다면 1에서 「command not found」, 셸은 빈 경로로 `python3 "/skills/…"`를 불러 파일 없음으로 실패한다 (← 8. 상황별 동작)

## 테스트 전략

- 셸 테스트가 임시 폴더에 플러그인 폴더 사본(`.claude-plugin/plugin.json` · `bin/claude-harness`)을 만들고, 다른 현재 폴더 · PATH 링크로 불러 출력 · 종료 코드를 단언한다(AC-1 ~ AC-3) (← 테스트 계획)
- 글 검사는 지금 레포 플러그인 폴더를 훑어 스크립트 경로 줄 0건 · `sdd` 지시 줄 글자를 단언한다(AC-4 · AC-5) (← 테스트 계획)
- 실제 환경 step: 고친 플러그인 폴더를 `--plugin-dir`로 불러 원격 없는 임시 레포에서 haiku 세션이 바뀐 줄 하나를 그대로 Bash로 불러 도는지 본다(작은 유료 실측 1회) (← 검증 세션)
- AC-6 · AC-7은 릴리스 · 설치 뒤 사람이 본다 (← 사람이 볼 것)

## 배포와 롤백

- 배포: 0.74.0. 머지 뒤 릴리스 · 설치는 지휘가 정한다 (← 12. 배포와 롤백)
- 롤백: PR 되돌리기 하나. 다른 레포 글 · 지휘 메시지가 이미 `claude-harness root`를 쓰면 그 줄이 실패하므로 지휘가 같이 본다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 스크립트 경로 줄을 「`${CLAUDE_PLUGIN_ROOT}/` 뒤 경로가 `.py` · `.sh`로 끝나는 줄」로 센다. 주체: 검증 세션(구현 선택) (← 4. 고른 안과 버린 안)
- 링크는 `readlink -f` 없이 `readlink` 반복으로 푼다. 이유: 옛 macOS `readlink`에 `-f`가 없다. 주체: 검증 세션(구현 선택) (← 10. 상세 설계)
- 새 테스트는 새 파일 `plugin-entry.sh`에 둔다. `plugin-paths.sh`는 원칙 경로만 지키는 파일이라 섞지 않는다. 주체: 검증 세션(구현 선택) (← 검증 세션)
