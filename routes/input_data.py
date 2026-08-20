from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import insert_data_historis, upsert_data_historis, delete_data_historis, update_data_historis, get_data_historis_for_input
from config import CATEGORIES

bp = Blueprint("input_data", __name__)

HARI_LIST = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

@bp.route("/input-data", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        mode = request.form.get("mode", "bulk")
        
        if mode == "bulk":
            # ── Bulk Input: 1 tanggal, 4 kategori sekaligus ──
            tanggal = request.form.get("tanggal")
            hari = request.form.get("hari")
            
            if not tanggal or not hari:
                flash("Tanggal dan Hari harus diisi", "error")
                return redirect(url_for("input_data.index"))
            
            count = 0
            errors = []
            for kat in CATEGORIES:
                nilai = request.form.get(f"nilai_{kat}", "").strip()
                if not nilai:
                    continue  # Skip kategori yang kosong (tidak wajib semua diisi)
                
                if len(nilai) != 4 or not nilai.isdigit():
                    errors.append(f"{kat}: harus 4 digit angka")
                    continue
                
                try:
                    upsert_data_historis(tanggal, hari, kat, nilai)
                    count += 1
                except Exception as e:
                    errors.append(f"{kat}: {e}")
            
            if count > 0:
                flash(f"{count} data berhasil disimpan untuk tanggal {tanggal}!", "success")
            if errors:
                flash("Error: " + " | ".join(errors), "error")
            if count == 0 and not errors:
                flash("Tidak ada data yang diinput. Isi minimal 1 kategori.", "error")
        
        else:
            # ── Single Input (legacy fallback) ──
            tanggal = request.form.get("tanggal")
            hari = request.form.get("hari")
            kategori = request.form.get("kategori")
            nilai = request.form.get("nilai")
            
            if not tanggal or not hari or not kategori or not nilai:
                flash("Semua field harus diisi", "error")
                return redirect(url_for("input_data.index"))
                
            if len(nilai) != 4 or not nilai.isdigit():
                flash("Nilai harus berupa 4 digit angka", "error")
                return redirect(url_for("input_data.index"))
                
            try:
                insert_data_historis(tanggal, hari, kategori, nilai)
                flash("Data berhasil ditambahkan!", "success")
            except Exception as e:
                err_msg = str(e)
                if "duplicate" in err_msg.lower() or "unique" in err_msg.lower() or "23505" in err_msg:
                    flash(f"Data untuk kategori {kategori} pada tanggal {tanggal} sudah ada!", "error")
                else:
                    flash(f"Terjadi kesalahan: {e}", "error")
            
        return redirect(url_for("input_data.index"))
        
    # Ambil data terbaru untuk tabel history
    riwayat = get_data_historis_for_input(limit=50)
    
    return render_template(
        "input_data.html",
        categories=CATEGORIES,
        hari_list=HARI_LIST,
        riwayat=riwayat
    )

@bp.route("/input-data/delete/<int:id>", methods=["POST"])
def delete(id):
    try:
        delete_data_historis(id)
        flash("Data berhasil dihapus!", "success")
    except Exception as e:
        flash(f"Gagal menghapus data: {e}", "error")
    return redirect(url_for("input_data.index"))

@bp.route("/input-data/edit/<int:id>", methods=["POST"])
def edit(id):
    nilai_baru = request.form.get("nilai")
    if not nilai_baru or len(nilai_baru) != 4 or not nilai_baru.isdigit():
        flash("Nilai baru harus berupa 4 digit angka", "error")
        return redirect(url_for("input_data.index"))
        
    try:
        update_data_historis(id, nilai_baru)
        flash("Data berhasil diupdate!", "success")
    except Exception as e:
        flash(f"Gagal mengupdate data: {e}", "error")
    return redirect(url_for("input_data.index"))
