# Step 11: visible-words-gaps

## 읽어야 할 파일

- plugins/claude-harness/hooks/lib/identifier_check.py: `SKIP_WORDS` · `GIT_WORD` · `PUSH_WORD` · `names_push` · `skip_word` · `main_contract_unreadable` · 알림 둘
- docs/plans/ppg-2026-12-20/ARCHITECTURE.md: 「명령 검사」

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-12. 마지막 리뷰에서 나온 「글자가 보이는데 새는 것」을 고친다
- 막는 쪽으로만 바꾼다. 지금 막는 것이 통과하게 되는 변경은 없다

## 작업

1. 글자를 찾을 글에, 글자로 적은 줄바꿈 · 탭(`\n` `\t` `\r`)을 공백으로 바꾼 글을 더한다. 두 글자를 찾을 때와 건너뛰는 글자를 찾을 때 같이 쓴다
2. git 글자는 대소문자를 가리지 않는다
3. 새 레포를 만들며 바로 올리는 gh 명령도 push로 센다. `--push` 옵션 전체를 세지 않는다(실제 명령에서 push가 아닌 것이 244개 더 막힌다)
4. 「환경 비우기」에 셋을 더한다: 변수 하나의 이름이 아니라 앞 글자만 적은 `GIT` · `GIT_`(이름 무늬로 지우는 것) · 환경을 비우는 exec · 이어받지 않는 환경을 통째로 넘기는 `env={…}`. `env=` 전체는 세지 않는다(25개 더 막힌다)
5. 종류 둘을 더한다: 설정 파일 불러오기(`include.path` · `includeIf.*.path`) · 다른 터미널에 글자 넣기(tmux · screen)
6. 경로 계약 파일을 못 읽을 때도 `names_push`로 본다
7. 알림 둘에 한 줄을 더한다: 제목이나 경로처럼 파일로 못 넘기는 글자면 낱말을 바꾼다

참고 사본: 임시 폴더의 V5. 정규식은 여기서 보면 된다.

고치지 않는 것: 커밋 작성자의 이름과 메일 · 병합하며 고친 줄 · 다른 컴퓨터나 컨테이너. 이미 적은 남는 구멍이다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 구현 세션: rev1~rev5 모두 기대와 다름 0
- 검증 세션: rev1~rev5 · 장면 95줄 · 749개 · gh 글 312건. 전체 비교는 다시 돌리지 않는다(막는 쪽으로만 바뀌어 새는 수가 늘 수 없다)
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- step 10의 금지사항과 같다
