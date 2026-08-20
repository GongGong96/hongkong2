from flask import Blueprint, render_template, request
from modules.probability import generate_ranking, hitung_skor_digit, prediksi_gabungan
from modules.preprocessing import (
    hitung_frekuensi_digit, get_data_by_category,
    hitung_ganjil_genap, hitung_hot_cold, sliding_window_analysis
)
from config import CATEGORIES
import json

bp = Blueprint("hasil_analisis", __name__)


@bp.route("/hasil-analisis")
def index():
    kategori = request.args.get("kat", "HK").upper()
    metode   = request.args.get("metode", "weighted")
    tab      = request.args.get("tab", "ranking")  # tab aktif: ranking | ganjilgenap | prediksi | hotcold
    tanggal_filter = request.args.get("tanggal")

    if kategori not in CATEGORIES:
        kategori = "HK"

    # ── Data ranking & skor digit ──────────────────────
    ranking    = generate_ranking(kategori, metode=metode, top_n=20)
    skor_digit = hitung_skor_digit(kategori, metode)
    freq_digit = hitung_frekuensi_digit(kategori)

    # Chart.js: frekuensi digit per posisi
    chart_data = {}
    for posisi, freq in freq_digit.items():
        chart_data[posisi] = {
            "labels": [str(d) for d in range(10)],
            "values": [freq[str(d)] for d in range(10)],
        }

    # ── Ganjil / Genap ─────────────────────────────────
    gg = hitung_ganjil_genap(kategori)

    # Chart ganjil/genap per posisi (untuk grouped bar)
    gg_chart = {
        "labels": ["Ribuan", "Ratusan", "Puluhan", "Satuan"],
        "ganjil": [gg["per_posisi"][p]["ganjil"] for p in ["ribuan","ratusan","puluhan","satuan"]],
        "genap":  [gg["per_posisi"][p]["genap"]  for p in ["ribuan","ratusan","puluhan","satuan"]],
    }

    # ── Prediksi Gabungan ──────────────────────────────
    prediksi = prediksi_gabungan(kategori)

    # ── Hot/Cold Numbers (BARU) ────────────────────────
    hot_cold = hitung_hot_cold(kategori, window=7)
    sliding = sliding_window_analysis(kategori, windows=[7, 14, 30])

    return render_template(
        "hasil_analisis.html",
        kategori=kategori,
        metode=metode,
        tab=tab,
        tanggal_filter=tanggal_filter,
        ranking=ranking,
        skor_digit=skor_digit,
        chart_data=json.dumps(chart_data),
        gg=gg,
        gg_chart=json.dumps(gg_chart),
        prediksi=prediksi,
        hot_cold=hot_cold,
        sliding=sliding,
        categories=CATEGORIES,
    )
