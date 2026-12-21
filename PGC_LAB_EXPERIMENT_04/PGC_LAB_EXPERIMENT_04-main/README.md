# Parallel & GPU Computing (PGC) — Experiment 04

## Cache Coherence, False Sharing, and NUMA

Compare adjacent and padded OpenMP counter layouts for 100,000,000 increments, then measure how thread count affects a 512 MB memory sweep. The terminal evidence comes from the Ubuntu guest shown in VMware Workstation, with GCC and OpenMP build commands visible in the screenshots.

## Repository Structure

```text
README.md
results/
  execution_timing_summary.csv
  performance_analysis.md
  screenshots/                       Seven original JPEGs
graphs/
  generate_plots.py
  benchmark_timings.png
```

## Experimental Results

The table reports median runtimes from the three numbered `compare_numa` runs. All visible counter totals were 100,000,000. The separately labeled final comparison and the standalone programs are recorded in the CSV.

| Threads | Adjacent (s) | Padded (s) | Padded runtime reduction |
| ---: | ---: | ---: | ---: |
| 1 | 0.0211 | 0.0197 | 6.6% |
| 2 | 0.0128 | 0.0100 | 21.9% |
| 4 | 0.0136 | 0.0103 | 24.3% |

The 512 MB, four-pass sweep took 0.1115 → 0.0968 s in Run 1 and 0.1154 → 0.1000 s in Run 2 when moving from one to two threads. Run 3's sweep timings are outside the captured frame. The evidence contains no successful remote-node timing, so the sweep measures scaling with thread count under the observed conditions.

![False-sharing and memory-sweep timings](graphs/benchmark_timings.png)

See the [performance analysis](results/performance_analysis.md) and [timing data](results/execution_timing_summary.csv). To regenerate the chart with Python and Matplotlib installed, run `python graphs/generate_plots.py`.

## Execution Evidence

| ID | Terminal capture |
| --- | --- |
| 01 | [Final comparison build and output](results/screenshots/01_compare_numa_final.jpeg) |
| 02 | [VMware guest, file listing, and the same final comparison](results/screenshots/02_final_comparison_listing.jpeg) |
| 03 | [Three-run command, Run 1, and start of Run 2](results/screenshots/03_compare_numa_run_1.jpeg) |
| 04 | [Run 2 and visible Run 3 output](results/screenshots/04_compare_numa_runs_2_and_3.jpeg) |
| 05 | [Standalone 512 MB sweep under default placement](results/screenshots/05_default_memory_sweep.jpeg) |
| 06 | [Standalone false-sharing build and output](results/screenshots/06_standalone_false_sharing.jpeg) |
| 07 | [Second view of the same standalone false-sharing output](results/screenshots/07_standalone_false_sharing_repeat_view.jpeg) |

The screenshots show build commands for `false_sharing.c`, `numa_sweep.c`, and `compare_numa.c`. The original C files and terminal logs were unavailable for this publication.

**Author** · Anushree Angadi

**Course** · Parallel and GPU Computing Laboratory
