# This file was made by Vivaan Soni:
'''
Why are we making game a class?
Why is it capitalized?
What is init?
What is pass?
 
Data types: boolean, JSON, strings
 
Input (events): Keyboard input, mouse click, voice,
power button, eye tracking, camera, gyroscoping, electrostatic, location, volume, microphone
 
Process: cursor position, position of player, score, enemy position, velocity, aim in FPS,
 
Output: graphics - things are drawn, sound - jump, power up, wakling, haptics

Name: Shadow Runner

Goals: Reach the end portal of each level before your light source runs out, collecting light orbs to restore your timer.

Rules: You can only jump while touching a solid surface; standing in total darkness slowly drains your light meter; you must collect at least 3 light orbs to unlock the exit portal.

Feedback: Player glows brighter when collecting orbs; screen edges vignette red when light is critically low; light orbs play a high-pitched chime and shrink when collected.

Freedom: You can dash horizontally in mid-air, double-jump, and wall-slide. You cannot attack enemies directly or move backward once a section's screen-lock triggers.

Mechanics: 2D platforming physics (gravity, acceleration), ray-based light radius around the player, moving hazards with simple back-and-forth patrol paths, collision detection with tilemaps.

additional features ray tracing / casting, Wall sliding.
'''
 
import pygame as pg #importing as pg to make typing pygame easier
from os import path
from settings import * #imports everything from settings.py
from sprites import * #imports everything from sprites.py
from utils import *
import math
from obstacles import *

class Game: #initializing class Game
    def __init__(self):
        pg.init() #initializing pygame
        pg.mixer.init() #initializing pygame sound
        self.screen = pg.display.set_mode((WIDTH, HEIGHT)) #setting screen size to 800x600 from settings.py
        print("game initialized...")
        pg.display.set_caption(TITLE) #changing window name to TITLE from settings.py
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()
        self.high_score = 0
        self.score = 0

        # Keep track of which level the player is on
        self.current_level = 1

        # List all the maps in the order they should load

# Store all five levels in the order they should load
        self.level_files = [
            "level1.txt",
            "level2.txt",
            "level3.txt",
            "level4.txt",
            "level5.txt"
        ]


        # Check whether the player has beaten every level
        self.game_finished = False

        # Store when a level was completed
        self.level_complete_time = 0


    def draw_light_rays(self, t):
# Set the center point where all the light rays begin
        center = (WIDTH // 2, HEIGHT // 2 - 100)


        # Create 36 individual light rays
        for i in range(36):


            # Calculate the angle of each ray
            # The time value makes the rays rotate slowly
            angle = (i / 36) * math.pi * 2 + t * 0.12


            # Calculate the ending x position of each ray
            end_x = center[0] + math.cos(angle) * 400


            # Calculate the ending y position of each ray
            end_y = center[1] + math.sin(angle) * 300


            # Draw the ray from the center to its endpoint
            pg.draw.line(
                self.screen,
                (15, 30, 55),
                center,
                (int(end_x), int(end_y)),
                1
            )



    def draw_glowing_orb(self, t):

        # Set the position of the glowing orb
        center = (WIDTH // 2, HEIGHT // 2 - 100)

        # Calculate the pulsing size using the sine function
        pulse = int(5 * math.sin(t * 3))

        # Draw the largest outer glow circle
        pg.draw.circle(self.screen, (10, 25, 60), center, 90 + pulse)

        # Draw the middle glow circle
        pg.draw.circle(self.screen, (15, 50, 100), center, 65 + pulse)

        # Draw the smaller inner glow circle
        pg.draw.circle(self.screen, (25, 100, 180), center, 35 + pulse)

        # Draw the bright center of the glowing orb
        pg.draw.circle(self.screen, (120, 210, 255), center, 13)


    def draw_game_title(self):

        # Create the font for the main game title
        title_font = pg.font.SysFont("arial", 65, bold=True)

        # Create the font for the subtitle and instructions
        subtitle_font = pg.font.SysFont("arial", 18)

        # Render the main game title
        title = title_font.render(
            "SHADOW RUNNER",
            True,
            (225, 240, 255)
        )

        # Position the title at the top center of the screen
        self.screen.blit(
            title,
            title.get_rect(center=(WIDTH // 2, 90))
        )

        # Render the subtitle
        subtitle = subtitle_font.render(
            "FIND THE LIGHT. ESCAPE THE DARKNESS.",
            True,
            (110, 180, 220)
        )


        # Create a font for the controls
        controls_font = pg.font.SysFont("arial", 19, bold=True)

        # List the controls that are currently supported
        controls = [
            "A / D or ARROW KEYS  -  MOVE",
            "W  -  JUMP / WALL JUMP",
            "E  -  BREAK NEARBY BLOCKS",
            "R  -  RESPAWN AT START"
        ]

        # Draw each control underneath the subtitle
        for i, control in enumerate(controls):
            control_text = controls_font.render(
                control,
                True,
                (180, 205, 230)
            )

            self.screen.blit(
                control_text,
                control_text.get_rect(center=(WIDTH // 2, 205 + i * 34))
            )


        # Position the subtitle underneath the title
        self.screen.blit(
            subtitle,
            subtitle.get_rect(center=(WIDTH // 2, 140))
        )

        # Render the instructions at the bottom of the screen
        footer = subtitle_font.render(
            "COLLECT LIGHT ORBS  |  REACH THE EXIT",
            True,
            (90, 105, 135)
        )

        # Position the instructions near the bottom
        self.screen.blit(
            footer,
            footer.get_rect(center=(WIDTH // 2, HEIGHT - 45))
        )



    def draw_background(self):

        # Fill the screen with a dark background
        self.screen.fill((5, 7, 18))

        # Store the positions of decorative stars
        stars = [
            (100, 100), (250, 180), (400, 80),
            (600, 150), (750, 90), (900, 200),
            (150, 350), (350, 450), (700, 400),
            (850, 500), (500, 300), (950, 100)
        ]

        # Draw each star as a small blue circle
        for x, y in stars:
            pg.draw.circle(
                self.screen,
                (100, 140, 190),
                (x, y),
                2
            )

    def show_start_screen(self):

        # Create the PLAY button in the center of the screen
        button = pg.Rect(WIDTH // 2 - 100, HEIGHT // 2 - 30, 200, 60)

        # Keep displaying the start screen until the player starts the game
        while self.running:

            # Limit the screen refresh rate
            self.clock.tick(FPS)

            # Get the current position of the mouse
            mouse = pg.mouse.get_pos()

            # Check if the mouse is hovering over the PLAY button
            hovering = button.collidepoint(mouse)

            # Check for player input and window events
            for event in pg.event.get():

                # Close the game if the player clicks the X button
                if event.type == pg.QUIT:
                    self.running = False
                    return False

                # Check if the player clicks the left mouse button
                if event.type == pg.MOUSEBUTTONDOWN:

                    # Start the game if the PLAY button is clicked
                    if event.button == 1 and button.collidepoint(event.pos):
                        return True

            # Fill the screen with a black background
            # Get the current time for the animated effects
            t = pg.time.get_ticks() / 1000

            # Draw the dark background and stars
            self.draw_background()

            # Draw the rotating light rays
            self.draw_light_rays(t)

            # Draw the pulsing glowing orb
            self.draw_glowing_orb(t)

            # Draw the game title and instructions
            self.draw_game_title()


            # Create the font used for the PLAY button
            font = pg.font.SysFont("arial", 30, bold=True)

            # Change the button color when the mouse hovers over it
            if hovering:
                button_color = (70, 130, 200)
            else:
                button_color = (30, 80, 140)

            # Draw the PLAY button with rounded corners
            pg.draw.rect(
                self.screen,
                button_color,
                button,
                border_radius = 10
            )

            # Create the PLAY text
            play_text = font.render("PLAY", True, (255, 255, 255))

            # Position the PLAY text in the center of the button
            self.screen.blit(
                play_text,
                play_text.get_rect(center=button.center)
            )
            pg.display.flip()

        return False


    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt") # assigns the salve file to the fire "highscore.txt"

        self.img_dir = path.join(self.game_dir, 'images')
 
        # sound handling
        self.snd_dir = path.join(self.game_dir, 'audio')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin.mp3")) # gets the file from the audio folder
        self.map = Map(path.join(self.game_dir, map))

        try:
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("hello world!")
            print("file created successfully!")

        except FileExistsError:
            print("File already exists")

        with open(self.game_save_file, 'r') as file:
            try:
                self.high_score = int(file.read())
            except:
                # self.high_score = 0
                print("high score not read...")
                
    def new(self):
        self.level_complete = False
        self.exit_rect = None
        # Load the map for the current level
        self.load_data(self.level_files[self.current_level - 1])
        print(self.map.data)
        self.all_sprites = pg.sprite.Group()
        # Keep track of every obstacle in the current level
        self.all_obstacles = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_breakable = pg.sprite.Group()  # Tracks blocks the player can break


        # Store the exit portal location
        self.exit_rect = None

        # Track whether the level has been completed
        self.level_complete = False
 
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "1":
                    Wall(self, col, row)
                if tile == "M":
                    Mob(self, col, row)
                if tile == "C":
                    Coin(self, col, row)
                if tile == "E":
                    self.exit_rect = pg.Rect(col * TILESIZE,row * TILESIZE,TILESIZE,TILESIZE)
                if tile == "B":
                    BreakableWall(self, col, row)  # Create a breakable block

                elif tile == 'E':
                    Exit(self, col, row)

                # Create the laser
                if tile == "L":
                    Laser(self, col, row)

                # Create the tripwire
                if tile == "T":
                    Tripwire(self, col, row)

                # Create the flashing mine
                if tile == "N":
                    Mine(self, col, row)

                # Create the spikes
                if tile == "S":
                    Spike(self, col, row)

                # Create the moving energy hazard
                if tile == "H":
                    MovingHazard(self, col, row)
            
        # Start the camera at the top-left of the map
        self.camera = pg.Vector2(0, 0)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "P":
                    self.player = Player(self, col, row)

        pg.mixer.music.load(path.join(self.snd_dir, "thetrip.flac"))
        pg.mixer.music.play(loops=-1)

    def run(self):
        self.playing = True
        while self.playing: #will always be True until user exits game where self.running will become False
            self.dt = self.clock.tick(FPS) / 1000
            self.events() #when user launches game, self.running will be True, so it will run the events method
            #self.update()
            self.update() #updates the movement of the white block
            self.draw() #draws the background color
    
    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.score > self.high_score:
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))
                if self.playing:
                    self.playing = False
                self.running = False
            elif event.type == pg.KEYDOWN:
                # Jump when W is pressed
                if event.key == pg.K_w:
                    self.player.jump()

            # Respawn when R is pressed
                if event.key == pg.K_r and self.level_complete == False:
                    self.player.respawn()

    # Break a nearby block when E is pressed
                if event.key == pg.K_e:
                    self.player.break_block()


    def draw_text(self, text, size, color, x, y):
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x, y)
        self.screen.blit(text_surface, text_rect)

    def update(self):

        # Stop normal gameplay while the completion message is showing
        if self.game_finished:
            return

        if self.level_complete:

            # Wait 1.5 seconds before loading the next level
            if pg.time.get_ticks() - self.level_complete_time >= 1500:

                # Move to the next level
                self.current_level += 1

                # Check if another level exists
                if self.current_level <= len(self.level_files):
                    self.new()  # Load the next map

                else:
                    # The player has completed every level
                    self.game_finished = True

            return


        self.all_sprites.update() #updates the position of the block based on vx and vy


        # Check whether the player touches an active obstacle
        for obstacle in self.all_obstacles:
            if obstacle.active and self.player.rect.colliderect(obstacle.rect):

                print("Player hit an obstacle! Restarting level...")

                # Reload the current level
                self.new()
                return
                # Check if the player has collided with a mob
            if pg.sprite.spritecollideany(self.player, self.all_mobs):

                print("Player hit a mob! Restarting level...")

                # Reload the current level
                self.new()

                # Stop this update so the old level isn't processed further
                return

        # Follow the player as they move around the larger map
        self.camera.x = self.player.rect.centerx - WIDTH // 2
        self.camera.y = self.player.rect.centery - HEIGHT // 2

        # Keep the camera inside the map boundaries
        self.camera.x = max(0, min(self.camera.x, self.map.width - WIDTH))
        self.camera.y = max(0, min(self.camera.y, self.map.height - HEIGHT))

        # Check if the player reaches the exit
        if self.exit_rect and self.player.rect.colliderect(self.exit_rect):

        # Require 3 coins to complete the level
            if self.player.coins >= 3:
                self.level_complete = True

                # Start the 1.5 second completion countdown
                self.level_complete_time = pg.time.get_ticks()


    
    def draw_progress_bar(self):

        # Set the position and size of the progress bar
        bar_x = 20
        bar_y = 20
        bar_width = 240
        bar_height = 22

        # The player needs 3 light orbs
        required_orbs = 3

        # Get the player's collected coins, up to 3
        collected = min(self.player.coins, required_orbs)

        # Calculate how much of the bar should be filled
        fill_width = int((collected / required_orbs) * bar_width)

        # Draw the empty background of the bar
        pg.draw.rect(
            self.screen,
            (35, 45, 65),
            (bar_x, bar_y, bar_width, bar_height),
            border_radius=8
        )

    # Draw the filled portion of the bar
        if fill_width > 0:
            pg.draw.rect(
                self.screen,
                (40, 180, 255),
                (bar_x, bar_y, fill_width, bar_height),
                border_radius=8
            )

    # Draw an outline around the entire bar
        pg.draw.rect(
            self.screen,
            WHITE,
            (bar_x, bar_y, bar_width, bar_height),
            2,
            border_radius=8
        )

    # Display the number of collected orbs
        self.draw_text(
            f"LIGHT ORBS: {collected}/{required_orbs}",
            18,
            WHITE,
            bar_x + bar_width // 2,
            bar_y + 27
        )
    def draw(self):
        # this order matters: the first things are on the bottom are the first to be drawn
        self.screen.fill(BGCOLOR) #tells the code which color to fill the background

        # Draw every sprite using the camera's offset
        for sprite in self.all_sprites:
            screen_position = sprite.rect.move(
                -int(self.camera.x),
                -int(self.camera.y)
            )
            self.screen.blit(sprite.image, screen_position)

        self.draw_progress_bar()
        self.draw_text("Frames per second: " + str(floor(1/self.dt) ), 24, WHITE, WIDTH/2, HEIGHT/4)

        # Show the final victory message after the last level
        if self.game_finished:
            self.draw_text(
                "YOU BEAT SHADOW RUNNER!",
                40,
                WHITE,
                WIDTH // 2,
                HEIGHT // 2
            )

        # Show a short message between levels
        elif self.level_complete:
            self.draw_text(
                f"LEVEL {self.current_level} COMPLETE!",
                45,
                WHITE,
                WIDTH // 2,
                HEIGHT // 2
            )

            self.draw_text(
                "Loading next level...",
                25,
                WHITE,
                WIDTH // 2,
                HEIGHT // 2 + 60
            )


        pg.display.flip()


if __name__ == "__main__": #checks if we are in main.py and if we are in main.py, it will initialize Game
    g = Game()

    if g.show_start_screen(): # 
        while g.running: #keeps the window open forever
            g.new()
            g.run()