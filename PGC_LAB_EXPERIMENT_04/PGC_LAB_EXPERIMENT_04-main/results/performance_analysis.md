# Performance Analysis

## Workloads and measurements

The CSV transcribes timings in seconds to the displayed precision. Every row identifies its screenshot in the README evidence index. The final comparison appears in two images, and the standalone false-sharing run appears in another two images. Each duplicate display contributes one set of measurements. The final comparison remains separate from the three numbered repeats. Blank fields indicate that the corresponding value was absent or inapplicable.

## False sharing

Separate counters can share a cache line. When different cores write to counters on the same line, coherence can require the line to move between cores. Padding can put the counters on separate lines. The timing results are consistent with reduced false sharing, but the screenshots contain no cache-coherence event counts or thread placement details that quantify the cause.

Across the three numbered runs, the padded layout was faster at four threads in all runs and at two threads in two runs, with one tie to the displayed precision. The four-thread median was 0.0136 s adjacent versus 0.0103 s padded, a 24.3% reduction calculated as (adjacent − padded) / adjacent. Two threads gave the lowest median for each layout. Within the padded layout, the two- and four-thread medians were 1.97× and 1.91× as fast as its own one-thread median, using baseline time divided by parallel time. The one-thread layout difference is a useful reference because inter-thread false sharing requires multiple threads. The timings are descriptive summaries of three repeats.

## Memory sweep and NUMA

| Capture | One thread (s) | Two threads (s) | One-thread / two-thread time |
| --- | ---: | ---: | ---: |
| Comparison, final | 0.1084 | 0.0979 | 1.11× |
| Comparison, Run 1 | 0.1115 | 0.0968 | 1.15× |
| Comparison, Run 2 | 0.1154 | 0.1000 | 1.15× |
| Standalone, default placement | 0.1288 | 0.0984 | 1.31× |

The comparison labels its sweep as four passes. The standalone default-placement run reports a sum of 33,554,432 at both thread counts and is kept separate because its pass count is unspecified. Run 3 shows the sweep header but cuts off the data rows. The terminal shows an invalid NUMA argument, and no successful remote-node result or NUMA topology details are visible. These measurements support within-run thread-count comparisons. Local-versus-remote memory performance remains unmeasured in the available evidence.
