"""Run the Windows Sharp Decals benchmark from a clean results directory."""
from pathlib import Path
import argparse, hashlib, subprocess, time, json, statistics
root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("exe", type=Path)
parser.add_argument("results", type=Path)
parser.add_argument("--image", type=Path, default=root / "demo/ayylmao.png")
parser.add_argument("--pairs", type=int, default=4)
args = parser.parse_args()
base = args.results.resolve()
base.mkdir(parents=True)
preset = (root / "settings/g. Sharp Decals.ini").read_text()
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
print("exe", digest(args.exe), "image", digest(args.image), flush=True)
for backend in ("opencl", "vulkan"):
    for layers in (1000, 1800):
        ref = None
        times = {"serial": [], "parallel": []}
        settings = preset
        if layers == 1000:
            settings = preset.replace("stopAt = 1800", "stopAt = 1000").replace("1200,1500,1800", "1000")
        for pair in range(args.pairs):
            for mode in (list(times)[::(-1 if pair % 2 else 1)]):
                name = f"{backend}-{layers}-{pair+1}-{mode}"
                out = base / name
                out.mkdir()
                ini = base / (name + ".ini")
                ini.write_text(settings.replace("maxThreads = 0", "maxThreads = 1") if mode == "serial" else settings)
                cmd = [args.exe.resolve(), "--settings", ini, "--backend", backend, "--seed", "3060", "--output", out / "result"]
                if layers == 1800:
                    cmd.extend(["--preview", out / "progress.png"])
                log = base / (name + ".log")
                with log.open("wb") as stream:
                    start = time.perf_counter()
                    subprocess.run([*cmd, args.image.resolve()], stdout=stream, stderr=subprocess.STDOUT, check=True)
                    elapsed = time.perf_counter() - start
                data = log.read_bytes()
                if (b"Detail pipeline:" in data) != (mode == "parallel") or b"FINISHED" not in data:
                    raise ValueError(name)
                files = {p.name:digest(p) for p in out.iterdir()}
                expected = {"result.json", f"result.{layers}.json"} | {f"result.{n}.json" for n in range(300,layers,300)}
                if layers == 1800:
                    expected |= {"progress.png"} | {f"progress.{n}.png" for n in range(50,1801,50)}
                if files.keys() != expected:
                    raise ValueError(files.keys() ^ expected)
                if ref is None:
                    ref = files
                    (base / (name + ".json")).write_text(json.dumps(ref, indent=2))
                if ref != files:
                    raise ValueError([key for key in files if ref[key] != files[key]])
                times[mode].append(elapsed)
                print(name, round(elapsed,3), len(files), "verified", flush=True)
        print(backend, layers, {k:round(statistics.median(v),3) for k,v in times.items()}, flush=True)
