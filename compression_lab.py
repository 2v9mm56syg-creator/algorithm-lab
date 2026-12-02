"""File Compression Lab
3 خوارزميات: RLE و Huffman و LZ77 (من الصفر، بدون مكتبات جاهزة).

استخدام:
  python compression_lab.py bench  [file]            مقارنة الخوارزميات
  python compression_lab.py compress   <file> <rle|huffman|lz77>
  python compression_lab.py decompress <file.lab>
"""
import heapq
import os
import struct
import sys
import time
from collections import Counter


# ---------------- RLE ----------------
def rle_compress(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    while i < len(data):
        j = i
        while j < len(data) and data[j] == data[i] and j - i < 255:
            j += 1
        out += bytes([j - i, data[i]])
        i = j
    return bytes(out)


def rle_decompress(data: bytes) -> bytes:
    out = bytearray()
    for i in range(0, len(data), 2):
        out += bytes([data[i + 1]]) * data[i]
    return bytes(out)


# ---------------- Huffman ----------------
def _huffman_codes(freq):
    items = sorted(freq.items())
    if len(items) == 1:
        return {items[0][0]: "0"}
    heap = [(w, i, sym) for i, (sym, w) in enumerate(items)]
    heapq.heapify(heap)
    counter = len(heap)
    while len(heap) > 1:
        w1, _, a = heapq.heappop(heap)
        w2, _, b = heapq.heappop(heap)
        heapq.heappush(heap, (w1 + w2, counter, (a, b)))
        counter += 1
    codes = {}

    def walk(node, prefix):
        if isinstance(node, int):
            codes[node] = prefix
        else:
            walk(node[0], prefix + "0")
            walk(node[1], prefix + "1")

    walk(heap[0][2], "")
    return codes


def huffman_compress(data: bytes) -> bytes:
    if not data:
        return b""
    freq = Counter(data)
    header = struct.pack(">IH", len(data), len(freq))
    header += b"".join(struct.pack(">BI", s, f) for s, f in sorted(freq.items()))
    codes = _huffman_codes(freq)
    bits = "".join(codes[b] for b in data)
    bits += "0" * ((8 - len(bits) % 8) % 8)
    body = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
    return header + body


def huffman_decompress(blob: bytes) -> bytes:
    if not blob:
        return b""
    n, k = struct.unpack(">IH", blob[:6])
    pos = 6
    freq = {}
    for _ in range(k):
        s, f = struct.unpack(">BI", blob[pos:pos + 5])
        freq[s] = f
        pos += 5
    rev = {v: s for s, v in _huffman_codes(freq).items()}
    out, cur = bytearray(), ""
    for byte in blob[pos:]:
        for bit in f"{byte:08b}":
            cur += bit
            if cur in rev:
                out.append(rev[cur])
                cur = ""
                if len(out) == n:
                    return bytes(out)
    return bytes(out)


# ---------------- LZ77 ----------------
def lz77_compress(data: bytes, window=4095, max_len=255) -> bytes:
    out = bytearray()
    table = {}
    i, n = 0, len(data)
    while i < n:
        best_len, best_off = 0, 0
        if i + 3 <= n:
            for p in reversed(table.get(data[i:i + 3], [])):
                if i - p > window:
                    break
                length = 3
                while i + length < n - 1 and length < max_len and data[p + length] == data[i + length]:
                    length += 1
                if length > best_len:
                    best_len, best_off = length, i - p
        if best_len < 3:
            best_len, best_off = 0, 0
        out += struct.pack(">HBB", best_off, best_len, data[i + best_len])
        for j in range(i, i + best_len + 1):
            if j + 3 <= n:
                lst = table.setdefault(data[j:j + 3], [])
                lst.append(j)
                if len(lst) > 32:
                    del lst[0]
        i += best_len + 1
    return bytes(out)


def lz77_decompress(blob: bytes) -> bytes:
    out = bytearray()
    for i in range(0, len(blob), 4):
        off, length, lit = struct.unpack(">HBB", blob[i:i + 4])
        for _ in range(length):
            out.append(out[-off])
        out.append(lit)
    return bytes(out)


ALGOS = {
    "rle": (rle_compress, rle_decompress, 1),
    "huffman": (huffman_compress, huffman_decompress, 2),
    "lz77": (lz77_compress, lz77_decompress, 3),
}
ID_TO_NAME = {v[2]: k for k, v in ALGOS.items()}


def bench(data: bytes, label: str):
    print(f"\nInput: {label} ({len(data):,} bytes)")
    print(f"{'Algorithm':<10}{'Size':>10}{'Ratio':>9}{'Comp ms':>10}{'Decomp ms':>11}  OK?")
    for name, (comp, decomp, _) in ALGOS.items():
        t0 = time.perf_counter()
        c = comp(data)
        t1 = time.perf_counter()
        d = decomp(c)
        t2 = time.perf_counter()
        ratio = len(c) / len(data) * 100 if data else 0
        print(f"{name:<10}{len(c):>10,}{ratio:>8.1f}%{(t1 - t0) * 1000:>10.1f}{(t2 - t1) * 1000:>11.1f}  {'yes' if d == data else 'NO'}")


def demo_bench():
    text = (b"the quick brown fox jumps over the lazy dog. " * 300)
    repetitive = b"AAAAAABBBBCCCCCCCCDD" * 500
    rnd = os.urandom(8000)
    bench(text, "repeated english text")
    bench(repetitive, "long runs")
    bench(rnd, "random bytes (incompressible)")


def main():
    args = sys.argv[1:]
    if not args or args[0] == "bench":
        if len(args) > 1:
            with open(args[1], "rb") as f:
                bench(f.read(), args[1])
        else:
            demo_bench()
    elif args[0] == "compress" and len(args) == 3 and args[2] in ALGOS:
        comp, _, aid = ALGOS[args[2]]
        with open(args[1], "rb") as f:
            data = f.read()
        out = bytes([aid]) + comp(data)
        with open(args[1] + ".lab", "wb") as f:
            f.write(out)
        print(f"{len(data):,} -> {len(out):,} bytes  ({args[1]}.lab)")
    elif args[0] == "decompress" and len(args) == 2:
        with open(args[1], "rb") as f:
            blob = f.read()
        _, decomp, _ = ALGOS[ID_TO_NAME[blob[0]]]
        out_path = args[1][:-4] if args[1].endswith(".lab") else args[1] + ".out"
        with open(out_path, "wb") as f:
            f.write(decomp(blob[1:]))
        print("restored ->", out_path)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
