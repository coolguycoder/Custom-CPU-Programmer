#!/usr/bin/env python3
"""
Simple assembler helper:
1) Creates a template .as file.
2) Waits for Enter.
3) Reads custom assembly instructions.
4) Encodes each into one 24-bit instruction value.
5) Writes a .hex file with one hex number per instruction.
"""

import re
from pathlib import Path

# Fixed filenames
AS_FILE = Path("instruction.as")
HEX_FILE = Path("instruction.hex")

# Bit layout (based on your bit positions)
# Bits 23-20: opcode (4)
# Bits 19-16: left read (4)
# Bits 15-12: write (4)
# Bits 11-8 : right read (4)
# Bits 7-0  : data (8)
FIELD_SPECS = {
    "Opcode":    {"width": 4, "shift": 20},
    "Left out":  {"width": 4, "shift": 16},
    "Right out": {"width": 4, "shift": 8},
    "Write":     {"width": 4, "shift": 12},
    "Data":      {"width": 8, "shift": 0},
}
OPCODES = {
    "LDI": 0b1000,
    "ADD": 0b0111,
    "SUB": 0b0110,
    "MLT": 0b0101,
    "SAV": 0b1011,
    "GEN": 0b1101,
    "RED": 0b1100,
    "HLT": 0b1001,
    "JMP": 0b1010,
    "JZ": 0b1110,
    "JNZ": 0b1111,
}
TEMPLATE_LINES = [
    "# One instruction per line. Examples:",
    "# LDI r1 1",
    "# ADD r1 r2 r3",
    "# SUB r1 r2 r3",
    "# MLT r1 r2 r3",
    "# SAV rLocation data  (legacy: left=nibble, right=0)",
    "# SAV location data   (location split into left/right nibbles)",
    "# SAV rLeft rRight data",
    "# RED r1 r2",
    "# GEN r1",
    "# JMP 1",
    "# JZ rLeft rRight data   (jump if ALU zero; same fields as JMP + left/right)",
    "# JNZ rLeft rRight data  (jump if ALU nonzero; same encoding, opcode 1111)",
    "# HLT",
    "# ADD r1 r1 r3",
    "LDI r1 1",
    "ADD r1 r2 r3",
    "SAV r1 42",
    "RED r1 r2",
    "GEN r1",
    "JMP 1",
    "HLT",
]


def create_template_file(path: Path) -> None:
    """Create/overwrite the .as template file with editable fields."""
    path.write_text("\n".join(TEMPLATE_LINES) + "\n", encoding="utf-8")


def parse_number(text: str, width: int | None = None) -> int:
    """
    Parse integer from text.
    Supports:
      - decimal: 10
      - hex:     0xA
      - binary:  0b1010
      - bare binary when width matches, e.g. "1000" for a 4-bit field
    """
    s = text.strip()
    if not s:
        raise ValueError("empty value")

    # Accept raw binary bit-strings for fixed-width fields.
    if width is not None and re.fullmatch(r"[01]+", s) and len(s) == width:
        return int(s, 2)

    # int(..., 0) rejects decimal strings with leading zeroes (e.g. "0001"),
    # so parse plain digit strings as decimal first.
    if re.fullmatch(r"\d+", s):
        return int(s, 10)
    return int(s, 0)  # auto-detects 0x / 0b / 0o


def parse_register(token: str) -> int:
    """Parse register token like r0..r15."""
    m = re.fullmatch(r"[rR](\d+)", token.strip())
    if not m:
        raise ValueError(f"Invalid register: {token!r}. Use r0..r15.")
    reg_num = int(m.group(1), 10)
    if reg_num < 0 or reg_num > 15:
        raise ValueError(f"Register out of range: r{reg_num}. Allowed r0..r15.")
    return reg_num


def split_location_8bit(location: int) -> tuple[int, int]:
    """Split an 8-bit location into (left_nibble, right_nibble)."""
    left = (location >> 4) & 0xF
    right = location & 0xF
    return left, right


def parse_instruction_line(line: str) -> dict:
    """Parse one assembly line and map it to machine fields."""
    parts = line.split()
    mnemonic = parts[0].upper()

    values = {key: 0 for key in FIELD_SPECS}

    if mnemonic == "LDI":
        if len(parts) != 3:
            raise ValueError("LDI usage: LDI rX data")
        values["Opcode"] = OPCODES["LDI"]
        values["Write"] = parse_register(parts[1])
        values["Data"] = parse_number(parts[2], width=8)
    elif mnemonic == "SAV":
        values["Opcode"] = OPCODES["SAV"]
        if len(parts) == 3:
            # Supported:
            #   SAV rLocation data  (legacy: Left=rLocation, Right=0)
            #   SAV location data   (8-bit location split into left/right nibbles)
            if re.fullmatch(r"[rR]\d+", parts[1]):
                values["Left out"] = parse_register(parts[1])
                values["Right out"] = 0
                values["Data"] = parse_number(parts[2], width=8)
            else:
                location = parse_number(parts[1], width=8)
                left, right = split_location_8bit(location)
                values["Left out"] = left
                values["Right out"] = right
                values["Data"] = parse_number(parts[2], width=8)
        elif len(parts) == 4:
            # Legacy: treat nibbles as registers.
            values["Left out"] = parse_register(parts[1])
            values["Right out"] = parse_register(parts[2])
            values["Data"] = parse_number(parts[3], width=8)
        else:
            raise ValueError("SAV usage: SAV location data (or SAV rLeft rRight data)")
    elif mnemonic == "GEN":
        if len(parts) != 2:
            raise ValueError("GEN usage: GEN rDataMemRegister")
        values["Opcode"] = OPCODES["GEN"]
        values["Left out"] = parse_register(parts[1])  # video source register
    elif mnemonic == "RED":
        if len(parts) != 3:
            raise ValueError("RED usage: RED rLocation rWrite")
        values["Opcode"] = OPCODES["RED"]
        values["Left out"] = parse_register(parts[1])
        values["Write"] = parse_register(parts[2])
    elif mnemonic in ("ADD", "SUB", "MLT"):
        if len(parts) != 4:
            raise ValueError(f"{mnemonic} usage: {mnemonic} rLeft rRight rWrite")
        values["Opcode"] = OPCODES[mnemonic]
        values["Left out"] = parse_register(parts[1])
        values["Right out"] = parse_register(parts[2])
        values["Write"] = parse_register(parts[3])
        values["Data"] = 0
    elif mnemonic == "HLT":
        if len(parts) != 1:
            raise ValueError("HLT usage: HLT")
        values["Opcode"] = OPCODES["HLT"]
    elif mnemonic == "JMP":
        if len(parts) != 2:
            raise ValueError("JMP usage: JMP line")
        values["Opcode"] = OPCODES["JMP"]
        values["Data"] = parse_number(parts[1], width=8)
    elif mnemonic == "JZ":
        if len(parts) != 4:
            raise ValueError("JZ usage: JZ rLeft rRight data")
        values["Opcode"] = OPCODES["JZ"]
        values["Left out"] = parse_register(parts[1])
        values["Right out"] = parse_register(parts[2])
        values["Data"] = parse_number(parts[3], width=8)
    elif mnemonic == "JNZ":
        if len(parts) != 4:
            raise ValueError("JNZ usage: JNZ rLeft rRight data")
        values["Opcode"] = OPCODES["JNZ"]
        values["Left out"] = parse_register(parts[1])
        values["Right out"] = parse_register(parts[2])
        values["Data"] = parse_number(parts[3], width=8)
    else:
        raise ValueError(
            f"Unknown command: {mnemonic!r}. Supported: LDI, SAV, GEN, RED, ADD, SUB, MLT, HLT, JMP, JZ, JNZ"
        )

    # Width checks
    for key, num in values.items():
        width = FIELD_SPECS[key]["width"]
        max_val = (1 << width) - 1
        if num < 0 or num > max_val:
            raise ValueError(
                f"Field '{key}' out of range: {num} (allowed 0..{max_val}, {width} bits)"
            )

    return values


def read_as_fields(path: Path) -> list[dict]:
    """Read all custom assembly instructions and map each line to machine fields."""
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    raw_lines = path.read_text(encoding="utf-8").splitlines()
    instruction_lines = []
    for line in raw_lines:
        # Support inline comments: "LDI r1 0  # seed"
        cleaned = line.split("#", 1)[0].strip()
        if cleaned and not cleaned.startswith("#"):
            instruction_lines.append(cleaned)

    if not instruction_lines:
        raise ValueError("No instruction found. Add lines like: LDI r1 1")

    all_fields = []
    for line_no, line in enumerate(instruction_lines, start=1):
        try:
            all_fields.append(parse_instruction_line(line))
        except ValueError as exc:
            raise ValueError(f"Instruction line {line_no}: {exc}") from None

    return all_fields


def pack_instruction(fields: dict) -> int:
    """Pack validated fields into one instruction integer."""
    instruction = 0
    for key, spec in FIELD_SPECS.items():
        instruction |= (fields[key] & ((1 << spec["width"]) - 1)) << spec["shift"]
    return instruction


def flip_chunk_positions(fields: dict) -> int:
    """Reverse chunk positions while preserving each chunk's internal bit order."""
    out = 0
    # Desired flipped chunk order (MSB->LSB): Data, Right out, Write, Left out, Opcode.
    for key in ("Data", "Right out", "Write", "Left out", "Opcode"):
        width = FIELD_SPECS[key]["width"]
        out = (out << width) | (fields[key] & ((1 << width) - 1))
    return out


def write_hex_file(path: Path, values: list[int]) -> None:
    """
    Write one hex number per line to the .hex file.
    Uses uppercase, with 0x prefix.
    """
    lines = [f"0x{value:X}" for value in values]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    # Step 1: create template
    create_template_file(AS_FILE)
    print(f"Template created: {AS_FILE}")
    print("Fill in values, save the file, then press Enter here.")
    input()

    try:
        # Step 2: read + validate
        all_fields = read_as_fields(AS_FILE)

        # Step 3: pack each instruction
        flipped_values = []
        for fields in all_fields:
            instruction = pack_instruction(fields)
            flipped_instruction = flip_chunk_positions(fields)
            flipped_values.append(flipped_instruction)
            print(f"Packed value (pre-flip): 0x{instruction:X}")
            print(f"Hex value: 0x{flipped_instruction:X}")

        # Step 4: output .hex
        write_hex_file(HEX_FILE, flipped_values)
        print(f"Success: wrote {len(flipped_values)} instruction(s) to {HEX_FILE}")

    except Exception as e:
        # Clean and clear error reporting
        print(f"Error: {e}")


if __name__ == "__main__":
    main()