import random

from dataclasses import dataclass, field

from config import (
    ROCKET_GRAVITY,
    TRAIL_EMISSION_RATE,
)

from engine.particle import Particle


@dataclass
class Firework:
    x: float
    y: float

    vx: float
    vy: float

    color: tuple[int, int, int]
    
    pattern: str = "willow"
    gravity: float = ROCKET_GRAVITY

    exploded: bool = field(
        default=False,
        init=False,
    )

    trail_accumulator: float = field(
        default=0.0,
        init=False,
    )

    def update(self, dt: float) -> None:
        if self.exploded:
            return

        self.vy += self.gravity * dt

        self.x += self.vx * dt
        self.y += self.vy * dt

        if self.vy >= 0:
            self.exploded = True

    def emit_trail(self, dt: float) -> list[Particle]:
        if self.exploded:
            return []

        self.trail_accumulator += (
            TRAIL_EMISSION_RATE * dt
        )

        count = int(self.trail_accumulator)
        self.trail_accumulator -= count

        particles = []

        for _ in range(count):
            particle = Particle(
                x=self.x + random.uniform(-2, 2),
                y=self.y + random.uniform(-2, 2),
                vx=random.uniform(-20, 20),
                vy=random.uniform(10, 50),
                color=self.color,
                lifetime=random.uniform(0.2, 0.6),
                gravity=40.0,
            )

            particles.append(particle)

        return particles
