"""Experiment 005A. Recompute the timing budget from printed block summaries."""
import re
import csv
from statistics import mean
from pathlib import Path

root=Path(__file__).resolve().parents[1]
dest=root/'data/processed'
dest.mkdir(exist_ok=True, parents=True)
target_ms=10
n=1000
blocks=[]
for line in (root/'data/raw/timing.txt').read_text().splitlines():
    if not line.startswith('TIMING |'): continue
    hz,avg,fast,slow,read,filt=map(float,re.findall(r'[0-9]+[.][0-9]+',line))
    assert fast<=avg<=slow and abs(1000/avg-hz)<0.011
    blocks.append(dict(block=len(blocks)+1,intervals=n,rate_hz=hz,mean_ms=avg,min_ms=fast,max_ms=slow,
                       read_us=read,filter_us=filt,combined_us=round(read+filt,3),
                       percent_of_10ms=round((read+filt)/(10*target_ms),4),
                       longest_excess_ms=round(slow-target_ms,3)))
assert len(blocks)==6
with (dest/'timing_blocks.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=blocks[0])
    writer.writeheader()
    writer.writerows(blocks)
# Each block has the same number of intervals. Use counts divided by duration for overall rate.
seconds=sum(b['mean_ms']*n for b in blocks)/1000
print(f"All blocks: {len(blocks)*n} intervals / {seconds:.3f} s = {len(blocks)*n/seconds:.3f} Hz")
late=(blocks[0]['mean_ms']-target_ms)*n
worst=blocks[0]['longest_excess_ms']
print(f"First block: max interval adds {worst:.3f} ms of approximately {late:.1f} ms extra ({100*worst/late:.2f}%)")
rest=blocks[1:]
read=mean(b['read_us'] for b in rest)
filt=mean(b['filter_us'] for b in rest)
print(f"Blocks 2–6: read {read:.2f} us, filter {filt:.2f} us")
print(f"Combined {read+filt:.2f} us, {100*(read+filt)/(target_ms*1000):.2f}% of target period")
print(f"Remaining for all other work and waiting: {target_ms-(read+filt)/1000:.4f} ms")
