import utils.aoc as aoc


def find_pattern(barcode: str) -> str:
    for i in range(1, len(barcode)):
        pattern = ""
        for j in range(i):
            chars = set(barcode[j::i])
            chars.discard("?")
            if len(chars) > 1:
                break
            pattern += chars.pop() if chars else "?"
        else:
            return pattern

    # length n always works: the pattern is the barcode itself
    return barcode


barcodes = aoc.lines()

lengths = sum(len(find_pattern(barcode)) for barcode in barcodes)
aoc.p1(lengths)

barcode = "".join(barcodes)
code = find_pattern(barcode)
aoc.p2(len(code))
