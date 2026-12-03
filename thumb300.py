"""Downscale out1/entry.png to 300x300 (box average) for the 300px legibility check.
Decodes our own filter-0 PNG with stdlib only, re-encodes with the same encoder shape."""
import struct
import zlib

src = open("out1/entry.png", "rb").read()
assert src[:8] == b"\x89PNG\r\n\x1a\n"
pos = 8
idat = b""
w = h = None
while pos < len(src):
    ln = struct.unpack(">I", src[pos:pos + 4])[0]
    kind = src[pos + 4:pos + 8]
    data = src[pos + 8:pos + 8 + ln]
    if kind == b"IHDR":
        w, h = struct.unpack(">II", data[:8])
    elif kind == b"IDAT":
        idat += data
    pos += 12 + ln
raw = zlib.decompress(idat)
stride = w * 3 + 1
rows = [raw[y * stride + 1:(y + 1) * stride] for y in range(h)]

OUT = 300
out = bytearray()
for oy in range(OUT):
    y0 = oy * h // OUT
    y1 = (oy + 1) * h // OUT
    for ox in range(OUT):
        x0 = ox * w // OUT
        x1 = (ox + 1) * w // OUT
        rs = gs = bs = n = 0
        for yy in range(y0, y1):
            row = rows[yy]
            for xx in range(x0, x1):
                o = xx * 3
                rs += row[o]
                gs += row[o + 1]
                bs += row[o + 2]
                n += 1
        out += bytes((rs // n, gs // n, bs // n))


def chunk(kind, data):
    o = struct.pack(">I", len(data)) + kind + data
    return o + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
raw2 = bytearray()
for y in range(OUT):
    raw2.append(0)
    raw2 += out[y * OUT * 3:(y + 1) * OUT * 3]
png += chunk(b"IDAT", zlib.compress(bytes(raw2), 9))
png += chunk(b"IEND", b"")
open("thumb300.png", "wb").write(png)
print("wrote thumb300.png", len(png), "bytes")
