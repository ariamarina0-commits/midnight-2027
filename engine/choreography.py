from dataclasses import dataclass

from config import (
    WINDOW_WIDTH,
    MAX_ACTIVE_PARTICLES,
    MAX_ACTIVE_FIREWORKS,
)


@dataclass(frozen=True)
class LaunchEvent:

    time: float
    position: float
    pattern: str


class Choreography:

    def __init__(self):

        self.elapsed_time = 0.0
        self.event_index = 0
        self.active = False
        self.finished = False

        self.events = self.create_timeline()

    def create_timeline(self) -> list[LaunchEvent]:

        return [

            # ======================================
            # ACT I — THE AWAKENING
            # ======================================

            LaunchEvent(0.5, 0.25, "willow"),
            LaunchEvent(3.0, 0.75, "chrysanthemum"),
            LaunchEvent(5.5, 0.50, "halo"),
            LaunchEvent(8.0, 0.35, "double_burst"),

            # ======================================
            # ACT II — GOTHAM COMES ALIVE
            # ======================================

            LaunchEvent(11.0, 0.20, "willow"),
            LaunchEvent(11.6, 0.80, "willow"),

            LaunchEvent(15.0, 0.35, "chrysanthemum"),
            LaunchEvent(15.6, 0.65, "chrysanthemum"),

            LaunchEvent(19.0, 0.50, "halo"),

            LaunchEvent(22.0, 0.20, "double_burst"),
            LaunchEvent(22.6, 0.80, "double_burst"),

            # ======================================
            # ACT III — THE CRESCENDO
            # ======================================

            LaunchEvent(26.0, 0.15, "willow"),
            LaunchEvent(27.0, 0.85, "willow"),

            LaunchEvent(29.0, 0.35, "chrysanthemum"),
            LaunchEvent(30.0, 0.65, "chrysanthemum"),

            LaunchEvent(32.0, 0.50, "double_burst"),

            LaunchEvent(35.0, 0.25, "willow"),
            LaunchEvent(35.8, 0.75, "willow"),

            LaunchEvent(39.0, 0.50, "halo"),
        ]

    def start(self) -> None:

        self.elapsed_time = 0.0
        self.event_index = 0
        self.active = True
        self.finished = False

    def stop(self) -> None:

        self.active = False

    def can_launch(self, simulation) -> bool:

        active_particles = len(
            simulation.particles
        )

        active_fireworks = len(
            simulation.fireworks
        )

        estimated_load = (
            active_particles
            + active_fireworks * 700
        )

        return (
            estimated_load + 700
            <= MAX_ACTIVE_PARTICLES
            and active_fireworks
            < MAX_ACTIVE_FIREWORKS
        )

    def update(
        self,
        dt: float,
        simulation,
    ) -> None:

        if not self.active:
            return

        self.elapsed_time += dt

        while self.event_index < len(self.events):

            event = self.events[self.event_index]

            if self.elapsed_time < event.time:
                break

            if not self.can_launch(simulation):
                break

            simulation.launch_firework(
                x=event.position * WINDOW_WIDTH,
                pattern=event.pattern,
            )

            self.event_index += 1

        # Wait until all fireworks have faded

        if self.event_index >= len(self.events):

            if (
                not simulation.fireworks
                and not simulation.particles
            ):

                self.active = False
                self.finished = True

    @property
    def current_act(self) -> str:

        if self.finished:
            return "COMPLETE"

        if not self.active:
            return "IDLE"

        if self.event_index >= len(self.events):
            return "ENDING"

        next_event_time = (
            self.events[self.event_index].time
        )

        if next_event_time < 11.0:
            return "ACT I"

        if next_event_time < 26.0:
            return "ACT II"

        return "ACT III"
