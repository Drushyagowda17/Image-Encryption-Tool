import numpy as np
from PIL import Image
import io


def _load(file_bytes: bytes):
    img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    return np.array(img), (img.width, img.height)


def _to_bytes(pixels: np.ndarray) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(pixels.astype(np.uint8)).save(buf, format="PNG")
    return buf.getvalue()


# XOR 
def _xor(pixels, key):
    return (pixels ^ (key & 0xFF)).astype(np.uint8)


# Math Shift 
def _shift_enc(pixels, key):
    return ((pixels.astype(np.int32) + key) % 256).astype(np.uint8)

def _shift_dec(pixels, key):
    return ((pixels.astype(np.int32) - key) % 256).astype(np.uint8)


# Pixel Shuffle 
def _swap_enc(pixels, key):
    shape = pixels.shape
    flat  = pixels.reshape(-1, 3)
    idx   = np.random.default_rng(abs(key)).permutation(len(flat))
    return flat[idx].reshape(shape)

def _swap_dec(pixels, key):
    shape = pixels.shape
    flat  = pixels.reshape(-1, 3)
    idx   = np.random.default_rng(abs(key)).permutation(len(flat))
    inv   = np.empty_like(idx)
    inv[idx] = np.arange(len(idx))
    return flat[inv].reshape(shape)


# Channel Rotation 
def _channel_enc(pixels, key):
    return (np.roll(pixels, key % 3, axis=2) ^ (key & 0xFF)).astype(np.uint8)

def _channel_dec(pixels, key):
    return np.roll((pixels ^ (key & 0xFF)).astype(np.uint8), -(key % 3), axis=2).astype(np.uint8)


# Public API
METHODS = {
    "xor":     ("XOR Cipher",       "XORs every RGB channel with the key. Self-inverse."),
    "shift":   ("Math Shift",        "Adds key mod 256 to each channel. Like Caesar cipher for pixels."),
    "swap":    ("Pixel Shuffle",     "Scrambles pixel positions using seeded RNG."),
    "channel": ("Channel Rotation",  "Rotates RGB channels cyclically + XOR."),
}

_OPS = {
    "xor":     (lambda p, k: _xor(p, k),         lambda p, k: _xor(p, k)),
    "shift":   (_shift_enc,                        _shift_dec),
    "swap":    (_swap_enc,                          _swap_dec),
    "channel": (_channel_enc,                      _channel_dec),
}


def process(file_bytes: bytes, key: int, method: str, mode: str):
    if method not in _OPS:
        raise ValueError(f"Unknown method: {method}")

    pixels, size = _load(file_bytes)
    enc_fn, dec_fn = _OPS[method]
    result = enc_fn(pixels, key) if mode == "encrypt" else dec_fn(pixels, key)

    return _to_bytes(result), {
        "method":          METHODS[method][0],
        "description":     METHODS[method][1],
        "mode":            mode,
        "key":             key,
        "dimensions":      f"{size[0]}x{size[1]}",
        "original_size_kb": round(len(file_bytes) / 1024, 1),
        "output_size_kb":   round(len(_to_bytes(result)) / 1024, 1),
    }
