"""From the generator checkout run python screen-bench.py with the Go/C SDK build environment set."""
import argparse, hashlib, json, re, statistics, struct, subprocess, time, zlib
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--image",type=Path)
parser.add_argument("--layers",type=int,default=200)
parser.add_argument("--pairs",type=int,default=4)
parser.add_argument("--out",type=Path,default=Path("screen-results"))
args=parser.parse_args()
if args.layers<2 or args.pairs<1:
    parser.error("Choose at least two layers and one pair")
out=args.out.resolve()
out.mkdir(parents=True)
def chunk(t,b):
    return struct.pack(">I",len(b))+t+b+struct.pack(">I",zlib.crc32(t+b))
def ring():
    n=965
    raw=b"".join(b"\0"+b"".join(b"\xff"*4 if 395**2<=(x-482)**2+(y-482)**2<=401**2 else b"\0"*4 for x in range(n)) for y in range(n))
    path=out/"ring.png"
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",n,n,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b""))
    return path
image=args.image or ring()
print("Image SHA256",hashlib.sha256(image.read_bytes()).hexdigest(),flush=True)
source=Path("internal/engine/engine.go").resolve()
code=source.read_text()
guard="if cfg.DetailSearch && prepared.HasTransparency {"
if code.count(guard)!=1:
    raise RuntimeError("Check the transparency filter initialization in this revision")
overlay=out/"overlay.json"
replacement=out/"reference.go"
replacement.write_text(code.replace(guard,"if false && cfg.DetailSearch && prepared.HasTransparency {"))
overlay.write_text(json.dumps({"Replace":{str(source):str(replacement)}}))
times={"off":[],"on":[]}
for mode in times:
    flags=["-overlay",overlay] if mode=="off" else []
    subprocess.run(["go","build","-buildvcs=false",*flags,"-o",out/(mode+".exe"),"./cmd/forza-painter-geometrize"],check=True)
preset=Path("settings/g. Sharp Decals.ini").read_text()
settings=out/"test.ini"
settings.write_text(re.sub("^saveAt = .*",f"saveAt = {args.layers//2},{args.layers}",re.sub("^stopAt = .*",f"stopAt = {args.layers}",preset,flags=re.M),flags=re.M))
ref=None
for pair in range(args.pairs):
    for mode in list(times)[::-1 if pair%2 else 1]:
        name=f"{pair+1}-{mode}"
        folder=out/name
        folder.mkdir()
        cmd=[out/(mode+".exe"),"--backend","opencl","--seed","3060","--settings",settings,"--output",folder/"result",image]
        start=time.perf_counter()
        log=subprocess.check_output(cmd)
        elapsed=time.perf_counter()-start
        (out/(name+".log")).write_bytes(log)
        files={p.name:p.read_bytes() for p in folder.iterdir()}
        if set(files)!={"result.json",f"result.{args.layers//2}.json",f"result.{args.layers}.json"} or b"FINISHED" not in log or b"Detail pipeline:" not in log:
            raise RuntimeError(name)
        if ref is None:
            ref=files
        if files!=ref:
            raise RuntimeError(name+" output mismatch")
        times[mode].append(elapsed)
        print(name,round(elapsed,3),"seconds, verified",*[line.decode() for line in log.splitlines() if b"Transparency screen:" in line],flush=True)
off,on=map(statistics.median,times.values())
print(f"Median off {off:.3f}s, on {on:.3f}s, ratio {off/on:.2f}x")
