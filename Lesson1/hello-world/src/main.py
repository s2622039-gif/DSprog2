import flet as ft


def main(page: ft.Page):

    # Hello World
    hello_world = ft.Text("Hello World", size=50)

    # カウンター表示用のオブジェクト
    counter = ft.Text("0", size=50, data=0)

    # +ボタンがクリックされた時に呼び出される関数
    def increment_click(e: ft.Event[ft.FloatingActionButton]):
        counter.data += 1
        counter.value = str(counter.data)

    # +ボタンを描画エリアに追加
    page.floating_action_button = ft.FloatingActionButton(
        icon=ft.Icons.ADD,
        key="increment",
        on_click=increment_click
    )

    # コンテンツを描画エリアに追加
    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Container(
                content=ft.Row(
                    controls=[hello_world, counter]
                ),
                alignment=ft.Alignment.CENTER,
            ),
        )
    )


if __name__ == "__main__":
    ft.run(main)