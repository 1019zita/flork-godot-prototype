"""
test_keyframe_builder.py - Prototype test for Gate A keyframe generation.
"""
import os
from PIL import Image, ImageDraw

def create_base_scene(canvas_w=240, canvas_h=140):
    # Base background: transparent or clean neutral checkerboard
    board = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    return board

print("Imports and setup verified.")
