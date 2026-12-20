---
name: commit
description: 커밋을 시킬 때("커밋해줘"·"스테이징된 거 커밋해줘"·"나눠서 커밋해", `sdd` ⑤ 마무리 포함) git 상태를 보기 전에 먼저 부른다 — 변경을 논리 단위로 나눠 한국어 메시지로 커밋한다.
disable-model-invocation: false
---

**원칙**: 판단 전에 `${CLAUDE_PLUGIN_ROOT}/docs/principles/INDEX.md`를 보고, 쓰는 원칙은 원문을 읽는다.

## 사전 준비

`.claude/harness.json`의 `verify`를 순서대로 실행한다(CLAUDE.md에 적힌 시퀀스는 그 사본이다). 각 단계에서 바뀐 파일도 관련 커밋에 포함한다.
나눔 모드 구현 세션은 `verify`의 test를 돌리지 않는다. 타입 검사 · 린트 · 빌드만 돌린다(하네스 레포 ADR-037).

## git 맥락 수집

- `git diff`
- `git diff --name-only`
- `git log --oneline -5`

## 커밋 분리 원칙

- 기능 단위 또는 변경 목적 기준으로 분리
- 서로 관련 없는 변경은 분리

## 커밋 메시지 형식

`<type>: 한 줄 요약` (한국어). `.claude/harness.json`의 `git.commitScope`가 `true`일 때만 `<type>(<scope>):`를 쓴다 — 아니면 영역/패키지는 본문에 서술.

## 출력 형식

```
## 커밋 1
**포함 파일/범위:** …
**메시지:**
feat: 한 줄 요약

(선택) 본문: 영역·의도·주의사항

## 커밋 2
…
```

## 실행

1. 위 형식으로 **커밋 계획을 먼저 출력**한다(파일 범위·메시지).
2. **사용자 승인 뒤 실행**한다 — 단, `sdd` 마무리에서 불렸으면 묻지 않고 실행한다. 세션 하나 모드는 push와 PR 전에 마무리에서 멈춘다(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md`).
3. 실행 뒤 `git log --oneline -n <개수>`로 만들어진 커밋을 보여주고, 끝에 `쓴 원칙: <INDEX 이름|없음> · 바뀐 결정: <원칙을 읽고 달라진 판단 한 줄|없음>` 한 줄을 단다. `--no-verify`·`--amend`(사용자 요청 없이)·force 류는 쓰지 않는다.
4. 커밋까지만 한다. push · PR은 사용자가 따로 시켰거나, 그 일이 든 계획을 승인했을 때만 한다.

`harness.json.release.tool`이 `changesets`이고 사용자 영향 변경인데 `.changeset/*.md`가 없으면, 커밋 계획 끝에 "먼저 `/changeset`실행 필요 (예상 bump: {patch|minor|major})" 한 줄을 덧붙인다. 대상 패키지 판정 근거는 `${CLAUDE_PLUGIN_ROOT}/skills/changeset/SKILL.md`를 따른다.
