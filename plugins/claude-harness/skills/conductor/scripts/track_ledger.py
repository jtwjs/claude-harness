#!/usr/bin/env python3
"""지휘 장부 — 지휘가 일이 생길 때 한 번만 적는 파일 (하네스 레포 ADR-080, 2026-12-20).

파일: <지휘 자리>/ledger.jsonl. 한 줄이 JSON 하나다. 덧붙이기만 하고, 있는 줄은 고치거나 지우지 않는다.
다른 곳에 주인이 있는 사실(할 일 상태 · PR 상태 · 열린 질문)은 적지 않는다.

칸 (빈 칸은 쓰지 않는다)
    번호        1부터. 「가장 큰 번호」와 「전체 줄 수」 중 큰 것 + 1 (깨진 줄이 쓰던 번호를 다시 쓰지 않는다)
    시각        ISO 8601, 초까지, 시간대 포함
    종류        부탁 · 트랙 · 막힘 · 판정 · 약속
    트랙        트랙 이름 [a-z0-9][a-z0-9-]*. 막힘에 없으면 지휘의 막힘이다
    글          한 줄
    제목        상태판에 보일 짧은 한 줄. 부탁 · 약속에만. 없어도 된다
    할 일 노트  세컨드브레인(conductor.json secondBrain.path) 기준 상대 경로, `.md` 없이
    링크        목록. 트랙을 여는 줄은 owner/repo, 닫는 줄은 머지된 PR owner/repo#번호
    날짜        YYYY-MM-DD
    닫는 줄     이 줄이 닫는 줄의 번호. 닫는 줄의 종류와 트랙은 닫히는 줄과 같다
    제목 붙는 줄  이 줄의 제목이 붙는 부탁 · 약속의 번호. 종류는 붙는 줄과 같고 글은 없다. 여럿이면 마지막 것을 쓴다
    할 일 처리  트랙을 닫는 줄에만. done = 할 일도 끝 · keep = 할 일은 그대로 · dropped = 그만둠(장부만 닫음)
    옛 상태     트랙을 닫는 줄에만. 바꾸기 전 할 일 노트의 status
    실수        부탁에만. 이 부탁이 막으려는 실수의 ID(실수 원장 misses.md의 원인). 없어도 된다
    올림 키     판정에만. queue가 대기함에 쓴 줄의 키
    바꾸는 줄   판정에만(닫는 줄 말고). 이 판정이 바꾼 앞 판정의 번호. 옛 판정 하나를 바꾸는 판정은 하나다
    옮긴 줄     부탁 · 약속을 닫는 줄에만. 닫은 일을 맡은 줄의 번호. 끝난 것이 아니라 옮긴 것이다
    바뀜 · 옮김 · 딸린 줄(그 줄로 옮겨 온 줄. 거쳐 온 줄도 든다)은 적지 않고 읽을 때 위 두 칸에서 계산한다

깨진 줄: JSON 객체가 아니거나, 번호 · 종류 · 시각을 못 읽거나, 다른 칸의 꼴이 위와 다르거나, 여는 줄에 글이 없거나,
    제목 붙는 줄에 제목이 없거나 닫는 줄이 같이 있거나 종류가 부탁 · 약속이 아니거나, 바꾸는 줄 · 옮긴 줄이 위에 적은 자리 밖에 있는 줄.
    사람이 손으로 고치다 틀린 줄도 여기 든다. 그대로 두고 따로 센다.
잠금: 지휘 폴더에 flock을 건다. 장부 파일에 걸면 거부된 명령이 빈 장부를 만든다.

Usage:
    track_ledger.py add <부탁|트랙|막힘|판정|약속> "<글>" [--track T] [--todo <노트 경로>] [--link L …]
                                                  [--date YYYY-MM-DD] [--at <시각>] [--title "<제목>"]   # 제목은 부탁 · 약속만
    track_ledger.py add 부탁 "<글>" <--track T | --link <레포가 보이는 링크> | --seat>
                                                   # 부탁에는 셋 가운데 하나가 있어야 한다. 레포가 보이는 링크: owner/repo ·
                                                   # owner/repo#번호 · github.com/owner/repo 아래 주소. --seat는 어느 트랙 · 레포의
                                                   # 일도 아닌 지휘 자리의 일이다. 장부에 칸으로 남지 않고 --track과 같이 쓰지 않는다
    track_ledger.py add 부탁 "<글>" --miss <ID> <--track T | --link … | --seat>   # 아직 못 막은 실수를 부탁으로 올린다. 열린 부탁 하나만 한 실수를 가리킨다
    track_ledger.py add 판정 "<글>" --replaces <번호>  # 앞 판정을 바꾼다. 이미 바뀐 판정은 가리킬 수 없다
                                                   # 트랙은 이미 쓴 이름이면 멈춘다(종료 2). 그만둔 트랙의 이름도 같다
    track_ledger.py title <번호> "<제목>"           # 이미 적은 부탁 · 약속에 제목을 붙인다. 다시 부르면 뒤의 것이 보인다
    track_ledger.py close <번호> "<글>"             # 부탁 · 약속 · 막힘. 글은 막힘만 없어도 된다
    track_ledger.py close <번호> --into <번호> ["<글>"]  # 부탁 · 약속을 열린 부탁 · 약속 · 트랙으로 옮긴다
    track_ledger.py close <번호> --dropped "<이유>"  # 그만둔 트랙
    track_ledger.py done <트랙> --result "<성과>" [--task done|keep] [--without pr] [--without inbox]
    track_ledger.py done <트랙> --check             # 확인만 하고 쓰지 않는다
    track_ledger.py queue <키> --project "[[<허브 경로>|<이름>]]" --retro "<#PR 번호|PR 없음>" "<배운 것 … · 막힌 지점 …>"
                          --decisions "<글>" --rule "<문장>" "<이유>" "<PR 전체 주소|없음>"
                          --fact "<글>" --counter "<글>" --open "<글>" --todo "<글>" --hypothesis "<글>"
                          [--output "<글>"] [--after-deploy "<글>"] [--track T]
                                                   # 끝 보고의 올릴 것을 대기함에 적는다. 없는 칸은 「없음」으로 준다
                                                   # --retro는 PR마다 한 번이다. 맨 「없음」과 「 · 막힌 지점」이 한 번이 아닌 글은 받지 않는다(종료 1). 회고를 못 받았으면 "못 받음"만 준다. 막힌 것이 없었으면 막힌 지점에 「없음」을 쓴다
                                                   # --rule은 후보마다 한 번이다. 후보가 없으면 --rule 없음 하나다.
                                                   # 후보가 있는지 못 받았으면 --rule "못 받음" 하나다. 둘 다 다른 --rule과 같이 주지 않는다
    track_ledger.py state [--json]                 # 지금 상태. 어디서 불러도 된다
    track_ledger.py find <번호 또는 낱말>           # 줄을 찾아 바뀜 · 옮김 · 닫힘 · 딸린 줄과 같이 보인다. 어디서 불러도 된다
                                                   # 번호는 12와 "#12"를 받는다. #은 따옴표가 없으면 셸이 주석으로 읽는다
                                                   # 낱말은 대소문자를 가리지 않고 글 · 제목 · 닫는 글 · 트랙에서 찾는다. 뒤의 FIND_SHOW개까지 보인다
    --at은 이미 있던 일을 옮겨 적을 때 쓴다. 시간대가 없으면 이 맥의 시간대로 읽는다

state가 읽는 주인: Inbox(inbox_read.py) · GitHub(gh, CLAUDE_CONDUCTOR_GH로 바꿔 끼움) · 세컨드브레인의 할 일 노트 · <지휘 자리>/misses.md ·
    이 맥의 세션 이름(claude agents --json, CLAUDE_CONDUCTOR_CLAUDE로 바꿔 끼움. 대상 레포가 없으면 부르지 않는다).
    「막힌 것」 · 「내 차례」를 가르는 규칙은 build_state에만 둔다. 주인 하나를 못 읽으면 그 칸만 「모름」이다.
    --json은 {"장부": …, "<칸 이름>": {"ok", "why", "items"}, …}. 장부가 없거나 못 읽으면 "장부"만 있다.
    「막힌 것」 · 「남은 부탁」 · 「다음 약속」의 「시각」은 그 줄을 장부에 적은 시각이다(상태판이 기다린 시간을 센다).
    「끝난 트랙」 칸은 --json에만 있다. 닫힌 지 ENDED_DAYS일 안인 트랙의 이름 · 글 · 연 시각 · 닫은 시각이다(상태판이 지난 일의 이름을 찾는다).
    「끝난 것」 칸도 --json에만 있다. 닫힌 지 ENDED_DAYS일 안인 부탁 · 약속의 번호 · 종류 · 글 · 적은 시각 · 닫은 시각이고, 있으면 제목 · 닫는 글이다. 칸의 「며칠」은 ENDED_DAYS다(상태판이 끝난 것을 보인다). 옮긴 것은 없다.
    「옮긴 것」 칸도 --json에만 있다. 다른 줄로 옮긴 부탁 · 약속의 번호 · 종류 · 글 · 적은 시각 · 닫은 시각 · 옮긴 줄 · 마지막 줄이고, 있으면 제목이다.
        마지막 줄(옮김을 끝까지 따라간 줄)이 열려 있거나 옮긴 지 ENDED_DAYS일 안이면 싣는다. 칸의 「며칠」은 ENDED_DAYS다.
    「남은 부탁」 · 「날짜 지남」 · 「다음 약속」 · 「도는 트랙」의 「딸린 줄」은 그 줄로 옮겨 온 줄의 수다. 없으면 칸이 없다.
    「트랙 상한」 칸은 [{"도는 수", "최대", "멈춘 수"}]다. 최대는 설정(conductor.json)의 maxTracks다. 설정에 없으면 items가 비고 글에는 줄이 없다.
        멈춘 트랙은 제목이 「대기: 」로 시작하는 부탁이 열린 트랙이고, 도는 수에 넣지 않는다.
        새 트랙을 열어도 되는지(open_gate)는 session_open.py가 같은 규칙으로 묻는다.
    「장부에 없는 세션」 칸은 이름이 <대상 레포>-<트랙>(뒤에 -verify · -impl · -impl<숫자>가 붙어도 같다)인데 열린 트랙에도, 닫힌 지
        ENDED_DAYS일 안인 트랙에도 없는 세션의 이름들이다. 트랙 표의 영역 이름과 같거나, `-`가 없거나, scout- · tmp-로 시작하는 것은
        트랙 세션이 아니라서 뺀다. 글 출력에는 있을 때와 모를 때만 보인다.
    「실수」 칸도 --json에만 있다. 다른 칸의 꼴에 셋을 더한다. 못 읽었으면 items와 「막은 것」 · 「못 읽은 줄」은 비고 「최근 7일」은 null이다.
        items       [{"ID", "원인", "고칠 것", "묶음", "횟수", "마지막", "최근 기록"}] 원장의 차례. 막은 실수는 없다. 기록이 없으면 횟수 0 · 마지막과 최근 기록 null
                    최근 기록은 「마지막」 날의 「기록」 글이다. 그날 것이 여럿이면 파일에서 가장 뒤의 것
        막은 것     [{"ID", "원인", "장치 날짜", "놓인 자리", "횟수"}] 막은 실수만. 원장의 차례
        최근 7일    {"새로 난 실수": N, "막아 끝낸 실수": N}
        못 읽은 줄  [{"행", "이유"}] misses.md의 행 번호
    글 출력의 마지막 줄은 명령을 거치지 않은 대기 줄의 수다(--json에는 없다). 대기함의 「올림 대기」 줄 가운데 날짜가 queueSince부터이고
        키가 장부의 어느 「올림 키」에도 없는 줄을 센다. 날짜를 못 읽는 줄과 「보낸 쪽: 혼자 도는 세션」 칸이 든 줄(저장소 세션이 적는다)은
        세지 않는다. 설정에 secondBrain이 없으면 이 줄도 없다.
        다른 칸을 다 낸 뒤 NOTE_TIMEOUT_S 안에 구한다. 못 구해도 종료 코드는 그대로다. 경우마다 내는 글자:
        queue 없음        대기함 자리 없음: 세지 않음
        queueSince 없음   대기함을 세기 시작할 날짜 없음: 세지 않음 (secondBrain.queueSince)
        셈                명령을 거치지 않은 대기 줄: <수>
        못 읽음 · 늦음    명령을 거치지 않은 대기 줄: 모름 (<까닭>)
    「놓친 것」의 「열린 원인」은 「실수」의 items 수다. 「고칠 것 빈 또 난 실수」는 「또 난 실수」 가운데 「고칠 것」이 빈 원인의 ID 목록이다. 「남은 부탁」의 「실수」는 그 실수가 지금 items에 있을 때만 싣는다.

실수 원장(misses.md): 손으로 고친다. 상태는 적지 않고 read_misses가 계산한다.
    「## 원장」 표  ID · 원인 · 장치 날짜 · 장치 종류(코드 · 검사 또는 글 · 절차) · 놓인 자리 · 고칠 것. 장치가 없으면 장치 칸 셋을 비운다
    「## 기록」 줄  - YYYY-MM-DD · ID · 글

딸린 줄이 있는 줄을 닫으면(close · done, done --check도) 딸린 줄의 번호와 글을 알린다. 종료 코드를 바꾸지 않는다.

done은 먼저 확인한다: 열린 질문 · 안 닫은 막힘 · 안 머지된 PR · 할 일 노트의 빈 「끝 기준」 ·
    실수 원장에서 「고칠 것」이 빈 「또 난 실수」. 하나라도 남거나 모르면 아무것도 쓰지 않는다.
    빈 「끝 기준」은 --task keep이면 보지 않는다. done이면 본다. 할 일이 끝났는데 빈 줄이 남으면 노트와 장부가 다른 말을 한다.
    실수 원장은 못 읽은 줄이 하나만 있어도 모르는 것이다. <지휘 자리>/misses.md가 없으면 보지 않는다. close --dropped도 보지 않는다.
    할 일 노트를 끝난 폴더로 옮겼는지는 보지 않는다. 할 일을 끝으로 바꾸는 것이 이 명령이라, 부를 때는 아직 안 옮긴 것이 정상이다.
    「손으로 볼 것」의 끝에는 트랙 이름 없는 열린 부탁을 모두 보인다(번호 · 제목이나 글 · 링크). 0개면 내지 않는다. 종료 코드를 바꾸지 않는다.
    다 끝났으면 장부의 닫는 줄 → 할 일 노트의 status → 세컨드브레인 3_Action/log.md 한 줄 차례로 쓴다. 커밋은 하지 않는다.
    log 줄이 있으면 다 쓴 것이다. 줄은 「트랙 <이름> 끝」과 PR 번호로 찾는다(할 일 노트의 이름은 바뀔 수 있다). 쓰다 실패하면 state의 「볼트에 덜 적음」에 보이고, 다시 부르면 빠진 것만 쓴다.
    log의 가장 이른 줄보다 먼저 닫힌 트랙은 log가 옮겨진 것으로 보고, 덜 적음으로 세지도 다시 쓰지도 않는다.
    트랙 이름이 겹친 옛 줄이 있을 수 있다(새로 적는 것은 add가 막는다). 질문 · 막힘 · PR · log 줄은 트랙을 연 시각 뒤의 것만 센다.
    올림 대기 줄이 장부에도 대기함에도 없으면 「알림」에 한 줄을 보인다. 종료 코드를 바꾸지 않는다. 설정에 secondBrain이 없으면 보지 않는다.
        대기함에 손으로 적은 줄은 키의 # 뒤(트랙)와 날짜만 견준다. 키 앞의 허브 이름은 견주지 못해, 이름이 같은 다른 허브의 트랙 줄도 있는 것으로 본다.

queue는 세컨드브레인의 대기함 파일 끝에 한 줄을 덧붙이고 장부에 그 키를 판정 줄로 남긴다. 커밋은 하지 않는다.
    설정(conductor.json secondBrain 아래, 모두 선택 칸)
        queue       대기함 자리. secondBrain.path 기준 상대 경로, 확장자까지. 없으면 쓰지 않는다
        queueTail   줄 끝에 그대로 붙일 한 줄 글자(앞의 빈칸도 값에 넣는다). 없으면 붙이지 않는다
        queueSince  state가 명령을 거치지 않은 줄을 세기 시작할 날짜 YYYY-MM-DD. 그날도 센다. 없으면 세지 않는다. rule_candidates.py도 이 날짜보다 앞선 대기 줄을 보지 않는다
        hubFiles    레포마다의 허브 파일. queue는 읽지 않는다. 규칙 후보를 읽는 명령(rule_candidates.py)이 읽는다
    줄의 꼴  - YYYY-MM-DD · HH:MM · [[<허브 경로>|<이름>]] · 올림 대기 <키> — 산출: … / 회고(#391): … / 결정 기록: …
             / 규칙 후보: <문장> · 이유: … · PR: … / 도메인 사실: … / 반대 근거: … / 남은 문제: … / 저장소 쪽 할 일 후보: …
             / 설계 가설: … / 배포 뒤 확인: …<queueTail>
             한 줄이다. 산출 · 배포 뒤 확인은 줬을 때만 있다. 회고와 규칙 후보는 준 수만큼 준 차례대로 있다. PR이 없으면 「회고(PR 없음)」,
             후보가 없으면 「규칙 후보: 없음」, 못 받았으면 「규칙 후보: 못 받음」이다. 규칙 후보의 문장 · 이유에 있는 빈칸 낀 빗금은 `/`로 바꿔 적고 알린다
    멈추는 때(종료 1, 대기함과 장부는 그대로)
             빠진 칸이 있다 · 회고의 글이 맨 「없음」이다 · 프로젝트가 [[경로|이름]]이나 [[경로]] 하나가 아니다
             키가 <허브 폴더 이름>#<트랙> 꼴([a-z0-9-]+#[A-Za-z0-9][A-Za-z0-9-]*)이 아니다
             키의 # 앞이 링크에서 파일 바로 위 폴더의 이름과 다르다(링크에 폴더가 없어도 멈춘다)
             적을 줄을 ` / `로 다시 갈랐을 때 규칙 후보가 넣은 것과 글이나 차례가 다르거나 `보낸 쪽:` 칸이 생긴다. 까닭에 칸 이름을 낸다
             (칸의 글에 ` / ` 뒤로 `규칙 후보:`나 `보낸 쪽:`이 있다 · 규칙 후보 앞 칸의 글이 빗금으로 끝난다 · 규칙 후보의 글에 바꾸고도 남은 ` / `가 있다)
             규칙 후보의 문장이나 이유에 칸을 가르는 글자(` · 이유: ` · ` · PR: `)가 있다
             같은 키로 다른 글이 이미 있다. 새 키로 적는다
             줄바꿈이 있는 칸 · 꼴이 틀린 --retro · --rule 값은 잘못 부른 것이라 종료 2다
    차례     칸과 줄 끝 글자 확인 → 장부를 엶 → 대기함이 이미 있는 보통 파일인지(파일 · 중간 폴더가 링크거나 밖이면 멈춤) → 같은 키의 줄이 없으면
             덧붙이고 다시 읽음. 있으면 날짜와 시각을 뺀 글을 견줘 다르면 멈춤 → 장부에 그 키가 없으면 남김.
             장부에서 실패했으면 같은 글과 같은 키로 다시 부른다. 장부에만 채운다
             덧붙이다 말면 쓰기 전으로 되돌린다. 되돌리지 못하면 「줄이 잘려 남았다」를 낸다. 그 줄을 손으로 고친 뒤 다시 부른다
    --track  장부의 판정 줄에 「트랙」 칸으로 남는다. 대기함의 줄에는 들어가지 않는다

쓰는 명령은 지휘 자리에서만 돈다.
종료 코드: 0 됨 · 1 남은 것이 있거나 못 씀 · 2 잘못 부름. 이유는 stderr 한 줄.
    find는 없는 번호 · 없는 장부면 2, 낱말이 0개면 0이다.
"""
import argparse
import errno
import fcntl
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import conductor  # noqa: E402
import inbox_read  # noqa: E402
import merge_checks  # noqa: E402
import tracks_status  # noqa: E402

KINDS = ("부탁", "트랙", "막힘", "판정", "약속")
TITLED = ("부탁", "약속")  # 제목을 붙일 수 있는 종류
TRACK_RE = re.compile(r"[a-z0-9][a-z0-9-]*")
REPO_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+")
REPO_LINK_RE = re.compile(rf"(?:{REPO_RE.pattern}(?:#\d+)?|(?i:(?:https?://)?(?:www\.)?github\.com)/{REPO_RE.pattern}(?:[/?#].*)?)")


class Stop(Exception):
    """이유 한 줄과 종료 코드."""

    def __init__(self, why, code=2):
        super().__init__(why)
        self.code = code


# ---- 읽기

def parse_time(text) -> datetime:
    """ISO 시각 → 시간대 있는 datetime. 못 읽으면 ValueError."""
    if not isinstance(text, str):
        raise ValueError("시각이 글자가 아님")
    if text.endswith("Z"):  # python 3.9는 Z를 못 읽는다
        text = text[:-1] + "+00:00"
    t = datetime.fromisoformat(text)
    try:
        return t if t.tzinfo else t.astimezone()
    except OverflowError as e:
        raise ValueError(str(e))


def _is_number(n) -> bool:
    return isinstance(n, int) and not isinstance(n, bool) and n >= 1


def is_date(text) -> bool:
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text, re.ASCII):
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def _is_text(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


_CELLS = {"트랙": lambda v: isinstance(v, str) and bool(TRACK_RE.fullmatch(v)), "글": _is_text, "제목": _is_text,
          "제목 붙는 줄": _is_number, "할 일 노트": _is_text,
          "링크": lambda v: isinstance(v, list) and all(_is_text(x) for x in v), "날짜": is_date, "닫는 줄": _is_number,
          "할 일 처리": _is_text, "옛 상태": _is_text, "실수": _is_text, "올림 키": _is_text,
          "바꾸는 줄": _is_number, "옮긴 줄": _is_number}


def _parse_row(raw: bytes):
    """장부 한 줄 → dict. 깨진 줄이면 None."""
    try:
        row = json.loads(raw.decode("utf-8"))
        if not isinstance(row, dict) or not _is_number(row.get("번호")) or row.get("종류") not in KINDS:
            return None
        parse_time(row.get("시각"))
        json.dumps(row, ensure_ascii=False).encode("utf-8")  # 짝 없는 서로게이트는 나중에 출력에서 터진다
    except (ValueError, TypeError, RecursionError):
        return None
    if any(k in row and not ok(row[k]) for k, ok in _CELLS.items()):
        return None
    if "바꾸는 줄" in row and (row["종류"] != "판정" or "닫는 줄" in row):
        return None
    if "옮긴 줄" in row and (row["종류"] not in TITLED or "닫는 줄" not in row):
        return None
    if "제목 붙는 줄" in row:
        return row if "제목" in row and "닫는 줄" not in row and row["종류"] in TITLED else None
    if "닫는 줄" not in row and ("글" not in row or (row["종류"] == "트랙" and "트랙" not in row)):
        return None
    return row


def _read_bytes(path) -> bytes:
    try:
        return Path(path).read_bytes()
    except FileNotFoundError:
        return b""


def _parse(data: bytes):
    lines = data.split(b"\n")
    if not lines[-1]:
        lines.pop()
    rows, bad = [], []
    for i, raw in enumerate(lines, 1):
        row = _parse_row(raw)
        if row is None:
            bad.append((i, raw.decode("utf-8", "replace")))
        else:
            rows.append(row)
    return rows, bad


def read_ledger(path):
    """(rows, bad). bad는 (행 번호, 원문) 목록. 파일이 없으면 둘 다 빈 목록이고, 있는데 못 읽으면 OSError."""
    return _parse(_read_bytes(path))


def _closed_numbers(rows) -> set:
    return {r["닫는 줄"] for r in rows if "닫는 줄" in r}


def open_rows(rows) -> list:
    """아직 안 닫은 줄. 닫는 줄 · 제목 줄 자신과 판정은 뺀다."""
    closed = _closed_numbers(rows)
    return [r for r in rows if "닫는 줄" not in r and "제목 붙는 줄" not in r and r["종류"] != "판정" and r["번호"] not in closed]


def title_of(row, rows):
    """줄의 제목. 그 줄에 붙은 마지막 제목 줄이 줄 자신의 「제목」 칸보다 앞선다. 없으면 None."""
    given = [r["제목"] for r in rows if r.get("제목 붙는 줄") == row["번호"]]
    return given[-1] if given else row.get("제목")


def trail(number, links) -> list:
    """links(옛 번호 → 다음 번호)를 따라 number 뒤로 거친 번호들. 한 번 지난 번호에서 멈춘다."""
    out, at = [], links.get(number)
    while at is not None and at != number and at not in out:
        out.append(at)
        at = links.get(at)
    return out


def replaced(rows) -> dict:
    """바뀐 판정의 번호 → 그것을 바꾼 판정의 번호."""
    return {r["바꾸는 줄"]: r["번호"] for r in rows if "바꾸는 줄" in r}


def moved(rows) -> dict:
    """옮긴 부탁 · 약속의 번호 → 바로 받은 줄의 번호."""
    closing = {r["닫는 줄"]: r for r in rows if "닫는 줄" in r}
    return {n: r["옮긴 줄"] for n, r in closing.items() if "옮긴 줄" in r}


def carried(rows) -> dict:
    """받은 줄의 번호 → 딸린 줄의 번호들(번호순). 다른 줄을 거쳐 온 것도 든다."""
    links, out = moved(rows), {}
    for n in sorted(links):
        for at in trail(n, links):
            out.setdefault(at, []).append(n)
    return out


# ---- 쓰기

class Ledger:
    """`with Ledger(path) as led:` 안에서 잠금을 쥔다. 확인과 쓰기를 같은 잠금 안에서 한다."""

    def __init__(self, path):
        self.path = Path(path)

    def __enter__(self):
        self._lock = os.open(str(self.path.parent), os.O_RDONLY)
        try:
            fcntl.flock(self._lock, fcntl.LOCK_EX)
            self.rows, self.bad = read_ledger(self.path)
        except BaseException:
            os.close(self._lock)
            raise
        return self

    def __exit__(self, *exc):
        os.close(self._lock)

    def append(self, row: dict) -> dict:
        """번호를 정해 한 번의 write로 덧붙인다. 적은 줄을 돌려준다. 못 쓰면 OSError."""
        data = _read_bytes(self.path)
        rows, bad = _parse(data)
        number = max([len(rows) + len(bad)] + [r["번호"] for r in rows]) + 1
        row = {"번호": number, **{k: v for k, v in row.items() if v not in (None, "", [])}}
        out = (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        if data and not data.endswith(b"\n"):
            out = b"\n" + out
        fd = os.open(str(self.path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            if os.write(fd, out) != len(out):
                raise OSError("한 줄을 다 쓰지 못함")
        finally:
            os.close(fd)
        self.rows, self.bad = rows + [row], bad
        return row


# ---- 인자 확인

def ledger_path() -> Path:
    """쓰는 명령의 장부 자리. 지휘 자리가 아니면 멈춘다."""
    if not conductor.is_seat(os.getcwd()):
        raise Stop("지휘 자리가 아니라 장부에 쓰지 않음")
    return conductor.seat() / "ledger.jsonl"


def now() -> datetime:
    return datetime.now().astimezone()


def stamp(t: datetime) -> str:
    return t.isoformat(timespec="seconds")


def one_line(text: str, what: str) -> str:
    text = text.strip(" \t")
    if not text.strip():
        raise Stop(f"{what}이 비었음")
    if text.splitlines() != [text]:
        raise Stop(f"{what}에 줄바꿈이 있음")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise Stop(f"{what}에 읽을 수 없는 글자가 있음")
    return text


def vault():
    """세컨드브레인 폴더의 실제 경로. 설정에 없으면 None."""
    brain = (conductor.load() or {}).get("secondBrain")
    p = brain.get("path") if isinstance(brain, dict) else None
    return Path(os.path.expanduser(p)).resolve() if isinstance(p, str) and p.strip() else None


def find_note(rel) -> tuple:
    """장부의 할 일 노트 칸 → (실제 파일, 찾은 자리의 세컨드브레인 기준 경로(`.md` 없이)).
    적힌 자리에 없으면 같은 폴더의 DONE_DIR 하위 폴더에서 같은 이름을 찾는다. 세컨드브레인 밖이거나 없으면 멈춘다."""
    root = vault()
    if root is None:
        raise Stop("지휘 설정에 secondBrain.path가 없어 할 일 노트를 확인할 수 없음")
    rel = PurePosixPath(rel)
    if rel.is_absolute() or ".." in rel.parts or not rel.name:
        raise Stop("할 일 노트는 세컨드브레인 기준 상대 경로여야 함")
    for at in (rel, rel.parent / DONE_DIR / rel.name):
        real = Path(f"{root / at}.md").resolve()
        if root not in real.parents:
            raise Stop("할 일 노트가 세컨드브레인 밖을 가리킴")
        if real.is_file():
            return real, str(at)
    raise Stop(f"할 일 노트가 없음: {rel}.md")


def note_file(rel) -> Path:
    """장부의 할 일 노트 칸 → 실제 파일(find_note 의 첫 값)."""
    return find_note(rel)[0]


def same_note(a, b) -> bool:
    """두 할 일 노트 칸이 같은 파일인가. done 하위로 옮겨져 글자가 달라도 같은 파일이면 같다. 못 찾으면 글자로 견준다."""
    if a is None or b is None:
        return False
    try:
        return find_note(a)[0] == find_note(b)[0]
    except Stop:
        return a == b


def todo_path(text: str) -> str:
    """--todo 값 → 장부에 적을 상대 경로(`.md` 없이)."""
    text = one_line(text, "할 일 노트 경로")
    rel = PurePosixPath(text[:-3] if text.endswith(".md") else text)
    note_file(rel)
    return str(rel)


def at_time(text) -> datetime:
    if text is None:
        return now()
    try:
        t = parse_time(text)
    except ValueError:
        raise Stop(f"시각을 읽을 수 없음: {text!r}")
    if t > now():
        raise Stop(f"시각이 미래임: {text}")
    return t


def due_date(text):
    if text is None:
        return None
    if not is_date(text):
        raise Stop(f"날짜는 YYYY-MM-DD여야 함: {text!r}")
    return text


# ---- 주인에게서 읽기

GH_TIMEOUT_S = 5
OWNERS_TIMEOUT_S = 8  # 시작 훅이 10초를 준다
NOTE_TIMEOUT_S = 1  # 상태 글 뒤에 붙는 대기 줄 수. 위 8초와 더해도 10초 안이다
HAND_TIMEOUT_S = 60  # 손으로 볼 것: 레포를 새로 받는 시간까지
PR_LIMIT = 100
STATUSES = ("🧊 cold", "🔥 fire", "💤 pause", "✅ done")


def reason(e: Exception) -> str:
    """못 읽은 이유 한 줄. 시작 훅이 그대로 싣으므로 절대 경로가 든 예외 글은 쓰지 않는다."""
    if isinstance(e, Stop):
        return str(e)
    return (e.strerror if isinstance(e, OSError) else None) or type(e).__name__


def gather(jobs: dict, limit: float = OWNERS_TIMEOUT_S) -> dict:
    """{이름: 함수} → {이름: (값, None) 또는 (None, 못 읽은 이유)}. 모두 동시에 돌고, 늦은 것은 기다리지 않고 못 읽음으로 둔다."""
    done = {}

    def work(key, fn):
        try:
            done[key] = (fn(), None)
        except Exception as e:  # noqa: BLE001 — 주인 하나의 실패가 다른 칸을 막지 않게
            done[key] = (None, reason(e))

    threads = [threading.Thread(target=work, args=j, daemon=True) for j in jobs.items()]
    end = time.monotonic() + limit
    for t in threads:
        t.start()
    for t in threads:
        t.join(max(0, end - time.monotonic()))
    return {k: done.get(k, (None, "시간 초과")) for k in jobs}


def read_inbox() -> dict:
    """지휘 자리와 대상 레포의 Inbox → {"projects": inbox_load의 프로젝트 목록, "failed": 못 읽은 폴더 수}."""
    got = inbox_read.inbox_load(inbox_read._inbox_dir(), {})
    if not got["ok"]:
        raise Stop("Inbox를 못 읽음")
    mine = {os.path.realpath(str(p)) for p in conductor.repos() + [conductor.seat()]}
    roots = {p["dir"]: (p["project"] or {}).get("root") for p in got["projects"]}
    projects = [p for p in got["projects"]
                if isinstance(roots[p["dir"]], str) and os.path.realpath(roots[p["dir"]]) in mine]
    names = {p["dir"] for p in projects}
    # 다른 레포의 폴더라고 확인된 것만 뺀다. 누구 것인지 모르면 못 읽은 폴더로 센다
    failed = [n for n in got["failed"] if n in names or not isinstance(roots.get(n), str) or not roots[n]]
    return {"projects": projects, "failed": len(failed)}


def gh() -> str:
    return os.environ.get("CLAUDE_CONDUCTOR_GH") or "gh"


def read_prs(repo: str) -> list:
    """레포의 최근 PR 목록. 실패하면 Stop."""
    try:
        out = merge_checks.run([gh(), "pr", "list", "-R", repo, "--state", "all", "--limit", PR_LIMIT,
                                "--json", "number,state,headRefName,createdAt,mergedAt,url"], GH_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        raise Stop("gh 시간 초과")
    if out is None:
        raise Stop("gh 실패")
    prs = json.loads(out)
    for x in prs:
        x["_created"] = parse_time(x["createdAt"])
        x["_name"] = x["headRefName"].split("/")[-1]
        x["number"], x["state"] = int(x["number"]), str(x["state"])
    return prs


def read_session_names() -> list:
    """`claude agents --json`에 나온 세션의 이름들. 프로세스가 끝난 배경 세션도 일하는 중이거나 막혔으면 나온다. 이름만 꺼내고 폴더 · 세션 번호는 버린다. 실패하면 Stop."""
    try:
        out = merge_checks.run([os.environ.get("CLAUDE_CONDUCTOR_CLAUDE") or "claude", "agents", "--json"], GH_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        raise Stop("세션 목록 시간 초과")
    if out is None:
        raise Stop("세션 목록 명령 실패")
    found = json.loads(out)
    if not isinstance(found, list) or not all(isinstance(x, dict) for x in found):
        raise Stop("세션 목록의 꼴이 다름")
    return [x["name"] for x in found if isinstance(x.get("name"), str)]


def unlisted_sessions(names, rows, repos) -> list:
    """트랙 세션의 이름인데 장부에 그 트랙이 없는 것. 열린 트랙과 ENDED_DAYS일 안에 닫힌 트랙은 있는 것으로 본다."""
    known = {r["트랙"] for r in open_rows(rows) if r["종류"] == "트랙"}
    known |= {x["트랙"] for x in ended_tracks(rows, now() - timedelta(days=ENDED_DAYS))}
    areas = [(Path(r).name, tracks_status.tracks_of(Path(r))) for r in repos]
    out = []
    for name in names:
        # 레포 이름의 앞부분이 겹치면(app · app-web) 어느 쪽인지 모른다. 하나라도 맞으면 알리지 않는다
        rests = [(name[len(repo) + 1:], own) for repo, own in areas if name.startswith(repo + "-")]
        tracks = [(rest, re.sub(r"-(verify|impl\d*)$", "", rest), own) for rest, own in rests]
        if tracks and not any(rest in known or track in known or track in own or "-" not in track
                              or track.startswith(NOT_TRACKS) for rest, track, own in tracks):
            out.append(name)
    return sorted(set(out))


def track_prs(row: dict, rows, owners: dict):
    """(트랙 줄 row의 PR 목록, 못 읽은 이유 또는 None). 브랜치 마지막 낱말이 트랙 이름으로 시작하고, 트랙을 연 뒤에 만든 것.
    이름이 겹치면(abc · abc-def) PR을 만들 때 열려 있던 트랙 가운데 가장 길게 맞는 쪽의 것이다."""
    repos, since = row.get("링크", []), parse_time(row["시각"])
    if not repos:
        return [], "레포를 안 적음"
    ends = {r["닫는 줄"]: parse_time(r["시각"]) for r in rows if "닫는 줄" in r}
    spans = [(r["트랙"], parse_time(r["시각"]), ends.get(r["번호"]))
             for r in rows if r["종류"] == "트랙" and "닫는 줄" not in r]

    def belongs(x) -> bool:
        names = [n for n, start, end in spans if start <= x["_created"] and (end is None or x["_created"] < end)
                 and (x["_name"] == n or x["_name"].startswith(n + "-"))]
        return x["_created"] >= since and bool(names) and max(names, key=len) == row["트랙"]

    found, why = [], None
    for repo in repos:
        prs, bad = owners[("gh", repo)]
        if bad:
            why = bad
            continue
        if len(prs) >= PR_LIMIT and min(x["_created"] for x in prs) >= since:
            why = f"PR이 {PR_LIMIT}개를 넘어 다 못 봄"
        found += [{"레포": repo, "번호": x["number"], "상태": x["state"], "브랜치": x["headRefName"], "주소": x.get("url"),
                   "머지": x.get("mergedAt")} for x in prs if belongs(x)]
    return sorted(found, key=lambda x: (x["레포"], x["번호"])), why


def note_head(text: str):
    """할 일 노트 글 → (줄 목록, 머리 안 줄 번호 범위). 줄바꿈 꼴은 줄에 남는다. 머리가 없으면 Stop."""
    lines = text.split("\n")
    if lines[0].lstrip("\ufeff").rstrip() != "---":
        raise Stop("노트에 머리가 없음")
    end = next((i for i, x in enumerate(lines[1:], 1) if x.rstrip() == "---"), None)
    if end is None:
        raise Stop("노트에 머리가 없음")
    return lines, range(1, end)


STATUS_RE = re.compile(r"""(status:\s*["']?)(.*?)(["']?\s*)""")


def note_status(text: str) -> str:
    """할 일 노트 글 → 머리의 status. 줄이 하나가 아니거나 네 값 밖이면 Stop."""
    lines, head = note_head(text)
    found = [STATUS_RE.fullmatch(lines[i]) for i in head if lines[i].startswith("status:")]
    if len(found) != 1 or found[0] is None or found[0].group(2) not in STATUSES:
        raise Stop("노트의 status를 못 읽음")
    return found[0].group(2)


MISS_COLUMNS = ("ID", "원인", "장치 날짜", "장치 종류", "놓인 자리", "고칠 것")
MISS_GROUPS = ("또 난 실수", "글로만 막은 실수", "아직 안 막은 실수")
BLOCKED = "막은 실수"
BY_CODE, BY_TEXT = "코드 · 검사", "글 · 절차"
RECENT_DAYS = 7  # 오늘을 넣은 날 수


def _section(lines, name: str) -> list:
    """「## <이름>」 절의 (행 번호, 줄). 이름이 똑같은 절이 없으면 이름으로 시작하는 절을 본다."""
    found, title = {}, None
    for n, line in enumerate(lines, 1):
        if line.startswith(("# ", "## ")):
            title = line.lstrip("#").strip() if line.startswith("## ") else None
            if title is not None:
                found.setdefault(title, [])
        elif title is not None:
            found[title].append((n, line))
    if name in found:
        return found[name]
    return next((v for k, v in found.items() if k.startswith(name)), None)


def _row_cells(line: str) -> list:
    line = re.sub(r"(?<!\\)\|$", "", line.strip())
    cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line[1:] if line.startswith("|") else line)]
    return [re.sub(r"^\*\*([^*]+)\*\*$", r"\1", c).strip() for c in cells]


def _is_rule(cells) -> bool:
    """머리 아래 가로줄인가."""
    return all(re.fullmatch(r":?-+:?", c) for c in cells)


def _miss_rows(section) -> list:
    """「원장」 절 → [(행 번호, 칸들, 그 표의 머리 칸들)]. 첫 표가 원장이다. 빈 줄로 끊긴 줄과 여섯 열을 다 가진 다른 표도 이어 읽는다."""
    blocks, last = [], None
    for n, line in section:
        if line.lstrip().startswith("|") or (last == n - 1 and "|" in line):
            if last != n - 1:
                blocks.append([])
            blocks[-1].append((n, _row_cells(line)))
            last = n
    if not blocks:
        raise Stop("misses.md의 원장 표를 못 찾음")
    head, rows = [], []
    for i, block in enumerate(blocks):
        if i == 0 or (len(block) > 1 and _is_rule(block[1][1])):  # 머리가 있는 표
            if all(c in block[0][1] for c in MISS_COLUMNS):
                head, block = block[0][1], block[1:]
            elif i == 0:
                raise Stop("원장이 옛 꼴")
            else:
                continue
        rows += [(n, cells, head) for n, cells in block if not _is_rule(cells)]
    return rows


def _miss_group(x: dict, days) -> str:
    """원인 하나의 묶음. 장치를 만든 날의 기록은 그 장치를 부른 기록이라 「또 난 실수」로 세지 않는다."""
    if not (x["장치 날짜"] and x["장치 종류"] and x["놓인 자리"]):
        return "아직 안 막은 실수"
    if any(day > x["장치 날짜"] for day in days):
        return "또 난 실수"
    return "글로만 막은 실수" if x["장치 종류"] == BY_TEXT else BLOCKED


def read_misses(path, today: str) -> dict:
    """실수 원장 → {"원인": 막은 실수까지 모두, "최근 7일", "못 읽은 줄", "깨진 ID": {ID: 행 번호}}. 실수의 상태는 여기서만 계산한다.

    줄 하나가 틀리면 그 줄만 「못 읽은 줄」이다. 파일 · 표 · 「기록」 절이 없거나 옛 꼴이면 Stop.
    """
    try:
        lines = Path(path).read_text(encoding="utf-8").split("\n")
    except FileNotFoundError:
        raise Stop("misses.md가 없음")
    rows = _miss_rows(_section(lines, "원장") or [])
    logs = _section(lines, "기록")
    if logs is None:  # 없는 채로 세면 모든 횟수가 0이고 「또 난 실수」가 숨는다
        raise Stop("misses.md의 「기록」 절을 못 찾음")

    causes, broken, unread = {}, {}, []
    for n, cells, head in rows:
        fits = len(cells) == len(head)
        x = {c: cells[head.index(c)] for c in MISS_COLUMNS} if fits else {"ID": cells[0]}
        if not fits:
            why = f"칸이 {len(cells)}개 (머리는 {len(head)}개)"
        elif not x["ID"]:
            why = "ID가 비었음"
        elif x["ID"] in causes or x["ID"] in broken:
            why = "같은 ID가 앞에 있음"
        elif not x["원인"]:
            why = "원인이 비었음"
        elif x["장치 날짜"] and not is_date(x["장치 날짜"]):
            why = "장치 날짜가 YYYY-MM-DD가 아님"
        elif x["장치 날짜"] > today:  # 그대로 세면 그날까지 또 난 실수가 막은 실수로 숨는다
            why = "장치 날짜가 미래임"
        elif x["장치 종류"] not in ("", BY_CODE, BY_TEXT):
            why = f"장치 종류가 「{BY_CODE}」도 「{BY_TEXT}」도 아님"
        else:
            causes[x["ID"]] = x
            continue
        unread.append({"행": n, "이유": why})
        if x["ID"] and x["ID"] not in causes:
            broken.setdefault(x["ID"], n)

    since = (date.fromisoformat(today) - timedelta(days=RECENT_DAYS - 1)).isoformat()
    days, latest, recent = {k: [] for k in causes}, {}, 0
    for n, line in logs:
        marked = line.startswith("- ")
        if not marked and not re.match(r"[-*]\s*\d{4}-\d{2}-\d{2}", line):
            continue
        cells = [c.strip() for c in line[1:].split("·", 2)]
        key = cells[1] if len(cells) > 1 else ""
        if not marked:
            why = "줄이 「- 」로 시작하지 않음"
        elif len(cells) < 3 or not all(cells):
            why = "「날짜 · ID · 글」 꼴이 아님"
        elif not is_date(cells[0]):
            why = "날짜가 YYYY-MM-DD가 아님"
        elif cells[0] > today:
            why = "날짜가 미래임"
        elif key not in causes and key not in broken:
            why = "원장에 없는 ID"
        else:
            recent += since <= cells[0]
            if key in causes:
                days[key].append(cells[0])
                if cells[0] == max(days[key]):
                    latest[key] = cells[2]
            continue
        if key not in broken:  # 원인 줄이 깨졌으면 그 줄 하나만 센다
            unread.append({"행": n, "이유": why})

    found = [{"ID": k, "원인": x["원인"], "고칠 것": x["고칠 것"], "묶음": _miss_group(x, days[k]),
              "장치 날짜": x["장치 날짜"], "놓인 자리": x["놓인 자리"],
              "횟수": len(days[k]), "마지막": max(days[k], default=None), "최근 기록": latest.get(k)}
             for k, x in causes.items()]
    ended = sum(x["묶음"] == BLOCKED and since <= causes[x["ID"]]["장치 날짜"] for x in found)
    return {"원인": found, "최근 7일": {"새로 난 실수": recent, "막아 끝낸 실수": ended},
            "못 읽은 줄": sorted(unread, key=lambda x: x["행"]), "깨진 ID": broken}


# ---- 세컨드브레인에 쓰기 (status 한 줄 · log 한 줄)

LOG = "3_Action/log.md"
DONE_DIR = "done"  # 끝난 할 일 노트를 옮기는 하위 폴더. 적힌 자리에 노트가 없으면 같은 폴더의 이 하위 폴더만 더 찾는다
LOG_LINE_RE = re.compile(r"- \d{4}-\d{2}-\d{2} · (\d{2}:\d{2} · )?\[\[[^\]|]*/[^\]|]+(\|[^\]]+)?\]\] · .+\([^()]+\)\s*")
LINK_RE = re.compile(r"\[\[([^\[\]|]+)\|([^\[\]|]+)\]\]")


def log_file() -> Path:
    root = vault()
    if root is None:
        raise Stop("지휘 설정에 secondBrain.path가 없음")
    p = root / LOG
    if p.is_symlink() or not p.is_file() or root not in p.resolve().parents:
        raise Stop(f"{LOG}가 없거나 보통 파일이 아님")
    return p


LOG_TIME_RE = re.compile(r"- (\d{4}-\d{2}-\d{2}) · (?:(\d{2}:\d{2}) · )?")


def _minute(t: datetime):
    t = t.astimezone()
    return t.strftime("%Y-%m-%d"), t.strftime("%H:%M")


def log_state(text: str, row: dict, end: dict) -> str:
    """닫힌 트랙의 끝 줄이 log 글에 → "있음" · "없음" · "옮겨짐"(log가 닫은 뒤부터만 남아 알 수 없음).
    트랙을 연 분(分)보다 앞선 줄은 같은 이름의 옛 트랙 것이다. 할 일 노트 링크는 이름이 바뀔 수 있어 보지 않는다."""
    name = re.compile(rf"(?<!\w)트랙 {re.escape(row['트랙'])} 끝(?!\w)")
    numbers = [x.rsplit("#", 1)[1] for x in end.get("링크", []) if re.search(r"#\d+$", x)]
    pr = re.compile(rf"#(?:{'|'.join(numbers)})(?!\d)") if numbers else None
    since, first = _minute(parse_time(row["시각"])), None
    for line in text.splitlines():
        m = LOG_TIME_RE.match(line)
        if not m:
            continue
        if (m.group(1), m.group(2) or "99:99") >= since and name.search(line) and (pr is None or pr.search(line)):
            return "있음"
        at = (m.group(1), m.group(2) or "00:00")
        first = at if first is None else min(first, at)
    return "옮겨짐" if first is None or _minute(parse_time(end["시각"])) < first else "없음"


def read_log() -> str:
    return log_file().read_text(encoding="utf-8", errors="replace")


def closed_tracks(rows) -> list:
    """세컨드브레인에 적을 것이 있는 닫힌 트랙 → (여는 줄, 닫는 줄) 목록."""
    closing = {r["닫는 줄"]: r for r in rows if r["종류"] == "트랙" and "닫는 줄" in r}
    return [(r, closing[r["번호"]]) for r in rows if r["종류"] == "트랙" and "닫는 줄" not in r and r["번호"] in closing
            and "할 일 노트" in closing[r["번호"]] and closing[r["번호"]].get("할 일 처리") in ("done", "keep")]


def ended_tracks(rows, since: datetime) -> list:
    """since 뒤에 닫힌 트랙(그만둔 것도) → 이름 · 글 · 연 시각 · 닫은 시각. 장부에 적힌 차례다."""
    closing = {r["닫는 줄"]: r["시각"] for r in rows if r["종류"] == "트랙" and "닫는 줄" in r}
    return [{**{k: r[k] for k in ("번호", "트랙", "글", "시각")}, "닫은 시각": closing[r["번호"]]} for r in rows
            if r["종류"] == "트랙" and "닫는 줄" not in r and r["번호"] in closing
            and parse_time(closing[r["번호"]]) >= since]


def last_ended(rows, track: str):
    """그 이름으로 가장 늦게 닫힌 트랙(그만둔 것도). ended_tracks의 한 항목이고, 없으면 None."""
    mine = [x for x in ended_tracks(rows, LONG_AGO) if x["트랙"] == track]
    return max(mine, key=lambda x: parse_time(x["닫은 시각"]), default=None)


def used_name(x: dict) -> str:
    """끝난 트랙의 이름을 다시 쓰려 할 때 멈추는 까닭."""
    return (f"트랙 이름 {x['트랙']}은 이미 썼음: #{x['번호']}, {parse_time(x['닫은 시각']).astimezone().date()}에 닫힘. "
            "같은 이름을 다시 쓰면 끝난 일이 도는 것으로 보인다. 새 이름을 쓴다")


def running_tracks(rows) -> tuple:
    """열린 트랙의 줄 → (도는 것, 멈춘 것). 멈춘 것은 제목이 HELD로 시작하는 부탁이 열린 트랙이다."""
    opened = open_rows(rows)
    held = {r.get("트랙") for r in opened if r["종류"] == "부탁" and (title_of(r, rows) or "").startswith(HELD)}
    tracks = [r for r in opened if r["종류"] == "트랙"]
    return [r for r in tracks if r["트랙"] not in held], [r for r in tracks if r["트랙"] in held]


def track_limit() -> tuple:
    """지휘 설정의 maxTracks → (값, 못 쓰는 까닭). 칸이 없으면 둘 다 None이다."""
    cfg = conductor.load() or {}
    if "maxTracks" not in cfg:
        return None, None
    limit = cfg["maxTracks"]
    if type(limit) is not int or limit < 1:  # isinstance는 True도 정수로 센다
        return None, "설정의 maxTracks가 1 이상의 정수가 아님"
    return limit, None


def open_gate(name: str) -> dict:
    """새 트랙의 세션을 열어도 되나 → {"이름": 막는 까닭, "상한": 막는 까닭, "알림": [글]}. 안 막으면 None이다. 쓰지 않는다.

    name은 여는 도구가 받는 <레포>-<트랙>이다. 장부에는 <트랙>만 있어, 그 트랙의 레포 링크와 대상 레포 폴더의 이름을 앞에 붙여 글자까지 같은지 본다.
    이미 도는 트랙과, 트랙이 아닌 세션(NOT_TRACKS로 시작하는 이름)은 막지 않는다. 지휘 자리나 장부가 없으면 볼 것이 없다. 못 읽으면 막지 않고 알린다."""
    got = {"이름": None, "상한": None, "알림": []}
    seat = conductor.seat()
    folders = {Path(p).name for p in conductor.repos()}
    if any(name.startswith(tuple(f"{repo}-{x}" for x in NOT_TRACKS)) for repo in folders):
        return got
    if seat is None:
        if conductor.load() is None and os.path.lexists(conductor._path()):
            got["알림"].append("지휘 설정을 못 읽어 트랙 이름과 수를 보지 않았다")
        return got
    try:
        rows, bad = read_ledger(seat / "ledger.jsonl")
    except OSError as e:
        got["알림"].append(f"지휘 장부를 못 읽어 트랙 이름과 수를 보지 않았다: {reason(e)}")
        return got
    if bad:
        got["알림"].append(f"지휘 장부에 못 읽은 줄 {len(bad)}개가 있다. 읽은 줄로만 보았다")

    def same(row):
        repos = folders | {x.split("#")[0].split("/")[-1] for x in row.get("링크", [])}
        return any(f"{repo}-{row['트랙']}" == name for repo in repos)

    running, held = running_tracks(rows)
    if any(same(r) for r in running):
        return got
    if not any(same(r) for r in held):
        used = {r["트랙"] for r in rows if r["종류"] == "트랙" and "닫는 줄" not in r and same(r)}
        ended = [x for x in (last_ended(rows, t) for t in sorted(used)) if x]
        got["이름"] = used_name(ended[0]) if ended else None
    limit, why = track_limit()
    if why:
        got["알림"].append(f"{why}. 트랙 수를 보지 않았다")
    elif limit is not None and len(running) >= limit:
        got["상한"] = f"도는 트랙이 {len(running)}개다 (최대 {limit}개): " + " · ".join(r["트랙"] for r in running)
    return got


def ended_asks(rows, since: datetime) -> list:
    """since 뒤에 닫힌 부탁 · 약속 → 번호 · 종류 · 글 · 적은 시각 · 닫은 시각, 있으면 제목 · 닫는 글. 옮긴 것은 뺀다. 장부에 적힌 차례다."""
    closing = {r["닫는 줄"]: r for r in rows if r["종류"] in TITLED and "닫는 줄" in r}
    out = []
    for r in rows:
        end = closing.get(r["번호"])
        if r["종류"] not in TITLED or "닫는 줄" in r or "제목 붙는 줄" in r or end is None or "옮긴 줄" in end \
                or parse_time(end["시각"]) < since:
            continue
        title = title_of(r, rows)
        out.append({**{k: r[k] for k in ("번호", "종류", "글", "시각")}, "닫은 시각": end["시각"],
                    **({"제목": title} if title else {}), **({"닫는 글": end["글"]} if "글" in end else {})})
    return out


def moved_asks(rows, since: datetime) -> list:
    """다른 줄로 옮긴 부탁 · 약속 가운데 마지막 줄이 열려 있거나 since 뒤에 옮긴 것. 장부에 적힌 차례다."""
    links, opened = moved(rows), {r["번호"] for r in open_rows(rows)}
    at = {r["닫는 줄"]: r["시각"] for r in rows if "닫는 줄" in r}
    out = []
    for r in rows:
        if r["종류"] not in TITLED or "닫는 줄" in r or "제목 붙는 줄" in r or r["번호"] not in links:
            continue
        last = (trail(r["번호"], links) or [links[r["번호"]]])[-1]
        if last not in opened and parse_time(at[r["번호"]]) < since:
            continue
        title = title_of(r, rows)
        out.append({**{k: r[k] for k in ("번호", "종류", "글", "시각")}, "닫은 시각": at[r["번호"]],
                    "옮긴 줄": links[r["번호"]], "마지막 줄": last, **({"제목": title} if title else {})})
    return out


def vault_missing(pairs) -> list:
    """닫혔는데 log 줄이 없는 트랙. log 줄을 맨 끝에 쓰므로 그것이 있으면 다 쓴 것이다."""
    if not pairs:
        return []
    text = read_log()
    out = []
    for row, end in pairs:
        if log_state(text, row, end) != "없음":
            continue
        missing = ["log"]
        if end["할 일 처리"] == "done":
            try:
                if note_status(note_file(end["할 일 노트"]).read_text(encoding="utf-8")) != "✅ done":
                    missing.insert(0, "할 일 상태")
            except (Stop, OSError, ValueError):
                missing.insert(0, "할 일 상태 모름")
        out.append({"번호": row["번호"], "트랙": row["트랙"], "빠진 것": " · ".join(missing)})
    return out


def vault_plan(rel: str, task: str, day: str) -> dict:
    """쓰기 전에 노트와 log를 확인하고 쓸 값을 만든다. 쓸 수 없으면 Stop. 아무것도 쓰지 않는다."""
    log = log_file()
    note, rel = find_note(rel)
    if (vault() / f"{rel}.md").is_symlink():   # 찾은 자리의 파일을 본다
        raise Stop("할 일 노트가 링크라 쓰지 않음")
    if PurePosixPath(rel).parent.name == DONE_DIR and (vault() / PurePosixPath(rel).parent).is_symlink():
        raise Stop("할 일 노트의 폴더가 링크라 쓰지 않음")
    old = note.read_bytes()
    try:
        text = old.decode("utf-8")
    except UnicodeDecodeError:
        raise Stop("할 일 노트를 글자로 읽을 수 없음")
    status = note_status(text)
    lines, head = note_head(text)
    at = next((i for i in head if lines[i].startswith("project:")), None)
    hub = None
    if at is not None:  # 값이 같은 줄에 있거나, 다음 들여 쓴 줄 · 목록 줄에 있다
        cell = [lines[at]]
        for i in range(at + 1, head.stop):
            if not re.match(r"[\s-]", lines[i]):
                break
            cell.append(lines[i])
        hub = LINK_RE.search("\n".join(cell))
    if hub is None:
        raise Stop("노트의 project 칸에 [[경로|이름]] 링크가 없음")
    new = None
    if task == "done" and status != "✅ done":
        for i in head:
            if lines[i].startswith("status:"):
                m = STATUS_RE.fullmatch(lines[i])
                lines[i] = f"{m.group(1)}✅ done{m.group(3)}"
            elif lines[i].startswith("updated:"):
                m = re.fullmatch(r"""(updated:\s*?)([ \t]*["']?)([^"']*?)(["']?\s*)""", lines[i])
                if m is None:
                    raise Stop("노트의 updated를 못 읽음")
                lines[i] = f"{m.group(1)}{m.group(2) or ' '}{day}{m.group(4)}"
        new = "\n".join(lines).encode("utf-8")
    for p, what in [(log, LOG)] + ([(note, "할 일 노트"), (note.parent, "할 일 노트의 폴더")] if new else []):
        if not os.access(str(p), os.W_OK):
            raise Stop(f"{what}에 쓸 권한이 없음")
    return {"note": note, "rel": rel, "old": old, "new": new, "log": log, "status": status,
            "hub": f"[[{hub.group(1)}|{hub.group(2)}]]"}


def log_line(plan: dict, rel: str, track: str, end: dict, t: datetime) -> str:
    """log 한 줄. 세컨드브레인 점검이 읽는 꼴에 안 맞으면 Stop."""
    refs, last = [], None
    for link in end.get("링크", []):
        repo, number = link.rsplit("#", 1)
        refs.append(f"#{number}" if repo == last else link)
        last = repo
    old = end["옛 상태"]
    change = f"{old.split()[0]}→✅ " if end["할 일 처리"] == "done" and old != "✅ done" else ""
    line = (f"- {t:%Y-%m-%d} · {t:%H:%M} · [[{rel}|{PurePosixPath(rel).name}]] · {change}트랙 {track} 끝"
            + (f"({' · '.join(refs)})" if refs else "") + f" · 성과: {end['글']} ({plan['hub']}) (지휘)")
    if not LOG_LINE_RE.fullmatch(line):
        raise Stop("log 줄이 세컨드브레인 점검의 꼴에 안 맞음 (할 일 노트 경로를 본다)")
    return line


def write_status(plan: dict) -> None:
    """status만 바꾼 새 파일로 갈아 끼운다. 그 사이 노트가 바뀌었으면 쓰지 않는다."""
    note = plan["note"]
    fd, tmp = tempfile.mkstemp(prefix=".", suffix=".tmp", dir=str(note.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(plan["new"])
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, stat.S_IMODE(note.stat().st_mode))
        if note.read_bytes() != plan["old"]:
            raise Stop("그 사이 할 일 노트가 바뀜")
        os.replace(tmp, str(note))
    except BaseException:
        os.unlink(tmp)
        raise


def _undo_append(path: Path, size: int, out: bytes) -> bool:
    """쓰다 만 글을 지워 쓰기 전 크기로 되돌린다. size 뒤가 out의 앞머리일 때만 지운다(그 사이 붙은 남의 글을 지우지 않는다)."""
    try:
        with open(os.open(str(path), os.O_RDWR | os.O_NOFOLLOW), "r+b") as f:
            f.seek(size)
            rest = f.read()
            if not out.startswith(rest) or os.fstat(f.fileno()).st_size < size:  # 줄어든 파일을 늘리지 않는다
                return False
            f.truncate(size)
        return True
    except OSError:
        return False


def append_log(path: Path, line: str, name: str = "log") -> None:
    """파일 끝에 한 번에 덧붙이고 다시 읽어 확인한다. 쓰다 말면 되돌리고 OSError. 못 되돌렸으면 그 예외의 cut이 참이다."""
    data = path.read_bytes()
    out = (b"" if not data or data.endswith(b"\n") else b"\n") + line.encode("utf-8") + b"\n"
    fd = os.open(str(path), os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW)
    try:
        if os.write(fd, out) != len(out):
            e = OSError("한 줄을 다 쓰지 못함")
            e.cut = not _undo_append(path, len(data), out)
            raise e
    finally:
        os.close(fd)
    if line.encode("utf-8") not in path.read_bytes().split(b"\n"):
        raise Stop(f"{name}에 쓴 줄이 안 보임")


def write_vault(row: dict, end: dict) -> list:
    """닫힌 트랙을 세컨드브레인에 적는다. 바꾼 파일(세컨드브레인 기준 경로) 목록. 못 쓰면 Stop · OSError."""
    rel = end["할 일 노트"]
    has_log = log_state(read_log(), row, end) == "있음"
    t = now()
    plan = vault_plan(rel, end["할 일 처리"], t.date().isoformat())
    line = log_line(plan, plan["rel"], row["트랙"], end, t)   # 링크와 바꾼 파일은 찾은 자리로
    changed = []
    if plan["new"] is not None:
        write_status(plan)
        changed.append(f"{plan['rel']}.md")
    if not has_log:  # 지휘가 손으로 먼저 적어 둔 줄이 있으면 또 쓰지 않는다
        append_log(plan["log"], line)
        changed.append(LOG)
    return changed


# ---- 대기함 (올림 대기 줄)

QUEUE_MARK = " · 올림 대기 "
SOLO_CELL = " / 보낸 쪽: 혼자 도는 세션 / "  # 저장소 세션이 적은 줄에만 있다


def brain_cell(name: str):
    """지휘 설정 secondBrain의 칸 하나. 없으면 None."""
    brain = (conductor.load() or {}).get("secondBrain")
    return brain.get(name) if isinstance(brain, dict) else None


def brain_file(root: Path, rel) -> tuple:
    """세컨드브레인 기준 상대 경로 → (링크 없이 있는 보통 파일, None) 또는 (None, 까닭). 까닭: 값 · 링크 · 없음 · 못 읽음."""
    if not isinstance(rel, str) or PurePosixPath(rel).is_absolute() or ".." in PurePosixPath(rel).parts:
        return None, "값"
    at = root / rel
    try:
        if at.resolve() != at:
            return None, "링크"
        return (at, None) if stat.S_ISREG(at.stat().st_mode) else (None, "없음")
    except (FileNotFoundError, NotADirectoryError):
        return None, "없음"
    except RuntimeError:  # 링크 고리는 python 3.9에서 RuntimeError
        return None, "링크"
    except (OSError, ValueError) as e:
        return None, "링크" if getattr(e, "errno", None) == errno.ELOOP else "못 읽음"


def queue_file() -> Path:
    """대기함 파일. 세컨드브레인의 실제 경로 아래에 링크 없이 있는 보통 파일이 아니면 Stop(1)."""
    rel = brain_cell("queue")
    if rel in (None, ""):
        raise Stop("대기함 자리가 설정에 없다 (secondBrain.queue)", 1)
    try:
        root = vault()
    except (OSError, ValueError, RuntimeError):  # 링크 고리는 python 3.9에서 RuntimeError
        raise Stop("secondBrain.path를 실제 경로로 풀지 못함", 1)
    if root is None:
        raise Stop("지휘 설정에 secondBrain.path가 없음", 1)
    at, why = brain_file(root, rel)
    if why == "값":
        raise Stop("대기함 자리는 세컨드브레인 기준 상대 경로여야 함 (secondBrain.queue)", 1)
    if why:
        raise Stop("대기함이 없거나, 보통 파일이 아니거나, 링크를 지남", 1)
    return at


def queue_tail() -> str:
    tail = brain_cell("queueTail")
    if tail in (None, ""):
        return ""
    if not isinstance(tail, str) or tail.splitlines() != [tail] or re.search(r"[\ud800-\udfff]", tail):
        raise Stop("줄 끝 글자는 한 줄 글자여야 함 (secondBrain.queueTail)", 1)
    return tail


def queue_rows(text: str) -> list:
    """대기함의 글 → 「올림 대기」 줄마다 (날짜 또는 None, 키, 줄). 줄에서 처음 나오는 QUEUE_MARK 바로 뒤 낱말이 키다."""
    out = []
    for line in text.split("\n"):
        key = re.match(r"\S+", line.partition(QUEUE_MARK)[2]) if line.startswith("- ") else None
        if key:
            out.append((line[2:12] if is_date(line[2:12]) else None, key.group(), line))
    return out


def queue_note(rows):
    """state의 글에 붙일 한 줄. 명령을 거치지 않은 대기 줄의 수. 설정에 secondBrain이 없으면 None. 못 읽으면 예외. 읽기만 한다."""
    if (conductor.load() or {}).get("secondBrain") is None:
        return None
    if brain_cell("queue") in (None, ""):
        return "대기함 자리 없음: 세지 않음"
    since = brain_cell("queueSince")
    if since in (None, ""):
        return "대기함을 세기 시작할 날짜 없음: 세지 않음 (secondBrain.queueSince)"
    if not is_date(since):
        raise Stop("secondBrain.queueSince가 YYYY-MM-DD가 아님")
    found = queue_rows(queue_file().read_text(encoding="utf-8", errors="replace"))
    known = {r.get("올림 키") for r in rows}
    count = sum(day is not None and day >= since and key not in known and SOLO_CELL not in line for day, key, line in found)
    return f"명령을 거치지 않은 대기 줄: {count}"


# ---- 상태

def _cell(items=(), why=None) -> dict:
    return {"ok": why is None, "why": why, "items": list(items)}


def build_state(rows, bad, seat: Path, today: str) -> dict:
    """장부와 주인들 → 칸마다 {"ok", "why", "items"}. 상태를 가르는 규칙은 여기에만 둔다."""
    opened = open_rows(rows)
    tracks = [r for r in opened if r["종류"] == "트랙"]
    jobs = {"inbox": read_inbox, "misses": lambda: read_misses(seat / "misses.md", today)}
    for r in tracks:
        for repo in r.get("링크", []):
            jobs[("gh", repo)] = lambda repo=repo: read_prs(repo)
        if "할 일 노트" in r:
            jobs[("note", r["할 일 노트"])] = lambda rel=r["할 일 노트"]: note_status(
                note_file(rel).read_text(encoding="utf-8"))
    jobs["missing"] = lambda: vault_missing(closed_tracks(rows))
    repos = conductor.repos()
    if repos:  # 대상 레포가 없으면 견줄 이름이 없다
        jobs["sessions"] = lambda: unlisted_sessions(read_session_names(), rows, repos)
    owners = gather(jobs)

    loads = carried(rows)
    going, held = running_tracks(rows)
    limit, limit_why = track_limit()

    def plain(r):
        return {**{k: r[k] for k in ("번호", "트랙", "글", "날짜") if k in r},
                **({"딸린 줄": len(loads[r["번호"]])} if r["번호"] in loads else {})}

    def titled(r):
        title = title_of(r, rows)
        return {**plain(r), "시각": r["시각"], **({"제목": title} if title else {})}

    inbox, why = owners["inbox"]
    projects = inbox["projects"] if inbox else []
    asks = [{"스레드": t["id"], "이름": t["name"], "질문": len(t["open"])}
            for p in projects for t in p["threads"] if t["open"] and not t["archived"]]
    if inbox and inbox["failed"]:
        why = f"Inbox 폴더 {inbox['failed']}개를 못 읽음"
    running = []
    for r in tracks:
        prs, pr_why = track_prs(r, rows, owners)
        if "할 일 노트" in r:
            status, todo_why = owners[("note", r["할 일 노트"])]
            todo = _cell([{"노트": r["할 일 노트"], "상태": status}] if status else [], todo_why)
        else:
            todo = _cell()
        running.append({**plain(r), "PR": _cell(prs, pr_why), "할 일": todo})
    promises = [r for r in opened if r["종류"] == "약속"]
    dated = sorted((titled(r) for r in promises if "날짜" in r), key=lambda x: (x["날짜"], x["번호"]))
    misses, misses_why = owners["misses"]
    to_block = [x for x in misses["원인"] if x["묶음"] != BLOCKED] if misses else []
    miss_ids = {x["ID"] for x in to_block}
    unplanned = unplanned_ids(to_block)

    def asked(r):
        x = titled(r)
        return {**x, "실수": r["실수"]} if r.get("실수") in miss_ids else x

    unread = [{"어디": "ledger.jsonl", "개수": len(bad), "행": [n for n, _ in bad]}] if bad else []
    if any(p["bad"] for p in projects):
        unread.append({"어디": "Inbox", "개수": sum(p["bad"] for p in projects)})
    missing, missing_why = owners["missing"]
    unlisted, unlisted_why = owners.get("sessions", ([], None))
    blocked = [{k: x[k] for k in ("ID", "원인", "장치 날짜", "놓인 자리", "횟수")}
               for x in misses["원인"] if x["묶음"] == BLOCKED] if misses else []
    return {
        "장부": {"ok": True, "why": None, "있음": True, "오늘": today},
        "내 차례": _cell(asks, why),
        "막힌 것": _cell({**plain(r), "시각": r["시각"]} for r in opened if r["종류"] == "막힘"),
        "날짜 지남": _cell(dict(x, 오늘=x["날짜"] == today) for x in dated if x["날짜"] <= today),
        "도는 트랙": _cell(running),
        "트랙 상한": _cell([] if limit is None else [{"도는 수": len(going), "최대": limit, "멈춘 수": len(held)}], limit_why),
        "장부에 없는 세션": _cell(unlisted or [], unlisted_why),
        "끝난 트랙": _cell(ended_tracks(rows, now() - timedelta(days=ENDED_DAYS))),
        "남은 부탁": _cell(asked(r) for r in opened if r["종류"] == "부탁"),
        "끝난 것": {**_cell(ended_asks(rows, now() - timedelta(days=ENDED_DAYS))), "며칠": ENDED_DAYS},
        "옮긴 것": {**_cell(moved_asks(rows, now() - timedelta(days=ENDED_DAYS))), "며칠": ENDED_DAYS},
        "놓친 것": _cell([] if misses_why else [{"열린 원인": len(to_block), "고칠 것 빈 또 난 실수": unplanned}], misses_why),
        "실수": {**_cell(({k: v for k, v in x.items() if k not in ("장치 날짜", "놓인 자리")} for x in to_block), misses_why),
               "막은 것": blocked, "최근 7일": misses["최근 7일"] if misses else None,
               "못 읽은 줄": misses["못 읽은 줄"] if misses else []},
        "다음 약속": _cell([x for x in dated if x["날짜"] > today] + [titled(r) for r in promises if "날짜" not in r]),
        "볼트에 덜 적음": _cell(missing or [], missing_why),
        "못 읽은 줄": _cell(unread),
    }


ENDED_DAYS = 7
LONG_AGO = datetime.min.replace(tzinfo=timezone.utc)
NOT_TRACKS = ("scout-", "tmp-")  # 조사 세션과 1회용 세션. 장부에 트랙으로 적지 않는다
HELD = "대기: "  # 멈춘 트랙의 부탁 제목은 이 글자로 시작한다(dispatch.md 「도는 트랙을 멈추고 다시 열기」)
SHOW = 5
TEXT_MAX = 60
INDENT = 11
PR_STATES = {"OPEN": "열림", "MERGED": "머지됨", "CLOSED": "닫힘"}


def clean(text: str, limit: int = TEXT_MAX) -> str:
    """화면에 낼 글: 제어 문자와 줄바꿈은 빈칸으로, limit자에서 자른다."""
    text = "".join(" " if unicodedata.category(c) in ("Cc", "Zl", "Zp") else c for c in str(text)).strip()
    return text if len(text) <= limit else text[:limit - 1] + "…"


def _load(x: dict) -> str:
    return f" · 딸린 줄 {x['딸린 줄']}" if "딸린 줄" in x else ""


def _track_line(x: dict) -> str:
    parts, unknown = [x["트랙"]], []
    many = len({p["레포"] for p in x["PR"]["items"]}) > 1
    prs = [f"{p['레포'] if many else ''}#{p['번호']} {PR_STATES.get(p['상태'], clean(p['상태']))}" for p in x["PR"]["items"]]
    if prs:
        parts.append("PR " + " · ".join(prs[:SHOW]) + (f" 외 {len(prs) - SHOW}개" if len(prs) > SHOW else ""))
    elif x["PR"]["ok"]:
        parts.append("PR 못 찾음")
    if not x["PR"]["ok"]:
        unknown.append("PR 모름")
    if not x["할 일"]["ok"]:
        unknown.append("할 일 모름")
    else:
        parts.append(f"할 일 {x['할 일']['items'][0]['상태'].split()[0]}" if x["할 일"]["items"] else "할 일 노트 없음")
    return " · ".join(parts) + (f" ({' · '.join(unknown)})" if unknown else "") + _load(x)


def _short_date(day: str, today: str) -> str:
    return day[5:] if day[:4] == today[:4] else day


def render_state(state: dict) -> str:
    """사람용 글. 여기서는 다시 판정하지 않는다."""
    if not state["장부"]["ok"]:
        return f"[지휘 장부] 못 읽음: {clean(state['장부']['why'])}"
    if not state["장부"]["있음"]:
        return "[지휘 장부] 아직 없음"
    today = state["장부"]["오늘"]

    def note(x):
        head = f"{x['트랙']}: " if "트랙" in x else ""
        return f"{head}{clean(x.get('제목') or x['글'])} (#{x['번호']}){_load(x)}"

    def due(x):
        return f"{_short_date(x['날짜'], today)}{' 오늘' if x.get('오늘') else ''} {note(x)}"

    def unread(x):
        rows = x.get("행") or []
        more = " …" if len(rows) > SHOW else ""
        return f"{x['개수']} ({x['어디']}{' ' + ', '.join(map(str, rows[:SHOW])) + more + '행' if rows else ''})"

    def room(x):
        return f"도는 트랙 {x['도는 수']} / 최대 {x['최대']}" + (f" · 멈춘 트랙 {x['멈춘 수']}" if x["멈춘 수"] else "")

    def missed(_):
        items = state["실수"]["items"]
        groups = [x["묶음"] for x in items]
        bare = sum(not x["횟수"] for x in items)  # 원장과 「기록」이 어긋난 원인일 수 있다
        return " · ".join([f"{g} {groups.count(g)}" for g in MISS_GROUPS] + ([f"기록 없는 원인 {bare}"] if bare else []))

    show = {"내 차례": lambda x: f"{clean(x['이름']) or '(이름 없음)'} {x['질문']} (Inbox)", "막힌 것": note, "날짜 지남": due,
            "도는 트랙": _track_line, "트랙 상한": room, "장부에 없는 세션": clean, "남은 부탁": note, "놓친 것": missed, "다음 약속": due,
            "볼트에 덜 적음": lambda x: f"{x['트랙']} ({x['빠진 것']})", "못 읽은 줄": unread}
    out = ["[지휘 장부]"]
    for name, line in show.items():
        cell = state[name]
        items, tail = cell["items"], ""
        if name == "다음 약속":
            undated = [x for x in items if "날짜" not in x]
            items = [x for x in items if "날짜" in x]
            tail = f"날짜 없는 것 {len(undated)}개" if undated else ""
        lines = [line(x) for x in items[:SHOW]]
        if len(items) > SHOW:
            lines.append(f"외 {len(items) - SHOW}개")
        if name == "놓친 것":
            for ids in (x["고칠 것 빈 또 난 실수"] for x in items):
                if ids:
                    lines.append(f"또 난 실수 중 고칠 것이 빈 것 {len(ids)}: " + " · ".join(clean(k, len(k)) for k in ids))
            broken = state["실수"]["못 읽은 줄"]
            lines += [f"못 읽은 줄 {x['행']}행: {clean(x['이유'])}" for x in broken[:SHOW]]
            if len(broken) > SHOW:
                lines.append(f"못 읽은 줄 외 {len(broken) - SHOW}개")
        if tail:
            lines = lines[:-1] + [f"{lines[-1]} · {tail}"] if lines else [tail]
        if not cell["ok"]:
            lines.append(f"모름 ({clean(cell['why'])})")
        if not lines:
            if name in ("트랙 상한", "장부에 없는 세션", "볼트에 덜 적음", "못 읽은 줄"):  # 있을 때만 보이는 줄
                continue
            lines = ["없음"]
        width = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in name)
        out.append(name + " " * max(2, INDENT - width) + lines[0])
        out += [" " * INDENT + x for x in lines[1:]]
    return "\n".join(out)


# ---- 명령

def miss_to_block(path: Path, text: str) -> str:
    """부탁으로 올릴 수 있는 실수의 ID. 원장을 못 읽거나, 없거나, 이미 막은 실수면 Stop."""
    key = one_line(text, "--miss 값")
    try:
        misses = read_misses(path, now().date().isoformat())
    except (Stop, OSError, ValueError) as e:
        raise Stop(f"실수 원장을 못 읽어 적지 않음: {reason(e)}")
    cause = next((x for x in misses["원인"] if x["ID"] == key), None)
    if cause is None:
        at = misses["깨진 ID"].get(key)
        raise Stop(f"실수 원장의 {key} 줄을 못 읽음 ({at}행)" if at else f"실수 원장에 없는 ID: {key}")
    if cause["묶음"] == BLOCKED:
        raise Stop(f"이미 막은 실수임: {key}")
    return key


def find_row(rows, bad, number: int) -> dict:
    row = next((r for r in rows if r["번호"] == number), None)
    if row is None:
        raise Stop(f"#{number} 줄이 없음" + (f" (못 읽은 줄 {len(bad)})" if bad else ""))
    return row


def check_replaces(led, number: int) -> None:
    """판정 number를 새 판정으로 바꿔도 되나. 안 되면 Stop."""
    row = find_row(led.rows, led.bad, number)
    if row["종류"] != "판정" or "닫는 줄" in row:
        raise Stop(f"#{number}은 판정이 아니라 바꾸지 않음")
    later = trail(number, replaced(led.rows))
    if later:
        raise Stop(f"#{number}은 이미 바뀜. 지금 판정은 #{later[-1]}")


def check_into(led, row: dict, number: int) -> dict:
    """row를 number 줄로 옮겨도 되나 → 받는 줄. 안 되면 Stop."""
    if row["종류"] not in TITLED:
        raise Stop(f"--into는 {' · '.join(TITLED)}에만 씀 (#{row['번호']}은 {row['종류']})")
    if number == row["번호"]:
        raise Stop(f"자기 자신으로 옮기지 않음 (#{number})")
    to = find_row(led.rows, led.bad, number)
    if "닫는 줄" in to or "제목 붙는 줄" in to or to["종류"] not in (*TITLED, "트랙"):
        what = "닫는 줄" if "닫는 줄" in to else "제목 줄" if "제목 붙는 줄" in to else to["종류"]
        raise Stop(f"열린 부탁 · 약속 · 트랙으로만 옮김 (#{number}은 {what})")
    if number in _closed_numbers(led.rows):
        later = trail(number, moved(led.rows))
        raise Stop(f"#{number}은 이미 닫힘" + (f" (#{later[-1]}으로 옮겨짐)" if later else ""))
    return to


def print_carried(row: dict, rows, into=None) -> None:
    """row를 닫을 때 그 줄에 딸린 줄을 알린다. 없으면 내지 않는다."""
    texts = {r["번호"]: r.get("글", "") for r in rows}
    numbers = carried(rows).get(row["번호"], [])
    print_list(f"딸린 줄 {len(numbers)}: " + (f"#{into}으로 같이 옮겨 감" if into else "안 끝난 것이 있으면 다시 적는다"),
               [f"#{n} {texts.get(n, '')}" for n in numbers])


def cmd_add(a) -> int:
    path = ledger_path()
    if a.track is not None and not TRACK_RE.fullmatch(a.track):
        raise Stop(f"트랙 이름은 소문자 · 숫자 · - 만 됨: {a.track!r}")
    if a.kind == "트랙" and a.track is None:
        raise Stop("트랙에는 --track이 있어야 함")
    if a.title is not None and a.kind not in TITLED:
        raise Stop(f"--title은 {' · '.join(TITLED)}에만 씀")
    if a.miss is not None and a.kind != "부탁":
        raise Stop("--miss는 부탁에만 씀")
    if a.replaces is not None and a.kind != "판정":
        raise Stop("--replaces는 판정에만 씀")
    links = [one_line(x, "링크") for x in a.link]
    if a.seat and (a.kind != "부탁" or a.track is not None):
        raise Stop("--seat는 --track 없는 부탁에만 씀")
    if a.kind == "부탁" and a.track is None and not a.seat and not any(REPO_LINK_RE.fullmatch(x) for x in links):
        raise Stop("부탁에는 --track이나 레포가 보이는 --link(owner/repo · owner/repo#번호 · GitHub 주소)가 있어야 함. "
                   "어느 트랙 · 레포의 일도 아니면 --seat")
    if a.kind == "트랙":
        for x in links:
            if not REPO_RE.fullmatch(x):
                raise Stop(f"트랙의 링크는 owner/repo여야 함: {x!r}")
    row = {"시각": stamp(at_time(a.at)), "종류": a.kind, "트랙": a.track, "글": one_line(a.text, "글"),
           "제목": one_line(a.title, "제목") if a.title is not None else None,
           "할 일 노트": todo_path(a.todo) if a.todo is not None else None,
           "링크": links, "날짜": due_date(a.date),
           "실수": miss_to_block(path.parent / "misses.md", a.miss) if a.miss is not None else None,
           "바꾸는 줄": a.replaces}
    with Ledger(path) as led:
        if a.replaces is not None:
            check_replaces(led, a.replaces)
        for r in open_rows(led.rows) if row["실수"] else []:
            if r["종류"] == "부탁" and r.get("실수") == row["실수"]:
                raise Stop(f"실수 {row['실수']}의 부탁이 이미 열려 있음 (#{r['번호']})")
        if a.kind == "트랙":
            for r in open_rows(led.rows):
                if r["종류"] == "트랙" and r.get("트랙") == a.track:
                    raise Stop(f"트랙 {a.track}은 이미 열려 있음 (#{r['번호']})")
            used = last_ended(led.rows, a.track)
            if used:
                raise Stop(used_name(used))
        row = led.append(row)
    print(f"#{row['번호']} {a.kind} 적음")
    if a.kind == "트랙" and not links:
        print("레포를 안 적어 PR은 모름으로 보인다 (--link owner/repo)")
    if a.kind == "트랙":
        print("체크리스트 · 순서 파일에 올렸는지 볼 것")
    return 0


def cmd_title(a) -> int:
    path = ledger_path()
    title = one_line(a.title, "제목")
    with Ledger(path) as led:
        row = find_row(led.rows, led.bad, a.number)
        for cell in ("닫는 줄", "제목 붙는 줄"):
            if cell in row:
                raise Stop(f"#{a.number}은 다른 줄에 딸린 줄이라 제목을 붙이지 않음 ({cell} #{row[cell]})")
        if row["종류"] not in TITLED:
            raise Stop(f"제목은 {' · '.join(TITLED)}에만 붙임 (#{a.number}은 {row['종류']})")
        if a.number in _closed_numbers(led.rows):
            raise Stop(f"#{a.number}은 이미 닫힘")
        new = led.append({"시각": stamp(now()), "종류": row["종류"], "제목 붙는 줄": a.number, "제목": title})
    print(f"#{a.number} {row['종류']}에 제목 붙임 (#{new['번호']})")
    return 0


def cmd_close(a) -> int:
    path = ledger_path()
    if a.text is not None and a.dropped is not None:
        raise Stop("글과 --dropped는 같이 쓰지 않음")
    if a.into is not None and a.dropped is not None:
        raise Stop("--into와 --dropped는 같이 쓰지 않음")
    text = one_line(a.text, "글") if a.text is not None else None
    dropped = one_line(a.dropped, "이유") if a.dropped is not None else None
    with Ledger(path) as led:
        row = find_row(led.rows, led.bad, a.number)
        kind = row["종류"]
        if "닫는 줄" in row:
            raise Stop(f"#{a.number}은 닫는 줄이라 닫지 않음")
        if "제목 붙는 줄" in row:
            raise Stop(f"#{a.number}은 #{row['제목 붙는 줄']}의 제목 줄이라 닫지 않음")
        if kind == "판정":
            raise Stop(f"#{a.number}은 판정이라 닫지 않음")
        if a.number in _closed_numbers(led.rows):
            raise Stop(f"#{a.number}은 이미 닫힘")
        if kind == "트랙" and dropped is None:
            raise Stop(f"트랙은 done으로 끝낸다. 그만뒀으면 close {a.number} --dropped \"<이유>\"")
        if kind != "트랙" and dropped is not None:
            raise Stop(f"--dropped는 트랙에만 씀 (#{a.number}은 {kind})")
        to = check_into(led, row, a.into) if a.into is not None else None
        if kind in TITLED and text is None and to is None:
            raise Stop(f"{kind}은 글 없이 닫지 않음: close {a.number} \"<어떻게 끝났나>\" 또는 close {a.number} --into <옮길 번호>")
        new = led.append({"시각": stamp(now()), "종류": kind, "트랙": row.get("트랙"), "글": dropped or text,
                          "닫는 줄": a.number, "할 일 처리": "dropped" if dropped else None, "옮긴 줄": a.into})
        rows = led.rows
    if to is None:
        print(f"#{a.number} {kind} 닫음 (#{new['번호']})")
    else:
        print(f"#{a.number} {kind} 옮김 → #{a.into} (#{new['번호']})")
        if "날짜" in row and to.get("날짜") != row["날짜"]:
            print(f"날짜 {row['날짜']}는 #{a.into}에 없음")
    print_carried(row, rows, a.into)
    return 0


QUEUE_NEEDED = (("project", "프로젝트"), ("retro", "회고"), ("decisions", "결정 기록"), ("rule", "규칙 후보"),
                ("fact", "도메인 사실"), ("counter", "반대 근거"), ("open", "남은 문제"),
                ("todo", "저장소 쪽 할 일 후보"), ("hypothesis", "설계 가설"))
QUEUE_KEY_RE = re.compile(r"([a-z0-9-]+)#[A-Za-z0-9][A-Za-z0-9-]*")
QUEUE_HUB_RE = re.compile(r"\[\[([^\[\]|]+)(?:\|[^\[\]|]+)?\]\]")
PR_URL_RE = re.compile(rf"https://github\.com/{REPO_RE.pattern}/pull/\d+")
MISREAD = ("규칙 후보:", "보낸 쪽:")  # ` / `로 나눈 조각이 이렇게 시작하면 읽는 쪽이 진짜 칸으로 읽는다
RULE_WHY, RULE_PR = " · 이유: ", " · PR: "  # 규칙 후보 한 칸에서 문장 · 이유 · PR을 가르는 글자


def queue_missing(value) -> bool:
    """안 준 칸이거나 글이 빈 칸. 여러 번 받는 칸은 하나라도 비면 빈 칸이다."""
    if isinstance(value, list):
        return any(not "".join(x[1:] or x).strip() for x in value)
    return not (value or "").strip()


def check_hub(project: str, key: str) -> None:
    """프로젝트 칸이 허브 링크 하나이고, 키의 앞부분이 그 폴더 이름인지. 아니면 Stop(1)."""
    link = QUEUE_HUB_RE.fullmatch(project)
    if not link:
        raise Stop(f"프로젝트는 [[경로|이름]]이나 [[경로]] 링크 하나여야 함: {project}", 1)
    m = QUEUE_KEY_RE.fullmatch(key)
    if not m:
        raise Stop(f"키는 <허브 폴더 이름>#<트랙> 꼴이어야 함 (앞은 소문자 · 숫자 · -, 뒤는 영문 · 숫자 · -): {key}", 1)
    folder = PurePosixPath(link.group(1)).parent.name
    if not folder:
        raise Stop(f"허브 링크에 폴더가 없어 키의 앞부분 「{m.group(1)}」과 견줄 수 없음: {project}", 1)
    if folder != m.group(1):
        raise Stop(f"키의 앞부분 「{m.group(1)}」이 허브 링크의 폴더 이름 「{folder}」과 다름", 1)


RETRO_SPLIT = " · 막힌 지점"  # 읽는 쪽이 이 글자로 배운 것과 막힌 지점을 나눈다


def retro_cells(values) -> list:
    out = []
    for pr, text in values:
        pr, text = pr.strip(), one_line(text, "회고")
        if pr != "PR 없음" and not re.fullmatch(r"#[1-9]\d*", pr):
            raise Stop(f"--retro의 첫 값은 「#번호」나 「PR 없음」이어야 함: {pr!r}")
        if text == "없음":
            raise Stop("회고를 맨 「없음」으로 적지 않음. 배운 것을 쓰고, 막힌 것이 없었으면 막힌 지점에 「없음」을 쓴다", 1)
        times = text.count(RETRO_SPLIT)
        if times != 1 and text != "못 받음":
            raise Stop(f"회고 글에 「{RETRO_SPLIT}」이 {times}번 있음: {pr}. 「배운 것 …{RETRO_SPLIT} …」 꼴로 한 번만 쓴다", 1)
        out.append((f"회고({pr})", text))
    return out


def rule_cells(values) -> tuple:
    """--rule 값들 → (칸 목록, 빈칸 낀 빗금을 바꿨나)."""
    only = [[v.strip() for v in x] for x in values]
    if only in ([["없음"]], [["못 받음"]]):
        return [("규칙 후보", only[0][0])], False
    out, changed = [], False
    for x in values:
        if len(x) != 3:
            raise Stop("--rule은 「문장」 「이유」 「PR 주소나 없음」 셋이거나, 후보가 없을 때 「없음」 하나, 못 받았을 때 「못 받음」 하나여야 함")
        texts = []
        for value, name in zip(x, ("규칙 후보의 문장", "규칙 후보의 이유")):
            old = one_line(value, name)
            texts.append(f" {old} ".replace(" / ", "/").strip(" "))  # 글의 처음과 끝에 있는 빗금도 칸 가름으로 읽힌다
            changed = changed or texts[-1] != old
            bad = next((m for m in (RULE_WHY, RULE_PR) if m in f" {texts[-1]} "), None)
            if bad:
                raise Stop(f"{name}에 「{bad}」가 있어 문장과 이유가 다르게 갈림. 글을 바꿔 다시 부른다", 1)
        url = x[2].strip()
        if url != "없음" and not PR_URL_RE.fullmatch(url):
            raise Stop(f"규칙 후보의 PR은 https://github.com/<owner>/<name>/pull/<번호>나 「없음」이어야 함: {url!r}")
        out.append(("규칙 후보", f"{texts[0]}{RULE_WHY}{texts[1]}{RULE_PR}{url}"))
    return out, changed


def check_cells(cells) -> None:
    """칸들을 이은 글을 rule_candidates.py의 잣대(` / `로 나누고 앞뒤 빈칸을 뗌)로 다시 가른다. 넣은 규칙 후보와 다르게 읽히면 Stop(1)."""
    def split(text):
        return [x.strip() for x in text.split(" / ")]
    whole = [f"{name}: {text}" for name, text in cells]
    rules = [x for x in whole if x.startswith("규칙 후보:")]
    if [x for x in split(" / ".join(whole)) if x.startswith(MISREAD)] == rules:
        return
    for (name, _), cell, after in zip(cells, whole, whole[1:] + [""]):
        bad = next((m for x in split(cell)[1:] for m in MISREAD if x.startswith(m)), None)
        if bad:
            raise Stop(f"{name} 칸의 글에 「 / {bad}」가 있어 다른 칸으로 읽힘. 글을 바꿔 다시 부른다", 1)
        if cell in rules and split(cell) != [cell]:
            raise Stop(f"{name} 칸의 글에 빈칸 낀 빗금( / )이 있어 둘로 갈림. 글을 바꿔 다시 부른다", 1)
        if after in rules and split(f"{cell} / x")[-1] != "x":
            raise Stop(f"{name} 칸의 글이 빗금으로 끝나 다음 규칙 후보가 빠진 채 읽힘. 글을 바꿔 다시 부른다", 1)
    raise Stop("이대로 적으면 규칙 후보가 넣은 것과 다르게 읽힘. 글에서 빈칸 낀 빗금( / )을 빼고 다시 부른다", 1)


def queue_line(a, t: datetime) -> tuple:
    """대기함에 붙일 한 줄과, 규칙 후보의 빗금을 바꿨는지. 칸이 빠졌거나 못 알아볼 줄이 되면 Stop(1), 인자가 틀렸으면 Stop(2)."""
    if a.key.split() != [a.key]:
        raise Stop(f"키는 빈칸 없는 한 낱말이어야 함: {a.key!r}")
    missing = [name for cell, name in QUEUE_NEEDED if queue_missing(getattr(a, cell))]
    if missing:
        raise Stop(f"빠진 칸: {' · '.join(missing)} (없으면 「없음」을 넣는다)"
                   + (". 회고는 「없음」만 쓰지 않고 막힌 지점에 「없음」을 쓴다" if "회고" in missing else ""), 1)
    key, project = one_line(a.key, "키"), one_line(a.project, "프로젝트")
    check_hub(project, key)
    cells = [] if a.output is None else [("산출", one_line(a.output, "산출"))]
    cells += retro_cells(a.retro)
    rules, changed = rule_cells(a.rule)
    for cell, name in QUEUE_NEEDED[2:]:
        cells += rules if cell == "rule" else [(name, one_line(getattr(a, cell), name))]
    if a.after_deploy is not None:
        cells.append(("배포 뒤 확인", one_line(a.after_deploy, "배포 뒤 확인")))
    check_cells([("프로젝트", project), *cells])
    line = (f"- {t:%Y-%m-%d} · {t:%H:%M} · {project}{QUEUE_MARK}{key} — "
            + " / ".join(f"{name}: {text}" for name, text in cells) + queue_tail())
    if [k for _, k, _ in queue_rows(line)] != [key]:  # 이대로 쓰면 다음에 다른 키로 읽힌다
        raise Stop(f"프로젝트 글에 「{QUEUE_MARK}」가 들어 키를 다르게 읽게 됨")
    return line, changed


def queue_body(line: str) -> str:
    """대기 줄에서 맨 앞의 날짜와 시각을 뺀 글."""
    return re.sub(r"^- \d{4}-\d{2}-\d{2} · (?:\d{2}:\d{2} · )?", "", line)


def cmd_queue(a) -> int:
    path = ledger_path()
    if a.track is not None and not TRACK_RE.fullmatch(a.track):
        raise Stop(f"트랙 이름은 소문자 · 숫자 · - 만 됨: {a.track!r}")
    t = now()
    line, changed = queue_line(a, t)
    with Ledger(path) as led:
        box = queue_file()
        try:
            same_key = [x for _, k, x in queue_rows(box.read_text(encoding="utf-8", errors="replace")) if k == a.key]
            found = queue_body(line) in map(queue_body, same_key)
            if not found and not same_key:
                append_log(box, line, "대기함")
        except (Stop, OSError) as e:
            if hasattr(e, "cut"):
                raise Stop(f"대기함에 줄이 잘려 남았다. 대기함을 손으로 고친다: {a.key}" if e.cut
                           else f"대기함에 한 줄을 다 쓰지 못해 쓰기 전으로 되돌렸다: {a.key}", 1)
            raise Stop(f"대기함을 읽거나 쓰지 못함: {reason(e)}", 1)
        if same_key and not found:
            raise Stop(f"같은 키로 다른 글이 대기함에 이미 있음: {a.key}. 새 키로 적는다", 1)
        if changed and not found:
            print("규칙 후보의 글에 있던 빈칸 낀 빗금( / )을 /로 바꿔 적음")
        wrote = "대기함에는 이미 있음(이번에 준 글은 적지 않음)" if found else "대기함에 적음"
        if any(r.get("올림 키") == a.key for r in led.rows):
            print(f"올림 대기 {a.key}: {wrote} · 장부에도 이미 있음")
            return 0
        try:
            row = led.append({"시각": stamp(t), "종류": "판정", "트랙": a.track,
                              "글": f"올림 대기: {a.project.strip()}", "올림 키": a.key})
        except OSError as e:
            head = "대기함에는 이미 있다" if found else "대기함에는 썼다"
            raise Stop(f"{head}. 장부에 키를 못 남겼다: {a.key} ({reason(e)}). 같은 키로 다시 부르면 장부에만 채운다", 1)
    print(f"올림 대기 {a.key}: {wrote} · 장부에{'만' if found else ''} 적음 (#{row['번호']})")
    return 0


def open_criteria(text: str):
    """할 일 노트의 「끝 기준」 절 → 빈 체크 줄 목록. 절이 없으면 None."""
    found, level, fenced = None, 0, False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        m = None if fenced else re.match(r"(#{1,6})\s+(.*)", line)
        if m and level and len(m.group(1)) <= level:
            level = 0
        if m and not level and "끝 기준" in m.group(2):
            level, found = len(m.group(1)), found or []
        elif level and not fenced and re.match(r"\s*[-*+] \[ \]", line):
            found.append(line.strip())
    return found


def queued_days(track: str) -> list:
    """대기함에서 키의 마지막 # 뒤가 이 트랙인 줄의 날짜들. 날짜를 못 읽은 줄은 뺀다. 대기함을 못 읽으면 예외."""
    found = queue_rows(queue_file().read_text(encoding="utf-8", errors="replace"))
    return [day for day, key, _ in found if day is not None and "#" in key and key.rpartition("#")[2] == track]


MISS_PLANS = "고칠 예정(<때 또는 트랙>) · 시험 중(<셀 날짜>) · 프로그램으로 못 막음: <이유>"


def unplanned_ids(causes) -> list:
    """「또 난 실수」 가운데 「고칠 것」이 빈 원인의 ID."""
    return [x["ID"] for x in causes if x["묶음"] == "또 난 실수" and not x["고칠 것"]]


def misses_left(misses, why) -> list:
    """실수 원장 때문에 트랙을 못 끝내는 까닭들. 못 읽은 줄도 빈칸일 수 있어 까닭으로 센다."""
    if why:
        return [f"실수 모름: {why}"]
    left = [f"실수 모름: misses.md {x['행']}행 ({x['이유']})" for x in misses["못 읽은 줄"]]
    empty = unplanned_ids(misses["원인"])
    if empty:
        left.append(f"「고칠 것」이 빈 또 난 실수 {len(empty)}개. misses.md의 「고칠 것」을 채운다: {MISS_PLANS}")
        left += [f"  {x}" for x in empty]
    return left


def check_track(row: dict, rows, bad, task, without, seat: Path):
    """트랙을 끝내도 되나 → {"left": 남거나 모르는 것, "notes": 알릴 것, "prs", "task", "projects"}. 쓰지 않는다."""
    track, since = row["트랙"], parse_time(row["시각"])
    rel = row.get("할 일 노트")
    jobs = {("gh", repo): (lambda repo=repo: read_prs(repo)) for repo in row.get("링크", [])}
    jobs["inbox"] = read_inbox
    if rel:
        jobs["note"] = lambda: note_file(rel).read_text(encoding="utf-8")
    in_ledger = any(r.get("올림 키") and r.get("트랙") == track and parse_time(r["시각"]) >= since for r in rows)
    if not in_ledger and (conductor.load() or {}).get("secondBrain") is not None:
        jobs["queue"] = lambda: queued_days(track)
    book = seat / "misses.md"
    if os.path.lexists(book):  # 원장을 안 쓰는 자리는 막지 않는다. 끊긴 링크는 못 읽은 것이다
        jobs["misses"] = lambda: read_misses(book, now().date().isoformat())
    owners = gather(jobs)
    left, notes = [], []

    inbox, why = owners["inbox"]
    projects = inbox["projects"] if inbox else []
    if why:
        left.append(f"질문 모름: {why}")
    else:
        if inbox["failed"]:
            left.append(f"질문 모름: Inbox 폴더 {inbox['failed']}개를 못 읽음")
        mine = [(p, t) for p in projects for t in p["threads"] if t["name"].startswith(f"{track} · ")]
        where = [p for p in projects if any(p is q for q, _ in mine)] or projects  # 스레드가 없으면 깨진 줄 때문일 수 있다
        if any(p["bad"] for p in where):
            left.append(f"질문 모름: Inbox에 못 읽은 줄 {sum(p['bad'] for p in where)}개")
        start, active = since.timestamp(), False
        for _, t in mine:
            new = [q for q in t["open"] if q["since"] is None or q["since"] >= start]
            if new:
                left.append(f"열린 질문 {len(new)}: {t['name']}")
            if len(t["open"]) > len(new):
                notes.append(f"트랙보다 먼저 열린 질문 {len(t['open']) - len(new)}: {t['name']}")
            active = active or bool(new) or max(t["last_at"] or 0, t["closed_at"] or 0) >= start
        if not active and "inbox" not in without:
            names = [clean(t["name"]) for _, t in mine]
            more = f" 외 {len(names) - SHOW}개" if len(names) > SHOW else ""
            left.append("질문 모름: 이름이 맞는 스레드는 모두 트랙을 적기 전에 열렸고 그 뒤 새 글이 없음: " + ", ".join(names[:SHOW]) + more
                        + " (이 트랙의 것이면 열린 질문이 없는지 보고 --without inbox)" if names else
                        f"질문 모름: 이름이 「{track} · 」로 시작하는 스레드를 못 찾음 (정말 없으면 --without inbox)")

    for r in open_rows(rows):
        if r["종류"] == "막힘" and r.get("트랙") == track:
            old = parse_time(r["시각"]) < since
            (notes if old else left).append(f"{'트랙보다 먼저 적은' if old else '안 닫은'} 막힘: {r['글']} (#{r['번호']})")

    prs, why = track_prs(row, rows, owners)
    if why and row.get("링크"):
        left.append(f"PR 모름: {why}")
    for x in prs:
        name = f"{x['레포']}#{x['번호']}"
        if x["상태"] == "CLOSED":
            notes.append(f"머지 없이 닫힌 PR: {name}")
        elif x["상태"] != "MERGED":
            left.append(f"머지 안 된 PR: {name}")
    merged = [x for x in prs if x["상태"] == "MERGED"]
    if not merged and not (why and row.get("링크")) and "pr" not in without:
        left.append("PR 모름: 이 트랙의 머지된 PR을 못 찾음 (정말 없으면 --without pr)")

    broken = [n for n, raw in bad if track in raw]
    if broken:
        left.append(f"막힘 모름: 장부의 못 읽은 줄에 이 트랙 이름이 있음 ({', '.join(map(str, broken))}행)")

    if "misses" in owners:
        left += misses_left(*owners["misses"])

    if "queue" in owners:
        days, why = owners["queue"]
        if why:
            notes.append(f"올림 대기 줄 모름: 장부에는 없고 대기함을 못 읽음 ({why})")
        elif not any(day >= since.astimezone().date().isoformat() for day in days):  # 대기함의 날짜는 이 맥의 시간대다
            notes.append("올림 대기 줄 없음: 장부와 대기함에서 이 트랙의 줄을 못 찾음 (올릴 것이 없으면 그대로 둔다)")

    if rel:
        text, why = owners["note"]
        same = [r["트랙"] for r in open_rows(rows) if r["종류"] == "트랙" and r is not row and same_note(r.get("할 일 노트"), rel)]
        if same and task is None:
            task = "keep"
            notes.append(f"다른 트랙({' · '.join(same)})이 같은 할 일을 하고 있어 할 일 상태는 그대로 둔다")
        if why:
            left.append(f"할 일 모름: {why}")
        elif task != "keep":
            empty = open_criteria(text)
            if empty is None:
                notes.append("할 일 노트에 「끝 기준」 절이 없음")
            elif empty:
                left.append(f"할 일의 빈 끝 기준 {len(empty)}개 (끝난 줄은 노트에서 체크하고, 트랙만 끝났으면 --task keep)")
                left += [f"  {x}" for x in empty]
        task = task or "done"
    return {"left": left, "notes": notes, "prs": merged, "task": task if rel else None, "projects": None if inbox is None else projects}


def print_list(title: str, items) -> None:
    if items:
        print(title)
        for x in items:
            print(("    " if x.startswith("  ") else "- ") + clean(x, 220))


def print_hand_checks(row: dict, got: dict, rows, seat: Path) -> None:
    """끝을 막지 않는 확인. 실패는 ❔로 보인다."""
    track = row["트랙"]
    prs = got["prs"]
    folders = conductor.repos()
    jobs = {(x["레포"], x["번호"]): (lambda x=x: merge_checks.pr_checks(gh(), x["레포"], x["번호"], folders, GH_TIMEOUT_S))
            for x in prs}
    out = []
    for (repo, number), (found, why) in gather(jobs, HAND_TIMEOUT_S).items():
        out += found if found is not None else [(None, f"{repo}#{number}: 확인 못 함 ({why})")]
    if prs:
        last = max(parse_time(x["머지"]) for x in prs)
        out += merge_checks.checklist_checks(got["projects"], track, last)
    out += merge_checks.brief_check(seat, row.get("링크", []), track)
    out += [(False, f"안 닫은 {r['종류']}: {r['글']} (#{r['번호']})") for r in open_rows(rows)
            if r["종류"] in ("부탁", "약속") and r.get("트랙") == track]
    out.append((None, "올림 대기 · 이어진 트랙에 알림 · 트랙 칸 닫기 · 순서 파일"))
    loose = [r for r in open_rows(rows) if r["종류"] == "부탁" and not r.get("트랙")]
    if loose:
        out.append((None, f"트랙 이름 없는 열린 부탁 {len(loose)}개 (이 트랙의 일이 아닐 수 있다)"))
        out += [("", f"#{r['번호']} {clean(title_of(r, rows) or r['글'], 100)}" + (f" ({' · '.join(r['링크'])})" if r.get("링크") else ""))
                for r in loose]  # 링크가 잘리지 않게 글을 먼저 줄인다
    print("손으로 볼 것")
    for mark, text in out:
        print((f"{merge_checks.MARKS[mark]} " if mark != "" else "     ") + clean(text, 220))


LOG_MOVED = "\nlog가 옮겨져 볼트에 적었는지는 확인하지 못함"


def finish(row: dict, end: dict, first: bool) -> None:
    """세컨드브레인에 적고 결과를 보인다. 덜 적었으면 Stop(1)."""
    if "할 일 노트" not in end:
        print("볼트에 적을 것 없음 (할 일 노트를 안 적은 트랙)")
        return
    try:
        state = "없음" if first else log_state(read_log(), row, end)
        if state != "없음":
            print(f"이미 끝남: {row['트랙']}" + (LOG_MOVED if state == "옮겨짐" else ""))
            return
        changed = write_vault(row, end)
    except (Stop, OSError, ValueError) as e:
        raise Stop(f"장부는 닫혔고 볼트에 덜 적음: {reason(e)}. 고친 뒤 done {row['트랙']}을 다시 부르면 빠진 것만 적는다", 1)
    if changed:
        print("커밋할 볼트 파일: " + " · ".join(changed))


def cmd_done(a) -> int:
    path = ledger_path()
    track, result = a.track, one_line(a.result, "성과") if a.result is not None else None
    with Ledger(path) as led:
        row = next((r for r in reversed(led.rows)
                    if r["종류"] == "트랙" and "닫는 줄" not in r and r["트랙"] == track), None)
        if row is None:
            raise Stop(f"장부에 트랙 {track}이 없음" + (f" (못 읽은 줄 {len(led.bad)})" if led.bad else ""))
        end = next((r for r in led.rows if r.get("닫는 줄") == row["번호"]), None)
        if end is not None:
            if end.get("할 일 처리") == "dropped":
                print(f"이미 끝남: {track} (그만둠)")
            elif a.check:
                pairs = [p for p in closed_tracks(led.rows) if p[0] is row]
                missing = vault_missing(pairs)
                if missing:
                    raise Stop(f"볼트에 덜 적음: {missing[0]['빠진 것']}", 1)
                moved = pairs and log_state(read_log(), row, end) == "옮겨짐"
                print(f"이미 끝남: {track}" + (LOG_MOVED if moved else ""))
            else:
                if result is not None and result != end.get("글"):
                    print("성과 글은 장부에 적힌 것을 쓴다")
                finish(row, end, first=False)
            return 0

        got = check_track(row, led.rows, led.bad, a.task, a.without, path.parent)
        left, task, rel = got["left"], got["task"], row.get("할 일 노트")
        t = now()
        end = {"시각": stamp(t), "종류": "트랙", "트랙": track, "글": result, "할 일 노트": rel,
               "링크": [f"{x['레포']}#{x['번호']}" for x in got["prs"]], "닫는 줄": row["번호"], "할 일 처리": task}
        if not a.check:
            if result is None:
                left.append("성과 글이 없음 (--result)")
            if rel:
                try:
                    plan = vault_plan(rel, task, t.date().isoformat())
                    end["옛 상태"] = plan["status"]
                    end["할 일 노트"] = plan["rel"]   # 닫는 줄에는 찾은 자리를 적는다(done 하위로 옮겨졌을 수 있다)
                    log_line(plan, plan["rel"], track, dict(end, 글=result or "-"), t)
                except (Stop, OSError) as e:
                    left.append(f"볼트에 쓸 수 없음: {reason(e)}")
        print_list("알림", got["notes"])
        print_list("남은 것", left)
        if left and not a.check:
            raise Stop(f"트랙 {track}을 끝으로 적지 않음. 아무것도 쓰지 않았다", 1)
        if a.check:
            print_carried(row, led.rows)
        else:
            end = led.append(end)
            print(f"#{row['번호']} 트랙 {track} 끝 (#{end['번호']})" + (f" · 할 일 처리 {task}" if task else ""))
            print_carried(row, led.rows)  # 볼트에 못 써서 멈춰도 보이게 먼저 낸다
            finish(row, end, first=True)
        rows = led.rows
    print_hand_checks(row, got, rows, path.parent)
    if left:
        raise Stop(f"트랙 {track}에 남은 것이 있음", 1)
    return 0


def cmd_state(a) -> int:
    seat, rows = conductor.seat(), None
    if seat is None:
        raise Stop("지휘 설정에 지휘 자리가 없음")
    try:
        rows, bad = _parse((seat / "ledger.jsonl").read_bytes())
    except FileNotFoundError:
        state = {"장부": {"ok": True, "why": None, "있음": False}}
    except OSError as e:
        state = {"장부": {"ok": False, "why": reason(e), "있음": True}}
    else:
        state = build_state(rows, bad, seat, now().date().isoformat())
    print(json.dumps(state, ensure_ascii=False) if a.json else render_state(state), flush=True)
    if rows is not None and not a.json:  # 상태 글을 먼저 낸다. 대기함이 늦거나 깨져도 위 글은 나간다
        note, why = gather({"줄": lambda: queue_note(rows)}, NOTE_TIMEOUT_S)["줄"]
        if note or why:
            print(note or f"명령을 거치지 않은 대기 줄: 모름 ({clean(why)})")
    return 0 if state["장부"]["ok"] else 1


FIND_SHOW = 20


def owner_of(row: dict):
    """닫는 줄 · 제목 줄이 딸린 원래 줄의 번호. 다른 줄은 None."""
    return row.get("닫는 줄", row.get("제목 붙는 줄"))


def describe_rows(rows):
    """줄 하나 → 사람용 글 줄 목록을 만드는 함수. 표시는 모두 뒤에 적은 줄에서 계산한다."""
    by_number = {}
    for r in rows:
        by_number.setdefault(r["번호"], r)
    closing = {r["닫는 줄"]: r for r in rows if "닫는 줄" in r}
    later, links, loads = replaced(rows), moved(rows), carried(rows)

    def day(r):
        return _minute(parse_time(r["시각"]))[0]

    def whole(text):
        return clean(text, len(text))

    def status(number):
        if number not in by_number:
            return "못 읽음"
        end = closing.get(number)
        return "열림" if end is None else "그만둠" if end.get("할 일 처리") == "dropped" else "끝남"

    def chain(numbers):
        return " → ".join(f"#{n}" for n in numbers)

    def describe(r):
        n, out = r["번호"], []
        if owner_of(r) is not None:  # 원래 줄을 못 읽어 딸린 줄만 남았다
            out = [f"원래 줄 #{owner_of(r)}은 못 읽음"]
        if "글" in r:
            out.append(whole(r["글"]))
        title = title_of(r, rows)
        if title:
            out.append(f"제목: {whole(title)}")
        if "바꾸는 줄" in r:
            out.append(f"바꾸는 줄: #{r['바꾸는 줄']}")
        after = trail(n, later)
        if after:
            last = by_number[after[-1]]
            out += [f"바뀜: {chain(after)}", f"지금 판정 #{last['번호']} ({day(last)}): {whole(last.get('글', '(글 없음)'))}"]
        end = closing.get(n)
        if n in links:
            path = trail(n, links) or [links[n]]
            out.append(f"옮김 {day(end)}: {chain(path)} ({status(path[-1])})")
            if "글" in end:
                out.append(f"옮긴 글: {whole(end['글'])}")
        elif end is not None:
            name = "그만둠" if status(n) == "그만둠" else "닫힘"
            out.append(f"{name} {day(end)}" + (f": {whole(end['글'])}" if "글" in end else " (글 없음)"))
        if n in loads:
            out.append(f"딸린 줄 {len(loads[n])}: " + " · ".join(f"#{x}" for x in loads[n]))
        return [f"#{n} {r['종류']} {day(r)}" + (f" · 트랙 {r['트랙']}" if "트랙" in r else "")] + [f"    {x}" for x in out]

    return describe


def cmd_find(a) -> int:
    seat = conductor.seat()
    if seat is None:
        raise Stop("지휘 설정에 지휘 자리가 없음")
    word = one_line(a.what, "찾을 낱말")
    try:
        rows, bad = _parse((seat / "ledger.jsonl").read_bytes())
    except FileNotFoundError:
        raise Stop("지휘 장부가 아직 없음")
    numbers = {r["번호"] for r in rows}

    def origin(r):
        owner = owner_of(r)
        return owner if owner in numbers else r["번호"]

    number = re.fullmatch(r"#?(\d+)", word, re.ASCII)
    if number:
        row = find_row(rows, bad, int(number.group(1)))
        if owner_of(row) is not None:
            print(f"#{row['번호']}: #{owner_of(row)}의 {'닫는 줄' if '닫는 줄' in row else '제목 줄'}")
        shown = [origin(row)]
    else:
        key = word.casefold()
        found = {origin(r) for r in rows if any(key in r.get(c, "").casefold() for c in ("글", "제목", "트랙"))}
        shown = sorted(found)[-FIND_SHOW:]
        print(f"{len(found)}개 찾음 (읽은 줄 {len(rows)} · 못 읽은 줄 {len(bad)})"
              + (f" · 뒤의 {FIND_SHOW}개만 보임" if len(found) > FIND_SHOW else ""))
    describe = describe_rows(rows)
    for n in shown:
        print("\n".join(describe(find_row(rows, bad, n))))
    return 0


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Stop(message)


def build_parser() -> argparse.ArgumentParser:
    p = _Parser(prog="track_ledger.py", allow_abbrev=False, description="지휘 장부. 꼴과 종료 코드는 파일 머리 주석")
    sub = p.add_subparsers(dest="cmd", metavar="<명령>", required=True)

    c = sub.add_parser("add", allow_abbrev=False, help="한 줄 적는다")
    c.add_argument("kind", choices=KINDS, metavar="종류", help=" · ".join(KINDS))
    c.add_argument("text", metavar="글")
    c.add_argument("--track", help="트랙 이름 (트랙은 필수). 막힘에 없으면 지휘의 막힘이다")
    c.add_argument("--todo", help="할 일 노트. 세컨드브레인 기준 상대 경로")
    c.add_argument("--link", action="append", default=[], help="여러 번 쓸 수 있다. 트랙은 owner/repo")
    c.add_argument("--date", help="YYYY-MM-DD")
    c.add_argument("--at", help="이미 있던 일의 시각")
    c.add_argument("--title", metavar="제목", help="상태판에 보일 짧은 한 줄. 부탁 · 약속만")
    c.add_argument("--miss", metavar="ID", help="이 부탁이 막으려는 실수. 실수 원장의 원인 ID. 부탁만")
    c.add_argument("--seat", action="store_true", help="어느 트랙 · 레포의 일도 아닌 지휘 자리의 부탁. --track 없는 부탁만")
    c.add_argument("--replaces", type=int, metavar="번호", help="이 판정이 바꾸는 앞 판정. 판정만")
    c.set_defaults(run=cmd_add)

    c = sub.add_parser("title", allow_abbrev=False, help="이미 적은 부탁 · 약속에 제목을 붙인다")
    c.add_argument("number", type=int, metavar="번호")
    c.add_argument("title", metavar="제목")
    c.set_defaults(run=cmd_title)

    c = sub.add_parser("close", allow_abbrev=False, help="부탁 · 막힘 · 약속을 닫는다")
    c.add_argument("number", type=int, metavar="번호")
    c.add_argument("text", nargs="?", metavar="글")
    c.add_argument("--into", type=int, metavar="번호", help="끝낸 것이 아니라 이 줄로 옮긴다. 부탁 · 약속만")
    c.add_argument("--dropped", metavar="이유", help="그만둔 트랙을 장부에서만 닫는다")
    c.set_defaults(run=cmd_close)

    c = sub.add_parser("done", allow_abbrev=False, help="트랙을 확인하고 끝낸다")
    c.add_argument("track", metavar="트랙")
    c.add_argument("--result", metavar="성과", help="장부와 볼트 log에 적을 한 줄")
    c.add_argument("--task", choices=("done", "keep"), help="할 일 노트: done 끝으로 · keep 그대로")
    c.add_argument("--without", action="append", default=[], choices=("pr", "inbox"),
                   help="정말 없을 때만. 못 읽은 것은 넘기지 못한다")
    c.add_argument("--check", action="store_true", help="확인만 하고 쓰지 않는다")
    c.set_defaults(run=cmd_done)

    c = sub.add_parser("queue", allow_abbrev=False, help="올릴 것을 대기함에 한 줄 적는다. 없는 칸은 「없음」")
    c.add_argument("key", metavar="키", help="빈칸 없는 한 낱말")
    several = {"retro": {"action": "append", "nargs": 2, "metavar": ("PR", "글")},
               "rule": {"action": "append", "nargs": "+", "metavar": "값"}}
    for cell, name in QUEUE_NEEDED:  # 빠진 칸을 한 번에 알리려고 argparse의 필수로 두지 않는다
        c.add_argument(f"--{cell}", help=f"{name} (필수)", **several.get(cell, {"metavar": "글"}))
    c.add_argument("--output", metavar="글", help="산출")
    c.add_argument("--after-deploy", metavar="글", help="배포 뒤 확인")
    c.add_argument("--track", help="트랙 이름")
    c.set_defaults(run=cmd_queue)

    c = sub.add_parser("state", allow_abbrev=False, help="지금 상태를 보인다")
    c.add_argument("--json", action="store_true", help="화면용 데이터")
    c.set_defaults(run=cmd_state)

    c = sub.add_parser("find", allow_abbrev=False, help="번호나 낱말로 줄을 찾아 지금 줄까지 보인다")
    c.add_argument("what", metavar="번호 또는 낱말", help="12 · \"#12\" · 낱말")
    c.set_defaults(run=cmd_find)
    return p


def main(argv) -> int:
    try:
        a = build_parser().parse_args(argv)
        return a.run(a)
    except Stop as e:
        print(f"track_ledger: {e}", file=sys.stderr)
        return e.code
    except OSError as e:
        print(f"track_ledger: 장부를 읽거나 쓰지 못함: {reason(e)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
