import csv
import urllib.request
import json
from datetime import date
from database import (
    delete_all_data_historis, upsert_data_historis,
    upsert_hasil_analisis
)
from config import GSHEETS_URL, CATEGORIES
from modules.chi_square import uji_chi_square_digit, simpan_hasil_uji
from modules.probability import generate_ranking


def _simpan_ranking_local(kategori: str):
    """Helper: generate & simpan ranking ke hasil_analisis."""
    ranking = generate_ranking(kategori, metode="weighted", top_n=20)
    if not ranking:
        return
    top_nomor, top_skor = ranking[0]
    ranking_json = json.dumps(ranking)
    today = date.today().isoformat()

    upsert_hasil_analisis(today, kategori, top_nomor, top_skor, ranking_json, "weighted")


def sync_from_google_sheets():
    """
    Download CSV from Google Sheets, clear existing local data,
    insert new data with zero padding, and refresh predictions.
    """
    # 1. Download CSV
    req = urllib.request.Request(GSHEETS_URL)
    with urllib.request.urlopen(req) as response:
        lines = [l.decode('utf-8') for l in response.readlines()]
    
    # 2. Parse CSV
    reader = csv.DictReader(lines)
    
    # Kosongkan tabel agar benar-benar mirroring dengan Google Sheets
    delete_all_data_historis()
    
    inserted_count = 0
    updated_categories = set()
    
    for row in reader:
        # Menangani kemungkinan perbedaan huruf besar/kecil di nama kolom CSV
        row_keys = {k.strip().lower(): v for k, v in row.items() if k}
        
        tanggal = row_keys.get('tanggal', '').strip()
        hari = row_keys.get('hari', '').strip()
        
        if not tanggal:
            continue
            
        for kat in CATEGORIES:
            nilai = row_keys.get(kat.lower(), '').strip()
            if not nilai:
                continue
            
            # Jika angka, pastikan ada 4 digit (Google Sheets memotong nol di depan)
            if nilai.isdigit():
                nilai = nilai.zfill(4)
            
            if len(nilai) == 4 and nilai.isdigit():
                upsert_data_historis(tanggal, hari, kat, nilai)
                inserted_count += 1
                updated_categories.add(kat)
                
    # 3. Jalankan ulang analisis untuk kategori yang ada datanya
    for kat in updated_categories:
        try:
            hasil_uji = uji_chi_square_digit(kat)
            simpan_hasil_uji(kat, hasil_uji)
            _simpan_ranking_local(kat)
        except Exception as e:
            print(f"Error re-analyzing {kat}: {e}")
            
    return inserted_count
