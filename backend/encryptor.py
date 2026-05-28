import numpy as np
from PIL import Image
import io


def load_image(file_bytes: bytes) -> np.ndarray:
    img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    return np.array(img), img.size  # pixels, (width, height)


def array_to_bytes(pixels: np.ndarray, fmt: str = "PNG") -> bytes:
    img = Image.fromarray(pixels.astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()

def xor_encrypt(pixels: np.ndarray, key: int) -> np.ndarray:
    return (pixels ^ (key & 0xFF)).astype(np.uint8)


def math_shift_encrypt(pixels: np.ndarray, key: int) -> np.ndarray:
    return ((pixels.astype(np.int32) + key) % 256).astype(np.uint8)


def math_shift_decrypt(pixels: np.ndarray, key: int) -> np.ndarray:
    return ((pixels.astype(np.int32) - key) % 256).astype(np.uint8)


def pixel_swap_encrypt(pixels: np.ndarray, key: int) -> np.ndarray:
    shape = pixels.shape
    flat = pixels.reshape(-1, shape[-1])
    rng = np.random.default_rng(seed=abs(key))
    indices = rng.permutation(len(flat))
    return flat[indices].reshape(shape)


def pixel_swap_decrypt(pixels: np.ndarray, key: int) -> np.ndarray:
    shape = pixels.shape
    flat = pixels.reshape(-1, shape[-1])
    rng = np.random.default_rng(seed=abs(key))
    indices = rng.permutation(len(flat))
    inverse = np.empty_like(indices)
    inverse[indices] = np.arange(len(indices))
    return flat[inverse].reshape(shape)


def channel_rotate_encrypt(pixels: np.ndarray, key: int) -> np.ndarray:
    shift = key % 3
    rotated = np.roll(pixels, shift, axis=2)
    return (rotated ^ (key & 0xFF)).astype(np.uint8)


def channel_rotate_decrypt(pixels: np.ndarray, key: int) -> np.ndarray:
    shift = key % 3
    unxored = (pixels ^ (key & 0xFF)).astype(np.uint8)
    return np.roll(unxored, -shift, axis=2).astype(np.uint8)

METHODS = {
    "xor":     ("XOR Cipher",       "XORs every pixel channel with the key. Self-inverse."),
    "shift":   ("Math Shift",        "Adds key to each channel mod 256. Like Caesar cipher for pixels."),
    "swap":    ("Pixel Shuffle",     "Scrambles pixel positions using seeded RNG. Key = seed."),
    "channel": ("Channel Rotation",  "Rotates RGB channels + XOR. Most visually disorienting."),
}


def process(file_bytes: bytes, key: int, method: str, mode: str) -> tuple[bytes, dict]:
    pixels, size = load_image(file_bytes)

    ops = {
        "xor":     lambda p: xor_encrypt(p, key),
        "shift":   lambda p: math_shift_encrypt(p, key) if mode == "encrypt" else math_shift_decrypt(p, key),
        "swap":    lambda p: pixel_swap_encrypt(p, key) if mode == "encrypt" else pixel_swap_decrypt(p, key),
        "channel": lambda p: channel_rotate_encrypt(p, key) if mode == "encrypt" else channel_rotate_decrypt(p, key),
    }

    if method not in ops:
        raise ValueError(f"Unknown method: {method}")

    result = ops[method](pixels)
    output_bytes = array_to_bytes(result)

    info = {
        "method": METHODS[method][0],
        "description": METHODS[method][1],
        "mode": mode,
        "key": key,
        "dimensions": f"{size[0]}x{size[1]}",
        "original_size_kb": round(len(file_bytes) / 1024, 1),
        "output_size_kb": round(len(output_bytes) / 1024, 1),
    }

    return output_bytes, info
