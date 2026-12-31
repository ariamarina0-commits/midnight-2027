import math
import random
from dataclasses import dataclass

import pygame

from config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WATER_LEVEL,
    FONT_NAME,
    FINALE_PARTICLE_COUNT,
    FINALE_FONT_SIZE,
    FINALE_ASSEMBLY_DURATION,
    FINALE_HOLD_DURATION,
    FINALE_DISSOLVE_DURATION,
    FINALE_SPRING_STRENGTH,
    FINALE_DAMPING,
    FINALE_GRAVITY,
    PARTICLE_BRIGHTNESS_MULTIPLIER,
    FINALE_EXPLOSION_MIN_SPEED,
    FINALE_EXPLOSION_MAX_SPEED,
    FINALE_EXPLOSION_DRAG,
    FINALE_EXPLOSION_VERTICAL_SCALE
)

from engine.patterns import (
    GOLD,
    CHAMPAGNE,
    SILVER,
    PEARL,
    LAVENDER,
    LILAC,
)


@dataclass
class FinaleParticle:
    x: float
    y: float

    target_x: float
    target_y: float

    vx: float
    vy: float

    color: tuple

    phase: float
    twinkle_speed: float

    brightness: float = 1.0


class Finale:

    def __init__(self):
        self.particles = []

        self.elapsed_time = 0.0

        self.active = False
        self.finished = False
        self.dissolving = False

        self.targets = self.create_targets()

    # ========================================
    # TARGET GENERATION
    # ========================================

    def create_targets(self):

        font = pygame.font.SysFont(
            FONT_NAME,
            FINALE_FONT_SIZE,
            bold=True,
        )

        text_surface = font.render(
            "2027",
            True,
            (255, 255, 255),
        )

        mask = pygame.mask.from_surface(text_surface)

        width, height = text_surface.get_size()

        offset_x = (WINDOW_WIDTH - width) / 2
        offset_y = WINDOW_HEIGHT * 0.23 - height / 2

        targets = []

        for y in range(0, height, 2):
            for x in range(0, width, 2):

                if mask.get_at((x, y)):
                    targets.append(
                        (
                            x + offset_x,
                            y + offset_y,
                        )
                    )

        if len(targets) > FINALE_PARTICLE_COUNT:
            targets = random.sample(
                targets,
                FINALE_PARTICLE_COUNT,
            )

        return targets

    # ========================================
    # FINALE LIFECYCLE
    # ========================================

    def start(self):

        self.elapsed_time = 0.0

        self.active = True
        self.finished = False
        self.dissolving = False

        self.particles.clear()

        palette = [
            GOLD,
            CHAMPAGNE,
            SILVER,
            PEARL,
            LAVENDER,
            LILAC,
        ]

        weights = [
            35,
            25,
            15,
            10,
            10,
            5,
        ]

        for target_x, target_y in self.targets:

            particle = FinaleParticle(
                x=random.uniform(
                    50,
                    WINDOW_WIDTH - 50,
                ),
                y=random.uniform(
                    WINDOW_HEIGHT * 0.40,
                    WINDOW_HEIGHT * WATER_LEVEL,
                ),
                target_x=target_x,
                target_y=target_y,
                vx=random.uniform(-60, 60),
                vy=random.uniform(-120, -30),
                color=random.choices(
                    palette,
                    weights=weights,
                    k=1,
                )[0],
                phase=random.uniform(0, math.tau),
                twinkle_speed=random.uniform(3, 10),
            )

            self.particles.append(particle)

    def stop(self):

        self.active = False
        self.finished = False
        self.dissolving = False

        self.elapsed_time = 0.0

        self.particles.clear()

    # ========================================
    # ASSEMBLY PHYSICS
    # ========================================

    def update_assembly(self, particle, dt):

        dx = particle.target_x - particle.x
        dy = particle.target_y - particle.y

        ax = (
            FINALE_SPRING_STRENGTH * dx
            - FINALE_DAMPING * particle.vx
        )

        ay = (
            FINALE_SPRING_STRENGTH * dy
            - FINALE_DAMPING * particle.vy
        )

        particle.vx += ax * dt
        particle.vy += ay * dt

        particle.x += particle.vx * dt
        particle.y += particle.vy * dt

    # ========================================
    # HOLD ANIMATION
    # ========================================

    def update_hold(self, particle):

        particle.x = (
            particle.target_x
            + math.sin(
                self.elapsed_time * 2.0
                + particle.phase
            ) * 0.6
        )

        particle.y = (
            particle.target_y
            + math.cos(
                self.elapsed_time * 2.0
                + particle.phase
            ) * 0.6
        )

    # ========================================
    # GOLDEN RAIN
    # ========================================

        # ========================================
    # GRAND FINALE EXPLOSION
    # ========================================

    def begin_dissolve(self):

        self.dissolving = True

        center_x = WINDOW_WIDTH / 2
        center_y = WINDOW_HEIGHT * 0.23

        for particle in self.particles:

            dx = particle.x - center_x
            dy = particle.y - center_y

            angle = math.atan2(dy, dx)

            # Scatter particles in different directions.
            angle += random.uniform(
                -math.pi / 2,
                math.pi / 2,
            )

            speed = random.uniform(
                FINALE_EXPLOSION_MIN_SPEED,
                FINALE_EXPLOSION_MAX_SPEED,
            )

            particle.vx = math.cos(angle) * speed

            particle.vy = (
                math.sin(angle)
                * speed
                * FINALE_EXPLOSION_VERTICAL_SCALE
            )

    def update_dissolve(self, particle, dt):

        damping = math.exp(
            -FINALE_EXPLOSION_DRAG * dt
        )

        particle.vx *= damping
        particle.vy *= damping

        particle.vy += FINALE_GRAVITY * dt

        particle.x += particle.vx * dt
        particle.y += particle.vy * dt
    # ========================================
    # SIMULATION UPDATE
    # ========================================

    def update(self, dt):

        if not self.active:
            return

        self.elapsed_time += dt

        assembly_end = FINALE_ASSEMBLY_DURATION

        hold_end = (
            assembly_end
            + FINALE_HOLD_DURATION
        )

        dissolve_end = (
            hold_end
            + FINALE_DISSOLVE_DURATION
        )

        if self.elapsed_time >= dissolve_end:

            self.active = False
            self.finished = True

            self.particles.clear()

            return

        if (
            self.elapsed_time >= hold_end
            and not self.dissolving
        ):
            self.begin_dissolve()

        for particle in self.particles:

            twinkle = (
                0.8
                + 0.2 * math.sin(
                    self.elapsed_time
                    * particle.twinkle_speed
                    + particle.phase
                )
            )

            if self.elapsed_time < assembly_end:

                self.update_assembly(particle, dt)

                particle.brightness = twinkle

            elif self.elapsed_time < hold_end:

                self.update_hold(particle)

                particle.brightness = twinkle

            else:

                self.update_dissolve(particle, dt)

                dissolve_progress = (
                    self.elapsed_time - hold_end
                ) / FINALE_DISSOLVE_DURATION

                fade = max(
                    0.0,
                    1.0 - dissolve_progress,
                ) ** 0.55

                particle.brightness = twinkle * fade

    # ========================================
    # ASCII RENDERING
    # ========================================

    def render(self, renderer):

        if not self.active:
            return

        for particle in self.particles:

            # Preserve the original twinkle pattern.
            if particle.brightness > 0.85:
                char = "*"

            elif particle.brightness > 0.45:
                char = "+"

            else:
                char = "."

            # Enhance brightness without increasing glow.
            brightness = min(
                1.0,
                particle.brightness
                * PARTICLE_BRIGHTNESS_MULTIPLIER,
            )

            if brightness < 0.02:
                continue

            color = tuple(
                int(channel * brightness)
                for channel in particle.color
            )

            renderer.draw_spark(
                char,
                particle.x,
                particle.y,
                color,
            )

    # ========================================
    # CURRENT STAGE
    # ========================================

    @property
    def current_stage(self):

        if self.finished:
            return "COMPLETE"

        if not self.active:
            return "IDLE"

        if self.elapsed_time < FINALE_ASSEMBLY_DURATION:
            return "ASSEMBLING"

        if self.elapsed_time < (
            FINALE_ASSEMBLY_DURATION
            + FINALE_HOLD_DURATION
        ):
            return "MIDNIGHT 2027"

        return "GOLDEN RAIN"
