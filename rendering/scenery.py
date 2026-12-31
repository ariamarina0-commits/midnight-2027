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
    GOTHAM_TOWER_HEIGHT,
    GOTHAM_TOWER_WIDTH,
    GOTHIC_ACCENT_COLOR,
    TOWER_COLOR,
    TOWER_WINDOW_COLOR,
)

from rendering.ascii_renderer import AsciiRenderer
from rendering.lighting import CityLighting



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
        self.lighting = CityLighting()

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

        tower_start = (
            self.columns - GOTHAM_TOWER_WIDTH
        ) // 2

        tower_end = (
            tower_start + GOTHAM_TOWER_WIDTH
        )

        column = 0

        while column < self.columns:

            if not distant and tower_start <= column < tower_end:
                column = tower_end + 2
                continue

            if distant:

                width = self.rng.randint(5, 10)
                height = self.rng.randint(4, 9)

                color = DISTANT_BUILDING_COLOR

                roof = self.rng.choice([
                    "flat",
                    "stepped",
                    "spire",
                ])

            else:

                width = self.rng.randint(9, 17)
                height = self.rng.randint(6, 12)

                color = FOREGROUND_BUILDING_COLOR

                roof = self.rng.choice([
                    "gothic",
                    "art_deco",
                    "spire",
                    "stepped",
                    "antenna",
                ])

                if column < tower_start:

                    width = min(
                        width,
                        tower_start - column - 2,
                    )

            width = min(
                width,
                self.columns - column,
            )

            if width < 5:
                column += max(1, width + 2)
                continue

            windows = []

            for y in range(2, height, 2):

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

            column += (
                width + self.rng.randint(1, 3)
            )

        if not distant:

            buildings.append(
                self.create_landmark_tower()
            )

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

        # New Year's Eve 2026
        # Waning moon — approximately 38% illuminated
        illumination = 0.38

        radius_x = 7
        radius_y = 3.5

        terminator = 2 * illumination - 1

        for row in range(8):

            ny = (row - radius_y) / radius_y

            if abs(ny) > 1:
                continue

            half_width = math.sqrt(
                max(0.0, 1.0 - ny * ny)
            )

            for column in range(15):

                nx = (column - radius_x) / radius_x

                if abs(nx) > half_width:
                    continue

                # Illuminated left side.
                if nx <= terminator * half_width:

                    self.renderer.draw_char(
                        "*",
                        moon_x + column - 3,
                        moon_y + row,
                        MOON_COLOR,
                    )

    
    def render_building(
        self,
        building: Building,
        distant: bool,
    ) -> None:

        import pygame

        x = building.column
        top = self.horizon - building.height
        width = building.width

        center_x = (
            x + width / 2
        ) * self.renderer.cell_width

        top_y = (
            top * self.renderer.cell_height
        )

        color = self.lighting.illuminate(
            center_x,
            top_y,
            building.color,
        )

        fill_color = (
            (9, 12, 23)
            if distant
            else (6, 8, 16)
        )

        pygame.draw.rect(
            self.renderer.screen,
            fill_color,
            (
                x * self.renderer.cell_width,
                top * self.renderer.cell_height,
                width * self.renderer.cell_width,
                building.height
                * self.renderer.cell_height,
            ),
        )

        self.renderer.draw_text(
            "+" + "-" * (width - 2) + "+",
            x,
            top,
            color,
        )

        for row in range(
            top + 1,
            self.horizon,
        ):

            self.renderer.draw_char(
                "|", x, row, color
            )

            self.renderer.draw_char(
                "|", x + width - 1, row, color
            )

        if not distant:

            self.render_facade(
                building,
                top,
                color,
            )

        for wx, wy, lit in building.windows:

            if lit:

                window_color = (
                    TOWER_WINDOW_COLOR
                    if building.roof == "landmark"
                    else WINDOW_LIGHT_COLOR
                )

            else:

                window_color = WINDOW_DARK_COLOR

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

        self.render_roof(
            building,
            top,
            color,
        )

    
    def render_roof(
        self,
        building: Building,
        top: int,
        color: tuple[int, int, int],
    ) -> None:

        center = (
            building.column
            + building.width // 2
        )

        roof = []

        if building.roof == "landmark":

            roof = [
                "        |",
                "        ^",
                "       /|\\",
                "      /_|_\\",
                "     +--+--+",
                "     |  :  |",
                "   +-+--+--+-+",
                "   |    :    |",
            ]

            for index, line in enumerate(roof):

                self.renderer.draw_text(
                    line,
                    center - 8,
                    top - len(roof) + index,
                    color,
                )

            return

        elif building.roof == "gothic":

            roof = [
                "^",
                "/|\\",
                "/_|_\\",
                "|:::|",
            ]

        elif building.roof == "art_deco":

            roof = [
                "+-+",
                "|:|",
                "+---+",
                "|:::|",
                "+-----+",
            ]

        elif building.roof == "spire":

            roof = [
                "^",
                "/|\\",
                "/_|_\\",
                "|___|",
            ]

        elif building.roof == "stepped":

            roof = [
                "+-+",
                "+---+",
                "+-----+",
            ]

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

            return

        for index, line in enumerate(roof):

            self.renderer.draw_text(
                line,
                center - len(line) // 2,
                top - len(roof) + index,
                color,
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
    
    
    def create_landmark_tower(self) -> Building:

        width = GOTHAM_TOWER_WIDTH
        height = GOTHAM_TOWER_HEIGHT

        column = (
            self.columns - width
        ) // 2

        windows = []

        for y in range(2, height, 2):

            for x in range(2, width - 1, 3):

                windows.append((
                    x,
                    y,
                    self.rng.random() < 0.65,
                ))

        return Building(
            column=column,
            width=width,
            height=height,
            roof="landmark",
            color=TOWER_COLOR,
            windows=windows,
        )


    def render_facade(
        self,
        building: Building,
        top: int,
        color: tuple[int, int, int],
    ) -> None:

        x = building.column
        width = building.width

        accent = tuple(
            min(255, int(
                (base + illuminated) / 2
            ))
            for base, illuminated in zip(
                GOTHIC_ACCENT_COLOR,
                color,
            )
        )

        if building.roof == "landmark":

            for offset in [
                1,
                width // 2,
                width - 2,
            ]:

                for row in range(
                    top + 1,
                    self.horizon,
                ):

                    self.renderer.draw_char(
                        "|",
                        x + offset,
                        row,
                        accent,
                    )

            for row in [
                top + 1,
                top + building.height // 2,
            ]:

                self.renderer.draw_text(
                    "+" + "=" * (width - 2) + "+",
                    x,
                    row,
                    color,
                )

        elif building.roof == "gothic":

            for row in range(
                top + 1,
                self.horizon,
            ):

                self.renderer.draw_char(
                    "|",
                    x + 1,
                    row,
                    accent,
                )

                self.renderer.draw_char(
                    "|",
                    x + width - 2,
                    row,
                    accent,
                )

        elif building.roof == "art_deco":

            for offset in range(1, width - 1, 4):

                for row in range(
                    top + 1,
                    self.horizon,
                ):

                    self.renderer.draw_char(
                        "|",
                        x + offset,
                        row,
                        accent,
                    )


