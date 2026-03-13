"""
Task 6: Avalanche Effect Analysis
Flip each bit position in each input word and measure output bit changes.
CSCI/CSCY 4407 - Assignment 1
"""

from task3_quarter_round import quarter_round


def count_differing_bits(x: int, y: int) -> int:
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


def avalanche_analysis(a, b, c, d, word_name: str, word_val: int, word_idx: int):
    """Flip every bit of one input word and record total output bit changes."""
    orig_inputs = [a, b, c, d]
    orig_out = quarter_round(a, b, c, d)

    results = []
    for bit in range(32):
        inputs = orig_inputs[:]
        inputs[word_idx] = word_val ^ (1 << bit)
        mod_out = quarter_round(*inputs)
        diff = total_bit_diff(orig_out, mod_out)
        results.append(diff)

    avg = sum(results) / len(results)
    return results, avg


if __name__ == "__main__":
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    words = [('a', a, 0), ('b', b, 1), ('c', c, 2), ('d', d, 3)]

    print("=== Task 6: Avalanche Effect Analysis ===")
    print("For each input word, flip every bit position and count total output bit changes.")
    print()

    for name, val, idx in words:
        results, avg = avalanche_analysis(a, b, c, d, name, val, idx)
        print(f"Input word '{name}' (0x{val:08x}):")
        print(f"  Bits changed per flip: {results}")
        print(f"  Average bits changed:  {avg:.2f} / 128")
        print(f"  Min: {min(results)}  Max: {max(results)}")
        print()

    # Summary across all inputs
    all_results = []
    for name, val, idx in words:
        results, _ = avalanche_analysis(a, b, c, d, name, val, idx)
        all_results.extend(results)
    overall_avg = sum(all_results) / len(all_results)
    print(f"Overall average bits changed (all words, all bit positions): {overall_avg:.2f} / 128")
