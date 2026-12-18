# Step 4: live-paths

## 읽어야 할 파일

- docs/mrg-2026-12-18/DESIGN-DOC.md 「10. 상세 설계」 PR-1 줄(끝 기준 · 재는 법)

## 의도

- 실제 환경 step(검증 세션이 돈다). 수용 조건 테스트가 다 통과해도 진짜 `gh` · 진짜 훅 입력에서 깨지는 것을 리뷰 전에 찾는다. 「동작이 같다」를 실제 stack-kits로 본다

## 작업

검증 세션이 아래를 돌리고 명령과 출력을 `summary`에 남긴다. 바꿀 파일은 없다.

1. `python3 plugins/claude-harness/hooks/lib/paths.py get kits.repoPath` → `jtwjs/stack-kits`
2. `python3 plugins/claude-harness/skills/project-new/scripts/kit_source.py list` → kit 4개. `tags` 첫 줄이 stack-kits 최신 태그(`git ls-remote --tags`로 대조). `ref nextjs <그 태그>`
3. 2의 ref로 스크래치 폴더에 `npx --yes degit <ref> <폴더>` 한 kit. 받은 파일 수 · 종료 코드
4. 이 레포 훅(`plugins/claude-harness/hooks/identifier-check.sh`)에 가린 push 입력(스크래치 레포, 낱말 없는 커밋)을 흘려 종료 코드 · stderr 첫 줄. 이 맥 목록이 옛 자리에만 있으면 안내 한 줄이 나와야 한다. 목록 낱말은 출력에 옮기지 않는다
5. 계약 밖 박힌 자리 다시 세기(before: 2026-12-18 main 8f369dd에서 kit 주소 8줄 — project-new `SKILL.md` 5 · 템플릿 3, 비공개 목록 자리 6줄 — `README.md:98` · 훅 2 · `glossary.md:48` · 테스트 2). 같은 `grep`으로 after를 센다(`docs/changes/` · 날짜 폴더 · `paths.json` 빼고)

## Acceptance Criteria

- 해당 없음: 측정 step. `summary`에 명령 · 출력 · 숫자를 남긴다

## 금지사항

- 진짜 레포에 push · 태그를 만들지 않는다. 스크래치 폴더 밖에 쓰지 않는다.
