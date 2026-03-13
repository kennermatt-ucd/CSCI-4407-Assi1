"""
Task 9: Reduced Transformation Analysis
Observe the state after each of the four operation blocks to see diffusion building up.
CSCI/CSCY 4407 - Assignment 1
"""

MASK32 = 0xFFFFFFFF


def rotl32(v: int, n: int) -> int:
    v &= MASK32
    return ((v << n) | (v >> (32 - n))) & MASK32


def count_differing_bits(x: int, y: int) -> int:
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


def quarter_round_staged(a: int, b: int, c: int, d: int):
    """Run the quarter-round block by block, capturing state after each block."""
    snapshots = {}

    # Block 1: a += b; d ^= a; d <<<= 16
    a = (a + b) & MASK32
    d ^= a
    d = rotl32(d, 16)
    snapshots['after_block_1'] = (a, b, c, d)

    # Block 2: c += d; b ^= c; b <<<= 12
    c = (c + d) & MASK32
    b ^= c
    b = rotl32(b, 12)
    snapshots['after_block_2'] = (a, b, c, d)

    # Block 3: a += b; d ^= a; d <<<= 8
    a = (a + b) & MASK32
    d ^= a
    d = rotl32(d, 8)
    snapshots['after_block_3'] = (a, b, c, d)

    # Block 4: c += d; b ^= c; b <<<= 7
    c = (c + d) & MASK32
    b ^= c
    b = rotl32(b, 7)
    snapshots['after_block_4'] = (a, b, c, d)

    return snapshots


if __name__ == "__main__":
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    BIT_POS = 0  # bit to flip in 'a'

    orig_stages   = quarter_round_staged(a, b, c, d)
    mod_stages    = quarter_round_staged(a ^ (1 << BIT_POS), b, c, d)

    print("=== Task 9: Reduced Transformation Analysis ===")
    print(f"Input:  a=0x{a:08x}  b=0x{b:08x}  c=0x{c:08x}  d=0x{d:08x}")
    print(f"Flipping bit {BIT_POS} of 'a'. Tracking diffusion block by block.\n")

    for stage in ['after_block_1', 'after_block_2', 'after_block_3', 'after_block_4']:
        o = orig_stages[stage]
        m = mod_stages[stage]
        diff = total_bit_diff(o, m)
        print(f"{stage}:")
        print(f"  Original: a=0x{o[0]:08x}  b=0x{o[1]:08x}  c=0x{o[2]:08x}  d=0x{o[3]:08x}")
        print(f"  Modified: a=0x{m[0]:08x}  b=0x{m[1]:08x}  c=0x{m[2]:08x}  d=0x{m[3]:08x}")
        print(f"  Total bits changed: {diff} / 128")
        print()
