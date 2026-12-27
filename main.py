"""Balanced brackets checker.

Reads the single /input/<id>.in file and writes /output/<id>.out with one
line per input line: "true" when the line's (), [] and {} brackets are
balanced and properly nested, otherwise "false".

Working on raw bytes is deliberate: lines end only at LF (0x0A), so no
Unicode separator (U+0085, U+2028, U+2029, vertical tab, form feed, ...)
can split a line, and the six bracket bytes never occur inside a
multi-byte UTF-8 sequence, so look-alike brackets, emoji, a BOM and NUL
bytes are ignored exactly like every other non-bracket character.
"""

import os

# Every byte except the six brackets, for bytes.translate deletion.
_DELETE = bytes(b for b in range(256) if b not in b"()[]{}")
_MATCH = {41: 40, 93: 91, 125: 123}  # closer byte -> opener byte


def is_balanced(line: bytes) -> bool:
    brackets = line.translate(None, _DELETE)
    if not brackets:
        return True
    stack = bytearray()
    push = stack.append
    pop = stack.pop
    for byte in brackets:
        if byte == 40 or byte == 91 or byte == 123:  # ( [ {
            push(byte)
        elif stack and stack[-1] == _MATCH[byte]:
            pop()
        else:
            return False
    return not stack


def main() -> None:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if not names:
        names = os.listdir(input_dir)
    name = sorted(names)[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()

    if not data:
        lines = []
    else:
        lines = data.split(b"\n")
        if data.endswith(b"\n"):
            # The trailing LF ends the last line; it does not start a new
            # one. An empty last line is kept: it is the b"" before it.
            lines.pop()

    out = [b"true\n" if is_balanced(line) else b"false\n" for line in lines]
    os.makedirs(output_dir, exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(output_dir, stem + ".out"), "wb") as handle:
        handle.write(b"".join(out))


if __name__ == "__main__":
    main()
