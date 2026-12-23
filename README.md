<!-- 이 글은 처음 온 사람이 읽는 짧은 소개다. 개수 · 버전 · 목록을 옮겨 적지 않는다. 긴 것은 docs/에 쓰고 여기서는 가리킨다. -->

# claude-harness

레포와 세션이 바뀔 때마다 AI에게 같은 설명을 다시 하고, 같은 실수를 다시 고치게 된다. claude-harness는 일하는 방식을 한 번 적어 두고 어느 레포에나 깔아 쓰는 Claude Code 플러그인이다.

A Korean-language Claude Code plugin that sets up a spec-first workflow (plan → implement → review → reflect → ship) in your repo.

[![version](https://img.shields.io/badge/dynamic/json?url=https://raw.githubusercontent.com/jtwjs/claude-harness/main/plugins/claude-harness/.claude-plugin/plugin.json&query=$.version&label=version)](https://github.com/jtwjs/claude-harness/pulls?q=is%3Apr+is%3Amerged)
[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

- 기능 · 버그 작업을 계획 → 구현 → 리뷰 → 회고 → 마무리로 잇고, 정해 둔 곳에서만 사람에게 묻는다
- 위험한 명령은 훅이 막거나 알린다
- 레포마다 다른 것(검증 명령 · 규칙)은 그 레포의 `.claude/`에 적어 둔다

개인 작업 방식을 기준으로 만든 것이라 필요한 것만 골라 쓰길 권한다.

## 설치

```bash
/plugin marketplace add jtwjs/claude-harness
/plugin install claude-harness@jtwjs-plugins
```

대상 레포에서 `/harness-init`을 한 번 돌리고(새 프로젝트는 `/project-new`), 그다음부터는 "~기능 추가해줘"처럼 말하거나 `/sdd`로 시작한다. 필요한 것: git · python3 · (선택) gh.

## 폴더 셋의 관계

```
새 맥       dotfiles/sync.sh(받기 전용 clone)  →  ~/.claude 설정 + 플러그인 자동 설치
새 프로젝트  /project-new  →  kits/<kit> 코드 뼈대(degit)  →  /harness-init
기존 레포    /harness-init
```

| 폴더 | 맡는 것 | 어디에 남나 |
|---|---|---|
| `plugins/claude-harness/` | 레포에서 AI와 일하는 방식(스킬 · 에이전트 · 훅 · 템플릿) | 플러그인 + 각 레포의 `.claude/` |
| `dotfiles/` | 내 맥의 Claude Code 환경(전역 CLAUDE.md · 응답 말투 · 상태줄 · 플러그인 목록 · 개인 스킬) | `~/.claude/` |
| `kits/` | 새 프로젝트의 코드 뼈대(kotlin-spring · nextjs · fullstack 등) | 새 레포의 코드 |

설치되는 것은 `plugins/claude-harness/`뿐이다. 경계: 작업 절차(SDD 단계처럼 순서가 있는 것)는 플러그인, 그 밖의 개인 설정은 `dotfiles/`. `dotfiles/`가 하네스 스크립트를 부를 때는 `~/.config/claude-harness/machine.json`의 `syncCheckout`에서 찾는다.

새 맥에서 같은 환경을 세우는 절차는 [`dotfiles/README.md`](dotfiles/README.md) 「빠른 시작」에 있다. 새 프로젝트의 코드 뼈대는 [`kits/README.md`](kits/README.md)에 있다.

`dotfiles/`는 [claude-dotfiles](https://github.com/jtwjs/claude-dotfiles), `kits/`는 [stack-kits](https://github.com/jtwjs/stack-kits)에서 2026-12에 옮겼다. 옛 히스토리는 그 두 레포에 있다.

## 더 보기

| 알고 싶은 것 | 여는 곳 |
|---|---|
| 단계 흐름과 사람이 멈추는 곳 | [`sdd` SKILL.md](plugins/claude-harness/skills/sdd/SKILL.md) |
| 스킬(언제 쓰나는 파일마다 `description`) | [`plugins/claude-harness/skills/`](plugins/claude-harness/skills/) |
| 에이전트 | [`plugins/claude-harness/agents/`](plugins/claude-harness/agents/) |
| 훅(무엇을 막나는 파일마다 머리 주석) | [`plugins/claude-harness/hooks/`](plugins/claude-harness/hooks/) |
| 낱말의 뜻 | [`terms.md`](plugins/claude-harness/docs/terms.md) |
| 원칙 | [`principles/INDEX.md`](plugins/claude-harness/docs/principles/INDEX.md) |
| 설치하면 레포에 생기는 것 · 업데이트 · 끄기 | [`docs/after-install.md`](docs/after-install.md) |
| 왜 이렇게 생겼나 | [`docs/design-notes.md`](docs/design-notes.md) |
| 이 레포를 고칠 때의 검증과 구조 | [`CLAUDE.md`](CLAUDE.md) |
| 변경 이력 | [머지된 PR 목록](https://github.com/jtwjs/claude-harness/pulls?q=is%3Apr+is%3Amerged) |

가져온 것: `how` · `no-comments`(+ `comment-hunter`) · `reframe` · `sharpen` · `statechart`는 PStack(MIT)을 고쳐 썼다. 저작권 표기는 각 SKILL.md 끝에 있다.
