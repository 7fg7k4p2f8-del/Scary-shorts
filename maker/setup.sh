#!/bin/sh
# Tools and voice model (Kokoro, Apache 2.0). Fonts Anton, Fira Sans and Crimson Text must be installed.
pip install --break-system-packages -q cairocffi kokoro-onnx numpy scipy opencv-python-headless pillow
mkdir -p /tmp/kk && cd /tmp/kk
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s $f ] || curl -fsSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
ls -la /tmp/kk; fc-match Anton
