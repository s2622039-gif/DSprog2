import flet as ft

from datetime import datetime
from io import BytesIO

from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg

from area import get_areas
from forecast import get_forecast


# ==========================================
# 配色
# ==========================================

BG_COLOR = "#14243E"
PANEL_COLOR = "#203550"
CARD_COLOR = "#293D59"

TEXT_COLOR = "#FFFFFF"
SUB_COLOR = "#CBD5E1"

HIGH_COLOR = "#FFB597"
LOW_COLOR = "#90CAFF"


# ==========================================
# データ変換
# ==========================================

def temperature(value):

    if value in ("", "--", None):

        return "未発表"

    return f"{value}℃"


def probability(value):

    if value in ("", "--", None):

        return "未発表"

    return f"{value}%"


def to_number(value):

    try:

        return float(value)

    except (ValueError, TypeError):

        return float("nan")


def format_date(value):

    date = datetime.strptime(
        value[:10],
        "%Y-%m-%d"
    )

    weekdays = [
        "月", "火", "水", "木",
        "金", "土", "日"
    ]

    return (
        f"{date.month}/{date.day}"
        f" ({weekdays[date.weekday()]})"
    )


# ==========================================
# 天気による背景色
# ==========================================

def get_background(code):

    code = str(code)

    if code.startswith("1"):

        return "#315D91"

    elif code.startswith("2"):

        return "#526579"

    elif code.startswith("3"):

        return "#293D59"

    elif code.startswith("4"):

        return "#7895B2"

    return PANEL_COLOR


# ==========================================
# 天気アイコン
# ==========================================

def weather_icon(code, size=60):

    return ft.Image(

        src=(
            "https://www.jma.go.jp/"
            "bosai/forecast/img/"
            f"{code}.svg"
        ),

        width=size,
        height=size
    )


# ==========================================
# 気温グラフ
# ==========================================

def create_chart(forecasts):

    dates = [
        forecast["date"][5:]
        for forecast in forecasts
    ]

    highs = [
        to_number(forecast["max_temp"])
        for forecast in forecasts
    ]

    lows = [
        to_number(forecast["min_temp"])
        for forecast in forecasts
    ]

    fig = Figure(
        figsize=(9, 3),
        facecolor=PANEL_COLOR
    )

    FigureCanvasAgg(fig)

    ax = fig.add_subplot(111)

    ax.set_facecolor(PANEL_COLOR)

    ax.plot(

        dates,
        highs,

        color=HIGH_COLOR,
        marker="o",
        linewidth=2.5,
        label="Max"
    )

    ax.plot(

        dates,
        lows,

        color=LOW_COLOR,
        marker="o",
        linewidth=2.5,
        label="Min"
    )

    ax.tick_params(colors="white")

    ax.set_ylabel(
        "Temperature (C)",
        color="white"
    )

    ax.grid(alpha=0.2)

    for spine in ax.spines.values():

        spine.set_visible(False)

    ax.legend(

        facecolor=PANEL_COLOR,
        labelcolor="white",
        edgecolor=PANEL_COLOR
    )

    fig.tight_layout()

    with BytesIO() as buffer:

        fig.savefig(
            buffer,
            format="png",
            dpi=120,
            facecolor=PANEL_COLOR
        )

        image_bytes = buffer.getvalue()

    fig.clear()

    return ft.Image(
        src=image_bytes,
        height=240
    )


# ==========================================
# メインアプリ
# ==========================================

def main(page: ft.Page):

    page.title = "Weather Japan"

    page.theme_mode = ft.ThemeMode.DARK

    page.bgcolor = BG_COLOR

    page.padding = 15

    page.spacing = 15

    page.window.min_width = 850
    page.window.min_height = 600

    selected = {
        "code": "130000",
        "name": "東京都"
    }

    regions = []

    # ======================================
    # 地域一覧
    # ======================================

    region_list = ft.ListView(

        expand=True,
        spacing=5,
        padding=5
    )

    # ======================================
    # 天気予報表示エリア
    # ======================================

    weather_area = ft.Column(

        expand=True,

        scroll=ft.ScrollMode.AUTO,

        spacing=15,

        horizontal_alignment=(
            ft.CrossAxisAlignment.STRETCH
        )
    )

    # ======================================
    # 共通パネル
    # ======================================

    def panel(content):

        return ft.Container(

            bgcolor=PANEL_COLOR,
            border_radius=20,
            padding=20,
            content=content
        )

    # ======================================
    # 週間天気カード
    # ======================================

    def create_weather_card(forecast):

        return ft.Container(

            width=115,

            bgcolor=CARD_COLOR,

            padding=12,

            border_radius=15,

            content=ft.Column(

                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),

                spacing=8,

                controls=[

                    ft.Text(

                        format_date(forecast["date"]),

                        size=13,
                        color=SUB_COLOR
                    ),

                    weather_icon(
                        forecast["weather_code"],
                        55
                    ),

                    ft.Text(

                        forecast["weather"],

                        size=12,

                        text_align=ft.TextAlign.CENTER
                    ),

                    ft.Text(

                        temperature(forecast["max_temp"]),

                        color=HIGH_COLOR,

                        size=20,

                        weight=ft.FontWeight.BOLD
                    ),

                    ft.Text(

                        temperature(forecast["min_temp"]),

                        color=LOW_COLOR,

                        size=16
                    ),

                    ft.Divider(),

                    ft.Text(

                        "降水確率",

                        size=11,

                        color=SUB_COLOR
                    ),

                    ft.Text(

                        probability(forecast["pop"]),

                        size=15
                    ),

                    ft.Text(
                        forecast["pop_type"],
                        size=10,
                        color=SUB_COLOR
                    )
                ]
            )
        )

    # ======================================
    # メイン天気カード
    # ======================================

    def create_hero(area_name, forecast):

        background = get_background(
            forecast["weather_code"]
        )

        return ft.Container(

            bgcolor=background,

            border_radius=25,

            padding=25,

            content=ft.Row(

                alignment=(
                    ft.MainAxisAlignment.SPACE_BETWEEN
                ),

                vertical_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),

                controls=[

                    # 左側の天気情報
                    ft.Column(

                        expand=True,

                        spacing=10,

                        controls=[

                            ft.Text(

                                format_date(forecast["date"]),

                                color=SUB_COLOR,

                                size=15
                            ),

                            ft.Text(

                                area_name,

                                size=32,

                                weight=ft.FontWeight.BOLD
                            ),

                            ft.Text(

                                forecast["weather"],

                                size=20
                            ),

                            ft.Text(

                                "予報区域："
                                + forecast["weather_area"],

                                size=12,

                                color=SUB_COLOR
                            ),

                            ft.Text(

                                "降水確率 "
                                + probability(forecast["pop"]),

                                color=SUB_COLOR,

                                size=15
                            ),

                            ft.Text(

                                forecast["pop_type"],

                                size=11,

                                color=SUB_COLOR
                            )
                        ]
                    ),

                    # 右側のアイコン・気温
                    ft.Column(

                        horizontal_alignment=(
                            ft.CrossAxisAlignment.CENTER
                        ),

                        spacing=5,

                        controls=[

                            weather_icon(
                                forecast["weather_code"],
                                85
                            ),

                            ft.Text(

                                "予想最高気温",

                                size=13,

                                color=SUB_COLOR
                            ),

                            ft.Text(

                                temperature(
                                    forecast["max_temp"]
                                ),

                                size=38,

                                weight=ft.FontWeight.BOLD
                            ),

                            ft.Text(

                                "最低 "
                                + temperature(
                                    forecast["min_temp"]
                                ),

                                size=16,

                                color="#DBEAFE"
                            ),

                            ft.Text(

                                forecast["temp_area"],

                                size=12,

                                color=SUB_COLOR
                            )
                        ]
                    )
                ]
            )
        )

    # ======================================
    # 天気予報の取得・表示
    # ======================================

    def show_forecast(area_code, area_name):

        selected["code"] = area_code

        selected["name"] = area_name

        weather_area.controls.clear()

        weather_area.controls.append(

            ft.Row(

                controls=[

                    ft.ProgressRing(),

                    ft.Text(
                        "天気予報を取得しています..."
                    )
                ]
            )
        )

        page.update()

        try:

            forecasts = get_forecast(area_code)

            if not forecasts:

                raise ValueError(
                    "予報データがありません"
                )

            weather_area.controls.clear()

            # メインカード
            weather_area.controls.append(

                create_hero(
                    area_name,
                    forecasts[0]
                )
            )

            # 週間天気予報
            cards = [

                create_weather_card(forecast)

                for forecast in forecasts
            ]

            weather_area.controls.append(

                panel(

                    ft.Column(

                        controls=[

                            ft.Text(

                                "週間天気予報",

                                size=20,

                                weight=ft.FontWeight.BOLD
                            ),

                            ft.Row(

                                controls=cards,

                                scroll=ft.ScrollMode.AUTO,

                                spacing=10
                            )
                        ]
                    )
                )
            )

            # 気温グラフ
            try:

                weather_area.controls.append(

                    panel(

                        ft.Column(

                            horizontal_alignment=(
                                ft.CrossAxisAlignment.STRETCH
                            ),

                            controls=[

                                ft.Text(

                                    "気温の推移",

                                    size=20,

                                    weight=ft.FontWeight.BOLD
                                ),

                                create_chart(forecasts),

                                ft.Row(

                                    alignment=(
                                        ft.MainAxisAlignment.CENTER
                                    ),

                                    controls=[

                                        ft.Text(

                                            "● 最高気温",

                                            color=HIGH_COLOR
                                        ),

                                        ft.Text(

                                            "● 最低気温",

                                            color=LOW_COLOR
                                        )
                                    ]
                                )
                            ]
                        )
                    )
                )

            except Exception as chart_error:

                weather_area.controls.append(

                    ft.Text(

                        f"グラフ表示エラー：{chart_error}",

                        color="#FF8888"
                    )
                )

            # データ取得時刻
            weather_area.controls.append(

                ft.Text(

                    "最終取得時刻："
                    + datetime.now().strftime(
                        "%Y/%m/%d %H:%M:%S"
                    ),

                    size=12,

                    color="#94A3B8"
                )
            )

            weather_area.controls.append(

                ft.Text(

                    "出典：気象庁ホームページを加工して作成",

                    size=12,

                    color="#94A3B8"
                )
            )

        except Exception as error:

            weather_area.controls.clear()

            weather_area.controls.append(

                ft.Text(

                    f"天気予報の取得エラー：{error}",

                    color="#FF8888"
                )
            )

        page.update()

    # ======================================
    # 地域一覧の作成
    # ======================================

    def build_region_list(keyword=""):

        region_list.controls.clear()

        keyword = keyword.strip()

        for region in regions:

            tiles = []

            for area in region["areas"]:

                if (

                    keyword

                    and keyword not in area["name"]

                    and keyword not in region["name"]

                    and keyword not in area["code"]

                ):

                    continue

                tiles.append(

                    ft.ListTile(

                        title=ft.Text(

                            area["name"],

                            size=14
                        ),

                        subtitle=ft.Text(

                            area["code"],

                            size=11,

                            color="#94A3B8"
                        ),

                        on_click=lambda e,
                        code=area["code"],
                        name=area["name"]: show_forecast(
                            code,
                            name
                        )
                    )
                )

            if tiles:

                region_list.controls.append(

                    ft.ExpansionTile(

                        title=ft.Text(

                            region["name"],

                            weight=ft.FontWeight.BOLD
                        ),

                        controls=tiles,

                        expanded=bool(keyword)
                    )
                )

        if not region_list.controls:

            region_list.controls.append(

                ft.Text(
                    "該当する地域がありません"
                )
            )

        page.update()

    # ======================================
    # 地域検索
    # ======================================

    search = ft.TextField(

        label="地域検索",

        hint_text="東京、千葉、栃木など",

        prefix_icon=ft.Icons.SEARCH,

        border_radius=15,

        border_color="#64748B",

        focused_border_color="#90CAFF",

        on_change=lambda e: build_region_list(
            e.control.value or ""
        )
    )

    # ======================================
    # 更新ボタン
    # ======================================

    refresh_button = ft.IconButton(

        icon=ft.Icons.REFRESH,

        tooltip="天気予報を更新",

        on_click=lambda e: show_forecast(

            selected["code"],

            selected["name"]
        )
    )

    # ======================================
    # ヘッダー
    # ======================================

    header = ft.Container(

        bgcolor=PANEL_COLOR,

        border_radius=20,

        padding=20,

        content=ft.Row(

            controls=[

                ft.Icon(

                    ft.Icons.WB_SUNNY,

                    color="#FFD66B",

                    size=35
                ),

                ft.Text(

                    "Weather Japan",

                    size=28,

                    weight=ft.FontWeight.BOLD,

                    expand=True
                ),

                refresh_button
            ]
        )
    )

    # ======================================
    # サイドバー
    # ======================================

    sidebar = ft.Container(

        width=260,

        bgcolor=PANEL_COLOR,

        padding=15,

        border_radius=20,

        content=ft.Column(

            expand=True,

            spacing=10,

            controls=[

                ft.Text(

                    "地域一覧",

                    size=20,

                    weight=ft.FontWeight.BOLD
                ),

                search,

                ft.Divider(),

                region_list
            ]
        )
    )

    # ======================================
    # アプリ全体
    # ======================================

    page.add(

        header,

        ft.Row(

            expand=True,

            vertical_alignment=(
                ft.CrossAxisAlignment.STRETCH
            ),

            controls=[

                sidebar,

                weather_area
            ]
        )
    )

    # ======================================
    # 初期データ取得
    # ======================================

    try:

        regions = get_areas()

        build_region_list()

    except Exception as error:

        region_list.controls.clear()

        region_list.controls.append(

            ft.Text(

                f"地域情報の取得エラー：{error}",

                color="#FF8888"
            )
        )

        page.update()

    # 初期表示
    show_forecast("130000", "東京都")


# ==========================================
# アプリ起動
# ==========================================

if __name__ == "__main__":

    ft.run(main)