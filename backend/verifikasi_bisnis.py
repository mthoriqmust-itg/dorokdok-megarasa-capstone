# Verifikasi angka Pertanyaan Bisnis README bagian 8 (nomor 1-7).

import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(BASE, 'transactions_clean.csv'), parse_dates=['date'])
inc = d[d.type == 'pemasukan']
exp = d[d.type == 'pengeluaran']
rp = lambda x: f"Rp {int(x):,}".replace(',', '.')
HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']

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
print(f"  bulan paling sedikit: {pb['count'].idxmin()} ({int(pb['count'].min())} pesanan, {rp(pb.loc[pb['count'].idxmin(), 'sum'])})")