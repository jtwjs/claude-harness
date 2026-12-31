"""상태판(herdr/seat/seat.py)이 밖을 바꾸는 세 곳과 그 앞의 판정을 본다.

밖을 바꾸는 세 곳: 입력 줄에 글 넣기 · 폴더 신뢰 설정 · 메모리 노트 지우기.
가짜 herdr · 임시 폴더 · 가짜 휴지통에서만 돈다. 화면의 줄 글자나 탭 차례는 보지 않는다. herdr에 넣은 글 · 바뀐 파일 · 남은 기록만 본다.
herdr가 늦게 답한 때(timeout)는 글이 들어갔는지를 지휘의 대화 기록으로 가르는지 본다.

쓰는 법(레포 최상위): python3 -m unittest discover -s dotfiles/tests -p 'test_seat.py'
SEAT_UNDER_TEST=<파일>을 주면 레포의 seat.py 대신 그 파일을 본다. 일부러 망가뜨린 사본을 시험이 잡는지 볼 때 쓴다.
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import types
import unittest
from pathlib import Path
from unittest import mock

SEAT = Path(os.environ.get("SEAT_UNDER_TEST") or Path(__file__).resolve().parents[1] / "herdr" / "seat" / "seat.py")
_spec = importlib.util.spec_from_file_location("seat_under_test", SEAT)
seat = importlib.util.module_from_spec(_spec)
sys.modules["seat_under_test"] = seat
_spec.loader.exec_module(seat)

RULE = "─" * 40
T0 = 1_800_000_000.0  # 시험의 시작 시각
IDLE_MIN = 15  # 이만큼 쉬면 깨운다
LONG = T0 + IDLE_MIN * 60 + 100  # 오래 쉰 뒤의 시각
BOSS, BOSS_PANE, FOLDER = "boss", "p-boss", "-tmp-proj"


def screen(*lines, top=RULE, bottom=RULE):
    """Claude 입력창 화면. 첫 줄 앞에 ❯를 붙인다."""
    first, rest = (lines or ("",))[0], lines[1:]
    return "\n".join(["앞의 대화", top, f"❯ {first}", *(f"  {x}" for x in rest), bottom, "  아래 상태줄", ""])


# 지금 넣으면 안 되는 때: (까닭, 지휘 칸 상태, 지휘 칸 화면)
NOT_NOW = (("쓰던 글이 있다", "idle", screen("쓰던 글")), ("입력 줄을 못 읽는다", "idle", "???"),
           ("지휘가 일하는 중이다", "working", screen()))


class FakeHerdr:
    """herdr 대신 부른 인자를 적는다. 진짜 herdr를 부를 길이 없다."""

    session = None

    def __init__(self):
        self.calls, self.fail = [], {}  # fail: 명령 앞 두 낱말 → 던질 오류 코드
        self.agents, self.screen = [], screen()
        self.replies = {}  # 명령 앞 두 낱말 → 정해 둔 답 대신 돌려줄 답
        self.after_start, self.fail_after_start = None, {}  # agent start를 부른 뒤의 목록과 오류

    def _note(self, args):
        self.calls.append(args)
        if args[:2] == ("agent", "start"):
            self.agents = self.agents if self.after_start is None else self.after_start
            self.fail.update(self.fail_after_start)
        if args[:2] in self.fail:
            raise seat.HerdrError(self.fail[args[:2]])

    def text(self, *args):
        self._note(args)
        return self.screen

    def __call__(self, *args):
        self._note(args)
        return {
            ("agent", "list"): {"agents": self.agents},
            ("workspace", "list"): {"workspaces": [{"workspace_id": "w1", "label": "seat"}]},
            ("tab", "list"): {"tabs": []},
            ("tab", "create"): {"tab": {"tab_id": "t9"}, "root_pane": {"pane_id": "p9"}},
            **self.replies,
        }.get(args[:2], {})

    def prompts(self):
        """넣은 글들: (칸, 글)."""
        return [c[2:] for c in self.calls if c[:2] == ("agent", "prompt")]


class 임시_자리(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="seat-test-")).resolve()
        self.addCleanup(shutil.rmtree, str(self.tmp), True)
        self.state, self.projects = self.tmp / "state", self.tmp / "projects"
        self.state.mkdir()
        self.projects.mkdir()
        self.claude_json = self.tmp / "claude.json"
        self.bin, self.trashed, self.trash_log = self.tmp / "bin", self.tmp / "trashed", self.tmp / "trash.log"
        self.bin.mkdir()
        self.trashed.mkdir()
        env = {"HOME": self.tmp, "SEAT_STATE_DIR": self.state, "SEAT_CLAUDE_JSON": self.claude_json,
               "SEAT_CLAUDE_PROJECTS": self.projects, "SEAT_CLAUDE_SESSIONS": self.tmp / "sessions",
               "SEAT_CONDUCTOR_CONF": self.tmp / "none.json", "SEAT_INBOX_DIR": self.tmp / "inbox",
               "SEAT_NOTIFY_LOG": self.tmp / "notify.jsonl", "SEAT_PLUGINS_JSON": self.tmp / "plugins.json",
               "SEAT_USAGE_FILE": self.tmp / "usage.json", "SEAT_TRASH_CMD": self.bin / "trash",
               "PATH": f"{self.bin}:/usr/bin:/bin"}  # 이 맥에 깔린 herdr · gh · claude를 못 부르게
        patch = mock.patch.dict(os.environ, {k: str(v) for k, v in env.items()})
        patch.start()
        self.addCleanup(patch.stop)
        # 뒤에서 도는 스레드가 끝난 다음에 환경을 되돌린다: 남은 스레드가 실제 홈을 읽지 않게
        before = set(threading.enumerate())
        self.addCleanup(lambda: [t.join(10) for t in threading.enumerate() if t not in before])
        self.trash_exits(0)

    def trash_exits(self, code, moves=True):
        """가짜 휴지통. 받은 경로를 적고, 0이면 옮기고 아니면 그대로 두고 실패한다. moves=False면 0이어도 안 옮긴다."""
        move = f'mv "$1" "{self.trashed}/"' if code == 0 and moves else ":"
        exe = self.bin / "trash"
        exe.write_text(f'#!/bin/sh\nprintf "%s\\n" "$1" >> "{self.trash_log}"\n{move}\nexit {code}\n', encoding="utf-8")
        exe.chmod(0o755)

    def trash_calls(self):
        return self.trash_log.read_text(encoding="utf-8").splitlines() if self.trash_log.exists() else []

    def quiet(self, fn, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return fn(*args)

    def git(self, folder, *args):
        cmd = ["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args]
        return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()

    def repo(self, name):
        folder = self.tmp / name
        folder.mkdir()
        self.git(folder, "init", "-q")
        self.commit(folder)
        return folder

    def commit(self, folder):
        self.git(folder, "commit", "-q", "--allow-empty", "-m", "x")


class 시험이_부르는_명령(임시_자리):
    def test_가짜_폴더와_시스템_폴더_밖의_명령은_안_불린다(self):
        fake = self.bin / "gh"
        fake.write_text("#!/bin/sh\necho fake\n", encoding="utf-8")
        fake.chmod(0o755)
        self.assertEqual((seat._run(["gh"]) or "").strip(), "fake")
        for name in ("herdr", "gh", "claude", "plannotator"):
            found = shutil.which(name)
            self.assertTrue(found is None or Path(found).parent in (self.bin, Path("/usr/bin"), Path("/bin")), found)


# ---- 입력 줄에 글 넣기 ----

class 입력_줄_읽기(unittest.TestCase):
    def test_빈_창은_빔이다(self):
        self.assertEqual(seat.input_state(screen()), "empty")

    def test_흐린_안내_글만_있으면_빔이다(self):
        self.assertEqual(seat.input_state(screen('\x1b[2mTry "fix the test"\x1b[0m')), "empty")

    def test_한_줄_초안은_초안이다(self):
        self.assertEqual(seat.input_state(screen("쓰던 글")), "draft")

    def test_첫_줄이_비고_아랫줄에만_글이_있어도_초안이다(self):
        self.assertEqual(seat.input_state(screen("", "둘째 줄의 글")), "draft")

    def test_창_오른쪽_그림은_빼고_본다(self):
        art = " " * 38 + "  (o o)"  # 「❯ 」 두 칸 뒤라 창 폭 40칸을 넘은 자리에 그림이 있다
        self.assertEqual(seat.input_state(screen(art)), "empty")
        self.assertEqual(seat.input_state(screen("글" + art[2:])), "draft")

    def test_창이_없으면_모름이다(self):
        for text in ("", "대화만 있다\n", f"{RULE}\n❯ \n"):
            with self.subTest(text=text):
                self.assertEqual(seat.input_state(text), "unknown")

    def test_윗줄과_아랫줄의_폭이_다르면_모름이다(self):
        self.assertEqual(seat.input_state(screen(top="─" * 50)), "unknown")


class 상태판_한_바퀴(임시_자리):
    def setUp(self):
        super().setUp()
        self.h = FakeHerdr()
        self.board = seat.BoardLoop(self.h, BOSS, IDLE_MIN)
        self.boss = "idle"

    def round(self, now, **status):
        """상태판 한 바퀴. 상태판을 통째로 부르는 자리는 여기 하나다. status: 트랙 칸의 역할 → 상태."""
        self.h.agents = [self.agent(BOSS, BOSS_PANE, self.boss)]
        self.h.agents += [self.agent(f"shop-{role}", f"p-{role}", st) for role, st in status.items()]
        self.board._read_docs = lambda conf: []  # 지휘 설정이 있으면 진짜 plannotator를 부른다
        self.board._once(now, 100, 40)

    @staticmethod
    def agent(name, pane, status):
        return {"name": name, "pane_id": pane, "agent_status": status, "workspace_id": "w1"}

    def open_track(self, *roles, cwd=None):
        for role in roles:
            seat._ledger_start(f"shop-{role}", "shop", role, f"sid-{role}", str(cwd or self.tmp), f"p-{role}")

    def wakes(self, kind):
        path = self.state / "wake.jsonl"
        rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        return [r for r in rows if r["kind"] == kind]

    def keep(self, records):
        """상태판처럼 깨움 기록을 남긴다. 다시 뜬 상태판이 이것을 읽는다."""
        for rec in records:
            seat._append_jsonl(self.board.wake_path, rec)

    def assert_woke_once(self):
        self.assertEqual([pane for pane, _ in self.h.prompts()], [BOSS_PANE])
        self.assertIn("shop-verify", self.h.prompts()[0][1])


class 오래_쉰_트랙이_있을_때(상태판_한_바퀴):
    def setUp(self):
        super().setUp()
        self.open_track("verify")
        self.round(T0, verify="idle")
        self.assertEqual(self.h.prompts(), [])  # 아직 오래 쉬지 않았다

    def test_지휘가_쉬고_입력_줄이_비었으면_한_번만_넣는다(self):
        self.round(LONG, verify="idle")
        self.round(LONG + 10, verify="idle")
        self.assert_woke_once()
        self.assertEqual(len(self.wakes("delivered")), 1)

    def test_지금_못_넣는_때면_미루고_되면_그때_한_번_넣는다(self):
        for why, boss, text in NOT_NOW:
            with self.subTest(why):
                self.setUp()
                self.boss, self.h.screen = boss, text
                self.round(LONG, verify="idle")
                self.assertEqual(self.h.prompts(), [])
                self.assertEqual(len(self.wakes("deferred")), 1)
                self.boss, self.h.screen = "idle", screen()
                self.round(LONG + 10, verify="idle")
                self.round(LONG + 20, verify="idle")
                self.assert_woke_once()

    def test_화면_읽기가_거절되면_넣지_않는다(self):
        self.h.fail[("agent", "read")] = "agent_not_found"
        self.round(LONG, verify="idle")
        self.assertEqual(self.h.prompts(), [])

    def test_herdr가_넣기를_거절하면_다음_바퀴에_다시_넣는다(self):
        self.h.fail[("agent", "prompt")] = "agent_not_ready"
        self.round(LONG, verify="idle")
        self.assertEqual(len(self.wakes("failed")), 1)
        self.h.fail.clear()
        self.h.calls.clear()
        self.round(LONG + 10, verify="idle")
        self.round(LONG + 20, verify="idle")
        self.assert_woke_once()


class herdr가_늦게_답할_때(상태판_한_바퀴):
    """늦은 답은 글이 들어간 것과 안 들어간 것이 똑같아 보인다. 지휘의 대화 기록만 둘을 가른다."""

    def setUp(self):
        super().setUp()
        self.log = self.projects / seat.project_dir(str(self.tmp)) / "sid-boss.jsonl"
        self.log.parent.mkdir(parents=True, exist_ok=True)
        self.log.write_text('{"type":"system"}\n', encoding="utf-8")
        self.open_track("verify")
        self.round(T0, verify="idle")
        self.h.fail[("agent", "prompt")] = "timeout"

    def agent(self, name, pane, status):
        got = super().agent(name, pane, status)
        return dict(got, agent_session={"value": "sid-boss"}, cwd=str(self.tmp)) if name == BOSS else got

    def says(self, line):
        """지휘의 대화 기록에 넣은 글이 남는다."""
        row = {"type": "user", "message": {"role": "user", "content": line}}
        with self.log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")

    def test_대화_기록에_있으면_다시_넣지_않고_넣은_것으로_한_번_적는다(self):
        self.round(LONG, verify="idle")
        self.says(self.h.prompts()[0][1])
        self.boss = "working"  # 들어간 글을 지휘가 읽는 중이다
        self.round(LONG + 10, verify="idle")
        self.boss = "idle"
        self.round(LONG + 20, verify="idle")
        self.round(LONG + 200, verify="idle")
        self.assert_woke_once()
        self.assertEqual(len(self.wakes("delivered")), 1)

    def test_대화_기록에_없으면_1분_안에는_기다리고_지나면_다시_넣는다(self):
        for why, before in (("기록에 그 글이 없다", None), ("전에 들어간 똑같은 글만 있다", "same")):
            with self.subTest(why):
                self.setUp()
                if before:
                    self.says(seat.wake_line([("shop-verify", "idle", int((LONG - T0) // 60))]))
                self.round(LONG, verify="idle")
                self.round(LONG + seat.LATE_WAIT_S - 1, verify="idle")
                self.assertEqual(len(self.h.prompts()), 1)
                self.h.fail.clear()
                self.round(LONG + seat.LATE_WAIT_S, verify="idle")
                self.assertEqual(len(self.h.prompts()), 2)
                self.assertEqual(len(self.wakes("delivered")), 1)

    def test_대화_기록을_못_찾으면_다음_바퀴에_다시_넣는다(self):
        self.log.unlink()
        self.round(LONG, verify="idle")
        self.round(LONG + 10, verify="idle")
        self.assertEqual(len(self.h.prompts()), 2)

    def test_한_바퀴_미룬_뒤에_기록에_보여도_다시_넣지_않는다(self):
        self.round(LONG, verify="idle")
        self.round(LONG + 10, verify="idle")
        self.says(self.h.prompts()[0][1])
        self.round(LONG + 20, verify="idle")
        self.round(LONG + 30, verify="idle")
        self.assert_woke_once()
        self.assertEqual(len(self.wakes("delivered")), 1)

    def test_늦은_것이_아니라_거절이면_기다리지_않고_다시_넣는다(self):
        self.h.fail[("agent", "prompt")] = "agent_not_ready"
        self.round(LONG, verify="idle")
        self.round(LONG + 10, verify="idle")
        self.assertEqual(len(self.h.prompts()), 2)

    def ready(self):
        """받기 깨움과 지울 폴더 깨움이 다음 바퀴에 바로 나갈 수 있게 둔다."""
        folder = self.repo("done")
        head = self.git(folder, "rev-parse", "HEAD")
        patch = mock.patch.object(seat, "sync_checkout", lambda: str(folder))
        patch.start()
        self.addCleanup(patch.stop)
        self.board._gh_poll = lambda conf, now: None
        stuck = {"head": head, "behind": 2, "since": T0 - 7200, "lost": False}
        for i in range(seat.SYNC_WAKE_READS - 1):
            self.board._wake_sync(dict(stuck, read_at=T0 + i), "idle", BOSS_PANE, T0 + i)
        self.board._gh = {"dotfiles": dict(stuck, read_at=T0 + 100),
                          "candidates": [{"repo": "shop", "path": str(folder), "head": head}]}

    def test_확인을_기다리는_동안_다른_깨움도_넣지_않는다(self):
        self.round(LONG, verify="idle")
        self.ready()
        self.round(LONG + 10, verify="working")  # 트랙이 다시 일해 시간 초과 글은 더 없다
        self.assert_woke_once()

    def test_받기_깨움이_늦으면_그_바퀴에_지울_폴더_깨움을_넣지_않는다(self):
        self.ready()
        self.round(T0 + 100, verify="working")
        self.assertEqual([line.split()[1] for _, line in self.h.prompts()], ["sync"])

    def test_받기와_지울_폴더의_깨움도_기록에서_확인되면_다시_넣지_않는다(self):
        folder = self.repo("done")
        head = self.git(folder, "rev-parse", "HEAD")
        found = [{"repo": "shop", "path": str(folder), "head": head}]
        patch = mock.patch.object(seat, "sync_checkout", lambda: str(folder))
        patch.start()
        self.addCleanup(patch.stop)

        def sync(now):
            seen = {"head": head, "read_at": now, "behind": 2, "since": T0 - 7200, "lost": False}
            return self.board._wake_sync(seen, "idle", BOSS_PANE, now)

        for i in range(seat.SYNC_WAKE_READS - 1):
            sync(T0 + i)
        for wake in (sync, lambda now: self.board._wake_cleanup(found, "idle", BOSS_PANE, now)):
            self.h.calls.clear()
            wake(T0 + 100)
            self.says(self.h.prompts()[0][1])
            records, unsure = self.board._settle(T0 + 110)
            self.assertEqual(([r["kind"] for r in records], unsure), (["delivered"], False))
            wake(T0 + 120)
            self.assertEqual(len(self.h.prompts()), 1)


class 쉬는_것이_정상인_트랙(상태판_한_바퀴):
    def test_같은_트랙의_다른_칸이_일하면_깨우지_않는다(self):
        self.open_track("verify", "impl")
        self.round(T0, verify="idle", impl="idle")
        self.round(LONG - 200, verify="idle", impl="working")
        self.round(LONG, verify="idle", impl="working")
        self.assertEqual(self.h.prompts(), [])

    def test_다른_칸도_쉬면_깨운다(self):
        self.open_track("verify", "impl")
        self.round(T0, verify="idle", impl="idle")
        self.round(LONG, verify="idle", impl="idle")
        self.assert_woke_once()

    def test_막힌_step이_답을_기다리면_깨우지_않는다(self):
        for status, times in (("blocked", 0), ("pending", 1)):
            with self.subTest(status):
                self.setUp()
                work = self.repo("work")
                self.git(work, "update-ref", "refs/remotes/origin/HEAD", "HEAD")  # 없으면 상태판이 단계를 「모름」으로 본다
                (work / "phases" / "cart").mkdir(parents=True)
                (work / "phases" / "cart" / "index.json").write_text(
                    json.dumps({"phase": "cart", "steps": [{"step": 1, "name": "add", "status": status}]}), encoding="utf-8")
                self.open_track("verify", cwd=work)
                self.round(T0, verify="idle")
                self.round(LONG, verify="idle")
                self.assertEqual(len(self.h.prompts()), times)


    def test_사람이_대기로_적은_트랙은_깨우지_않는다(self):
        self.open_track("verify")
        seat._append_jsonl(str(self.state / "tracks.jsonl"), {"kind": "hold", "track": "shop", "at": seat._iso(T0)})
        self.round(T0, verify="idle")
        self.round(LONG, verify="idle")
        self.assertEqual(self.h.prompts(), [])

    def test_Inbox에_열린_질문이_있으면_깨우지_않는다(self):
        for why, asked, times in (("열린 질문", [{"id": "o1", "prompt": "?", "stopped": False}], 0), ("답한 질문", [], 1)):
            with self.subTest(why):
                self.setUp()
                work = self.repo("work")
                (self.tmp / "none.json").write_text(json.dumps({"repos": [str(work)]}), encoding="utf-8")
                thread = {"id": "q1", "name": "shop · 질문", "open": asked}
                got = {"ok": True, "url": None, "bad": 0, "why": None,
                       "projects": [{"project": {"root": str(work)}, "threads": [thread]}]}
                self.board._inbox.read = lambda root, got=got: got
                self.board._gh_poll = lambda *a: None  # 지휘 설정이 있으면 진짜 gh를 부른다
                self.open_track("verify", cwd=work)
                self.round(T0, verify="idle")
                self.round(LONG, verify="idle")
                self.assertEqual(len(self.h.prompts()), times)

    def test_폴더로만_이어진_앞_작업의_스레드는_트랙의_것이_아니다(self):
        ask = [{"id": "o1", "prompt": "?", "stopped": True, "since": T0}]

        def old(work, n, **more):
            return dict({"id": f"old{n}", "name": f"옛일{n} · 앞 작업 {n}", "paths": [f"{work}/a{n}.md"], "open": ask,
                         "last_at": LONG + n}, **more)

        def named(work):
            return {"id": "new", "name": "shop · 새 작업", "open": [], "last_at": T0}

        def branched(work):
            return {"id": "new", "name": "새 작업", "open": [], "last_at": T0,
                    "pulls": [{"head": self.git(work, "symbolic-ref", "--short", "HEAD")}]}

        for why, mine, title in (("이름으로 이어진 스레드가 있다", named, "새 작업"),
                                 ("브랜치로 이어진 스레드가 있다", branched, "새 작업"),
                                 ("앞 작업의 스레드뿐이다", None, None)):
            with self.subTest(why):
                self.setUp()
                work = self.repo("work")
                (self.tmp / "none.json").write_text(json.dumps({"repos": [str(work)]}), encoding="utf-8")
                threads = [old(work, 1), old(work, 2), old(work, 3, archived=True, open=[], closed_at=LONG - 60)]
                threads += [mine(work)] if mine else []
                got = {"ok": True, "url": None, "bad": 0, "why": None,
                       "projects": [{"project": {"root": str(work)}, "threads": threads}]}
                self.board._inbox.read = lambda root, got=got: got
                self.board._gh_poll = lambda *a: None  # 지휘 설정이 있으면 진짜 gh를 부른다
                self.open_track("verify", cwd=work)
                self.round(T0, verify="idle")
                self.round(LONG, verify="idle")
                model = json.loads((self.state / "board.json").read_text(encoding="utf-8"))
                track = model["tracks"][0]
                self.assertEqual((track["title"], track["thread"]), (title, "new" if mine else None))
                self.assertEqual((track["asked"], track["waiting"]), (False, False))
                self.assertEqual([(x["thread"], x["track"]) for x in model["my_turn"] if x["kind"] == "question"],
                                 [("old1", None), ("old2", None)])  # 물음은 남고 새 트랙의 이름을 달지 않는다
                self.assert_woke_once()  # 앞 작업의 물음과 닫힌 시각이 이 트랙의 깨우기를 미루지 않는다


class 깨진_글자가_든_step_이름(상태판_한_바퀴):
    """index.json의 `\\ud83d` 하나는 짝 없는 서러게이트로 읽힌다. UTF-8로는 못 쓰는 글자다."""

    NAME = "결제 \ud83d 창"

    def setUp(self):
        super().setUp()
        work = self.repo("work")
        self.git(work, "update-ref", "refs/remotes/origin/HEAD", "HEAD")  # 없으면 상태판이 단계를 「모름」으로 본다
        phase = work / "phases" / "pay"
        phase.mkdir(parents=True)
        steps = [{"step": 1, "name": self.NAME, "status": "in_progress"}]
        (phase / "index.json").write_text(json.dumps({"phase": "pay", "steps": steps}), encoding="utf-8")
        self.open_track("verify", cwd=work)

    def test_상태_파일이_써지고_이름이_그대로_읽힌다(self):
        self.round(T0, verify="working")
        text = (self.state / "board.json").read_text(encoding="utf-8")
        self.assertIn(self.NAME, json.dumps(json.loads(text), ensure_ascii=False))

    def test_트랙_기록도_써지고_그대로_읽힌다(self):
        path = self.state / "tracks.jsonl"
        seat._append_jsonl(str(path), {"name": self.NAME, "뒤": "한글"})
        last = path.read_text(encoding="utf-8").splitlines()[-1]
        self.assertEqual(json.loads(last), {"name": self.NAME, "뒤": "한글"})

    def test_화면에_그려도_멈추지_않는다(self):
        with (self.tmp / "tty").open("wb") as f, mock.patch.object(seat, "_board_size", lambda: (100, 40)):
            drawn = seat._BoardScreen(f.fileno())
            drawn.draw([seat.Row(0, self.NAME, tasks=[seat.Task(self.NAME, "doing")])], (100, 40), None)
            with mock.patch.object(drawn, "_aim", lambda spot: (1, 0)):
                drawn.point((1, 1))
        shown = (self.tmp / "tty").read_text(encoding="utf-8")
        self.assertEqual(shown.count("결제 ? 창"), 2)


class 설정_받기가_멈췄을_때(상태판_한_바퀴):
    def setUp(self):
        super().setUp()
        self.checkout = self.repo("checkout")
        self.head = self.git(self.checkout, "rev-parse", "HEAD")
        patch = mock.patch.object(seat, "sync_checkout", lambda: str(self.checkout))
        patch.start()
        self.addCleanup(patch.stop)

    def look(self, times, start=0, status="idle"):
        """받기가 멈춘 것을 times번 이어 본다."""
        for i in range(start, start + times):
            now = T0 + i * 300
            seen = {"head": self.head, "read_at": now, "behind": 2, "since": T0 - 7200, "lost": False}
            self.keep(self.board._wake_sync(seen, status, BOSS_PANE, now))

    def test_이어_멈춰_있으면_한_번만_넣는다(self):
        self.look(seat.SYNC_WAKE_READS - 1)
        self.assertEqual(self.h.prompts(), [])
        self.look(3, start=seat.SYNC_WAKE_READS - 1)
        self.assertEqual([pane for pane, _ in self.h.prompts()], [BOSS_PANE])

    def test_지금_못_넣는_때면_미루고_되면_그때_한_번_넣는다(self):
        for why, boss, text in NOT_NOW:
            with self.subTest(why):
                self.setUp()
                self.h.screen = text
                self.look(seat.SYNC_WAKE_READS + 1, status=boss)
                self.assertEqual(self.h.prompts(), [])
                self.h.screen = screen()
                self.look(2, start=seat.SYNC_WAKE_READS + 1)
                self.assertEqual(len(self.h.prompts()), 1)

    def test_herdr가_넣기를_거절하면_다시_넣는다(self):
        self.h.fail[("agent", "prompt")] = "agent_not_ready"
        self.look(seat.SYNC_WAKE_READS)
        self.assertEqual(len(self.wakes("failed")), 1)
        self.h.fail.clear()
        self.h.calls.clear()
        self.look(2, start=seat.SYNC_WAKE_READS)
        self.assertEqual(len(self.h.prompts()), 1)

    def test_상태판이_다시_떠도_또_넣지_않는다(self):
        self.look(seat.SYNC_WAKE_READS)
        self.board = seat.BoardLoop(self.h, BOSS, IDLE_MIN)
        self.look(seat.SYNC_WAKE_READS + 1, start=seat.SYNC_WAKE_READS)
        self.assertEqual(len(self.h.prompts()), 1)

    def test_그_사이_받았으면_넣지_않는다(self):
        self.commit(self.checkout)
        self.look(seat.SYNC_WAKE_READS + 1)
        self.assertEqual(self.h.prompts(), [])


class 트랙_세션이_자주_압축될_때(상태판_한_바퀴):
    def setUp(self):
        super().setUp()
        self.open_track("verify")
        self.sids, self.now = {}, T0  # sids: 칸 이름 → herdr가 아는 지금 세션 번호

    def agent(self, name, pane, status):
        got = dict(상태판_한_바퀴.agent(name, pane, status), cwd=str(self.tmp))
        return dict(got, agent_session={"value": self.sids[name]}) if name in self.sids else got

    def write(self, sid, *lines):
        path = self.projects / seat.project_dir(str(self.tmp)) / f"{sid}.jsonl"
        path.parent.mkdir(exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write("".join(lines))

    def compact(self, times, sid="sid-verify"):
        self.write(sid, *(json.dumps({"type": "system", "subtype": "compact_boundary", "uuid": str(seat.uuid.uuid4())}) + "\n"
                          for _ in range(times)))

    def look(self, times=2):
        """몇 바퀴 돈다. 돌려줌: 지금까지 지휘 칸에 넣은 글들."""
        for _ in range(times):
            self.now += 5
            self.round(self.now, verify="working")
        self.assertEqual({pane for pane, _ in self.h.prompts()} - {BOSS_PANE}, set())
        return [line for _, line in self.h.prompts()]

    def test_열_번째마다_한_번씩만_넣는다(self):
        self.compact(9)
        self.assertEqual(self.look(), [])
        self.compact(1)
        self.assertEqual(len(self.look()), 1)
        self.assertIn("=shop(verify) 10번 · 다음 끊을 자리를 정한다", self.look()[0])
        self.compact(9)
        self.assertEqual(len(self.look()), 1)
        self.compact(1)
        self.assertEqual(len(self.look()), 2)
        self.assertIn(" 20번 ", self.look()[1])

    def test_처음_볼_때_이미_많으면_지금_횟수로_한_번만_넣는다(self):
        self.compact(38)
        self.assertEqual([" 38번 " in line for line in self.look(3)], [True])

    def test_압축_줄이_아니거나_베껴진_줄은_세지_않는다(self):
        self.compact(9)
        row = {"type": "system", "subtype": "compact_boundary", "uuid": "same"}
        self.write("sid-verify", json.dumps({"type": "user", "message": {"content": json.dumps(row)}}) + "\n",
                   json.dumps(dict(row, type="user")) + "\n", '{"compact_boundary\n')
        self.assertEqual(self.look(), [])
        self.write("sid-verify", json.dumps(row)[:-1])  # 쓰는 중인 줄
        self.assertEqual(self.look(), [])
        self.write("sid-verify", json.dumps(row)[-1:] + "\n")
        self.assertEqual([" 10번 " in line for line in self.look()], [True])
        self.write("sid-verify", *[json.dumps(row) + "\n"] * 10)
        self.assertEqual(len(self.look()), 1)

    def test_세션_번호가_다르면_0부터_센다(self):
        self.compact(10)
        self.assertEqual(len(self.look()), 1)
        self.sids["shop-verify"] = "sid-new"
        self.compact(9, "sid-new")
        self.assertEqual(len(self.look()), 1)
        self.compact(1, "sid-new")
        self.assertEqual(len(self.look()), 2)

    def test_기록이_줄어들면_처음부터_다시_센다(self):
        self.write("sid-verify", "x" * 5000 + "\n")
        self.compact(5)
        self.assertEqual(self.look(), [])
        next(self.projects.glob("*/sid-verify.jsonl")).unlink()
        self.compact(10)
        self.assertEqual([" 10번 " in line for line in self.look()], [True])

    def test_지휘의_압축으로는_넣지_않는다(self):
        self.sids[BOSS] = "sid-boss"
        seat._ledger_start(BOSS, None, "conductor", "sid-boss", str(self.tmp), BOSS_PANE)
        self.compact(30, "sid-boss")
        self.assertEqual(self.look(), [])

    def test_대기_트랙도_센다(self):
        seat._append_jsonl(self.board.ledger_path, {"kind": "hold", "track": "shop", "at": seat._iso(T0)})
        self.compact(10)
        self.assertEqual(len(self.look()), 1)

    def test_지금_못_넣는_때면_미루고_되면_그때_한_번_넣는다(self):
        for why, boss, text in NOT_NOW:
            with self.subTest(why):
                self.setUp()
                self.compact(10)
                self.boss, self.h.screen = boss, text
                self.assertEqual(self.look(), [])
                self.assertEqual(len(self.wakes("deferred")), 1)
                self.boss, self.h.screen = "idle", screen()
                self.assertEqual(len(self.look()), 1)

    def test_herdr가_넣기를_거절하면_다시_넣는다(self):
        self.compact(10)
        self.h.fail[("agent", "prompt")] = "agent_not_ready"
        self.look()
        self.assertEqual(len(self.wakes("failed")), 1)
        self.h.fail.clear()
        self.h.calls.clear()
        self.assertEqual(len(self.look()), 1)

    def test_herdr가_늦게_답해도_지휘의_기록에_있으면_다시_넣지_않는다(self):
        self.sids[BOSS] = "sid-boss"
        self.write("sid-boss", "{}\n")
        self.compact(10)
        self.h.fail[("agent", "prompt")] = "timeout"
        line = self.look(1)[0]
        self.h.fail.clear()
        self.write("sid-boss", json.dumps({"type": "user", "message": {"content": line}}, ensure_ascii=False) + "\n")
        self.assertEqual(len(self.look()), 1)
        self.assertEqual(len(self.wakes("delivered")), 1)

    def test_상태판이_다시_떠도_또_넣지_않는다(self):
        self.compact(10)
        self.look()
        self.board = seat.BoardLoop(self.h, BOSS, IDLE_MIN)
        self.assertEqual(len(self.look()), 1)
        self.compact(10)
        self.assertEqual(len(self.look()), 2)

    def test_둘이_함께_닿으면_한_바퀴에_하나씩_넣는다(self):
        self.open_track("impl")
        self.compact(10)
        self.compact(10, "sid-impl")
        for want in (1, 2, 2):
            self.now += 5
            self.round(self.now, verify="working", impl="working")
            self.assertEqual(len(self.h.prompts()), want)


class 지울_폴더가_있을_때(상태판_한_바퀴):
    def setUp(self):
        super().setUp()
        self.folder = self.repo("done")
        self.found = [{"repo": "shop", "path": str(self.folder), "head": self.git(self.folder, "rev-parse", "HEAD")}]

    def wake(self, times=1, status="idle"):
        for i in range(times):
            self.keep(self.board._wake_cleanup(self.found, status, BOSS_PANE, T0 + i))

    def test_깨끗하면_한_번만_넣는다(self):
        self.wake(3)
        self.assertEqual([pane for pane, _ in self.h.prompts()], [BOSS_PANE])

    def test_지금_못_넣는_때면_미루고_되면_그때_한_번_넣는다(self):
        for why, boss, text in NOT_NOW:
            with self.subTest(why):
                self.setUp()
                self.h.screen = text
                self.wake(2, status=boss)
                self.assertEqual(self.h.prompts(), [])
                self.h.screen = screen()
                self.wake(2)
                self.assertEqual(len(self.h.prompts()), 1)

    def test_herdr가_넣기를_거절하면_다시_넣는다(self):
        self.h.fail[("agent", "prompt")] = "agent_not_ready"
        self.wake()
        self.assertEqual(len(self.wakes("failed")), 1)
        self.h.fail.clear()
        self.h.calls.clear()
        self.wake(2)
        self.assertEqual(len(self.h.prompts()), 1)

    def test_상태판이_다시_떠도_또_넣지_않는다(self):
        self.wake()
        self.board = seat.BoardLoop(self.h, BOSS, IDLE_MIN)
        self.wake(2)
        self.assertEqual(len(self.h.prompts()), 1)

    def test_그_사이_파일이_생겼으면_넣지_않는다(self):
        (self.folder / "new.txt").write_text("x", encoding="utf-8")
        self.wake()
        self.assertEqual(self.h.prompts(), [])

    def test_그_사이_커밋이_생겼으면_넣지_않는다(self):
        self.commit(self.folder)
        self.wake()
        self.assertEqual(self.h.prompts(), [])


class 새_트랙을_열_때(임시_자리):
    def open(self, h):
        self.claude_json.write_text('{"projects": {}}', encoding="utf-8")
        args = types.SimpleNamespace(track="shop", role="verify", cwd=str(self.tmp), claude_args=[], prompt="첫 글")
        return self.quiet(seat.cmd_track, h, args)

    def test_정상으로_시작하면_첫_글을_한_번_넣는다(self):
        h = FakeHerdr()
        self.assertEqual(self.open(h), 0)
        self.assertEqual(h.prompts(), [("shop-verify", "첫 글")])

    def test_확인_창에서_막히면_첫_글을_넣지_않는다(self):
        h = FakeHerdr()
        h.fail[("agent", "start")] = "agent_not_ready"
        self.assertEqual(self.open(h), 3)
        self.assertEqual(h.prompts(), [])

    def test_시작이_실패하면_첫_글을_넣지_않는다(self):
        h = FakeHerdr()
        h.fail[("agent", "start")] = "agent_failed"
        self.assertEqual(self.open(h), 1)
        self.assertEqual(h.prompts(), [])

    def closed(self, h):
        return [c for c in h.calls if c[1] == "close"]

    def starts(self):
        path = self.state / "tracks.jsonl"
        return [json.loads(x)["name"] for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def test_시간을_넘겼어도_칸에_세션이_있으면_닫지_않고_확인을_청한다(self):
        for why, row, renamed in (("뜨는 중이다", {"name": "shop-verify"}, []),
                                  ("herdr가 포기한 뒤 이름 없이 떴다", {"agent": "claude"},
                                   [("agent", "rename", "p9", "shop-verify")])):
            with self.subTest(why):
                self.setUp()
                h = FakeHerdr()
                h.fail[("agent", "start")] = "timeout"
                h.after_start = [dict(row, pane_id="p9")]
                self.assertEqual(self.open(h), 3)
                self.assertEqual((self.closed(h), h.prompts()), ([], []))
                self.assertEqual([c for c in h.calls if c[:2] == ("agent", "rename")], renamed)
                self.assertEqual(self.starts(), ["shop-verify"])

    def test_시간을_넘기고_목록도_못_읽으면_닫지_않는다(self):
        h = FakeHerdr()
        h.fail[("agent", "start")] = "timeout"
        h.fail_after_start = {("agent", "list"): "timeout"}
        self.assertEqual(self.open(h), 3)
        self.assertEqual((self.closed(h), h.prompts()), ([], []))

    def test_시간을_넘기고_칸에_세션이_없으면_만든_탭을_닫는다(self):
        h = FakeHerdr()
        h.fail[("agent", "start")] = "timeout"
        h.after_start = [{"name": "other", "pane_id": "p1"}]
        self.assertEqual(self.open(h), 1)
        self.assertEqual(self.closed(h), [("tab", "close", "t9")])
        self.assertEqual(self.starts(), [])


class 지휘_자리를_열_때(임시_자리):
    def up(self, *after_start):
        """세션 열기가 시간을 넘긴다. after_start는 그 뒤 목록에 있는 칸들."""
        h = FakeHerdr()
        h.fail[("agent", "start")] = "timeout"
        h.after_start = list(after_start)
        h.replies = {("workspace", "list"): {"workspaces": []},
                     ("workspace", "create"): {"workspace": {"workspace_id": "w1"}, "tab": {"tab_id": "t1"},
                                               "root_pane": {"pane_id": "p1"}},
                     ("pane", "split"): {"pane": {"pane_id": "p2"}}}
        args = types.SimpleNamespace(cwd=str(self.tmp), conductor=BOSS, timeout_min=15, interval=10, gh_interval=300,
                                     claude_args=[])
        return h, lambda: self.quiet(seat.cmd_up, h, args)

    def test_시간을_넘겼어도_칸에_세션이_있으면_이름을_붙이고_확인을_청한다(self):
        h, run = self.up({"agent": "claude", "pane_id": "p1"})
        self.assertEqual(run(), 3)
        self.assertIn(("agent", "rename", "p1", BOSS), h.calls)
        self.assertEqual(json.loads((self.state / "tracks.jsonl").read_text(encoding="utf-8"))["name"], BOSS)

    def test_시간을_넘기고_칸에_세션이_없으면_오류를_낸다(self):
        h, run = self.up()
        with self.assertRaises(seat.HerdrError):
            run()
        self.assertFalse((self.state / "tracks.jsonl").exists())


class 진짜_명령으로_부를_때(임시_자리):
    """가짜 herdr 명령을 진짜로 띄워 제한 시간을 본다. slow에 적힌 명령만 늦게 답한다."""

    LIMIT_S, SLOW_S = 1.0, 2.0  # 보통 명령의 제한 시간과, 그것을 넘겨 답하는 시간

    def herdr(self, slow):
        exe = self.bin / "herdr"
        exe.write_text(f'''#!/bin/sh
echo "$*" >> "{self.tmp}/herdr.log"
[ "$1 $2" = "{slow}" ] && sleep {self.SLOW_S}
case "$1 $2" in
  "workspace list") echo '{{"result":{{"workspaces":[{{"workspace_id":"w1","label":"seat"}}]}}}}' ;;
  "tab create") echo '{{"result":{{"tab":{{"tab_id":"t9"}},"root_pane":{{"pane_id":"p9"}}}}}}' ;;
  *) echo '{{"result":{{}}}}' ;;
esac
''', encoding="utf-8")
        exe.chmod(0o755)
        return seat.Herdr(None, timeout_s=self.LIMIT_S)

    def test_세션이_늦게_떠도_herdr의_기다림_안이면_열린다(self):
        self.claude_json.write_text('{"projects": {}}', encoding="utf-8")
        args = types.SimpleNamespace(track="shop", role="verify", cwd=str(self.tmp), claude_args=[], prompt="첫 글")
        self.assertEqual(self.quiet(seat.cmd_track, self.herdr("agent start"), args), 0)
        log = (self.tmp / "herdr.log").read_text(encoding="utf-8")
        self.assertNotIn("close", log)
        self.assertIn("agent prompt shop-verify 첫 글", log)

    def test_다른_명령은_늦으면_짧게_끊긴다(self):
        h = self.herdr("agent list")
        with self.assertRaises(seat.HerdrError) as caught:
            h("agent", "list")
        self.assertEqual(caught.exception.code, "timeout")

    def test_세션_열기는_herdr가_먼저_포기한다(self):
        h, seen = seat.Herdr(None), []
        with mock.patch.object(seat.subprocess, "run", side_effect=lambda cmd, **kw: seen.append((cmd, kw["timeout"]))
                               or types.SimpleNamespace(returncode=0, stdout="", stderr="")):
            seat._agent_start(h, "shop-verify", "p9", "--session-id", "sid")
            h("agent", "list")
        (cmd, limit), (_, usual) = seen
        self.assertGreater(limit, int(cmd[cmd.index("--timeout") + 1]) / 1000)
        self.assertLess(cmd.index("--timeout"), cmd.index("--"))  # 뒤에 있으면 claude의 인자가 된다
        self.assertEqual(usual, 10)


# ---- 폴더 신뢰 설정 ----

class 폴더_신뢰_쓰기(임시_자리):
    def setUp(self):
        super().setUp()
        self.backups = self.state / "backup"
        self.before = {"theme": "어두움", "projects": {
            "/tmp/shop": {"hasTrustDialogAccepted": False, "allowedTools": ["Bash"], "count": 3},
            "/tmp/other": {"hasTrustDialogAccepted": False}}}
        self.claude_json.write_text(json.dumps(self.before, indent=2, ensure_ascii=False), encoding="utf-8")
        self.claude_json.chmod(0o640)

    def write(self, folder="/tmp/shop"):
        return self.quiet(seat.write_trust, folder)

    def test_그_폴더의_신뢰_값만_바뀌고_권한은_그대로다(self):
        self.assertTrue(self.write())
        self.before["projects"]["/tmp/shop"]["hasTrustDialogAccepted"] = True
        self.assertEqual(json.loads(self.claude_json.read_text(encoding="utf-8")), self.before)
        self.assertEqual(stat.S_IMODE(self.claude_json.stat().st_mode), 0o640)

    def test_처음_보는_폴더는_새로_더한다(self):
        self.assertTrue(self.write("/tmp/new"))
        self.before["projects"]["/tmp/new"] = {"hasTrustDialogAccepted": True}
        self.assertEqual(json.loads(self.claude_json.read_text(encoding="utf-8")), self.before)

    def test_새_백업은_고치기_전_글이고_오래된_백업부터_지운다(self):
        self.backups.mkdir()
        old = [f"claude.json.2020010{i}-000000" for i in range(1, 8)]
        for name in old + ["memo.txt"]:
            (self.backups / name).write_text(name, encoding="utf-8")
        original = self.claude_json.read_text(encoding="utf-8")
        self.assertTrue(self.write())
        left = {p.name for p in self.backups.iterdir()}
        new = left - set(old) - {"memo.txt"}
        self.assertEqual(len(new), 1)
        backup = self.backups / new.pop()
        self.assertEqual(backup.read_text(encoding="utf-8"), original)
        self.assertEqual(stat.S_IMODE(backup.stat().st_mode), 0o600)  # 설정 전체의 사본이라 다른 계정이 못 읽게
        self.assertEqual(left & set(old), set(old[-(seat.TRUST_BACKUP_KEEP - 1):]))
        self.assertIn("memo.txt", left)

    def test_설정_파일이_링크면_링크를_두고_원본을_고친다(self):
        real = self.tmp / "real.json"
        self.claude_json.rename(real)
        self.claude_json.symlink_to(real)
        self.assertTrue(self.write())
        self.assertTrue(self.claude_json.is_symlink())
        self.assertTrue(json.loads(real.read_text(encoding="utf-8"))["projects"]["/tmp/shop"]["hasTrustDialogAccepted"])

    def test_깨진_파일은_덮지_않는다(self):
        for text in ("{깨짐", "", "[]", '{"projects": []}', '{"projects": {"/tmp/shop": 1}}'):
            with self.subTest(text=text):
                self.claude_json.write_text(text, encoding="utf-8")
                self.assertFalse(self.write())
                self.assertEqual(self.claude_json.read_text(encoding="utf-8"), text)

    def test_이미_신뢰면_성공이고_파일을_건드리지_않는다(self):
        self.assertTrue(self.write())
        seen = self.claude_json.stat()
        self.assertTrue(self.write())
        now = self.claude_json.stat()
        self.assertEqual((now.st_ino, now.st_mtime_ns), (seen.st_ino, seen.st_mtime_ns))

    def test_읽은_뒤_다른_세션이_바꿨으면_덮지_않는다(self):
        theirs, real = '{"projects": {}, "theirs": "다른 세션이 쓴 글"}', seat.set_trust

        def changed_meanwhile(text, folder):
            out = real(text, folder)
            self.claude_json.write_text(theirs, encoding="utf-8")
            return out

        with mock.patch.object(seat, "set_trust", changed_meanwhile):
            self.assertFalse(self.write())
        self.assertEqual(self.claude_json.read_text(encoding="utf-8"), theirs)
        self.assertEqual([p.name for p in self.tmp.glob(".claude.json.seat-*")], [])


# ---- 메모리 노트 지우기 ----

class 메모리_폴더(임시_자리):
    INDEX = "# 목록\n- [가](a.md) — 첫째\n- [나](b.md) — 둘째\n- [둘 다](a.md) · [나](b.md)\n"

    def setUp(self):
        super().setUp()
        self.folder = self.projects / FOLDER / "memory"
        self.folder.mkdir(parents=True)
        for name in ("a.md", "b.md"):
            (self.folder / name).write_text(f"{name}의 글\n", encoding="utf-8")
        self.index = self.folder / "MEMORY.md"
        self.index.write_text(self.INDEX, encoding="utf-8")

    @staticmethod
    def mark(path):
        st = os.lstat(path)
        return st.st_mtime_ns, st.st_size

    def index_text(self):
        return self.index.read_text(encoding="utf-8")

    def assert_nothing_trashed(self):
        self.assertEqual(self.trash_calls(), [])
        self.assertEqual(self.index_text(), self.INDEX)


class 노트_하나_지우기(메모리_폴더):
    def trash(self, name="a.md", project=FOLDER, mark=None):
        return seat.trash_note(project, name, mark or self.mark(self.folder / name))[0]

    def test_그_노트만_휴지통에_가고_그_노트만의_줄만_빠진다(self):
        self.index.chmod(0o640)
        self.assertTrue(self.trash())
        self.assertEqual(self.trash_calls(), [str(self.folder / "a.md")])
        self.assertEqual((self.trashed / "a.md").read_text(encoding="utf-8"), "a.md의 글\n")
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["MEMORY.md", "b.md"])
        self.assertEqual(self.index_text(), self.INDEX.replace("- [가](a.md) — 첫째\n", ""))
        self.assertEqual(stat.S_IMODE(self.index.stat().st_mode), 0o640)

    def test_본_뒤_바뀐_노트는_지우지_않는다(self):
        seen = self.mark(self.folder / "a.md")
        (self.folder / "a.md").write_text("다른 세션이 고친 글\n", encoding="utf-8")
        self.assertFalse(self.trash(mark=seen))
        self.assert_nothing_trashed()

    def test_크기가_같아도_고친_시각이_바뀌었으면_지우지_않는다(self):
        ns, size = seen = self.mark(self.folder / "a.md")
        os.utime(self.folder / "a.md", ns=(ns, ns + 1_000_000_000))
        self.assertEqual(self.mark(self.folder / "a.md")[1], size)
        self.assertFalse(self.trash(mark=seen))
        self.assert_nothing_trashed()

    def test_링크인_노트는_지우지_않는다(self):
        (self.folder / "link.md").symlink_to(self.folder / "a.md")
        self.assertFalse(self.trash("link.md"))
        self.assert_nothing_trashed()

    def test_링크인_폴더_안의_노트는_지우지_않는다(self):
        (self.projects / "linked").symlink_to(self.projects / FOLDER)
        (self.projects / "half").mkdir()
        (self.projects / "half" / "memory").symlink_to(self.folder)
        for project in ("linked", "half"):
            with self.subTest(project):
                self.assertFalse(self.trash(project=project))
                self.assert_nothing_trashed()

    def test_목록_파일은_지우지_않는다(self):
        self.assertFalse(self.trash("MEMORY.md"))
        self.assert_nothing_trashed()

    def test_이름에_경로가_섞이면_지우지_않는다(self):
        (self.projects / FOLDER / "out.md").write_text("밖의 글\n", encoding="utf-8")
        for project, name in ((FOLDER, "../out.md"), (FOLDER, "../memory/a.md"), (f"x/../{FOLDER}", "a.md"), (FOLDER, "..")):
            with self.subTest(project=project, name=name):
                self.assertFalse(self.trash(name, project))
                self.assert_nothing_trashed()

    def test_휴지통에_못_갔으면_노트와_목록이_그대로다(self):
        for why, code in (("명령이 실패했다", 1), ("성공이라면서 안 옮겼다", 0)):
            with self.subTest(why):
                self.trash_exits(code, moves=False)
                self.assertFalse(self.trash())
                self.assertEqual(self.trash_calls()[-1:], [str(self.folder / "a.md")])
                self.assertTrue((self.folder / "a.md").exists())
                self.assertEqual(self.index_text(), self.INDEX)

    def test_목록을_쓰는_사이_자꾸_바뀌면_그쪽_글을_남긴다(self):
        real, added = seat.index_without, []

        def changed_meanwhile(text, name):
            added.append(f"- 다른 세션의 줄 {len(added)}\n")
            with self.index.open("a", encoding="utf-8") as f:
                f.write(added[-1])
            return real(text, name)

        with mock.patch.object(seat, "index_without", changed_meanwhile):
            self.trash()
        self.assertGreater(len(added), 0)
        self.assertEqual(self.index_text(), self.INDEX + "".join(added))


class 메모리_탭에서_지우기(메모리_폴더):
    def setUp(self):
        super().setUp()
        self.view = seat._MemoryView()
        self.memory = dict(seat.scan_memory(str(self.projects), []), at=T0)
        self.press(T0, "right")  # 노트 층으로 들어간다
        self.picked = self.view.file
        self.assertIn(self.picked, ("a.md", "b.md"))

    def press(self, now, *keys):
        self.view.moves += keys
        self.view.take(self.memory, 100, 30, now)

    def type(self, now, text):
        """입력기가 보낸 글자를 바이트에서부터 읽어 누른다."""
        keys, rest = seat.parse_keys(text.encode("utf-8"))
        self.assertEqual(rest, b"")
        self.press(now, *keys)

    def test_x_다음_y는_고른_노트만_지운다(self):
        self.press(T0 + 1, "down")
        other = self.view.file
        self.assertNotEqual(other, self.picked)
        self.press(T0 + 2, "x")
        self.assertEqual(self.trash_calls(), [])
        self.press(T0 + 3, "y")
        self.assertEqual(self.trash_calls(), [str(self.folder / other)])

    def test_x_없이_y만_누르면_안_지운다(self):
        self.press(T0 + 1, "y")
        self.assert_nothing_trashed()

    def test_물음이_보이기_전의_y로는_안_지운다(self):
        self.press(T0 + 1, "x", "y")
        self.assert_nothing_trashed()

    def test_x_뒤에_다른_키를_누르면_그만둔다(self):
        for key in ("pgup", "tab"):
            with self.subTest(key):
                self.press(T0 + 1, "x")
                self.press(T0 + 2, key)
                self.press(T0 + 3, "y")
                self.assert_nothing_trashed()

    def test_한글_입력_상태의_같은_글쇠도_고른_노트만_지운다(self):
        self.type(T0 + 1, "ㅌ")
        self.assertEqual(self.trash_calls(), [])
        self.type(T0 + 2, "ㅛ")
        self.assertEqual(self.trash_calls(), [str(self.folder / self.picked)])

    def test_한글_글쇠가_나뉘어_와도_한_번으로_읽는다(self):
        raw = "ㅌ".encode("utf-8")
        for cut in (1, 2):
            keys, rest = seat.parse_keys(raw[:cut])
            self.assertEqual((keys, rest), ([], raw[:cut]))
            self.assertEqual(seat.parse_keys(rest + raw[cut:]), (["x"], b""))

    def test_물음_뒤에_다른_한글_글쇠를_누르면_그만둔다(self):
        for text in ("ㅁ", "툐", "ㅌ"):
            with self.subTest(text):
                self.press(T0 + 1, "x")
                self.type(T0 + 2, text)
                self.press(T0 + 3, "pgup")
                self.type(T0 + 4, "ㅛ")
                self.assert_nothing_trashed()

    def test_한글_글쇠_둘이_한꺼번에_와도_안_지운다(self):
        self.type(T0 + 1, "ㅌㅛ")
        self.type(T0 + 2, "툐")
        self.assert_nothing_trashed()

    def test_5초가_지난_y로는_안_지운다(self):
        self.press(T0 + 1, "x")
        self.press(T0 + 6.1, "y")
        self.assert_nothing_trashed()

    def test_5초_안의_y는_지운다(self):
        self.press(T0 + 1, "x")
        self.press(T0 + 5.9, "y")
        self.assertEqual(self.trash_calls(), [str(self.folder / self.picked)])

    def test_물은_뒤_노트가_바뀌면_안_지운다(self):
        self.press(T0 + 1, "x")
        (self.folder / self.picked).write_text("다른 세션이 고친 글\n", encoding="utf-8")
        self.press(T0 + 2, "y")
        self.assert_nothing_trashed()


if __name__ == "__main__":
    unittest.main()
