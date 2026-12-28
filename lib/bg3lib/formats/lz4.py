"""LZ4 block and frame decompression (the subset Larian files use)."""
from __future__ import annotations

FRAME_MAGIC = b"\x04\x22\x4d\x18"


def _length(src: bytes, i: int, base: int) -> tuple[int, int]:
    n = base
    if base == 15:
        while True:
            b = src[i]
            i += 1
            n += b
            if b != 255:
                break
    return n, i


def decompress_block(src: bytes, out: bytearray | None = None) -> bytes:
    """Decode one raw LZ4 block, appending to `out` when given (frames share history across blocks)."""
    dst = bytearray() if out is None else out
    i, n = 0, len(src)
    while i < n:
        token = src[i]
        i += 1
        lit, i = _length(src, i, token >> 4)
        dst += src[i:i + lit]
        i += lit
        if i >= n:
            break
        offset = src[i] | (src[i + 1] << 8)
        i += 2
        match, i = _length(src, i, token & 15)
        start = len(dst) - offset
        if offset == 0 or start < 0:
            raise ValueError("corrupt LZ4 block: bad match offset")
        for k in range(match + 4):  # byte by byte: matches may overlap their own output
            dst.append(dst[start + k])
    return bytes(dst)


def decompress_frame(src: bytes) -> bytes:
    if src[:4] != FRAME_MAGIC:
        raise ValueError("not an LZ4 frame")
    flags = src[4]
    i = 7 + (8 if flags & 0x08 else 0) + (4 if flags & 0x01 else 0)
    out = bytearray()
    while True:
        size = int.from_bytes(src[i:i + 4], "little")
        i += 4
        if size == 0:
            break
        raw, size = size & 0x80000000, size & 0x7FFFFFFF
        block = src[i:i + size]
        i += size
        if raw:
            out += block
        else:
            decompress_block(block, out)
        if flags & 0x10:
            i += 4  # block checksum
    return bytes(out)


def decompress(src: bytes) -> bytes:
    return decompress_frame(src) if src[:4] == FRAME_MAGIC else decompress_block(src)
