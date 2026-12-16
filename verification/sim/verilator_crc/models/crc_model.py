"""Independent GF(2) polynomial remainder from VLSIT-CRC-SPEC 0.1 section 9."""


def reverse_bits(value, width):
    return int(f"{value:0{width}b}"[::-1], 2)


def serialized(payload, reflect):
    for byte in payload:
        value = reverse_bits(byte, 8) if reflect else byte
        yield from (int(bit) for bit in f"{value:08b}")


def crc(bits, width, poly, init=0, xor=0, refout=False):
    dividend = init
    for bit in bits:
        dividend = (dividend << 1) | bit
    dividend <<= width
    divisor = (1 << width) | poly
    while dividend.bit_length() > width:
        dividend ^= divisor << (dividend.bit_length() - divisor.bit_length())
    if refout:
        dividend = reverse_bits(dividend, width)
    return dividend ^ xor


def expected(payload, config):
    return crc(serialized(payload, config.refin), config.width, config.poly,
               config.init, config.xor, config.refout)


def qualify():
    cases = [
        ("monic remainder", crc([1], 3, 3), 3),
        ("reflect then XOR", crc([1], 3, 3, xor=1, refout=True), 7),
        ("nonzero deterministic init", crc([0], 3, 3, init=1), 6),
        ("asymmetric byte reflection", list(serialized([0x01], True)), [1, 0, 0, 0, 0, 0, 0, 0]),
        ("CRC-8 check vector", crc(serialized(b"123456789", False), 8, 0x07), 0xF4),
        ("CRC-32 check vector", crc(serialized(b"123456789", True), 32, 0x04C11DB7,
                                   init=0x46AF6449, xor=0xFFFFFFFF, refout=True), 0xCBF43926),
    ]
    for name, actual, want in cases:
        if actual != want:
            raise ValueError(f"Model qualification {name}: expected {want}, observed {actual}")
    return [case[0] for case in cases]
