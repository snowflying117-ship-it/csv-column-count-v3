"""Count CSV fields on each line of the single .in file.

Approach: a small character scanner per line. A double-quote toggles the
in-quotes state, except that a double-quote immediately followed by
another double-quote while in-quotes is consumed as one literal quote
(both characters skipped, state unchanged). A comma seen while not
in-quotes starts a new field, so the field count is 1 + such commas;
an empty line therefore counts as 1 field. Lines are split on LF and a
trailing LF does not produce an extra line; an empty file produces no
output lines at all.
"""

import os


def count_fields(line: str) -> int:
    fields = 1
    in_quotes = False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == '"':
            if in_quotes and i + 1 < len(line) and line[i + 1] == '"':
                # Escaped literal quote: consume both, stay in-quotes.
                i += 2
                continue
            in_quotes = not in_quotes
        elif ch == "," and not in_quotes:
            fields += 1
        i += 1
    return fields


def main() -> None:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    in_files = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if len(in_files) != 1:
        raise SystemExit(f"expected exactly one .in file in {input_dir}, found {len(in_files)}")
    in_name = in_files[0]

    with open(os.path.join(input_dir, in_name), "rb") as fh:
        text = fh.read().decode("utf-8", errors="surrogateescape")

    if text == "":
        lines = []
    else:
        lines = text.split("\n")
        if text.endswith("\n"):
            lines.pop()  # trailing newline does not add a line

    os.makedirs(output_dir, exist_ok=True)
    out_name = in_name[: -len(".in")] + ".out"
    with open(os.path.join(output_dir, out_name), "w", encoding="utf-8", newline="") as fh:
        for line in lines:
            # Tolerate CRLF inputs: a trailing CR is line-ending, not data
            # (it cannot affect the count, but keep the scanner input clean).
            if line.endswith("\r"):
                line = line[:-1]
            fh.write(f"{count_fields(line)}\n")


if __name__ == "__main__":
    main()
