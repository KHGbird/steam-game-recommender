# steam-game-recommender

# Steam 게임 추천기

재미있게 플레이한 게임을 입력하면, Steam 게임 데이터의 태그를 비교해
비슷한 게임을 최대 5개 추천하는 파이썬 프로그램입니다.

## 주요 기능

- 게임 제목의 일부를 입력하면 검색 결과를 최대 10개 표시합니다.
- 검색 결과에서 번호를 입력해 추천 기준 게임을 선택할 수 있습니다.
- 태그 유사도가 높은 게임부터 최대 5개를 추천합니다.
- 각 추천 게임의 유사율과 공통 태그를 표시합니다.

## 실행 방법

1. Python 3을 준비합니다. 추가 패키지 설치는 필요하지 않습니다.
2. [Kaggle의 Steam Games Dataset 2025](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset)에서 `games_march2025_cleaned.csv`를 다운로드합니다.
3. CSV 파일을 `main.py`와 같은 폴더에 둡니다.
4. 해당 폴더에서 아래 명령을 실행합니다. VS Code에서는 `main.py`를 열고 오른쪽 위의 ▶ 버튼으로 실행할 수도 있습니다.

   ```bash
   python main.py
   ```

5. 게임 제목을 입력하고, 검색 결과에서 원하는 게임의 번호를 입력합니다.

## 시연

## 추천 기준

두 게임의 태그를 집합으로 만들고 자카드 유사도를 계산합니다.

**유사도 = 공통 태그 수 ÷ 두 게임의 전체 고유 태그 수**

예를 들어 공통 태그가 3개이고 전체 고유 태그가 5개라면 유사율은 60%입니다.
선택한 게임은 Steam 게임 ID를 기준으로 추천 목록에서 제외합니다.

## 데이터 출처

- Artemiy Ermilov · Assol Kubaeva · Артем Поспелов · Arina Nevolina, [Steam Games Dataset 2025](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset), 2025년 3월 정제본

## 라이선스

프로젝트 소스 코드는 [MIT License](LICENSE)를 따릅니다.