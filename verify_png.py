import struct
import sys

for path in ("out1/entry.png", "out2/entry.png"):
    d = open(path, "rb").read()
    w, h = struct.unpack(">II", d[16:24])
    print(path, "bytes:", len(d), "<=1048576:", len(d) <= 1048576,
          "dims:", w, "x", h,
          "sig-ok:", d[:8] == b"\x89PNG\r\n\x1a\n",
          "iend-ok:", d[-12:] == b"\x00\x00\x00\x00IEND\xaeB`\x82")
