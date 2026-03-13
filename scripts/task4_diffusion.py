"""
Task 4: Diffusion Experiment
Flip one bit in input word 'a' and compare outputs.
CSCI/CSCY 4407 - Assignment 1
"""

from task3_quarter_round import quarter_round


def count_differing_bits(x: int, y: int) -> int:
    """Count the number of bit positions that differ between two 32-bit words."""
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    """Sum differing bits across all four output words."""
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


if __name__ == "__main__":
    # Original inputs (Task 2 values)
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    # Run original
    orig_out = quarter_round(a, b, c, d)

    # Flip bit 0 (LSB) of a
    BIT_POS = 0
    a_flipped = a ^ (1 << BIT_POS)
    mod_out = quarter_round(a_flipped, b, c, d)

    print("=== Task 4: Diffusion Experiment ===")
    print(f"Original a = 0x{a:08x}")
    print(f"Flipped  a = 0x{a_flipped:08x}  (bit {BIT_POS} flipped)")
    print()

    labels = ['a', 'b', 'c', 'd']
    print(f"{'Word':<6} {'Original':>12} {'Modified':>12} {'Bits Changed':>14}")
    print("-" * 48)
    for label, o, m in zip(labels, orig_out, mod_out):
        diff = count_differing_bits(o, m)
        print(f"  {label}    0x{o:08x}   0x{m:08x}   {diff:>6} / 32")

    total = total_bit_diff(orig_out, mod_out)
    print("-" * 48)
    print(f"  Total bits changed: {total} / 128")
    print()
    print("Observation:")
    print(f"  Flipping 1 input bit changed {total} output bits across all 4 words.")
