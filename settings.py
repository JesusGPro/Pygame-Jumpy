import os

TITLE = "Jumpy Game!"

# Game options/settings
# Define the screen dimensions and frames per second
WIDTH = 480
HEIGHT = 600
FPS = 60
FONT_NAME = 'arial'
SPRITESHEET = 'spritesheet_jumper.png'
BOOST_POWER = 30
POW_SPAWN_PCT = 7
COIN_SPAWN_PCT = 20
MOB_FREQ = 2500  # milliseconds
PLAYER_LAYER = 2
PLATFORM_LAYER = 1
POW_LAYER = 1
COIN_LAYER = 1
MOB_LAYER = 2
CLOUD_LAYER = 0

# Player settings
PLAYER_ACC = 0.5  # Player acceleration
PLAYER_FRICTION = -0.12  # Friction applied to the player
PLAYER_GRAV = 0.5  # Gravity applied to the player
PLAYER_JUMP = 18
HIGH_SCORE_FILE = "highscore.txt"

# Starting platforms
PLATFORM_LIST = [(0, HEIGHT - 60),
                 (WIDTH / 2 - 50, HEIGHT * 3 / 4 - 50),
                 (125, HEIGHT - 350),
                 (350, 200),
                 (175, 100),
                 ]


# Define RGB colors
WHITE = (255, 255, 255)
SILVER = (192, 192, 192)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
BRONZE = (205, 127, 50)  
GREEN = (0, 255, 0)
GOLD = (255, 215, 0)  
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
MAGENTA = (255, 0, 255)
CIAN = (0, 255, 255)
LIGHT_BLUE = (0, 155, 155)
BGCOLOR = (0, 100, 255)  # Light blue background color

ACTIVE_COLOR = YELLOW  # Yellow
INACTIVE_COLOR = WHITE  # Dark gray
