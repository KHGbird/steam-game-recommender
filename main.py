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

        print("0. 다른 키워드로 다시 검색")
        choice = input("선택할 번호를 입력해주세요: ").strip()

        if choice == "0":
            #while 루프의 처음으로 돌아가서 다른 키워드로 검색하도록 한다.
            continue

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


def choose_min_rating():
    while True:
        value = input("최소 긍정 평가율 0~100 (Enter로 건너뛰기): ").strip()

        if not value:
            # 빈 입력은 조건을 적용하지 않는다.
            return None

        if value.isdecimal() and 0 <= int(value) <= 100:
            return int(value)

        print("0부터 100 사이의 정수를 입력해 주세요.")


def get_rating(game):
    # CSV에 저장된 전체 긍정 평가율을 읽는다.
    rating = game["pct_pos_total"].strip()
    review_count = game["num_reviews_total"].strip()

    # 긍정 평가율이 없거나 리뷰 수가 0이면 정보 없음으로 처리한다.
    if not review_count.isdecimal() or int(review_count) == 0:
        return None

    if rating.isdecimal() and 0 <= int(rating) <= 100:
        return int(rating)

    return None


def recommend(selected, min_rating):
    selected_ids = {game["appid"] for game in selected}
    selected_tags = [get_tags(game) for game in selected]
    scored_games = []

    with open(CSV_FILE, encoding="utf-8-sig", newline="") as f:
        for game in csv.DictReader(f):
            # 사용자가 선택한 게임은 모두 추천 목록에서 제외한다.
            if game["appid"] in selected_ids:
                continue

            rating = get_rating(game)
            # 필터를 지정했으면 평가율이 없거나 기준보다 낮은 후보를 제외한다.
            if min_rating is not None and (rating is None or rating < min_rating):
                continue

            tags = get_tags(game)
            shared_tags = set()
            total_score = 0

            for reference_tags in selected_tags:
                shared = reference_tags & tags
                # 선택한 게임 중 하나라도 공유하는 태크를 추천 이유에 포함한다.
                shared_tags.update(shared)

                # 유사도 = 공통 태그 수 / 전체 고유 태그 수
                total_score += len(shared) / len(reference_tags | tags)

            if shared_tags:
                # 선택한 게임 각각과의 유사도를 평균 낸다.
                score = total_score / len(selected_tags)
                scored_games.append((score, game["name"], shared_tags, rating))

    scored_games.sort(key=lambda item: item[0], reverse=True)
    return scored_games[:5]


def main():
    selected = choose_games()
    if not selected:
        print("선택한 게임이 없습니다.")
        return

    min_rating = choose_min_rating()

    print("\n추천 게임을 찾는 중...")
    recommendations = recommend(selected, min_rating)
    if not recommendations:
        print("조건에 맞는 추천 게임을 찾지 못했어요.")
        return

    print("\n추천 게임")
    for score, name, shared, rating in recommendations:
        common_tags = ", ".join(sorted(shared))
        rating_text = f"{rating}%" if rating is not None else "정보 없음"

        print(f"- {name} | 유사율 {score:.0%} | 긍정 평가율 {rating_text}")
        print(f"  공통 태그: {common_tags}")


if __name__ == "__main__":
    main()