import random
import pygame

from config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    BACKGROUND_COLOR,
    FPS,
    MAX_ACTIVE_PARTICLES,
    MAX_ACTIVE_FIREWORKS,
    AUTO_LAUNCH_MIN_INTERVAL,
    AUTO_LAUNCH_MAX_INTERVAL
)

from engine.simulation import Simulation
from rendering.ascii_renderer import AsciiRenderer
from rendering.scenery import Scenery
from rendering.reflection_renderer import ReflectionRenderer

class Application:

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        pygame.display.set_caption(WINDOW_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True

        self.simulation = Simulation()
        self.renderer = AsciiRenderer(self.screen)
        self.scenery = Scenery(self.renderer)
        self.reflections = ReflectionRenderer(
            self.renderer,
            self.scenery.horizon,
        )
        self.auto_launch = True
        self.launch_timer = 0.0
        self.launch_interval = AUTO_LAUNCH_MIN_INTERVAL

    def handle_events(self):
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    self.running = False

                elif event.key == pygame.K_SPACE:
                    self.simulation.launch_firework()

                elif event.key == pygame.K_a:
                    self.auto_launch = (
                        not self.auto_launch
                    )
                    
                elif event.key == pygame.K_1:
                    self.simulation.launch_firework(
                        pattern="willow"
                    )

                elif event.key == pygame.K_2:
                    self.simulation.launch_firework(
                        pattern="chrysanthemum"
                    )

                elif event.key == pygame.K_3:
                    self.simulation.launch_firework(
                        pattern="halo"
                    )

                elif event.key == pygame.K_4:
                    self.simulation.launch_firework(
                        pattern="double_burst"
                    )

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:
                    x, _ = event.pos

                    self.simulation.launch_firework(x)

    
    def update(self, dt: float):

        if self.auto_launch:

            self.launch_timer += dt

            active_particles = len(
                self.simulation.particles
            )

            active_fireworks = len(
                self.simulation.fireworks
            )

            # Reserve capacity for pending explosions
            estimated_load = (
                active_particles
                + active_fireworks * 700
            )

            can_launch = (
                estimated_load + 700
                <= MAX_ACTIVE_PARTICLES
                and active_fireworks
                < MAX_ACTIVE_FIREWORKS
            )

            if self.launch_timer >= self.launch_interval:

                if can_launch:

                    self.simulation.launch_firework()

                    self.launch_timer = 0.0

                    self.launch_interval = random.uniform(
                        AUTO_LAUNCH_MIN_INTERVAL,
                        AUTO_LAUNCH_MAX_INTERVAL,
                    )

                else:

                    self.launch_timer = self.launch_interval

        self.simulation.update(dt)
        self.scenery.update(dt)
        self.reflections.update(dt)


    
    def render(self):
        self.screen.fill(BACKGROUND_COLOR)
        self.renderer.begin_frame()

        # Layer 1: Night sky
        self.scenery.render_sky()

        # Layer 2: Fireworks
        for particle in self.simulation.particles:

            self.renderer.render_particle(particle)

        for firework in self.simulation.fireworks:

            self.renderer.render_firework(firework)
        
        self.renderer.flush_sparks()

        # Layer 3: City and water
        self.scenery.render_foreground()

        # Layer 4: Building reflections
        self.scenery.render_window_reflections(
            self.reflections
        )

        # Layer 5: Firework reflections
        self.reflections.render_particles(
            self.simulation.particles
        )

        # Layer 6: Rocket reflections
        for firework in self.simulation.fireworks:

            self.reflections.reflect_point(
                firework.x,
                firework.y,
                firework.color,
                intensity=0.8,
            )
        pygame.display.set_caption(
            f"{WINDOW_TITLE} | "
            f"FPS: {self.clock.get_fps():.1f} | "
            f"Particles: {len(self.simulation.particles)}"
        )
        pygame.display.flip()


    def run(self):
        while self.running:

            dt = min(
                self.clock.tick(FPS) / 1000.0,
                0.05,
            )

            self.handle_events()
            self.update(dt)
            self.render()

        pygame.quit()


if __name__ == "__main__":
    app = Application()
    app.run()
