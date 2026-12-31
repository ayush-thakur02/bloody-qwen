# Troubleshooting

## Error messages

| Message | Cause and remedy |
|---|---|
| `no model description found; pass the first split file` | You passed the second file. Use the one ending in `-00001-of-0000N.gguf`. |
| `the tensor '...' is missing; are all split files present?` | A file is missing or was renamed. All parts must be in one folder under their original names. |
| `file N is not a readable GGUF file` | The download is incomplete. Run `scripts/download-model.sh` again. |
| `the model is '...', but only 'qwen4exp' is supported` | This is a different model. The engine runs only Qwen4-35B-A3B. |
| `'...' uses GGUF type N, which is not supported` | Choose a file with [supported types](usage.md#model-files). |
| `Illegal instruction` | The program was built for another CPU. Build it again with `scripts/build.sh`. |
| `blood: command not found` | Add `~/.blood/bin` to your `PATH`. |

## It is slow

**Only the first run is slow.** The weights are being read from disk in small pieces. Reading the first file in one go beforehand is faster
when a long prompt or conversation follows:

```bash
cat models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf > /dev/null
```

**Every run is slow and the disk is busy.** The weights do not fit in free memory, so they are read again and again. Close other
programs, or use a computer with more RAM. `free -h` should show at least 13 GB as available.

**Every run is slow and the disk is idle.**

- Build with `scripts/build.sh`, without `--portable`. A portable build cannot use VNNI.
- Check that your CPU has it: `grep -c avx512_vnni /proc/cpuinfo` prints 0 if not.
- Try fewer threads if other programs are running, for example `BLOOD_THREADS=2`.

[Performance](performance.md) lists what to expect.

## Replies are odd

- **Cut off:** raise `--limit`. With `--think`, reasoning uses up the limit too.
- **Different every time:** this is normal. Use `--temp 0` for the likeliest answer, or `--seed` to repeat one.
- **Low quality:** 2-bit weights cost accuracy. A larger file of the same model answers better but needs more memory.
- **Repetitive with `--temp 0`:** a common effect of always taking the likeliest token. Use the default temperature.
