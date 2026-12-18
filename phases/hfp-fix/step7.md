# Step 7: card-filter-gaps

## 읽어야 할 파일

- docs/hfp-2026-12-18/ADR.md 결정 5
- plugins/claude-harness/scripts/catalog_card.py `check` · `to`

## 의도

- 최종 리뷰(a7cd876) 🟡 둘: 「모으지 않는 레포」 카드가 걸러지지 않고 보내지는 길
  - a7cd876-1: 열쇠 줄에 `repo=`가 둘이면 `to`는 첫 값, `check`는 마지막 값을 읽는다
  - a7cd876-2: skipRepos 항목 꼴 검사가 카드 repo 꼴 검사보다 느슨하다(`.git` 꼬리 · `.` · `..` 조각이 통과해 아무것과도 안 맞는다)

## 작업

- `to`: 열쇠 줄에 `repo` 열쇠가 둘 이상이면 종료 1(보내지 않음)
- `check`의 repo 꼴 판정(정규식 + `.git` 꼬리 + `.` · `..` 조각)을 함수 하나로 빼서, `check`와 `to`의 skipRepos 항목 검사가 같이 쓴다

## Acceptance Criteria

- `cc-to-dup-repo-key` · `cc-to-skip-bad-shape-dotgit` 통과, 기존 케이스 그대로 통과

## 검증 절차

1. 검증 세션이 `tests_unchanged.py 82590567bef28deb153ebcb0bbaf6dc1b1523d15` · `tests_pass.py`로 판정한다

## 금지사항

- 테스트 파일 · 훅 파일 · 문서를 고치지 않는다
- 이유 줄에 레포 이름을 넣지 않는다
