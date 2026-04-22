# CPU Assembler / Programmer

This project is a Python-based assembler I wrote for my custom CPU design.

It is still very much a work in progress, and yeah, it was vibe-coded because I barely remember Python anymore.

When the CPU is fully done, I will release the rest of the files here too  
assuming I do not lose motivation first.

## Preview

Current look so far:

<img width="1202" height="857" alt="image" src="https://github.com/user-attachments/assets/744f259a-0973-477b-a099-1147ee4d544f" />

## How to use

This is a very sophisticated tutorial.

### 1. Run `Main.py`
Use any version of Python and run `Main.py`.

### 2. Open the file it creates
The script will create a file in the same folder as `Main.py`.  
Put your assembly code into that file using the syntax below.

### 3. Press Enter
Go back to the terminal where `Main.py` is running and press Enter.

### 4. Get your compiled output
Your code will be assembled into `instruction.hex` or another similarly named output file.

## Syntax

The `.as` file syntax is listed below.

### General rules
- One instruction per line
- Tokens are separated by spaces
- Mnemonics are case-insensitive: `ldi`, `LDI`, `LdI`, etc.
- Comments use `#`
- Comments can be full-line or inline

### Registers
- Valid registers: `r0` to `r15`
- Uppercase forms also work: `R0` to `R15`

### Number formats
- Decimal: `42`
- Hex: `0x2A`
- Binary: `0b101010`
- Bare bitstrings are accepted when the width matches exactly

## Supported instructions

```asm
LDI rWrite data
ADD rLeft rRight rWrite
SUB rLeft rRight rWrite
MLT rLeft rRight rWrite
SAV rLocation data
SAV location data        # 8-bit location split into high/low nibble internally
SAV rLeft rRight data
RED rLocation rWrite
GEN rDataMemRegister
JMP data
JZ rLeft rRight data
JNZ rLeft rRight data
HLT
