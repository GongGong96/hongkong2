from flask import Blueprint, render_template, request, redirect, url_for, flash
from modules.preprocessing import get_ringkasan
from database import get_data_historis_multi_order, count_table, get_evaluasi_summary
from config import CATEGORIES

bp = Blueprint("dashboard", __name__)


@bp.route("/")
@bp.route("/dashboard")
def index():
    ringkasan = {kat: get_ringkasan(kat) for kat in CATEGORIES}

    # Data terbaru (10 baris per kategori untuk tabel dashboard)
    data_terbaru = get_data_historis_multi_order(limit=40)
    total_uji = count_table("uji_keacakan")
    total_analisis = count_table("hasil_analisis")

    # Evaluasi summary
    eval_data = get_evaluasi_summary()
    eval_summary = _build_eval_summary(eval_data)

    return render_template(
        "dashboard.html",
        ringkasan=ringkasan,
        data_terbaru=data_terbaru,
        total_uji=total_uji,
        total_analisis=total_analisis,
        eval_summary=eval_summary,
        categories=CATEGORIES,
    )


def _build_eval_summary(eval_data):
    """Build evaluation summary stats from raw evaluasi data."""
    if not eval_data:
        return {"total": 0, "hits_4d": 0, "hits_2d": 0, "avg_digit": 0,
                "pct_2d": 0, "best_method": "-"}

    total = len(eval_data)
    hits_4d = sum(1 for e in eval_data if e.get("cocok_4d"))
    hits_2d = sum(1 for e in eval_data if e.get("cocok_2d"))
    avg_digit = sum(e.get("digit_cocok", 0) for e in eval_data) / total if total else 0

    # Best method by 2D hit rate
    method_stats = {}
    for e in eval_data:
        m = e.get("metode", "unknown")
        if m not in method_stats:
            method_stats[m] = {"total": 0, "hits_2d": 0}
        method_stats[m]["total"] += 1
        if e.get("cocok_2d"):
            method_stats[m]["hits_2d"] += 1

    best_method = max(method_stats.keys(),
                      key=lambda m: method_stats[m]["hits_2d"] / method_stats[m]["total"]
                      if method_stats[m]["total"] > 0 else 0) if method_stats else "-"

    return {
        "total": total,
        "hits_4d": hits_4d,
        "hits_2d": hits_2d,
        "avg_digit": round(avg_digit, 1),
        "pct_2d": round(hits_2d / total * 100, 1) if total else 0,
        "best_method": best_method.upper(),
    }
