-- =============================================
-- COPY SEMUA ISI FILE INI KE SUPABASE SQL EDITOR
-- LALU KLIK TOMBOL "RUN"
-- =============================================

-- Hapus tabel lama jika ada
DROP TABLE IF EXISTS evaluasi CASCADE;
DROP TABLE IF EXISTS uji_keacakan CASCADE;
DROP TABLE IF EXISTS hasil_analisis CASCADE;
DROP TABLE IF EXISTS data_historis CASCADE;

-- 1. Tabel utama data historis
CREATE TABLE data_historis (
    id BIGSERIAL PRIMARY KEY,
    tanggal DATE NOT NULL,
    hari VARCHAR(20),
    kategori VARCHAR(10) NOT NULL,
    nilai VARCHAR(10) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tanggal, kategori)
);

-- 2. Tabel hasil analisis
CREATE TABLE hasil_analisis (
    id BIGSERIAL PRIMARY KEY,
    tanggal_analisis DATE NOT NULL,
    kategori VARCHAR(10) NOT NULL,
    nomor_kandidat VARCHAR(10),
    skor_probabilitas REAL,
    ranking_lengkap TEXT,
    metode VARCHAR(20) DEFAULT 'weighted',
    status_final INTEGER DEFAULT 1,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tanggal_analisis, kategori, metode)
);

-- 3. Tabel uji keacakan
CREATE TABLE uji_keacakan (
    id BIGSERIAL PRIMARY KEY,
    tanggal_uji DATE NOT NULL,
    kategori VARCHAR(10) NOT NULL,
    chi_square_value REAL,
    p_value REAL,
    df INTEGER,
    kesimpulan TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 4. Tabel evaluasi (BARU - untuk menyimpan hasil benchmark)
CREATE TABLE evaluasi (
    id BIGSERIAL PRIMARY KEY,
    tanggal_target DATE NOT NULL,
    kategori VARCHAR(10) NOT NULL,
    metode VARCHAR(20) NOT NULL,
    nilai_aktual VARCHAR(10),
    top1_prediksi VARCHAR(10),
    cocok_4d BOOLEAN DEFAULT FALSE,
    cocok_2d BOOLEAN DEFAULT FALSE,
    digit_cocok INTEGER DEFAULT 0,
    skor_aktual REAL,
    skor_baseline REAL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(tanggal_target, kategori, metode)
);

-- 5. Aktifkan Row Level Security & Izinkan akses publik
ALTER TABLE data_historis ENABLE ROW LEVEL SECURITY;
ALTER TABLE hasil_analisis ENABLE ROW LEVEL SECURITY;
ALTER TABLE uji_keacakan ENABLE ROW LEVEL SECURITY;
ALTER TABLE evaluasi ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow all for data_historis" ON data_historis FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Allow all for hasil_analisis" ON hasil_analisis FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Allow all for uji_keacakan" ON uji_keacakan FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Allow all for evaluasi" ON evaluasi FOR ALL USING (true) WITH CHECK (true);
