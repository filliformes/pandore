"""KiCad embedded-file helpers (zstd + base64 payload, MurmurHash3 x64/128 checksum)."""
import base64, re
try:
    from compression import zstd          # Python 3.14+
except ImportError:                        # pragma: no cover
    import zstandard as _z

    class zstd:                            # minimal shim
        @staticmethod
        def compress(b):
            return _z.ZstdCompressor(level=3).compress(b)

        @staticmethod
        def decompress(b):
            return _z.ZstdDecompressor().decompress(b, max_output_size=64_000_000)

M64 = 0xFFFFFFFFFFFFFFFF
SEED = 0xABBA2345                           # EMBEDDED_FILES::Seed()


def _rotl(x, r):
    return ((x << r) | (x >> (64 - r))) & M64


def _fmix(k):
    k ^= k >> 33
    k = (k * 0xFF51AFD7ED558CCD) & M64
    k ^= k >> 33
    k = (k * 0xC4CEB9FE1A85EC53) & M64
    k ^= k >> 33
    return k


def mmh3_x64_128(data, seed=SEED):
    """KiCad's streaming MurmurHash3 x64/128 (MMH3_HASH): the remainder is zero-padded to a
    multiple of 4 and the padded length is what gets hashed. Checked against the checksum of
    realee.kicad_wks in flouflex. Lengths that are a multiple of 4 are refused here because the
    padding rule for them was not verified."""
    c1, c2 = 0x87C37B91114253D5, 0x4CF5AD432745937F
    h1 = h2 = seed
    n = len(data)
    if n % 4 == 0:
        raise ValueError("pad the data so that its length is not a multiple of 4")
    for i in range(0, n - n % 16, 16):
        k1 = int.from_bytes(data[i:i + 8], "little")
        k2 = int.from_bytes(data[i + 8:i + 16], "little")
        k1 = (k1 * c1) & M64; k1 = _rotl(k1, 31); k1 = (k1 * c2) & M64; h1 ^= k1
        h1 = _rotl(h1, 27); h1 = (h1 + h2) & M64; h1 = (h1 * 5 + 0x52DCE729) & M64
        k2 = (k2 * c2) & M64; k2 = _rotl(k2, 33); k2 = (k2 * c1) & M64; h2 ^= k2
        h2 = _rotl(h2, 31); h2 = (h2 + h1) & M64; h2 = (h2 * 5 + 0x38495AB5) & M64
    rem = n % 16
    tail = bytearray(16)
    tail[:rem] = data[n - rem:]
    ln = n + (4 - rem % 4) % 4
    t = ln & 15
    k1 = k2 = 0
    if t > 8:
        k2 = int.from_bytes(tail[8:t], "little")
        k2 = (k2 * c2) & M64; k2 = _rotl(k2, 33); k2 = (k2 * c1) & M64; h2 ^= k2
    if t:
        k1 = int.from_bytes(tail[:min(t, 8)], "little")
        k1 = (k1 * c1) & M64; k1 = _rotl(k1, 31); k1 = (k1 * c2) & M64; h1 ^= k1
    h1 ^= ln; h2 ^= ln
    h1 = (h1 + h2) & M64; h2 = (h2 + h1) & M64
    h1 = _fmix(h1); h2 = _fmix(h2)
    h1 = (h1 + h2) & M64; h2 = (h2 + h1) & M64
    return h1, h2


def checksum(data):
    h1, h2 = mmh3_x64_128(data)
    return "%016X%016X" % (h1, h2)


def read_embedded(text, name):
    """Return (bytes, checksum string) of an embedded file in a .kicad_sch/.kicad_pcb text."""
    m = re.search(r'\(name "%s"\)\s*\(type \w+\)\s*\(data \|([\s\S]*?)\|\s*\)\s*\(checksum "([0-9A-Fa-f]+)"\)' % re.escape(name), text)
    raw = base64.b64decode(re.sub(r"\s+", "", m.group(1)))
    return zstd.decompress(raw), m.group(2)


def embed_block(name, data, kind="worksheet", indent="\t"):
    """An (embedded_files ...) block in KiCad's layout."""
    b64 = base64.b64encode(zstd.compress(data)).decode("ascii")
    lines = [b64[i:i + 76] for i in range(0, len(b64), 76)]
    body = ("\n" + indent * 4).join(lines)
    return (f"{indent}(embedded_files\n{indent*2}(file\n{indent*3}(name \"{name}\")\n{indent*3}(type {kind})\n"
            f"{indent*3}(data |{body}|\n{indent*3})\n{indent*3}(checksum \"{checksum(data)}\")\n{indent*2})\n{indent})")


if __name__ == "__main__":
    import sys
    txt = open(sys.argv[1], encoding="utf-8").read()
    data, chk = read_embedded(txt, sys.argv[2])
    print(len(data), "stored", chk, "computed", checksum(data), "MATCH" if chk.upper() == checksum(data) else "DIFFERENT")
