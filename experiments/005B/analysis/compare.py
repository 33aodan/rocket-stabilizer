"""Reproduce the 005A and 005B block comparison using only Python's standard library."""
from pathlib import Path
from statistics import mean
import csv
import re

root = Path(__file__).resolve().parents[1]
out = root / "data" / "processed"
out.mkdir(parents=True, exist_ok=True)
target_ms = 10.0
block_n = 1000
blocks = []
for run, n in [('005A', 6), ('005B', 8)]:
    lines = (root/'data'/'raw'/f'{run}.txt').read_text().splitlines()
    assert len(lines) == n
    for i,line in enumerate(lines,1):
        rate, avg, low, high, read, filt = map(float,re.findall(r'\d+\.\d+',line))
        assert line.startswith('TIMING |') and low <= avg <= high and abs(1000/avg-rate)<0.011
        # The reset boundary is inferred from the test protocol. It is absent from the text.
        phase = 'original' if run == '005A' else ('continuous' if i<=6 else 'post_reset')
        blocks.append(dict(run=run,block=i,phase=phase,intervals=block_n,reported_hz=rate,
            mean_ms=avg,min_ms=low,max_ms=high,excess_at_max_us=round(1000*(high-target_ms)),
            read_us=read,filter_us=filt))
with (out/'timing_comparison.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=blocks[0])
    w.writeheader()
    w.writerows(blocks)
for phase in ('original','continuous','post_reset'):
    group=[b for b in blocks if b['phase']==phase]
    print(phase, len(group)*block_n, 'intervals, max', max(b['max_ms'] for b in group),'ms')
b=[row for row in blocks if row['run']=='005B']
budget=mean(row['read_us']+row['filter_us'] for row in b)
print(f'005B mean read + filter {budget:.3f} us, {budget/(10*target_ms):.2f}% of the target interval')
# Hypothetical example only. Block reports omit the individual intervals.
example=(max(row['max_ms'] for row in b)+(block_n-1)*target_ms)/block_n
print(f'Rounding example: {example:.6f} ms, displayed as {example:.3f} ms and {1000/example:.2f} Hz')
