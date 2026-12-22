# Research history and current status

[Home](../README.en.md) · [Bahasa Indonesia](RIWAYAT.md) · 22 December 2026

## Starting question

Can two computers recreate the same digital object from locally available elements? Here, identical means every byte of the file content is the same. The sender looks for a description the receiver can execute. The next question is how much new information must travel when some resources are already shared.

## Six early explorations

These observations come from the originator’s initial account. Systematically archived measurements begin with the Resep64 series.

1. Splitting and reassembling a file preserved the bytes. The pieces still added up to the original size.
2. Embedding all data in a script shifted the cost into the script.
3. A repetition rule plus truncation recreated a roughly 1 MB example with a 979-byte script.
4. Base64 gave the search a 64-symbol alphabet. Encoding on its own added roughly one third to the length.
5. Two machines with the same generator and seed 12345 produced identical bytes. This left the problem of finding a short seed for an arbitrary existing file unresolved.
6. An offset and length identified a dictionary segment in 12 bytes in the early example. Later packets also account for the header, dictionary identifier and corrections.

## Development history

| Stage | Method | Observation |
|---|---|---|
| [Resep64 V1](../legacy/resep64.py) | Group rows by symbol counts and encode the rank of the arrangement. | Four As and four Bs have 70 arrangements. Counts do not determine positions. |
| [Resep64 V2](../legacy/resep64_v2.py) | Search for geometric Base64 patterns and encode corrections. | A synthetic 1 MiB diagonal used 19 bytes. Changing 13,981 symbols raised the cost to 27,940 bytes. |
| [Resep64 V3](../legacy/resep64_v3.py) | Split corrections, select per block, rearrange archives and use prior versions. | Correction cost fell to 25,123 bytes. Across 12 samples, 5,436,951 bytes became 2,955,074. The gain over the best standard codec per file was 26,451 bytes. |
| [Kamus OS](../legacy/kamus_os.py) | Exchange file digests, concatenate matching sources deterministically and refer to binary blocks. | References must cover flag and literal costs. Indexes can reveal the presence of known files. |
| [Peta V1](../legacy/peta_base64.py) | Map both inputs to Base64 and search for addresses and runs. | 84.74% of four-symbol CSV blocks matched. The selected packet was still larger than the input. |
| [Peta V2](../legacy/peta_base64_v2.py) | Consider alternative addresses, linear steps, tables and short codes. | The CSV packet fell to 43,218 bytes. |
| [Peta V3](../legacy/peta_base64_v3.py) | Add quadratic, modular, geometric, recursive and grid address patterns. | The new models helped some sequences. The main CSV result stayed the same. |
| [Peta V4](../legacy/peta_base64_v4.py) | Allow imperfect runs and transmit exact corrections. | Corrections help when shared spans are long enough. |
| [Peta V5](../legacy/peta_base64_v5.py) | Transform symbol values using arithmetic modulo 64. | The main JPEG packet improved by one byte. |
| [Peta V6](../legacy/peta_base64_v6.py) | Search 6,144 combinations of layout, direction, rotation and shift. | Virtual tables helped repeated CSV blocks. |
| [Peta V7](../peta_base64_v7.py) | Split addresses, parameters and literals. Compare layers, context prediction, numeric CSV and JPEG models. | Different methods won on different files. The smallest first-stage recipe did not always win at the end. |

## Historical sizes in bytes

| Packet | CSV | GPL-3 | JPEG | Random |
|---|---:|---:|---:|---:|
| Original | 67,924 | 35,149 | 196,653 | 1,048,576 |
| Kamus OS | 67,064 | 32,156 | 202,495 | 1,081,151 |
| Peta V1 | 69,032 | 32,986 | 200,472 | 1,070,452 |
| Peta V2 | 43,218 | 22,454 | 196,319 | 1,048,613 |
| Peta V3 | 43,218 | 22,451 | 196,319 | 1,048,613 |
| Peta V4 | 43,218 | 22,431 | 196,319 | 1,048,613 |
| Peta V5 | 43,218 | 22,431 | 196,318 | 1,048,613 |
| Peta V6 | 37,519 | 21,397 | 196,278 | 1,048,613 |
| Peta V7 | 8,428 | 9,349 | 170,048 | 1,048,609 |

Sizes come from [32 historical packets](../reports/history.csv). The stage identifies the encoder that selected each packet. Newer encoders can emit older formats. Block widths and methods varied between stages. Isolating an individual improvement requires holding the other settings fixed.

## Controlling the arrangement of the building blocks

The 4,096-byte target came from offset 1,536 in an 8,192-byte synthetic dictionary. Every byte value occurred equally often across the three dictionaries. The sender and receiver shared identical copies within each condition. The target stayed fixed.

| Dictionary | Matching positions out of 4,096 | Packet | Restored |
|---|---:|---:|---|
| Exact span | 4,096 | 35 bytes | Identical |
| 41 swaps with the prefix | 4,055 | 169 bytes | Identical |
| Entire dictionary shuffled | 9 | 4,129 bytes | Identical |

[Data](../reports/control.csv) · [Script](../tools/experiment.py)

The same ingredients in different orders changed the cost of describing the target. A single controlled example cannot establish a result for every file. This deterministic experiment is separate from the OS random samples.

## Limits and next steps

With the dictionary and decoder fixed, a recipe must identify a single output. There are 256ⁿ possible n-byte files and only (256ⁿ − 1) / 255 shorter byte strings. A smaller recipe for every file is therefore impossible. Selecting a special dictionary after seeing the target also carries information that must be counted.

**Current status** is a proof of concept for local reconstruction with several families of recipes. Open questions include gains from genuinely independent dictionaries, time and memory costs, amortizing setup and portability across devices. Future work could hold the engine and time budget fixed while comparing a no-dictionary baseline, related dictionaries and random dictionaries. A held-out corpus should be separate from the samples used for tuning. This is proposed work.

## Related work

- [rsync](https://rsync.samba.org/tech_report/node2.html) reconstructs files from existing blocks and additional data.
- [VCDIFF, RFC 3284](https://www.rfc-editor.org/rfc/rfc3284.html) describes ADD, COPY and RUN instructions.
- [Compression in the Presence of Shared Data](https://patents.google.com/patent/US6832264B1/en) describes common system files and encoding lists of references.
- [Conditional Kolmogorov complexity](https://home.work.caltech.edu/pub/Li2006dcomplex.pdf) concerns the shortest description given auxiliary information. V7 searches only the implemented methods.
