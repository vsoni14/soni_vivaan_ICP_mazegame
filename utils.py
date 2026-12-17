import pygame as pg
from settings import *
from math import floor

class Map:
    
    def __init__(self, filename):
        # Read the existing map from level1.txt
        with open(filename, 'rt') as f:
            rows = [line.strip() for line in f if line.strip()]

        # Don't allow a map that is already too large
        if len(rows) > 64:
            raise ValueError("Your map has more than 64 rows!")

        # Check that no individual row is wider than 64 tiles
        for row_num, row in enumerate(rows, start=1):
            if len(row) > 64:
                raise ValueError(f"Row {row_num} has {len(row)} characters. Maximum is 64.")

        # Add empty spaces to the right of shorter rows
        self.data = [row.ljust(64, '.') for row in rows]

        # Add empty rows to the bottom until we reach 64
        while len(self.data) < 64:
            self.data.append("." * 64)

        # Calculate the map's pixel dimensions
        self.tilewidth = 64
        self.tileheight = 64
        self.width = self.tilewidth * TILESIZE
        self.height = self.tileheight * TILESIZE


class Spritesheet:
    def __init__(self, filename):
        self.spritesheet = pg.image.load(filename).convert()

    def get_image(self, x, y, width, height):
        # Grab the full 64x64 sprite from the sheet
        image = pg.Surface((width * 2, height * 2))
        image.blit(
            self.spritesheet,
            (0, 0),
            (x, y, width * 2, height * 2)
        )

        # Shrink it to the game's 32x32 tile size
        image = pg.transform.scale(image, (width, height))
        image.set_colorkey(BLACK)

        return image

# class Cooldown:
#     def __init__(self):
#         self.event_time = 0
#         self.current_time = 0
#         self.delta = 0
#         print("im particling")

#     def ticking(self):
#         self.current_time = floor((pg.time.get_ticks())/1000)
#         self.delta = self.current_time - self.event_time # change in time

#     def start(self):
#         self.start_time = pg.time.get_ticks()
class Timer:
    def __init__(self):
        self.event_time = floor((pg.time.get_ticks())/1000)
    def get_delta(self):
        # returns difference in time in seconds from time of instantiation to now
        return floor((pg.time.get_ticks())/1000) - self.event_time