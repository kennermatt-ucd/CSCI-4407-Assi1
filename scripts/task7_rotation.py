"""
Task 7: Rotation Constant Exploration
Compare diffusion with the standard ChaCha rotations vs. a modified set.
CSCI/CSCY 4407 - Assignment 1
"""

MASK32 = 0xFFFFFFFF


def rotl32(v: int, n: int) -> int:
    v &= MASK32
    return ((v << n) | (v >> (32 - n))) & MASK32


def quarter_round_custom(a: int, b: int, c: int, d: int,
                         r1: int = 16, r2: int = 12, r3: int = 8, r4: int = 7):
    """Quarter-round with configurable rotation constants."""
    a = (a + b) & MASK32; d ^= a; d = rotl32(d, r1)
    c = (c + d) & MASK32; b ^= c; b = rotl32(b, r2)
    a = (a + b) & MASK32; d ^= a; d = rotl32(d, r3)
    c = (c + d) & MASK32; b ^= c; b = rotl32(b, r4)
    return a, b, c, d


def count_differing_bits(x: int, y: int) -> int:
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


def diffusion_experiment(a, b, c, d, bit_pos: int, r1=16, r2=12, r3=8, r4=7):
    """Flip one bit in 'a' and return total changed bits in output."""
    orig_out = quarter_round_custom(a, b, c, d, r1, r2, r3, r4)
    mod_out  = quarter_round_custom(a ^ (1 << bit_pos), b, c, d, r1, r2, r3, r4)
    return total_bit_diff(orig_out, mod_out)


if __name__ == "__main__":
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    # Standard ChaCha rotation constants
    standard = (16, 12, 8, 7)

    # Modified variants to test — change one constant at a time
    variants = [
        ("Standard (16,12,8,7)",  16, 12,  8,  7),
        ("Modified r1=15",        15, 12,  8,  7),
        ("Modified r1=17",        17, 12,  8,  7),
        ("Modified r2=11",        16, 11,  8,  7),
        ("Modified r3=9",         16, 12,  9,  7),
        ("Modified r4=6",         16, 12,  8,  6),
    ]

    BIT_POS = 0  # flip LSB of a for comparison

    print("=== Task 7: Rotation Constant Exploration ===")
    print(f"Flipping bit {BIT_POS} of 'a' for each rotation variant.")
    print()
    print(f"{'Variant':<28} {'Bits Changed':>14}")
    print("-" * 44)
    for label, r1, r2, r3, r4 in variants:
        diff = diffusion_experiment(a, b, c, d, BIT_POS, r1, r2, r3, r4)
        print(f"  {label:<26} {diff:>6} / 128")

    print()
    print("Extended: average over all 32 bit positions in 'a'")
    print(f"{'Variant':<28} {'Avg Bits Changed':>18}")
    print("-" * 48)
    for label, r1, r2, r3, r4 in variants:
        diffs = [diffusion_experiment(a, b, c, d, bit, r1, r2, r3, r4) for bit in range(32)]
        avg = sum(diffs) / 32
        print(f"  {label:<26} {avg:>10.2f} / 128")
