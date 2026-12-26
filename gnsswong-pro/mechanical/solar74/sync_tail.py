"""Sync the solar74 shell with the resized 27 x 14.5 mm tail board.

The tail board needs 14.5 mm of depth; the pocket was 10 mm. The battery and the
rear solar panel move 5.1 mm toward the front, the GNSS antenna 3 mm, so the
battery keeps a 4.4 mm gap to the antenna.
"""
import re
from pathlib import Path

p = Path('build.py')
L = p.read_text(encoding='utf8').split('\n')


def shift_y(i, new):
    """Replace the second argument (Y centre) of the first block() on the line."""
    L[i], n = re.subn(r'block\((-?[\d.]+),(-?[\d.]+),',
                      lambda m: f'block({m.group(1)},{new},', L[i], count=1)
    assert n == 1, (i + 1, L[i])


# Rear solar seat / recess / cell / glass follow the battery forward 5.1 mm.
for i in (89, 90, 92, 93):
    shift_y(i, -12.9)

# Tail pocket: 10.0 -> 14.9 mm deep, centre -55.1 -> -52.65 (outer edge stays).
L[117], n = re.subn(r'block\(0,-55\.1,-7\.7,27\.4,10\.0,',
                    'block(0,-52.65,-7.7,27.4,14.9,', L[117])
assert n == 1, L[117]

# Tail board model 9.6 -> 14.5 mm, same outer edge, mounting holes stay at -55.1.
L[119], n = re.subn(r'block\(0,-55\.1,-7\.7,27,9\.6,',
                    'block(0,-52.65,-7.7,27,14.5,', L[119])
assert n == 1, L[119]

# Battery, its swelling allowance and thermal pad forward 5.1 mm.
for i in (154, 155, 175):
    shift_y(i, -12.4)

# GNSS antenna forward 3 mm, keeping a 4.4 mm gap to the battery front edge.
shift_y(156, 38.5)
shift_y(176, 38.5)

p.write_text('\n'.join(L), encoding='utf8')
for i in (89, 90, 92, 93, 117, 119, 154, 155, 156, 175, 176):
    print(i + 1, L[i])