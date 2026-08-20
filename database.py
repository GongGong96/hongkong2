"""
database.py
Abstraksi database menggunakan Supabase (PostgreSQL cloud).
"""

from supabase_client import get_supabase


def init_db():
    """Verifikasi koneksi ke Supabase dan cek tabel ada."""
    sb = get_supabase()
    try:
        result = sb.table('data_historis').select('*', count='exact').limit(0).execute()
        print(f"[DB] Supabase connected. data_historis: {result.count} rows")
    except Exception as e:
        print(f"[DB] Warning: Could not verify Supabase: {e}")


# ─── Data Historis ─────────────────────────────────────
def get_data_historis(kategori=None, tanggal_filter=None, order_asc=True, limit=None):
    """Query data_historis dengan filter opsional."""
    sb = get_supabase()
    query = sb.table('data_historis').select('*')
    if kategori:
        query = query.eq('kategori', kategori)
    if tanggal_filter:
        query = query.lte('tanggal', tanggal_filter)
    query = query.order('tanggal', desc=not order_asc)
    if limit:
        query = query.limit(limit)
    return query.execute().data


def get_data_historis_multi_order(limit=40):
    """Ambil data terbaru, urut tanggal DESC lalu kategori ASC."""
    sb = get_supabase()
    result = sb.table('data_historis').select('*') \
        .order('tanggal', desc=True) \
        .order('kategori', desc=False) \
        .limit(limit).execute()
    return result.data


def get_all_tanggal():
    """Ambil semua tanggal unik, urut ASC."""
    sb = get_supabase()
    result = sb.table('data_historis').select('tanggal').order('tanggal').execute()
    seen = set()
    dates = []
    for r in result.data:
        if r['tanggal'] not in seen:
            seen.add(r['tanggal'])
            dates.append(r['tanggal'])
    return dates


def get_actual_result(tanggal, kategori):
    """Ambil nilai aktual untuk tanggal dan kategori tertentu."""
    sb = get_supabase()
    result = sb.table('data_historis').select('nilai') \
        .eq('tanggal', tanggal).eq('kategori', kategori).limit(1).execute()
    if result.data:
        return result.data[0]['nilai']
    return None


def insert_data_historis(tanggal, hari, kategori, nilai):
    """Insert data baru. Raise exception jika duplikat."""
    sb = get_supabase()
    sb.table('data_historis').insert({
        'tanggal': tanggal, 'hari': hari,
        'kategori': kategori, 'nilai': nilai,
    }).execute()


def upsert_data_historis(tanggal, hari, kategori, nilai):
    """Insert atau update data."""
    sb = get_supabase()
    sb.table('data_historis').upsert({
        'tanggal': tanggal, 'hari': hari,
        'kategori': kategori, 'nilai': nilai,
    }, on_conflict='tanggal,kategori').execute()


def delete_data_historis(row_id):
    sb = get_supabase()
    sb.table('data_historis').delete().eq('id', row_id).execute()


def update_data_historis(row_id, nilai):
    sb = get_supabase()
    sb.table('data_historis').update({'nilai': nilai}).eq('id', row_id).execute()


def delete_all_data_historis():
    sb = get_supabase()
    sb.table('data_historis').delete().neq('id', 0).execute()


def get_data_historis_for_input(limit=50):
    """Ambil data terbaru untuk halaman input, urut tanggal DESC, id DESC."""
    sb = get_supabase()
    result = sb.table('data_historis').select('*') \
        .order('tanggal', desc=True) \
        .order('id', desc=True) \
        .limit(limit).execute()
    return result.data


# ─── Hasil Analisis ────────────────────────────────────
def upsert_hasil_analisis(tanggal_analisis, kategori, nomor_kandidat,
                          skor_probabilitas, ranking_lengkap, metode='weighted'):
    sb = get_supabase()
    sb.table('hasil_analisis').upsert({
        'tanggal_analisis': tanggal_analisis,
        'kategori': kategori,
        'nomor_kandidat': nomor_kandidat,
        'skor_probabilitas': skor_probabilitas,
        'ranking_lengkap': ranking_lengkap,
        'metode': metode,
    }, on_conflict='tanggal_analisis,kategori,metode').execute()


# ─── Uji Keacakan ──────────────────────────────────────
def insert_uji_keacakan(tanggal_uji, kategori, chi2, p_value, df, kesimpulan):
    sb = get_supabase()
    sb.table('uji_keacakan').insert({
        'tanggal_uji': tanggal_uji,
        'kategori': kategori,
        'chi_square_value': chi2,
        'p_value': p_value,
        'df': df,
        'kesimpulan': kesimpulan,
    }).execute()


def get_riwayat_uji(kategori=None, limit=20):
    sb = get_supabase()
    query = sb.table('uji_keacakan').select('*')
    if kategori:
        query = query.eq('kategori', kategori)
    query = query.order('created_at', desc=True).limit(limit)
    return query.execute().data


# ─── Evaluasi ──────────────────────────────────────────
def upsert_evaluasi(tanggal_target, kategori, metode, nilai_aktual,
                    top1_prediksi, cocok_4d, cocok_2d, digit_cocok,
                    skor_aktual=0.0, skor_baseline=0.0):
    sb = get_supabase()
    sb.table('evaluasi').upsert({
        'tanggal_target': tanggal_target,
        'kategori': kategori,
        'metode': metode,
        'nilai_aktual': nilai_aktual,
        'top1_prediksi': top1_prediksi,
        'cocok_4d': cocok_4d,
        'cocok_2d': cocok_2d,
        'digit_cocok': digit_cocok,
        'skor_aktual': skor_aktual,
        'skor_baseline': skor_baseline,
    }, on_conflict='tanggal_target,kategori,metode').execute()


def get_evaluasi_summary():
    sb = get_supabase()
    return sb.table('evaluasi').select('*').execute().data


# ─── Counts ────────────────────────────────────────────
def count_table(table_name):
    sb = get_supabase()
    result = sb.table(table_name).select('*', count='exact').limit(0).execute()
    return result.count or 0
