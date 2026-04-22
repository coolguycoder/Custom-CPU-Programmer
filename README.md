This is Vibe coded cuz I lowk hardly know Python anymore :/

But I use this programmer to program my custom CPU that I have designed. When Its completed I will release the files here.
(If I dont loose motivation)

Just if you were wondering, it looks like this so far:

<img width="1202" height="857" alt="image" src="https://github.com/user-attachments/assets/744f259a-0973-477b-a099-1147ee4d544f" />


If u wna know how to use it u will have to put up with this very un-sophisticated tutorial:

*Step 1*
*Run Main.py*

Yeah just run Main.py with like any version of python.

*Step 2*
*Open the file It created*

The script created a file in the directory Main.py is in. Just put your code in there based off the syntax (further down)

*Step 3*
*Press enter*

Press enter in the terminal where Main.py is running.

*Step 4*
*The code is done*

It will have compiled your code into instruction.hex or something similarly named. Just the hex type of your .as code (qol feature!!!!!).




*SYNTAX*

Im lazy to explain it so heres an AI explanation of the Syntax for the .as files:


General line format
One instruction per line.
Tokens are space-separated.
Mnemonics are case-insensitive (ldi, LDI, etc. all work).
Comments use # and can be full-line or inline.
Registers
Register format: r0 to r15 (also uppercase R0...R15).
Number literals
Decimal: 42
Hex: 0x2A
Binary: 0b101010
Bare bitstrings are accepted when width matches exactly (for fixed-width fields).
Supported instructions and forms
LDI rWrite data
ADD rLeft rRight rWrite
SUB rLeft rRight rWrite
MLT rLeft rRight rWrite
SAV rLocation data
SAV location data (8-bit location split into high/low nibble internally)
SAV rLeft rRight data
RED rLocation rWrite
GEN rDataMemRegister
JMP data
JZ rLeft rRight data
JNZ rLeft rRight data
HLT
Size/range constraints (enforced)
Opcode: 4 bits
Left out: 4 bits
Write: 4 bits
Right out: 4 bits
Data: 8 bits
So registers must be 0..15, and immediate/data fields must fit their bit widths.
Encoding layout used by assembler
Packed fields (before final flip):
bits 23-20: opcode
bits 19-16: left
bits 15-12: write
bits 11-8: right
bits 7-0: data
Final output writes one hex value per instruction (with chunk order flipped for output formatting).
