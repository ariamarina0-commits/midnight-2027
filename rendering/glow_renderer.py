
import math

import pygame

from config import (
    GLOW_SCALE,
    GLOW_RADIUS,
    GLOW_INTENSITY,
    GLOW_SAMPLE_STRIDE,
    GLOW_BRIGHTNESS_THRESHOLD,
)


class GlowRenderer:

    def __init__(self, screen: pygame.Surface):

        self.screen = screen
        self.scale = GLOW_SCALE

        self.width = max(
            1, screen.get_width() // self.scale
        )

        self.height = max(
            1, screen.get_height() // self.scale
        )

        self.layer = pygame.Surface(
            (self.width, self.height)
        ).convert()

        self.full_layer = pygame.Surface(
            screen.get_size()
        ).convert()

        self.radius = max(
            2, GLOW_RADIUS // self.scale
        )

        self.glow_cache = {}

    def begin_frame(self) -> None:

        self.layer.fill((0, 0, 0))

    def create_glow(
        self,
        color: tuple[int, int, int],
    ) -> pygame.Surface:

        radius = self.radius
        size = radius * 2 + 1

        surface = pygame.Surface(
            (size, size)
        ).convert()

        surface.fill((0, 0, 0))

        for y in range(size):

            for x in range(size):

                distance = math.hypot(
                    x - radius,
                    y - radius,
                )

                if distance > radius:
                    continue

                normalized = distance / radius

                falloff = (
                    1.0 - normalized
                ) ** 2

                pixel_color = tuple(
                    int(channel * falloff)
                    for channel in color
                )

                surface.set_at(
                    (x, y),
                    pixel_color,
                )

        return surface

    def add_glow(
        self,
        x: float,
        y: float,
        color: tuple[int, int, int],
        brightness: float,
    ) -> None:

        intensity = (
            brightness * GLOW_INTENSITY
        )

        glow_color = tuple(
            min(
                255,
                round(channel * intensity / 8) * 8,
            )
            for channel in color
        )

        if glow_color == (0, 0, 0):
            return

        if glow_color not in self.glow_cache:

            if len(self.glow_cache) >= 512:
                self.glow_cache.clear()

            self.glow_cache[glow_color] = (
                self.create_glow(glow_color)
            )

        glow = self.glow_cache[glow_color]

        position = (
            int(x / self.scale) - self.radius,
            int(y / self.scale) - self.radius,
        )

        self.layer.blit(
            glow,
            position,
            special_flags=pygame.BLEND_RGB_ADD,
        )

    def render_particles(self, particles) -> None:

        for i in range(
            0,
            len(particles),
            GLOW_SAMPLE_STRIDE,
        ):

            particle = particles[i]
            brightness = particle.brightness

            if brightness < GLOW_BRIGHTNESS_THRESHOLD:
                continue

            self.add_glow(
                particle.x,
                particle.y,
                particle.color,
                brightness,
            )

    def render_firework(self, firework) -> None:

        self.add_glow(
            firework.x,
            firework.y,
            firework.color,
            1.0,
        )

    def composite(self) -> None:

        pygame.transform.smoothscale(
            self.layer,
            self.screen.get_size(),
            self.full_layer,
        )

        self.screen.blit(
            self.full_layer,
            (0, 0),
            special_flags=pygame.BLEND_RGB_ADD,
        )
