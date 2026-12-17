# This file was created by Vivaan Soni
# This file contains all my obstacles so the sprites.py does not get overloaded

import math
import pygame as pg
from pygame.sprite import Sprite
from settings import TILESIZE
from sprites import Particle


class Obstacle(Sprite):
    def __init__(self, game):
        # Put every obstacle on the screen and in the obstacle collision group
        Sprite.__init__(self, game.all_sprites, game.all_obstacles)
        self.game = game
        self.active = True


class Laser(Obstacle):
    def __init__(self, game, x, y):
        Obstacle.__init__(self, game)

        # The L map tile marks the left end of a laser that points right
        self.length = TILESIZE * 5
        self.image = pg.Surface((self.length, 12), pg.SRCALPHA)
        self.rect = self.image.get_rect(
            topleft=(x * TILESIZE, y * TILESIZE + TILESIZE // 2 - 6)
        )

        # The laser turns off briefly so the player has a chance to pass
        self.active_time = 1.4
        self.inactive_time = 1.0
        self.phase_time = 0
        self.active = True

        # Control how often the laser creates a particle
        self.particle_delay = 0.06
        self.particle_time = 0

        self.draw_laser()

    def draw_laser(self):
        # Clear the old beam image before drawing the new state
        self.image.fill((0, 0, 0, 0))

        if self.active:
            # Draw a bright beam with a darker glow around it
            pg.draw.rect(self.image, (130, 20, 35), (0, 2, self.length, 8))
            pg.draw.line(
                self.image,
                (255, 65, 85),
                (0, 6),
                (self.length, 6),
                3
            )
        else:
            # Keep a dim line visible while the laser is switched off
            pg.draw.line(
                self.image,
                (75, 35, 45),
                (0, 6),
                (self.length, 6),
                2
            )

    def update(self):
        # Count how long the laser has been in its current state
        self.phase_time += self.game.dt

        if self.active and self.phase_time >= self.active_time:
            self.active = False
            self.phase_time = 0
            self.particle_time = 0

        elif not self.active and self.phase_time >= self.inactive_time:
            self.active = True
            self.phase_time = 0

        # Draw the beam again so its appearance matches its current state
        self.draw_laser()

        if self.active:
            # Create a line of particles while the laser is turned on
            self.particle_time += self.game.dt

            while self.particle_time >= self.particle_delay:
                particle = Particle(
                    self.game,
                    self.rect.left + 4,
                    self.rect.centery
                )

                # Override the random velocity so it moves straight right
                particle.vel = pg.Vector2(36, 0)
                particle.speed = 5
                particle.image.fill((255, 75, 95))

                self.particle_time -= self.particle_delay


class Tripwire(Obstacle):
    def __init__(self, game, x, y):
        Obstacle.__init__(self, game)

        # The T map tile marks the left end of a four-tile tripwire
        self.length = TILESIZE * 4
        self.image = pg.Surface((self.length, 10), pg.SRCALPHA)
        self.rect = self.image.get_rect(
            topleft=(x * TILESIZE, y * TILESIZE + TILESIZE // 2 - 5)
        )

        # Draw two small anchors with a thin line between them
        pg.draw.line(
            self.image,
            (255, 95, 65),
            (3, 5),
            (self.length - 4, 5),
            2
        )
        pg.draw.circle(self.image, (255, 170, 95), (3, 5), 4)
        pg.draw.circle(self.image, (255, 170, 95), (self.length - 4, 5), 4)


class Mine(Obstacle):
    def __init__(self, game, x, y):
        Obstacle.__init__(self, game)

        # Keep the mine small so it fits neatly inside one map tile
        self.image = pg.Surface((TILESIZE - 8, TILESIZE - 8), pg.SRCALPHA)
        self.rect = self.image.get_rect(
            center=(x * TILESIZE + TILESIZE // 2,
                    y * TILESIZE + TILESIZE // 2)
        )

    def update(self):
        # Gently pulse the red light instead of making a large flash
        brightness = int(
            125 + 85 * (0.5 + 0.5 * math.sin(pg.time.get_ticks() / 150))
        )

        self.image.fill((0, 0, 0, 0))

        # Draw the dark metal base
        center = (self.image.get_width() // 2, self.image.get_height() // 2)
        pg.draw.circle(self.image, (45, 48, 58), center, 11)
        pg.draw.circle(self.image, (100, 35, 40), center, 7, 2)

        # The center light slowly brightens and dims
        pg.draw.circle(self.image, (brightness, 20, 25), center, 4)


class Spike(Obstacle):
    def __init__(self, game, x, y):
        Obstacle.__init__(self, game)

        # Spikes occupy the lower half of the tile
        self.image = pg.Surface((TILESIZE, TILESIZE // 2), pg.SRCALPHA)
        self.rect = self.image.get_rect(
            topleft=(x * TILESIZE, y * TILESIZE + TILESIZE // 2)
        )

        # Draw three metal spikes across the tile
        spike_width = TILESIZE // 3

        for i in range(3):
            left = i * spike_width
            middle = left + spike_width // 2
            right = left + spike_width

            pg.draw.polygon(
                self.image,
                (185, 195, 210),
                [(left, TILESIZE // 2),
                 (middle, 0),
                 (right, TILESIZE // 2)]
            )


class MovingHazard(Obstacle):
    def __init__(self, game, x, y):
        Obstacle.__init__(self, game)

        # Make a simple glowing orb for the moving hazard
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        pg.draw.circle(
            self.image,
            (45, 125, 220),
            (TILESIZE // 2, TILESIZE // 2),
            TILESIZE // 3
        )
        pg.draw.circle(
            self.image,
            (190, 230, 255),
            (TILESIZE // 2, TILESIZE // 2),
            TILESIZE // 7
        )

        self.rect = self.image.get_rect()
        self.rect.center = (
            x * TILESIZE + TILESIZE // 2,
            y * TILESIZE + TILESIZE // 2
        )

        # Move back and forth around the tile where the H was placed
        self.pos = pg.Vector2(self.rect.centerx, self.rect.centery)
        self.left_bound = self.pos.x - TILESIZE * 2
        self.right_bound = self.pos.x + TILESIZE * 2
        self.speed = 90
        self.direction = 1

    def update(self):
        # Move horizontally using the game's frame time
        self.pos.x += self.speed * self.direction * self.game.dt

        # Turn around when the orb reaches either end of its patrol
        if self.pos.x >= self.right_bound:
            self.pos.x = self.right_bound
            self.direction = -1

        elif self.pos.x <= self.left_bound:
            self.pos.x = self.left_bound
            self.direction = 1

        self.rect.centerx = round(self.pos.x)
