# Contributing

## Setup

Install Blood 0.0.28 as described in [Getting started](docs/getting-started.md). You need the model only to compare whole answers.

If Blood is new to you, `blood guide` explains the language and `blood map --sig 'std.<name>*'` finds library functions.

## Making a change

1. Read [How it works](docs/how-it-works.md) to find the right file.
2. Edit, then check and test:

   ```bash
   blood check
   ```

   ```bash
   blood test
   ```

3. If the change can affect the model's output, [compare with llama.cpp](docs/testing.md#comparing-with-llamacpp).
4. If it is meant to be faster, [measure it against the old build](docs/performance.md#measuring-a-change).
5. Record decisions and surprises in `memory/`, the project's notes.

## Conventions

- One folder is one namespace. A file covers one topic and starts with a `///` comment that says which.
- Every function that is not obvious from its name has a `///` comment. Comments give reasons; the code shows the steps.
- Tests stand in the file they check, or in `<name>_tests.blood` beside it.
- Use the constants in `src/quant/types.blood` rather than type numbers.
- Generated files (`src/quant/grids.blood`, `testdata/`) are changed through `scripts/generate/` and `scripts/verify/record.py`.

## Where things go

| To add | Look at |
|---|---|
| A command | `src/main.blood` for options, `src/cli/` for the code |
| A weight type | [Adding a weight type](docs/quantization.md#adding-a-weight-type) |
| A sampling method | `src/chat/sampler.blood` |
| A verification case | `scripts/verify/record.py` |
