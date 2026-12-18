"""Pack the TICON-3 tidal constants into tide_stations.bin, the tide gauge file of the OsmAnd Tides plugin.

Usage: python3 pack_tide_stations.py TICON_3.txt tide_stations.bin

TICON-3 (Hart-Davis et al., CC BY 4.0): https://doi.org/10.1594/PANGAEA.951610
The text table has one row per gauge and constituent:
lat, lon, constituent, amplitude (cm), phase (deg, Greenwich), ..., source, type (Coastal / River / Lake).

Kept: coastal and river gauges with a real tide (M2 + S2 + K1 + O1 at least 5 cm); of gauges closer than
~1 km only the one with the most constituents; constituents of at least 2 mm.

Format, little endian:
  u16 station count, u8 constituent count, constituent names (4 bytes each, zero padded);
  per station: i32 lat and i32 lon (1e-5 deg), u8 type (0 coastal, 1 river, 3 other), u8 n,
  then n x (u8 constituent index, u16 amplitude mm, u16 phase 0.01 deg).
"""
import math
import struct
import sys
from pathlib import Path

MIN_TIDE_CM = 5
MIN_AMPLITUDE_MM = 2
MERGE_DEG = 0.009
TYPES = {'Coastal': 0, 'River': 1}


def read(path):
    stations, names = {}, []
    for line in Path(path).read_text().splitlines():
        f = line.split('\t')
        if len(f) < 14 or not f[3] or not f[4]:
            continue
        name = f[2].strip()
        if name not in names:
            names.append(name)
        st = stations.setdefault((float(f[0]), float(f[1])), {'type': f[13].strip(), 'c': {}})
        st['c'][name] = (float(f[3]), float(f[4]))
    return stations, names


def tide_cm(st):
    return sum(st['c'].get(k, (0, 0))[0] for k in ('M2', 'S2', 'K1', 'O1'))


def close(a, b):
    dlon = abs(((a[1] - b[1] + 180) % 360) - 180) * math.cos(math.radians(a[0]))
    return abs(a[0] - b[0]) < MERGE_DEG and dlon < MERGE_DEG


def select(stations):
    tidal = [(k, v) for k, v in stations.items() if v['c'] and v['type'] != 'Lake' and tide_cm(v) >= MIN_TIDE_CM]
    kept = []
    for k, v in sorted(tidal, key=lambda kv: -len(kv[1]['c'])):
        if not any(close(k, q) for q, _ in kept):
            kept.append((k, v))
    return kept


def pack(stations, names):
    b = bytearray(struct.pack('<HB', len(stations), len(names)))
    for n in names:
        b += n.encode().ljust(4, b'\0')
    for (lat, lon), st in stations:
        cs = [(names.index(k), round(a * 10), round((p % 360) * 100) % 36000)
              for k, (a, p) in st['c'].items() if a * 10 >= MIN_AMPLITUDE_MM]
        b += struct.pack('<iiBB', round(lat * 1e5), round(lon * 1e5), TYPES.get(st['type'], 3), len(cs))
        for i, a, p in cs:
            b += struct.pack('<BHH', i, min(a, 65535), p)
    return bytes(b)


def main():
    stations, names = read(sys.argv[1])
    kept = select(stations)
    data = pack(kept, names)
    Path(sys.argv[2]).write_bytes(data)
    print(f'{len(stations)} gauges -> {len(kept)} kept, {len(names)} constituents, {len(data)} bytes')


if __name__ == '__main__':
    main()
