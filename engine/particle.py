import math
import random

from collections import deque
from dataclasses import dataclass, field

from config import GRAVITY


@dataclass
class Particle:

    # Position
    x: float
    y: float

    # Velocity
    vx: float
    vy: float

    # Appearance
    color: tuple[int, int, int]
    lifetime: float

    # Physics
    gravity: float = GRAVITY
    drag: float = 0.0

    # Trail configuration
    trail_length: int = 0
    trail_interval: float = 1.0 / 30.0

    # Visual effects
    twinkle: bool = False
    fade_exponent: float = 0.40
    secondary_delay: float | None = None
    secondary_triggered: bool = field(
        default=False,
        init=False,
    )

    # Internal state
    age: float = field(
        default=0.0,
        init=False,
    )

    trail: deque[tuple[float, float]] = field(
        default_factory=deque,
        init=False,
    )

    trail_timer: float = field(
        default=0.0,
        init=False,
    )

    twinkle_phase: float = field(
        default=0.0,
        init=False,
    )

    twinkle_speed: float = field(
        default=0.0,
        init=False,
    )
    
    _brightness_cache: float | None = field(
        default=None,
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:

        # Automatically limit trail memory
        self.trail = deque(
            maxlen=max(0, self.trail_length)
        )

        # Initialize twinkling only when enabled
        if self.twinkle:

            self.twinkle_phase = random.uniform(
                0.0,
                math.tau,
            )

            self.twinkle_speed = random.uniform(
                12.0,
                25.0,
            )

    def update(self, dt: float) -> None:

        if dt <= 0.0:
            return

        # Air resistance
        if self.drag > 0.0:

            damping = math.exp(-self.drag * dt)

            self.vx *= damping
            self.vy *= damping

        # Gravity
        self.vy += self.gravity * dt

        # Previous position
        previous_x = self.x
        previous_y = self.y

        # Position integration
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Time-based trail sampling
        if self.trail_length > 0 and self.trail_interval > 0:

            self.trail_timer += dt

            while self.trail_timer >= self.trail_interval:

                self.trail_timer -= self.trail_interval

                fraction = max(
                    0.0,
                    min(
                        1.0,
                        1.0 - self.trail_timer / dt,
                    ),
                )

                trail_x = previous_x + (
                    self.x - previous_x
                ) * fraction

                trail_y = previous_y + (
                    self.y - previous_y
                ) * fraction

                self.trail.append(
                    (trail_x, trail_y)
                )

        # Update lifetime
        self.age += dt
        self._brightness_cache = None 

    @property
    def is_alive(self) -> bool:

        return self.age < self.lifetime

    
    @property
    def brightness(self) -> float:

        if self._brightness_cache is not None:
            return self._brightness_cache

        if self.lifetime <= 0:

            self._brightness_cache = 0.0
            return 0.0

        remaining = max(
            0.0,
            1.0 - self.age / self.lifetime,
        )

        brightness = (
            remaining ** self.fade_exponent
        )

        if self.twinkle:

            brightness *= (
                0.75
                + 0.25 * math.sin(
                    self.age * self.twinkle_speed
                    + self.twinkle_phase
                )
            )

        self._brightness_cache = max(
            0.0,
            min(1.0, brightness),
        )

        return self._brightness_cache


    @property
    def current_color(self) -> tuple[int, int, int]:

        brightness = self.brightness

        return (
            int(self.color[0] * brightness),
            int(self.color[1] * brightness),
            int(self.color[2] * brightness),
        )
    
    @property
    def should_explode(self) -> bool:
        return(
            self.secondary_delay is not None
            and not self.secondary_triggered
            and self.is_alive
            and self.age >= self.secondary_delay
        )
