from flask import Flask, g
from modules.probability import hitung_skor_digit, generate_ranking

app = Flask(__name__)
with app.app_context():
    g.tanggal_filter = '2026-08-10'
    
    skor = hitung_skor_digit('SDY', 'weighted')
    print('Skor SDY (Kemarin):')
    for pos, vals in skor.items():
        top = sorted(vals.items(), key=lambda x: x[1], reverse=True)[:5]
        print(f'{pos}: {top}')
        
    ranking = generate_ranking('SDY', 'weighted', top_n=20)
    print('\nTop 20 SDY 2026-08-10:')
    for r in ranking:
        print(r)
