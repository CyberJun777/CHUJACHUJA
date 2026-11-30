---
name: 신양愛소리 v2
description: 추자도 신양2리의 바다 소리와 뱃길을 흰 바탕과 파랑 하나로 보여 주는 휴대폰 화면
colors:
  bg: "#FFFFFF"
  tint: "#F1F5FF"
  line: "#E2E8F3"
  ink: "#0E1A33"
  ink-2: "#3D4A66"
  muted: "#5F6B85"
  blue: "#1D4FD7"
  blue-deep: "#163A9E"
  red: "#C8281E"
  red-tint: "#FDEFEC"
  amber: "#8F5200"
  amber-tint: "#FFF4DD"
  sea: "#E4ECFF"
  shore: "#5B7DD6"
  road: "#8792AB"
typography:
  answer:
    fontFamily: "NanumSquareRound, Apple SD Gothic Neo, Noto Sans KR, sans-serif"
    fontSize: "30px"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.04em"
  title:
    fontFamily: "NanumSquareRound, sans-serif"
    fontSize: "23px"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "-0.03em"
  lead:
    fontFamily: "NanumSquareRound, sans-serif"
    fontSize: "19px"
    fontWeight: 700
    lineHeight: 1.35
  body:
    fontFamily: "NanumSquareRound, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.6
    letterSpacing: "-0.01em"
  small:
    fontFamily: "NanumSquareRound, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
  caption:
    fontFamily: "NanumSquareRound, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  md: "14px"
  pill: "999px"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "24px"
  s6: "36px"
components:
  button-primary:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.bg}"
    rounded: "{rounded.pill}"
    height: "46px"
    padding: "0 20px"
  button-primary-active:
    backgroundColor: "{colors.blue-deep}"
  button-line:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.blue}"
    rounded: "{rounded.pill}"
    height: "46px"
  segment-on:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.bg}"
    rounded: "{rounded.pill}"
    height: "46px"
  pill-sailing:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.bg}"
    rounded: "{rounded.pill}"
  pill-closed:
    backgroundColor: "{colors.red}"
    textColor: "{colors.bg}"
    rounded: "{rounded.pill}"
  verdict:
    backgroundColor: "{colors.tint}"
    rounded: "{rounded.md}"
    padding: "24px 20px"
  verdict-closed:
    backgroundColor: "{colors.red-tint}"
---

# Design System: 신양愛소리 v2

## Overview

선착장에서 한 손으로 여는 화면이다. 맨 위에는 숫자가 아니라 답이 되는 문장("오늘은 송림블루오션만 다닙니다")이 가장 크게 온다. 흰 바탕에 파랑 하나만 쓰고, 상자를 쌓는 대신 여백과 가는 선으로 나눈다. 꾸밈은 지금 파고와 바람에 따라 움직이는 물결 한 줄뿐이다. 다크 모드는 없다(휴대폰이 어두운 모드여도 흰 바탕).

토큰의 원본은 `src/tokens.css`이고, 이 문서의 머리말은 그 값을 옮겨 적은 것이다. 값이 다르면 `tokens.css`가 맞다.

## Colors

### Primary
- **blue `#1D4FD7`**: 단추, 고른 탭, 운항 꼬리표, 지도의 신양2리 표시점. 한 화면에서 파랑으로 채운 단추는 하나만 둔다.
- **blue-deep `#163A9E`**: 눌렀을 때.

### Neutral
- **bg `#FFFFFF`**, **tint `#F1F5FF`**(판정 칸과 고르는 띠의 바탕), **line `#E2E8F3`**(구분선).
- **ink `#0E1A33`**(본문), **ink-2 `#3D4A66`**(보조 문장), **muted `#5F6B85`**(출처·단위). 모두 남색 기운이 도는 회색이다.

### 뜻이 있는 색
- **red `#C8281E`**: 결항이라는 사실과 해상 특보에만. 확률 숫자에는 쓰지 않는다.
- **amber `#8F5200`**: 주의(결항 확률 15% 이상, 거친 바다, 일부 운항)와 지난 자료 안내에만.

### Named Rules
- **빨강은 결항뿐.** 강조하고 싶다고 빨강을 쓰지 않는다.
- **색 혼자 말하지 않는다.** 상태에는 늘 글자("운항", "결항", "휴항")가 붙는다.

## Typography

나눔스퀘어라운드 한 벌만 쓴다(Regular 400, Bold 700). 둥근 획이 부드러운 인상을 준다. 글꼴 파일은 `fonts/`에 있고 화면 파일 안에 담겨 인터넷 없이도 같은 글꼴로 보인다(SIL OFL 1.1). 愛 한 글자는 내장한 `Sinyang Hanja`가 맡는다. 숫자는 `tabular-nums`로 자리 폭을 맞춘다.

### Hierarchy
- **answer 30/굵게**: 화면마다 하나, 답이 되는 문장.
- **title 23/굵게**: 화면 이름.
- **lead 19/굵게**: 묶음 제목, 항목 이름.
- **body 17**, **small 16**, **caption 15**(출처, 꼬리표, 탭 이름). 15px보다 작은 글자는 사진 위 번호(13px)뿐이다. 크기는 모두 rem으로 적는다.

### Named Rules
- **문장이 숫자보다 크다.** 확률 숫자는 판정 문장 아래에 근거로 둔다.

## Layout

폭 460px까지의 한 줄. 좌우 여백 20px, 묶음 사이 36px, 묶음 안 12px. 넓은 화면에서도 같은 폭으로 가운데에 둔다. 아래에 탭 4개(홈, 소리 지도, 뱃길, 관광지)가 고정된다. 누르는 곳은 높이 46px 이상.

## Elevation & Depth

그림자는 화면 위에 떠 있는 것(소리 끄기 단추와 알림 한 줄)에만 쓴다(`--float`). 지도 단추는 지도 아래에 테두리로 둔다. 나머지는 평평하다.

## Shapes

면·사진·지도는 14px, 단추·꼬리표·고르는 띠는 알약 모양. 지도 표시점은 원이고, 추정 위치는 점선 테두리다. 가까이 붙은 표시점은 화면에서만 조금 벌려 그리고, "전체" 범위에서는 번호 없는 점으로 줄인다.

## Components

### Buttons
`.btn`(파랑 채움), `.btn.line`(파랑 테두리), `.link`(글자만). 높이 46px, 글자 17px/700. 이름은 일어나는 일을 그대로 쓴다("카카오맵 길찾기", "지도에서 보기").

### 고르는 띠 `.seg`
옅은 파랑 바탕의 알약 안에서 고른 것만 파랑으로 채운다. 지도 범위 4개, 배 2척, 관광지 지역 4개. 높이 46px.

### 꼬리표 `.pill`
운항·운항 중(파랑 채움), 출항 전(옅은 파랑), 일부 운항(호박색), 결항(빨강 채움), 휴항·운항 마침·시각 지남(회색 글자). 지난 날 자료에는 실시간 꼬리표를 달지 않는다.

### 줄 목록 `.rows`
위아래 가는 선으로만 나눈다. 왼쪽에 이름과 설명, 오른쪽 끝에 상태나 숫자.

### 판정 칸 `.verdict`
뱃길 화면에 하나. 옅은 파랑 면에 판정 문장, 확률 막대, 근거, 조언 순서. 결항이면 옅은 빨강, 거친 바다면 옅은 호박색. 바로 아래에 선사 전화와 홈페이지 단추가 온다.

### 물결 `.wave`
홈에 한 줄. 파고가 높을수록 크게, 바람이 셀수록 촘촘하고 빠르게 흐른다. 움직임 줄이기 설정이면 멈춘다.

### Navigation
아래 탭 4개. 고른 탭은 파랑과 굵은 글자. 상세 화면은 위 왼쪽 "‹ 관광지"로 돌아가고, 보던 자리로 돌아온다. 화면이 바뀌면 제목으로 초점이 옮겨 가고 문서 제목도 바뀐다.

### 알림 한 줄 `#toast`
"새로 받기"를 눌렀을 때 결과를 탭 위에 한 줄로 알린다. 4초 뒤 사라진다.

## Do's and Don'ts

### Do:
- 답을 문장으로 먼저 쓴다.
- 모르는 것은 모른다고 쓴다("운항 자료를 아직 받지 못했습니다").
- 사진이 없으면 번호 원을 둔다. 사진 자리를 회색 상자로 채우지 않는다.
- 출처는 화면 끝에 작은 글씨로 밝힌다.

### Don't:
- 상자 안에 상자를 넣지 않는다.
- 파랑 말고 다른 포인트 색을 들이지 않는다.
- 그라데이션 글자, 유리 효과, 장식용 그림자를 쓰지 않는다.
- 제목 위에 작은 머리말 글자를 얹지 않는다.
- 이모지나 특수 문자를 아이콘으로 쓰지 않는다. 아이콘은 선 굵기 1.8의 SVG다.
