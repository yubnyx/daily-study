<div align="center">

<img src="icon.png" width="88" alt="매일공부 아이콘">

# 매일공부

**면접 주제, 코딩 테스트, 보안을 하루 조금씩 공부하는 웹페이지**

[![배포](https://github.com/yubnyx/daily-study/actions/workflows/daily.yml/badge.svg)](https://github.com/yubnyx/daily-study/actions/workflows/daily.yml)

### [yubnyx.github.io/daily-study](https://yubnyx.github.io/daily-study/)

설치나 가입 없이 컴퓨터와 휴대폰에서 바로 열립니다.

</div>

![컴퓨터에서 본 오늘 화면](docs/desktop.png)

## 휴대폰에서는

화면 폭에 맞춰 메뉴가 아래로 내려오고 버튼이 커집니다.

![휴대폰에서 본 오늘, 코테, 해킹, 면접 주제 화면](docs/phone.png)

브라우저 메뉴에서 **홈 화면에 추가**를 누르면 앱처럼 쓸 수 있습니다.

## 무엇을 공부하나요

| 메뉴 | 내용 |
|---|---|
| **오늘** | 그날 할 일을 골라 주고, 아래에 보안 뉴스를 보여 줍니다 |
| **코테** | 파이썬 18문제. 문제 정리부터 코드까지 다섯 단계로 나눠 풉니다 |
| **해킹** | 49단원. 웹과 AI 해킹, 로그와 탐지, 클라우드, 레드팀 입문을 먼저 하고 리버싱, 시스템 해킹, 악성코드 분석 준비로 깊어집니다. 마친 단원은 1, 3, 7, 14, 30일 간격으로 복습에 나옵니다 |
| **자격증** | 하나를 고르면 준비할 일이 오늘 화면에 추가됩니다. Splunk Power User에는 영어 용어 카드 50개가 있습니다 |
| **면접 주제** | 42개. 개념, 퀴즈, 답하기 순서로 공부하고 게임칩 카드를 모읍니다 |
| **기록** | 공부한 날, 모은 카드, 내가 쓴 답변, 백업 |

해킹 강의와 실습은 [PortSwigger Web Security Academy](https://portswigger.net/web-security)와 [드림핵](https://dreamhack.io/), flaws.cloud, TryHackMe 같은 연습 사이트와 공식 문서로 연결됩니다. 실습 사이트나 허락받은 대상에서만 연습하세요.

## 기록은 어디에 저장되나요

쓰고 있는 브라우저 안에만 저장되고 서버로 보내지 않습니다. 그래서 컴퓨터와 휴대폰의 기록은 따로입니다. 옮기려면 **기록 > 백업 내려받기**로 받은 파일을 다른 기기에서 불러오세요. 그 기기에 있던 기록은 백업 내용으로 바뀝니다.

## 어떻게 만들었나요

- 화면은 `index.html` 파일 하나입니다. 프레임워크도 빌드 과정도 없습니다.
- `news.py`가 매일 아침 보안 뉴스의 제목과 링크만 `news.json`에 모읍니다.
- GitHub Actions가 뉴스를 갱신하고 GitHub Pages에 올립니다.

내 컴퓨터에서 열기:

```bash
git clone https://github.com/yubnyx/daily-study.git
cd daily-study
python3 -m http.server 8000   # http://localhost:8000
```

주소 끝에 `#test`를 붙이면 자가 점검이 실행됩니다.

## 출처

- 뉴스 기사의 권리는 각 매체에 있습니다.
- 글꼴: Pretendard, Roboto Mono (SIL Open Font License)
