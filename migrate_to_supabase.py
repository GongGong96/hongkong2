"""
migrate_to_supabase.py
Script migrasi data dari SQLite seed ke Supabase.
Jalankan sekali: python migrate_to_supabase.py
"""

from supabase_client import get_supabase

# ─── SEED DATA (11 Jul – 19 Agt 2026) ───
SEED_DATA = [
    ("2026-07-11", "Sabtu",   "5490", "6452", "9408"),
    ("2026-07-12", "Minggu",  "6416", "2329", "4205"),
    ("2026-07-13", "Senin",   "9392", "4948", "5694"),
    ("2026-07-14", "Selasa",  "9206", None,   "3402"),
    ("2026-07-15", "Rabu",    "0655", "4087", "2380"),
    ("2026-07-16", "Kamis",   "9064", "5447", "4782"),
    ("2026-07-17", "Jumat",   "8809", None,   "2394"),
    ("2026-07-18", "Sabtu",   "0882", "9418", "6163"),
    ("2026-07-19", "Minggu",  "0447", "0647", "7706"),
    ("2026-07-20", "Senin",   "4610", "9720", "3781"),
    ("2026-07-21", "Selasa",  "2177", None,   "0856"),
    ("2026-07-22", "Rabu",    "1694", "9662", "8866"),
    ("2026-07-23", "Kamis",   "5902", "8863", "5382"),
    ("2026-07-24", "Jumat",   "8701", None,   "2429"),
    ("2026-07-25", "Sabtu",   "0734", "5131", "5214"),
    ("2026-07-26", "Minggu",  "6057", "6431", "1092"),
    ("2026-07-27", "Senin",   "5937", "3064", "1546"),
    ("2026-07-28", "Selasa",  "6583", None,   "0916"),
    ("2026-07-29", "Rabu",    "5305", "8813", "9204"),
    ("2026-07-30", "Kamis",   "0409", "3396", "9057"),
    ("2026-07-31", "Jumat",   "1140", None,   "7801"),
    ("2026-08-01", "Sabtu",   "7292", "5964", "8587"),
    ("2026-08-02", "Minggu",  "6723", "3052", "9135"),
    ("2026-08-03", "Senin",   "0087", "9120", "7037"),
    ("2026-08-04", "Selasa",  "8053", None,   "2448"),
    ("2026-08-05", "Rabu",    "4245", "0715", "6199"),
    ("2026-08-06", "Kamis",   "3634", None,   "4816"),
    ("2026-08-07", "Jumat",   "9943", "7907", "0158"),
    ("2026-08-08", "Sabtu",   "2797", "5102", "2413"),
    ("2026-08-09", "Minggu",  "8620", "7137", "8082"),
    ("2026-08-10", "Senin",   "7604", "3525", "0332"),
    ("2026-08-11", "Selasa",  "9504", None,   "9349"),
    ("2026-08-12", "Rabu",    "8240", "2375", "5253"),
    ("2026-08-13", "Kamis",   "7834", None,   "9368"),
    ("2026-08-14", "Jumat",   "6928", None,   "9963"),
    ("2026-08-15", "Sabtu",   "9487", "6714", "2939"),
    ("2026-08-16", "Minggu",  "0747", "6149", "5065"),
    ("2026-08-17", "Senin",   "9160", "8754", "1982"),
    ("2026-08-18", "Selasa",  "0863", None,   "6472"),
    ("2026-08-19", "Rabu",    "0507", "4478", "1429"),
]

SEED_DATA_HK_LOTTO = [
    ("2026-07-12", "Minggu", "4733"),
    ("2026-07-13", "Senin",  "0267"),
    ("2026-07-14", "Selasa", "3684"),
    ("2026-07-15", "Rabu",   "3156"),
    ("2026-07-16", "Kamis",  "9010"),
    ("2026-07-17", "Jumat",  "0614"),
    ("2026-07-18", "Sabtu",  "1165"),
    ("2026-07-19", "Minggu", "7344"),
    ("2026-07-20", "Senin",  "4957"),
    ("2026-07-21", "Selasa", "8568"),
    ("2026-07-22", "Rabu",   "6880"),
    ("2026-07-23", "Kamis",  "1545"),
    ("2026-07-24", "Jumat",  "1869"),
    ("2026-07-25", "Sabtu",  "6465"),
    ("2026-07-26", "Minggu", "0037"),
    ("2026-07-27", "Senin",  "4937"),
    ("2026-07-28", "Selasa", "7437"),
    ("2026-07-29", "Rabu",   "3930"),
    ("2026-07-30", "Kamis",  "9237"),
    ("2026-07-31", "Jumat",  "2535"),
    ("2026-08-01", "Sabtu",  "8446"),
    ("2026-08-02", "Minggu", "0570"),
    ("2026-08-03", "Senin",  "4885"),
    ("2026-08-04", "Selasa", "8824"),
    ("2026-08-05", "Rabu",   "1739"),
    ("2026-08-06", "Kamis",  "1083"),
    ("2026-08-07", "Jumat",  "6011"),
    ("2026-08-08", "Sabtu",  "5917"),
    ("2026-08-09", "Minggu", "3752"),
    ("2026-08-10", "Senin",  "2983"),
    ("2026-08-11", "Selasa", "5774"),
    ("2026-08-12", "Rabu",   "4190"),
    ("2026-08-13", "Kamis",  "8706"),
    ("2026-08-14", "Jumat",  "1359"),
    ("2026-08-15", "Sabtu",  "4176"),
    ("2026-08-16", "Minggu", "5594"),
    ("2026-08-17", "Senin",  "5270"),
    ("2026-08-18", "Selasa", "6643"),
    ("2026-08-19", "Rabu",   "7841"),
]


def migrate():
    sb = get_supabase()

    # Clear existing data
    print("[Migrasi] Menghapus data lama...")
    sb.table('data_historis').delete().neq('id', 0).execute()

    # Build records
    records = []
    for row in SEED_DATA:
        tanggal, hari, hk, sgp, sdy = row
        for kategori, nilai in [("HK", hk), ("SGP", sgp), ("SDY_LOTTO", sdy)]:
            if nilai is None:
                continue
            records.append({
                'tanggal': tanggal, 'hari': hari,
                'kategori': kategori, 'nilai': nilai,
            })

    for row in SEED_DATA_HK_LOTTO:
        tanggal, hari, nilai = row
        records.append({
            'tanggal': tanggal, 'hari': hari,
            'kategori': 'HK_LOTTO', 'nilai': nilai,
        })

    # Batch insert (50 per batch)
    print(f"[Migrasi] Inserting {len(records)} records...")
    batch_size = 50
    for i in range(0, len(records), batch_size):
        batch = records[i:i + batch_size]
        sb.table('data_historis').insert(batch).execute()
        print(f"  Batch {i // batch_size + 1}: {len(batch)} records")

    # Verify
    result = sb.table('data_historis').select('*', count='exact').limit(0).execute()
    print(f"\n[Migrasi] SELESAI! Total {result.count} records di Supabase.")


if __name__ == "__main__":
    migrate()
