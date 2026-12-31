import math
import random

from engine.particle import Particle
from config import (
    SECONDARY_PARTICLE_COUNT,
    SECONDARY_EXPLOSION_CHANCE,
    SECONDARY_MIN_DELAY,
    SECONDARY_MAX_DELAY,
)

# ==========================================
# CINEMATIC COLOR PALETTE
# ==========================================

GOLD = (255, 230, 165)
ANTIQUE_GOLD = (250, 210, 110)
CHAMPAGNE = (255, 248, 215)

SILVER = (250, 252, 255)
PLATINUM = (235, 242, 255)
PEARL = (255, 253, 245)

LAVENDER = (225, 205, 255)
LILAC = (245, 230, 255)


# ==========================================
# GOLDEN WILLOW
# ==========================================

def golden_willow(
    x: float,
    y: float,
) -> list[Particle]:

    particles = []

    for i in range(600):

        angle = random.uniform(0, math.tau)

        speed = 230 * math.sqrt(
            random.random()
        )

        particles.append(
            Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=random.choice([
                    GOLD,
                    GOLD,
                    ANTIQUE_GOLD,
                    CHAMPAGNE,
                    PEARL,
                ]),
                lifetime=random.uniform(3.0, 5.0),
                gravity=45.0,
                drag=0.65,
                trail_length=36 if i % 3 == 0 else 0,
                twinkle=True,
                fade_exponent=0.55,
            )
        )

    return particles


# ==========================================
# SILVER CHRYSANTHEMUM
# ==========================================

def silver_chrysanthemum(
    x: float,
    y: float,
) -> list[Particle]:

    particles = []

    for i in range(650):

        angle = random.uniform(0, math.tau)

        speed = 290 * math.sqrt(
            random.random()
        )

        particles.append(
            Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=random.choice([
                    SILVER,
                    SILVER,
                    PLATINUM,
                    PEARL,
                    LILAC,
                ]),
                lifetime=random.uniform(1.8, 3.4),
                gravity=28.0,
                drag=0.85,
                trail_length=16 if i % 4 == 0 else 0,
                twinkle=True,
                fade_exponent=0.70,
            )
        )

    return particles


# ==========================================
# LAVENDER HALO
# ==========================================

def lavender_halo(
    x: float,
    y: float,
) -> list[Particle]:

    particles = []

    # Outer lavender ring
    for i in range(240):

        angle = math.tau * i / 240

        speed = random.uniform(185, 195)

        particles.append(
            Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=random.choice([
                    LAVENDER,
                    LILAC,
                    SILVER,
                ]),
                lifetime=random.uniform(2.0, 3.2),
                gravity=15.0,
                drag=0.45,
                trail_length=0,
                twinkle=True,
                fade_exponent=0.65,
            )
        )

    # Inner pearl ring
    for i in range(120):

        angle = math.tau * i / 120

        speed = random.uniform(85, 95)

        particles.append(
            Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=random.choice([
                    PEARL,
                    SILVER,
                    LILAC,
                ]),
                lifetime=random.uniform(1.8, 2.8),
                gravity=15.0,
                drag=0.45,
                trail_length=0,
                twinkle=True,
            )
        )

    return particles


# ==========================================
# CHAMPAGNE DOUBLE BURST
# ==========================================

def champagne_double_burst(
    x: float,
    y: float,
) -> list[Particle]:

    particles = []

    # Outer golden bloom
    for i in range(420):

        angle = random.uniform(0, math.tau)

        speed = random.uniform(150, 280)

        particles.append(
            Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=random.choice([
                    CHAMPAGNE,
                    GOLD,
                    ANTIQUE_GOLD,
                ]),
                lifetime=random.uniform(2.5, 4.0),
                gravity=40.0,
                drag=0.65,
                trail_length=24 if i % 4 == 0 else 0,
                twinkle=True,
                fade_exponent=0.55,
            )
        )

    # Dense pearl and lavender core
    for i in range(280):

        angle = random.uniform(0, math.tau)

        speed = 120 * math.sqrt(
            random.random()
        )

        particles.append(
            Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=random.choice([
                    PEARL,
                    PEARL,
                    SILVER,
                    LILAC,
                ]),
                lifetime=random.uniform(1.5, 2.8),
                gravity=22.0,
                drag=0.90,
                trail_length=8 if i % 5 == 0 else 0,
                twinkle=True,
                fade_exponent=0.60,
            )
        )

    return particles


def assign_secondary_explosions(
    particles: list[Particle],
) -> None:

    for particle in particles:

        if random.random() < SECONDARY_EXPLOSION_CHANCE:

            particle.secondary_delay = random.uniform(
                SECONDARY_MIN_DELAY,
                SECONDARY_MAX_DELAY,
            )


def secondary_burst(
    x: float,
    y: float,
    parent_vx: float,
    parent_vy: float,
) -> list[Particle]:

    particles = []

    for _ in range(SECONDARY_PARTICLE_COUNT):

        angle = random.uniform(0, math.tau)
        speed = random.uniform(35, 85)

        particles.append(
            Particle(
                x=x,
                y=y,
                vx=parent_vx * 0.35 + math.cos(angle) * speed,
                vy=parent_vy * 0.35 + math.sin(angle) * speed,
                color=random.choice([
                    CHAMPAGNE,
                    PEARL,
                    SILVER,
                    LILAC,
                ]),
                lifetime=random.uniform(0.6, 1.4),
                gravity=35.0,
                drag=0.8,
                trail_length=0,
                twinkle=True,
                fade_exponent=0.45,
            )
        )

    return particles




# ==========================================
# PATTERN REGISTRY
# ==========================================

PATTERNS = {
    "willow": golden_willow,
    "chrysanthemum": silver_chrysanthemum,
    "halo": lavender_halo,
    "double_burst": champagne_double_burst,
}


PATTERN_WEIGHTS = (
    40,
    30,
    10,
    20,
)
