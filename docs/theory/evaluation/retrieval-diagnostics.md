# Diagnose retrieval errors

[Handbook](../README.md) · [Reproduce the benchmark](../../benchmarks.md)

![Advanced recall at three versus nDCG at ten for four configurations](../assets/evaluation/benchmark.svg)

These are measured [Northstar Advanced results](../../../README.md#retrieval-benchmarks). Run 09 places relevant evidence early. Run 11 recovers every labeled passage by rank three. The two metrics answer different questions. Run 08 uses just one encoder. The sample contains 180 answerable questions and 20 unsupported ones.

## Trace one failed query

1. Open `experiments/11/details.json` in the run directory. Check the query ID, metadata filters, relevant IDs, returned order and missing IDs. Compare the same ID in runs 01, 02 and 08.
2. If every branch missed the target, inspect the source revision, language, filters and token budget. Check whether the candidate pool excluded it. A larger weight cannot restore a missing candidate.
3. For a dense near-tie, inspect the [cosine geometry](../fundamentals/similarity-metrics.md). For lexical mismatches, compare overlapping token IDs and their products. For a wrong revision, inspect the [MaxSim heatmap](../retrieval/multivector.md) row by row.
4. If the correct passage appeared in a branch, reconstruct its [rank contributions](../fusion/reciprocal-rank-fusion.md). Vary depth separately from weights. Worker files contain ranked keys. Recomputing token heatmaps requires encoding the text again.
5. Break down the results by language and category. Separate query latency from cached fusion replay. Use the same input fingerprint for every comparison.

## Unsupported questions

Define the false-positive rate as the fraction of unsupported questions returning any hit. The benchmark uses empty retrieval as its abstention criterion.

$$
\mathrm{FPR}=\frac{\sum_{q\in U}\mathbf 1[|\mathrm{hits}(q)|>0]}{|U|},
\qquad \mathrm{abstention}=1-\mathrm{FPR}.
$$

Every strategy returned hits for all 20 unsupported Advanced questions and all three original Northstar negatives. With no rejection threshold, high ranking quality can coexist with zero abstention. An agent still needs to check whether the evidence supports an answer.

## Check neighboring passages

For the three normalized rows in the [dense example](../retrieval/dense.md), multiply the corpus by its own transpose. A and B have a similarity of 0.96 even though they describe different revisions. The diagonal is 1 because every row has unit length.

$$
DD^\top=
\begin{bmatrix}
1&0.96&0\\
0.96&1&0\\
0&0&1
\end{bmatrix}.
$$

For corpus-level inspection, sample normalized passage rows $X$ and plot $XX^\top$ as a heatmap. A dense block may reveal duplicates or several closely related revisions. The full matrix needs $O(N^2)$ memory and $O(N^2d)$ work. Use a labeled sample before attempting a full plot. A two-dimensional projection can suggest clusters, but verify suspected neighbors against the original scores.

See the [comparison implementation](../../../evaluation/experiments/comparison.py) and [ranked evaluation background](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-ranked-retrieval-results-1.html).
