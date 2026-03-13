"""
Task 8: Input Word Influence Analysis
Flip one bit in each input word (a, b, c, d) separately and compare outputs.
CSCI/CSCY 4407 - Assignment 1
"""

from task3_quarter_round import quarter_round


def count_differing_bits(x: int, y: int) -> int:
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


if __name__ == "__main__":
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    BIT_POS = 0  # bit to flip in each experiment

    orig_out = quarter_round(a, b, c, d)

    experiments = [
        ('a', [a ^ (1 << BIT_POS), b, c, d]),
        ('b', [a, b ^ (1 << BIT_POS), c, d]),
        ('c', [a, b, c ^ (1 << BIT_POS), d]),
        ('d', [a, b, c, d ^ (1 << BIT_POS)]),
    ]

    print("=== Task 8: Input Word Influence Analysis ===")
    print(f"Flipping bit {BIT_POS} in each input word separately.\n")
    print(f"Original output: a=0x{orig_out[0]:08x}  b=0x{orig_out[1]:08x}  "
          f"c=0x{orig_out[2]:08x}  d=0x{orig_out[3]:08x}")
    print()

    labels = ['a_out', 'b_out', 'c_out', 'd_out']

    for name, inputs in experiments:
        mod_out = quarter_round(*inputs)
        per_word = [count_differing_bits(o, m) for o, m in zip(orig_out, mod_out)]
        total = sum(per_word)
        print(f"Flipping bit {BIT_POS} in '{name}':")
        print(f"  Modified output: a=0x{mod_out[0]:08x}  b=0x{mod_out[1]:08x}  "
              f"c=0x{mod_out[2]:08x}  d=0x{mod_out[3]:08x}")
        word_diff_str = "  ".join(f"{lbl}:{d:>2}" for lbl, d in zip(labels, per_word))
        print(f"  Per-word bit diff: {word_diff_str}")
        print(f"  Total bits changed: {total} / 128")
        print()
