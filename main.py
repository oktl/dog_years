"""Dog Years — how old is your dog, in dog years?

Originally a PySimpleGUI script from 2021, rebuilt on Flet.
"""

import inspect
from datetime import date, datetime
from pathlib import Path

import flet as ft
import flet_charts as fch
from dateutil.relativedelta import relativedelta

from dog_age import (
    MIN_YEARS,
    age_in_years,
    calculate_age,
    convert_to_years_and_months,
    get_development_stage,
)

VERSION = "1.0.0"
ASSETS = Path(__file__).parent / "assets"

HUMAN_COLOR = ft.Colors.BLUE
DOG_COLOR = ft.Colors.GREEN


def build_chart(
    years: float, dog_years: float, dog_age: tuple[int, int]
) -> fch.LineChart:
    """The aging curve, with this dog marked on it."""
    # MIN_YEARS is where the curve crosses zero — start there, as the old plot did.
    curve = [MIN_YEARS, *(x / 10 for x in range(2, 201))]

    marker = fch.LineChartDataPoint(
        years,
        dog_years,
        point=fch.ChartCirclePoint(color=DOG_COLOR, radius=6, stroke_width=2),
        tooltip=f"{dog_age[0]} years and {dog_age[1]} months old",
        show_tooltip=True,
    )
    # Drop lines from the marker to each axis (the old plot's bar/barh/axhline).
    drop_line = dict(color=DOG_COLOR, stroke_width=1, dash_pattern=[4, 4])

    return fch.LineChart(
        min_x=0,
        max_x=20,
        min_y=0,
        max_y=80,
        expand=True,
        interactive=True,
        animation=ft.Animation(600, ft.AnimationCurve.EASE_OUT),
        horizontal_grid_lines=fch.ChartGridLines(
            interval=20, color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE), width=1
        ),
        vertical_grid_lines=fch.ChartGridLines(
            interval=2, color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE), width=1
        ),
        bottom_axis=fch.ChartAxis(
            title=ft.Text("human years", color=HUMAN_COLOR, weight=ft.FontWeight.BOLD),
            title_size=28,
            label_spacing=2,
            label_size=28,
        ),
        left_axis=fch.ChartAxis(
            title=ft.Text("dog age", color=DOG_COLOR, weight=ft.FontWeight.BOLD),
            title_size=28,
            label_spacing=20,
            label_size=36,
        ),
        data_series=[
            fch.LineChartData(
                points=[fch.LineChartDataPoint(x, calculate_age(x)) for x in curve],
                color=DOG_COLOR,
                stroke_width=3,
                curved=True,
                below_line_bgcolor=ft.Colors.with_opacity(0.12, DOG_COLOR),
            ),
            fch.LineChartData(  # horizontal drop line
                points=[fch.LineChartDataPoint(0, dog_years), marker],
                **drop_line,
            ),
            fch.LineChartData(  # vertical drop line
                points=[fch.LineChartDataPoint(years, 0), marker],
                **drop_line,
            ),
        ],
    )


async def main(page: ft.Page):
    page.title = "Dog Years"
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(color_scheme_seed=DOG_COLOR)
    page.window.icon = str(ASSETS / "dog.png")
    page.window.width, page.window.height = 540, 1000  # tall enough for the open graph
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.AUTO  # the chart panel makes the page taller

    birth_date: date | None = None
    results: dict = {}

    # --- dialogs ------------------------------------------------------------
    def show_info(title: str, text: str):
        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text(title),
                content=ft.Text(text, size=12),
                scrollable=True,
                actions=[ft.TextButton("OK", on_click=lambda e: page.pop_dialog())],
                actions_alignment=ft.MainAxisAlignment.CENTER,
            )
        )

    def show_about(e=None):
        show_info("About", (ASSETS / "about.txt").read_text())

    def show_help(e=None):
        show_info("Help", (ASSETS / "help.txt").read_text())

    def show_properties(e=None):
        show_info(
            "Properties",
            f"Dog Years {VERSION}\nFlet {ft.version.flet_version}\n\n"
            "dog age = 16 * ln(human age) + 31",
        )

    def warn(message: str):
        page.show_dialog(ft.SnackBar(ft.Text(message)))

    # --- date picking -------------------------------------------------------
    def date_picked(e: ft.Event[ft.DatePicker]):
        nonlocal birth_date
        picked = e.control.value  # DatePicker.value is a datetime or a date
        birth_date = picked.date() if isinstance(picked, datetime) else picked
        date_field.value = birth_date.isoformat()
        show_button.disabled = False
        page.update()

    def pick_date(e=None):
        page.show_dialog(
            ft.DatePicker(
                first_date=datetime(1980, 1, 1),
                last_date=datetime.now(),
                help_text="Pick a birthdate",
                on_change=date_picked,
            )
        )

    # --- actions ------------------------------------------------------------
    def show(e=None):
        if birth_date is None:
            warn("No date picked. Pick a date.")
            return

        today = date.today()
        years = age_in_years(birth_date, today)
        if years < MIN_YEARS:
            warn("Too young to convert — the formula needs about 7 weeks of age.")
            return

        dog_years = calculate_age(years)
        dog_age = convert_to_years_and_months(dog_years)
        human_age = relativedelta(today, birth_date)

        human_value.value = f"{human_age.years} years, {human_age.months} months"
        dog_value.value = f"{dog_age[0]} years, {dog_age[1]} months"
        stage_value.value = get_development_stage(years)
        results.update(years=years, dog_years=dog_years, dog_age=dog_age)

        graph_button.disabled = False
        page.update()

    def toggle_graph(e=None):
        if not results:
            return
        if chart_panel.visible:
            chart_panel.visible = False
        else:
            years, months = results["dog_age"]
            chart_panel.content = ft.Column(
                [
                    ft.Text("How dogs age over 20 human years", size=13),
                    ft.Text(  # the old plot's annotation next to the point
                        f"{years} years and {months} months old",
                        size=12,
                        color=DOG_COLOR,
                    ),
                    build_chart(**results),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2,
            )
            chart_panel.visible = True
        page.update()

    def clear(e=None):
        nonlocal birth_date
        birth_date = None
        results.clear()
        date_field.value = ""
        for text in (human_value, dog_value, stage_value):
            text.value = ""
        show_button.disabled = True
        graph_button.disabled = True
        chart_panel.visible = False
        page.update()

    async def quit_app(e=None):
        await page.window.close()  # Window.close is a coroutine

    async def escape_action(e=None):
        if page.pop_dialog() is None:  # nothing open to close, so quit instead
            await quit_app()

    async def on_keyboard(e: ft.KeyboardEvent):
        actions = {
            "F1": show_help,
            "F2": show_about,
            "F12": toggle_graph,
            "Delete": clear,
            "Escape": escape_action,
            "F4": quit_app,
            "Enter": show,
        }
        action = toggle_graph if (e.key == "G" and e.ctrl) else actions.get(e.key)
        if action is None:
            return
        result = action()
        if inspect.isawaitable(result):  # quit_app is async, the rest are not
            await result

    page.on_keyboard_event = on_keyboard

    # --- layout -------------------------------------------------------------
    def age_card(title: str) -> tuple[ft.Container, ft.Text]:
        """Titled output frame — the old age_frame() user-defined element."""
        value = ft.Text("", size=16, text_align=ft.TextAlign.CENTER)
        return (
            ft.Container(
                content=ft.Column(
                    [ft.Text(title, size=12, color=ft.Colors.ON_SURFACE_VARIANT), value],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=2,
                ),
                width=240,
                padding=ft.Padding(left=12, top=8, right=12, bottom=8),
                border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                border_radius=8,
            ),
            value,
        )

    menu = ft.MenuBar(
        controls=[
            ft.SubmenuButton(
                content=ft.Text("File"),
                controls=[
                    ft.MenuItemButton(content=ft.Text("Exit"), on_click=quit_app),
                    ft.MenuItemButton(
                        content=ft.Text("Properties"), on_click=show_properties
                    ),
                ],
            ),
            ft.SubmenuButton(
                content=ft.Text("Help"),
                controls=[
                    ft.MenuItemButton(content=ft.Text("Help"), on_click=show_help),
                    ft.MenuItemButton(content=ft.Text("About..."), on_click=show_about),
                ],
            ),
        ]
    )

    date_field = ft.TextField(
        width=180, read_only=True, text_align=ft.TextAlign.CENTER, hint_text="YYYY-MM-DD"
    )
    human_card, human_value = age_card("Human Age")
    dog_card, dog_value = age_card("Dog Age")
    stage_card, stage_value = age_card("Development Stage")

    show_button = ft.Button("Show", disabled=True, width=110, on_click=show)
    graph_button = ft.Button(
        "Graph", tooltip="Show a graph", disabled=True, width=110, on_click=toggle_graph
    )

    chart_panel = ft.Container(
        visible=False,
        height=380,
        padding=ft.Padding(left=0, top=10, right=10, bottom=0),
    )  # content is built on each Graph click

    page.add(
        ft.Row([menu]),
        ft.Text("Get a dog's age in dog years", size=20),
        ft.Divider(),
        ft.Text("Pick Birthdate"),
        ft.Button(
            "Date",
            icon=ft.Icons.CALENDAR_MONTH,
            tooltip="Pick a date",
            width=110,
            on_click=pick_date,
        ),
        date_field,
        human_card,
        dog_card,
        stage_card,
        chart_panel,
    )

    page.bottom_appbar = ft.BottomAppBar(
        padding=ft.Padding(left=8, top=6, right=8, bottom=6),
        content=ft.Row(
            [
                show_button,
                ft.Button("Clear", tooltip="Clear all data", width=110, on_click=clear),
                graph_button,
                ft.Button("Exit", width=110, on_click=quit_app),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            wrap=True,
        ),
    )

    # Both are coroutines, and centering only lands once the window has its
    # final size — so this has to come after the layout is built.
    await page.window.wait_until_ready_to_show()
    await page.window.center()


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
