#!/usr/bin/env bash
# Prepare a fresh workspace to make Brainquake Shorts.
set -e
pip install --break-system-packages -q kokoro-onnx soundfile numpy pillow
mkdir -p /home/claude/models
cd /home/claude/models
[ -s kokoro.onnx ] || curl -sSL -o kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s voices.bin ] || curl -sSL -o voices.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
which ffmpeg >/dev/null || (apt-get install -y -q ffmpeg >/dev/null)
ls -la /home/claude/models
echo "Brainquake engine ready"
