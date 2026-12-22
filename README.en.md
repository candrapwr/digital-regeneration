# Digital Regeneration Theory (DRT) — Phase 1 (V1–V13)

[Bahasa Indonesia](README.md) · **English**

**Phase 1 is complete. V13 is its final version.**

This repository preserves the code, experiments and findings from V1 through V13. **Phase 2 will continue in a separate repository** to explore how local interactions between digital cells can build a file.

> “If the other computer already has the ingredients, why send the whole file? Send the recipe and let it put the pieces together.”

Imagine sending a photo to a friend in another city. Your friend has never received that photo. But their laptop already holds thousands of files. Some of them may be identical to files on yours, from the fonts that came with the operating system to the programs you both use every day.

**Could pieces of your photo already be scattered across files on your friend’s laptop, even in files that have nothing to do with photography?**

That question inspired *Digital Regeneration Theory*, or DRT.

**The primary goal of DRT is pure regeneration (Pure Regeneration Mode): to reconstruct an entire digital object exactly at another location from elements already available there, without transmitting pieces of the source file as construction material.** The sender provides a recipe specifying how to select, process and assemble local elements. The receiver builds the object itself, even if it has never possessed the original file or an earlier version.

Small recipes, speed and efficiency are potential benefits to pursue once pure regeneration is achieved. A recipe larger than the original file can still meet the principles of pure regeneration.

**V13 gives each possible block one number.** Imagine a catalog of everything two local ingredients can make. A single number tells the receiver which pair to use. For an 8 MiB random file, the smallest recipe was 108 bytes larger than the file. The number for each block still carries as much information as the block itself.

[Try V13](#run-drt-v13) · [V13 results](#v13-results) · [Report in Indonesian](reports/hasil_v13.md)

**V12 tries to predict one address.** For example, take font blocks 4,000, 4,001, 4,002 and so on. At each step, choose any wallpaper block that adds to the font block to give the exact part of the photograph. The receiver needs one rule for the font sequence. It also needs the wallpaper address list, and every one of those addresses counts toward the recipe size.

[Try V12](#run-drt-v12) · [V12 results](#v12-results) · [Full report in Indonesian](reports/hasil_v12.md)

**V11-B looks for one rule that describes many addresses.** Imagine there are several ways to build the same part of a photograph. The computer can choose a combination that makes the next step predictable. For example, move forward one entry in the font table and back one in the wallpaper table for every new block. While that pattern holds, the receiver needs just the starting addresses, steps and count.

[Try V11-B](#run-drt-v11-b) · [V11-B results](#v11-b-results) · [Full report in Indonesian](reports/hasil_v11b.md)

**V10-D combines two local ingredients.** Imagine your friend's laptop already has some fonts and a wallpaper. Can those files help build a photograph your friend has never received? Each instruction selects a block from the fonts and another from the wallpaper. The receiver adds them to build part of the photograph. Small blocks worked for four files. Shuffling the ingredients also gave full coverage, leaving the value of their original arrangement open.

[Try V10-D](#run-drt-v10-d) · [V10-D results](#v10-d-results) · [Full report in Indonesian](reports/hasil_v10d.md)

**V9 development.** The V8 findings led to a positional experiment with a fixed 64-element Base64 alphabet. The receiver needs the program and numeric recipe without an additional dictionary file. Six samples reconstructed exactly, including four historical files and two synthetic patterns. The 1 MiB random sample used a 1,058,197-byte recipe, while a 786,432-byte repeating pattern used a 62-byte recipe. Effectiveness depends on target structure.

[Try V9](#run-drt-v9) · [V9 results](#v9-results) · [V9 report in Indonesian](reports/hasil_v9.md)

**DRT V8 is available.** With a PNG wallpaper as the dictionary and a two-byte minimum reference length, the receiver reconstructed a CSV file, license text, a JPEG and random bytes exactly. All four recipes were larger than their targets. At minimum lengths of four or eight bytes, all four targets had gaps.

[Try V8](#run-drt-v8) · [V8 results](#v8-results) · [Full report in Indonesian](reports/hasil_v8.md)

DRT begins with a conceptual idea being explored through experiments. The name gives the research project an identity. Its scientific novelty remains to be established.

[An everyday example](#two-people-two-cookbooks-one-message) · [How it works](#what-travels-between-the-computers) · [Pure regeneration](#pure-regeneration-mode) · [Evaluation](#how-is-drt-evaluated) · [Research status](#current-research-status) · [Getting started](#start-with-the-included-examples)

## Where the idea came from

The inspiration came from scenes of cell regeneration in science fiction. Imagine a machine in a distant place that can rebuild an object using materials from its surroundings. The machine needs to know which materials to pick, how much of each to use, and exactly where each piece belongs.

Now imagine that object is a file. If you could dictate instructions to a computer somewhere else, **could that computer build an identical object entirely from local materials, simply by following your instructions?**

In the current scope of DRT, identity means that every byte of the file contents matches. Two photos can look identical on screen while the date stored inside one of them has changed. Even that small difference means exact regeneration has not been achieved.

## Two people, two cookbooks, one message

You and a friend own the same edition of a cookbook, with identical page numbers. You want to ask your friend to buy fish at the market at seven. The book contains these lines.

| Page | Line in the cookbook | Available words |
|---|---|---|
| 8 | BUY FISH AT THE MARKET. | Words 1 through 5 |
| 21 | BAKE AT LOW HEAT. | Word 2 |
| 34 | CUT INTO SEVEN PIECES. | Word 3 |

Instead of sending the words of the message, provide these instructions:

1. Take words 1 through 5 from page 8, without the period.
2. Take word 2 from page 21 and word 3 from page 34, omitting any punctuation.
3. Use a space from page 8 between each word, then take the period at the end of the line on page 8.

Your friend constructs this message from their own book:

> **BUY FISH AT THE MARKET AT SEVEN.**

The cookbook never contained that complete message. Every element, including spaces and punctuation, comes from the book your friend already owns. You supplied only locations and assembly rules. This is a simple example of pure regeneration.

The [three-line dictionary](examples/kamus_v8.txt) and [target message](examples/pesan_v8.txt) implement the Indonesian version of this example. V8 operates on byte ranges, so its cuts can fall inside words. Five references produce all 30 bytes, including the final newline. The complete recipe takes 113 bytes.

## What travels between the computers?

A *byte* is a small unit of data in a file. A program can look for identical sequences of bytes in two files, even if one holds a photo and the other holds a font. To identify a matching stretch, it can say where to start and how much to take.

A **dictionary** is material deliberately chosen because both computers already have it. It could be an older file, a collection of fonts or even the DRT script itself. A **recipe** in pure regeneration tells the receiver how to select, process and assemble those materials. It does not supply pieces of the source content as a substitute for missing material.

```mermaid
flowchart TD
    A["Original file on computer A"] --> C["Find ways to construct all content"]
    D["A's dictionary"] --> C
    C --> R["Recipe: locations and assembly rules"]
    R -->|"Sent to computer B"| B["Assemble the file on computer B"]
    E["B's identical dictionary"] --> B
    B --> F["An exact copy of the file contents"]
```

Computer B already has its dictionary when the recipe arrives. Once it has the complete recipe, it needs no access to the original file on computer A. The original stays intact and B creates a copy through a local process. The recipe tells B exactly what to write without any guesswork.

### What does a new, identical object mean?

**Identity of content** describes whether the output exactly matches the source file. **The method of construction** describes where each part of the output came from.

The file created on B is a new instance with identical contents. In pure regeneration, the entire result must be derived from elements already present locally through construction instructions. Creating a new file on B does not by itself demonstrate DRT success.

For example, emailing a photo also creates a new copy on the receiving computer, but its construction material is the photo content transmitted over the network. In pure regeneration, the photo is built from materials B already possessed before the recipe arrived, rather than photo content transmitted as raw data, Base64 or a compressed payload.

If the source contains internal metadata such as EXIF, comments or embedded dates, exact regeneration must preserve it. DRT does not aim to erase provenance, sanitize metadata or create a modified version of the source object.

### If both computers have the ingredients, why send a recipe?

Consider the words **EARTH** and **HEART**. Each uses the same five letters exactly once. If someone handed you those five letters in a bag, how would you know which word they meant?

A computer faces the same problem. Given enough time, it might try many arrangements. It still needs information to identify the right one. The easier the arrangement is to describe, the shorter a recipe we may be able to find.

## What is DRT trying to accomplish?

Imagine two laboratories, one on Earth and another on Mars. Both have supplies of colored pieces of the same shapes and sizes, normally used for various purposes.

The laboratory on Earth arranges these pieces into a mosaic unlike any previously built. The laboratory on Mars has never seen this mosaic and has no copy of it. Yet every type of piece it needs is already available there, scattered among its supplies and other objects.

What if the laboratory on Earth provided only instructions specifying which pieces to select, how to arrange them, and where to place each one? The laboratory on Mars could then build its own mosaic using materials it already has. The original mosaic would remain on Earth, while a new object with an identical arrangement would take shape on Mars.

**This is the vision of DRT: to regenerate an entire object at another location using elements already available there, without sending parts of the original object as material.**

In the digital world, the mosaic can be any file. Its pieces are data elements scattered throughout local files, such as fonts, programs, and documents that may be entirely unrelated to the source object. The recipe specifies how these elements are to be selected, processed, and arranged to produce a result identical down to every byte.

The central research question is how the entire object can be constructed using local resources and construction rules, even when the receiver has never possessed the original object. The recipe must still carry the information that specifies the correct arrangement, but may not insert pieces of the source content as new material. If a construction method has not been found, the pure regeneration attempt has not succeeded.

This illustration does not depend on network conditions or the distance between computers. Regeneration remains the primary goal, even if finding the recipe and constructing the object take longer. If the recipe ultimately becomes smaller than the original file, that is one indicator of the approach's effectiveness, rather than its sole purpose.

## Pure Regeneration Mode

Pure regeneration has been the aim of DRT from the outset. This term defines the requirements a construction method must satisfy, regardless of recipe size.

### Principles of pure regeneration

1. **Choose materials independently.** For confirmatory experiments, fix the dictionary and record its digest before choosing the target. Both machines use identical dictionary bytes. Label experiments that select dictionaries after initial observations as exploratory. Do not insert target content into the dictionary.
2. **The recipe serves only as instructions.** It may contain addresses, lengths, order, repeat counts or parameters of agreed construction rules. No operation may directly append target content as literal data, including literals disguised through Base64, encryption or compression.
3. **The entire result comes from local elements.** The receiver selects, reuses, arranges or processes dictionary elements using fixed rules. Transformations must not be used as a loophole to introduce target segments as new data parameters.
4. **Identity must be exact.** The result must match the original file down to every byte, including metadata embedded in the file.
5. **There is no fallback that transmits the source content.** If no pure recipe has been found, the process has not met the criteria of pure DRT. Hybrid results may be recorded as experimental reference cases.
6. **Efficiency is evaluated separately.** The recipe may exceed the source in size and the search may take a long time. This may limit practical usefulness, but does not invalidate pure regeneration if the construction requirements are met.

### Can random files be regenerated too?

Imagine a dictionary containing values 0 through 255 in order. If value 72 is at address 72, a list of single-byte addresses can literally equal the source. Shuffling that dictionary just substitutes a code for each value. V8 measures single-byte availability as a control only. Its decoder rejects single-byte references.

V8 accepts minimum reference lengths of 2, 4 or 8 bytes. These are experimental parameters. When a dictionary contains every byte pair, pair addresses can also act as substitute codes. We report several thresholds to expose this effect.

V8 searches raw bytes directly. Earlier Base64 experiments remain available for comparison. The recipe specifies the arrangement and therefore carries information about the target.

### Pure regeneration and hybrid experiments

| Aspect | DRT V8 · Pure Regeneration Mode | V1–V7 (preliminary experiments) |
|---|---|---|
| Construction material | Entirely derived from local resources | Can combine local material with source data |
| Recipe contents | Offsets, lengths, copy counts and verification metadata | Instructions, parameters, models, and potentially literals |
| When mapping is not found | The attempt has not succeeded | Fallback methods or original data are permitted |
| Recipe size | May exceed source size | Search prioritizes small packets |
| Status | Working copy-and-repeat prototype | Documented programs and experimental results |

V1–V7 help explore mapping, patterns, corrections, address costs and shared dictionaries. Exact file recovery in earlier versions does not automatically demonstrate pure regeneration.

### How does this relate to compression?

DRT prioritizes the origin of the material used to construct an object. In conventional transfer, the object's contents are transmitted. In conventional lossless compression, the contents are represented by a code that enables exact recovery. Some shared-information compression and dictionary-based coding techniques already use reference concepts that overlap with DRT.

Pure regeneration may compress its instruction list as long as that list still contains no target-content payload. However, calling something an instruction does not remove the information about the target. A recipe with one address per byte is mathematically similar to substitution coding. DRT does not claim to overcome information-theoretic limits, erase information about the target, or establish scientific novelty merely by excluding literals.

## How is DRT evaluated?

Primary success requires both exact content identity and construction of the entire contents from local elements without target literals. Transmission and computing costs then determine practical value.

| Aspect | Research question | Proposed measure |
|---|---|---|
| Content identity | Is the reconstructed object exact? | Compare every byte against the source. Report the number of exact recoveries out of all trials. |
| Regeneration purity | Is the entire result built from local elements without target literals? | Audit the recipe format and construction operations. Verify there is no raw or compressed target payload and each output byte can be traced to the dictionary or permitted operations on it. |
| Local resource use | How effectively are existing materials used? | Record dictionary spans, repetitions, transformations and contributions of each method. Compare genuinely shared dictionaries with reference conditions. |
| Independent recovery | Can the receiver build the file using its recipe and local resources alone? | Run recovery without access to the source file. Record every additional input. |
| Reproducibility | Do the same instructions and initial conditions yield identical content? | Repeat recovery in different computing environments using the same recipe and resources. |
| Efficiency | Do the benefits justify the work involved? | Measure recipe size, dictionary and program setup costs, processing time and memory requirements. |

Exact content and construction purity are strict requirements. Recipe size alone does not explain the origin of the construction material. Independent recovery is also a property of many compression systems, so the specific benefit of local dictionaries must be measured separately.

**Measurement status.** V8 measures maximum non-overlapping coverage, checks exact recovery and provides a reference trace. Tests used separate processes on one machine. Memory profiling and testing on physically separate machines remain open.

## Earlier dictionary layout experiment

One experiment kept a **4,096-byte** target fixed. We prepared three dictionaries of equal size. Each byte value appeared the same number of times across the three dictionaries. Only the arrangement changed. In each run, A and B had identical copies of that run’s dictionary.

| Available material | Matching positions | Recovery | Recipe size |
|---|---:|---|---:|
| The entire target appeared in one continuous span | 4,096 | **Identical** | 35 bytes |
| 41 positions in that span were swapped with positions elsewhere | 4,055 | **Identical** | 169 bytes |
| The entire dictionary was shuffled | 9 | **Identical** | 4,129 bytes |

Matching positions are counted within the same target span in each dictionary. The first case was like asking a friend to turn to one page. In the second, the receiver also needed to know what to correct. In the third, no beneficial recipe was found. The selected packet was equivalent in size to the whole source payload plus a header, making it **33 bytes larger** than the original file.

All three outputs achieved exact content recovery in the preliminary experiment. The third condition used a packet equivalent to the source data plus a header and did not meet the pure regeneration criteria. The other conditions have not been audited under strict pure regeneration rules. Equal building blocks and successful recovery alone cannot establish the benefit of dictionary-based regeneration. [See the recorded data](reports/control.csv).

## Current research status

### V13 results

We tested 11 random files, two block shapes and four modes. All 88 outputs matched byte for byte. The table shows the smallest full packet for each version on the same inputs.

| Original | V12 bytes | V13 bytes | V13 above original |
|---|---:|---:|---:|
| 1 KiB | 1,242 | 1,133 | +109 B |
| 4 KiB | 4,545 | 4,205 | +109 B |
| 16 KiB | 17,699 | 16,493 | +109 B |
| 64 KiB | 69,646 | 65,645 | +109 B |
| 128 KiB | 138,852 | 131,180 | +108 B |
| 256 KiB | 277,400 | 262,253 | +109 B |
| 512 KiB | 554,218 | 524,396 | +108 B |
| 1 MiB | 1,107,455 | 1,048,685 | +109 B |
| 2 MiB | 2,213,982 | 2,097,260 | +108 B |
| 4 MiB | 4,427,556 | 4,194,413 | +109 B |
| 8 MiB | 8,854,329 | 8,388,716 | +108 B |

Each rank uses 24 bits for four Base64 symbols. The smallest packets used only ranks. Rules that moved both addresses and optionally rotated the previous output never matched more than two consecutive blocks. The improvement over V12 came from ranking. The extra 108–109 bytes consist of a 107-byte header and final block rounding. [Methods and limitations (Indonesian)](reports/hasil_v13.md) · [Full CSV](reports/v13.csv).

### V12 results

V11-B looked for two simultaneous arithmetic progressions. V12 lets one address vary freely and includes its full cost. Mode a3 predicts font addresses (A) and b3 predicts wallpaper addresses (B) for runs of at least three blocks. Modes a4 and b4 retain only runs of four or more. Plain stores ordinary address pairs. The program selects the smallest packet for the requested shape.

| Target | Block | Original bytes | Best V11-B bytes | V12 mode | Best V12 bytes |
|---|---|---:|---:|---|---:|
| Stocks.csv | 2×2 | 67,924 | 70,163 | b4 | 70,112 |
| GPL-3 | 2×2 | 35,149 | 39,267 | b3 | 37,580 |
| china.jpg | 2×2 | 196,653 | 219,615 | b3 | 208,236 |
| OS random | 2×2 | 1,048,576 | 1,169,799 | b3 | 1,107,507 |
| Stocks.csv | 1×4 | 67,924 | 55,837 | plain | 55,837 |
| GPL-3 | 1×4 | 35,149 | 28,331 | plain | 28,331 |
| china.jpg | 1×4 | 196,653 | 219,227 | b3 | 208,118 |
| OS random | 1×4 | 1,048,576 | 1,169,811 | b3 | 1,107,485 |

**On random data with 1×4 blocks, wallpaper address runs covered 287,130 out of 349,526 blocks (82.15%).** Each run stores its first two addresses, leaving 95,832 wallpaper addresses (27.42% of all blocks) for the receiver to calculate. The longest run spanned only four blocks. With 95,649 short runs, the cost of recording their locations and lengths mattered. Compressing those records saved 70,991 bytes in b3. The final packet was 62,326 bytes smaller than V11-B for the same shape and still 58,909 bytes larger than the original file.

Taking the smaller size across both shapes, V12 improved on the photograph and random bytes. Ordinary pairs remained the best choice for the CSV and license. All 100 reconstructions matched byte for byte on one machine. [Costs, controls and limitations (Indonesian)](reports/hasil_v12.md) · [V12 data](reports/v12.csv).

### V11-B results

When many address pairs produce the same block, can we choose a sequence that follows a rule? V11-B searches for two starting addresses and two fixed steps covering at least three consecutive blocks. Each generated pair must be exact. Blocks outside runs still use local address pairs. One block without a valid pair prevents packet creation.

**Controlled example.** We deliberately built a 12,288-byte target with A starting at 4,000 and advancing by one, while B started at 6,000 and moved back by one. The sender received only the target and both ingredients. By changing 3,820 address choices, the search recovered one rule for 4,096 blocks. The packet fell from 13,855 to **119 bytes**. Shuffling the target blocks preserved the number of choices but eliminated all detected runs. That packet took 13,851 bytes.

**Four historical files.** The first size column uses the first pair without formulas. The next two apply formulas to first pairs or allow alternative pairs. The final column counts blocks covered by alternative-mode rules where at least one address changes, excluding constant repeats.

| Target | Block | V10-D bytes | First-pair formula bytes | Alternative-pair formula bytes | Blocks with moving addresses |
|---|---|---:|---:|---:|---:|
| Stocks.csv | 2×2 | 70,163 | 70,163 | 70,163 | 0 |
| GPL-3 | 2×2 | 39,267 | 39,267 | 39,267 | 0 |
| china.jpg | 2×2 | 219,615 | 219,617 | 219,620 | 3 |
| OS random | 2×2 | 1,169,799 | 1,169,799 | 1,169,819 | 9 |
| Stocks.csv | 1×4 | 55,837 | 56,500 | 56,447 | 3 |
| GPL-3 | 1×4 | 28,331 | 28,370 | 28,370 | 0 |
| china.jpg | 1×4 | 219,227 | 219,247 | 219,247 | 0 |
| OS random | 1×4 | 1,169,811 | 1,169,811 | 1,169,827 | 15 |

Every packet reconstructed exactly. **None of the four files improved on V10-D**, including with both ingredients shuffled. For 1×4 random data, new rules covered only 15 of 349,526 blocks. Recording those five short rules added 16 bytes. Automatic selection chose the packet without formulas in all historical configurations. [Method, costs and limitations (Indonesian)](reports/hasil_v11b.md) · [V11-B data](reports/v11b.csv).

### V10-D results

V10-D lays out Base64 symbols in rows of 96 columns. For each target block, the sender searches for **two local block numbers**. The receiver adds the numbers at corresponding positions, wrapping around at 64. For example, 53 plus 18 gives 7. Each pair of addresses produces several symbols. The format has no per-cell correction values. One missing block prevents the program from issuing a recipe.

| Target | Original bytes | V9 recipe bytes | V10-D 2×2 recipe bytes | 2×3 coverage | 3×3 coverage |
|---|---:|---:|---:|---:|---:|
| Stocks.csv | 67,924 | 52,526 | 70,163 | 0.822% | 0% |
| GPL-3 | 35,149 | 32,722 | 39,267 | 0.704% | 0% |
| china.jpg | 196,653 | 198,665 | 219,615 | 0.779% | 0% |
| OS random | 1,048,576 | 1,058,197 | 1,169,799 | 0.748% | 0% |

**All four 2×2 outputs matched byte for byte.** For the photograph, the font table alone covered 970 of 262,204 symbols and the wallpaper alone covered 204. Adding blocks from both tables covered the whole photograph. There are far more possible pairs than individual blocks. Even after shuffling both ingredients, all four targets reconstructed exactly with new 2×2 recipes.

The receiver uses both local ingredients. The address choices still carry the information that determines the photograph. All four 2×2 recipes were larger than V9. With four symbols in a row (1×4), the GPL-3 recipe fell to **28,331 bytes** compared with 32,722 bytes in V9. V9 remained smaller for the other three files. [Four-symbol row comparison, synthetic controls and limitations (Indonesian)](reports/hasil_v10d.md) · [V10-D data](reports/v10d.csv).

### V9 results

V8 led to a new question. If the dictionary is only a symbol address table, is an external dictionary file useful? V9 uses the 64 standard Base64 characters already built into the program. Each element has an ID from 0 to 63. The recipe describes where to place each element. Base64 padding is recovered from the original length.

For example, the positions of A in `ABACABAC` are 0, 2, 4 and 6 (zero-based). The formula 2n describes these four positions for n from 0 to 3. The V9 program explores equal gaps, periodic gaps, positional deltas and Rice coding. It also tests positions relative to unfilled slots and compression of the numeric streams. Each sample is tested with 48 candidates.

| Target | Original bytes | V7 bytes | V8 wallpaper bytes | V9 without additional compression | Best V9 bytes |
|---|---:|---:|---:|---:|---:|
| CSV | 67,924 | 8,428 | 238,185 | 53,930 | 52,526 |
| GPL-3 | 35,149 | 9,349 | 124,257 | 32,729 | 32,722 |
| JPEG | 196,653 | 170,048 | 709,081 | 198,967 | 198,665 |
| OS random | 1,048,576 | 1,048,609 | 3,789,361 | 1,058,591 | 1,058,197 |
| Periodic pattern | 786,432 | — | — | 62 | 62 |
| Pattern with periodic corrections | 786,432 | — | — | 1,373 | 124 |

**Every sample reconstructed byte for byte.** V7 and V8 sizes are historical results; the last two rows are new controls. V9 reduces the mapping cost relative to V8 on all historical samples without an external reference file. V7 still produces smaller recipes on all four historical files. General-purpose compressors also perform better on the historical samples. The random file's V9 recipe is 72.07% smaller than the V8 wallpaper recipe, but 0.92% larger than the original file.

V9 demonstrates that some positional structures admit compact numeric descriptions. The fixed alphabet contains no target-specific structure. The positional recipe still communicates arrangement information. Exact regeneration and size effectiveness are evaluated separately. [Methods, compressor comparison and limitations (Indonesian)](reports/hasil_v9.md) · [V9 data](reports/v9.csv).

### V8 results

V8 can only copy dictionary ranges and repeat them. **k** is the minimum length of each reference. Even a one-byte gap prevents the encoder from issuing a recipe. The table shows **k = 2**. Every reported recipe size corresponds to a byte-for-byte match verified by the benchmark.

| Target | Original bytes | Font recipe bytes | Wallpaper recipe bytes |
|---|---:|---:|---:|
| Stocks.csv | 67,924 | 186,265 | 238,185 |
| GPL-3 license | 35,149 | 96,641 | 124,257 |
| china.jpg | 196,653 | 1 byte missing | 709,081 |
| OS random data | 1,048,576 | 1 byte missing | 3,789,361 |

**Why did the outcomes differ?** The font dictionary contains 65,517 distinct byte pairs. The system wallpaper PNG contains all 65,536. That wallpaper allows any even-length target to be assembled two bytes at a time. An odd-length target also needs a suitable odd-length match. The random file required a recipe 3.61 times its size. Every output byte came from the dictionary, while the addresses still encoded their arrangement.

At **k = 4 and k = 8**, neither dictionary reconstructed any of the four targets in full. Random data coverage with the wallpaper fell from 100% to 0.373268% and then 0%. We added the wallpaper as an exploratory dictionary after inspecting initial font results. Findings are specific to the tested inputs and operations. [Methods and analysis in Indonesian](reports/hasil_v8.md) · [Complete results](reports/v8.csv).

### Historical V7 results

**Peta Base64 V7 can create recipes and reconstruct files locally using a hybrid approach.** This is an exploratory result, not a claim that the Pure Regeneration Mode goal has been achieved. The original experiments simulated two computers using separate processes and directories on one Linux machine. Users still transfer the packet themselves. The program restores the entire file contents, including information stored inside the file. Filenames, permissions and filesystem timestamps are outside its scope.

#### V7 exact recovery

All four main samples were recovered byte for byte (4 out of 4). The receiver used a recipe and an identical dictionary in a separate directory. The project has not yet tested recovery across two physically separate computers. The 4-out-of-4 result measures exact recovery, not success under pure regeneration.

#### V6 and V7 packet sizes

| Sample | Exact recovery (preliminary) | Original | V6 recipe | V7 recipe | Change from original |
|---|---|---:|---:|---:|---:|
| Numeric table, Stocks.csv | Yes | 67,924 | 37,519 | 8,428 | −87.59% |
| GPL-3 license text | Yes | 35,149 | 21,397 | 9,349 | −73.40% |
| Photo, china.jpg | Yes | 196,653 | 196,278 | 170,048 | −13.53% |
| OS random data | Yes | 1,048,576 | 1,048,613 | 1,048,609 | +33 bytes |

All sizes are in bytes. Both sides already had the program and a 16 MiB font dictionary. These figures document recipe costs from the [V7 experiments](reports/hasil_peta_v7.md). The savings do not directly measure the percentage of the object built from dictionary contents. For random data specifically, the V7 packet contains the original payload plus a 33-byte header. That sample was recovered exactly but did not succeed under pure regeneration. The other results have not undergone a strict purity audit.

**How much did the dictionary itself contribute?** For the GPL-3 sample, the same configuration produced 9,707 bytes without text samples from the fonts and 9,349 bytes with them. The dictionary saved **358 bytes**. Some fonts contained similar licensing language. For the numeric table and JPEG, most savings came from how the program modeled patterns inside the files themselves.

### Reference case: when local materials are already related to the target

In the [Resep64 V3 experiment](reports/hasil_uji_resep64_v3.md), the old report was **66,557 bytes**. The complete version, with nine additional rows, was **67,924 bytes**. With the old report on both machines, the recipe for the complete new version took **487 bytes**, including the instructions and compressed additions.

This hybrid experiment provides a reference case where the relationship between the local material and the target is already clear; compressed additions were still permitted at that stage. DRT's central challenge is to find ways to regenerate an object when the receiver has no previous version and the available materials come from unrelated files.

### Research boundaries and next steps

Phase 1 began with experiments in splitting and reassembling files. By V13, the receiver could reconstruct all 11 random test files exactly using a catalog built from two local sources. Each 24-bit block number still carried as much information as the block it represented. For a fixed alphabet/dictionary and decoder, there are fewer short recipes than possible files. No method can guarantee a smaller recipe for every file. [History through V7](docs/HISTORY.md).

Phase 2 will explore a different question in a separate repository. Can a small set of local rules guide digital cells to grow from an initial state into a file that matches the target byte for byte?

---

## Start with the included examples

### Run DRT V13

This experiment uses a C++20 compiler named `c++`, Python and NumPy. Supply two local files with enough distinct blocks. The sender needs over 2 GiB of RAM. The command creates fresh random samples from 1 KiB to 8 MiB. Omit `--compare-v12` to run V13 alone.

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v13.py font.bin wallpaper.png --compare-v12 > v13.csv
```

### Run DRT V12

Use a fresh demo directory. The sender needs Python, NumPy and a C++17 compiler named `c++`. The receiver needs Python, NumPy, the modules `drt_v10d.py`, `drt_v11b.py`, `drt_v12.py`, both ingredients and the packet. This example was tested with Python 3.12.16.

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v12.py --demo-dir demo12 > demo12.csv
python3 drt_v12.py buat demo12/predict_a demo12/a demo12/b demo12/paket --shape 1x4
python3 drt_v12.py audit demo12/paket demo12/a demo12/b
python3 drt_v12.py pulihkan demo12/paket demo12/a demo12/b demo12/hasil
cmp demo12/predict_a demo12/hasil
```

The audit shows 4,096 blocks with address A starting at 4,000 and increasing by one. Each partner B takes 14 bits. This example deliberately follows the rule. For other files, use `--shape 1x4` or `--shape 2x2`. The default is `--mode best`. One missing pair causes exit code 2 without writing a packet.

### Run DRT V11-B

Run from the repository root. The sender needs Python, NumPy and a C++17 compiler available as `c++`. The program compiles the search helper in a temporary directory. The receiver needs only Python, NumPy, `drt_v10d.py`, `drt_v11b.py`, both ingredients and the packet. This example was tested with Python 3.12.16 and a fresh demo directory.

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v11b.py --demo-dir demo11 > demo11.csv
python3 drt_v11b.py buat demo11/formula demo11/a demo11/b demo11/paket --shape 1x4 --mode alt
python3 drt_v11b.py audit demo11/paket demo11/a demo11/b
python3 drt_v11b.py pulihkan demo11/paket demo11/a demo11/b demo11/hasil
cmp demo11/formula demo11/hasil
```

The audit shows starting addresses 4,000 and 6,000, steps +1 and −1, and a length of 4,096 blocks. Replace `demo11/formula` with `demo11/permuted` and use a new output path to try the shuffled order. For other files, omit `--mode alt` to select the smallest of the three tested packets. Exit code 2 indicates missing blocks and no packet is written.

### Run DRT V10-D

This synthetic demo creates two small ingredients and a target deliberately built from them. Use a fresh demo directory. Tested with Python 3.12 and NumPy 2.3.5.

```bash
python3 -m pip install numpy==2.3.5
python3 tools/benchmark_v10d.py --demo-dir demo10 > demo10.csv
python3 drt_v10d.py buat demo10/demo demo10/a demo10/b demo10/paket --shape 3x3
python3 drt_v10d.py pulihkan demo10/paket demo10/a demo10/b demo10/hasil
cmp demo10/demo demo10/hasil
python3 drt_v10d.py audit demo10/paket demo10/a demo10/b > demo10/audit.jsonl
```

Expect an exact 6,912-byte file from a 134-byte recipe. The `audit` command lists both addresses for each block. Replace `demo10/demo` in the `buat` command with `demo10/gap` and use a new output path to try a single-symbol change. The program returns exit code 2 without writing a recipe. For your own files, try `--shape 2x2` with the same two ingredients on both sides. See [limits and full instructions (Indonesian)](reports/hasil_v10d.md).

### Run DRT V9

Use Python 3.8 or later from the repository root. V9 uses the standard library and requires no dictionary file. Provide the original file to create the recipe; the receiver needs the recipe.

```bash
python3 drt_v9.py buat examples/pesan_v8.txt pesan.drt9
python3 drt_v9.py pulihkan pesan.drt9 hasil-v9.txt
cmp examples/pesan_v8.txt hasil-v9.txt
```

Add `--plain` to the `buat` command to disable additional compression of the numeric stream. Use fresh output names. The prototype limits targets to 8 MiB. [Reproduce the experiments (Indonesian)](reports/hasil_v9.md).

### Run DRT V8

From the repository root, use Python 3.8 or later with the standard library. Choose fresh output names. The final comparison command runs on Linux or macOS.

```bash
python3 drt_v8.py buat examples/pesan_v8.txt examples/kamus_v8.txt pesan.drt8 --min 2
python3 drt_v8.py audit pesan.drt8 examples/kamus_v8.txt --trace
python3 drt_v8.py pulihkan pesan.drt8 examples/kamus_v8.txt hasil.txt
cmp examples/pesan_v8.txt hasil.txt
```

Computer A runs `buat` to create the recipe. B requires only the script, an identical dictionary and the recipe. The `audit --trace` command shows where each output range comes from. Run `pulihkan` to reconstruct. Only the evaluator needs both files for `cmp`, which prints nothing on success.

Substitute your target and dictionary to try other inputs. Select `--min 2` (default), `--min 4` or `--min 8`. The receiver can enforce a minimum with the same option. Incomplete coverage returns exit status 2 and JSON fields `covered_bytes` and `missing_bytes`. The target limit is 8 MiB and the dictionary limit is 128 MiB. [Tests and packet format in Indonesian](reports/hasil_v8.md).

### Historical V7 and Resep64 examples

Use Python 3.8 or later with the standard `zlib`, `bz2` and `lzma` modules. NumPy is optional and accelerates large dictionary searches. Run commands from the repository root. The CLI uses Indonesian verbs. `buat` creates a packet and `pulihkan` restores it.

```bash
python3 peta_base64_v7.py pulihkan examples/contoh_lisensi.p64 peta_base64_v7.py hasil.txt
```

The V7 script doubles as the dictionary. The **9,705-byte** example restores the **35,149-byte** GNU GPL version 3 text. Its size differs from the table because the dictionary is different. Keep the script byte-identical, including line endings. Use a new output filename.

The second example uses the Resep64 engine. A **19-byte** recipe describes a synthetic 1 MiB diagonal pattern. This result is specific to that pattern.

```bash
python3 legacy/resep64_v3.py pulihkan examples/diagonal.r64 diagonal.bin
```

Open the [Base64 position illustration](examples/posisi-base64.html) locally in a browser. Move the slider to explore all 70 arrangements of four As and four Bs. The principle is the same as in the EARTH and HEART example.

## Send a file with V7 (hybrid)

**V7 experiment (hybrid).** No V7 option guarantees literal-free reconstruction.

**On computer A**, substitute the input filename for `data.csv`. Supply the original bytes. The mapping methods internally convert both inputs into Base64 characters to compare positions. Converting to Base64 alone increases the size.

```bash
python3 peta_base64_v7.py buat data.csv peta_base64_v7.py kirim.p64
```

If a packet is written, transfer `kirim.p64` to computer B. This command does not require a packet smaller than the source, so larger packets can also be observed. Remember that a V7 packet may contain original data; successful recovery using these commands does not establish pure regeneration. Use a fresh packet filename.

**On computer B**, use an identical copy of the script.

```bash
python3 peta_base64_v7.py pulihkan kirim.p64 peta_base64_v7.py hasil.csv
```

Other files can serve as dictionaries. If both computers have the same `lama.csv`, supply it as the dictionary argument in both commands. The same OS version alone does not guarantee identical files.

| Sender option | Effect |
|---|---|
| `--peta` | Restrict the search to dictionary mapping methods. These may still use literals. |
| `--tahap-v6` | Compare V6 recipes with re-encoded V6 instructions. |
| `--lanjut lama.p64` | Start from a matching P64B–F packet and dictionary. |
| `--cepat` | Skip the V6 virtual search and try fewer candidates. |
| `--banding` | Show packet sizes and the best method in each group. |
| `--hanya-hemat` | Only write a packet if it is smaller than the source. |

V7 defaults to a 64 MiB limit per input file and dictionary. Indexes may need several times the input size in RAM. Only use trusted recipes. Size checks, the dictionary identifier and CRC32 detect common data errors. This program does not provide authentication or encryption.

## Technical notes and setup costs

In `F = G(D, R)`, the receiver runs decoder `G` with shared resources `D` and recipe `R` to produce the target bytes `F`. A recipe may copy spans, repeat motifs, transform symbols or correct individual positions. In the V7 experiments, unpredictable content may be included as literals. In Pure Regeneration Mode, such operations are prohibited; every portion must be constructed through references and permitted dictionary operations. The recipe still carries target-selection information.

V7 also tries direct and format-specific methods. A branch stops when the tested next layers save no bytes or the 32-layer limit is reached. The search does not guarantee a global minimum.

**Count setup costs.** In fast mode with the script as the dictionary, the three structured files totaled 299,726 bytes and produced 188,181 bytes of packets. If the receiver also needs the 119,983-byte script, the first transfer costs 308,164 bytes. The cost of that script disappears on subsequent transfers while both sides keep the same version.

## Repository map

| Path | Contents |
|---|---|
| [V13](drt_v13.py) · [C++ index](tools/v13_transform.cpp) · [Benchmark](tools/benchmark_v13.py) | Block ranks and transformations on random files. |
| [V13 report](reports/hasil_v13.md) · [CSV](reports/v13.csv) | 88 results and matched V12 comparisons. |
| [drt_v12.py](drt_v12.py) · [Shared C++ search](tools/v11b_search.cpp) | One predictable address, partner costs, reconstruction and audit. |
| [V12 tests](tests/test_drt_v12.py) · [Benchmark](tools/benchmark_v12.py) | Two prediction directions and four synthetic controls. |
| [V12 report](reports/hasil_v12.md) · [CSV](reports/v12.csv) | Five packet options per configuration. |
| [drt_v11b.py](drt_v11b.py) · [C++ search](tools/v11b_search.cpp) | Alternative pairs, formulas, recovery and audit. |
| [V11-B tests](tests/test_drt_v11b.py) · [Benchmark](tools/benchmark_v11b.py) | Reference search, controls and historical comparisons. |
| [V11-B report](reports/hasil_v11b.md) · [CSV](reports/v11b.csv) | Formula coverage and total packet sizes. |
| [drt_v10d.py](drt_v10d.py) | Two-source block synthesis, recovery and address audit. |
| [V10-D tests](tests/test_drt_v10d.py) · [Benchmark](tools/benchmark_v10d.py) | Synthetic examples and two-source controls. |
| [V10-D report](reports/hasil_v10d.md) · [CSV](reports/v10d.csv) | Coverage, recipe sizes and shuffle controls. |
| [drt_v9.py](drt_v9.py) | Position recipes using the fixed Base64 alphabet. |
| [V9 tests](tests/test_drt_v9.py) · [Benchmark](tools/benchmark_v9.py) | Formula tests and size comparison. |
| [V9 report](reports/hasil_v9.md) · [CSV](reports/v9.csv) | Findings, methods and 48 candidates per sample. |
| [drt_v8.py](drt_v8.py) | Literal-free recipe creation, audit and recovery. |
| [V8 tests](tests/test_drt_v8.py) · [Benchmark](tools/benchmark_v8.py) | Automated checks and experiment reproduction. |
| [V8 report](reports/hasil_v8.md) · [CSV](reports/v8.csv) | Format, methods, findings and limitations. |
| [peta_base64_v7.py](peta_base64_v7.py) | Latest hybrid prototype, including a decoder for P64A–G. |
| [legacy](legacy/) | Resep64 V1–V3, Kamus OS and Peta Base64 V1–V6. |
| [examples](examples/) | A real text recipe, two synthetic patterns and an interactive illustration. |
| [History](docs/HISTORY.md) | Starting assumptions, version history, negative results, limitations and future work. |
| [Resep64 V3 report](reports/hasil_uji_resep64_v3.md) · [Peta V7 report](reports/hasil_peta_v7.md) | Original reports in Indonesian. Historical commands assume the named files are in the working directory. |
| [Results](reports/) | Tables, [historical logs](reports/logs/) and [digests of the 15 original files](reports/originals.csv). |
| [Research tools](tools/) | Dictionary layout experiment and optional local archive reader. |

## Publication status

DRT is a project name and working hypothesis with pure regeneration as its primary vision. V8 tests regeneration through dictionary spans. V9 tests synthesis from the fixed Base64 alphabet via positional recipes. V10-D tests synthesis from two local sources. V11-B searches for arithmetic runs among alternative pairs. V12 measures the cost of predicting only one address. V13 tests block ranks and transformations. Scientific novelty remains unestablished. Related work includes delta encoding, lossless compression with shared side information and conditional Kolmogorov complexity. See the [research notes](docs/HISTORY.md) and [material credits](NOTICE.md). A project source code license has yet to be selected.

## Next research direction — Phase 2: Digital Cellular Regeneration

Phase 2 returns to the inspiration behind DRT's original idea: object regeneration through mechanisms resembling biological cell growth.

Imagine a seed growing into a tree. The seed carries information that regulates development, while the materials used to build roots, stems and leaves come from its environment. Phase 2 will explore an analogous mechanism for digital objects. The receiving computer has an environment containing shared digital elements. A recipe acts as control information that enables those elements to interact, change, replicate and form the target structure.

**The central question of Phase 2 is whether a digital object can grow into an exact replica through locally applied growth rules using materials already available on the receiving computer.** Pure regeneration remains the primary objective. Recipe efficiency is a benefit to be measured throughout the research.

### Foundations from Phase 1

- V1–V13 explored positional mapping, shared dictionaries, two-source combinations, address formulas and block ranks.
- V13 achieved exact regeneration in all 88 reported tests. For the 8 MiB random sample, its smallest packet was 8,388,716 bytes, just 108 bytes larger than the target.
- In V13, a 24-bit rank represents a 24-bit block. Ranking still conveys the information needed to select each block. The tested rules for growing multiple consecutive blocks did not produce savings on the random samples.
- This motivates exploring more general growth mechanisms in which an element's state and its interactions with its environment can determine subsequent states.

See the [V13 report (Indonesian)](reports/hasil_v13.md) for the results, limitations and baselines informing Phase 2.

### Conceptual model

The biological terms below serve as analogies for computational designs.

| Biological inspiration | Proposed research application |
|---|---|
| Cell | A digital unit that holds a state and can interact with its neighbors. |
| DNA | An initial recipe containing rules, initial conditions, parameters and termination instructions. |
| Nutrients | Elements obtained from files or other shared resources already available on both computers. |
| Environment | The space in which cells interact, potentially a sequence, matrix or other structure. |
| Division and differentiation | Activation of new cells and changes in cell state through local rules. |
| Metabolism | Selection and transformation of local elements into material for the digital structure. |
| Regeneration | Growth or recovery of a structure through interactions between cells. |
| Resulting organism | The final digital object with exactly the same bit sequence as the target. |

The sender searches for a recipe using the target and the shared environment. The receiver runs the rules from an initial state, obtains local material and builds the structure gradually. The final result must have the exact binary content and length of the target, without access to the original file on the receiving side.

### Experimental roadmap

The following version numbers form an initial roadmap. Designs may evolve in response to earlier findings.

| Stage | Research focus |
|---|---|
| **V14 — Cellular Automata** | Build a deterministic digital growth engine. Test local interactions, state changes, division, iteration counts and stopping conditions in one- and two-dimensional spaces. |
| **V15 — Digital DNA** | Explore how to find initial recipes and rules that grow a target structure. Compare exhaustive search, optimization, recursive rules and, where relevant, learned cellular rules. |
| **V16 — Digital Metabolism** | Integrate local resources unrelated to the target as growth material. Test transformations, material exchange and the actual contribution of shared resources against a basic symbol dictionary. |
| **V17 — Digital Evolution** | Use genetic algorithms and genetic programming to search for rules capable of generating exact targets. Measure success, recipe complexity, search time and rule reuse. |

Experiments will begin with small patterns that can be studied exhaustively, then progress toward random files ranging from **1 KiB to 8 MiB**, consistent with the main scope of the later Phase 1 experiments.

### Scientific foundations and prior work

Phase 2 will study and, where feasible, reproduce or adapt relevant previous research. Initial references include the following.

| Research or field | Relevance to DRT |
|---|---|
| A. Lindenmayer (1968), [Mathematical Models for Cellular Interactions in Development](https://doi.org/10.1016/0022-5193(68)90079-9) | Models of development based on cellular states and inputs from neighboring cells. A foundation for exploring L-systems and recursive growth. |
| Mordvintsev et al. (2020), [Growing Neural Cellular Automata](https://distill.pub/2020/growing-ca/) | Pattern growth from a single cell, maintenance of shape and recovery of erased regions. DRT will explore binary targets that require exact identity. |
| Wiktor Macura (2006), [Data Compression with Cellular Automata](https://wolframscience.com/conference/2006/presentations/macura.html) | A research presentation on representing data by automaton rules and initial conditions. Relevant to generative recipe search. |
| [Completely Reproducible Description of Digital Sound Data with Cellular Automata](https://doi.org/10.1016/S0375-9601(01)00610-7) (2002) | Research on lossless reproduction of sound data using cellular rule dynamics. Relevant as a comparison for binary data reconstruction. |
| Chavoya and Duthen (2006), [Using a Genetic Algorithm to Evolve Cellular Automata for 2D/3D Computational Development](https://www.cs.york.ac.uk/rts/docs/GECCO_2006/docs/p231.pdf) | Searching for automaton rules that produce target structures through genetic algorithms. |
| C. E. Shannon (1948), [A Mathematical Theory of Communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x), and algorithmic information theory | Foundations for assessing target-selection information, recipe length and description complexity relative to shared resources. |

Additional areas to study as needed include artificial life, reversible computing, self-organization and program optimization. Adaptations of prior code or models will respect licenses and attribution. These are initial references, and the related-work review remains incomplete.

### Methodology and success criteria

- **Pure regeneration.** Recipes must contain no source-file fragments or literal correction data to append to the output. Construction rules and the origin of elements must be auditable.
- **Exactness.** Compare every output byte with the target and verify length and SHA-256. Visual resemblance and the fraction of matching bits serve only as progress indicators.
- **Shared environment.** Establish shared materials, general rules and engine versions before selecting targets. Count any target-specific rules, model weights, tables, initial conditions or resources in full as recipe or setup costs.
- **Reproducibility.** Control cell update order, seeds, numeric representations and stopping conditions. Test reconstruction in independent processes and, where possible, on separate physical devices.
- **Experimental controls.** Compare real local resources with basic symbols and shuffled sources. Use material replacement or removal controls to measure the contribution of shared material. Include V13 as a baseline.
- **Cost evaluation.** Record regeneration coverage, complete recipe size, search and growth times, memory use and resource setup costs. Document both successful and unsuccessful results.
- **Open research.** Proceed through literature review, reproduction, adaptation, experimentation, evaluation and publication of reproducible code and results. Maintain hypothesis, methodology, reference and research logs.

### Hypothesis and research limits

The hypothesis to be tested is whether local growth rules and shared material can provide effective generative descriptions for particular classes of digital objects while enabling exact, pure regeneration.

For a fixed deterministic engine and shared environment, there are 2^n possible n-bit targets, while recipes shorter than n bits have at most 2^n − 1 possible values. Therefore, some n-bit targets cannot be regenerated from shorter recipes. Extended search time, cellular models and rule evolution remain subject to this information limit. A recipe as large as or larger than its target may still satisfy pure regeneration if it follows the defined construction rules.

Phase 2 has yet to be implemented or tested in this repository. The scientific novelty of the proposed combination remains to be investigated. **This repository remains the archive of Phase 1 through V13. Digital Cellular Regeneration is planned to continue in a separate repository, starting with V14.** A link will be added once the new repository is available.
