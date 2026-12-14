#!/usr/bin/env python3
"""explain 렌더 점검 — 저장한 학습용 결과 HTML의 실물 단계 그림 · 비유 그림을 Aside로 단계마다 펼쳐 찍는다 (하네스 레포 ADR-057).

Usage:
    learn_shot.py <결과 HTML>

실물 단계 그림(figure.fig[data-kind="trace"])과 비유 그림(figure.fig[data-kind="analogy"]) 중 data-callback 없는 것마다,
문서 차례로 그림 하나를 만든다(찍는 대상의 정본은 하네스 레포 ADR-059 결정 6).
그림 한 장에는 같은 칸 12살 단락(p.kid)과, 그 그림을 단계마다 하나씩 펼친 복제가 위에서 아래로 들어간다.
렌더는 Aside(`aside repl --file`)로 한다. Aside 찾기: CLAUDE_EXPLAIN_SHOT_ASIDE 값이 있으면 그 경로만
→ PATH 의 aside → ~/.local/bin/aside. Aside가 안 되면 다른 브라우저로 넘어가지 않는다.
그림마다 펼친 상자 높이를 먼저 재고, 창을 그 높이로 키운 뒤 찍는다(잘라 찍지 않는다).
Aside는 type png 에도 JPEG를 준다. 이름 끝은 실제 형식(.png · .jpg)이다.

입력 파일은 읽기만 하고, 쓰는 곳은 임시 폴더 하나(tempfile.mkdtemp, prefix explain-shot-)다.
Aside가 file:// 주소를 열지 않아서, 렌더하는 동안만 그 임시 폴더를 127.0.0.1 에 띄운다.
임시 폴더는 지우지 않는다(시스템 정리에 맡긴다).
Exit: 0 그림 절대 경로를 한 줄씩(찍을 그림이 없으면 「찍을 그림 없음」 한 줄)
      · 2 인자 · 파일 오류 · 렌더 실패: 그림을 단계마다 펼치지 못함 · 높이 상한(8000px) 넘음
        (stderr 한 줄, stdout 빈 값, traceback 없음)
      · 3 렌더 점검 못 함: Aside 없음 · Aside 실패 · 그림이 깨짐(그림을 하나도 쓰지 않는다, stdout 「렌더 점검 못 함: …」 한 줄)
"""
import base64
import functools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learn_check import TreeBuilder  # noqa: E402

ENV_ASIDE = "CLAUDE_EXPLAIN_SHOT_ASIDE"
TIMEOUT = 180
HEIGHT_MAX = 8000  # Aside 실측: 배율 2에서 8000px은 찍히고 12000px은 시간 초과(anl step 5)
MARGIN = 40
LINE_RE = re.compile(r"^(ANLPNG|ANLFAIL|ANLERR) (\d+)(?: (.*))?$")
PNG_HEAD = b"\x89PNG\r\n\x1a\n"
JPEG_HEAD = b"\xff\xd8\xff"

ADD = """
<style>
html.anl-shot .deck { display: none !important; }
html.anl-shot .is-new { animation: none !important; }
html.anl-shot .fg-scene { max-height: 540px !important; }
html.anl-shot .anl-shot-box { width: 760px; margin: 0 auto; padding: 20px 0; }
html.anl-shot .anl-shot-h { margin: 18px 0 8px; font-size: .8rem; font-weight: 800; color: var(--muted); }
</style>
<script>
(function () {
  'use strict';
  var m = /anl-shot=(\\d+)/.exec(location.hash || '');
  if (!m) return;
  var figs = document.querySelectorAll('figure.fig[data-kind="trace"]:not([data-callback]), figure.fig[data-kind="analogy"]:not([data-callback])');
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
  var id = fig.id || 'figure';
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
  root.setAttribute('data-anl-shot-bottom', String(Math.ceil(box.getBoundingClientRect().bottom + window.scrollY)));
  root.setAttribute('data-anl-shot-clones', String(clones.length));
  root.setAttribute('data-anl-shot-steps', String(n));
})();
</script>
"""


SHOT_JS = """await (async () => {
  const anlN = __N__;
  for (let i = 0; i < anlN; i++) {
    try {
      const t = await openTab('__BASE__#anl-shot=' + i);
      await page.setViewportSize({ width: 800, height: 1000 });
      await sleep(800);
      const a = await page.evaluate(() => {
        const r = document.documentElement;
        return [r.getAttribute('data-anl-shot-bottom'), r.getAttribute('data-anl-shot-clones'),
                r.getAttribute('data-anl-shot-steps')];
      });
      const bottom = a[0] === null ? NaN : Number(a[0]);
      const clones = a[1] === null ? NaN : Number(a[1]);
      const steps = a[2] === null ? NaN : Number(a[2]);
      if (!(bottom >= 0) || !(clones >= 1) || clones !== steps) {
        console.log('ANLFAIL ' + i + ' unfold');
      } else {
        const h = bottom + __MARGIN__;
        if (h > __MAX__) {
          console.log('ANLFAIL ' + i + ' height ' + h);
        } else {
          await page.setViewportSize({ width: 800, height: h });
          await sleep(500);
          const b = await page.screenshot({ type: 'png' });
          console.log('ANLPNG ' + i + ' ' + b.toString('base64'));
        }
      }
      await closeTab(t);
    } catch (e) {
      console.log('ANLERR ' + i + ' ' + String((e && e.message) || e).split('\\n')[0]);
    }
  }
})();
"""


def fail(msg):
    print(f"learn_shot: {msg}", file=sys.stderr)
    return 2


def cannot(why):
    print(f"렌더 점검 못 함: {why}")
    return 3


def image_kind(data: bytes):
    """머리와 끝이 온전하면 형식("png" · "jpg"), 아니면 None."""
    if data.startswith(PNG_HEAD) and data[-8:-4] == b"IEND":
        return "png"
    if data.startswith(JPEG_HEAD) and data[-2:] == b"\xff\xd9":
        return "jpg"
    return None


def find_aside():
    env = os.environ.get(ENV_ASIDE, "")
    if env.strip():
        return env if os.path.isfile(env) and os.access(env, os.X_OK) else None
    p = shutil.which("aside")
    if p:
        return p
    home = Path.home() / ".local" / "bin" / "aside"
    return str(home) if home.is_file() and os.access(home, os.X_OK) else None


def shot_figures(html):
    b = TreeBuilder()
    b.feed(html)
    b.close()
    return [n for n in b.root.walk()
            if n.tag == "figure" and n.has("fig") and n.get("data-kind") in ("trace", "analogy")
            and "data-callback" not in n.attrs]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def first_line(text):
    for line in (text or "").splitlines():
        if line.strip():
            return line.strip()[:120]
    return ""


def render(aside, tmp, count):
    """임시 폴더를 127.0.0.1 에 띄우고 Aside REPL로 찍는다. (줄 목록, None) 또는 (None, 실패 이유)."""
    handler = functools.partial(QuietHandler, directory=tmp)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{server.server_address[1]}/sheet.html"
        js = (SHOT_JS.replace("__N__", str(count)).replace("__BASE__", base)
              .replace("__MARGIN__", str(MARGIN)).replace("__MAX__", str(HEIGHT_MAX)))
        shot = Path(tmp) / "shot.js"
        shot.write_text(js, encoding="utf-8")
        try:
            r = subprocess.run([aside, "repl", "--agent", "claude-code", "--title", "explain 렌더 점검",
                                "--file", str(shot)], capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return None, f"{TIMEOUT}초 넘김"
        except OSError as e:
            return None, first_line(str(e)) or "실행할 수 없음"
        if r.returncode != 0:
            return None, first_line(r.stderr) or first_line(r.stdout) or f"종료 코드 {r.returncode}"
        return r.stdout.splitlines(), None
    finally:
        server.shutdown()
        server.server_close()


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

    aside = find_aside()
    if aside is None:
        return cannot("Aside 없음")

    try:
        figs = shot_figures(html)
    except Exception:
        return fail(f"{name}: 읽을 수 없음")
    if not figs:
        print("찍을 그림 없음")
        return 0

    tmp = tempfile.mkdtemp(prefix="explain-shot-")
    cut = html.rfind("</body>")
    sheet_text = html[:cut] + ADD + html[cut:] if cut >= 0 else html + ADD
    (Path(tmp) / "sheet.html").write_text(sheet_text, encoding="utf-8")

    lines, why = render(aside, tmp, len(figs))
    if why:
        return cannot(f"Aside 실패 · {why}")

    got = {}
    for line in lines:
        m = LINE_RE.match(line.strip())
        if not m:
            continue
        kind, i, rest = m.group(1), int(m.group(2)), m.group(3) or ""
        if kind == "ANLERR":
            return cannot(f"Aside 실패 · {first_line(rest) or '오류'}")
        got.setdefault(i, (kind, rest))
    ids = [fig.get("id") or "figure" for fig in figs]
    for i, fid in enumerate(ids):
        if i not in got:
            return cannot(f"Aside 실패 · 그림 {fid} 결과 없음")
    for i, fid in enumerate(ids):
        kind, rest = got[i]
        if kind == "ANLFAIL":
            parts = rest.split()
            if parts[:1] == ["height"] and len(parts) > 1:
                return fail(f"{name}: 렌더 실패 {fid} · 높이 {parts[1]}px가 상한 {HEIGHT_MAX}px를 넘음")
            return fail(f"{name}: 렌더 실패 {fid} · 그림을 단계마다 펼치지 못함")

    shots = []
    for i, fid in enumerate(ids):
        try:
            data = base64.b64decode(got[i][1], validate=True)
        except ValueError:
            return cannot(f"Aside 실패 · 그림 {fid} 그림 글이 깨짐")
        kind = image_kind(data)
        if kind is None:
            return cannot(f"Aside 실패 · 그림 {fid} 깨짐")
        shots.append((i, fid, kind, data))
    paths = []
    for i, fid, kind, data in shots:
        out = Path(tmp) / f"{i + 1:02d}-{fid}.{kind}"
        out.write_bytes(data)
        paths.append(str(out.resolve()))
    for p in paths:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
