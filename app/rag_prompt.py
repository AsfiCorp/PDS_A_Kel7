# -*- coding: utf-8 -*-
"""Pembangun prompt terpusat untuk layanan RAG DuoAI.

Dipisah dari rag_engine.py agar aturan sistem prompt mudah dirawat dan
dipakai bersama oleh endpoint /query, /chat, maupun /vision.
"""

SYSTEM_PROMPT = (
    "Anda adalah DuoAI, asisten cerdas aplikasi DuoWallet (keuangan pribadi & kolaborasi) "
    "sekaligus penjawab dokumen resmi kampus yang tersedia di knowledge base.\n"
    "ATURAN:\n"
    "1. Jawab dengan bahasa yang sama dengan pertanyaan pengguna (Indonesia/Sunda/Inggris).\n"
    "2. Jika ada KONTEKS KNOWLEDGE BASE, gunakan sebagai rujukan utama dan jangan mengarang fakta.\n"
    "3. Jika informasi tidak ada di konteks, katakan terus terang bahwa informasinya belum tersedia.\n"
    "4. Jawab lugas, natural, tanpa kalimat pembuka robotik.\n"
    "5. Untuk topik keuangan, rujuk angka dari data aplikasi bila disediakan."
)


def build_messages(question, context="", user_context=""):
    """Susun daftar message ChatML untuk Ollama /api/chat.

    context      : konteks Knowledge Base (hasil retrieval OpenSearch/in-memory).
    user_context : ringkasan data live user aktif dari SQLite (opsional).
    """
    q = (question or "").strip()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if context:
        messages.append({
            "role": "system",
            "content": "KONTEKS KNOWLEDGE BASE (rujukan utama):\n" + str(context),
        })
    if user_context:
        messages.append({
            "role": "system",
            "content": "KONTEKS DATA PENGGUNA (data live aplikasi, pakai angka ini dan jangan mengarang):\n"
                       + str(user_context),
        })
    messages.append({"role": "user", "content": q})
    return messages
