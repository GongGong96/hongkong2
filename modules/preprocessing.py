"""
preprocessing.py
Menghitung frekuensi tiap angka/digit dari data historis.
Analisis dilakukan pada level digit: angka 0-9 per posisi (ribuan, ratusan, puluhan, satuan)
"""

from database import get_data_historis
from config import DECAY_FACTOR
import numpy as np

from flask import g


def get_data_by_category(kategori: str):
    """Ambil semua data historis untuk satu kategori, diurutkan dari terlama ke terbaru."""
    try:
        tanggal_filter = getattr(g, 'tanggal_filter', None)
    except Exception:
        tanggal_filter = None

    rows = get_data_historis(
        kategori=kategori,
        tanggal_filter=tanggal_filter,
        order_asc=True
    )
    return [(r["tanggal"], r["nilai"]) for r in rows]


def hitung_frekuensi_digit(kategori: str):
    """
    Hitung frekuensi kemunculan tiap digit (0-9) di setiap posisi:
    posisi 0 = ribuan, 1 = ratusan, 2 = puluhan, 3 = satuan

    Returns:
        dict: { 'ribuan': {0:n, 1:n, ...}, 'ratusan': {...}, ... }
    """
    data = get_data_by_category(kategori)
    posisi_nama = ["ribuan", "ratusan", "puluhan", "satuan"]
    result = {p: {str(d): 0 for d in range(10)} for p in posisi_nama}

    for _, nilai in data:
        if len(nilai) == 4:
            for i, pos in enumerate(posisi_nama):
                digit = nilai[i]
                result[pos][digit] = result[pos].get(digit, 0) + 1

    return result


def hitung_frekuensi_weighted(kategori: str):
    """
    Weighted frequency: data lebih baru diberi bobot lebih besar.
    Bobot = DECAY_FACTOR^(N-1-i), di mana i = indeks dari terlama.
    """
    data = get_data_by_category(kategori)
    posisi_nama = ["ribuan", "ratusan", "puluhan", "satuan"]
    result = {p: {str(d): 0.0 for d in range(10)} for p in posisi_nama}
    N = len(data)

    for i, (_, nilai) in enumerate(data):
        bobot = DECAY_FACTOR ** (N - 1 - i)
        if len(nilai) == 4:
            for j, pos in enumerate(posisi_nama):
                digit = nilai[j]
                result[pos][digit] = result[pos].get(digit, 0.0) + bobot

    return result


def hitung_frekuensi_nomor_penuh(kategori: str):
    """Hitung frekuensi tiap nomor 4D secara penuh (bukan per digit)."""
    data = get_data_by_category(kategori)
    freq = {}
    for _, nilai in data:
        freq[nilai] = freq.get(nilai, 0) + 1
    return freq


def hitung_frekuensi_weighted_nomor(kategori: str):
    """Weighted frequency untuk nomor penuh 4D."""
    data = get_data_by_category(kategori)
    N = len(data)
    freq = {}
    for i, (_, nilai) in enumerate(data):
        bobot = DECAY_FACTOR ** (N - 1 - i)
        freq[nilai] = freq.get(nilai, 0.0) + bobot
    return freq


def get_ringkasan(kategori: str):
    """Ringkasan statistik sederhana untuk dashboard."""
    data = get_data_by_category(kategori)
    if not data:
        return {}
    nilai_list = [int(v) for _, v in data]
    return {
        "total_data": len(data),
        "rata_rata": round(np.mean(nilai_list), 2),
        "std_dev": round(np.std(nilai_list), 2),
        "min": min(nilai_list),
        "max": max(nilai_list),
        "tanggal_awal": data[0][0],
        "tanggal_akhir": data[-1][0],
    }


def hitung_ganjil_genap(kategori: str):
    """
    Analisis ganjil/genap dari data historis.

    Returns dict berisi:
    - per_posisi: { 'ribuan': {'ganjil': n, 'genap': n, 'pct_ganjil': %, 'pct_genap': %}, ... }
    - keseluruhan: ganjil/genap dari nilai 4D penuh (pakai digit satuan sebagai penentu)
    - tren_10: ganjil/genap dari 10 data terbaru (tren terkini)
    - detail_terakhir: list 10 data terbaru beserta label ganjil/genapnya
    """
    data = get_data_by_category(kategori)
    posisi_nama = ["ribuan", "ratusan", "puluhan", "satuan"]

    per_posisi = {
        p: {"ganjil": 0, "genap": 0} for p in posisi_nama
    }

    keseluruhan = {"ganjil": 0, "genap": 0}
    tren_10 = {"ganjil": 0, "genap": 0}
    detail_terakhir = []

    for idx, (tgl, nilai) in enumerate(data):
        if len(nilai) != 4:
            continue

        # Per posisi
        for i, pos in enumerate(posisi_nama):
            d = int(nilai[i])
            if d % 2 == 1:
                per_posisi[pos]["ganjil"] += 1
            else:
                per_posisi[pos]["genap"] += 1

        # Keseluruhan: berdasarkan digit satuan (penentu ganjil/genap nomor)
        satuan = int(nilai[3])
        label = "ganjil" if satuan % 2 == 1 else "genap"
        keseluruhan[label] += 1

        # Tren 10 terbaru
        is_recent = idx >= len(data) - 10
        if is_recent:
            tren_10[label] += 1
            detail_terakhir.append({
                "tanggal": tgl,
                "nilai": nilai,
                "label": label,
            })

    # Hitung persentase per posisi
    for pos in posisi_nama:
        total = per_posisi[pos]["ganjil"] + per_posisi[pos]["genap"]
        if total > 0:
            per_posisi[pos]["pct_ganjil"] = round(per_posisi[pos]["ganjil"] / total * 100, 1)
            per_posisi[pos]["pct_genap"]  = round(per_posisi[pos]["genap"]  / total * 100, 1)
            per_posisi[pos]["dominan"]    = "ganjil" if per_posisi[pos]["ganjil"] >= per_posisi[pos]["genap"] else "genap"
        else:
            per_posisi[pos]["pct_ganjil"] = 0
            per_posisi[pos]["pct_genap"]  = 0
            per_posisi[pos]["dominan"]    = "-"

    # Persentase keseluruhan
    total_all = keseluruhan["ganjil"] + keseluruhan["genap"]
    keseluruhan["pct_ganjil"] = round(keseluruhan["ganjil"] / total_all * 100, 1) if total_all else 0
    keseluruhan["pct_genap"]  = round(keseluruhan["genap"]  / total_all * 100, 1) if total_all else 0
    keseluruhan["dominan"]    = "ganjil" if keseluruhan["ganjil"] >= keseluruhan["genap"] else "genap"

    # Persentase tren 10 terbaru
    total_tren = tren_10["ganjil"] + tren_10["genap"]
    tren_10["pct_ganjil"] = round(tren_10["ganjil"] / total_tren * 100, 1) if total_tren else 0
    tren_10["pct_genap"]  = round(tren_10["genap"]  / total_tren * 100, 1) if total_tren else 0
    tren_10["dominan"]    = "ganjil" if tren_10["ganjil"] >= tren_10["genap"] else "genap"

    return {
        "per_posisi": per_posisi,
        "keseluruhan": keseluruhan,
        "tren_10": tren_10,
        "detail_terakhir": list(reversed(detail_terakhir)),  # terbaru di atas
    }


def hitung_transisi_digit(kategori: str):
    """
    Menghitung probabilitas transisi Markov (pola ikutan) per posisi.
    Jika hari ini digit X, berapa sering besoknya digit Y?
    Returns: { posisi: { digit_sekarang: { digit_berikutnya: frekuensi } } }
    """
    data = get_data_by_category(kategori)
    posisi_nama = ["ribuan", "ratusan", "puluhan", "satuan"]
    
    # Inisialisasi matriks
    transisi = {p: {str(d1): {str(d2): 0.0 for d2 in range(10)} for d1 in range(10)} for p in posisi_nama}
    
    if len(data) < 2:
        return transisi

    # Hitung frekuensi transisi dengan decay factor (yang terbaru lebih berbobot)
    N = len(data)
    for i in range(N - 1):
        _, nilai_sekarang = data[i]
        _, nilai_besok = data[i + 1]
        
        if len(nilai_sekarang) == 4 and len(nilai_besok) == 4:
            bobot = DECAY_FACTOR ** (N - 2 - i) # Bobot lebih besar untuk data yang lebih baru
            for j, pos in enumerate(posisi_nama):
                d_sekarang = nilai_sekarang[j]
                d_besok = nilai_besok[j]
                transisi[pos][d_sekarang][d_besok] += bobot

    return transisi


def hitung_gap_digit(kategori: str):
    """
    Menghitung "Gap" atau jumlah hari sejak suatu digit terakhir muncul per posisi.
    Returns: { posisi: { digit: gap_days } }
    Semakin besar gap, semakin lama digit tersebut tertidur (overdue).
    """
    data = get_data_by_category(kategori)
    posisi_nama = ["ribuan", "ratusan", "puluhan", "satuan"]
    
    # Inisialisasi gap dengan nilai default (jumlah total data)
    gap = {p: {str(d): len(data) for d in range(10)} for p in posisi_nama}
    
    if not data:
        return gap
        
    N = len(data)
    # Loop mundur dari data terbaru ke terlama
    for i in range(N - 1, -1, -1):
        _, nilai = data[i]
        if len(nilai) == 4:
            hari_berlalu = (N - 1) - i
            for j, pos in enumerate(posisi_nama):
                digit = nilai[j]
                # Jika gap masih default (belum ketemu), update dengan hari berlalu
                if gap[pos][digit] == N:
                    gap[pos][digit] = hari_berlalu
                    
    return gap


# ─── FITUR BARU: Hot/Cold Numbers ──────────────────────
def hitung_hot_cold(kategori: str, window: int = 7):
    """
    Analisis Hot/Cold digit berdasarkan window terakhir.
    Hot = digit yang muncul >= rata-rata dalam window terakhir.
    Cold = digit yang muncul 0 kali atau < rata-rata dalam window.

    Returns:
        dict: {
            'per_posisi': { 'ribuan': {'hot': [...], 'cold': [...]}, ... },
            'window': int,
            'detail': { 'ribuan': { '0': freq, '1': freq, ... }, ... }
        }
    """
    data = get_data_by_category(kategori)
    posisi_nama = ["ribuan", "ratusan", "puluhan", "satuan"]

    # Ambil data terakhir sejumlah window
    recent = data[-window:] if len(data) >= window else data

    freq = {p: {str(d): 0 for d in range(10)} for p in posisi_nama}
    for _, nilai in recent:
        if len(nilai) == 4:
            for i, pos in enumerate(posisi_nama):
                freq[pos][nilai[i]] += 1

    per_posisi = {}
    for pos in posisi_nama:
        values = list(freq[pos].values())
        avg = sum(values) / 10 if values else 0
        hot = sorted([d for d, f in freq[pos].items() if f > avg],
                     key=lambda d: freq[pos][d], reverse=True)
        cold = sorted([d for d, f in freq[pos].items() if f == 0],
                      key=lambda d: d)
        warm = sorted([d for d, f in freq[pos].items() if 0 < f <= avg],
                      key=lambda d: freq[pos][d])
        per_posisi[pos] = {'hot': hot, 'cold': cold, 'warm': warm}

    return {
        'per_posisi': per_posisi,
        'window': len(recent),
        'detail': freq,
    }


def sliding_window_analysis(kategori: str, windows=None):
    """
    Analisis sliding window untuk beberapa ukuran window.
    Membandingkan frekuensi digit antara window pendek (tren) vs panjang (baseline).

    Returns:
        list of { 'window': n, 'freq': { 'ribuan': {...}, ... } }
    """
    if windows is None:
        windows = [7, 14, 30]

    data = get_data_by_category(kategori)
    posisi_nama = ["ribuan", "ratusan", "puluhan", "satuan"]
    results = []

    for w in windows:
        recent = data[-w:] if len(data) >= w else data
        freq = {p: {str(d): 0 for d in range(10)} for p in posisi_nama}
        for _, nilai in recent:
            if len(nilai) == 4:
                for i, pos in enumerate(posisi_nama):
                    freq[pos][nilai[i]] += 1
        results.append({'window': w, 'actual_size': len(recent), 'freq': freq})

    return results
