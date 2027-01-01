# 미지의 영어 (未知의 English)

넷이서 **매일 스픽, 한 주에 교환일기 두 번과 프리톡 한 번, 한 달에 원서 여덟 장**을 함께 하는 작은 앱.

- 화면: `index.html` 하나 (GitHub Pages) — https://ppmj789.github.io/english-together/ (`master` 에 올리면 바로 반영)
- 백엔드: 미지의 서재(read-together)와 같은 Supabase 프로젝트의 `eng_*` 테이블. 로그인 없음
- DB 마이그레이션: 처음 것은 **read-together 저장소** `supabase/migrations/20261116120000_eng_study.sql`, `eng_log` 는 이 저장소 `db/20270101_eng_log.sql`
- 실제 앱 주소가 아닌 곳에서 열면 샘플 자료만 씀(진짜 기록에 닿지 않음)

## 화면
- **오늘:** 네잎클로버의 내 잎을 누르면 스픽 체크. 패스권은 한 주 1장. 지난 기록은 `달력`
- **이번 주:** 숏폼 영상 하나를 보고 거기 나온 표현으로 교환일기 두 번(아무 날이나)과 프리톡 주제. 일요일까지
- **이 달:** 《오즈의 마법사》 1월 1~8장, 2월 9~16장, 3월 17~24장. 읽은 장 번호를 누름. 단어는 함께 공유
- **AI로 단어 추가:** 챗GPT 등이 `?me=Jamie&w=fast_asleep:깊이_잠든,gaunt:몹시_야윈` 링크를 만들어 주면, 눌러서 확인 후 올림. AI에게 보낼 말은 단어장 아래에서 복사(`aiText`)
- **책 앱에서 단어 보내기:** `?t=공유한 글` 로 열면 고른 단어만 남겨 확인 창을 띄움(`sharedWord`). 아이폰은 단축어, 안드로이드는 홈 화면에 설치한 앱의 공유 대상(`manifest.json` 의 `share_target`)
- **한 주의 영상과 표현:** 피클이 미리 정한 것(`agent-guide.txt` 가 피클이 읽는 지침, 방법이 바뀌면 그 글의 버전도 올림) → 멤버 제안(먼저 온 순서로 매주 하나) → 둘 다 없으면 표현 없이 자유 주제(`FREE`). 2027-01-04 주부터이고 그 전 주는 `PROMPTS` 의 표현 두 개

## 기록
- `eng_check` 스픽·패스권, `eng_watch` 영상, `eng_log` 일기·프리톡·제안·단어·읽은 장(`kind` 로 구분, 내용은 `data`)
- 사람은 index.html 의 `PEOPLE` 에 고정

## 삭제 예정: 지난 영상
2027년 1월 3일(일)까지만 보임(`VIDEO_LAST`). 그 뒤에 영상 창 코드, `VIDEO_SETS`, `scripts/weekly_videos.py` 를 지우면 됨.
매주 영상을 넣던 GitHub Actions 는 이미 뺌. `eng_watch` 의 지난 기록은 그대로 둠.
