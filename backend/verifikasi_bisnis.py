<<<<<<< HEAD
# Verifikasi angka Pertanyaan Bisnis README bagian 8 (nomor 1-10).
import os

import numpy as np
=======
# Verifikasi angka Pertanyaan Bisnis README bagian 8 (nomor 1-7).

import os
>>>>>>> ddae59306d668c1cbb898f0992b9399ed541d17c
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(BASE, 'transactions_clean.csv'), parse_dates=['date'])
inc = d[d.type == 'pemasukan']
exp = d[d.type == 'pengeluaran']
rp = lambda x: f"Rp {int(x):,}".replace(',', '.')
HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
<<<<<<< HEAD
ACUAN = pd.Timestamp('2026-12-11')  # sama dengan meta.acuan_tanggal di insights.json
c01 = lambda x: min(max(x, 0), 1)

def harian(tipe, mulai, akhir):
    s = d[d.type == tipe].groupby('date').amount.sum()
    return s.reindex(pd.date_range(mulai, akhir), fill_value=0)

def jendela(a, b):
    return d[(d.date >= a) & (d.date <= b)]

def model(y, h):
    # tren linear + musiman hari dalam minggu 
    t = np.arange(len(y)); dow = y.index.dayofweek.values; ov = y.mean()
    fac = y.groupby(dow).mean().reindex(range(7)).fillna(ov) / ov
    fac = (fac / fac.mean()).clip(lower=0.2).values
    des = y.values / fac[dow]
    sl, _ = np.polyfit(t, des, 1)
    sl = np.clip(sl, -0.5 * ov / h, 0.5 * ov / h)
    ic = des.mean() - sl * t.mean()
    simpangan = np.std(y.values - (ic + sl * t) * fac[dow])
    fd = (y.index[-1] + pd.to_timedelta(np.arange(1, h + 1), unit='D')).dayofweek.values
    pred = np.clip((ic + sl * np.arange(len(y), len(y) + h)) * fac[fd], 0, 3 * y.max())
    return pred, simpangan, fac

def prediksi(y, h):
    return model(y, h)[0]
=======
>>>>>>> ddae59306d668c1cbb898f0992b9399ed541d17c

print("1. Total, laba, margin, laba per bulan")
total_in, total_ex = inc.amount.sum(), exp.amount.sum()
print("Jumlah transaksi valid  :", len(d), f"({len(inc)} pemasukan, {len(exp)} pengeluaran)")
print("Total pemasukan         :", rp(total_in))
print("Total pengeluaran       :", rp(total_ex))
print("Laba bersih             :", rp(total_in - total_ex))
print(f"Margin laba             : {(total_in - total_ex) / total_in * 100:.1f}%")
m = d.pivot_table(index=d.date.dt.to_period('M'), columns='type', values='amount', aggfunc='sum', fill_value=0)
m['laba'] = m.pemasukan - m.pengeluaran
print("Laba per bulan:")
for b, v in m.laba.items():
    print(f"  {b}: {rp(v) if v >= 0 else '-' + rp(-v)}")
top2 = m.laba.loc[['2026-03', '2026-11']].sum() / m.laba.sum() * 100
print(f"Maret + November menyumbang {top2:.1f}% dari seluruh laba")
g = inc[inc.category_name == 'Pesanan Grosir']
for b in ['2026-03', '2026-11']:
    x = g[g.date.dt.strftime('%Y-%m') == b]
    print(f"Pesanan grosir {b}: {len(x)} pesanan, total {rp(x.amount.sum())}")

print("\n2. Kategori & kanal pemasukan")
print("Porsi kategori terhadap total pemasukan:")
for k, v in (inc.groupby('category_name').amount.sum() / total_in * 100).sort_values(ascending=False).items():
    print(f"  {k}: {v:.1f}%")
sh = inc.groupby('category_name').amount.sum() / total_in
print("HHI (indeks konsentrasi kategori):", round((sh ** 2).sum(), 3))
ch = inc[~inc.sales_channel.isin(['Tidak Diketahui', 'Non-Penjualan'])].groupby('sales_channel').amount.sum()
print("Porsi kanal penjualan (dari penjualan yang kanalnya tercatat):")
for k, v in (ch / ch.sum() * 100).sort_values(ascending=False).items():
    print(f"  {k}: {v:.1f}%")

print("\n3. Pengeluaran per kategori & titik impas (BEP)")
e = exp.groupby('category_name').amount.sum().sort_values(ascending=False)
print("Tiga kategori pengeluaran terbesar:")
for k, v in e.head(3).items():
    print(f"  {k}: {rp(v)}")
print(f"Gaji Karyawan + Bahan Baku = {e.iloc[:2].sum() / e.sum() * 100:.1f}% dari total pengeluaran")
penuh = m.loc['2026-01':'2026-11']
print("Rata-rata pengeluaran per bulan (Jan-Nov):", rp(penuh.pengeluaran.mean()))
# BEP dari bulan penuh Jan-Nov 2026 (Des 2025 dan Des 2026 parsial dikecualikan)
f = d[(d.date >= '2026-01-01') & (d.date < '2026-12-01')]
fe = f[f.type == 'pengeluaran']
tetap = fe[fe.category_name.isin(['Gaji Karyawan', 'Listrik dan Air'])].amount.sum()
variabel = fe.amount.sum() - tetap
omzet = f[f.type == 'pemasukan'].amount.sum()
bep = (tetap / 11) / (1 - variabel / omzet)
print("Biaya tetap per bulan (gaji + listrik/air):", rp(tetap / 11))
print(f"Rasio biaya variabel terhadap pemasukan   : {variabel / omzet * 100:.1f}%")
print("Titik impas (BEP) per bulan               :", rp(bep))
print("Rata-rata omzet per bulan                 :", rp(omzet / 11), f"({omzet / 11 / bep:.2f}x BEP)")

print("\n4. Hari & bagian bulan")
semua = pd.date_range(d.date.min(), d.date.max())
per_hari = inc.groupby(inc.date.dt.day_of_week).amount.sum() / pd.Series(semua.day_of_week).value_counts().sort_index()
print("Rata-rata pemasukan per hari kalender:")
for i, v in per_hari.items():
    print(f"  {HARI[i]}: {rp(v)}")
bagian = pd.cut(inc.date.dt.day, [0, 10, 20, 31], labels=['1-10', '11-20', '21-31'])
print("Porsi pemasukan menurut tanggal:")
for k, v in (inc.groupby(bagian, observed=False).amount.sum() / total_in * 100).items():
    print(f"  tanggal {k}: {v:.1f}%")
print(f"Porsi pemasukan akhir pekan (Sabtu-Minggu): {inc[inc.date.dt.day_of_week >= 5].amount.sum() / total_in * 100:.1f}%")
rabu = inc[inc.date.dt.day_of_week == 2]
rg = rabu[rabu.category_name == 'Pesanan Grosir']
print(f"Pemasukan hari Rabu: {len(rabu)} transaksi, total {rp(rabu.amount.sum())}")
print(f"  di antaranya Pesanan Grosir: {len(rg)} transaksi, total {rp(rg.amount.sum())} ({rg.amount.sum() / rabu.amount.sum() * 100:.1f}%)")
minggu = inc[inc.date.dt.day_of_week == 6]
print(f"Pemasukan hari Minggu: {len(minggu)} transaksi, total {rp(minggu.amount.sum())}")

print("\n5. Tunai & QRIS")
p = inc.groupby('payment_method').amount.sum()
for k, v in p.sort_values(ascending=False).items():
    print(f"  {k}: {rp(v)} ({v / p.sum() * 100:.1f}%)")
print("Jumlah tunai + QRIS:", rp(p.sum()), "(sama dengan total pemasukan)" if p.sum() == total_in else "(BEDA dari total pemasukan!)")

print("\n6. Outlier")
print("Jumlah transaksi ditandai outlier (is_outlier):", int(d.is_outlier.sum()))
print("Empat yang paling menyimpang:")
for _, r in d[d.is_outlier].assign(z=d.amount_robust_z.abs()).sort_values('z', ascending=False).head(4).iterrows():
    print(f"  {r.date.date()} | {r.type} | {r.category_name} | {rp(r.amount)} | z-score {r.amount_robust_z:+.2f}")

print("\n7. Pesanan grosir & jeda antarpesanan")
g = g.sort_values('date')
j = g.date.diff().dt.days.dropna()
print("Jumlah pesanan grosir  :", len(g))
print("Total nilai            :", rp(g.amount.sum()))
print("Rata-rata nilai/pesanan:", rp(g.amount.mean()))
print("Median nilai/pesanan   :", rp(g.amount.median()))
print("Pesanan terkecil       :", rp(g.amount.min()))
print("Pesanan terbesar       :", rp(g.amount.max()))
print(f"Tiga pesanan terbesar  : {g.amount.nlargest(3).sum() / g.amount.sum() * 100:.1f}% dari nilai grosir")
mx = j.idxmax()
print(f"Jeda antarpesanan (jumlah jeda = {len(j)}):")
print(f"  rata-rata {j.mean():.1f} hari, median {j.median():.0f} hari, terpanjang {j.max():.0f} hari "
      f"({g.date.shift(1).loc[mx].date()} sampai {g.date.loc[mx].date()})")
print(f"  jeda 14 hari atau lebih: {(j >= 14).sum()} dari {len(j)} jeda ({(j >= 14).mean() * 100:.1f}%)")
pb = g.groupby(g.date.dt.to_period('M')).amount.agg(['count', 'sum']).loc['2026-01':'2026-11']
print(f"Pesanan per bulan (Jan-Nov, {len(pb)} bulan penuh): rata-rata {pb['count'].mean():.1f} pesanan")
print(f"  bulan dengan 2 pesanan atau kurang: {(pb['count'] <= 2).sum()} dari {len(pb)} bulan")
<<<<<<< HEAD
print(f"  bulan paling sedikit: {pb['count'].idxmin()} ({int(pb['count'].min())} pesanan, {rp(pb.loc[pb['count'].idxmin(), 'sum'])})")

print("\n8. Skor kondisi usaha")
w90 = jendela(ACUAN - pd.Timedelta(days=89), ACUAN)
masuk90 = w90[w90.type == 'pemasukan']
margin90 = (masuk90.amount.sum() - w90[w90.type == 'pengeluaran'].amount.sum()) / masuk90.amount.sum() * 100
masuk_30 = jendela(ACUAN - pd.Timedelta(days=29), ACUAN).query("type == 'pemasukan'").amount.sum()
masuk_30_sebelumnya = jendela(ACUAN - pd.Timedelta(days=59), ACUAN - pd.Timedelta(days=30)).query("type == 'pemasukan'").amount.sum()
tumbuh = (masuk_30 - masuk_30_sebelumnya) / masuk_30_sebelumnya
mingguan = harian('pemasukan', ACUAN - pd.Timedelta(days=83), ACUAN).resample('W-MON', label='left', closed='left').sum()
cv = mingguan.std() / mingguan.mean()
kat90 = masuk90.groupby('category_name').amount.sum()
top_share = kat90.max() / kat90.sum()
harian_30 = harian('pemasukan', ACUAN - pd.Timedelta(days=29), ACUAN)
aktif = (harian_30 > 0).mean()
# nama dimensi: (skor, skor maksimum)
skor = {
    'Profitabilitas': (c01(margin90 / 25) * 30, 30),
    'Pertumbuhan': (c01((tumbuh + 0.2) / 0.4) * 20, 20),
    'Stabilitas': (c01(1 - cv) * 20, 20),
    'Diversifikasi': (c01((0.8 - top_share) / 0.4) * 15, 15),
    'Aktivitas penjualan': (c01(aktif / 0.7) * 15, 15),
}
print(f"Margin 90 hari terakhir : {margin90:.1f}%")
print(f"Pertumbuhan 30 hari     : {tumbuh * 100:+.1f}% (pemasukan {rp(masuk_30)} vs {rp(masuk_30_sebelumnya)})")
print(f"CV pemasukan mingguan   : {cv:.2f}")
print(f"Kategori terbesar (90h) : {kat90.idxmax()} {top_share * 100:.0f}%")
print(f"Hari ada penjualan (30h): {aktif * 100:.0f}% ({(harian_30 == 0).sum()} dari 30 hari tanpa penjualan)")
for nama, (nilai, maks) in skor.items():
    print(f"  {nama}: {nilai:.1f} dari {maks}")
total_skor = sum(nilai for nilai, _ in skor.values())
grade = 'A' if total_skor >= 80 else 'B' if total_skor >= 65 else 'C' if total_skor >= 50 else 'D' if total_skor >= 35 else 'E'
print(f"Skor total              : {total_skor:.1f} (grade {grade})")
print("Aspek terlemah          :", min(skor, key=lambda k: skor[k][0] / skor[k][1]))
komposisi_30 = jendela(ACUAN - pd.Timedelta(days=29), ACUAN).query("type == 'pemasukan'").groupby('category_name').amount.sum()
print("Komposisi pemasukan 30 hari terakhir:", {k: rp(v) for k, v in komposisi_30.items()})

def ringkas(a, b):
    x = jendela(a, b)
    masuk, keluar = x[x.type == 'pemasukan'].amount.sum(), x[x.type == 'pengeluaran'].amount.sum()
    return masuk, keluar, masuk - keluar

des_m, des_k, des_l = ringkas('2026-12-01', ACUAN)
nov_m, nov_k, nov_l = ringkas('2026-11-01', '2026-11-11')
print(f"Des 1-11: pemasukan {rp(des_m)}, pengeluaran {rp(des_k)}, laba {'-' if des_l < 0 else ''}{rp(abs(des_l))}")
print(f"Nov 1-11: pemasukan {rp(nov_m)}, pengeluaran {rp(nov_k)}, laba {rp(nov_l)}")
print(f"Perubahan pemasukan Des vs Nov (rentang sama): {(des_m - nov_m) / nov_m * 100:+.1f}%")

print("\n9. Prediksi 14 hari ke depan")
y_in = harian('pemasukan', d.date.min(), ACUAN).tail(90)
y_out = harian('pengeluaran', d.date.min(), ACUAN).tail(90)
pred_in, pred_out = prediksi(y_in, 14), prediksi(y_out, 14)
print(f"Prediksi 14 hari ({(ACUAN + pd.Timedelta(days=1)).date()} s/d {(ACUAN + pd.Timedelta(days=14)).date()})")
print("  Pemasukan   :", rp(pred_in.sum()), "| Pengeluaran:", rp(pred_out.sum()), "| Laba:", rp(pred_in.sum() - pred_out.sum()))
print("  Rata-rata pemasukan/hari:", rp(pred_in.mean()))
_, simpangan_in, faktor_hari = model(y_in, 14)
print(f"  Rentang 80% pemasukan harian: {rp(max(0, pred_in.mean() - 1.28 * simpangan_in))} sampai {rp(pred_in.mean() + 1.28 * simpangan_in)}")
print("  Hari terbaik:", HARI[int(np.argmax(faktor_hari))], "| hari terlemah:", HARI[int(np.argmin(faktor_hari))])
sisa = (ACUAN + pd.offsets.MonthEnd(0) - ACUAN).days
akhir_in = des_m + prediksi(y_in, sisa).sum()
akhir_out = des_k + prediksi(y_out, sisa).sum()
print(f"  Proyeksi akhir Desember ({sisa} hari tersisa): pemasukan {rp(akhir_in)}, pengeluaran {rp(akhir_out)}, laba {rp(akhir_in - akhir_out)}")
print("  Titik impas harian (BEP bulanan nomor 3 / 30):", rp(bep / 30))
# data uji = 14 hari terakhir, model dilatih dari hari sebelumnya
pred_uji = prediksi(y_in.iloc[:-14], 14)
aktual_uji = y_in.iloc[-14:].values
print(f"Data uji ({y_in.index[-14].date()} s/d {ACUAN.date()})")
print("  Pemasukan aktual     :", rp(aktual_uji.sum()), f"| hari tanpa penjualan: {(aktual_uji == 0).sum()} dari 14")
print("  Pemasukan prediksi   :", rp(pred_uji.sum()))
print(f"  Error total          : {abs(pred_uji.sum() - aktual_uji.sum()) / aktual_uji.sum() * 100:.1f}%")
print(f"  WAPE harian          : {np.abs(pred_uji - aktual_uji).sum() / aktual_uji.sum() * 100:.1f}%")
rata_biasa = np.full(14, y_in.iloc[:-14].mean())
print(f"  Pembanding (rata-rata harian biasa) WAPE: {np.abs(rata_biasa - aktual_uji).sum() / aktual_uji.sum() * 100:.1f}%")
print(f"Pemasukan 14 hari sebelum data uji: {rp(y_in.iloc[-28:-14].sum())} vs 14 hari data uji: {rp(aktual_uji.sum())}")

print("\n10. Biaya bahan baku terhadap penjualan")
jual = inc[inc.category_name != 'Modal Tambahan']
bb = exp[exp.category_name == 'Bahan Baku']
print("Transaksi bahan baku    :", len(bb), "| total", rp(bb.amount.sum()), "| rata-rata", rp(bb.amount.mean()))
print("Sama dengan nomor 3     :", "ya" if bb.amount.sum() == e['Bahan Baku'] else "BEDA!")
print("Penjualan (di luar Modal Tambahan):", rp(jual.amount.sum()))
print(f"Bahan baku / penjualan  : {bb.amount.sum() / jual.amount.sum() * 100:.1f}% (seluruh periode)")
bb_bulan = bb.groupby(bb.date.dt.to_period('M')).amount.sum().loc['2026-01':'2026-11']
jual_bulan = jual.groupby(jual.date.dt.to_period('M')).amount.sum().loc['2026-01':'2026-11']
rasio = bb_bulan / jual_bulan * 100
print("Rasio bulanan Jan-Nov (Des parsial dikecualikan):")
for bln in rasio.index:
    print(f"  {bln}: bahan baku {rp(bb_bulan[bln])} / penjualan {rp(jual_bulan[bln])} = {rasio[bln]:.1f}%")
print(f"Rasio terendah {rasio.idxmin()} ({rasio.min():.1f}%), tertinggi {rasio.idxmax()} ({rasio.max():.1f}%), median {rasio.median():.1f}%")
print(f"Bulan dengan rasio >= 30%: {(rasio >= 30).sum()} dari {len(rasio)} bulan")
print(f"Bahan baku per bulan: {rp(bb_bulan.min())} sampai {rp(bb_bulan.max())} | penjualan per bulan: {rp(jual_bulan.min())} sampai {rp(jual_bulan.max())}")
print(f"Bahan baku / penjualan Jan-Nov (total): {bb_bulan.sum() / jual_bulan.sum() * 100:.1f}%")
bb_des = bb[bb.date >= '2026-12-01'].amount.sum()
jual_des = jual[jual.date >= '2026-12-01'].amount.sum()
print(f"Desember (parsial, tidak dipakai): bahan baku {rp(bb_des)} / penjualan {rp(jual_des)} = {bb_des / jual_des * 100:.1f}%")
=======
print(f"  bulan paling sedikit: {pb['count'].idxmin()} ({int(pb['count'].min())} pesanan, {rp(pb.loc[pb['count'].idxmin(), 'sum'])})")
>>>>>>> ddae59306d668c1cbb898f0992b9399ed541d17c
