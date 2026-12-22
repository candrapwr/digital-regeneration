# Digital Regeneration Theory (DRT)

[Bahasa Indonesia](README.md) · **English**

> “If the other computer already has the ingredients, why send the whole file? Send the recipe and let it put the pieces together.”

Imagine sending a photo to a friend in another city. Your friend has never received that photo. But their laptop already holds thousands of files. Some of them may be identical to files on yours, from the fonts that came with the operating system to the programs you both use every day.

**Could pieces of your photo already be scattered across files on your friend’s laptop, even in files that have nothing to do with photography?**

That question inspired *Digital Regeneration Theory*. This project explores what a receiver can build locally, what the sender still has to provide, and when a recipe is short enough to be worth sending.

[An everyday example](#two-people-two-cookbooks-one-message) · [How it works](#what-travels-between-the-computers) · [Research status](#current-research-status) · [Getting started](#start-with-the-included-examples)

## Where the idea came from

The inspiration came from scenes of cell regeneration in science fiction. Imagine a machine in a distant place that can rebuild an object using materials from its surroundings. The machine needs to know which materials to pick, how much of each to use, and exactly where each piece belongs.

Now imagine that object is a file. If you could dictate instructions to a computer somewhere else, **how little could you say and still get an exact copy?**

There is one important condition. Two photos can look identical on screen while the date stored inside one of them has changed. Even that small difference would count as a failed reconstruction here.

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

Computer B already has its dictionary when the recipe arrives. It needs no access to the original file on computer A. The original stays intact and B creates a new copy. The recipe tells B exactly what to write without any guesswork.

### If both computers have the ingredients, why send a recipe?

Consider the words **EARTH** and **HEART**. Each uses the same five letters exactly once. If someone handed you those five letters in a bag, how would you know which word they meant?

A computer faces the same problem. Given enough time, it might try many arrangements. It still needs information to identify the right one. The easier the arrangement is to describe, the shorter a recipe we may be able to find.

## What is DRT trying to accomplish?

Imagine a branch office with a slow internet connection. It received a spreadsheet yesterday. Today, nine rows have been added. If the previous report is still available, the branch can copy the unchanged part from its own computer and add today’s changes.

In the [Resep64 V3 experiment](reports/hasil_uji_resep64_v3.md), the old report was **66,557 bytes**. The new one was **67,924 bytes**. With the old report on both machines, the recipe for the complete new version took **487 bytes**, including the instructions and compressed additions.

The connection between those two files is clear. **The more ambitious question is what happens if the branch has no copy of yesterday’s report.** Could an unrelated resource already there, such as the fonts installed with the operating system, still help? How much would it save once we count the cost of every instruction?

### How does this relate to compression?

DRT starts by asking what the receiver already has. Compression can shorten the information that must still travel, including the instructions themselves. The two ideas overlap. Several established compression methods also use shared dictionaries.

Each result therefore answers two separate questions.

- **Did the receiver reconstruct the file?** Every byte of the output must match the source.
- **Did it cost less to send?** Count the whole recipe, including new data, corrections and any cost of supplying a dictionary the receiver did not already have.

## Same ingredients, different order

One experiment kept a **4,096-byte** target fixed. We prepared three dictionaries of equal size. Each byte value appeared the same number of times across the three dictionaries. Only the arrangement changed. In each run, A and B had identical copies of that run’s dictionary.

| Available material | Recipe size | Recovered file |
|---|---:|---|
| The entire target appeared in one continuous span | **35 bytes** | Identical |
| 41 positions in that span were swapped with positions elsewhere | **169 bytes** | Identical |
| The entire dictionary was shuffled | **4,129 bytes** | Identical |

The first case was like asking a friend to turn to one page. In the second, the receiver also needed to know what to correct. In the third, the packet was **33 bytes larger** than the original file.

All three recipes reconstructed the file. Only two saved bandwidth. [See the recorded data](reports/control.csv).

## Current research status

**Peta Base64 V7 can create recipes and reconstruct files locally.** The original experiments simulated two computers using separate processes and directories on one Linux machine. Users still transfer the packet themselves. The program restores the entire file contents, including information stored inside the file. Filenames, permissions and filesystem timestamps are outside its scope.

| Sample | Original | V6 recipe | V7 recipe | V7 result |
|---|---:|---:|---:|---|
| Numeric table, Stocks.csv | 67,924 | 37,519 | **8,428** | 87.59% smaller |
| GPL-3 license text | 35,149 | 21,397 | **9,349** | 73.40% smaller |
| Photo, china.jpg | 196,653 | 196,278 | **170,048** | 13.53% smaller |
| OS random data | 1,048,576 | 1,048,613 | **1,048,609** | 33 bytes larger |

All sizes are in bytes. The [original V7 report](reports/hasil_peta_v7.md) records byte-for-byte recovery for all four inputs. Both sides already had the program and a 16 MiB font dictionary.

**How much did the dictionary itself contribute?** For the GPL-3 sample, the same configuration produced 9,707 bytes without text samples from the fonts and 9,349 bytes with them. The dictionary saved **358 bytes**. Some fonts contained similar licensing language. For the numeric table and JPEG, most savings came from how the program modeled patterns inside the files themselves.

**Open questions** include how often genuinely unrelated material can help, how long the search takes and whether the savings justify that work. For a fixed dictionary and decoder, there are fewer short recipes than possible files. No method can guarantee a smaller recipe for every file. [Read the research history and limitations](docs/HISTORY.md).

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

If a packet is written, transfer `kirim.p64` to computer B. If the program skips writing because of size, send the original instead. Use a fresh packet filename.

**On computer B**, use an identical copy of the script.

```bash
python3 peta_base64_v7.py pulihkan kirim.p64 peta_base64_v7.py hasil.csv
```

Other files can serve as dictionaries. If both computers have the same `lama.csv`, supply it as the dictionary argument in both commands. The same OS version alone does not guarantee identical files.

| Sender option | Effect |
|---|---|
| `--peta` | Restrict the search to dictionary-based methods. |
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
