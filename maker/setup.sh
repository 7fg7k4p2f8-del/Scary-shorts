#!/bin/sh
# Tools and voice model (Kokoro, Apache 2.0). Fonts Anton, Fira Sans and Crimson Text must be installed.
pip install --break-system-packages -q cairocffi kokoro-onnx numpy scipy opencv-python-headless pillow
mkdir -p /tmp/kk && cd /tmp/kk
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s $f ] || curl -fsSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
ls -la /tmp/kk; fc-match Anton
# Natural narrator (asked by the user on 1 January 2027): Pocket TTS plus speech recognition to check every sentence; see maker3d/voice.py
pip install --break-system-packages -q sherpa-onnx soundfile
mkdir -p /tmp/tts && cd /tmp/tts
G=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -s sherpa-onnx-pocket-tts-2026-01-26/lm_main.onnx ] || { curl -fsSLO $G/tts-models/sherpa-onnx-pocket-tts-2026-01-26.tar.bz2 && mkdir -p sherpa-onnx-pocket-tts-2026-01-26 && tar xjf sherpa-onnx-pocket-tts-2026-01-26.tar.bz2 -C sherpa-onnx-pocket-tts-2026-01-26 --strip-components=1; }
[ -s sherpa-onnx-whisper-base.en/base.en-tokens.txt ] || { curl -fsSLO $G/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 && tar xjf sherpa-onnx-whisper-base.en.tar.bz2; }
ls /tmp/tts
