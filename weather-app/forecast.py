import requests

from datetime import datetime


# 代表的な天気コードの対応表
WEATHER_NAMES = {
    "100": "晴れ",
    "101": "晴れ時々曇り",
    "102": "晴れ一時雨",
    "103": "晴れ時々雨",
    "104": "晴れ一時雪",
    "105": "晴れ時々雪",
    "110": "晴れ後時々曇り",
    "111": "晴れ後曇り",
    "112": "晴れ後一時雨",
    "113": "晴れ後時々雨",
    "114": "晴れ後雨",
    "115": "晴れ後一時雪",
    "116": "晴れ後時々雪",
    "117": "晴れ後雪",
    "200": "曇り",
    "201": "曇り時々晴れ",
    "202": "曇り一時雨",
    "203": "曇り時々雨",
    "204": "曇り一時雪",
    "205": "曇り時々雪",
    "210": "曇り後時々晴れ",
    "211": "曇り後晴れ",
    "212": "曇り後一時雨",
    "213": "曇り後時々雨",
    "214": "曇り後雨",
    "215": "曇り後一時雪",
    "216": "曇り後時々雪",
    "217": "曇り後雪",
    "300": "雨",
    "301": "雨時々晴れ",
    "302": "雨時々止む",
    "303": "雨時々雪",
    "311": "雨後晴れ",
    "313": "雨後曇り",
    "400": "雪",
    "401": "雪時々晴れ",
    "402": "雪時々止む",
    "403": "雪時々雨",
    "411": "雪後晴れ",
    "413": "雪後曇り",
    "414": "雪後雨"
}


def get_weather_name(code):

    return WEATHER_NAMES.get(
        str(code),
        f"天気コード {code}"
    )


def get_forecast(area_code):

    url = (
        "https://www.jma.go.jp/"
        "bosai/forecast/data/forecast/"
        f"{area_code}.json"
    )

    response = requests.get(url, timeout=10)
    response.raise_for_status()

    data = response.json()

    forecasts = {}

    # 日付ごとのデータを作成
    def get_day(date):

        date = date[:10]

        if date not in forecasts:

            forecasts[date] = {
                "date": date,
                "weather_code": "",
                "weather": "",
                "pop": "--",
                "min_temp": "--",
                "max_temp": "--",
                "pop_type": "",
                "weather_area": "",
                "temp_area": ""
            }

        return forecasts[date]

    # ===================================
    # 週間天気予報
    # ===================================

    for report in data[1:]:

        for series in report["timeSeries"]:

            dates = series["timeDefines"]
            areas = series["areas"]

            if not areas:
                continue

            area = areas[0]

            # 天気コード
            if "weatherCodes" in area:

                for date, code in zip(
                    dates,
                    area["weatherCodes"]
                ):

                    day = get_day(date)

                    day["weather_code"] = code
                    day["weather"] = get_weather_name(code)
                    day["weather_area"] = area["area"]["name"]

            # 降水確率
            if "pops" in area:

                for date, pop in zip(
                    dates,
                    area["pops"]
                ):

                    if pop != "":

                        day = get_day(date)
                        day["pop"] = pop
                        day["pop_type"] = "日別"

            # 最低気温
            if "tempsMin" in area:

                for date, temp in zip(
                    dates,
                    area["tempsMin"]
                ):

                    if temp != "":

                        day = get_day(date)
                        day["min_temp"] = temp
                        day["temp_area"] = area["area"]["name"]

            # 最高気温
            if "tempsMax" in area:

                for date, temp in zip(
                    dates,
                    area["tempsMax"]
                ):

                    if temp != "":

                        day = get_day(date)
                        day["max_temp"] = temp
                        day["temp_area"] = area["area"]["name"]

    # ===================================
    # 短期天気予報
    # ===================================

    short = data[0]["timeSeries"]

    for series in short:

        dates = series["timeDefines"]
        areas = series["areas"]

        if not areas:
            continue

        area = areas[0]

        # 詳細な天気名称
        if "weathers" in area:

            for date, weather, code in zip(
                dates,
                area["weathers"],
                area["weatherCodes"]
            ):

                day = get_day(date)

                day["weather"] = weather.replace("　", " ")
                day["weather_code"] = code
                day["weather_area"] = area["area"]["name"]

        # 時間帯別の降水確率
        if "pops" in area:

            daily_pops = {}

            for date, pop in zip(
                dates,
                area["pops"]
            ):

                if pop != "":

                    day = date[:10]

                    daily_pops.setdefault(
                        day, []
                    ).append(int(pop))

            for date, pops in daily_pops.items():

                day = get_day(date)

                if day["pop"] == "--":

                    day["pop"] = str(max(pops))
                    day["pop_type"] = "時間帯別最大"

        # 短期予報の気温
        if "temps" in area:

            for date, temp in zip(
                dates,
                area["temps"]
            ):

                if temp == "":
                    continue

                day = get_day(date)

                time = datetime.fromisoformat(date)

                # 朝の最低気温
                if time.hour == 0:

                    day["min_temp"] = temp
                    day["temp_area"] = area["area"]["name"]

                # 日中の最高気温
                elif time.hour == 9:

                    day["max_temp"] = temp
                    day["temp_area"] = area["area"]["name"]

    # 日付順に並べ替える
    results = sorted(
        forecasts.values(),
        key=lambda item: item["date"]
    )

    # 天気情報が存在する日だけを返す
    results = [
        item for item in results
        if item["weather_code"]
    ]

    return results[:7]


# 動作確認
if __name__ == "__main__":

    forecasts = get_forecast("130000")

    for forecast in forecasts:

        print(forecast)