import pygame

from config import (
    FONT_NAME,
    FONT_SIZE,
    ASCII_CHARS,
    PARTICLE_FONT_SIZE,
    LOD_MEDIUM_THRESHOLD,
    LOD_LOW_THRESHOLD,
    LOD_HIGH_TRAIL_STRIDE,
    LOD_MEDIUM_TRAIL_STRIDE,
    LOD_LOW_TRAIL_STRIDE,
    PARTICLE_BRIGHTNESS_MULTIPLIER,
)
from itertools import islice


class AsciiRenderer:

    
    def __init__(self, screen: pygame.Surface):

        self.screen = screen
        self.spark_batch = []
        self.trail_stride = LOD_HIGH_TRAIL_STRIDE
        self.quality_level = "HIGH"

        # Scenery font
        self.font = pygame.font.SysFont(
            FONT_NAME,
            FONT_SIZE,
        )

        # High-resolution particle font
        self.particle_font = pygame.font.SysFont(
            FONT_NAME,
            PARTICLE_FONT_SIZE,
        )

        # Scenery grid dimensions
        self.cell_width = self.font.size("M")[0]
        self.cell_height = self.font.get_linesize()

        self.columns = (
            screen.get_width() // self.cell_width
        )

        self.rows = (
            screen.get_height() // self.cell_height
        )
        
        self.color_lut = tuple(
            min(255, round(value / 16) * 16)
            for value in range(256)
        )

        # Independent glyph caches
        self.glyph_cache = {}
        self.particle_glyph_cache = {}


    def brightness_to_char(
        self,
        brightness: float,
    ) -> str:

        brightness = max(0.0, min(1.0, brightness))

        index = int(
            brightness * (len(ASCII_CHARS) - 1)
        )

        return ASCII_CHARS[index]

    def draw_char(
        self,
        char: str,
        column: int,
        row: int,
        color: tuple[int, int, int],
    ) -> None:

        if not (
            0 <= column < self.columns
            and 0 <= row < self.rows
        ):
            return

        if char == " ":
            return

        key = (char, color)

        if key not in self.glyph_cache:

            if len(self.glyph_cache) >= 4096:
                self.glyph_cache.clear()

            self.glyph_cache[key] = self.font.render(
                char,
                True,
                color,
            )

        glyph = self.glyph_cache[key]

        self.screen.blit(
            glyph,
            (
                column * self.cell_width,
                row * self.cell_height,
            ),
        )

    def draw_at_pixel(
        self,
        char: str,
        x: float,
        y: float,
        color: tuple[int, int, int],
    ) -> None:

        column = int(x // self.cell_width)
        row = int(y // self.cell_height)

        self.draw_char(
            char,
            column,
            row,
            color,
        )

    def draw_text(
        self,
        text: str,
        column: int,
        row: int,
        color: tuple[int, int, int],
    ) -> None:

        for index, char in enumerate(text):

            self.draw_char(
                char,
                column + index,
                row,
                color,
            )


    def draw_spark(
        self,
        char: str,
        x: float,
        y: float,
        color: tuple[int, int, int],
    ) -> None:

        if not (
            0 <= x < self.screen.get_width()
            and 0 <= y < self.screen.get_height()
        ):
            return

        if char == " ":
            return

        # Color quantization reduces cache size.
        color = (
            self.color_lut[color[0]],
            self.color_lut[color[1]],
            self.color_lut[color[2]],
        )

        key = (char, color)

        if key not in self.particle_glyph_cache:

            if len(self.particle_glyph_cache) >= 4096:
                self.particle_glyph_cache.clear()

            self.particle_glyph_cache[key] = (
                self.particle_font.render(
                    char,
                    True,
                    color,
                )
            )

        glyph = self.particle_glyph_cache[key]

        self.spark_batch.append(
            (
                glyph,
                (
                    int(x - glyph.get_width() / 2),
                    int(y - glyph.get_height() / 2),
                ),
            )
        )
    
    
    def render_particle(self, particle) -> None:

        brightness = min(
            1.0,
            particle.brightness * PARTICLE_BRIGHTNESS_MULTIPLIER
        )

        if brightness <= 0.08:
            return

        trail_size = len(particle.trail)

        stride = self.trail_stride

        red, green, blue = particle.color

        # Render selected trail samples

        if trail_size > 0:

            trail_factor = (
                brightness * 0.65 / trail_size
            )

            samples = islice(
                particle.trail,
                0,
                None,
                stride,
            )

            for index, (x, y) in enumerate(samples):

                original_index = index * stride

                intensity = (
                    original_index + 1
                ) * trail_factor

                if intensity < 0.08:
                    continue

                color = (
                    int(red * intensity),
                    int(green * intensity),
                    int(blue * intensity),
                )

                char = (
                    "+" if intensity > 0.45 else "."
                )

                self.draw_spark(
                    char,
                    x,
                    y,
                    color,
                )

        # Render the primary particle

        if brightness > 0.8:
            char = "*"

        elif brightness > 0.45:
            char = "+"

        else:
            char = "."

        color = (
            int(red * brightness),
            int(green * brightness),
            int(blue * brightness),
        )

        self.draw_spark(
            char,
            particle.x,
            particle.y,
            color,
        )


    def render_firework(self, firework) -> None:

        self.draw_at_pixel(
            "|",
            firework.x,
            firework.y,
            (255, 255, 230),
        )

    def begin_frame(self) -> None:
        self.spark_batch.clear()

    def flush_sparks(self) -> None:
        if self.spark_batch:
            self.screen.blits(
                self.spark_batch,
                doreturn=False,
            )

            self.spark_batch.clear()
            
    def update_quality(
        self,
        particle_count: int,
        ) -> None:

        if particle_count >= LOD_LOW_THRESHOLD:

            self.trail_stride = LOD_LOW_TRAIL_STRIDE
            self.quality_level = "LOW"

        elif particle_count >= LOD_MEDIUM_THRESHOLD:

            self.trail_stride = LOD_MEDIUM_TRAIL_STRIDE
            self.quality_level = "MEDIUM"

        else:

            self.trail_stride = LOD_HIGH_TRAIL_STRIDE
            self.quality_level = "HIGH"