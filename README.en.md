# Digital Regeneration Theory (DRT)

[Bahasa Indonesia](README.md) · **English**

> “If the other computer already has the ingredients, why send the whole file? Send the recipe and let it put the pieces together.”

Imagine sending a photo to a friend in another city. Your friend has never received that photo. But their laptop already holds thousands of files. Some of them may be identical to files on yours, from the fonts that came with the operating system to the programs you both use every day.

**Could pieces of your photo already be scattered across files on your friend’s laptop, even in files that have nothing to do with photography?**

That question inspired *Digital Regeneration Theory*, or DRT.

**The central idea is to recreate a digital object in another location using elements that are already available at the destination.** The research asks how much of the object the receiver can build locally by following instructions, and what additional information it still needs. Reducing the size of the transmission is one potential benefit of that process.

DRT begins with a conceptual idea being explored through experiments. The name gives the research project an identity. Its scientific novelty remains to be established.

[An everyday example](#two-people-two-cookbooks-one-message) · [How it works](#what-travels-between-the-computers) · [Evaluation](#how-is-drt-evaluated) · [Research status](#current-research-status) · [Getting started](#start-with-the-included-examples)

## Where the idea came from

The inspiration came from scenes of cell regeneration in science fiction. Imagine a machine in a distant place that can rebuild an object using materials from its surroundings. The machine needs to know which materials to pick, how much of each to use, and exactly where each piece belongs.

Now imagine that object is a file. If you could dictate instructions to a computer somewhere else, **how little could you say and still get an exact copy?**

In the current scope of DRT, identity means that every byte of the file contents matches. Two photos can look identical on screen while the date stored inside one of them has changed. Even that small difference means exact regeneration has not been achieved.

## Two people, two cookbooks, one message

You and a friend own the same edition of a cookbook. You’ve agreed to meet tomorrow morning. Now you need to tell your friend where and when. You find these lines in the book.

| Page | Line in the cookbook | Words you can reuse |
|---|---|---|
| 8 | BUY FISH **AT THE MARKET** | Words 3 through 5 |
| 21 | BAKE **AT** LOW HEAT | Word 2 |
| 34 | CUT INTO **SEVEN** PIECES | Word 3 |

Try following these instructions as your friend would.

1. Write the word **MEET**.
2. Take words 3 through 5 from the line on page 8.
3. Take word 2 from the line on page 21, then word 3 from the line on page 34.
4. Put one space between words and add a period at the end.

> **MEET AT THE MARKET AT SEVEN.**

The cookbook never contained your invitation. Your friend still managed to assemble five of the six words from their own copy. You supplied one new word, directions to the others, and a rule for putting them together.

For this short message, typing the sentence directly would have been quicker. Now imagine a single instruction could stand in for **a hundred pages** that both copies already share. When do the directions become cheaper to send than the material they describe?

## What travels between the computers?

A *byte* is a small unit of data in a file. A program can look for identical sequences of bytes in two files, even if one holds a photo and the other holds a font. To identify a matching stretch, it can say where to start and how much to take.

A **dictionary** is material deliberately chosen because both computers already have it. It could be an older file, a collection of fonts or even the DRT script itself. A **recipe** tells the receiver how to use those materials. It also carries any new pieces the receiver cannot produce locally.

```mermaid
flowchart TD
    A["Original file on computer A"] --> C["Find reusable pieces"]
    D["A's dictionary"] --> C
    C --> R["Recipe with locations, order and new pieces"]
    R -->|"Sent to computer B"| B["Assemble the file on computer B"]
    E["B's identical dictionary"] --> B
    B --> F["An exact copy of the file contents"]
```

Computer B already has its dictionary when the recipe arrives. Once it has the complete recipe, it needs no access to the original file on computer A. The original stays intact and B creates a copy through a local process. The recipe tells B exactly what to write without any guesswork.

### What does a new, identical object mean?

**Identity of content** describes whether the output exactly matches the source file. **The method of construction** describes where each part of the output came from.

The file created on B is a new instance in another location. The aim is to derive as much of it as possible from resources already present on B or rules it can execute locally. Creating a new file on B does not by itself demonstrate local resource reuse because conventional file transfer also creates a new copy.

If the source contains internal metadata such as EXIF, comments or embedded dates, exact regeneration must preserve it. DRT does not aim to erase provenance, sanitize metadata or create a modified version of the source object.

### If both computers have the ingredients, why send a recipe?

Consider the words **EARTH** and **HEART**. Each uses the same five letters exactly once. If someone handed you those five letters in a bag, how would you know which word they meant?

A computer faces the same problem. Given enough time, it might try many arrangements. It still needs information to identify the right one. The easier the arrangement is to describe, the shorter a recipe we may be able to find.

## What is DRT trying to accomplish?

Imagine two laboratories, one on Earth and another on Mars. Both have supplies of colored pieces of the same shapes and sizes, normally used for various purposes.

The laboratory on Earth arranges these pieces into a mosaic unlike any previously built. The laboratory on Mars has never seen this mosaic and has no copy of it. Yet every type of piece it needs is already available there, scattered among its supplies and other objects.

What if the laboratory on Earth provided only instructions specifying which pieces to select, how to arrange them, and where to place each one? The laboratory on Mars could then build its own mosaic using materials it already has. The original mosaic would remain on Earth, while a new object with an identical arrangement would take shape on Mars.

**This is the vision of DRT: to regenerate an object at another location using elements already available at that location.**

In the digital world, the mosaic can be any file. Its pieces are data elements scattered throughout local files, such as fonts, programs, and documents that may be entirely unrelated to the source object. The recipe specifies how these elements are to be selected, processed, and arranged to produce a result identical down to every byte.

The central research question is how much of an object can be constructed using local resources and construction rules, even when the receiver has never possessed the original object. If part of its arrangement cannot be determined from the available materials and rules, the recipe must still carry additional information.

This illustration does not depend on network conditions or the distance between computers. Regeneration remains the primary goal, even if finding the recipe and constructing the object take longer. If the recipe ultimately becomes smaller than the original file, that is one indicator of the approach's effectiveness, rather than its sole purpose.

### How does this relate to compression?

DRT approaches the problem from the perspective of constructing an object. Its first question is *what material does the receiving computer already possess, and how can that material be assembled into the object we want?*

Compression can shorten the additional information, lists of positions and instructions that must travel. Established compression and delta encoding methods also use shared reference data. The ideas have a mathematical connection because the recipe still carries information required to determine the target contents.

V7 can still send pieces of the source directly as *literals* when it finds no better instructions. For random data, the selected packet can even contain the entire original payload plus a header. Such a packet still enables exact recovery, but it does not demonstrate successful use of local materials.

The direction of DRT research is to explore more ways to build the contents from local elements and known rules. Its long-term goal is to find recipes that describe more of the object without transmitting those parts again.

## How is DRT evaluated?

The first question is whether the object can be recreated exactly. The next is how much its construction relies on local materials. Transmission and computing costs determine whether the approach is useful in practice.

| Aspect | Research question | Proposed measure |
|---|---|---|
| Content identity | Is the reconstructed object exact? | Compare every byte against the source. Report the number of exact recoveries out of all trials. |
| Local resource use | How much does construction actually rely on materials already available? | Record spans copied from the dictionary, use of construction rules and new data decoded from the recipe. Compare results using shared references with equivalent methods without those references. |
| Independent recovery | Can the receiver build the file using its recipe and local resources alone? | Run recovery without access to the source file. Record every additional input. |
| Reproducibility | Do the same instructions and initial conditions yield identical content? | Repeat recovery in different computing environments using the same recipe and resources. |
| Efficiency | Do the benefits justify the work involved? | Measure recipe size, dictionary and program setup costs, processing time and memory requirements. |

Exact content is a strict requirement. Independent recovery is also a property of many compression systems, so the specific benefit of local dictionaries must be measured separately. Recipe size alone does not explain how the output was constructed.

**Measurement status.** The V1–V7 reports primarily record exact recovery and packet sizes. Local tests used separate processes. Dictionary contributions have only been measured under a few controlled conditions. Tracking the origin of each reconstructed byte, measuring memory consumption and reproducing results on physically separate devices remain future research directions. This table is the proposed evaluation framework. V7 does not yet instrument all these measures.

## Same ingredients, different order

One experiment kept a **4,096-byte** target fixed. We prepared three dictionaries of equal size. Each byte value appeared the same number of times across the three dictionaries. Only the arrangement changed. In each run, A and B had identical copies of that run’s dictionary.

| Available material | Matching positions | Recovery | Recipe size |
|---|---:|---|---:|
| The entire target appeared in one continuous span | 4,096 | **Identical** | 35 bytes |
| 41 positions in that span were swapped with positions elsewhere | 4,055 | **Identical** | 169 bytes |
| The entire dictionary was shuffled | 9 | **Identical** | 4,129 bytes |

Matching positions are counted within the same target span in each dictionary. The first case was like asking a friend to turn to one page. In the second, the receiver also needed to know what to correct. In the third, no beneficial recipe was found. The selected packet was equivalent in size to the whole source payload plus a header, making it **33 bytes larger** than the original file.

All three outputs achieved exact content recovery. However, the third condition did not find a useful way to exploit dictionary similarity to reduce transmitted information. Equal building blocks and successful recovery alone cannot establish the benefit of dictionary-based regeneration. [See the recorded data](reports/control.csv).

## Current research status

**Peta Base64 V7 can create recipes and reconstruct files locally.** The original experiments simulated two computers using separate processes and directories on one Linux machine. Users still transfer the packet themselves. The program restores the entire file contents, including information stored inside the file. Filenames, permissions and filesystem timestamps are outside its scope.

### Exact recovery

All four main samples were recovered byte for byte (4 out of 4). The receiver used a recipe and an identical dictionary in a separate directory. The project has not yet tested recovery across two physically separate computers.

### Packet sizes found during the search

| Sample | Exact recovery | Original | V6 recipe | V7 recipe | Change from original |
|---|---|---:|---:|---:|---:|
| Numeric table, Stocks.csv | Yes | 67,924 | 37,519 | 8,428 | −87.59% |
| GPL-3 license text | Yes | 35,149 | 21,397 | 9,349 | −73.40% |
| Photo, china.jpg | Yes | 196,653 | 196,278 | 170,048 | −13.53% |
| OS random data | Yes | 1,048,576 | 1,048,613 | 1,048,609 | +33 bytes |

All sizes are in bytes. Both sides already had the program and a 16 MiB font dictionary. These figures document recipe costs from the [V7 experiments](reports/hasil_peta_v7.md). The savings do not directly measure the percentage of the object built from dictionary contents.

**How much did the dictionary itself contribute?** For the GPL-3 sample, the same configuration produced 9,707 bytes without text samples from the fonts and 9,349 bytes with them. The dictionary saved **358 bytes**. Some fonts contained similar licensing language. For the numeric table and JPEG, most savings came from how the program modeled patterns inside the files themselves.

### Reference case: when local materials are already related to the target

In the [Resep64 V3 experiment](reports/hasil_uji_resep64_v3.md), the old report was **66,557 bytes**. The complete version, with nine additional rows, was **67,924 bytes**. With the old report on both machines, the recipe for the complete new version took **487 bytes**, including the instructions and compressed additions.

This experiment provides a reference case where the relationship between the local material and the target is already clear. DRT's central challenge is to find ways to regenerate an object when the receiver has no previous version and the available materials come from unrelated files.

### Research boundaries and next steps

**Open questions** include how often genuinely unrelated material can help, how long the search takes and whether the savings justify that work. A next step is to instrument the output to track the contribution of dictionary spans, construction rules and information decoded from the recipe. Another is to compare recovery with and without a dictionary using equivalent models and time budgets. For a fixed dictionary and decoder, there are fewer short recipes than possible files. No method can guarantee a smaller recipe for every file. [Read the research history and limitations](docs/HISTORY.md).

---

## Start with the included examples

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

## Send your own file

**On computer A**, substitute the input filename for `data.csv`. Supply the original bytes. The mapping methods internally convert both inputs into Base64 characters to compare positions. Converting to Base64 alone increases the size.

```bash
python3 peta_base64_v7.py buat data.csv peta_base64_v7.py kirim.p64 --hanya-hemat
```

If a packet is written, transfer `kirim.p64` to computer B. If writing is skipped because of size, send the original when efficient transfer is your objective. To experiment with regeneration irrespective of savings, omit `--hanya-hemat` so the program can also write packets larger than the source. Use a fresh packet filename.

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

In `F = G(D, R)`, the receiver runs decoder `G` with shared resources `D` and recipe `R` to produce the target bytes `F`. A recipe may copy spans, repeat motifs, transform symbols or correct individual positions. Unpredictable content must also be represented.

V7 also tries direct and format-specific methods. A branch stops when the tested next layers save no bytes or the 32-layer limit is reached. The search does not guarantee a global minimum.

**Count setup costs.** In fast mode with the script as the dictionary, the three structured files totaled 299,726 bytes and produced 188,181 bytes of packets. If the receiver also needs the 119,983-byte script, the first transfer costs 308,164 bytes. The cost of that script disappears on subsequent transfers while both sides keep the same version.

## Repository map

| Path | Contents |
|---|---|
| [peta_base64_v7.py](peta_base64_v7.py) | Main program, including a decoder for P64A–G. |
| [legacy](legacy/) | Resep64 V1–V3, Kamus OS and Peta Base64 V1–V6. |
| [examples](examples/) | A real text recipe, two synthetic patterns and an interactive illustration. |
| [History](docs/HISTORY.md) | Starting assumptions, version history, negative results, limitations and future work. |
| [Resep64 V3 report](reports/hasil_uji_resep64_v3.md) · [Peta V7 report](reports/hasil_peta_v7.md) | Original reports in Indonesian. Historical commands assume the named files are in the working directory. |
| [Results](reports/) | Tables, [historical logs](reports/logs/) and [digests of the 15 original files](reports/originals.csv). |
| [Research tools](tools/) | Dictionary layout experiment and optional local archive reader. |

## Publication status

DRT is a project name and working hypothesis. Scientific novelty remains unestablished. Related work includes delta encoding, lossless compression with shared side information and conditional Kolmogorov complexity. See the [research notes](docs/HISTORY.md) and [material credits](NOTICE.md). A project source code license has yet to be selected.
