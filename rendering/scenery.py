import math
import random

from dataclasses import dataclass

from config import (
    SCENERY_SEED,
    WATER_LEVEL,
    STAR_COUNT,
    STAR_COLOR,
    MOON_COLOR,
    DISTANT_BUILDING_COLOR,
    FOREGROUND_BUILDING_COLOR,
    WINDOW_LIGHT_COLOR,
    WINDOW_DARK_COLOR,
    WATER_COLOR,
)

from rendering.ascii_renderer import AsciiRenderer


@dataclass
class Star:
    column: int
    row: int
    phase: float
    speed: float


@dataclass
class Building:
    column: int
    width: int
    height: int
    roof: str
    color: tuple[int, int, int]
    windows: list[tuple[int, int, bool]]


class Scenery:

    def __init__(self, renderer: AsciiRenderer):
        self.renderer = renderer

        self.columns = renderer.columns
        self.rows = renderer.rows

        self.horizon = int(
            self.rows * WATER_LEVEL
        )

        self.rng = random.Random(SCENERY_SEED)
        self.elapsed_time = 0.0

        self.stars = self.generate_stars()

        self.distant_buildings = (
            self.generate_buildings(
                distant=True
            )
        )

        self.foreground_buildings = (
            self.generate_buildings(
                distant=False
            )
        )

    def generate_stars(self) -> list[Star]:

        return [
            Star(
                column=self.rng.randrange(
                    self.columns
                ),
                row=self.rng.randrange(
                    self.horizon
                ),
                phase=self.rng.uniform(
                    0, math.tau
                ),
                speed=self.rng.uniform(
                    0.5, 2.0
                ),
            )
            for _ in range(STAR_COUNT)
        ]

    def generate_buildings(
        self,
        distant: bool,
    ) -> list[Building]:

        buildings = []
        column = 0

        while column < self.columns:

            if distant:
                width = self.rng.randint(5, 10)
                height = self.rng.randint(4, 9)
                color = DISTANT_BUILDING_COLOR
                roof = "flat"

            else:
                width = self.rng.randint(7, 15)
                height = self.rng.randint(5, 12)
                color = FOREGROUND_BUILDING_COLOR

                roof = self.rng.choice([
                    "flat",
                    "spire",
                    "stepped",
                    "antenna",
                ])

            windows = []

            for y in range(1, height, 2):
                for x in range(2, width - 1, 3):

                    windows.append((
                        x,
                        y,
                        self.rng.random() < 0.45,
                    ))

            buildings.append(
                Building(
                    column=column,
                    width=width,
                    height=height,
                    roof=roof,
                    color=color,
                    windows=windows,
                )
            )

            column += width + self.rng.randint(1, 4)

        return buildings

    def update(self, dt: float) -> None:
        self.elapsed_time += dt

    def render_stars(self) -> None:

        for star in self.stars:

            brightness = 0.35 + 0.65 * (
                0.5 + 0.5 * math.sin(
                    self.elapsed_time * star.speed
                    + star.phase
                )
            )

            color = tuple(
                int(channel * brightness)
                for channel in STAR_COLOR
            )

            char = "*" if brightness > 0.9 else "."

            self.renderer.draw_char(
                char,
                star.column,
                star.row,
                color,
            )

    def render_moon(self) -> None:

        moon_x = int(self.columns * 0.85)
        moon_y = int(self.rows * 0.12)

        moon = [
            "    .---.",
            "  .'     ",
            " /       ",
            "|        ",
            "|        ",
            " \\       ",
            "  '.     ",
            "    '---'",
        ]

        for index, line in enumerate(moon):

            self.renderer.draw_text(
                line,
                moon_x,
                moon_y + index,
                MOON_COLOR,
            )

    def render_building(
        self,
        building: Building,
        distant: bool,
    ) -> None:

        x = building.column
        top = self.horizon - building.height
        width = building.width
        color = building.color

        # Occlude objects behind the building.
        import pygame

        pygame.draw.rect(
            self.renderer.screen,
            (9, 12, 23) if distant else (6, 8, 16),
            (
                x * self.renderer.cell_width,
                top * self.renderer.cell_height,
                width * self.renderer.cell_width,
                building.height
                * self.renderer.cell_height,
            ),
        )

        # Building outline
        self.renderer.draw_text(
            "+" + "-" * (width - 2) + "+",
            x,
            top,
            color,
        )

        for row in range(top + 1, self.horizon):

            self.renderer.draw_char(
                "|", x, row, color
            )

            self.renderer.draw_char(
                "|", x + width - 1, row, color
            )

        # Windows
        for wx, wy, lit in building.windows:

            window_color = (
                WINDOW_LIGHT_COLOR
                if lit
                else WINDOW_DARK_COLOR
            )

            if distant:
                window_color = tuple(
                    int(c * 0.45)
                    for c in window_color
                )

            self.renderer.draw_char(
                ":" if lit else ".",
                x + wx,
                top + wy,
                window_color,
            )

        # Rooftop architecture
        self.render_roof(building, top)

    def render_roof(
        self,
        building: Building,
        top: int,
    ) -> None:

        center = (
            building.column
            + building.width // 2
        )

        color = building.color

        if building.roof == "spire":

            roof = [
                "^",
                "/|\\",
                "/_|_\\",
                "|___|",
            ]

            for index, line in enumerate(roof):

                self.renderer.draw_text(
                    line,
                    center - len(line) // 2,
                    top - len(roof) + index,
                    color,
                )

        elif building.roof == "stepped":

            roof = [
                "+-+",
                "+---+",
                "+-----+",
            ]

            for index, line in enumerate(roof):

                self.renderer.draw_text(
                    line,
                    center - len(line) // 2,
                    top - len(roof) + index,
                    color,
                )

        elif building.roof == "antenna":

            for row in range(top - 3, top):

                self.renderer.draw_char(
                    "|",
                    center,
                    row,
                    color,
                )

            self.renderer.draw_char(
                "*",
                center,
                top - 4,
                (180, 45, 55),
            )

    def render_water(self) -> None:

        self.renderer.draw_text(
            "=" * self.columns,
            0,
            self.horizon,
            WATER_COLOR,
        )

        for row in range(
            self.horizon + 1,
            self.rows,
        ):

            for column in range(self.columns):

                wave = math.sin(
                    column * 0.3
                    + row * 0.8
                    + self.elapsed_time * 1.5
                )

                if wave > 0.85:

                    self.renderer.draw_char(
                        "~",
                        column,
                        row,
                        WATER_COLOR,
                    )

    def render_sky(self) -> None:
        self.render_stars()
        self.render_moon()

    def render_foreground(self) -> None:

        for building in self.distant_buildings:

            self.render_building(
                building,
                distant=True,
            )

        for building in self.foreground_buildings:

            self.render_building(
                building,
                distant=False,
            )

        self.render_water()
    
    
    def render_window_reflections(
        self,
        reflection_renderer,
    ) -> None:

        for building in self.foreground_buildings:

            top = self.horizon - building.height

            for wx, wy, lit in building.windows:

                if not lit:
                    continue

                x = (
                    building.column + wx + 0.5
                ) * self.renderer.cell_width

                y = (
                    top + wy + 0.5
                ) * self.renderer.cell_height

                reflection_renderer.reflect_point(
                    x=x,
                    y=y,
                    color=WINDOW_LIGHT_COLOR,
                    intensity=0.65,
                )

