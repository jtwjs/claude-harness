# Step 5: review-fix-2

## 읽어야 할 파일

- CLAUDE.md:8, docs/mrg-2026-12-18/ADR.md 결정 5(2026-12-19 다시 고친 문장)

## 의도

- 새 맥락 리뷰 2회차(cfc3261) 🟡 하나: step 4가 넣은 `CLAUDE.md:8` 문장이 실측과 반대다. kit 체크는 `kits/`를 바꾼 커밋이 아니라 kits 변경이 든 push의 머리 커밋에 붙는다(PR-2 실측: kits를 바꾼 0aa3b15에 체크 0개, 그 push의 머리 23aeee1에 7개). 그 문장대로 하면 체크 없는 커밋을 보고 오판한다

## 작업

| 파일:줄 | 지금 | 바꾼 꼴 |
|---|---|---|
| `CLAUDE.md:8` | `머리가 \`kits/\` 밖 커밋이면 kit 체크가 없으니 \`kits/\`를 마지막으로 바꾼 커밋의 \`ci-gate\`를 본다(ADR-071 결정 5).` | `kit 체크는 kits 변경이 든 push의 머리 커밋에 붙어서, 그 뒤 kits 변경 없는 push로 머리가 바뀌면 머리에는 없다. 그때는 마지막 kit 실행(\`gh run list --workflow kits.yml --branch <브랜치> -L 1\`)의 \`headSha\`가 \`kits/\` 마지막 변경을 품는지 본다(ADR-071 결정 5).` |

- 「지금」 글자만 바꾼다. 없으면 멈추고 알린다. 줄의 나머지는 그대로
- `CLAUDE.md`는 규칙 파일이다. 지휘 승인(2026-12-19)이 있고, 구현 세션 규칙대로 사용자 확인을 받는다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축: 해당 없음: 글 한 줄. 테스트는 검증 세션이 `kits-layout.sh`에 부정 패턴(`!`) 금지를 더했다(리뷰 🟢)

## 금지사항

- 표 밖 수정 · 테스트 파일 수정 · `--no-verify` 금지.
