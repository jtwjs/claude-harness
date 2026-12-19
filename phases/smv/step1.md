# Step 1: move-seat

## 읽어야 할 파일

- CLAUDE.md, docs/smv-2026-12-19/{PRD,ARCHITECTURE,ADR}.md
- `../harness-studio-smv/seat/seat.py` · `../harness-studio-smv/seat/HERDR-CHECK.md`(옮길 원본, 읽기만)

## 의도

- 채우는 수용 조건: AC-1 · AC-4. 상태판의 정본을 이 레포에 만들고 「마무리」를 보이게 한다
- `tdd: false` 사유: ADR-072(이 레포는 테스트를 두지 않는다)

## 작업

1. 원본 둘을 `dotfiles/herdr/seat/seat.py`(실행 권한 유지) · `dotfiles/herdr/seat/HERDR-CHECK.md`로 복사한다. 복사만 한 커밋을 먼저 만든다. 다음 커밋에서 바꾼 줄만 보이게 하려는 것이다.
2. 둘째 커밋에서 아래만 고친다.
   - `seat.py`에 이 수정을 그대로 넣는다:

```diff
--- a/dotfiles/herdr/seat/seat.py
+++ b/dotfiles/herdr/seat/seat.py
@@ -2479,15 +2479,34 @@ def _phases_done(path: str) -> bool:
     return True
 
 
+def _phases_removed(path: str) -> bool:
+    """이 브랜치의 커밋에서 생긴 phases/*/index.json이 지금 HEAD에 없으면 참(마무리 때 지운 묶음, ADR-074).
+    기준 브랜치에 있던 묶음을 지우기만 했으면 거짓. git이 실패하면 거짓."""
+    git = ["git", "--no-optional-locks", "-C", path]
+    base = _run(git + ["merge-base", "HEAD", "origin/HEAD"])
+    if base is None or not base.strip():
+        return False
+    added = _run(git + ["log", "-z", "--format=", "--name-only", "--no-renames", "--diff-filter=A",
+                        f"{base.strip()}..HEAD", "--", "phases"])
+    now = _run(git + ["ls-tree", "-r", "-z", "--name-only", "--full-tree", "HEAD", "--", "phases"])
+    if added is None or now is None:
+        return False
+    gone = set(added.split("\0")) - set(now.split("\0"))
+    return any(re.fullmatch(r"phases/[^/]+/index\.json", p) for p in gone)
+
+
 def track_phase(cwd) -> dict:
     """트랙 줄 단계: 그 브랜치가 바꾼 phase만 본다(다른 phase를 보이지 않는다).
-    바뀐 phase가 없으면 「설계 중」, git이 실패하거나 하나도 못 읽으면 「단계 ?」."""
+    바뀐 phase가 없으면 「설계 중」, git이 실패하거나 하나도 못 읽으면 「단계 ?」.
+    볼 파일이 없고 이 브랜치가 만든 묶음을 지운 뒤면 「마무리」."""
     out = {"text": "-", "step": "", "blocked": []}
     if not isinstance(cwd, str):
         return out
     names = branch_phase_names(cwd)
     if names is None:
         return dict(out, text="단계 ?")
+    if not any(os.path.lexists(os.path.join(cwd, "phases", n, "index.json")) for n in names) and _phases_removed(cwd):
+        return dict(out, text="마무리")
     if not names:
         return dict(out, text="설계 중")
     entries = []
```

   - `seat.py:223` 주석 `# ADR-001 「결정할 것」 5번` → `# 사용자 결정(2026-12-04)`. 버린 기록의 번호라 이 레포의 다른 ADR로 읽힌다
   - `seat.py:1331` 글 `트랙 하나 = 스레드 하나(ADR-003).` → `트랙 하나 = 스레드 하나.`
   - `HERDR-CHECK.md:5` `자동 테스트가 없어서(`docs/decisions.md`)` → `자동 테스트가 없어서(ADR-072)`
3. 그 밖의 줄은 고치지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `diff ../harness-studio-smv/seat/seat.py dotfiles/herdr/seat/seat.py`가 위 수정과 주석 2줄만 낸다
- 검증 세션이 임시 복제본 5개(설계 중 · 마무리 둘 · 옛 묶음만 지움 · 작업 중)에서 `track_phase`를 옮기기 전후로 비교한다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`까지만 돌린다.
2. `docs/smv-2026-12-19/ARCHITECTURE.md`의 경계 · 불변 규칙과 대조한다.
3. 결과는 검증 세션이 `phases/smv/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/`) 수정 금지.
- 이 작업 폴더 밖에 쓰지 않는다. harness-studio 폴더는 읽기만 한다. `dotfiles/sync.sh`를 실행하지 않는다.
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다.
- 사람 이름 · 홈 절대 경로를 쓰지 않는다.
