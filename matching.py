
from PIL import Image
import imagehash


# Generate image hash
def generate_hash(image_path):

    img = Image.open(image_path).convert("RGB")

    image_hash = imagehash.phash(img)

    return str(image_hash)


# Calculate image similarity
def calculate_similarity(hash1, hash2):

    if not hash1 or not hash2:
        return 0

    h1 = imagehash.hex_to_hash(hash1)
    h2 = imagehash.hex_to_hash(hash2)

    distance = h1 - h2

    similarity = (1 - distance / 64) * 100

    return round(max(0, similarity), 2)
