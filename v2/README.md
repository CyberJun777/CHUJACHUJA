# 신양愛소리 v2

v1(저장소 루트의 `결항앱/`, `신양애소리.html`)을 미니멀한 디자인으로 처음부터 다시 만든 판이다. 자료와 확률 계산식은 v1과 같고, 화면과 문구만 새로 썼다.

- `신양애소리_v2.html`: 혼자 열리는 파일. 휴대폰이나 PC 브라우저에서 바로 연다.
- `신양애소리_v2.apk`: 안드로이드 설치 파일. 패키지 이름이 `kr.sinyang.sori.v2`라 v1과 나란히 설치된다.
- `PRODUCT.md`: 누가 왜 쓰는지, 지켜야 할 약속. (impeccable init)
- `SHAPE.md`: 화면 구성 브리프. (impeccable shape)
- `DESIGN.md`, `.impeccable/design.json`: 디자인 규칙. (impeccable document)
- `src/tokens.css`: 색·글자·간격 토큰. (impeccable extract) `src/app.css`, `src/body.html`, `src/app.js`가 화면이다.
- `content.py`: 장소 문구. 사실과 출처는 `../결항앱/places_extra.py` 그대로.

## 다시 만들기

    python3 build.py        # 신양애소리_v2.html, dist/artifact.html
    android/build.sh        # APK (도구 준비는 ../안드로이드앱/빌드소스/README.md)

자료는 `../결항앱/data.json`과 `../data/live.json`(더 새것) 에서 읽는다. 앱은 열릴 때 저장소의 `data/live.json`을 받아 그 자리에서 다시 그린다.

## v1과 달라진 점

- 홈 맨 위에 오늘 운항 여부를 문장으로 쓴다.
- 아래 탭이 홈, 소리 지도, 뱃길, 관광지다. 이용 안내는 홈 위쪽에서 연다.
- 관광지는 목록과 상세 화면으로 나눴다.
- 확률의 근거(산점도, 맞춘 비율 표, 달별 통제)는 "확률은 이렇게 냅니다"에 접어 두었다.
- 지도 표시점을 파랑 한 색으로 줄였다(신양2리는 채움, 다른 곳은 테두리, 추정 위치는 점선).
- 바다 소리는 현재 파고·바람 값으로 만들고, 녹음이 아님을 밝힌다.
- 새 자료를 받으면 화면을 다시 열지 않고 그 자리에서 바꾼다.

## 확인하지 못한 것

실제 휴대폰 설치, 위치 권한 창, 외부 링크 열기는 확인하지 못했다. 데스크톱 크롬(390×844)으로 화면과 동작을 확인했다.
