#!/usr/bin/env python3
"""모델을 부르지 않는 가짜 Claude. 지어낸 대화를 그리고 입력창을 둔 채 기다린다."""
import json
import os
import shutil
import signal
import sys
import time

a = sys.argv[1:]
if a[:1] == ["agents"]:
    print("[]")
    sys.exit(0)
if "--version" in a:
    print("0.0.0 (demo)")
    sys.exit(0)


def opt(name, default):
    return a[a.index(name) + 1] if name in a else default


name = opt("-n", "claude")
D, B, C, G, O, R = "\x1b[2m", "\x1b[1m", "\x1b[36m", "\x1b[32m", "\x1b[33m", "\x1b[0m"
SCENES = {
    "conductor": [
        f"{D}>{R} 지금 어디까지 됐어?", "",
        f"{G}⏺{R} 트랙 셋 가운데 하나가 막혔고, 하나가 답을 기다립니다.", "",
        f"  {B}기다리는 것{R}", "  쿠폰을 두 장까지 겹쳐 쓸 수 있게 할까요?", f"  {D}장바구니 쿠폰 칸 · Inbox에서 답하기{R}", "",
        f"  {B}도는 것{R}", "  검색 필터 저장   2/4  주소에 남기기", f"  {B}막힌 것{R}", "  주문 내려받기     1/3  내려받기 시험 계정이 없다", "",
        "  오늘 다시 볼 약속: 결제 오류 알림 다시 보기"],
}
WORKING = ("shop-web-search-filter-impl",)  # 일하는 중으로 보일 세션. herdr가 화면의 그 줄을 읽는다
WORK_AFTER_S = 5  # 처음부터 일하는 중이면 herdr agent start가 준비를 기다리다 실패한다
scene = SCENES.get(name, [f"{D}>{R} 지시문을 읽고 실행", "", f"{G}⏺{R} 시작했습니다."])

path = os.path.expanduser(f"~/.claude/sessions/{os.getpid()}.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump({"pid": os.getpid(), "sessionId": opt("--session-id", ""), "name": name, "cwd": os.getcwd(), "status": "idle"}, f)


# 상태판의 메모리 칸은 프로세스가 실제로 쓰는 양을 읽는다. 0.0G로 보이지 않을 만큼만 잡아 둔다
ballast = bytearray((220 if name == "conductor" else 110) * 1024 * 1024)
PAGES = bytes(len(range(0, len(ballast), 4096)))
born = time.time()


def draw(*_):
    busy = name in WORKING and time.time() - born >= WORK_AFTER_S
    w, h = shutil.get_terminal_size()
    rule = f"{D}{'─' * w}{R}"
    foot = [rule, "❯ ", rule, f"  {D}shop · 지어낸 자료{R}"]
    body = (scene + (["", f"{O}✻{R} {D}고치는 중… (1m 12s · esc to interrupt){R}"] if busy else []))[:max(0, h - len(foot) - 1)]
    out = "\x1b[H\x1b[2J" + "\r\n".join(body) + f"\x1b[{h - len(foot) + 1};1H" + "\r\n".join(foot) + f"\x1b[{h - 2};3H"
    sys.stdout.write(f"\x1b]2;{name}\x07{out}")
    sys.stdout.flush()


signal.signal(signal.SIGWINCH, draw)
os.system("stty -echo raw 2>/dev/null")
draw()
time.sleep(WORK_AFTER_S)
draw()
while True:  # 쓰지 않는 메모리는 맥이 압축해 0에 가깝게 보인다. 쪽마다 한 글자씩 건드려 둔다
    ballast[::4096] = PAGES
    time.sleep(1)
