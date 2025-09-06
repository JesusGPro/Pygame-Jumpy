import pygame as pg
import random
from settings import *
from sprites import *
from os import path
from simple_orm import SimpleORM
import time

class Game:
    def __init__(self):
        # Initialize the game window etc
        pg.init()
        pg.mixer.init()
        pg.display.set_caption(TITLE)
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        self.clock = pg.time.Clock()
        self.running = True
        # To get the closer match to our font in the user's system
        self.font_name = pg.font.match_font(FONT_NAME)
        self.load_data()
        
        # Initialize the database and create the table once
        self.db = SimpleORM('platformer_data')
        self.fields = ['player', 'score', 'time']
        self.types = ['TEXT', 'INTEGER', 'TEXT']
        self.db.create_table('games', self.fields, self.types)
        
        self.player_name = ""
        self.mob_freq = MOB_FREQ


    def load_data(self):
        # Load high score from file
        self.dir = path.dirname(__file__) # Get the directory in which we are
        image_dir = path.join(self.dir, 'img')
        
        # with open(path.join(self.dir, HIGH_SCORE_FILE), 'r') as f:
        #     try:
        #         self.high_score = int(f.read())
        #     except:
        #         self.high_score = 0


        # load spritesheet image
        self.spritesheet = Spritesheet(path.join(image_dir, SPRITESHEET))
        # Adding cloud images
        self.cloud_images = []
        for i in range(1, 4):
            self.cloud_images.append(pg.image.load(path.join(image_dir, f'cloud{i}.png')).convert())
        # Adding sound
        self.coin_images = []
        for i in range(1, 5):
            self.coin_images.append(pg.image.load(path.join(image_dir, f'gold_{i}.png')).convert())
        
        for i, image in enumerate(self.coin_images):
            self.coin_images[i] = pg.transform.scale(image, (image.get_width() // 2.2, image.get_height() // 2.2))
            
        self.snd_dir = path.join(self.dir, 'snd')
        self.jump_sound = pg.mixer.Sound(path.join(self.snd_dir, 'Jump33.wav'))
        self.boost_sound = pg.mixer.Sound(path.join(self.snd_dir, 'PowerUp8.wav'))
        self.coin_sound = pg.mixer.Sound(path.join(self.snd_dir, 'Pickup.wav'))

    def new(self):
        self.score = 0
        self.all_sprites = pg.sprite.LayeredUpdates()
        self.platforms = pg.sprite.Group()
        self.powerups = pg.sprite.Group()
        self.mobs = pg.sprite.Group()
        self.clouds = pg.sprite.Group()
        self.player = Player(self)
        for plat in PLATFORM_LIST:
            Platform(self, *plat)
        self.mob_timer = 0
        pg.mixer.music.load(path.join(self.snd_dir, 'one_0.ogg'))
        for i in range(10):
            c = Cloud(self)
            c.rect.y += 500
        self.run()

    def run(self):
        # Main game loop
        pg.mixer.music.play(loops=-1)
        self.playing = True
        while self.playing:
            self.clock.tick(FPS)
            self.events()
            self.update()
            self.draw()
        pg.mixer.music.fadeout(700)

    def update(self):
        global MOB_FREQ
        MOB_FREQ = self.mob_freq  # Reset MOB_FREQ at the start of each game
        # Update game state
        self.all_sprites.update()
        now = pg.time.get_ticks()
        if now - self.mob_timer > MOB_FREQ + random.choice([-1000, -500, 0, 500, 1000]):
            self.mob_timer = now
            Mob(self)
        mob_hits = pg.sprite.spritecollide(self.player, self.mobs, False, pg.sprite.collide_mask)
        if mob_hits:
            self.playing = False

        if self.player.vel.y > 0:
            hits = pg.sprite.spritecollide(self.player, self.platforms, False)
            if hits:
                lowest = hits[0]
                for hit in hits:
                    if hit.rect.bottom > lowest.rect.bottom:
                        lowest = hit
                if self.player.pos.x < lowest.rect.right + 10 and \
                   self.player.pos.x > lowest.rect.left - 10:
                    if self.player.pos.y < lowest.rect.centery:
                        self.player.pos.y = lowest.rect.top
                        self.player.vel.y = 0
                        self.player.jumping = False

        if self.player.rect.top <= HEIGHT / 4:
            if random.randrange(100) < 10:
                Cloud(self)
            self.player.pos.y += max(abs(self.player.vel.y / 2), 2)

            for cloud in self.clouds:
                cloud.rect.y += max(abs(self.player.vel.y), 2)
            for mob in self.mobs:
                mob.rect.y += max(abs(self.player.vel.y), 2)
            for plat in self.platforms:
                plat.rect.y += max(abs(self.player.vel.y), 2)
                if plat.rect.top >= HEIGHT:
                    plat.kill()
                    self.score += 10

        pow_hits = pg.sprite.spritecollide(self.player, self.powerups, True)
        for pow in pow_hits:
            if pow.type == 'boost':
                self.boost_sound.play()
                self.player.vel.y = -BOOST_POWER
                self.player.jumping = False
            elif pow.type == 'coin':
                self.coin_sound.play()
                self.score += 50

        if self.player.rect.bottom > HEIGHT:
            for sprite in self.all_sprites:
                sprite.rect.y -= max(self.player.vel.y, 10)
                if sprite.rect.bottom < 0:
                    sprite.kill()
        
        if len(self.platforms) == 0:
            self.playing = False

        if self.score > 2000 and MOB_FREQ > 500: 
        # For highest scores, decrease frequency by 100
            MOB_FREQ -= 50 
        elif self.score > 1000 and MOB_FREQ > 600: 
        # For mid-range scores, decrease frequency by 50
            MOB_FREQ -= 25

        while len(self.platforms) < 6:
            width = random.randrange(50, 100)
            Platform(self, random.randrange(0, WIDTH - width),
                random.randrange(-75, -30))


    def events(self):
        # Handle Game Loop - events
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.playing:
                    self.playing = False
                self.running = False
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE:
                    self.player.jump()
                    
            if event.type == pg.KEYUP:
                if event.key == pg.K_SPACE:
                    self.player.jump_cut()


    def draw(self):
        # Draw everything on the screen. Game Loop - draw
        self.screen.fill(BGCOLOR)
        self.all_sprites.draw(self.screen)
        self.draw_text(str(self.score), 22, WHITE, WIDTH / 2 , 15)
        pg.display.flip()

    def show_start_screen(self):
        # Show the start screen
        pg.mixer.music.load(path.join(self.snd_dir, 'Stage1.ogg'))
        pg.mixer.music.play(loops=-1)
        self.screen.fill(BGCOLOR)
        self.draw_text(TITLE, 48, WHITE, WIDTH / 2, HEIGHT / 4)
        self.player_name = self.get_player_name()
        self.draw_text("Arrow keys to move, Space to jump", 22, WHITE, WIDTH / 2, HEIGHT / 2 + 100)
        self.draw_text("Press any key to start", 22, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        # self.draw_text("High Score: " + str(self.high_score), 22, WHITE, WIDTH / 2, 15)
        pg.display.flip()
        self.wait_for_key()
        pg.mixer.music.fadeout(700)

    def show_go_screen(self):
        pg.mixer.music.load(path.join(self.snd_dir, 'Stage1.ogg'))
        pg.mixer.music.play(loops=-1)
        # Show the game over screen
        if not self.running:
            return
        
        # Save the game data to the database
        data = [self.player_name, self.score, time.strftime('%Y-%m-%d %H:%M', time.localtime())]
        self.db.insert('games', self.fields, data)

        # Retrieve the top 3 scores
        winners = self.db.select_top_scores('games', 'score', 3)

        self.screen.fill(BGCOLOR)
        self.draw_text("Game Over", 48, WHITE, WIDTH / 2, HEIGHT / 4)
        self.draw_text("Score: " + str(self.score), 22, WHITE, WIDTH / 2, HEIGHT / 2)
        
        # Display the high scores
        self.draw_text("Top 3 High Scores", 22, GOLD, WIDTH / 2, HEIGHT / 2 + 60)
        y_offset = HEIGHT / 2 + 90
        for i, winner in enumerate(winners):
            # The winner tuple is (id, player, score, time)
            score_text = f"#{i+1}: {winner[1]} - {winner[2]} ({winner[3]})"
            self.draw_text(score_text, 18, WHITE, WIDTH / 2, y_offset)
            y_offset += 25
            
        self.draw_text("Press any key to restart", 22, WHITE, WIDTH / 2, HEIGHT * 3 / 4 + 50)
        
        # if self.score > self.high_score:
        #     self.high_score = self.score
        #     self.draw_text("New High Score!", 22, GOLD, WIDTH / 2, HEIGHT / 2 + 40)
        #     with open(path.join(self.dir, HIGH_SCORE_FILE), 'w') as f:
        #         f.write(str(self.score))
        # else:
        #     self.draw_text("High Score: " + str(self.high_score), 22, WHITE, WIDTH / 2, HEIGHT / 2 + 40)

        pg.display.flip()
        self.wait_for_key()
        pg.mixer.music.fadeout(700)

    def wait_for_key(self):
        # Wait for a key press to continue
        waiting = True
        while waiting:
            self.clock.tick(FPS)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    waiting = False
                    self.running = False
                elif event.type == pg.KEYUP:
                    waiting = False

    def get_player_name(self):
        # Handles the event loop for player name input
        self.input_text = ""
        self.input_active = False

        input_box_width = 200
        input_box_height = 32
        self.input_box = pg.Rect(WIDTH / 2 - input_box_width / 2, HEIGHT / 2 + 30, input_box_width, input_box_height)

        waiting_for_name = True
        while waiting_for_name:
            self.clock.tick(FPS)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    quit()
                elif event.type == pg.MOUSEBUTTONDOWN:
                    if self.input_box.collidepoint(event.pos):
                        self.input_active = True
                    else:
                        self.input_active = False
                elif event.type == pg.KEYDOWN:
                    if self.input_active:
                        if event.key == pg.K_RETURN:
                            waiting_for_name = False
                        elif event.key == pg.K_BACKSPACE:
                            self.input_text = self.input_text[:-1]
                        elif len(self.input_text) < 30:
                            self.input_text += event.unicode
            self.draw_player_name()

        return self.input_text

    def draw_player_name(self):
        self.screen.fill(BGCOLOR)
        self.draw_text(TITLE, 48, WHITE, WIDTH / 2, HEIGHT / 4)
        self.draw_text("Enter your name:", 22, YELLOW, WIDTH / 2, 250)
        
        # Draw the input box
        color = ACTIVE_COLOR if self.input_active else INACTIVE_COLOR
        pg.draw.rect(self.screen, color, self.input_box, 2)

        # Render the text inside the box
        text_surface = pg.font.Font(self.font_name, 22).render(self.input_text, True, WHITE)
        self.screen.blit(text_surface, (self.input_box.x + 5, self.input_box.y + 5))
        
        # Adjust the width of the input box based on the text
        self.input_box.width = max(200, text_surface.get_width() + 10)

        # Draw other start screen elements
        self.draw_text("Arrow keys to move, Space to jump", 22, WHITE, WIDTH / 2, HEIGHT / 2 + 100)
        self.draw_text("Press any key to start", 22, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        # self.draw_text("High Score: " + str(self.high_score), 22, WHITE, WIDTH / 2, 15)

        pg.display.flip()
        
    def draw_text(self, text, size, color, x, y):
        font = pg.font.Font(self.font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x, y)
        self.screen.blit(text_surface, text_rect)

g = Game()
g.show_start_screen()

while g.running:
    g.new()
    g.show_go_screen()

pg.quit()
