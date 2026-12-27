#Window Configuration
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Midnight 2027 - Fireworks Engine"

#Simulation Configuration
FPS = 60
GRAVITY = 120.0

#Rendering Configuration
BACKGROUND_COLOR = (5, 5, 15)
FONT_NAME = "Consolas"
FONT_SIZE = 14
PARTICLE_FONT_SIZE = 8

ASCII_CHARS = " .:-=+*#%@ "

# Firework configuration
ROCKET_GRAVITY = 180.0
ROCKET_MIN_SPEED = 300.0
ROCKET_MAX_SPEED = 410.0

TRAIL_EMISSION_RATE = 90.0
EXPLOSION_PARTICLE_COUNT = 150

FIREWORK_COLORS = (
    (255, 232, 173),  # Champagne Gold
    (212, 175, 55),   # Antique Gold
    (234, 196, 119),  # Soft Gold
    (224, 230, 242),  # Platinum Silver
    (191, 203, 221),  # Moonlight Silver
    (255, 245, 230),  # Pearl White
    (187, 160, 223),  # Soft Lavender
    (220, 198, 242),  # Lilac Mist
)

FIREWORK_COLOR_WEIGHTS = (
    20,  # Champagne Gold
    10,  # Antique Gold
    20,  # Soft Gold
    15,  # Platinum Silver
    10,  # Moonlight Silver
    10,  # Pearl White
    10,  # Soft Lavender
    5,   # Lilac Mist
)

# Scenery configuration
SCENERY_SEED = 2027

WATER_LEVEL = 0.80
STAR_COUNT = 180

STAR_COLOR = (130, 150, 190)
MOON_COLOR = (190, 205, 230)

DISTANT_BUILDING_COLOR = (35, 43, 65)
FOREGROUND_BUILDING_COLOR = (65, 75, 100)

WINDOW_LIGHT_COLOR = (210, 170, 100)
WINDOW_DARK_COLOR = (28, 33, 48)

WATER_COLOR = (35, 60, 90)

# Water reflection configuration
REFLECTION_COMPRESSION = 0.23
REFLECTION_INTENSITY = 0.85

WAVE_AMPLITUDE = 18.0
WAVE_FREQUENCY = 0.035
WAVE_SPEED = 2.5

# ==========================================
# PERFORMANCE MANAGEMENT
# ==========================================

MAX_ACTIVE_PARTICLES = 1800
MAX_ACTIVE_FIREWORKS = 2

AUTO_LAUNCH_MIN_INTERVAL = 1.2
AUTO_LAUNCH_MAX_INTERVAL = 2.2