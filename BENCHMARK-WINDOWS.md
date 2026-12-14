# Windows Sharp Decals benchmark

GeForce GTX 1650 Ti, Core i7-10750H, Go 1.27.5 on Windows amd64. Timings include startup and output writes. Both paths use the same executable, seed 3060, transparent 328 x 328 demo/ayylmao.png, 120,000 random samples and 5,000 mutations per layer. Serial uses maxThreads=1. Parallel uses the default automatic worker count. Both paths share the transparency filter and weighted scoring.

| Backend | Layers | Serial median (s) | Parallel median (s) | Time saved |
|---|---:|---:|---:|---:|
| OpenCL | 1,000 | 90.478 | 48.137 | 46.8% |
| OpenCL | 1,800 | 161.391 | 89.351 | 44.6% |
| Vulkan | 1,000 | 134.983 | 90.271 | 33.1% |
| Vulkan | 1,800 | 240.020 | 160.695 | 33.0% |

Parallel won all 16 pairs. Each workload used four pairs with alternating order. All file names and SHA-256 hashes matched the first serial run within each backend and layer count. The 1,000-layer runs emitted five JSON files without previews. The 1,800-layer runs emitted seven JSON files and 37 PNG files including snapshots every 50 layers. These results measure the pipeline on this fixture only. The historical Linux emblem and stock upstream algorithm are separate workloads.

Run from the generator checkout with a new output directory.

    python benchmark-sharp.py dist/forza-painter-sharp.exe results

## Run order, file counts and seconds

~~~
exe a9c2eaa9cf44b12466dcd4a265ed66da781785a76a974ead7ebba7bbbb1765b2 image 7e72621ba1cedb6848195fe0801e767132933e7367529f687ee335abb9982cbb
opencl-1000-1-serial 89.651 5 verified
opencl-1000-1-parallel 46.737 5 verified
opencl-1000-2-parallel 47.584 5 verified
opencl-1000-2-serial 90.866 5 verified
opencl-1000-3-serial 90.09 5 verified
opencl-1000-3-parallel 48.69 5 verified
opencl-1000-4-parallel 51.362 5 verified
opencl-1000-4-serial 91.323 5 verified
opencl 1000 {'serial': 90.478, 'parallel': 48.137}
opencl-1800-1-serial 159.834 44 verified
opencl-1800-1-parallel 86.886 44 verified
opencl-1800-2-parallel 90.345 44 verified
opencl-1800-2-serial 162.684 44 verified
opencl-1800-3-serial 160.658 44 verified
opencl-1800-3-parallel 88.356 44 verified
opencl-1800-4-parallel 90.864 44 verified
opencl-1800-4-serial 162.124 44 verified
opencl 1800 {'serial': 161.391, 'parallel': 89.351}
vulkan-1000-1-serial 136.712 5 verified
vulkan-1000-1-parallel 89.788 5 verified
vulkan-1000-2-parallel 90.791 5 verified
vulkan-1000-2-serial 134.949 5 verified
vulkan-1000-3-serial 133.799 5 verified
vulkan-1000-3-parallel 89.789 5 verified
vulkan-1000-4-parallel 90.754 5 verified
vulkan-1000-4-serial 135.017 5 verified
vulkan 1000 {'serial': 134.983, 'parallel': 90.271}
vulkan-1800-1-serial 239.953 44 verified
vulkan-1800-1-parallel 159.95 44 verified
vulkan-1800-2-parallel 161.543 44 verified
vulkan-1800-2-serial 239.9 44 verified
vulkan-1800-3-serial 240.087 44 verified
vulkan-1800-3-parallel 160.122 44 verified
vulkan-1800-4-parallel 161.267 44 verified
vulkan-1800-4-serial 240.335 44 verified
vulkan 1800 {'serial': 240.02, 'parallel': 160.695}
~~~
## Isolating transparency screening

Run these commands in the generator checkout with Go, Python 3.10+ and the same OpenCL and Vulkan C compiler environment used for the generator. Each output directory must be new. The script uses a Go build overlay for the unfiltered reference and leaves the checkout sources intact.

    python screen-bench.py --out ../screen-ring
    python screen-bench.py --out ../screen-demo --image demo/ayylmao.png

Windows GTX 1650 Ti, OpenCL, generator a765cc1. Both paths retain the parallel pipeline, seed 3060, 200 layers, 120,000 proposals and 5,000 mutations per layer. Process times include startup and JSON writes, with no previews. Each run matched both checkpoints and the final JSON byte for byte within its workload. This comparison differs from the serial versus parallel benchmark above, where both paths screen candidates.

The synthetic 965 x 965 transparent ring rejected 91.3% of random proposals and ran 10.49 times as fast. The bundled 328 x 328 demo rejected 13.7% and ran 1.22 times as fast. Dimensions and content both differ, so these ratios should not be extrapolated to other artwork.

### Ring

~~~
Image SHA256 a27051647e0be58c925782b52d585d461fddb26ae4fc6db4ccb32c456275618e
1-off 39.055 seconds, verified
1-on 3.822 seconds, verified Transparency screen: rejected 21915371 before GPU; evaluated 2084629 random candidates
2-on 3.781 seconds, verified Transparency screen: rejected 21915371 before GPU; evaluated 2084629 random candidates
2-off 39.734 seconds, verified
3-off 40.038 seconds, verified
3-on 3.851 seconds, verified Transparency screen: rejected 21915371 before GPU; evaluated 2084629 random candidates
4-on 3.773 seconds, verified Transparency screen: rejected 21915371 before GPU; evaluated 2084629 random candidates
4-off 40.227 seconds, verified
Median off 39.886s, on 3.802s, ratio 10.49x
~~~

### Demo

~~~
Image SHA256 7e72621ba1cedb6848195fe0801e767132933e7367529f687ee335abb9982cbb
1-off 13.915 seconds, verified
1-on 11.313 seconds, verified Transparency screen: rejected 3289203 before GPU; evaluated 20710797 random candidates
2-on 11.326 seconds, verified Transparency screen: rejected 3289203 before GPU; evaluated 20710797 random candidates
2-off 13.868 seconds, verified
3-off 13.904 seconds, verified
3-on 11.37 seconds, verified Transparency screen: rejected 3289203 before GPU; evaluated 20710797 random candidates
4-on 11.438 seconds, verified Transparency screen: rejected 3289203 before GPU; evaluated 20710797 random candidates
4-off 13.895 seconds, verified
Median off 13.899s, on 11.348s, ratio 1.22x
~~~
