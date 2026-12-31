#!/bin/sh
# Downloads the 2-bit Qwen4-35B-A3B files (24 GB) into models/. Run it again to resume.
set -eu
cd "$(dirname "$0")/.."
base=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/UD-IQ2_XXS
mkdir -p models
for part in 00001 00002; do
    file=Qwen4-35B-A3B-UD-IQ2_XXS-$part-of-00002.gguf
    if [ -e "models/$file" ]; then echo "models/$file exists"; continue; fi
    curl -fL -C - -o "models/$file.part" "$base/$file"
    mv "models/$file.part" "models/$file"
done
echo "Ready: models/Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf"
