import csv
from ast import literal_eval
from itertools import islice

CSV_FILE = "games_march2025_cleaned.csv"


def get_tags(game):
    # 태그 문자열을 딕셔너리로 변환하고, 키인 태그 이름만 가져온다.
    try:
        tags = literal_eval(game["tags"])
    except (ValueError, SyntaxError):
        return set()

    return set(tags) if isinstance(tags, dict) else set()


def choose_games():
    selected = []

    while len(selected) < 3:
        if selected:
            prompt = "추가할 게임의 제목을 입력해주세요 (Enter로 선택 완료): "
        else:
            prompt = "재밌게 한 게임의 제목을 입력해주세요: "

        keyword = input(prompt).strip().casefold()
        if not keyword:
            break

        with open(CSV_FILE, encoding="utf-8-sig", newline="") as f:
            games = csv.DictReader(f)

            # 제목에 검색어가 포함된 게임을 최대 10개 가져온다.
            matches = (
                game for game in games
                if keyword in game["name"].casefold()
            )
            results = list(islice(matches, 10))

        if not results:
            print("검색 결과가 없습니다.")
            continue

        for number, game in enumerate(results, start=1):
            print(f"{number}. {game['name']}")

        # 목록을 모두 출력한 뒤 번호를 한 번 입력받는다.
        choice = input("게임의 번호를 입력해주세요: ").strip()
        if not choice.isdecimal() or not 1 <= int(choice) <= len(results):
            print("목록에 있는 번호를 입력해 주세요.")
            continue

        # 화면의 번호는 1부터, 리스트 인덱스는 0부터 시작한다.
        game = results[int(choice) - 1]
        if any(game["appid"] == item["appid"] for item in selected):
            print("이미 선택한 게임이에요.")
            continue

        if not get_tags(game):
            print("이 게임은 태그 정보가 없어요. 다른 게임을 골라 주세요.")
            continue

        selected.append(game)
        names = ", ".join(item["name"] for item in selected)
        print(f"선택한 게임: {names}")

    return selected


def recommend(selected):
    selected_ids = {game["appid"] for game in selected}
    selected_tags = [get_tags(game) for game in selected]
    scored_games = []

    with open(CSV_FILE, encoding="utf-8-sig", newline="") as f:
        for game in csv.DictReader(f):
            # 사용자가 선택한 게임은 모두 추천 목록에서 제외한다.
            if game["appid"] in selected_ids:
                continue

            tags = get_tags(game)
            shared_tags = set()
            total_score = 0

            for reference_tags in selected_tags:
                shared = reference_tags & tags
                shared_tags.update(shared)

                # 자카드 유사도 = 공통 태그 수 / 전체 고유 태그 수
                total_score += len(shared) / len(reference_tags | tags)

            if shared_tags:
                # 선택한 게임 각각과의 유사도를 평균 낸다.
                score = total_score / len(selected_tags)
                scored_games.append((score, game["name"], shared_tags))

    # 유사도가 높은 게임부터 최대 5개를 반환한다.
    scored_games.sort(key=lambda item: item[0], reverse=True)
    return scored_games[:5]


def main():
    selected = choose_games()

    if not selected:
        print("선택한 게임이 없습니다.")
        return

    print("\n비슷한 게임을 찾는 중...")
    recommendations = recommend(selected)

    if not recommendations:
        print("공통 태그가 있는 게임을 찾지 못했어요.")
        return

    print("\n추천 게임")
    for score, name, shared in recommendations:
        common_tags = ", ".join(sorted(shared))
        print(f"- {name} ({score:.0%}) | 공통 태그: {common_tags}")


if __name__ == "__main__":
    main()