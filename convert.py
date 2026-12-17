#!/usr/bin/env python3
"""Convert a Wartales co-op save into a single-player save.

Usage:  python wartales_coop_to_solo.py <input.dat> [output.dat]

Works by rewriting the save header's `multi` field (a players object in
co-op saves) to `n` (null), which is exactly how the game itself marks
single-player saves. The body and its integrity signature are untouched
(the signature only covers the body). The XOR word-cipher and chunk
layout follow the WTA5 format.
"""
import hashlib
import struct
import sys
import zlib

MAGIC = 0xCAFECAFE


def cypher(buf: bytearray) -> bytearray:
    """In-place XOR involution over 4-byte LE words (tail <4 bytes untouched)."""
    for p in range(0, len(buf) - 3, 4):
        w = struct.unpack_from("<I", buf, p)[0]
        struct.pack_into("<I", buf, p, (w ^ p ^ MAGIC) & 0xFFFFFFFF)
    return buf


def make_signature(data: bytes) -> bytes:
    h = bytearray(hashlib.sha1(data).digest())
    for k in (0, 4, 8, 12):
        a = struct.unpack_from("<I", h, k)[0]
        b = struct.unpack_from("<I", h, k + 8)[0] if k + 12 <= len(h) else 0
        struct.pack_into("<I", h, k, (a ^ b) & 0xFFFFFFFF)
    return bytes(h)


def parse(raw: bytes):
    magic = raw[:4]
    if magic[:3] != b"WTA":
        raise SystemExit(f"Not a Wartales save (magic={magic!r})")
    pos, chunks = 4, []
    while pos + 4 <= len(raw):
        n = struct.unpack_from("<i", raw, pos)[0]
        chunks.append(bytearray(raw[pos + 4 : pos + 4 + n]))
        pos += 4 + n
    if pos != len(raw) or len(chunks) != 3:
        raise SystemExit(f"Unexpected layout: {len(chunks)} chunks, {len(raw)-pos} trailing bytes")
    return magic, chunks


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else src.replace(".dat", "_solo.dat")
    if dst == src:
        dst = src + ".solo"

    raw = open(src, "rb").read()
    magic, (hdr_c, sig_c, body_c) = parse(raw)

    hdr = bytes(cypher(bytearray(hdr_c)))
    sig = bytes(cypher(bytearray(sig_c)))
    body_z = bytes(cypher(bytearray(body_c)))

    # sanity: signature must match plaintext body before we touch anything
    body = zlib.decompress(body_z)
    if make_signature(body) != sig:
        raise SystemExit("Signature mismatch on input - refusing to patch (wrong/corrupt file?)")

    i = hdr.find(b"y5:multi")
    if i == -1:
        raise SystemExit("No `multi` field found in header - not a save header?")
    vstart = i + len(b"y5:multi")
    if hdr[vstart : vstart + 1] == b"n":
        raise SystemExit("This save is already marked single-player - nothing to do.")
    j = hdr.find(b"y9:noScaling", vstart)
    if j == -1:
        raise SystemExit("Could not find field after `multi` - header layout unexpected, aborting.")

    removed = hdr[vstart:j]
    new_hdr = hdr[:vstart] + b"n" + hdr[j:]
    print(f"multi field was: {removed.decode('utf-8', 'replace')}")
    print(f"header {len(hdr)} -> {len(new_hdr)} bytes")

    chunks = [bytearray(new_hdr), bytearray(sig), bytearray(body_z)]
    out = bytearray(magic)
    for c in chunks:
        cypher(c)
        out += struct.pack("<i", len(c))
        out += c

    open(dst, "wb").write(bytes(out))

    # verify our own output round-trips
    m2, (h2, s2, b2) = parse(bytes(out))
    h2, s2, b2 = bytes(cypher(h2)), bytes(cypher(s2)), bytes(cypher(b2))
    assert b"y5:multin" in h2 and s2 == sig and zlib.decompress(b2) == body
    print(f"OK -> {dst}")


if __name__ == "__main__":
    main()