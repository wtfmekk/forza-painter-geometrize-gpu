# Sharp Decals on Windows

Ported from wtfmekk/Forza-Painter-Linux at 1960a40. The original Windows generator settings remain available. Use build.ps1 with the existing OpenCL and Vulkan SDK prerequisites. Copy dist/forza-painter-sharp.exe and its shaders directory together into the Windows GUI bin directory. The versioned Vulkan shaders use two bits per pixel and must accompany the new binary.

For a paired check, run the following from this repository with Python 3.10 or newer.

    python compare-sharp.py dist/forza-painter-sharp.exe --backend opencl --layers 12
    python compare-sharp.py dist/forza-painter-sharp.exe --backend vulkan --layers 12

Each comparison uses seed 3060, the bundled ayylmao.png and four alternating pairs. It checks output bytes against the first serial run per backend, then repeats from the same halfway checkpoint. Use --layers 1800 for a longer check. The serial reference uses maxThreads=1 and shares Sharp Decals scoring and transparency rejection. These comparisons isolate the accelerated pipeline. They do not measure the change from upstream quality presets.
