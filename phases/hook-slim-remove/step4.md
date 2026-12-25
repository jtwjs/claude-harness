# Step 4: real-env-check

`kind: "measure"` · `tdd: false`. 검증 세션이 돈다.

## 의도

- 지휘 자리 흉내 폴더에서 `hooks.json`에 등록된 프롬프트 훅과 세션 시작 훅을 모두 돌려, 판정 지시가 안 나오고 버전 차이 줄은 나오는 것을 본다.

## 작업

- 고치기 전에 뜬 출력과 같은 스크립트로 뒤 출력을 떠서 나란히 둔다.
- `doctor.py`를 앞뒤로 돌려 「줄 수」 줄이 같은지 본다.
- `python3 scripts/hook-scenes.py` 전체를 한 번 돌린다.
- `summary`에 명령과 결과를 적는다. 흉내 폴더의 경로는 옮기지 않는다.
