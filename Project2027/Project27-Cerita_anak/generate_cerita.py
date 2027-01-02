#!/usr/bin/env python3
"""Generator prompt cerita anak. Ketik: generate | status | keluar"""
import json
import random
import sys
from datetime import datetime
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
BANK = FOLDER / "bank-ide-cerita.json"
RIWAYAT = FOLDER / "riwayat.json"
FOLDER_PROMPT = FOLDER / "prompt"

TEMPLATE = """Tulis dongeng pengantar tidur berbahasa Indonesia untuk anak 4–7 tahun, 350–500 kata.

BAHAN CERITA
- Nilai: {nilai}
- Tokoh: {tokoh}
- Latar: {latar}
- Masalah: {masalah}
- Keinginan tokoh: {keinginan}
- Kelemahan kecil: {kelemahan}
- Bekal unik: {bekal}
- Bunyi berulang: "{bunyi}"
- Misi besok: {misi}

ALUR
1. Keseharian dan keinginan tokoh
2. Masalah muncul
3. Perasaan diakui
4. Pilihan: diam/menyalahkan atau bertindak
5. Percobaan pertama, belum berhasil
6. Percobaan kedua, dengan cara baru atau minta tolong
7. Hasil nyata walau tidak sempurna
8. Penutup tenang, lalu satu misi kecil untuk besok

RULES
- Satu cerita, satu nilai, satu masalah.
- Nilai terlihat dari perbuatan, bukan ceramah.
- Tokoh menyelesaikan masalahnya sendiri, bukan lewat keajaiban.
- Orang dewasa boleh membantu tanpa mengambil alih, kecuali ada bahaya atau anak disakiti.
- Minta tolong dan melapor saat disakiti adalah tindakan jagoan.
- Tanpa ejekan, ancaman, atau mempermalukan.
- Jangan meniru dongeng yang sudah terkenal.
- Gunakan kalimat pendek dan akhiri dengan suasana tenang.
- Jika tokoh dan latar tampak tidak cocok, beri alasan sederhana yang masuk akal.
"""


def baca_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"Gagal membaca {path.name}: {e}")


def baca_riwayat():
    # Riwayat rusak = berhenti, supaya tidak tertimpa dan kombinasi terulang
    return baca_json(RIWAYAT) if RIWAYAT.exists() else []


def simpan_riwayat(riwayat):
    sementara = RIWAYAT.with_suffix(".tmp")
    sementara.write_text(json.dumps(riwayat, ensure_ascii=False, indent=2), encoding="utf-8")
    sementara.replace(RIWAYAT)


def sisa_pasangan(bank, riwayat):
    """Semua pasangan tokoh + masalah yang belum pernah dipakai."""
    terpakai = {(r["tokoh"], r["masalah"]) for r in riwayat}
    tokoh = [t for grup in bank["tokoh"].values() for t in grup]
    return [
        (t, nilai, m)
        for t in tokoh
        for nilai, daftar in bank["masalah_per_nilai"].items()
        for m in daftar
        if (t, m) not in terpakai
    ]


def generate(bank):
    riwayat = baca_riwayat()
    sisa = sisa_pasangan(bank, riwayat)
    if not sisa:
        print("Semua kombinasi sudah terpakai. Tambahkan isi bank ide.")
        return

    # Utamakan tokoh dan masalah yang paling jarang muncul
    def skor(p):
        return (sum(r["tokoh"] == p[0] for r in riwayat)
                + sum(r["masalah"] == p[2] for r in riwayat))

    terkecil = min(map(skor, sisa))
    tokoh, nilai, masalah = random.choice([p for p in sisa if skor(p) == terkecil])

    data = {
        "nomor": len(riwayat) + 1,
        "waktu": datetime.now().isoformat(timespec="seconds"),
        "nilai": nilai,
        "tokoh": tokoh,
        "masalah": masalah,
        "latar": random.choice([x for g in bank["latar"].values() for x in g]),
        "keinginan": random.choice(bank["keinginan"]),
        "kelemahan": random.choice(bank["kelemahan_kecil"]),
        "bekal": random.choice(bank["bekal_unik"]),
        "bunyi": random.choice(bank["bunyi_berulang"]),
        "misi": random.choice(bank["misi_besok"][nilai]),
    }
    prompt = TEMPLATE.format(**data)

    FOLDER_PROMPT.mkdir(exist_ok=True)
    file_prompt = FOLDER_PROMPT / f"cerita-{data['nomor']:04d}.txt"
    file_prompt.write_text(prompt, encoding="utf-8")
    simpan_riwayat(riwayat + [data])

    print("\n" + "=" * 60)
    print(prompt)
    print("=" * 60)
    print(f"Tersimpan: prompt/{file_prompt.name}\n")


def main():
    bank = baca_json(BANK)
    print("Perintah: generate | status | keluar")
    while True:
        try:
            perintah = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if perintah == "generate":
            generate(bank)
        elif perintah == "status":
            riwayat = baca_riwayat()
            print(f"Sudah dibuat: {len(riwayat)} | Sisa: {len(sisa_pasangan(bank, riwayat))}")
        elif perintah == "keluar":
            break
        elif perintah:
            print("Perintah tidak dikenal.")


if __name__ == "__main__":
    main()
