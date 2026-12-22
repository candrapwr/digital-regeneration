# Digital Regeneration Theory (DRT)

**Research prototype** · Peta Base64 V7

[Bahasa Indonesia](README.md) · **English** · [Research history](docs/HISTORY.md) · [Results](reports/history.csv)

> If the receiving computer already has the building blocks, how little information must travel to recreate the exact file?

DRT is the working name of this project. The idea comes from cell regeneration in science fiction. Here the two computers may share an identical script, an earlier document, or a set of system files. The sender searches for a description of the target. The receiver follows that recipe using local resources.

The primary requirement is **byte-for-byte reconstruction**. Transfer size is a separate measure. A recipe can reproduce the right file and still cost more to send than the original.

## Current research status

**V7 works as a local prototype.** The original experiments simulated a sender and a receiver in separate processes and directories on one Linux machine. Users transfer the packet themselves. Network transport, filenames, timestamps, permissions and other filesystem metadata are outside the scope of this prototype.

| Sample | Original | Peta V6 | Peta V7 | V7 result |
|---|---:|---:|---:|---|
| Stocks.csv | 67,924 | 37,519 | **8,428** | 87.59% smaller |
| GPL-3 text | 35,149 | 21,397 | **9,349** | 73.40% smaller |
| china.jpg | 196,653 | 196,278 | **170,048** | 13.53% smaller |
| OS random data | 1,048,576 | 1,048,613 | **1,048,609** | 33 bytes larger |

All sizes are bytes from the [original V7 report](reports/hasil_peta_v7.md). Packets include the header, instructions, parameters, corrections and literals. Both sides already had the program and the same 16 MiB font dictionary. All four outputs matched the input byte for byte in the original run.

**How much did the dictionary help?** For GPL-3 text, priming the model with text from the dictionary reduced the packet from 9,707 to 9,349 bytes with the other settings held fixed. The difference was 358 bytes. Some fonts contained similar licensing language. Numeric structure and JPEG-specific modeling accounted for the largest savings on the CSV and JPEG. There is no evidence of consistent savings on independent random data using an unrelated dictionary.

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

Open the [Base64 position illustration](examples/posisi-base64.html) locally in a browser to explore all 70 arrangements of four As and four Bs.

## Send your own file

**On computer A**, substitute the input filename for `data.csv`. Supply the original bytes. The mapping methods handle Base64 internally.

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

## Interpreting the results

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
