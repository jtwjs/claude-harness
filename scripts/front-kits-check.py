#!/usr/bin/env python3
"""웹 시작 틀 둘(kits/react-vite · kits/fullstack/apps/web)에 같이 있는 파일이 같은지 본다. 린트 규칙 틀과 웹 kit 셋의 사본이 같은지도 본다.

부르는 곳은 둘이다: kit 검사(.github/workflows/kits.yml)와 로컬 검증(scripts/hook-scenes.py).
허용한 차이는 FRONT_ALLOWED에 줄 글자로 적는다. 한쪽 틀에만 있는 파일은 보지 않고, 표준 오류에 수만 낸다.
린트 규칙 사본(LINT_COPIES)에는 허용한 차이가 없다. 사본이 없어도 어긋남이다.

쓰는 법: python3 scripts/front-kits-check.py
종료 코드: 0 같다 · 1 허용 밖 차이나 어긋난 사본이 있거나, 견줄 파일을 하나도 못 찾았다
"""
import difflib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONT_A = "kits/react-vite"
FRONT_B = "kits/fullstack/apps/web"
FRONT_SKIP = {"src/shared/api/generated.ts": "생성물"}
# 허용한 차이 줄: (파일, 쪽, 줄 글자). 쪽 a = react-vite, b = fullstack/apps/web. 양쪽 글자를 다 적어 한쪽만 바뀌어도 어긋난다.
FRONT_ALLOWED = [
    (".prettierignore", "a", "# 백엔드 계약 스냅샷(백엔드가 만든 그대로 둔다)"),
    (".prettierignore", "a", "contracts/openapi.json"),
    (".prettierignore", "a", "# 생성물. 정본은 contracts/openapi.json 이고 pnpm gen:api 가 다시 쓴다"),
    (".prettierignore", "b", "# 생성물. 정본은 ../api/contracts/openapi.json 이고 pnpm gen:api 가 다시 쓴다"),
    ("package.json", "a", '  "name": "react-vite",'),
    ("package.json", "b", '  "name": "web",'),
    ("package.json", "a", '    "gen:api": "openapi-typescript contracts/openapi.json -o src/shared/api/generated.ts",'),
    ("package.json", "b", '    "gen:api": "openapi-typescript ../api/contracts/openapi.json -o src/shared/api/generated.ts",'),
    ("vite.config.ts", "a", "    // 백엔드는 다른 레포에 있다. 브라우저는 /api 로만 부르고 dev 서버가 백엔드로 넘긴다(같은 출처 → CORS 불필요)."),
    ("vite.config.ts", "a", "    // 주소는 백엔드 로컬 포트로 바꾼다. 운영도 같은 출처(리버스 프록시가 /api 를 백엔드로)로 둔다."),
    ("vite.config.ts", "b", "    // 같은 출처: 브라우저는 /api 로만 부르고 dev 서버가 api 로 넘긴다. 그래서 api 에 CORS 설정이 없다."),
    ("vite.config.ts", "b", "    // 운영도 같은 출처(리버스 프록시가 /api 를 api 로)로 둔다."),
]

LINT_TEMPLATE = "plugins/claude-harness/templates/eslint-rules/test-layers.mjs"
LINT_COPIES = [
    f"{FRONT_A}/eslint-rules/test-layers.js",
    f"{FRONT_B}/eslint-rules/test-layers.js",
    "kits/nextjs/eslint-rules/test-layers.mjs",
]


def read_text(rel, overrides):
    if rel in overrides:
        return overrides[rel]
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def tracked(prefix):
    r = subprocess.run(["git", "-c", "core.quotePath=false", "ls-files", "-z", "--", prefix],
                       cwd=ROOT, capture_output=True, text=True, check=True)
    return {p[len(prefix) + 1:] for p in r.stdout.split("\0") if p}


def check_front(overrides, notes):
    bad = []
    common = sorted(tracked(FRONT_A) & tracked(FRONT_B))
    allowed = set(FRONT_ALLOWED)
    seen = set()
    for rel in common:
        if rel in FRONT_SKIP:
            notes.append(f"뺌: {rel}({FRONT_SKIP[rel]})")
            continue
        a = read_text(f"{FRONT_A}/{rel}", overrides).splitlines()
        b = read_text(f"{FRONT_B}/{rel}", overrides).splitlines()
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            for side, lines, start in (("a", a[i1:i2], i1), ("b", b[j1:j2], j1)):
                for k, text in enumerate(lines):
                    key = (rel, side, text)
                    if key in allowed:
                        seen.add(key)
                        continue
                    where = FRONT_A if side == "a" else FRONT_B
                    bad.append(f"✗ 프론트 틀: {where}/{rel}:{start + k + 1} 허용 밖 차이 {text[:80]!r}")
    for rel, side, text in sorted(allowed - seen):
        bad.append(f"✗ 프론트 틀: 허용 줄이 차이에 없다({rel} · {side}) {text[:80]!r} — 허용 목록을 줄인다")
    return bad + check_lint_copies(overrides, notes)


def check_lint_copies(overrides, notes):
    try:
        want = read_text(LINT_TEMPLATE, overrides).splitlines(keepends=True)
    except FileNotFoundError:
        return [f"✗ 린트 규칙 사본: 틀 {LINT_TEMPLATE}이 없다"]
    bad, compared = [], 0
    for rel in LINT_COPIES:
        try:
            got = read_text(rel, overrides).splitlines(keepends=True)
        except FileNotFoundError:
            bad.append(f"✗ 린트 규칙 사본: {rel}이 없다 — {LINT_TEMPLATE}을 복사한다")
            continue
        compared += 1
        if got == want:
            continue
        line = next((i for i, (a, b) in enumerate(zip(want, got), 1) if a != b), min(len(want), len(got)) + 1)
        bad.append(f"✗ 린트 규칙 사본: {rel}:{line} 틀과 다르다 — 고칠 것은 {LINT_TEMPLATE}에서 고치고 다시 복사한다")
    notes.append(f"린트 규칙 사본: 틀과 견준 파일 {compared}개")
    return bad


def main():
    a, b = tracked(FRONT_A), tracked(FRONT_B)
    if not a & b:
        print(f"✗ 프론트 틀: {FRONT_A} · {FRONT_B}에 같이 있는 파일을 못 찾음")
        return 1
    notes = []
    bad = check_front({}, notes)
    for ln in notes + bad:
        print(ln)
    print(f"프론트 틀: 같이 있는 파일 {len(a & b)}개 · 어긋남 {len(bad)}")
    print(f"안 봄: 한쪽에만 있는 파일 {len(a ^ b)}개", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
