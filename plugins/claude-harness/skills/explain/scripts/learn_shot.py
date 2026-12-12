#!/usr/bin/env python3
"""explain 렌더 점검 — 저장한 학습용 결과 HTML의 비유 그림을 헤드리스 Chrome 계열로 단계마다 찍는다 (하네스 레포 ADR-057).

Usage:
    learn_shot.py <결과 HTML>

비유 그림(figure.fig[data-kind="analogy"], data-callback 없는 것)마다 PNG 하나를 만든다.
PNG 한 장에는 같은 칸 12살 단락(p.kid)과, 그 그림을 단계마다 하나씩 펼친 복제가 위에서 아래로 들어간다.
브라우저 찾기: CLAUDE_EXPLAIN_SHOT_BROWSER 값이 있으면 그 경로만 → macOS 앱(Google Chrome · Chromium · Microsoft Edge)
              → PATH(google-chrome · google-chrome-stable · chromium · chromium-browser · microsoft-edge).

입력 파일은 읽기만 하고, 쓰는 곳은 임시 폴더 하나(tempfile.mkdtemp, prefix explain-shot-)다.
브라우저는 그 임시 폴더 안 프로필로 띄운다. 임시 폴더는 지우지 않는다(시스템 정리에 맡긴다).
Exit: 0 PNG 절대 경로를 한 줄씩(비유 그림이 없으면 「찍을 비유 그림 없음」 한 줄)
      · 2 인자 · 파일 오류 · 렌더 실패(stderr 한 줄, traceback 없음)
      · 3 브라우저 없음(stdout 「렌더 점검 못 함: 브라우저 없음」, 아무 파일도 쓰지 않음)
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learn_check import TreeBuilder  # noqa: E402

ENV_BROWSER = "CLAUDE_EXPLAIN_SHOT_BROWSER"
MAC_APPS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
)
PATH_NAMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge")
TIMEOUT = 60
HEIGHT_MAX = 16000

ADD = """
<style>
html.anl-shot .deck { display: none !important; }
html.anl-shot .is-new { animation: none !important; }
html.anl-shot .anl-shot-box { width: 760px; margin: 0 auto; padding: 20px 0; }
html.anl-shot .anl-shot-h { margin: 18px 0 8px; font-size: .8rem; font-weight: 800; color: var(--muted); }
</style>
<script>
(function () {
  'use strict';
  var m = /anl-shot=(\\d+)/.exec(location.hash || '');
  if (!m) return;
  var figs = document.querySelectorAll('figure.fig[data-kind="analogy"]:not([data-callback])');
  var fig = figs[+m[1]];
  if (!fig) return;
  var root = document.documentElement;
  root.classList.remove('deck-on');
  root.classList.add('anl-shot');
  var box = document.createElement('div');
  box.className = 'anl-shot-box';
  var cell = fig.closest('#big') || fig.closest('section.layer');
  if (cell) {
    var kids = cell.querySelectorAll('p.kid');
    for (var j = 0; j < kids.length; j++) {
      if (!kids[j].closest('figure.fig')) { box.appendChild(kids[j].cloneNode(true)); break; }
    }
  }
  var id = fig.id || 'analogy';
  var L = window.LRN;
  var n = L ? L.steps(fig) : 1;
  var clones = [];
  for (var k = 1; k <= n; k++) {
    if (L) {
      var h = document.createElement('p');
      h.className = 'anl-shot-h';
      h.textContent = id + ' · ' + k + ' / ' + n + '단계';
      box.appendChild(h);
    }
    var c = fig.cloneNode(true);
    c.id = id + '-shot-' + k;
    var ctrl = c.querySelector('.fig-ctrl');
    if (ctrl) ctrl.parentNode.removeChild(ctrl);
    box.appendChild(c);
    clones.push([c, k]);
  }
  document.body.insertBefore(box, document.body.firstChild);
  window.scrollTo(0, 0);
  if (L) clones.forEach(function (p) { L.setStep(p[0], p[1]); });
})();
</script>
"""


def fail(msg):
    print(f"learn_shot: {msg}", file=sys.stderr)
    return 2


def find_browser():
    env = os.environ.get(ENV_BROWSER, "")
    if env.strip():
        return env if os.path.isfile(env) and os.access(env, os.X_OK) else None
    for p in MAC_APPS:
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    for name in PATH_NAMES:
        p = shutil.which(name)
        if p:
            return p
    return None


def analogy_figures(html):
    b = TreeBuilder()
    b.feed(html)
    b.close()
    return [n for n in b.root.walk()
            if n.tag == "figure" and n.has("fig") and n.get("data-kind") == "analogy"
            and "data-callback" not in n.attrs]


def step_count(fig):
    try:
        return max(1, int(fig.get("data-steps") or ""))
    except ValueError:
        return 1


def main(argv):
    if len(argv) != 2:
        return fail("사용법: learn_shot.py <결과 HTML>")
    src = Path(argv[1])
    name = src.name
    if not src.is_file():
        return fail(f"{name}: 파일 없음")
    try:
        html = src.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return fail(f"{name}: 읽을 수 없음")

    browser = find_browser()
    if browser is None:
        print("렌더 점검 못 함: 브라우저 없음")
        return 3

    try:
        figs = analogy_figures(html)
    except Exception:
        return fail(f"{name}: 읽을 수 없음")
    if not figs:
        print("찍을 비유 그림 없음")
        return 0

    tmp = tempfile.mkdtemp(prefix="explain-shot-")
    cut = html.rfind("</body>")
    sheet_text = html[:cut] + ADD + html[cut:] if cut >= 0 else html + ADD
    sheet = Path(tmp) / "sheet.html"
    sheet.write_text(sheet_text, encoding="utf-8")
    sheet_uri = sheet.resolve().as_uri()

    pngs = []
    for i, fig in enumerate(figs):
        fid = fig.get("id") or "analogy"
        png = Path(tmp) / f"{i + 1:02d}-{fid}.png"
        height = min(HEIGHT_MAX, 260 + 720 * step_count(fig))
        cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               "--no-default-browser-check", f"--user-data-dir={tmp}/profile",
               f"--window-size=800,{height}", "--virtual-time-budget=3000",
               f"--screenshot={png}", sheet_uri + f"#anl-shot={i}"]
        try:
            r = subprocess.run(cmd, timeout=TIMEOUT, capture_output=True)
        except subprocess.TimeoutExpired:
            return fail(f"{name}: 렌더 실패 {fid} · {TIMEOUT}초 넘김")
        except OSError:
            return fail(f"{name}: 렌더 실패 {fid} · 브라우저를 띄울 수 없음")
        if r.returncode != 0:
            return fail(f"{name}: 렌더 실패 {fid} · 브라우저 종료 코드 {r.returncode}")
        if not png.is_file():
            return fail(f"{name}: 렌더 실패 {fid} · PNG 없음")
        pngs.append(str(png.resolve()))

    for p in pngs:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
