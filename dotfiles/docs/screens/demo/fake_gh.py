#!/usr/bin/env python3
"""GitHub에 묻지 않는 가짜 gh. 상태판이 부르는 조회에 지어낸 값을 낸다."""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

a = sys.argv[1:]
repo = os.path.basename(os.getcwd())
hour = (datetime.now(timezone.utc) - timedelta(minutes=50)).strftime("%Y-%m-%dT%H:%M:%SZ")
out = []
if a[:2] == ["pr", "list"] and "--head" not in a:
    state = a[a.index("--state") + 1]
    if state == "merged" and repo == "shop-web":
        out = [{"number": 41, "title": "feat: 상품 목록에 새 화면 틀을 쓴다", "mergedAt": hour}]
    elif state == "open" and repo == "shop-api":
        out = [{"url": "https://github.com/sample/shop-api/pull/18", "title": "feat: 주문 조회에 기간 조건을 더한다", "isDraft": False,
                "author": {"is_bot": False}, "body": "**리뷰 심각도**: 🟡 1 · **자동 머지 조건**: 미충족"}]
if a[:1] == ["api"]:
    out = [{"sha": "0" * 40}]  # 플러그인의 마지막 커밋 = 마지막 릴리스
print(json.dumps(out, ensure_ascii=False))
