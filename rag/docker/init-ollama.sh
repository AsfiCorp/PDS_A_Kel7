#!/bin/sh
# Init container Ollama: serve + siapkan model LLM & embedding (sekali, lalu di-cache di volume)
ollama serve &
sleep 3

echo "[init] Memastikan model embedding nomic-embed-text tersedia..."
ollama pull nomic-embed-text

echo "[init] Membangun model duoai-copilot dari Modelfile..."
ollama create duoai-copilot -f /Modelfile.duoai || echo "[init] duoai-copilot sudah ada / gagal create, lanjut"

# Module 17: model vision untuk upload gambar.
# Pull otomatis default dimatikan agar startup tidak menghabiskan disk host.
# Pasang manual setelah memastikan storage cukup: `ollama pull ...`.
if [ "${VISION_PULL:-1}" != "0" ] && [ -n "${VISION_MODEL:-}" ]; then
  if ollama list 2>/dev/null | grep -q "${VISION_MODEL%%:*}"; then
    echo "[init] Model vision ${VISION_MODEL} sudah tersedia."
  else
    echo "[init] Mengunduh model vision ${VISION_MODEL} di background (bisa beberapa menit)..."
    ( ollama pull "${VISION_MODEL}" && echo "[init] Model vision ${VISION_MODEL} siap." \
      || echo "[init] Gagal pull ${VISION_MODEL}; fitur upload gambar nonaktif sampai model tersedia." ) &
  fi
fi

echo "[init] Selesai. Ollama berjalan di port 11434."
wait
