"""Hack assembler (Nand to Tetris, Part B).
Usage:  python assembler.py Prog.asm K
K = last two digits of your roll number. K mod 3 picks the extra feature:
  0 -> write symbols.txt      1 -> clear error messages with line numbers
  2 -> warn if a label is defined twice
"""
import sys, os

# ---------- lookup tables ----------
COMP = {'0':'101010','1':'111111','-1':'111010','D':'001100','A':'110000',
        '!D':'001101','!A':'110001','-D':'001111','-A':'110011','D+1':'011111',
        'A+1':'110111','D-1':'001110','A-1':'110010','D+A':'000010',
        'D-A':'010011','A-D':'000111','D&A':'000000','D|A':'010101'}
JUMP = {'':'000','JGT':'001','JEQ':'010','JGE':'011','JLT':'100',
        'JNE':'101','JLE':'110','JMP':'111'}
PREDEF = {'SP':0,'LCL':1,'ARG':2,'THIS':3,'THAT':4,'SCREEN':16384,'KBD':24576}
for i in range(16):
    PREDEF['R%d' % i] = i

def comp_bits(c):
    """Return the 7 bits 'a c1..c6' for a comp field, or None if invalid."""
    a = '1' if 'M' in c else '0'
    c = c.replace('M', 'A')
    if c in COMP:
        return a + COMP[c]
    for op in '+&|':                       # allow A+D as well as D+A
        if op in c:
            x, y = c.split(op, 1)
            if y + op + x in COMP:
                return a + COMP[y + op + x]
    return None

def dest_bits(d):
    if any(ch not in 'ADM' for ch in d) or len(set(d)) != len(d):
        return None
    return ('1' if 'A' in d else '0') + ('1' if 'D' in d else '0') + ('1' if 'M' in d else '0')

# ---------- helpers ----------
def clean(line):
    return line.split('//')[0].replace(' ', '').replace('\t', '').strip()

def fail(msg, feature, errors):
    if feature == 1:
        errors.append(msg)          # keep going, report all errors at the end
    else:
        sys.exit(msg)

# ---------- the assembler ----------
def assemble(path, K):
    feature = K % 3
    symbols = dict(PREDEF)
    errors = []
    lines = []                       # (line_number, text)

    # First reading: remove comments/blank lines, record labels
    rom = 0
    labels = {}
    for n, raw in enumerate(open(path), 1):
        text = clean(raw)
        if not text:
            continue
        if text.startswith('('):
            if not text.endswith(')') or len(text) < 3:
                fail("Line %d: invalid label" % n, feature, errors)
                continue
            name = text[1:-1]
            if name in labels and feature == 2:
                print("Warning: Line %d: label (%s) defined twice" % (n, name))
            labels[name] = rom
            symbols[name] = rom
        else:
            lines.append((n, text))
            rom += 1

    # Second reading: translate every line to 16 bits
    out = []
    variables = {}
    next_var = 16
    for n, text in lines:
        if text.startswith('@'):
            s = text[1:]
            if s.isdigit():
                v = int(s)
                if v > 32767:
                    fail("Line %d: address too large" % n, feature, errors)
                    continue
            elif s and not s[0].isdigit():
                if s not in symbols:
                    symbols[s] = next_var
                    variables[s] = next_var
                    next_var += 1
                v = symbols[s]
            else:
                fail("Line %d: invalid instruction" % n, feature, errors)
                continue
            out.append(format(v, '016b'))
        else:
            dest, comp, jump = '', text, ''
            if '=' in comp:
                dest, comp = comp.split('=', 1)
            if ';' in comp:
                comp, jump = comp.split(';', 1)
            d, c, j = dest_bits(dest), comp_bits(comp), JUMP.get(jump)
            if d is None or c is None or j is None:
                fail("Line %d: invalid instruction" % n, feature, errors)
                continue
            out.append('111' + c + d + j)

    if errors:
        print("\n".join(errors))
        print("%d error(s) - no output written." % len(errors))
        return
    base = os.path.splitext(path)[0]
    open(base + '.hack', 'w').write("\n".join(out) + "\n")
    print("Wrote %s.hack (%d instructions)" % (base, len(out)))

    if feature == 0:
        with open(os.path.join(os.path.dirname(path) or '.', 'symbols.txt'), 'w') as f:
            f.write("# Labels\n")
            for k, v in labels.items():
                f.write("%s = %d\n" % (k, v))
            f.write("# Variables\n")
            for k, v in variables.items():
                f.write("%s = %d\n" % (k, v))
        print("Wrote symbols.txt")

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit("Usage: python assembler.py File.asm K")
    assemble(sys.argv[1], int(sys.argv[2]))
