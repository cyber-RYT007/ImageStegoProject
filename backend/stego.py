from PIL import Image
from cryptography.fernet import Fernet
import struct

HEADER_SIZE = 4  # stores payload length in bytes

def bytes_to_bits(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1

def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for bit in bits[i:i+8]:
            b = (b << 1) | bit
        out.append(b)
    return bytes(out)

def encode_image(input_path: str, output_path: str, secret_text: str, key: bytes):
    f = Fernet(key)
    encrypted = f.encrypt(secret_text.encode("utf-8"))

    payload = struct.pack(">I", len(encrypted)) + encrypted
    payload_bits = list(bytes_to_bits(payload))

    img = Image.open(input_path).convert("RGB")
    pixels = list(img.getdata())

    flat = []
    for r, g, b in pixels:
        flat.extend([r, g, b])

    if len(payload_bits) > len(flat):
        raise ValueError("Payload too large for this image")

    for i, bit in enumerate(payload_bits):
        flat[i] = (flat[i] & 0xFE) | bit

    new_pixels = [(flat[i], flat[i+1], flat[i+2]) for i in range(0, len(flat), 3)]
    img.putdata(new_pixels)
    img.save(output_path)

def decode_image(input_path: str, key: bytes) -> str:
    f = Fernet(key)
    img = Image.open(input_path).convert("RGB")
    pixels = list(img.getdata())

    flat = []
    for r, g, b in pixels:
        flat.extend([r, g, b])

    bits = [c & 1 for c in flat]

    length_bytes = bits_to_bytes(bits[:HEADER_SIZE * 8])
    payload_len = struct.unpack(">I", length_bytes)[0]

    start = HEADER_SIZE * 8
    end = start + payload_len * 8
    encrypted = bits_to_bytes(bits[start:end])

    return f.decrypt(encrypted).decode("utf-8")