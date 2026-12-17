import pygame as pg #imports pygame with shorthand of pg
from settings import * #imports everything from settings.py
from pygame.sprite import Sprite #imports Sprite class
from os import path #imports path to let us use our system's directory system
from utils import *
from random import randint

vec = pg.math.Vector2
 
def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)
 

def collide_with_walls(sprite, group, dir):
    hits = [wall for wall in group if sprite.hit_rect.colliderect(wall.rect)]

    if hits:
        if dir == 'x':
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x

        if dir == 'y':
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

        return True

    return False

 
class Player(Sprite): #creates class Player
    def __init__(self, game, x, y): #method that initializes Sprite, only runs once
        self.groups = game.all_sprites #gets all of the sprite images
        Sprite.__init__(self, self.groups) #initializes Sprite
        self.game = game
        self.coins = 0
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = self.spritesheet.get_image(0,0, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        self.load_images()
        # Display the first player animation frame
        self.image = self.idle_frames[0]
        # self.image.fill(WHITE) #fills the character white
        self.rect = self.image.get_rect() #draws rectangle for character
        self.hit_rect = PLAYER_HIT_RECT
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        # animation stuff
        self.last_update = 0
        self.current_frame = 0
        self.dir = "none"
        self.coins = 0
        self.jumping = False
        self.wall_sliding = False
        self.wall_jump_ready = True
        self.move_input = 0 
        self.cofric = -0.1
        self.last_jump_time = 0
        self.last_jump_time = -150
        self.jump_cooldown = 150  # Cooldown in milliseconds
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.spawn_pos = self.pos.copy()
        print('player instantiated')
        print(self.pos)


    def get_keys(self):
        # self.dir = "none"
        keys = pg.key.get_pressed()
        self.acc.x = 0
        self.move_input = 0 # default you (human) player is not pressing anything
        if keys[pg.K_LEFT] or keys[pg.K_a]: #checks if left arrow or "a" key is pressed
            # self.vel.x = -PLAYER_SPEED #makes player_speed negative on the x axis
            self.acc.x = -PLAYER_ACC
            self.move_input = -1 # means you (human) player is pressing left

            #self.vx = -PLAYER_SPEED 
        if keys[pg.K_RIGHT] or keys[pg.K_d]: #checks if right arrow or "d" key is pressed
            # self.vel.x = PLAYER_SPEED #makes player_speed positive on x_axis
            self.acc.x = PLAYER_ACC
            self.move_input = 1 # means you (human) player is pressing right

            #self.vx = PLAYER_SPEED #
        # if keys[pg.K_UP] or keys[pg.K_w]: #checks if up arrow or "w" key is pressed
        #     # self.vel.y = -PLAYER_SPEED 
        #     self.acc.y = -PLAYER_ACC
        #     #self.vy = -PLAYER_SPEED #makes player_speed negative on y_axis since top left is (0,0)
        # if keys[pg.K_DOWN] or keys[pg.K_s]: #checks if down arrow or "s" key is pressed
        #     # self.vel.y = PLAYER_SPEED
        #     self.acc.y = PLAYER_ACC
        #     #self.vy = PLAYER_SPEED #makes player_speed positive on y_axis

        # if self.vel.x != 0 and self.vel.y != 0:
        #     self.vel *= 0.7071


    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if self.dir == "none":
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.dir == "right":
            pass

    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE), # taling the frames starting at the top left
                            self.spritesheet.get_image(64,0,TILESIZE, TILESIZE), # after 1 tilesize which is the length of the frame
                            ]
        self.run_frames = [self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE),
                           self.spritesheet.get_image(64, 0, TILESIZE, TILESIZE)]

    
    def jump(self):

        # Make a small rectangle underneath the player to check for the floor
        ground_check = self.hit_rect.copy()
        ground_check.y += 2

        # Check if the player is touching any platform
        grounded = any(ground_check.colliderect(wall.rect)
                       for wall in self.game.all_walls)

        # Make a small rectangle on the player's left side
        left_check = self.hit_rect.copy()
        left_check.width = 3
        left_check.right = self.hit_rect.left + 1

        # Make a small rectangle on the player's right side
        right_check = self.hit_rect.copy()
        right_check.width = 3
        right_check.left = self.hit_rect.right - 1

        # Check if there is a wall touching either side
        left_wall = any(left_check.colliderect(wall.rect)
                        for wall in self.game.all_walls)

        right_wall = any(right_check.colliderect(wall.rect)
                         for wall in self.game.all_walls)

        # Normal jump: only allowed when standing on a platform
        if grounded and not self.jumping:
            self.vel.y = -PLAYER_JUMP
            self.jumping = True

        # Wall jump: only allowed when touching a wall
        elif (left_wall or right_wall) and self.wall_jump_ready:

            # Give the player upward velocity
            self.vel.y = -PLAYER_JUMP

            # Push the player away from whichever wall they're touching
            if left_wall:
                self.vel.x = 8
            else:
                self.vel.x = -8

            # Mark that the player has jumped
            self.jumping = True
            self.wall_jump_ready = False


    def respawn(self):
        self.pos = self.spawn_pos.copy()
        self.vel = vec(0, 0)
        self.acc = vec(0, 0)
        self.jumping = False

        self.hit_rect.center = self.pos
        self.rect.center = self.hit_rect.center






    
    def break_block(self):
        # Give the player some extra reach around their body
        reach = self.rect.inflate(16, 16)

        # Look through the breakable blocks
        for block in self.game.all_breakable.sprites():
            if reach.colliderect(block.rect):

                # Save the block's position before removing it
                block_x = block.rect.centerx
                block_y = block.rect.top

                # Create the floating message at the block's position
                FloatingText(self.game, block_x, block_y)

                # Remove the block from the game
                block.kill()
                return


    
    def is_jumping(self):
        if self.vel.y > 0:
            hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
            if hits:
                self.jumping = False
    
    def update(self):
        self.animate()
        self.is_jumping()
        self.acc = vec(0,PLAYER_GRAV)
        self.get_keys()
        self.acc.x += self.vel.x * PLAYER_FRIC
        # self.acc.y += self.vel.y * PLAYER_FRIC
        self.vel += self.acc
        if self.vel.y > 18:
            self.vel.y = 18
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        if hits:
            for i in range(8):
                p = Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.coins += 1
            self.game.pickup_snd.play()
            self.game.score += 1
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y

        # Check if the player is sliding against a wall
        # this line assumes that the player is not sliding (For now)
        self.wall_sliding = False

        if self.vel.y > 0 and self.move_input != 0: # only check for a wall if the player is falling and pressing a direction
            wall_check = self.hit_rect.copy()
            wall_check.width = 4

            # Check the left side
            if self.move_input < 0:
                wall_check.right = self.hit_rect.left + 2

            # else check the right side
            else:
                wall_check.left = self.hit_rect.right - 2

            # goes through all the walls in the level
            for wall in self.game.all_walls:
                if wall_check.colliderect(wall.rect): # if hitbox touching wall start the sliding mechanic
                    self.wall_sliding = True
                    self.vel.y = min(self.vel.y, 2) # limit faling speed
                    break

        if collide_with_walls(self, self.game.all_walls, 'y'):
            self.jumping = False

        self.rect.center = self.hit_rect.center



class FloatingText(Sprite):
    def __init__(self, game, x, y):
        # Add the message to the main sprite group
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)

        self.game = game

        # Create the text image
        font = pg.font.SysFont("arial", 20, bold=True)
        self.image = font.render("BLOCK BROKEN!", True, (255, 220, 80))

        # Place the message where the block used to be
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        # Remember when the message appeared
        self.spawn_time = pg.time.get_ticks()

    def update(self):
        # Make the message float upward
        self.rect.y -= 1

        # Remove it after one second
        if pg.time.get_ticks() - self.spawn_time > 1000:
            self.kill()




class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png")) # finds the spritesheet
        self.image = self.spritesheet.get_image(0,0, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK) # the background black
        self.load_images() # loading images
        self.image = self.wall_image.copy()
        self.rect = self.image.get_rect() #draws rectangle for character
        self.vx, self.vy = 0, 0
        self.x = x * TILESIZE
        self.y = y * TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

    def load_images(self):
        # Load the one wall image from the spritesheet
        self.wall_image = self.spritesheet.get_image(
            TILESIZE * 12, 0, TILESIZE, TILESIZE
        )
        self.wall_image.set_colorkey(BLACK)





class BreakableWall(Wall):
    def __init__(self, game, x, y):
        # Set up the normal wall properties first
        super().__init__(game, x, y)

        # Track this block separately so the player can break it
        game.all_breakable.add(self)

        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.load_images()

        # Use the breakable wall image
        self.image = self.wall_image.copy()
        self.image.set_colorkey(BLACK)

        # Create the rectangle and put it back at its map position
        self.rect = self.image.get_rect()
        self.rect.x = x * TILESIZE
        self.rect.y = y * TILESIZE

    def load_images(self):
        # Load the breakable wall sprite
        self.wall_image = self.spritesheet.get_image(
            TILESIZE * 14, 0, TILESIZE, TILESIZE
        )
        self.wall_image.set_colorkey(BLACK)

class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.load_images()
        # self.image = pg.Surface((TILESIZE, TILESIZE))
        # Start with the first coin animation frame
        self.image = self.idle_frames[0]
        # self.image.fill(RED)
        # pg.draw.circle(self.image, (YELLOW), (16, 16), 16)
        self.rect = self.image.get_rect()
        self.image.set_colorkey(BLACK)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        # self.x = x*TILESIZE
        # self.y = y*TILESIZE
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        self.last_update = 0
        self.current_frame = 0
        # print("wall initialized")
        print(self.rect.x)
        print(self.rect.y)
    def load_images(self):
                self.idle_frames = [self.spritesheet.get_image(256,0,TILESIZE, TILESIZE),
                                    self.spritesheet.get_image(320,0,TILESIZE, TILESIZE)
                                    ]
                
    def animate(self):
            # use the time element to get now
            now = pg.time.get_ticks()
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.image.set_colorkey(BLACK)
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def update(self):
        self.animate()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
 
class Mob(Sprite):
    def __init__(self, game, x, y): #method that initializes Sprite, only runs once
        self.groups = game.all_sprites, game.all_mobs #gets all of the sprite images
        Sprite.__init__(self, self.groups) #initializes Sprite
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png")) # finds the spritesheet
        self.image = self.spritesheet.get_image(0,0, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK) # the background black
        self.load_images() # loading images
        # Display the first mob frame instead of a blank square
        self.image = self.idle_frames[0]
        self.rect = self.image.get_rect() #draws rectangle for character
        self.speed = 1
        self.vx, self.vy = 500,0
        self.speed = 100
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.x = x * TILESIZE
        self.y = y * TILESIZE
        self.dir = "none"
        self.last_update = 0
        self.current_frame = 0
        self.hit_rect = MOB_HIT_RECT
        print("mob initialized")
        

    def load_images(self):
            self.idle_frames = [self.spritesheet.get_image(128,0,TILESIZE, TILESIZE),
                                self.spritesheet.get_image(192,0,TILESIZE, TILESIZE)
                                ]
            self.run_frames = [self.spritesheet.get_image(128,0,TILESIZE, TILESIZE),
                                self.spritesheet.get_image(192,0,TILESIZE, TILESIZE)
                                ]    
    def animate(self):
            now = pg.time.get_ticks()
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.image.set_colorkey(BLACK)
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom    
            # uses autocomplete by creating a chase method using pos bectors and obj as a parameter
    # using autocomplete by creating a chase method using pos vectors and obj as a parameter.
    def chase(self, obj):
        if self.pos.x < obj.pos.x:
            self.vel.x = self.speed
            self.dir = "right"
        elif self.pos.x > obj.pos.x:
            self.vel.x = -self.speed
            self.dir = "left"
        else:
            self.vel.x = 0

        if self.pos.y < obj.pos.y:
            self.vel.y = self.speed
        elif self.pos.y > obj.pos.y:
            self.vel.y = -self.speed
        else:
            self.vel.y = 0
            
    def update(self):
        self.animate()
        self.chase(self.game.player)
        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8, TILESIZE/8))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180, 180), randint(-180, 180))
        self.pos = vec(x, y)
        self.speed = 5
        # Track spawn time in milliseconds using pygame ticks directly
        self.spawn_time = pg.time.get_ticks()

    def update(self):
        # Check if 1000 milliseconds (which is ticks have) passed --> then it kills the particle
        if pg.time.get_ticks() - self.spawn_time > 1000:
            self.kill()

        self.pos += self.vel * self.speed * self.game.dt
        # Use center for vector-to-rect assignment to avoid float errors
        self.rect.center = self.pos

    
    # def load_images(self):
    #             self.idle_frames = [self.spritesheet.get_image(TILESIZE * 4,0,TILESIZE, TILESIZE)]
    



class Exit(Sprite):
    def __init__(self, game, x, y):
        # Add the exit to the sprite groups
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game

        # Load the spritesheet
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        # Load the exit animation frames
        self.load_images()
        # Get the first image from the spritesheet
        self.image = self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.image.set_colorkey(BLACK)
        # Set the exit's position using the map coordinates
        self.pos = vec(x * TILESIZE, y * TILESIZE)
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

        # Set up the animation
        self.last_update = 0
        self.current_frame = 0

    def load_images(self):
        # Load the two exit animation frames
        self.idle_frames = [
            self.spritesheet.get_image(0, 64, TILESIZE, TILESIZE),
            self.spritesheet.get_image(0, 64, TILESIZE, TILESIZE)
        ]

    def animate(self):
        now = pg.time.get_ticks()

        # Switch between the exit images every 350 milliseconds
        if now - self.last_update > 350:
            self.last_update = now
            self.current_frame = (
                self.current_frame + 1
            ) % len(self.idle_frames)

            bottom = self.rect.bottom
            self.image = self.idle_frames[self.current_frame]
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            self.rect.bottom = bottom

    def update(self):
        self.animate()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

