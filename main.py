#!/usr/bin/env python3
"""Salin gambar koran ke folder keluaran make.fun.

Program kecil ini hanya punya satu tugas: mengambil berkas
``entry.png`` yang duduk di samping skrip ini, lalu menaruh
salinannya di direktori yang diminta lewat variabel lingkungan
``MAKEFUN_OUTPUT_DIR``. Kalau variabel itu tidak disetel,
dipakai ``/output`` sebagai lokasi bawaan.
"""

import os
import shutil
import sys


NAMA_GAMBAR = "entry.png"
LOKASI_BAWAAN = "/output"


def cari_folder_tujuan():
    """Ambil folder tujuan dari lingkungan, atau pakai bawaan."""
    tujuan = os.environ.get("MAKEFUN_OUTPUT_DIR") or LOKASI_BAWAAN
    return os.path.expanduser(tujuan)


def cari_gambar_sumber():
    """Letak entry.png: selalu di sebelah berkas skrip ini."""
    folder_skrip = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(folder_skrip, NAMA_GAMBAR)


def jalankan():
    sumber = cari_gambar_sumber()
    folder_tujuan = cari_folder_tujuan()
    tujuan = os.path.join(folder_tujuan, NAMA_GAMBAR)

    if not os.path.isfile(sumber):
        print(f"Gambar sumber tidak ditemukan: {sumber}", file=sys.stderr)
        return 1

    os.makedirs(folder_tujuan, exist_ok=True)
    shutil.copyfile(sumber, tujuan)

    if os.path.getsize(tujuan) != os.path.getsize(sumber):
        print(f"Salinan tidak lengkap: {tujuan}", file=sys.stderr)
        return 1

    print(f"Disalin: {sumber} -> {tujuan}")
    return 0


if __name__ == "__main__":
    sys.exit(jalankan())
