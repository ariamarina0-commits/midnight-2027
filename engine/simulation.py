
import random

from config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WATER_LEVEL,
    ROCKET_MIN_SPEED,
    ROCKET_MAX_SPEED,
)

from engine.particle import Particle
from engine.firework import Firework

from engine.patterns import (
    PATTERNS,
    PATTERN_WEIGHTS,
    GOLD,
    SILVER,
    LAVENDER,
    CHAMPAGNE,
)


class Simulation:

    def __init__(self):
        self.particles: list[Particle] = []
        self.fireworks: list[Firework] = []

    def launch_firework(
        self,
        x: float | None = None,
        pattern: str | None = None,
    ) -> None:

        if x is None:
            x = random.uniform(
                100,
                WINDOW_WIDTH - 100,
            )

        if pattern is None:
            pattern = random.choices(
                list(PATTERNS.keys()),
                weights=PATTERN_WEIGHTS,
                k=1,
            )[0]

        if pattern not in PATTERNS:
            raise ValueError(
                f"Unknown firework pattern: {pattern}"
            )

        pattern_colors = {
            "willow": GOLD,
            "chrysanthemum": SILVER,
            "halo": LAVENDER,
            "double_burst": CHAMPAGNE,
        }

        firework = Firework(
            x=x,
            y=WINDOW_HEIGHT * WATER_LEVEL,
            vx=random.uniform(-35, 35),
            vy=-random.uniform(
                ROCKET_MIN_SPEED,
                ROCKET_MAX_SPEED,
            ),
            color=pattern_colors[pattern],
            pattern=pattern,
        )

        self.fireworks.append(firework)

    def spawn_explosion(
        self,
        x: float,
        y: float,
        pattern: str,
    ) -> None:

        generator = PATTERNS[pattern]

        particles = generator(x, y)

        self.particles.extend(particles)
        print(f"Explosion pattern: {pattern}")

    def update(self, dt: float) -> None:

        for particle in self.particles:
            particle.update(dt)

        self.particles = [
            particle
            for particle in self.particles
            if particle.is_alive
        ]

        for firework in self.fireworks:

            firework.update(dt)

            if firework.exploded:

                self.spawn_explosion(
                    firework.x,
                    firework.y,
                    firework.pattern,
                )

            else:

                self.particles.extend(
                    firework.emit_trail(dt)
                )

        self.fireworks = [
            firework
            for firework in self.fireworks
            if not firework.exploded
        ]
