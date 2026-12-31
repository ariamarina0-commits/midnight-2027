import math
import random
import pygame

from dataclasses import dataclass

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
)


FINALE_COLORS = (
    (234, 196, 119),
    (255, 232, 173),
    (212, 175, 55),
    (255, 245, 230),
    (224, 230, 242),
    (187, 160, 223),
)

FINALE_COLOR_WEIGHTS = (
    30, 30, 15, 10, 10, 5
)


@dataclass
class FinaleParticle:

    x: float
    y: float

    target_x: float
    target_y: float

    vx: float
    vy: float

    color: tuple[int, int, int]

    phase: float
    twinkle_speed: float

    brightness: float = 1.0


class Finale:

    def __init__(self):

        self.particles: list[FinaleParticle] = []

        self.elapsed_time = 0.0

        self.active = False
        self.finished = False

        self.dissolving = False

        self.targets = self.create_targets()

    # ==============================================
    # TARGET GENERATION
    # ==============================================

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

        mask = pygame.mask.from_surface(
            text_surface
        )

        width, height = mask.get_size()

        offset_x = (
            WINDOW_WIDTH - width
        ) / 2

        offset_y = (
            WINDOW_HEIGHT * 0.23
            - height / 2
        )

        candidates = []

        for y in range(0, height, 2):

            for x in range(0, width, 2):

                if mask.get_at((x, y)):

                    candidates.append(
                        (
                            offset_x + x,
                            offset_y + y,
                        )
                    )

        if len(candidates) > FINALE_PARTICLE_COUNT:

            return random.sample(
                candidates,
                FINALE_PARTICLE_COUNT,
            )

        return candidates

    # ==============================================
    # INITIALIZATION
    # ==============================================

    def start(self):

        self.particles.clear()

        self.elapsed_time = 0.0

        self.active = True
        self.finished = False
        self.dissolving = False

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
                    FINALE_COLORS,
                    weights=FINALE_COLOR_WEIGHTS,
                    k=1,
                )[0],

                phase=random.uniform(
                    0,
                    math.tau,
                ),

                twinkle_speed=random.uniform(
                    3,
                    10,
                ),
            )

            self.particles.append(particle)

    def stop(self):

        self.active = False
        self.finished = False

        self.particles.clear()

    # ==============================================
    # PARTICLE PHYSICS
    # ==============================================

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

    def update_hold(self, particle):

        particle.x = (
            particle.target_x
            + math.sin(
                self.elapsed_time * 2
                + particle.phase
            ) * 0.6
        )

        particle.y = (
            particle.target_y
            + math.cos(
                self.elapsed_time * 2
                + particle.phase
            ) * 0.6
        )

    def begin_dissolve(self):

        self.dissolving = True

        for particle in self.particles:

            particle.vx = random.uniform(
                -45,
                45,
            )

            particle.vy = random.uniform(
                -35,
                25,
            )

    def update_dissolve(self, particle, dt):

        damping = math.exp(-0.3 * dt)

        particle.vx *= damping
        particle.vy *= damping

        particle.vy += FINALE_GRAVITY * dt

        particle.x += particle.vx * dt
        particle.y += particle.vy * dt

    # ==============================================
    # UPDATE
    # ==============================================

    def update(self, dt):

        if not self.active:
            return

        self.elapsed_time += dt

        assembly_end = FINALE_ASSEMBLY_DURATION

        hold_end = (
            assembly_end
            + FINALE_HOLD_DURATION
        )

        finale_end = (
            hold_end
            + FINALE_DISSOLVE_DURATION
        )

        if self.elapsed_time >= finale_end:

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
                0.80
                + 0.20 * math.sin(
                    self.elapsed_time
                    * particle.twinkle_speed
                    + particle.phase
                )
            )

            if self.elapsed_time < assembly_end:

                self.update_assembly(
                    particle,
                    dt,
                )

                particle.brightness = twinkle

            elif self.elapsed_time < hold_end:

                self.update_hold(particle)

                particle.brightness = twinkle

            else:

                self.update_dissolve(
                    particle,
                    dt,
                )

                progress = (
                    self.elapsed_time - hold_end
                ) / FINALE_DISSOLVE_DURATION

                particle.brightness = (
                    twinkle
                    * max(0.0, 1.0 - progress)
                )

    # ==============================================
    # RENDERING
    # ==============================================

    def render(self, renderer):

        if not self.active:
            return

        for particle in self.particles:

            brightness = particle.brightness

            if brightness < 0.08:
                continue

            red, green, blue = particle.color

            color = (
                int(red * brightness),
                int(green * brightness),
                int(blue * brightness),
            )

            if brightness > 0.85:
                char = "*"

            elif brightness > 0.45:
                char = "+"

            else:
                char = "."

            renderer.draw_spark(
                char,
                particle.x,
                particle.y,
                color,
            )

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
