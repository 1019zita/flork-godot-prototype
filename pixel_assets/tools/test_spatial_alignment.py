"""
test_spatial_alignment.py - Verifies the exact pixel alignment of sign feet and table feet.
"""
from PIL import Image

# Let's inspect where the feet pixels actually are in scene_table_wood.png and sign_browse_freely.png
table = Image.open("pixel_assets/scene/scene_table_wood.png")
sign = Image.open("pixel_assets/signs/sign_browse_freely.png")

# Find lowest non-transparent pixel in sign and table
def find_feet_y(img, name):
    w, h = img.size
    lowest_y = -1
    lowest_pixels = []
    for y in range(h - 1, -1, -1):
        for x in range(w):
            a = img.getpixel((x, y))[3]
            if a > 50: # solid pixel
                if lowest_y == -1:
                    lowest_y = y
                if y == lowest_y:
                    lowest_pixels.append((x, y))
    print(f"{name} (size {w}x{h}): lowest solid pixel Y = {lowest_y}, sample points: {lowest_pixels[:5]}")
    return lowest_y

table_foot_y = find_feet_y(table, "Table wood")
sign_foot_y = find_feet_y(sign, "Sign browse")

print(f"Table foot offset inside its image: {table_foot_y}")
print(f"Sign foot offset inside its image: {sign_foot_y}")

# If table is placed at tbl_y, table foot is at tbl_y + table_foot_y
# To align sign foot at the exact same Y:
# sign_y + sign_foot_y == tbl_y + table_foot_y
# sign_y = tbl_y + table_foot_y - sign_foot_y
tbl_y = 44
target_ground_y = tbl_y + table_foot_y
sign_y = target_ground_y - sign_foot_y
print(f"When tbl_y = {tbl_y}:")
print(f"  Target Ground Line Y = {target_ground_y}")
print(f"  Signboard Y must be  = {sign_y}")
print(f"  Verification: {sign_y} + {sign_foot_y} = {sign_y + sign_foot_y} == {target_ground_y}")
