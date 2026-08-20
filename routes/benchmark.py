from flask import Blueprint, render_template, request, g
from modules.probability import generate_ranking
from database import get_data_historis, upsert_evaluasi
from config import CATEGORIES

bp = Blueprint("benchmark", __name__)


def _count_digit_match(actual, predicted):
    """Hitung berapa digit yang cocok di posisi yang benar (0-4)."""
    if len(actual) != 4 or len(predicted) != 4:
        return 0
    return sum(1 for a, p in zip(actual, predicted) if a == p)


@bp.route("/benchmark", methods=["GET", "POST"])
def index():
    kategori = request.args.get("kat", "HK").upper()
    if kategori not in CATEGORIES:
        kategori = "HK"

    if request.method == "POST":
        start_date = request.form.get("start_date")
        end_date = request.form.get("end_date")
        
        # Ambil semua data untuk kategori ini
        all_rows = get_data_historis(kategori=kategori, order_asc=True)
        all_data = [(r["tanggal"], r["nilai"]) for r in all_rows if len(r["nilai"]) == 4]
        all_dates = [r[0] for r in all_data]
        
        # Filter tanggal dalam range
        target_dates = [d for d in all_dates if start_date <= d <= end_date]
        
        methods = ["weighted", "simple", "hibrida"]
        
        # Simpan state awal g.tanggal_filter
        original_filter = getattr(g, "tanggal_filter", None)
        
        summary_results = {m: {
            "hits_4d": 0, "hits_3d": 0, "hits_2d": 0,
            "total_digit_match": 0, "total_evals": 0
        } for m in methods}
        daily_logs = []
        
        # Baseline: probabilitas random
        baseline = {
            "pct_4d": round(20 / 10000 * 100, 2),    # 0.2%
            "pct_3d": round(20 * 4 / 10000 * 100, 2), # ~0.8%  
            "pct_2d": round(20 / 100 * 100, 1),       # 20%
            "digit_pct": 10.0,                          # 1/10 per digit = 10%
        }
        
        for t_target in target_dates:
            # Cari tanggal tepat sebelum t_target
            t_before = None
            for d in reversed(all_dates):
                if d < t_target:
                    t_before = d
                    break
                    
            if not t_before:
                continue
                
            # Ambil keluaran asli
            actual_val = next((v for d, v in all_data if d == t_target), None)
            if not actual_val:
                continue
                
            g.tanggal_filter = t_before
            
            day_log = {
                "tanggal": t_target,
                "actual": actual_val,
                "methods": {}
            }
            
            actual_2d = actual_val[2:]
            
            for m in methods:
                ranking = generate_ranking(kategori, metode=m, top_n=20)
                top20_4d = [r[0] for r in ranking]
                top20_2d = [r[2:] for r in top20_4d]
                
                is_hit_4d = actual_val in top20_4d
                is_hit_2d = actual_2d in top20_2d
                
                # Per-digit match: cek digit cocok antara actual vs top-1 prediksi
                top1 = top20_4d[0] if top20_4d else "0000"
                digit_match = _count_digit_match(actual_val, top1)
                
                # 3D match: cek apakah 3+ digit cocok di Top 20
                is_hit_3d = any(_count_digit_match(actual_val, p) >= 3 for p in top20_4d)
                
                summary_results[m]["total_evals"] += 1
                if is_hit_4d:
                    summary_results[m]["hits_4d"] += 1
                if is_hit_3d:
                    summary_results[m]["hits_3d"] += 1
                if is_hit_2d:
                    summary_results[m]["hits_2d"] += 1
                summary_results[m]["total_digit_match"] += digit_match
                    
                day_log["methods"][m] = {
                    "hit_4d": is_hit_4d,
                    "hit_3d": is_hit_3d,
                    "hit_2d": is_hit_2d,
                    "digit_match": digit_match,
                    "top_prediksi": top1
                }
                
                # Simpan ke tabel evaluasi
                try:
                    upsert_evaluasi(
                        tanggal_target=t_target,
                        kategori=kategori,
                        metode=m,
                        nilai_aktual=actual_val,
                        top1_prediksi=top1,
                        cocok_4d=is_hit_4d,
                        cocok_2d=is_hit_2d,
                        digit_cocok=digit_match,
                        skor_aktual=digit_match / 4.0 * 100,
                        skor_baseline=10.0,
                    )
                except Exception:
                    pass
                
            daily_logs.append(day_log)
            
        # Kembalikan state
        g.tanggal_filter = original_filter
        
        # Hitung persentase + lift vs baseline
        for m in methods:
            total = summary_results[m]["total_evals"]
            r = summary_results[m]
            r["pct_4d"] = round((r["hits_4d"] / total * 100), 1) if total > 0 else 0
            r["pct_3d"] = round((r["hits_3d"] / total * 100), 1) if total > 0 else 0
            r["pct_2d"] = round((r["hits_2d"] / total * 100), 1) if total > 0 else 0
            r["avg_digit"] = round(r["total_digit_match"] / total, 2) if total > 0 else 0
            r["digit_pct"] = round(r["avg_digit"] / 4 * 100, 1) if total > 0 else 0
            # Lift vs baseline
            r["lift_2d"] = round(r["pct_2d"] / baseline["pct_2d"], 1) if baseline["pct_2d"] > 0 else 0
            r["lift_digit"] = round(r["digit_pct"] / baseline["digit_pct"], 1) if baseline["digit_pct"] > 0 else 0
            
        return render_template(
            "benchmark.html", 
            kategori=kategori, 
            categories=CATEGORIES,
            has_result=True,
            summary_results=summary_results,
            baseline=baseline,
            daily_logs=list(reversed(daily_logs)),
            start_date=start_date,
            end_date=end_date,
            total_days=len(daily_logs)
        )
        
    else:
        default_start = "2026-08-01"
        default_end = "2026-08-19"
        return render_template(
            "benchmark.html", 
            kategori=kategori, 
            categories=CATEGORIES,
            has_result=False,
            start_date=default_start,
            end_date=default_end
        )
