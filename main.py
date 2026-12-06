import csv
from itertools import islice
from ast import literal_eval

def get_tags(game):
    # csv파일에서 읽은 태그 문자열을 dictionary로 변환
    try:
        tags = literal_eval(game["tags"])
    except (ValueError, SyntaxError):
        # 빈 값이나 해석할 수 없는 값이 들어올 경우 빈 집합 반환
        return set()
    #dictionary를 집합으로 바꾸면 key인 tag 이름만 남음
    return set(tags) if isinstance(tags, dict) else set()


def recommend(selected):    
    selected_tags = get_tags(selected)
    if not selected_tags:
        return []

    scored_games = []
    with open("games_march2025_cleaned.csv", encoding="utf-8-sig", newline="") as f:
        # 검색 목록에서 고른 게임을 기준으로 csv 파일 전체와 비교한다
        for game in csv.DictReader(f):
            # 선택한 게임 제외
            if game["appid"] == selected["appid"]:
                continue

            tags = get_tags(game)
            shared = selected_tags & tags   # 교집합
            if shared:
                # score 계산: 공통 태그 수 / (선택한 게임 태그 수 + 비교 게임 태그 수 - 공통 태그 수)
                score = len(shared) / len(selected_tags | tags)
                scored_games.append((score, game["name"], shared))

    # score를 기준으로 내림차순 정렬 후 상위 5개 반환
    scored_games.sort(key=lambda item: item[0], reverse=True)
    return scored_games[:5]

# 앞뒤 공백 제거 후 소문자로 변환하여 검색
keyword = input("재밌게 한 게임의 제목을 입력해주세요: ").strip().casefold()

if not keyword:
    print("게임 제목을 입력해 주세요.")
else:
    with open("games_march2025_cleaned.csv", encoding="utf-8-sig", newline="") as f:
        games = csv.DictReader(f)

        # 검색어가 포함된 게임을 csv에서 최대 10개까지 결과를 가져옴
        matches = (
            game for game in games
            if keyword in game["name"].casefold()
        )
        results = list(islice(matches, 10))

    if results:
        for number, game in enumerate(results, start=1):
            print(f"{number}. {game['name']}")

        # 목록을 보여주고 번호를 입력받는다  
        choice = input("게임의 번호를 입력해주세요: ").strip()

        if not choice.isdecimal() or not 1 <= int(choice) <= len(results):
            print("목록에 있는 번호를 입력해 주세요.")
        else:
            # 화면의 번호는 1부터, list의 index는 0부터 시작
            selected = results[int(choice) - 1]
            print(f"\n{selected['name']}과 비슷한 게임")

            recommendations = recommend(selected)
            if not recommendations:
                print("공통 태그가 있는 게임을 찾지 못했어요.")

            for score, name, shared in recommendations:
                common_tags = ", ".join(sorted(shared))
                # score의 소수점을 제거하고 퍼센트로 표시
                print(f"- {name} ({score:.0%}) | 공통 태그: {common_tags}")
    else:
        print("검색 결과가 없습니다.")