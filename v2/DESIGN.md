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
  shore: "#8FA8E6"
  road: "#D3DAE8"
typography:
  answer:
    fontFamily: "Gothic A1, Apple SD Gothic Neo, Noto Sans KR, sans-serif"
    fontSize: "30px"
    fontWeight: 800
    lineHeight: 1.25
    letterSpacing: "-0.04em"
  title:
    fontFamily: "Gothic A1, sans-serif"
    fontSize: "22px"
    fontWeight: 800
    lineHeight: 1.3
    letterSpacing: "-0.03em"
  lead:
    fontFamily: "Gothic A1, sans-serif"
    fontSize: "18px"
    fontWeight: 700
    lineHeight: 1.35
  body:
    fontFamily: "Gothic A1, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.6
    letterSpacing: "-0.01em"
  small:
    fontFamily: "Gothic A1, sans-serif"
    fontSize: "14.5px"
    fontWeight: 400
    lineHeight: 1.5
  caption:
    fontFamily: "Gothic A1, sans-serif"
    fontSize: "13px"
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
    height: "40px"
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
- **red `#C8281E`**: 결항, 통제, 해상 특보에만.
- **amber `#8F5200`**: 주의(확률 15~40%), 지난 자료 안내에만.

### Named Rules
- **빨강은 결항뿐.** 강조하고 싶다고 빨강을 쓰지 않는다.
- **색 혼자 말하지 않는다.** 상태에는 늘 글자("운항", "통제", "휴항")가 붙는다.

## Typography

Gothic A1 한 벌만 쓴다(400·500·600·700·800). 愛 한 글자는 내장한 `Sinyang Hanja`가 맡는다. 숫자는 `tabular-nums`로 자리 폭을 맞춘다.

### Hierarchy
- **answer 30/800**: 화면마다 하나, 답이 되는 문장.
- **title 22/800**: 화면 이름.
- **lead 18/700**: 묶음 제목, 항목 이름.
- **body 16**, **small 14.5**, **caption 13**. 13px보다 작은 글자는 탭 이름(12.5px)뿐이다.

### Named Rules
- **문장이 숫자보다 크다.** 확률 숫자는 판정 문장 아래에 근거로 둔다.

## Layout

폭 460px까지의 한 줄. 좌우 여백 20px, 묶음 사이 36px, 묶음 안 12px. 넓은 화면에서도 같은 폭으로 가운데에 둔다. 아래에 탭 4개(홈, 소리 지도, 뱃길, 관광지)가 고정된다. 누르는 곳은 높이 46px 이상.

## Elevation & Depth

그림자는 지도 위에 뜬 "내 위치" 단추 하나에만 쓴다(`0 2px 10px rgba(14,26,51,.16)`). 나머지는 평평하다.

## Shapes

면·사진·지도는 14px, 단추·꼬리표·고르는 띠는 알약 모양. 지도 표시점은 원이고, 추정 위치는 점선 테두리다.

## Components

### Buttons
`.btn`(파랑 채움), `.btn.line`(파랑 테두리), `.link`(글자만). 높이 46px, 글자 16px/700. 이름은 일어나는 일을 그대로 쓴다("카카오맵 길찾기", "지도에서 보기").

### 고르는 띠 `.seg`
옅은 파랑 바탕의 알약 안에서 고른 것만 파랑으로 채운다. 지도 범위 4개, 배 2척.

### 꼬리표 `.pill`
운항(파랑 채움), 운항 중(옅은 파랑), 일부 운항(호박색), 통제(빨강 채움), 휴항·출항 전(회색 글자).

### 줄 목록 `.rows`
위아래 가는 선으로만 나눈다. 왼쪽에 이름과 설명, 오른쪽 끝에 상태나 숫자.

### 판정 칸 `.verdict`
뱃길 화면에 하나. 옅은 파랑 면에 판정 문장, 확률 막대, 근거, 조언 순서. 결항이면 옅은 빨강, 거친 바다면 옅은 호박색.

### 물결 `.wave`
홈에 한 줄. 파고가 높을수록 크게, 바람이 셀수록 촘촘하고 빠르게 흐른다. 움직임 줄이기 설정이면 멈춘다.

### Navigation
아래 탭 4개. 고른 탭은 파랑과 굵은 글자. 상세 화면은 위 왼쪽 "‹ 관광지"로 돌아간다.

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
