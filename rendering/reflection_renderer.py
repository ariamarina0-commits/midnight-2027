import math

from config import (
    REFLECTION_COMPRESSION,
    REFLECTION_INTENSITY,
    WAVE_AMPLITUDE,
    WAVE_FREQUENCY,
    WAVE_SPEED,
)

from engine.particle import Particle
from rendering.ascii_renderer import AsciiRenderer


class ReflectionRenderer:

    def __init__(
        self,
        renderer: AsciiRenderer,
        horizon: int,
    ):

        self.renderer = renderer
        self.horizon = horizon

        self.water_y = (
            horizon * renderer.cell_height
        )

        self.elapsed_time = 0.0

        self.reflection_cells = {}

        self.color_lut = tuple(
            min(255, round(value / 8) * 8)
            for value in range(256)
        )

    def update(self, dt: float) -> None:

        self.elapsed_time += dt

    def begin_frame(self) -> None:

        self.reflection_cells.clear()

    def reflect_point(
        self,
        x: float,
        y: float,
        color: tuple[int, int, int],
        intensity: float = 1.0,
    ) -> None:

        if y >= self.water_y or intensity < 0.08:
            return

        distance = self.water_y - y

        reflected_y = (
            self.water_y
            + self.renderer.cell_height
            + distance * REFLECTION_COMPRESSION
        )

        wave = math.sin(
            reflected_y * WAVE_FREQUENCY
            + self.elapsed_time * WAVE_SPEED
            + x * 0.02
        )

        reflected_x = (
            x + wave * WAVE_AMPLITUDE
        )

        column = int(
            reflected_x // self.renderer.cell_width
        )

        row = int(
            reflected_y // self.renderer.cell_height
        )

        if not (
            0 <= column < self.renderer.columns
            and self.horizon < row < self.renderer.rows
        ):
            return

        depth = reflected_y - self.water_y

        attenuation = math.exp(
            -depth / 160.0
        )

        brightness = max(
            0.0,
            min(
                1.0,
                REFLECTION_INTENSITY
                * attenuation
                * intensity,
            ),
        )

        if brightness < 0.03:
            return

        key = (column, row)

        previous = self.reflection_cells.get(key)

        if (
            previous is not None
            and previous[0] >= brightness
        ):
            return

        reflected_color = (
            self.color_lut[int(color[0] * brightness)],
            self.color_lut[int(color[1] * brightness)],
            self.color_lut[int(color[2] * brightness)],
        )

        if brightness > 0.25:
            char = "~"

        elif brightness > 0.12:
            char = "-"

        else:
            char = "."

        self.reflection_cells[key] = (
            brightness,
            char,
            reflected_color,
        )

    def render_particle(
        self,
        particle: Particle,
    ) -> None:

        self.reflect_point(
            particle.x,
            particle.y,
            particle.color,
            particle.brightness,
        )

    def render_particles(
        self,
        particles: list[Particle],
    ) -> None:

        for particle in particles:

            self.render_particle(particle)

    def flush(self) -> None:

        for (
            column,
            row,
        ), (
            brightness,
            char,
            color,
        ) in self.reflection_cells.items():

            self.renderer.draw_char(
                char,
                column,
                row,
                color,
            )
