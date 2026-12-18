# Step 4: review-fix-1

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/ADR.md 결정 5(2026-12-19 고친 문장)
- 고칠 파일 여섯(아래 표)
- `hooks/tests/kits-layout.sh` — 검증 세션이 조인 테스트(고치지 않는다)

## 의도

- 새 맥락 리뷰 1회차(8286a7a)의 🟡 둘과 🟢 하나를 고친다. 동작은 바뀌지 않는다(글 · 주석만)
  - 🟡 detekt 출처가 그 사실이 없는 파일(`kits/README.md`)을 가리킨다 — step 2 지시 오류
  - 🟡 「PR · main push CI 없음(ADR-034)」 글 셋이 kit CI 예외를 모른다(소유 경로 밖, 지휘 승인 2026-12-19). `CLAUDE.md`는 규칙 diff다
  - 🟢 템플릿 실측 출처 셋의 괄호가 겹친다

## 작업

| 파일:줄 | 지금 | 바꾼 꼴 |
|---|---|---|
| `plugins/claude-harness/templates/stacks/be/kotlin-spring/pack.md:10` | `(하네스 레포 \`kits/README.md\`)` | `(하네스 레포 \`kits/kotlin-spring/README.md\`)` |
| `plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md:16` | `2026-12 kit 실측(하네스 레포 \`kits/kotlin-spring\`)(2.4.21에서` | `2026-12 kit 실측(하네스 레포 \`kits/kotlin-spring\`, 2.4.21에서` |
| `plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md:17` | `(2026-09-27 kit 실측(하네스 레포 \`kits/kotlin-spring\`): 플래그` | `(2026-09-27 kit 실측, 하네스 레포 \`kits/kotlin-spring\`: 플래그` |
| `plugins/claude-harness/templates/stacks/fe/nextjs/pack.md:11` | `(kit 실측(하네스 레포 \`kits/nextjs\`))` | `(kit 실측, 하네스 레포 \`kits/nextjs\`)` |
| `CLAUDE.md:8` | `이 레포는 PR · main push에 CI를 돌리지 않는다(ADR-034).` | `이 레포는 PR · main push에 하네스 CI를 돌리지 않는다(ADR-034). \`kits/**\`를 바꾼 push에만 kit CI(\`kits.yml\`)가 돌고, 머지 가드는 PR 머리 커밋의 그 체크도 본다. 머리가 \`kits/\` 밖 커밋이면 kit 체크가 없으니 \`kits/\`를 마지막으로 바꾼 커밋의 \`ci-gate\`를 본다(ADR-071 결정 5).` |
| `README.md:166` | `PR · main push CI는 없다(로컬 검증 체크, ADR-034)` | `PR · main push CI는 없다(로컬 검증 체크, ADR-034. \`kits/**\` push의 kit CI 빼고, ADR-071)` |
| `.github/workflows/full.yml:4` | `PR · main push CI 는 없다(ADR-034).` | `PR · main push CI 는 없다(ADR-034. kits/** push 의 kit CI 빼고, ADR-071).` |

- 각 줄은 표의 「지금」 글자만 바꾼다. 「지금」 글자가 그 줄에 없으면 멈추고 검증 세션에 알린다
- `CLAUDE.md:8`의 나머지 문장(`bash scripts/local-verify.sh` · `local-test` 설명)은 그대로 둔다
- CRITICAL: `.github/workflows/` 아래 파일에 PR 이벤트 이름 낱말(`pull_` 로 시작하는 그 낱말)을 쓰지 않는다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축: 해당 없음: 글 · 주석만 바꾼다. 테스트는 검증 세션이 `kits-layout.sh`를 조였다(`paths-ignore` 변이 · 결과 줄 수, 리뷰 🟢)
- 본 동작: 바뀐 일곱 줄이 표의 「바꾼 꼴」과 같다 — 검증 세션이 diff로 본다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 표 밖 줄 diff 0.
3. 결과는 검증 세션이 `phases/mrgi-kits/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/changes/` · `docs/retro/`)은 고치지 않는다. ADR-034 머리 갱신 줄과 ADR-071은 검증 세션이 고쳤다.
- `kits/` 아래 파일은 고치지 않는다.
