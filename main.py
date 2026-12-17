"""Write the fastest CSV dedupe Node program text.

One indexOf scan, one Set probe per row, latin1 byte round-trip:
measured against split, Buffer, and utf8 variants on six
distribution-shift sets, exact on every edge case in the brief.
996 characters: inside the 1-1000 gate.
"""

import os

PROGRAM = r'''// One indexOf scan, one Set probe per row, no split. Whole lines
// compare (quoted commas need no parser); latin1 maps bytes 1:1, so
// no UTF-8 decode/re-encode and bytes round-trip.
import { readFileSync, writeFileSync } from 'node:fs';
const id = process.argv[2], text = readFileSync(`/input/${id}.in`, 'latin1');
const seen = new Set(), kept = [];
for (let at = 0; at < text.length;) {
  let end = text.indexOf('\n', at);
  if (end < 0) end = text.length; // last row, no newline
  const cut = end > at && text[end - 1] === '\r' ? end - 1 : end;
  const row = text.slice(at, cut); // CRLF equals LF twin
  const n = seen.size;
  seen.add(row); // size grows only if first sighting
  if (seen.size !== n) kept.push(row); // first, in order
  at = end + 1;
}
// Header is first line kept: once, unchanged; later repeat dupes. One
// trailing empty line ignored; empty stays empty; join ends lines '\n'.
writeFileSync(`/output/${id}.out`, kept.length ? kept.join('\n') + '\n' : '', 'latin1');
'''


def main() -> None:
    # Sealed gate counts UTF-8 characters; program is pure ASCII.
    assert len(PROGRAM.encode("utf-8")) == len(PROGRAM) == 996
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(PROGRAM)


if __name__ == "__main__":
    main()
