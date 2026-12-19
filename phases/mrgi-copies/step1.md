# Step 1: readme-one

## 읽어야 할 파일

- docs/mrg-2026-12-18/INVENTORY.md C1 · C5, DESIGN-DOC.md 「PR-5 사본 정리」 줄
- 루트 `README.md`(1 ~ 46줄 · 「더 보기」), `dotfiles/README.md`(1 ~ 24줄), `kits/README.md`(1 ~ 22줄)

## 의도

- 「세 레포의 관계」 설명이 세 README에 따로 있다(C1). 이제 레포가 하나라 이 설명을 루트 `README.md` 한 곳에만 둔다. 하나만 고쳐도 낡지 않게 하려는 것이다
- 옛 레포(claude-dotfiles · stack-kits) 링크를 「옛 히스토리」 자리로만 남긴다(C5)

## 작업

1. 루트 `README.md`에 절 하나를 새로 둔다: `## 폴더 셋의 관계`. 「왜 만들었나」 바로 앞에 둔다
   - 그림(코드 블록):
     ```
     새 맥       dotfiles/sync.sh(받기 전용 clone)  →  ~/.claude 설정 + 플러그인 자동 설치
     새 프로젝트  /project-new  →  kits/<kit> 코드 뼈대(degit)  →  /harness-init
     기존 레포    /harness-init
     ```
   - 표 3줄: 폴더 · 맡는 것 · 어디에 남나
     - `plugins/claude-harness/` — 레포에서 AI와 일하는 방식(스킬 · 에이전트 · 훅 · 템플릿) — 플러그인 + 각 레포의 `.claude/`
     - `dotfiles/` — 내 맥의 Claude Code 환경(전역 CLAUDE.md · 응답 말투 · 상태줄 · 플러그인 목록 · 개인 스킬) — `~/.claude/`
     - `kits/` — 새 프로젝트의 코드 뼈대(kotlin-spring · nextjs · fullstack 등) — 새 레포의 코드
   - 경계 한 줄: 작업 절차(SDD 단계처럼 순서가 있는 것)는 플러그인, 그 밖의 개인 설정은 `dotfiles/`. `dotfiles/`가 하네스 스크립트를 부를 때는 `~/.config/claude-harness/machine.json`의 `syncCheckout`에서 찾는다(dotfiles README 지금 글자 그대로 옮김)
   - 옛 레포 한 줄: 「`dotfiles/`는 claude-dotfiles, `kits/`는 stack-kits에서 2026-12에 옮겼다. 옛 히스토리는 그 두 레포에 있다」 + 두 링크
2. 루트 `README.md` 「더 보기」의 「함께 쓰는 레포」 줄을 지운다(1이 대신한다)
3. `dotfiles/README.md`
   - 제목 `# claude-dotfiles` → `# dotfiles`
   - 「세 레포의 관계」 절(그림 · 표 · 경계 줄)을 지우고, 머리 인용 아래에 한 줄: 「세 폴더의 관계는 [루트 README](../README.md#폴더-셋의-관계)에 있다」
   - 6줄 「…위한 레포다. 명령은 `./sync.sh` 하나다」 → 「…위한 폴더다. 명령은 `dotfiles/sync.sh` 하나다」
4. `kits/README.md`: 「세 레포의 관계」 절과 「📍 지금 여기」 줄을 지우고 3과 같은 한 줄을 둔다(링크 `../README.md#폴더-셋의-관계`)
5. `dotfiles/CLAUDE.md` 1줄 제목 `# claude-dotfiles`면 `# dotfiles`로(규칙 파일이다 — 그 한 줄만, 사용자 확인)
6. 다른 줄은 건드리지 않는다. 「맥 전환」 절 · 옛 폴더 읽기(paths.json `legacyDir`)는 이 step 밖이다(다음 step, 지휘 답 기다림)

## 확인

- `grep -rln "세 레포의 관계" --include=*.md . | grep -v '^./docs/\|^./phases/'` → 0줄
- `grep -rn "폴더 셋의 관계" README.md` → 1줄(절 제목)
- `grep -rn "github.com/jtwjs/claude-dotfiles\|github.com/jtwjs/stack-kits" README.md dotfiles kits plugins` → 루트 README 옛 레포 한 줄의 두 링크뿐
- `bash scripts/syntax-check.sh` 종료 0
- 더한 줄에 사람 이름 · 홈 절대 경로 없음

## 커밋

- `docs: 세 폴더의 관계를 루트 README 한 곳으로 · 옛 레포 링크는 히스토리 자리만 (mrgi-copies step 1, ADR-071)` — 규칙 파일(5)은 같은 커밋에 넣되 커밋 전 사용자 확인
- push 하지 않는다
