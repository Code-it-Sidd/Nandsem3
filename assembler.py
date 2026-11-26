#!/usr/bin/env python3
"""
Hack Architecture Two-Pass Assembler
Student: Anant Kumar | Roll No: 2501730189 | K = 15
Course: ETCCNT301 | School of Engineering & Technology, K.R. Mangalam University

Two-Pass Translation:
  - Pass 1: Scans lines, records label ROM addresses, and prints a warning
            if a duplicate label is declared (K % 3 == 2 extra feature).
  - Pass 2: Generates 16-bit binary instructions for A- and C-instructions,
            allocating user variables to RAM starting at address 16.
"""

import sys
import os

# Predefined symbol table per Hack computer architecture specification
PREDEFINED_SYMBOLS = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    "SCREEN": 16384,
    "KBD": 24576,
    "R0": 0, "R1": 1, "R2": 2, "R3": 3,
    "R4": 4, "R5": 5, "R6": 6, "R7": 7,
    "R8": 8, "R9": 9, "R10": 10, "R11": 11,
    "R12": 12, "R13": 13, "R14": 14, "R15": 15
}

# Computation bit encodings: a + c1..c6 (7 bits total)
COMP_TABLE = {
    # When a = 0 (using A register)
    "0":   "0101010",
    "1":   "0111111",
    "-1":  "0111010",
    "D":   "0001100",
    "A":   "0110000",
    "!D":  "0001101",
    "!A":  "0110001",
    "-D":  "0001111",
    "-A":  "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    # When a = 1 (using M register)
    "M":   "1110000",
    "!M":  "1110001",
    "-M":  "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101"
}

# Destination bit encodings: d1 d2 d3
DEST_TABLE = {
    None:  "000",
    "":    "000",
    "M":   "001",
    "D":   "010",
    "MD":  "011",
    "DM":  "011",
    "A":   "100",
    "AM":  "101",
    "AD":  "110",
    "AMD": "111"
}

# Jump bit encodings: j1 j2 j3
JUMP_TABLE = {
    None:  "000",
    "":    "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111"
}


class Assembler:
    def __init__(self, warn_duplicate_labels=True):
        self.symbol_table = dict(PREDEFINED_SYMBOLS)
        self.next_variable_address = 16
        self.warn_duplicate_labels = warn_duplicate_labels
        self.warnings = []

    def clean_line(self, line):
        """Remove comments and all surrounding/inline whitespace."""
        # Strip comments
        if "//" in line:
            line = line[:line.index("//")]
        # Remove whitespace
        return line.strip().replace(" ", "").replace("\t", "").replace("\r", "")

    def pass_one(self, raw_lines):
        """
        Pass 1: Scan for labels (LABEL), record ROM instruction addresses,
        and emit warnings if duplicate labels are defined (K % 3 == 2 feature).
        """
        rom_address = 0
        for line_number, raw_line in enumerate(raw_lines, start=1):
            line = self.clean_line(raw_line)
            if not line:
                continue

            if line.startswith("(") and line.endswith(")"):
                label = line[1:-1]
                if not label:
                    print(f"Error: Empty label declaration at line {line_number}", file=sys.stderr)
                    continue

                if label in self.symbol_table:
                    # K % 3 = 2: Extra feature - Duplicate label warning
                    warning_msg = (
                        f"Warning: Line {line_number}: label '{label}' is already defined "
                        f"at address {self.symbol_table[label]}; keeping the first definition."
                    )
                    self.warnings.append(warning_msg)
                    if self.warn_duplicate_labels:
                        print(warning_msg, file=sys.stderr)
                else:
                    self.symbol_table[label] = rom_address
            else:
                # Instruction line (A-instruction or C-instruction)
                rom_address += 1

    def pass_two(self, raw_lines):
        """
        Pass 2: Translate instructions into 16-bit binary Hack machine code.
        """
        machine_code = []

        for line_number, raw_line in enumerate(raw_lines, start=1):
            line = self.clean_line(raw_line)
            if not line or (line.startswith("(") and line.endswith(")")):
                # Blank lines and label declarations produce no code
                continue

            if line.startswith("@"):
                # A-instruction: @value or @symbol
                binary_inst = self.translate_a_instruction(line[1:], line_number)
            else:
                # C-instruction: dest=comp;jump
                binary_inst = self.translate_c_instruction(line, line_number)

            machine_code.append(binary_inst)

        return machine_code

    def translate_a_instruction(self, operand, line_number):
        """Translate @operand to 0 + 15-bit binary string."""
        if operand.isdigit():
            address = int(operand)
        else:
            if operand not in self.symbol_table:
                # Allocate next RAM address for new variable
                self.symbol_table[operand] = self.next_variable_address
                self.next_variable_address += 1
            address = self.symbol_table[operand]

        if not (0 <= address <= 32767):
            raise ValueError(f"Line {line_number}: Address {address} out of 15-bit range [0, 32767]")

        return f"{address:016b}"

    def translate_c_instruction(self, line, line_number):
        """Translate dest=comp;jump to 111 + comp(7) + dest(3) + jump(3)."""
        dest_part = None
        jump_part = None
        comp_part = line

        # Parse dest
        if "=" in comp_part:
            dest_part, comp_part = comp_part.split("=", 1)

        # Parse jump
        if ";" in comp_part:
            comp_part, jump_part = comp_part.split(";", 1)

        if comp_part not in COMP_TABLE:
            raise ValueError(f"Line {line_number}: Unknown comp expression '{comp_part}' in '{line}'")

        if dest_part not in DEST_TABLE:
            raise ValueError(f"Line {line_number}: Unknown dest expression '{dest_part}' in '{line}'")

        if jump_part not in JUMP_TABLE:
            raise ValueError(f"Line {line_number}: Unknown jump expression '{jump_part}' in '{line}'")

        comp_bits = COMP_TABLE[comp_part]
        dest_bits = DEST_TABLE[dest_part]
        jump_bits = JUMP_TABLE[jump_part]

        return f"111{comp_bits}{dest_bits}{jump_bits}"

    def assemble(self, source_text):
        """Assemble source code into machine code strings."""
        lines = source_text.splitlines()
        self.pass_one(lines)
        return self.pass_two(lines)

    def write_symbols(self, symbols_path):
        """Save all resolved symbols to a symbols.txt file."""
        with open(symbols_path, "w", encoding="utf-8") as f:
            f.write("# Hack Assembler Symbol Table\n")
            f.write(f"# Generated for Roll No: 2501730189 (K=15)\n\n")
            # Group predefined, labels, variables
            sorted_symbols = sorted(self.symbol_table.items(), key=lambda item: (item[1], item[0]))
            for sym, addr in sorted_symbols:
                f.write(f"{sym:<20} {addr:>5} (0x{addr:04X})\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py <input.asm> [output.hack]")
        sys.exit(1)

    asm_file = sys.argv[1]
    if len(sys.argv) >= 3:
        hack_file = sys.argv[2]
    else:
        base, _ = os.path.splitext(asm_file)
        hack_file = base + ".hack"

    if not os.path.isfile(asm_file):
        print(f"Error: Input file '{asm_file}' not found.", file=sys.stderr)
        sys.exit(1)

    with open(asm_file, "r", encoding="utf-8") as f:
        source_text = f.read()

    assembler = Assembler(warn_duplicate_labels=True)
    try:
        machine_code = assembler.assemble(source_text)
    except Exception as e:
        print(f"Assembly Error: {e}", file=sys.stderr)
        sys.exit(1)

    with open(hack_file, "w", encoding="utf-8", newline="\n") as f:
        for line in machine_code:
            f.write(line + "\n")

    # Also export symbols.txt in the same directory as hack file or current dir
    out_dir = os.path.dirname(hack_file) or "."
    symbols_file = os.path.join(out_dir, "symbols.txt")
    assembler.write_symbols(symbols_file)

    print(f"Assembled {len(machine_code)} instructions -> {hack_file}")
    print(f"Symbols defined: {len(assembler.symbol_table)} (saved to {symbols_file})")
    if assembler.warnings:
        print(f"Encountered {len(assembler.warnings)} warning(s).")


if __name__ == "__main__":
    main()

