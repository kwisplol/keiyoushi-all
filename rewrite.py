import gzip, urllib.request

SRC = "https://github.com/keiyoushi/extensions/raw/repo/index.pb"

def varint(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1
        r |= (x & 0x7f) << s
        if not x & 0x80: return r, i
        s += 7

def enc_varint(n):
    out = bytearray()
    while True:
        x = n & 0x7f; n >>= 7
        out.append(x | (0x80 if n else 0))
        if not n: return bytes(out)

def fields(b):
    i = 0
    while i < len(b):
        start = i
        tag, i = varint(b, i)
        num, wt = tag >> 3, tag & 7
        if wt == 0:
            val, i = varint(b, i); yield num, wt, val, b[start:i]
        elif wt == 2:
            ln, i = varint(b, i); val = b[i:i+ln]; i += ln; yield num, wt, val, b[start:i]
        elif wt == 5:
            yield num, wt, b[i:i+4], b[start:i+4]; i += 4
        elif wt == 1:
            yield num, wt, b[i:i+8], b[start:i+8]; i += 8
        else:
            raise ValueError(f"bad wire type {wt}")

def len_field(num, payload):
    return enc_varint(num << 3 | 2) + enc_varint(len(payload)) + payload

def rewrite_extension(b):
    out = bytearray()
    for num, wt, val, raw in fields(b):
        if num == 7 and wt == 0:
            out += enc_varint(7 << 3) + enc_varint(1)
        else:
            out += raw
    return bytes(out)

JAR_URL = "https://github.com/kwisplol/keiyoushi-all/raw/main/4ucomics.jar"
PKG = b"eu.kanade.tachiyomi.extension.en.fourucomics"

def var_field(num, n):
    return enc_varint(num << 3) + enc_varint(n)

def fourucomics_entry():
    links = len_field(1, JAR_URL.encode()) \
        + len_field(2, b"https://4ucomics.com/icon-192x192.png") \
        + len_field(501, JAR_URL.encode())
    source = var_field(1, 5010060996271206252) \
        + len_field(2, b"4ucomics") + len_field(3, b"en") \
        + len_field(4, b"https://4ucomics.com")
    return len_field(1, b"4ucomics") + len_field(2, PKG) \
        + len_field(3, links) + len_field(4, b"1.6") \
        + var_field(5, 106000) + len_field(6, b"1.6.0") \
        + var_field(7, 1) + len_field(8, source)

def rewrite_wrapper(b):
    out = bytearray()
    present = False
    for num, wt, val, raw in fields(b):
        if wt == 2:
            for n2, w2, v2, _ in fields(val):
                if n2 == 2 and v2 == PKG:
                    present = True
            out += len_field(num, rewrite_extension(val))
        else:
            out += raw
    if not present:
        out += len_field(1, fourucomics_entry())
    return bytes(out)

data = gzip.decompress(urllib.request.urlopen(SRC).read())
out = bytearray()
for num, wt, val, raw in fields(data):
    if num == 1 and wt == 2:
        out += len_field(1, b"Kwisp's Keiyoushi Fork")
    elif num == 2 and wt == 2:
        out += len_field(2, b"KEA")
    elif num == 101 and wt == 2:
        out += len_field(101, rewrite_wrapper(val))
    else:
        out += raw

with open("index.pb", "wb") as f:
    f.write(gzip.compress(bytes(out), mtime=0))
print("index.pb written")
