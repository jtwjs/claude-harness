#!/usr/bin/env python3
"""지어낸 자료로 채운 홈 폴더를 만든다. 쓰는 법: mock_home.py <빈 폴더> <하네스 레포>

여기 있는 레포 · 트랙 · 할 일 · 질문은 모두 지어낸 것이다. 실제 자료를 옮겨 적지 않는다.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

HOME, REPO = os.path.realpath(sys.argv[1]), os.path.realpath(sys.argv[2])
if os.listdir(HOME):  # 실제 홈을 잘못 넘기면 설정을 덮어쓴다
    sys.exit(f"빈 폴더가 아니다: {HOME}")
NOW = datetime.now(timezone.utc)
ENV = {"HOME": HOME, "PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_AUTHOR_NAME": "demo", "GIT_AUTHOR_EMAIL": "demo@example.com",
       "GIT_COMMITTER_NAME": "demo", "GIT_COMMITTER_EMAIL": "demo@example.com"}


def ago(**kw):
    return (NOW - timedelta(**kw)).isoformat(timespec="seconds")


def day(n):
    return (datetime.now() + timedelta(days=n)).date().isoformat()


def put(path, text):
    path = os.path.join(HOME, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if isinstance(text, str) else json.dumps(text, ensure_ascii=False, indent=1))


def lines(path, rows):
    put(path, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def git(folder, *args):
    subprocess.run(["git", "-C", os.path.join(HOME, folder), *args], env=ENV, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ---- 레포와 워크트리: (레포, 영역, 트랙 브랜치, step들). step이 없으면 빈 워크트리
STEPS = {
    "search-filter": ["필터 값 저장", "목록에 적용", "주소에 남기기", "빈 결과 화면"],
    "order-export": ["조회 조건", "파일 만들기", "권한 검사"],
}
WORK = [("shop-web", "search", "search-filter", 2), ("shop-web", "cart", "cart-coupon", None),
        ("shop-web", "account", None, None), ("shop-api", "order", "order-export", 1)]
AREAS = {"shop-web": ["search", "cart", "account"], "shop-api": ["order"], "claude-harness": []}

for repo, areas in AREAS.items():
    top = f"repos/{repo}"
    os.makedirs(os.path.join(HOME, top))
    os.makedirs(os.path.join(HOME, f"remotes/{repo}.git"))
    git(f"remotes/{repo}.git", "init", "--bare", "-b", "main")
    git(top, "init", "-b", "main")
    put(f"{top}/README.md", f"# {repo}\n")
    put(f"{top}/.claude/references/tracks.md", "# 트랙 운영\n\n## 트랙 표\n\n| 트랙 | 소유 경로 | 세션 이름 |\n|---|---|---|\n"
        + "".join(f"| `{a}` | `src/{a}/**` | `{repo}-{a}` |\n" for a in areas))
    git(top, "add", "-A")
    git(top, "commit", "-m", "init")
    git(top, "remote", "add", "origin", os.path.join(HOME, f"remotes/{repo}.git"))
    git(top, "push", "-u", "origin", "main")
    git(top, "remote", "set-head", "origin", "main")
for repo, area, track, done in WORK:
    folder = f"repos/{repo}-{area}"
    git(f"repos/{repo}", "worktree", "add", "-b", f"feature/{track or area}", os.path.join(HOME, folder), "origin/main")
    if done is not None:
        put(f"{folder}/phases/{track}/index.json", {"steps": [
            {"step": i + 1, "name": n, "status": "completed" if i < done else "blocked" if track == "order-export" and i == done else "pending", "blocked_reason": "내려받기 시험 계정이 없다"} for i, n in enumerate(STEPS[track])]})
        git(folder, "add", "-A")
        git(folder, "commit", "-m", "phases")

# ---- 지휘 자리: 설정 · 순서 · 장부 · 실수 원장
put(".claude/conductor.json", {"seat": "~/conductor", "repos": ["~/repos/shop-web", "~/repos/shop-api", "~/repos/claude-harness"],
                               "secondBrain": {"path": "~/notes", "todos": "todo"}})
put("conductor/docs/order.md", """## 지금 하는 묶음 — 쇼핑몰 새 단장

| 순서 | 단계 | 짧은 이름 | 할 일 | 트랙 |
|---|---|---|---|---|
| 1 | | 화면 틀 | [[화면 틀 바꾸기]] | |
| 2a | 찾기와 담기 | 검색 필터 | [[검색 필터 저장]] | search-filter |
| 2b | | 쿠폰 칸 | [[장바구니 쿠폰 칸]] | cart-coupon |
| 3 | | 주문 내려받기 | [[주문 내려받기]] | order-export |
| 4 | | 옛 화면 지우기 | [[옛 화면 지우기]] | |
""")
for name, status, task in [("화면 틀 바꾸기", "✅ done", ""), ("검색 필터 저장", "🔥 fire", "search-filter"), ("장바구니 쿠폰 칸", "🔥 fire", "cart-coupon"),
                           ("주문 내려받기", "🔥 fire", "order-export"), ("옛 화면 지우기", "🧊 cold", "")]:
    put(f"notes/todo/{name}.md", f"---\nstatus: {status}\n" + (f"harness_task: {task}\n" if task else "") + "---\n\n## 끝 기준\n\n- [ ] 화면에서 확인\n")
put("notes/3_Action/log.md", "")
os.makedirs(os.path.join(HOME, "remotes/notes.git"))
git("remotes/notes.git", "init", "--bare", "-b", "main")
for args in (["init", "-b", "main"], ["add", "-A"], ["commit", "-m", "init"], ["remote", "add", "origin", os.path.join(HOME, "remotes/notes.git")],
             ["push", "-u", "origin", "main"]):
    git("notes", *args)
lines("conductor/ledger.jsonl", [
    {"번호": 1, "시각": ago(days=2), "종류": "트랙", "트랙": "search-filter", "글": "검색 필터를 저장한다", "할 일 노트": "todo/검색 필터 저장", "링크": ["sample/shop-web"]},
    {"번호": 2, "시각": ago(days=1), "종류": "트랙", "트랙": "cart-coupon", "글": "장바구니에 쿠폰 칸을 둔다", "할 일 노트": "todo/장바구니 쿠폰 칸", "링크": ["sample/shop-web"]},
    {"번호": 3, "시각": ago(hours=20), "종류": "트랙", "트랙": "order-export", "글": "주문을 파일로 내려받는다", "할 일 노트": "todo/주문 내려받기", "링크": ["sample/shop-api"]},
    {"번호": 4, "시각": ago(days=3), "종류": "부탁", "글": "상품 사진이 늦게 뜨는 까닭을 찾는다", "제목": "느린 상품 사진 살펴보기", "링크": ["sample/shop-web"]},
    {"번호": 5, "시각": ago(days=1), "종류": "부탁", "글": "할 때: 새 단장이 끝난 뒤. 옛 배너 그림을 지운다", "제목": "옛 배너 지우기", "링크": ["sample/shop-web"]},
    {"번호": 6, "시각": ago(days=4), "종류": "약속", "글": "결제 오류 알림이 다시 나는지 본다", "제목": "결제 오류 알림 다시 보기", "날짜": day(0)},
    {"번호": 7, "시각": ago(days=1), "종류": "약속", "글": "검색 속도를 다시 잰다", "제목": "검색 속도 다시 재기", "날짜": day(5)},
])
put("conductor/misses.md", f"""## 원장

| ID | 원인 | 장치 날짜 | 장치 종류 | 놓인 자리 | 고칠 것 |
|---|---|---|---|---|---|
| M-1 | 번역 파일을 빼고 배포함 | {day(-3)} | 코드 · 검사 | scripts/check-i18n.sh | |
| M-2 | 시험 계정을 안 지움 | | | | 고칠 예정({day(6)}) 하루 지난 계정을 지우는 스크립트 |

## 기록

- {day(-9)} · M-1 · 영어 화면에 빈칸이 나옴
- {day(-4)} · M-2 · 시험 계정 둘이 남음
""")

# ---- Inbox: 쿠폰 트랙의 열린 질문 하나와 체크리스트 둘
INBOX = ".plannotator/inbox"
put(f"{INBOX}/inbox.json", {"url": "http://127.0.0.1:9"})


def record(kind, at, **rec):
    return {"v": 1, "seq": 1, "at": at, "kind": kind, "id": rec["id"], "record": rec}


web = f"{INBOX}/projects/shop-web"
lines(f"{web}/project.json", [record("project", ago(days=2), id="p1", name="shop-web", root=os.path.join(HOME, "repos/shop-web"))])
lines(f"{web}/messages.jsonl", [
    record("message", ago(minutes=40), id="t-coupon", thread_id="t-coupon", thread_name="cart-coupon · 장바구니 쿠폰 칸",
           author={"kind": "agent"}, created_at=ago(minutes=40)),
    record("message", ago(days=2), id="t-filter", thread_id="t-filter", thread_name="search-filter · 검색 필터 저장",
           author={"kind": "agent"}, created_at=ago(days=2))])
lines(f"{web}/questions.jsonl", [record("question", ago(minutes=40), id="q1", message_id="t-coupon",
                                        prompt="쿠폰을 두 장까지 겹쳐 쓸 수 있게 할까요?", stopped=True)])
lines(f"{web}/pulls.jsonl", [])
lines(f"{web}/steps.jsonl", [record("steps", ago(minutes=8), id="s1", thread_id="t-filter", updated_at=ago(minutes=8), steps=[
    {"step": s, "status": st, "at": ago(minutes=8)} for s, st in zip(
        STEPS["search-filter"], ["done", "done", "doing", "todo"])]),
    record("steps", ago(minutes=40), id="s2", thread_id="t-coupon", updated_at=ago(minutes=40), steps=[
    {"step": s, "status": st, "at": ago(minutes=40)} for s, st in zip(
        ["쿠폰 칸 자리", "겹쳐 쓰는 규칙", "할인 금액 계산"], ["done", "waiting", "todo"])])])

# ---- Claude 쪽 자리
put(".claude/plugins/installed_plugins.json", {"plugins": {"claude-harness@jtwjs-plugins": [
    {"scope": "user", "version": json.load(open(f"{REPO}/plugins/claude-harness/.claude-plugin/plugin.json"))["version"],
     "installPath": f"{REPO}/plugins/claude-harness"}]}})
put(".claude.json", {"projects": {}})
put(".claude/sessions/.keep", "")
put(".claude/projects/.keep", "")
put(".cache/ccstatusline/usage.json", {"weeklyUsage": 34, "weeklyResetAt": (NOW + timedelta(days=4)).isoformat(),
                                       "sessionUsage": 21, "sessionResetAt": (NOW + timedelta(hours=3)).isoformat()})
put("ps-empty.txt", "")
put(".zshrc", "PROMPT='%1~ %# '\nunsetopt PROMPT_SP\n")
put(".hushlogin", "")
with open(f"{REPO}/dotfiles/herdr/config.toml", encoding="utf-8") as f:
    put(".config/herdr/config.toml", f.read())
os.makedirs(os.path.join(HOME, ".config/herdr/seat"))
os.symlink(f"{REPO}/dotfiles/herdr/seat/seat.py", os.path.join(HOME, ".config/herdr/seat/seat.py"))
