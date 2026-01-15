import tkinter as tk
from tkinter import Canvas
import xml.etree.ElementTree as ET
import os
import math
from PIL import Image, ImageTk
try:
    import cairosvg
    from io import BytesIO
    HAS_CAIROSVG = True
except ImportError:
    HAS_CAIROSVG = False

# Hexagonal board layout positions (same as in puzel.py)
# Calculate positions for hexagonal grid
def get_hex_position(index):
    """Calculate x, y position for each hex tile in the 19-tile board"""
    # Hex dimensions for flat-topped hexagons
    hex_size = 80
    hex_width = hex_size * 2  # Full width
    hex_height = hex_size * math.sqrt(3)  # Height
    
    # Layout: row-based positioning
    # Row 0: tiles 0, 1, 2
    # Row 1: tiles 3, 4, 5, 6
    # Row 2: tiles 7, 8, 9, 10, 11
    # Row 3: tiles 12, 13, 14, 15
    # Row 4: tiles 16, 17, 18
    
    rows = [
        [0, 1, 2],
        [3, 4, 5, 6],
        [7, 8, 9, 10, 11],
        [12, 13, 14, 15],
        [16, 17, 18]
    ]
    
    for row_idx, row in enumerate(rows):
        if index in row:
            col = row.index(index)
            # Calculate position - flat-topped hexagons fit horizontally
            x = col * hex_width * 0.75 + (5 - len(row)) * hex_width * 0.375
            y = row_idx * hex_height * 0.75  # Closer vertical spacing
            return x + 80, y + 80  # Offset for centering
    
    return 0, 0

class BoardCanvas:
    def __init__(self, board, svg_folder="svgs"):
        self.board = board
        self.svg_folder = svg_folder
        self.tile_size = 100
        self.destroyed = False
         
        # Create window
        self.root = tk.Tk()
        self.root.title("Puzzle Visualization")
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Create canvas
        self.canvas = Canvas(self.root, width=692, height=600, bg='white')
        self.canvas.pack()
        
        # Load and draw border SVG
        self.border_image = None
        self.load_border()
         
        # Load SVGs
        self.svg_cache = {}
        self.load_svgs()
    
    def load_border(self):
        """Load the rand.svg border"""
        border_path = os.path.join(self.svg_folder, "rand.svg")
        if os.path.exists(border_path) and HAS_CAIROSVG:
            try:
                # Convert SVG to PNG in memory
                png_data = cairosvg.svg2png(url=border_path, output_width=692, output_height=600)
                image = Image.open(BytesIO(png_data))
                self.border_image = ImageTk.PhotoImage(image)
            except Exception as e:
                print(f"Could not load border: {e}")
                self.border_image = None
        
    def load_svgs(self):
        """Load all SVG tile files as images"""
        if not HAS_CAIROSVG:
            return
            
        tile_size = 120  # Size to render SVGs
        for i in range(1, 20):
            filename = f"{i:02d}.svg"
            filepath = os.path.join(self.svg_folder, filename)
            if os.path.exists(filepath):
                try:
                    # Convert SVG to PNG in memory
                    png_data = cairosvg.svg2png(url=filepath, output_width=tile_size, output_height=tile_size)
                    image = Image.open(BytesIO(png_data))
                    self.svg_cache[i] = image
                except Exception as e:
                    print(f"Could not load tile {i}: {e}")
    
    def get_rotated_tile_image(self, tile_number, rotation):
        """Get a rotated version of a tile image"""
        if tile_number not in self.svg_cache:
            return None
        
        image = self.svg_cache[tile_number]
        # Rotate by rotation * 60 degrees counter-clockwise
        angle = rotation * 60
        rotated = image.rotate(angle, expand=False, resample=Image.BICUBIC)
        return ImageTk.PhotoImage(rotated)
    
    def draw_hexagon(self, x, y, size, rotation_deg=0, color="lightgray", outline="black"):
        """Draw a hexagon at position (x, y) with optional rotation"""
        points = []
        for i in range(6):
            angle_deg = 60 * i + rotation_deg + 30  # +30 for flat left/right sides
            angle_rad = math.radians(angle_deg)
            px = x + size * math.cos(angle_rad)
            py = y + size * math.sin(angle_rad)
            points.extend([px, py])
        
        return self.canvas.create_polygon(points, fill=color, outline=outline, width=2)
    
    def draw_tile_number(self, x, y, tile_number, rotation=0):
        """Draw tile number and rotation indicator"""
        # Draw tile number
        self.canvas.create_text(x, y, text=str(tile_number), 
                               font=("Arial", 24, "bold"), fill="black")
        
        # Draw rotation indicator (small arrow)
        if rotation > 0:
            self.canvas.create_text(x, y + 25, text=f"↻{rotation}", 
                                   font=("Arial", 12), fill="blue")
    
    def draw_tile_edges(self, x, y, tile_bits, rotation, size):
        """Draw the edge polarities of a tile"""
        for i in range(6):
            # Calculate which bit to check based on rotation
            bit_index = (i + rotation) % 6
            polarity = (tile_bits >> bit_index) & 1
            
            # Calculate position for this edge
            angle_deg = 60 * i + 30  # +30 for flat left/right sides
            angle_rad = math.radians(angle_deg)
            edge_x = x + (size * 0.7) * math.cos(angle_rad)
            edge_y = y + (size * 0.7) * math.sin(angle_rad)
            
            # Draw colored circle for edge
            color = "red" if polarity == 1 else "blue"
            radius = 8
            self.canvas.create_oval(edge_x - radius, edge_y - radius,
                                   edge_x + radius, edge_y + radius,
                                   fill=color, outline="black")
    
    def draw(self):
        """Draw the entire board"""
        if self.destroyed:
            raise SystemExit("Window closed")
        
        try:
            # Clear canvas first
            self.canvas.delete("all")
            
            # Clear image references
            self._image_refs = []
            
            # Draw border first (as background)
            if self.border_image:
                self.canvas.create_image(0, 0, image=self.border_image, anchor='nw')
            
            # Draw all 19 positions
            for place in range(19):
                x, y = get_hex_position(place)
                
                entry = self.board[place]
                if entry is None:
                    # Empty space - draw placeholder
                    self.draw_hexagon(x, y, self.tile_size * 0.6, color="lightgray", outline="gray")
                    self.canvas.create_text(x, y, text=str(place), 
                                           font=("Arial", 16), fill="gray")
                else:
                    # Placed tile
                    tile, rotation = entry
                    
                    # Find which tile index this is (1-19)
                    from puzel import TILES
                    tile_number = TILES.index(tile) + 1 if tile in TILES else 0
                    
                    # Draw tile SVG image
                    tile_image = self.get_rotated_tile_image(tile_number, rotation)
                    if tile_image:
                        self.canvas.create_image(x, y, image=tile_image)
                        # Keep reference to prevent garbage collection
                        if not hasattr(self, '_image_refs'):
                            self._image_refs = []
                        self._image_refs.append(tile_image)
                    else:
                        # Fallback to drawing hexagon if SVG not available
                        rotation_deg = rotation * 60
                        self.draw_hexagon(x, y, self.tile_size * 0.6, 
                                        rotation_deg=rotation_deg, 
                                        color="lightgreen")
                        self.draw_tile_number(x, y - 10, tile_number, rotation)
            
            # Update the canvas
            self.canvas.update()
            self.root.update_idletasks()  # Keep window responsive without blocking
        except tk.TclError:
            self.destroyed = True
            self.cleanup()
            raise SystemExit("Window closed")
        except KeyboardInterrupt:
            self.destroyed = True
            self.cleanup()
            raise

    def show(self):
        # Bring to front on macOS
        self.root.update_idletasks()

        # Bring to front
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after(0, lambda: self.root.attributes('-topmost', False))
        self.root.focus_force()
    
    def is_alive(self):
        """Check if window is still open"""
        return not self.destroyed
    
    def cleanup(self):
        """Clean up resources"""
        if not self.destroyed:
            self.destroyed = True
        try:
            self.root.quit()
            self.root.destroy()
        except:
            pass
    
    def on_closing(self):
        """Handle window close event"""
        self.cleanup()