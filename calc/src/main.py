from decimal import Decimal, DecimalException

import flet as ft


def main(page: ft.Page):
    page.title = "電卓"

    result = ft.Text(value="0", size=20, color=ft.Colors.WHITE)

    stored_value = None
    pending_operator = None
    start_new_input = True

    # 画面に表示されている数だけを使う計算
    single_number_operations = {
        "+/-": Decimal.copy_negate,
        "%": lambda number: number / 100,
        "x²": lambda number: number * number,
        "x³": lambda number: number ** 3,
        "√": Decimal.sqrt,
        "1/x": lambda number: Decimal(1) / number,
        "|x|": Decimal.copy_abs,
    }

    # 2つの数を使う計算
    binary_operations = {
        "+": lambda left, right: left + right,
        "−": lambda left, right: left - right,
        "×": lambda left, right: left * right,
        "÷": lambda left, right: left / right,
    }

    def show_number(number):
        if number.is_zero():
            result.value = "0"
            return

        text = format(number, "f")
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        result.value = text

    def reset(display="0"):
        nonlocal stored_value, pending_operator, start_new_input

        result.value = display
        stored_value = None
        pending_operator = None
        start_new_input = True

    def handle_input(key):
        nonlocal stored_value, pending_operator, start_new_input

        if key == "AC":
            reset()
            return

        if key.isdigit() or key == ".":
            if start_new_input:
                result.value = "0"
                start_new_input = False

            if key == ".":
                if "." not in result.value:
                    result.value += "."
            elif result.value == "0":
                result.value = key
            else:
                result.value += key
            return

        if result.value == "エラー":
            return

        waiting_for_number = pending_operator is not None and start_new_input

        if key in single_number_operations:
            if waiting_for_number:
                return

            current = Decimal(result.value)
            show_number(single_number_operations[key](current))
            start_new_input = False
            return

        if key == "=":
            if pending_operator is not None and not waiting_for_number:
                current = Decimal(result.value)
                operation = binary_operations[pending_operator]
                show_number(operation(stored_value, current))
                stored_value = None
                pending_operator = None
                start_new_input = True
            return

        # 演算子を続けて押した場合は、最後に押した演算子を使う
        if not waiting_for_number:
            current = Decimal(result.value)
            if pending_operator is not None:
                operation = binary_operations[pending_operator]
                current = operation(stored_value, current)
                show_number(current)
            stored_value = current

        pending_operator = key
        start_new_input = True

    def button_clicked(key):
        try:
            handle_input(key)
        except DecimalException:
            reset("エラー")

        page.update()

    def make_button(label):
        if label in binary_operations or label == "=":
            background = ft.Colors.ORANGE
            foreground = ft.Colors.WHITE
        elif label == "AC" or label in single_number_operations:
            background = ft.Colors.BLUE_GREY_100
            foreground = ft.Colors.BLACK
        else:
            background = ft.Colors.GREY_800
            foreground = ft.Colors.WHITE

        return ft.Button(
            content=label,
            expand=2 if label == "0" else 1,
            bgcolor=background,
            color=foreground,
            on_click=lambda e: button_clicked(label),
        )

    button_rows = [
        ("x²", "x³", "√", "1/x", "|x|"),
        ("AC", "+/-", "%", "÷"),
        ("7", "8", "9", "×"),
        ("4", "5", "6", "−"),
        ("1", "2", "3", "+"),
        ("0", ".", "="),
    ]

    page.add(
        ft.Container(
            width=350,
            bgcolor=ft.Colors.BLACK,
            border_radius=ft.BorderRadius.all(20),
            padding=20,
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[result],
                        alignment=ft.MainAxisAlignment.END,
                    ),
                    *[
                        ft.Row(controls=[make_button(label) for label in row])
                        for row in button_rows
                    ],
                ],
            ),
        )
    )


if __name__ == "__main__":
    ft.run(main)