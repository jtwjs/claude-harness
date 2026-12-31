<!-- 이 글은 새 컴퓨터를 켰거나 구조를 잊은 내가 다음에 할 일을 찾는 글이다. 개수 · 버전 · 목록 · 설치 명령을 옮겨 적지 않는다. 긴 것은 docs/나 폴더의 README에 쓰고 여기서는 가리킨다. -->

# claude-harness

AI와 일하는 내 방식을 한 곳에 모아 둔 레포다.

- Claude Code 플러그인
- 내 컴퓨터의 Claude Code 설정
- 새 프로젝트의 코드 뼈대

한 곳에 두는 까닭은 어느 컴퓨터 · 어느 레포에서나 같은 방식으로 일하려는 것이다.

[![version](https://img.shields.io/badge/dynamic/json?url=https://raw.githubusercontent.com/jtwjs/claude-harness/main/plugins/claude-harness/.claude-plugin/plugin.json&query=$.version&label=version)](https://github.com/jtwjs/claude-harness/pulls?q=is%3Apr+is%3Amerged)
[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## 새 컴퓨터에서 세우기

1. Claude Code를 설치하고 한 번 로그인한다
2. 미리 깔 도구를 깐다
   - 무엇을 까는지는 [`dotfiles/README.md` 「빠른 시작」](dotfiles/README.md#빠른-시작)에 있다
3. 이 레포를 받기 전용으로 clone한다
   - 개발하는 checkout과 다른 폴더에 둔다
4. 그 clone에서 `dotfiles/sync.sh --first`를 돌린다
   - `~/.claude` 설정이 깔린다
   - Claude Code를 다시 켜면 플러그인은 첫 세션에서 저절로 받는다
5. 남은 것은 체크리스트대로 한다
   - 계정 로그인 · 커넥터 · 비공개 레포가 필요한 단계다
   - 전체 순서는 [「새 맥 · 새 Claude 계정 체크리스트」](dotfiles/README.md#새-맥--새-claude-계정-체크리스트)에 있다

## 프로젝트에 깔기

- 새 프로젝트: `/project-new`로 `kits/`의 코드 뼈대를 받고 `/harness-init`을 돌린다
- 있는 레포: `/harness-init`을 한 번 돌린다
- 그다음: "~기능 추가해줘"처럼 말하거나 `/sdd`로 시작한다

깔면 레포에 무엇이 남는지와 플러그인만 따로 까는 명령은 [`docs/after-install.md`](docs/after-install.md)에 있다.

## 폴더 셋의 관계

| 폴더 | 맡는 것 | 어디에 남나 |
|---|---|---|
| `plugins/claude-harness/` | 레포에서 AI와 일하는 방식(스킬 · 에이전트 · 훅 · 템플릿) | 플러그인 + 각 레포의 `.claude/` |
| `dotfiles/` | 내 맥의 Claude Code 환경(전역 CLAUDE.md · 응답 말투 · 상태줄 · 플러그인 목록 · 개인 스킬) | `~/.claude/` |
| `kits/` | 새 프로젝트의 코드 뼈대(kotlin-spring · nextjs · fullstack 등) | 새 레포의 코드 |

- 설치되는 것은 `plugins/claude-harness/`뿐이다
- 순서가 있는 작업 절차(SDD 단계 등)는 플러그인에 둔다
- 그 밖의 개인 설정은 `dotfiles/`에 둔다
- `dotfiles/`가 하네스 스크립트를 부를 때는 `~/.config/claude-harness/machine.json`의 `syncCheckout`에서 찾는다

폴더마다 자세한 것:

- [`dotfiles/README.md`](dotfiles/README.md)
- [`kits/README.md`](kits/README.md)

옮겨 온 내력(2026-12):

- `dotfiles/`: [claude-dotfiles](https://github.com/jtwjs/claude-dotfiles)에서
- `kits/`: [stack-kits](https://github.com/jtwjs/stack-kits)에서
- 옛 히스토리는 그 두 레포에 있다

## 더 보기

| 알고 싶은 것 | 여는 곳 |
|---|---|
| 단계 흐름과 사람이 멈추는 곳 | [`sdd` SKILL.md](plugins/claude-harness/skills/sdd/SKILL.md) |
| 스킬(언제 쓰나는 파일마다 `description`) | [`plugins/claude-harness/skills/`](plugins/claude-harness/skills/) |
| 에이전트 | [`plugins/claude-harness/agents/`](plugins/claude-harness/agents/) |
| 훅(무엇을 막나는 파일마다 머리 주석) | [`plugins/claude-harness/hooks/`](plugins/claude-harness/hooks/) |
| 무엇을 막고 무엇을 일부러 안 막나 | [`SECURITY.md`](SECURITY.md) |
| 낱말의 뜻 | [`glossary.md`](plugins/claude-harness/docs/glossary.md) |
| 원칙 | [`principles/INDEX.md`](plugins/claude-harness/docs/principles/INDEX.md) |
| 설치하면 레포에 생기는 것 · 업데이트 · 끄기 | [`docs/after-install.md`](docs/after-install.md) |
| 왜 이렇게 생겼나 | [`docs/design-notes.md`](docs/design-notes.md) |
| 이 레포를 고칠 때의 검증과 구조 | [`CLAUDE.md`](CLAUDE.md) |
| 변경 이력 | [머지된 PR 목록](https://github.com/jtwjs/claude-harness/pulls?q=is%3Apr+is%3Amerged) |

가져온 것:

- `how` · `no-comments`(+ `comment-hunter`) · `reframe` · `sharpen` · `statechart`는 PStack(MIT)을 고쳐 썼다
- 저작권 표기는 각 SKILL.md 끝에 있다
