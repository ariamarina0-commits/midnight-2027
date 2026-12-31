import asyncio
import random
import sys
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
    AUTO_LAUNCH_MAX_INTERVAL,
    GLOW_ENABLED,
)

from engine.simulation import Simulation
from engine.choreography import Choreography
from engine.finale import Finale
from rendering.ascii_renderer import AsciiRenderer
from rendering.scenery import Scenery
from rendering.reflection_renderer import ReflectionRenderer
from rendering.glow_renderer import GlowRenderer
from rendering.web_ui import WebUI, WebState


IS_WEB = sys.platform == "emscripten"


class Application:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        pygame.display.set_caption(WINDOW_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True

        # ==========================================
        # SIMULATION SYSTEMS
        # ==========================================

        self.simulation = Simulation()
        self.choreography = Choreography()
        self.finale = Finale()

        self.finale_pending = False

        # ==========================================
        # RENDERING COMPONENTS
        # ==========================================

        self.renderer = AsciiRenderer(self.screen)

        self.glow = GlowRenderer(self.screen)

        self.scenery = Scenery(self.renderer)

        self.reflections = ReflectionRenderer(
            self.renderer,
            self.scenery.horizon,
        )

        # ==========================================
        # AUTO-LAUNCH CONFIGURATION
        # ==========================================

        self.auto_launch = True

        self.launch_timer = 0.0

        self.launch_interval = AUTO_LAUNCH_MIN_INTERVAL
        
        self.web_ui = WebUI(self.screen) if IS_WEB else None

        if IS_WEB:
            self.auto_launch = False

    # ==============================================
    # MODE MANAGEMENT
    # ==============================================

    @property
    def show_active(self):

        return (
            self.choreography.active
            or self.finale.active
        )

    def stop_show(self):

        self.choreography.stop()
        self.choreography.finished = False

        self.finale.stop()

        self.finale_pending = False

    def clear_fireworks(self):

        self.simulation.particles.clear()
        self.simulation.fireworks.clear()

    def start_choreography(self):

        self.stop_show()
        self.clear_fireworks()

        self.auto_launch = False
        self.launch_timer = 0.0

        self.finale_pending = True

        self.choreography.start()
        if self.web_ui is not None:
            self.web_ui.start()

    def start_finale(self):

        self.stop_show()
        self.clear_fireworks()

        self.auto_launch = False
        self.launch_timer = 0.0

        self.finale.start()

    # ==============================================
    # EVENT HANDLING
    # ==============================================

    def handle_events(self):

        for event in pygame.event.get():
            
            if self.web_ui is not None:

                if self.web_ui.handle_event(event):

                    self.start_choreography()
                    continue

                if self.web_ui.state != WebState.PLAYING:

                    if event.type == pygame.QUIT:
                        self.running = False

                    continue

                if event.type != pygame.QUIT:
                    continue

            if event.type == pygame.QUIT:

                self.running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    if not IS_WEB:
                        self.running = False

                # ----------------------------------
                # AUTO-LAUNCH MODE
                # ----------------------------------

                elif event.key == pygame.K_a:

                    self.stop_show()

                    self.auto_launch = not self.auto_launch

                    self.launch_timer = 0.0

                # ----------------------------------
                # FULL CHOREOGRAPHY
                # ----------------------------------

                elif event.key == pygame.K_c:

                    if self.show_active:

                        self.stop_show()

                    else:

                        self.start_choreography()

                # ----------------------------------
                # STANDALONE FINALE
                # ----------------------------------

                elif event.key == pygame.K_f:

                    if self.finale.active:

                        self.stop_show()

                    else:

                        self.start_finale()

                # ----------------------------------
                # MANUAL FIREWORK CONTROLS
                # ----------------------------------

                elif not self.show_active:

                    if event.key == pygame.K_SPACE:

                        self.simulation.launch_firework()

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

            # --------------------------------------
            # MOUSE CONTROLS
            # --------------------------------------

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if (
                    event.button == 1
                    and not self.show_active
                ):

                    x, _ = event.pos

                    self.simulation.launch_firework(x)

    # ==============================================
    # AUTO-LAUNCH SYSTEM
    # ==============================================

    def update_auto_launch(self, dt: float):

        if not self.auto_launch or self.show_active:

            return

        self.launch_timer += dt

        active_particles = len(
            self.simulation.particles
        )

        active_fireworks = len(
            self.simulation.fireworks
        )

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

    # ==============================================
    # UPDATE
    # ==============================================

    def update(self, dt: float):

        # ------------------------------------------
        # AUTOMATIC FIREWORKS
        # ------------------------------------------

        self.update_auto_launch(dt)

        # ------------------------------------------
        # CHOREOGRAPHY
        # ------------------------------------------

        self.choreography.update(
            dt,
            self.simulation,
        )

        # ------------------------------------------
        # FIREWORK PHYSICS
        # ------------------------------------------

        self.simulation.update(dt)

        # ------------------------------------------
        # CHOREOGRAPHY -> FINALE TRANSITION
        # ------------------------------------------

        if (
            self.finale_pending
            and self.choreography.finished
        ):

            self.finale_pending = False

            self.finale.start()

        # ------------------------------------------
        # FINALE PARTICLE PHYSICS
        # ------------------------------------------

        self.finale.update(dt)

        # ------------------------------------------
        # ENVIRONMENTAL ANIMATION
        # ------------------------------------------

        self.scenery.update(dt)

        self.reflections.update(dt)

        # ------------------------------------------
        # DYNAMIC CITY LIGHTING
        # ------------------------------------------

        light_particles = (
            self.simulation.particles
            + self.finale.particles
        )

        self.scenery.lighting.update(
            light_particles,
            dt,
        )
        
        if self.web_ui is not None:

            if (
                self.web_ui.state == WebState.PLAYING
                and self.finale.finished
            ):

                self.web_ui.complete()

    # ==============================================
    # RENDERING PIPELINE
    # ==============================================

    def render(self):

        # ------------------------------------------
        # FRAME INITIALIZATION
        # ------------------------------------------

        self.screen.fill(BACKGROUND_COLOR)

        self.renderer.begin_frame()

        self.glow.begin_frame()

        self.reflections.begin_frame()

        # ------------------------------------------
        # ADAPTIVE LEVEL OF DETAIL
        # ------------------------------------------

        particle_count = (
            len(self.simulation.particles)
            + len(self.finale.particles)
        )

        self.renderer.update_quality(
            particle_count
        )

        # ------------------------------------------
        # LAYER 1: NIGHT SKY
        # ------------------------------------------

        self.scenery.render_sky()

        # ------------------------------------------
        # LAYER 2: ATMOSPHERIC GLOW
        # ------------------------------------------

        if GLOW_ENABLED:

            self.glow.render_particles(
                self.simulation.particles
            )

            for firework in self.simulation.fireworks:

                self.glow.render_firework(
                    firework
                )

            if self.finale.active:

                self.glow.render_particles(
                    self.finale.particles
                )

            self.glow.composite()

        # ------------------------------------------
        # LAYER 3: FIREWORK PARTICLES
        # ------------------------------------------

        for particle in self.simulation.particles:

            self.renderer.render_particle(
                particle
            )

        for firework in self.simulation.fireworks:

            self.renderer.render_firework(
                firework
            )

        # ------------------------------------------
        # LAYER 4: FINALE PARTICLES
        # ------------------------------------------

        self.finale.render(
            self.renderer
        )

        self.renderer.flush_sparks()

        # ------------------------------------------
        # LAYER 5: GOTHAM CITY & WATER
        # ------------------------------------------

        self.scenery.render_foreground()

        # ------------------------------------------
        # LAYER 6: WATER REFLECTIONS
        # ------------------------------------------

        self.scenery.render_window_reflections(
            self.reflections
        )

        self.reflections.render_particles(
            self.simulation.particles
        )

        for firework in self.simulation.fireworks:

            self.reflections.reflect_point(
                firework.x,
                firework.y,
                firework.color,
                intensity=0.8,
            )

        if self.finale.active:

            self.reflections.render_particles(
                self.finale.particles
            )

        self.reflections.flush()

        # ------------------------------------------
        # PERFORMANCE MONITORING
        # Desktop only
        # ------------------------------------------

        if not IS_WEB:

            current_fps = self.clock.get_fps()

            if self.finale.active:

                mode = self.finale.current_stage

            elif self.choreography.active:

                mode = self.choreography.current_act

            elif self.auto_launch:

                mode = "AUTO"

            elif self.finale.finished:

                mode = "SHOW COMPLETE"

            else:

                mode = "MANUAL"

            pygame.display.set_caption(
                f"{WINDOW_TITLE}"
                f" | FPS: {current_fps:.1f}"
                f" | Particles: {particle_count}"
                f" | LOD: {self.renderer.quality_level}"
                f" | Show: {mode}"
            )

        # ------------------------------------------
        # DISPLAY PRESENTATION
        # ------------------------------------------

        if self.web_ui is not None:

            self.web_ui.render()
        pygame.display.flip()

    # ==============================================
    # ASYNCHRONOUS APPLICATION LOOP
    # ==============================================

    async def run(self):

        while self.running:

            dt = min(
                self.clock.tick(FPS) / 1000.0,
                0.05,
            )

            self.handle_events()

            if not self.running:

                break

            self.update(dt)

            self.render()

            # Yield control to the browser event loop.
            # Required for WebAssembly / Pygbag.

            await asyncio.sleep(0)

        pygame.quit()


# ==================================================
# ASYNCHRONOUS ENTRY POINT
# ==================================================

async def main():

    app = Application()

    await app.run()


if __name__ == "__main__":

    asyncio.run(main())