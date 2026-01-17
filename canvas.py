import tkinter as tk
from io import BytesIO
from math import cos, radians, sin
from tkinter import Canvas, Tk

import cairosvg
from PIL import Image, ImageTk

TILE_WIDTH=160
TILE_HEIGHT=166
BOARD_WIDTH=822
BOARD_HEIGHT=711

TILE_RADIUS=166

class BoardCanvas:
    def __init__(self, board):
        self.board = board
        self.destroyed = False

        self.root = tk.Tk()
        self.root.title("Hex")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.canvas = Canvas(self.root, width=BOARD_WIDTH, height=BOARD_HEIGHT, bg='white')
        self.canvas.pack()

        self.border_image = load_svg("svgs/rand.svg", BOARD_WIDTH, BOARD_HEIGHT)
        self.border_image = ImageTk.PhotoImage(self.border_image)

        self.tile_images_raw = [load_svg(f"svgs/{i:02d}.svg", TILE_WIDTH, TILE_HEIGHT) for i in range(1, 20)]
        self.tile_images_raw_semi = [img.convert("RGBA").point(lambda p: p * 0.5) for img in self.tile_images_raw]
        self.rotated_tile_cache = {}
    
    def show(self):
        # Bring to front on macOS
        self.root.update_idletasks()

        # Bring to front
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after(0, lambda: self.root.attributes('-topmost', False))
        self.root.focus_force()

    def draw(self):
        self.draw_board()

        self.canvas.update()
        self.canvas.update_idletasks()

    def draw_board(self):
        """Draw the entire board"""
        if self.destroyed:
            raise SystemExit("Window closed")
        
        # Clear canvas first
        self.canvas.delete("all")
        
        for place in range(19):
            self.draw_hexagon(place)

        self.canvas.create_image(0, 0, image=self.border_image, anchor='nw')

        # Draw all 19 positions
        for place in range(19):
            x, y = self.tile_position(place)
            entry = self.board.get(place)

            if entry is not None:
                tile_index, rotation = entry
                tile_image = self.rotated_tile_image(tile_index, rotation)  
                self.canvas.create_image(x, y, image=tile_image, anchor='nw')

    def draw_hexagon(self, place):
        """Draw hexagon outline at given place"""
        x, y = self.tile_position(place)
        cx = x + TILE_WIDTH / 2
        cy = y + TILE_HEIGHT / 2

        def point(angle):
            return (cx + TILE_RADIUS / 2 * cos(radians(angle)),
                    cy + TILE_RADIUS / 2 * sin(radians(angle)))

        points = [point(angle) for angle in [90, 150, 210, 270, 330, 30]]
        self.canvas.create_polygon(points, outline='#bbbbbb', fill='', width=2)
    
    def is_alive(self):
        """Check if window is still open"""
        return not self.destroyed
    
    def close(self):
        """Clean up resources"""
        if not self.destroyed:
            self.destroyed = True

        self.root.quit()
        self.root.destroy()
    
    def on_closing(self):
        """Handle window close event"""
        self.close()

    def rotated_tile_image(self, tile_index, rotation, semi = False):
        if (tile_index, rotation) in self.rotated_tile_cache:
            return self.rotated_tile_cache[(tile_index, rotation, semi)]
        
        image = self.tile_images_raw[tile_index]
        if semi:
            image = self.tile_images_raw_semi[tile_index]
        angle = -rotation * 60
        rotated = image.rotate(angle, expand=False, resample=Image.BICUBIC)

        rotated = ImageTk.PhotoImage(rotated)
        self.rotated_tile_cache[(tile_index, rotation, semi)] = rotated
        return rotated

    def tile_position(self, place):
        x0 = [187, 115, 43, 115, 187]
        ys = [23, 147, 271, 395, 519]
        row = self.get_place_row(place)
        col = self.get_place_col(place)

        x = x0[row] + col * 144
        y = ys[row]
        return x, y

    def get_place_row(self, place):
        if place < 3:
            return 0
        elif place < 7:
            return 1
        elif place < 12:
            return 2
        elif place < 16:
            return 3
        else:
            return 4
        
    def get_place_col(self, place):
        if place < 3:
            return place
        elif place < 7:
            return place - 3
        elif place < 12:
            return place - 7
        elif place < 16:
            return place - 12
        else:
            return place - 16

def load_svg(filepath, width, height):
    png_data = cairosvg.svg2png(url=filepath, output_width=width, output_height=height, background_color=None)
    return Image.open(BytesIO(png_data))