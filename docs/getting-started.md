# Getting started

This page takes you from nothing to a first answer.

## What you need

- **Linux on an x86-64 CPU** with AVX2. A CPU with AVX-512 VNNI (Intel since 2019, AMD since Zen 4) is several times faster. Nothing else has been tested.
- **16 GB of RAM.** The weights used for every token take about 12.4 GB.
- **24 GB of disk space**, on an SSD if possible.
- **Blood 0.0.28**, the language this is written in.

## 1. Install Blood

```bash
curl -fsSL https://blood-lang.org/install.sh | sh
```

If your shell cannot find `blood` afterwards, add `~/.blood/bin` to your `PATH`. Check with:

```bash
blood --version
```

## 2. Build

From the repository's folder:

```bash
scripts/build.sh
```

This creates the program `bloody-qwen`, tuned for the CPU you build it on. To copy it to other computers, build with
`scripts/build.sh --portable`; that version works on any CPU with AVX2 but is slower.

## 3. Download the model

```bash
scripts/download-model.sh
```

It fetches two files, 24 GB together, into `models/`. If the download stops, run the script again and it continues.

Other sizes of the same model work too; see [supported files](usage.md#model-files).

## 4. Ask something

```bash
./bloody-qwen chat --model models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf -p "What is the capital of France?"
```

Always pass the **first** file. The second one is found by its name.

The first run after starting the computer is slow because the weights come from disk. Later runs find them in memory.

## Next

- [Usage](usage.md) covers conversations, sampling and reasoning.
- [Troubleshooting](troubleshooting.md) explains error messages and slow runs.
- [How it works](how-it-works.md) is the place to start reading the code.
