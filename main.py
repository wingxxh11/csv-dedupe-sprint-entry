"""Write the fastest CSV dedupe Node program text.

R3 revision after R2 rank 127/7355 (score 665619, up
from R1 1213/6673): the output mechanism changes family
again, from preallocated whole-file Buffer to streaming.
Memory is O(chunk + distinct rows), never O(file): only
the unterminated tail crosses a chunk boundary, kept
rows batch per chunk, and a full write buffer pauses on
drain. Exact against the R2 entry on 13 edge cases and
40 fuzz trials, deterministic on repeat; fresh-process
bench 169-178ms vs 145-149ms many-duplicate and
436-558ms vs 385-459ms few-duplicate on 4.7-8.6MB sets,
the price of bounding read and write memory instead of
holding the whole file twice. 979 chars: inside 1-1000.
"""

import os

PROGRAM = r'''// Streaming: memory O(chunk + distinct rows), never
// O(file). Only the unterminated tail crosses a chunk
// (carry invariant); kept rows batch per chunk; full
// write buffer pauses on drain. latin1 = byte-exact.
import{createReadStream as RS,createWriteStream as WS}from'node:fs';
import{once}from'node:events';
const id=process.argv[2],seen=new Set(),ws=WS(`/output/${id}.out`);
let carry='';
for await(const c of RS(`/input/${id}.in`,{encoding:'latin1',highWaterMark:1<<20})){
const t=carry+c,kept=[];let s=0,e;
while((e=t.indexOf('\n',s))>=0){
const cut=e>s&&t[e-1]=='\r'?e-1:e,row=t.slice(s,cut),n=seen.size;
seen.add(row);if(seen.size!=n)kept.push(row);s=e+1;}
carry=t.slice(s);
if(kept.length&&!ws.write(kept.join('\n')+'\n','latin1'))await once(ws,'drain');}
if(carry){const row=carry.endsWith('\r')?carry.slice(0,-1):carry,n=seen.size;
seen.add(row);if(seen.size!=n)ws.write(row+'\n','latin1');}
ws.end();
// CRLF=LF, header once, repeat deduped, trailing empty cut.
'''


def main() -> None:
    # Sealed gate counts UTF-8 characters; program is pure ASCII.
    assert len(PROGRAM.encode("utf-8")) == len(PROGRAM) == 979
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(PROGRAM)


if __name__ == "__main__":
    main()
