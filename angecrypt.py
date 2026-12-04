"""
AngeCryption for PNG files (Python 3).

Builds one PNG that shows FIRST_IMAGE when opened normally, and turns into
SECOND_IMAGE when you encrypt it with AES-128-CBC using the key and IV this
script prints. Based on the technique by Ange Albertini and
Jean-Philippe Aumasson (PoC||GTFO 0x03).

Needs: pip install pycryptodome

Usage:
  python angecrypt.py build first.png second.png combined.png
      Builds combined.png and prints the key and IV.

  python angecrypt.py encrypt combined.png out.png KEY_HEX IV_HEX
  python angecrypt.py decrypt out.png back.png KEY_HEX IV_HEX
      Plain AES-128-CBC with no padding, so any AES tool gives the same result.
"""

import sys
import struct
import zlib
from Crypto.Cipher import AES

PNG_SIG = b"\x89PNG\r\n\x1a\n"
BLOCK = 16
# Key must be 16 bytes for AES-128. Change it if you like, any 16 characters.
DEFAULT_KEY = b"DinjikSecretKey!"
# Name of the junk chunk that swallows the encrypted first image.
# Lowercase first letter means "safe to ignore", uppercase third letter is required.
JUNK_TYPE = b"juNk"


def pad_zero(data):
    extra = (-len(data)) % BLOCK
    return data + b"\x00" * extra


def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    if not data.startswith(PNG_SIG):
        sys.exit(f"{path} is not a PNG file. Save it as PNG first.")
    return data


def build(first_path, second_path, out_path, key=DEFAULT_KEY):
    first = read_png(first_path)
    second = read_png(second_path)

    # Plaintext starts as the first image, padded to a whole number of AES blocks.
    # PNG viewers stop at IEND, so anything after it is ignored.
    plain = pad_zero(first)

    # The first encrypted block has to look like a PNG signature followed by
    # the header of a junk chunk big enough to cover the rest of the encrypted
    # first image.
    junk_len = len(plain) - BLOCK
    wanted_first_block = PNG_SIG + struct.pack(">I", junk_len) + JUNK_TYPE

    # Pick the IV that makes block 1 encrypt to exactly that.
    ecb = AES.new(key, AES.MODE_ECB)
    iv = bytes(a ^ b for a, b in zip(ecb.decrypt(wanted_first_block), plain[:BLOCK]))

    # Encrypt the first image to see what the junk chunk will contain.
    enc_first = AES.new(key, AES.MODE_CBC, iv).encrypt(plain)
    assert enc_first[:BLOCK] == wanted_first_block

    # After the junk chunk comes its CRC, then the second image's chunks.
    junk_crc = zlib.crc32(JUNK_TYPE + enc_first[BLOCK:]) & 0xFFFFFFFF
    wanted_tail = pad_zero(struct.pack(">I", junk_crc) + second[len(PNG_SIG):])

    # Decrypt that wanted tail in advance (chained from the last encrypted block)
    # and hide the result after the first image's IEND.
    last_block = enc_first[-BLOCK:]
    hidden = AES.new(key, AES.MODE_CBC, last_block).decrypt(wanted_tail)

    combined = plain + hidden
    with open(out_path, "wb") as f:
        f.write(combined)

    print(f"Built {out_path}")
    print(f"KEY  (text) : {key.decode()}")
    print(f"KEY  (hex)  : {key.hex()}")
    print(f"IV   (hex)  : {iv.hex()}")
    return key, iv


def crypt(mode, in_path, out_path, key_hex, iv_hex):
    key = bytes.fromhex(key_hex)
    iv = bytes.fromhex(iv_hex)
    with open(in_path, "rb") as f:
        data = f.read()
    if len(data) % BLOCK:
        sys.exit("File length isn't a multiple of 16. Use the file the build step made.")
    cipher = AES.new(key, AES.MODE_CBC, iv)
    out = cipher.encrypt(data) if mode == "encrypt" else cipher.decrypt(data)
    with open(out_path, "wb") as f:
        f.write(out)
    print(f"{mode.capitalize()}ed {in_path} -> {out_path}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 4 and args[0] == "build":
        build(args[1], args[2], args[3])
    elif len(args) == 5 and args[0] in ("encrypt", "decrypt"):
        crypt(args[0], args[1], args[2], args[3], args[4])
    else:
        print(__doc__)
