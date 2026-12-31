import math

from config import (
    CITY_LIGHTING_RADIUS,
    CITY_LIGHTING_INTENSITY,
    CITY_LIGHTING_SAMPLE_STRIDE,
    CITY_LIGHTING_SMOOTHING,
)


class CityLighting:

    def __init__(self):

        self.sources = []
        self.previous_lighting = {}
        self.dt = 0.0

    def update(self, particles, dt: float) -> None:

        self.dt = dt
        self.sources.clear()

        for particle in particles[
            ::CITY_LIGHTING_SAMPLE_STRIDE
        ]:

            brightness = particle.brightness

            if brightness < 0.4:
                continue

            self.sources.append(
                (
                    particle.x,
                    particle.y,
                    particle.color,
                    brightness,
                )
            )

    def illuminate(
        self,
        x: float,
        y: float,
        base_color: tuple[int, int, int],
    ) -> tuple[int, int, int]:

        light = [0.0, 0.0, 0.0]
        total_weight = 0.0

        for sx, sy, color, brightness in self.sources:

            distance = math.hypot(
                x - sx,
                y - sy,
            )

            if distance >= CITY_LIGHTING_RADIUS:
                continue

            attenuation = (
                1.0 - distance / CITY_LIGHTING_RADIUS
            ) ** 2

            weight = attenuation * brightness

            total_weight += weight

            for channel in range(3):

                light[channel] += (
                    color[channel] * weight
                )

        target = list(base_color)

        if total_weight > 0:

            intensity = (
                1.0 - math.exp(-total_weight)
            ) * CITY_LIGHTING_INTENSITY

            for channel in range(3):

                average = (
                    light[channel] / total_weight
                )

                target[channel] += (
                    average * intensity
                )

        key = (x, y, base_color)

        previous = self.previous_lighting.get(
            key,
            base_color,
        )

        alpha = 1.0 - math.exp(
            -CITY_LIGHTING_SMOOTHING * self.dt
        )

        smoothed = tuple(
            previous[i]
            + (target[i] - previous[i]) * alpha
            for i in range(3)
        )

        self.previous_lighting[key] = smoothed

        return tuple(
            min(255, max(0, round(value / 8) * 8))
            for value in smoothed
        )
