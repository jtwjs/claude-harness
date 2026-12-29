# 화면 그림 다시 만들기

[`dotfiles/README.md`](../../../README.md)의 「화면 배치」 그림(`../seat.png`)을 만드는 스크립트다. 상태판이나 터미널 색이 바뀌면 다시 찍는다.

```bash
bash dotfiles/docs/screens/demo/shoot.sh          # dotfiles/docs/screens/seat.png을 새로 쓴다
bash dotfiles/docs/screens/demo/shoot.sh <폴더>   # 다른 폴더에 찍어 견줘 본다
```

- 있어야 하는 것: herdr · Ghostty · `python3`. 스크립트를 부르는 터미널 앱에 macOS의 화면 기록 권한이 있어야 한다.
- 찍는 동안 새 Ghostty 창이 20초쯤 앞에 뜬다. 그동안 누른 키는 그 창으로 간다. 찍고 나면 스크립트가 그 창과 따로 띄운 herdr를 끈다.
- 쓰던 herdr에는 닿지 않는다. 임시 폴더를 홈으로 삼고 바깥 환경 변수를 모두 버려서, 세션 · 설정 · 기록이 그 폴더에만 생긴다.
- 상태판은 레포의 `seat.py`를 고치지 않고 돌린 것이다. 색과 글꼴은 레포의 `ghostty/config.ghostty`에서 온다.
- 자료는 모두 지어낸 것이다. 탭 줄의 CPU와 메모리만 찍은 맥의 실제 값이다.
- 커밋하기 전에 그림을 열어 실제 레포나 사람의 이름이 없는지 본다.

| 파일 | 하는 일 |
|---|---|
| `shoot.sh` | 띄우고, 찍고, 끈다 |
| `mock_home.py` | 지어낸 레포 · 트랙 · 할 일 · 질문. 그림의 글을 바꾸려면 여기를 고친다 |
| `fake_claude.py` | 모델을 부르지 않는 가짜 Claude. 지휘 칸의 대화가 여기 있다 |
| `fake_gh.py` | GitHub에 묻지 않는 가짜 `gh` |
| `env.sh` | 임시 폴더를 홈으로 삼아 명령 하나를 돌린다 |
| `window.js` | 찍을 창의 번호를 찾고, 앞에 있던 앱을 되돌린다 |
