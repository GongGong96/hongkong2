import json
from flask import Flask, g
from modules.probability import generate_ranking
from modules.preprocessing import get_data_by_category
from database import get_all_tanggal, get_actual_result, init_db

app = Flask(__name__)


def _count_digit_match(actual, predicted):
    """Hitung berapa digit yang cocok di posisi yang benar (0-4)."""
    if len(actual) != 4 or len(predicted) != 4:
        return 0
    return sum(1 for a, p in zip(actual, predicted) if a == p)


def evaluate():
    categories = ["HK", "SGP", "SDY_LOTTO", "HK_LOTTO"]
    methods = ["simple", "weighted", "hibrida"]
    target_dates = [f"2026-08-{str(i).zfill(2)}" for i in range(1, 20)]
    
    dates = get_all_tanggal()
    
    results = {m: {
        "hits_4d": 0, "hits_3d": 0, "hits_2d": 0,
        "total_digit_match": 0, "total_evals": 0
    } for m in methods}
    
    # Baseline
    baseline_2d = 20 / 100 * 100  # 20%
    baseline_digit = 10.0  # 1/10 per posisi
    
    with app.app_context():
        for t_target in target_dates:
            t_before = None
            for d in sorted(dates, reverse=True):
                if d < t_target:
                    t_before = d
                    break
            
            if not t_before:
                continue
                
            g.tanggal_filter = t_before
            
            for kat in categories:
                actual = get_actual_result(t_target, kat)
                if not actual or len(actual) != 4:
                    continue
                    
                for m in methods:
                    ranking = generate_ranking(kat, metode=m, top_n=50)
                    
                    results[m]["total_evals"] += 1
                    
                    top20 = [r[0] for r in ranking[:20]]
                    top1 = top20[0] if top20 else "0000"
                    
                    # 4D exact match
                    if actual in top20:
                        results[m]["hits_4d"] += 1
                    
                    # 3D match (3+ digit cocok posisi)
                    if any(_count_digit_match(actual, p) >= 3 for p in top20):
                        results[m]["hits_3d"] += 1
                        
                    # 2D belakang
                    actual_2d = actual[2:]
                    top20_2d = [r[2:] for r in top20]
                    if actual_2d in top20_2d:
                        results[m]["hits_2d"] += 1
                    
                    # Per-digit match vs top-1
                    digit_match = _count_digit_match(actual, top1)
                    results[m]["total_digit_match"] += digit_match
                        
    print("=== HASIL BACKTESTING (1-19 Agustus 2026) ===")
    print(f"    Database: Supabase Cloud")
    print()
    
    for m in methods:
        r = results[m]
        total = r["total_evals"]
        if total == 0:
            continue
        avg_digit = r["total_digit_match"] / total
        digit_pct = avg_digit / 4 * 100
        pct_2d = r["hits_2d"] / total * 100
        
        print(f"Metode: {m.upper()}")
        print(f"  - Tembus 4D di Top 20 : {r['hits_4d']} kali ({(r['hits_4d']/total*100):.1f}%)")
        print(f"  - Tembus 3D di Top 20 : {r['hits_3d']} kali ({(r['hits_3d']/total*100):.1f}%)")
        print(f"  - Tembus 2D di Top 20 : {r['hits_2d']} kali ({pct_2d:.1f}%)")
        print(f"  - Avg Digit Cocok     : {avg_digit:.2f}/4 ({digit_pct:.1f}%)")
        print(f"  - Total Pengujian     : {total} pasaran")
        print(f"  -- vs Baseline (Random) --")
        print(f"  - 2D Lift             : {pct_2d/baseline_2d:.1f}x vs random")
        print(f"  - Digit Lift          : {digit_pct/baseline_digit:.1f}x vs random")
        print()

if __name__ == "__main__":
    evaluate()
