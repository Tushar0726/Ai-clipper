#!/usr/bin/env bash
# Installs the animated-history studio: Kokoro TTS, Whisper, HyperFrames.
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q kokoro-onnx soundfile openai-whisper
mkdir -p models
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f models/kokoro-v1.0.onnx ] || curl -sSL -o models/kokoro-v1.0.onnx "$base/kokoro-v1.0.onnx"
[ -f models/voices-v1.0.bin ] || curl -sSL -o models/voices-v1.0.bin "$base/voices-v1.0.bin"
npm install
echo "Studio ready."
