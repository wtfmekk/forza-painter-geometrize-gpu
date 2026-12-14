"""Compare seeded Sharp Decals serial and parallel output on a Windows GPU."""
import argparse
from pathlib import Path
import re
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("exe", type=Path)
parser.add_argument("--image", type=Path, default=root / "demo/ayylmao.png")
parser.add_argument("--backend", choices=["opencl", "vulkan"], default="opencl")
parser.add_argument("--layers", type=int, default=24)
parser.add_argument("--pairs", type=int, default=4)
args = parser.parse_args()
if args.layers < 4 or args.pairs < 1:
    parser.error("Use at least four layers and one pair")
preset = (root / "settings/g. Sharp Decals.ini").read_text()
half = args.layers // 2


def compare(folder, resume=None):
    reference = None
    times = {1: [], 0: []}
    for pair in range(args.pairs):
        for threads in ([0, 1] if pair % 2 else [1, 0]):
            out = folder / f"{pair}-{threads}"
            out.mkdir(parents=True)
            ini = out.with_suffix(".ini")
            settings = preset
            for key, value in dict(maxThreads=threads, stopAt=args.layers,
                                   saveAt=f"{half},{args.layers}", previewEvery=half,
                                   saveEvery=half).items():
                settings = re.sub(rf"^{key} = .*", f"{key} = {value}", settings, flags=re.M)
            ini.write_text(settings)
            cmd = [args.exe.resolve(), "--settings", ini, "--seed", "3060",
                   "--backend", args.backend, "--output", out / "result",
                   "--preview", out / "result.png"]
            if resume:
                cmd.extend(["--resume", resume, "--preserve-resume"])
            start = perf_counter()
            run = subprocess.run([*cmd, args.image.resolve()], capture_output=True)
            elapsed = perf_counter() - start
            if run.returncode or (b"Detail pipeline:" in run.stdout) != (threads == 0):
                raise RuntimeError((run.stdout + run.stderr).decode(errors="replace"))
            files = {p.name: p.read_bytes() for p in out.iterdir()}
            expected = {"result.json", "result.png", f"result.{args.layers}.json"}
            if not resume:
                expected.update({f"result.{half}.json", f"result.{half}.png"})
            if not expected <= files.keys() or not all(files.values()):
                raise RuntimeError(f"Missing or empty output in {list(files)}")
            if reference is None:
                reference = files
            if files != reference:
                raise RuntimeError([k for k in files.keys() | reference.keys()
                                    if files.get(k) != reference.get(k)])
            times[threads].append(elapsed)
    for threads, samples in times.items():
        print(folder.name, "serial" if threads else "parallel", len(reference),
              "files matched", [round(s, 3) for s in samples], "median", round(median(samples), 3))


with TemporaryDirectory() as tmp:
    base = Path(tmp) / "fresh"
    compare(base)
    compare(Path(tmp) / "resume", base / "0-1" / f"result.{half}.json")
