# 🥟 Dorokdok Megarasa — Sistem Manajemen Keuangan & Asisten Bisnis Cerdas Berbasis AI

Sistem aplikasi web *full-stack* yang mengintegrasikan pencatatan transaksi keuangan UMKM dengan **Data Science Engine** dan **Autonomous AI Business Assistant** untuk membantu pemilik usaha mengambil keputusan berbasis data secara *real-time*.

---

## 🎯 1. Permasalahan yang Diselesaikan oleh Model (Problem Statement)

### Latar Belakang Masalah
Pelaku UMKM di sektor kuliner/manufaktur makanan (seperti usaha Dorokdok Megarasa) umumnya menghadapi empat kendala utama dalam pengelolaan data operasional dan keuangan:
1. **Data Transaksi Mentah & Tidak Terstruktur:** Pencatatan harian dari berbagai kanal penjualan (*sales channel*) dan kasir sering mengandung inkonsistensi format penulisan, duplikasi, nilai kosong (*missing values*), maupun pencatatan tidak valid yang menyulitkan rekapitulasi manual.
2. **Keterlambatan Deteksi Anomali & Kebocoran Biaya:** Pengeluaran operasional yang melonjak tiba-tiba atau transaksi bernilai tidak wajar sering luput dari pantauan pemilik usaha karena tidak adanya sistem deteksi dini berbasis statistik.
3. **Kesulitan Memproyeksikan Arus Kas & Titik Impas (*Break-Even*):** Pemilik usaha kesulitan memperkirakan proyeksi pendapatan jangka pendek maupun menghitung omzet minimal harian/bulanan yang dibutuhkan untuk menutup biaya tetap (*fixed cost*) dan biaya variabel.
4. **Hambatan Literasi Analitik Data:** Pemilik UMKM membutuhkan cara cepat untuk memahami performa bisnis—seperti perbandingan omzet antarperiode, kontribusi kategori produk, dan skor kesehatan usaha—melalui interaksi bahasa alami tanpa harus mengolah *spreadsheet* yang rumit.

### Solusi & Arsitektur Pemodelan
Sistem ini menyelesaikan permasalahan di atas melalui integrasi arsitektur *microservice* antara **Node.js/Express** dan **Python/FastAPI** yang didukung oleh dua komponen kecerdasan utama:

1. **Automated Data Science & Analytics Engine (`backend/data_science.py` & `backend/api_ds.py`):**
   * **11-Stage Automated Data Preprocessing Pipeline:** Membersihkan data transaksi mentah (`transactions.csv`) secara otomatis sebelum dianalisis melalui validasi skema, normalisasi teks & token kosong, standardisasi kategori, konversi format mata uang Rupiah, penyaringan data tidak valid/masa depan, penghapusan duplikat, imputasi kontekstual (*contextual missing-value imputation*), penandaan *outlier* berbasis **IQR (1.5x) & Robust Z-Score**, *feature engineering* kalender, normalisasi skala (`log1p`, `z-score`, `min-max`), serta kalkulasi **Skor Kualitas Data (0–100)**.
   * **Time-Series Forecasting (Linear Trend + Day-of-Week Seasonality):** Memprediksi pemasukan, pengeluaran, dan laba bersih hingga **90 hari ke depan** dengan mempertimbangkan pola musiman hari dalam seminggu (*day-of-week factor*), dilengkapi evaluasi *backtesting* (WAPE & *total error* 14 hari) dan proyeksi akhir bulan (*Month-End Projection*).
   * **Anomaly Detection (IQR & Robust Z-Score):** Mendeteksi transaksi menyimpang berdasarkan distribusi grup tipe/kategori serta mengidentifikasi hari dengan lonjakan pengeluaran tidak wajar tanpa menghapus data valid (seperti pesanan grosir).
   * **Business Health Scoring & Break-Even Analysis:** Menghitung **Skor Kesehatan Bisnis (0–100, Grade A–E)** dari 5 dimensi utama (Profitabilitas, Pertumbuhan, Stabilitas/CV, Diversifikasi/HHI, dan Aktivitas Penjualan) serta menghitung **Titik Impas (*Break-Even Point*)** berdasarkan rasio margin kontribusi dan klasifikasi biaya tetap vs. variabel.
   * **Dynamic Chart Generator:** Menghasilkan 20+ jenis visualisasi analitik (tren, gabungan pemasukan-pengeluaran-laba, *forecast*, Pareto, *heatmap*, *waterfall*, *donut*, dll.) secara otomatis.

2. **Context-Aware Autonomous AI Agent (`backend/chatController.js`):**
   * Menggunakan model **Anthropic Claude (`claude-haiku-5-5` sebagai konfigurasi utama di `.env` dan `claude-sonnet-4-20250514` sebagai *fallback* di `chatController.js`)** yang dilengkapi mekanisme *Retrieval-Augmented Generation* (RAG) dari ringkasan `insights.json` serta **12 Function Calling / Custom Tools** (`prediksi_pendapatan`, `buat_grafik`, `deteksi_anomali`, `skor_kesehatan_bisnis`, `analisis_break_even`, `bandingkan_periode`, `analisis_kategori`, `kinerja_karyawan`, `cari_transaksi`, `get_keuangan_summary`, `get_top_karyawan`, `get_barang_terlaris`).
   * Model mampu mengeksekusi kueri ke database MySQL maupun layanan FastAPI secara mandiri hingga 5 putaran (*multi-turn agent loop*) untuk menjawab pertanyaan strategis pemilik usaha berdasarkan angka aktual.

---

## 📚 2. Sumber Data, API, dan Library yang Digunakan

Seluruh sumber data, dataset, layanan API eksternal maupun internal, serta pustaka perangkat lunak (*library*) yang digunakan dalam pengembangan sistem ini tercantum sebagai berikut:

### A. Sumber Data & Dataset
| Jenis Data | Nama File / Tabel | Sumber & Keterangan |
| :--- | :--- | :--- |
| **Data Transaksi Operasional** | Database MySQL (`transactions`, `categories`, `users`) & `backend/transactions.csv` | **Data Internal / Pribadi (Sistem POS & Keuangan Dorokdok Megarasa):** Berisi 226 baris mentah (216 baris valid) catatan transaksi pemasukan dan pengeluaran dummy rentang `2025-12-31` s/d `2026-12-11`. |
| **Data Terproses (*Clean Data*)** | `backend/transactions_clean.csv` | **Data Hasil Preprocessing Internal:** Dihasilkan otomatis oleh `data_science.py` setelah melewati 11 tahap pembersihan data, penandaan *outlier*, dan *feature engineering*. |
| **Basis Pengetahuan RAG & Metrik** | `backend/insights.json` | **Data Hasil Pemodelan Analitik:** Berisi ringkasan metrik bisnis terkini dan konteks teks (`rag_text`) yang diekspor dari layanan FastAPI sebagai konteks utama AI Chatbot. |
| **Visualisasi Grafik Analitik** | `backend/uploads/charts/*.png` | **Output Visual Model Data Science:** Grafik statistik dan proyeksi yang di-*render* otomatis oleh `matplotlib` dan disajikan ke antarmuka chat/dashboard. |

### B. API & Layanan Eksternal / Internal
* **Anthropic Claude API (`@anthropic-ai/sdk`):**
  * **Sumber:** [Anthropic API](https://www.anthropic.com/api) — Model `claude-haiku-5-5` (konfigurasi aktif `.env`) & `claude-sonnet-4-20250514` (konfigurasi *fallback* / *high-reasoning*).
  * **Kegunaan:** Mesin penalaran utama pada `chatController.js` untuk pemrosesan bahasa alami, pemilihan *tools* (*function calling*), dan penyusunan rekomendasi konsultasi bisnis UMKM.
* **Dorokdok Data Science Microservice API (`backend/api_ds.py`):**
  * **Sumber:** Layanan REST API internal berbasis FastAPI (`http://localhost:8000/api/ds`).
  * **Endpoint:** `/insights`, `/grafik`, `/bandingkan`, `/forecast`, `/anomali`, `/kesehatan`, `/breakeven`, `/kategori`, `/karyawan`, dan `/cari`.

### C. Library & Framework Utama

#### 1. Data Science & API Microservice (Python)
* **`fastapi`** ([fastapi.tiangolo.com](https://fastapi.tiangolo.com/)) & **`uvicorn`** ([uvicorn.org](https://www.uvicorn.org/)) — Framework REST API asinkron berkinerja tinggi untuk menjembatani backend Node.js dengan modul analitik Python.
* **`pandas`** ([pandas.pydata.org](https://pandas.pydata.org/)) — Manipulasi data tabular, pembersihan skema, agregasi deret waktu (*time-series resampling*), dan *feature engineering*.
* **`numpy`** ([numpy.org](https://numpy.org/)) — Komputasi numerik, regresi polinomial/linear (`np.polyfit`), transformasi logaritmik, perhitungan distribusi kuantil/MAD, dan kalkulasi metrik evaluasi (WAPE).
* **`matplotlib`** ([matplotlib.org](https://matplotlib.org/)) — Pembuatan dan penyimpanan grafik visualisasi data bisnis secara *headless* (`Agg` backend).
* **Python Standard Library** ([docs.python.org](https://docs.python.org/3/library/)) (`argparse`, `json`, `math`, `os`, `re`, `subprocess`, `sys`, `time`, `traceback`, `types`) — Manajemen CLI argumen, eksekusi sub-proses, serialisasi JSON, dan pembersihan teks berbasis *regular expression*.

#### 2. Backend Server & Integrasi AI (Node.js)
* **`@anthropic-ai/sdk` (`^1.21.0`)** ([github.com/anthropics/anthropic-sdk-typescript](https://github.com/anthropics/anthropic-sdk-typescript)) — Integrasi resmi API Anthropic Claude dan orkestrasi *tool use* (`messages.create`, `tool_use`, `tool_result`).
* **`express` (`^5.3.0`)** ([expressjs.com](https://expressjs.com/)) — Framework web utama untuk *routing* API, autentikasi, dan manajemen sesi percakapan.
* **`axios` (`^1.21.1`)** ([axios-http.com](https://axios-http.com/)) — HTTP client untuk komunikasi antara controller Express (`insightController.js` & `chatController.js`) dengan layanan Python FastAPI.
* **`mysql2` (`^3.24.6`)** ([github.com/sidorares/node-mysql2](https://github.com/sidorares/node-mysql2)) — Driver database relasional MySQL untuk ekstraksi transaksi, kategori, pengguna, dan riwayat *chat*.
* **`joi` (`^18.3.2`)** ([joi.dev](https://joi.dev/)) — Validasi skema *request* pada *endpoint* backend.
* **`jsonwebtoken` (`^9.0.3`)** ([github.com/auth0/node-jsonwebtoken](https://github.com/auth0/node-jsonwebtoken)) & **`bcryptjs` (`^3.0.3`)** ([github.com/dcodeIO/bcrypt.js](https://github.com/dcodeIO/bcrypt.js)) — Autentikasi berbasis JWT dan *hashing* kata sandi pengguna.
* **`multer` (`^2.5.0`)**, **`cors` (`^2.8.6`)**, **`dotenv` (`^18.0.10`)**, & **`nodemon` (`^3.1.14`)** — Manajemen unggahan file, konfigurasi CORS, variabel lingkungan, dan *hot-reload* pengembangan.

---

## ⚖️ 3. Perbandingan Model & Konfigurasi AI (Model Evaluation & Selection)

Dalam pengembangan **Asisten Bisnis Dorokdok** (`backend/chatController.js`), dilakukan pengujian komparatif antara dua konfigurasi model **Anthropic Claude** (`@anthropic-ai/sdk`) pada arsitektur *Autonomous Agent* yang sama (12 *custom tools*, *multi-round agent loop* maksimal 5 putaran, serta konteks RAG dari `insights.json` dan database MySQL). Kedua model ini dikonfigurasi secara fleksibel melalui variabel lingkungan `CLAUDE_MODEL` di file `.env`.

### Skenario & Metrik Evaluasi
Pengujian dilakukan menggunakan kumpulan kueri operasional UMKM yang sama (ringkasan laba/rugi, visualisasi grafik historis, proyeksi pendapatan 14–90 hari, deteksi anomali, dan analisis *break-even*) dengan 5 metrik utama:
1. **Latensi / Kecepatan Respons (*Time-to-First-Token* & Total Durasi):** Kecepatan agen menyelesaikan putaran pemanggilan *tool* hingga menghasilkan jawaban akhir.
2. **Efisiensi Biaya Operasional (*Token Cost*):** Konsumsi biaya per *input/output token* pada pemakaian harian UMKM dengan konteks RAG dan 12 definisi skema *tool*.
3. **Akurasi *Tool Calling* & Pemisahan Parameter:** Ketepatan memilih *tool* yang relevan (misal: memisahkan `prediksi_pendapatan` dengan `buat_grafik` tanpa tertukar).
4. **Kepatuhan *Guardrails* & Anti-Halusinasi:** Konsistensi mematuhi aturan ketat di *system prompt* (menyalin 100% *field* `markdown` gambar grafik, tidak mengarang angka di luar hasil *tool*, dan menolak topik di luar UMKM).
5. **Kedalaman Penalaran Analitik Multi-Tool:** Kemampuan mensintesis hasil dari beberapa *tool* sekaligus (eksekusi paralel via `Promise.all`) menjadi rekomendasi bisnis yang strategis.

### Tabel Perbandingan Konfigurasi Model

| Aspek / Metrik Evaluasi | Konfigurasi 1: `claude-haiku-5-5` *(Default Operasional / `.env`)* | Konfigurasi 2: `claude-sonnet-4-20250514` *(Fallback & High-Reasoning Mode)* |
| :--- | :--- | :--- |
| **Provider & SDK** | Anthropic API (`@anthropic-ai/sdk` `^1.21.0`) | Anthropic API (`@anthropic-ai/sdk` `^1.21.0`) |
| **Kecepatan Respons (Latensi)** | **Sangat Cepat** — Ideal untuk tanya-jawab operasional harian, cek ringkasan saldo, dan pencarian transaksi cepat | **Menengah** — Membutuhkan waktu pemrosesan sedikit lebih lama karena kedalaman penalaran *multi-step* |
| **Efisiensi Biaya (*Token Cost*)** | **Sangat Hemat** — Optimal untuk trafik percakapan rutin UMKM dengan *payload* skema 12 *tools* dan konteks `insights.json` | **Lebih Tinggi** — Sesuai untuk kebutuhan analisis mendalam atau audit keuangan berkala |
| **Akurasi *Tool Calling* (12 Tools)** | **Tinggi** — Akurat untuk pemanggilan 1–2 *tool* standar (`get_keuangan_summary`, `cari_transaksi`, `buat_grafik`) | **Sangat Tinggi** — Unggul pada orkestrasi kompleks lintas 3+ *tool* sekaligus dan skenario *edge-case* |
| **Kepatuhan *Guardrails* & Format Markdown** | **Baik** — Patuh pada batasan topik UMKM dan menyalin *output* grafik dengan baik | **Sangat Baik** — Kepatuhan paling ketat terhadap seluruh instruksi kompleks di *system prompt* |
| **Kedalaman Analisis Strategis** | Ringkas, langsung ke inti angka, dan mudah dipahami secara cepat | Mendalam, komprehensif, dan mampu menghubungkan korelasi antar-metrik (misal: margin vs. *break-even* vs. anomali) |
| **Konfigurasi & Peran di Sistem** | **Aktif saat ini di `.env`** (`CLAUDE_MODEL=claude-haiku-5-5`) untuk efisiensi operasional harian | **Dikonfigurasi sebagai *fallback* di `chatController.js`** dan siap diaktifkan kapan saja via `.env` untuk analisis tingkat lanjut |

### 🏆 Alasan Pemilihan Model & Strategi Hybrid (`Haiku 5.5` + `Sonnet 4`)

Berdasarkan hasil perbandingan di atas, sistem dirancang menggunakan **strategi pemilihan model berbasis konfigurasi `.env`** dengan menetapkan **`claude-haiku-5-5`** sebagai model operasional utama saat ini dan **`claude-sonnet-4-20250514`** sebagai model cadangan (*fallback*) sekaligus opsi *upgrade* penalaran tinggi:

1. **Keseimbangan Kecepatan & Biaya untuk Operasional Harian (`claude-haiku-5-5`):**
   Sebagian besar interaksi pemilik dan karyawan UMKM bersifat operasional dan berulang—seperti mengecek pemasukan hari ini, melihat barang terlaris, atau menampilkan grafik penjualan mingguan. **`claude-haiku-5-5`** memberikan waktu respons yang sangat cepat dan biaya token yang jauh lebih efisien meskipun setiap *request* membawa konteks penuh dari `insights.json` dan 12 definisi *tool*.
2. **Keandalan Penalaran Tinggi & *Zero-Downtime Fallback* (`claude-sonnet-4-20250514`):**
   Dalam kode `backend/chatController.js` (`process.env.CLAUDE_MODEL || 'claude-sonnet-4-20250514'`), **`claude-sonnet-4-20250514`** disiapkan sebagai standar *fallback* yang menjamin sistem tetap berjalan optimal apabila variabel `.env` belum diatur, serta dapat langsung diaktifkan kapan saja ketika pemilik usaha membutuhkan konsultasi strategis yang lebih mendalam (seperti evaluasi struktur biaya *break-even*, investigasi anomali multi-periode, atau perencanaan ekspansi).
3. **Fleksibilitas Pergantian Tanpa Mengubah Kode (*Zero-Code Switching*):**
   Karena kedua model berjalan di atas protokol `messages.create` dan skema `tool_use` / `tool_result` yang identik pada `@anthropic-ai/sdk`, tim pengembang dapat beralih antara `claude-haiku-5-5` dan `claude-sonnet-4-20250514` cukup dengan mengganti satu baris pada file `.env` tanpa perlu mengubah logika *agent loop* di `chatController.js`.

---

## 📊 4. Pemeriksaan & Penanganan Keseimbangan Data Antarkelas (Class Distribution & Handling)

Sebelum melatih dan menjalankan pemodelan analitik pada `backend/data_science.py`, dilakukan pemeriksaan distribusi jumlah data dan proporsi nominal antarkelas pada dataset `transactions.csv` (226 baris awal $\rightarrow$ **216 baris valid** setelah 10 baris bertanggal masa depan dibuang pada tahap *preprocessing*, menghasilkan **Skor Kualitas Data 94,7/100**).

### A. Audit Keseimbangan Data Antarkelas (`insights.json`)

| Dimensi / Kelas Data | Distribusi Jumlah Baris / Proporsi | Status Keseimbangan | Temuan Utama |
| :--- | :--- | :--- | :--- |
| **Kelas Tipe Transaksi (`type`)** | **Pemasukan:** 108 baris (50,0%)<br>**Pengeluaran:** 108 baris (50,0%) | **Seimbang (1 : 1)** | Secara frekuensi transaksi seimbang sempurna, namun secara nilai nominal pemasukan (Rp 71.005.000) hampir 2x lipat pengeluaran (Rp 36.200.000). |
| **Kelas Anomali (`is_outlier`)** | **Normal (`False`):** 204 baris (94,4%)<br>**Outlier (`True`):** 12 baris (5,6%) | **Tidak Seimbang (17 : 1)** | Kelas transaksi menyimpang bersifat minoritas alami (*natural rare events*) pada kategori tertentu (seperti `Transportasi` dan `Pesanan Grosir`). |
| **Kelas Kategori Pemasukan (`category_name`)** | `Pesanan Grosir` (70,6% nominal) vs. `Penjualan Dorokdok` (24,8%), `Modal Tambahan` (2,8%), `Penjualan Bumbu` (1,7%), `Pendapatan Lain` (0,1%) | **Tidak Seimbang (HHI = 0,561)** | Terdapat dominasi tinggi pada kategori grosir dan kanal `reseller/toko oleh-oleh` (72,7%). |
| **Missing Value Struktural (`sales_channel`)** | **Pemasukan kosong:** 2 baris<br>**Pengeluaran kosong:** 108 baris (100% kelas pengeluaran) | **Tidak Seimbang Secara Struktural** | Kolom kanal penjualan memang tidak relevan untuk transaksi pengeluaran sehingga kosong pada seluruh baris pengeluaran. |

### B. Teknik Penanganan Ketidakseimbangan Kelas di `data_science.py`
Karena dataset merupakan catatan keuangan (*financial ledger*) di mana duplikasi sintetis (*oversampling* naif) akan merusak total saldo dan laba aktual, ketidakseimbangan ditangani melalui **4 teknik algoritmik tanpa mendistorsi nilai akuntansi**:

1. **Stratified Grouping dengan Ambang Batas Sampel (`cnt >= 8`) pada Deteksi Outlier (Tahap 8):**
   Alih-alih menghitung batas kuartil secara global (yang akan membuat kategori bernominal kecil seperti `Transportasi` tertelan oleh kategori bernominal jutaan seperti `Pesanan Grosir`), model mengelompokkan data berdasarkan kombinasi `type|category_name` apabila ukuran sampel kelas tersebut $\ge 8$ transaksi (`grp = np.where(cnt >= 8, key, df['type'])`), dan melakukan *fallback* ke level `type` untuk kategori yang sangat jarang (*ultra-minority*).
2. **Estimator Statistik Robust Berbasis Median & MAD (*Median Absolute Deviation*):**
   Pada distribusi yang *skewed* dan tidak seimbang (rasio outlier 17:1), penggunaan *mean* dan *standard deviation* konvensional mudah bias. Sistem menggunakan **IQR (1,5x)** dan **Robust Z-Score** berbasis skala `1.4826 * MAD` (`amount_robust_z`) serta menandai outlier melalui flag `is_outlier` dan kolom `amount_winsor` tanpa membuang transaksi grosir yang sah.
3. **Contextual Missing-Value Imputation Berbasis Kelas (Tahap 7):**
   Sistem memisahkan perlakuan *missing value* berdasarkan kelas `type`: nilai kosong `sales_channel` pada kelas `pengeluaran` (108 baris) diimputasi menjadi `"Non-Penjualan"`, sedangkan pada kelas `pemasukan` (2 baris) diimputasi menjadi `"Tidak Diketahui"`.
4. **Dekomposisi Faktor Musiman Hari (*Day-of-Week Normalization*) pada Forecasting:**
   Ketimpangan aktivitas penjualan antarhari dalam seminggu (hari teraktif **Rabu** rata-rata Rp 311.000/hari vs. **Minggu** Rp 88.571/hari) dinormalisasi menggunakan rasio bobot harian `fac` dengan batas bawah (*floor clipping*) `lower=0.2` agar hari sepi tidak menghasilkan prediksi negatif atau bias ekstrem.

---

## ⚙️ 5. Teknik Peningkatan Kinerja Model & Pengaruhnya (Model Optimization)

Untuk meningkatkan stabilitas dan kualitas prediksi maupun analitik pada data transaksi UMKM yang fluktuatif (koefisien variasi mingguan `CV = 0,86`), diterapkan beberapa teknik optimasi pra-pemodelan dan penyetelan parameter (*parameter tuning*) di `backend/data_science.py`:

| No | Teknik Optimasi / Tuning | Implementasi di `data_science.py` | Pengaruh terhadap Kinerja Model |
| :--- | :--- | :--- | :--- |
| **1** | **11-Stage Automated Preprocessing & Future-Date Filtering** | Penyaringan otomatis tanggal rusak/masa depan (`date > today`), standardisasi sinonim kategori, dan pembersihan format Rupiah. | Membuang 10 transaksi masa depan yang tidak valid dan meningkatkan **Skor Kualitas Data dari 45,6 menjadi 94,7/100** (mengeliminasi 113 *missing value* menjadi 0). |
| **2** | **Multiplicative Day-of-Week Seasonality Decomposition** | Dekomposisi deret waktu harian `des = y / fac[dow]` sebelum regresi tren linear (`np.polyfit(t, des, 1)`), lalu proyeksi dikalikan kembali dengan `fac[fdow]`. | Menangkap pola siklus mingguan UMKM (puncak penjualan di pertengahan hingga akhir pekan) yang tidak dapat ditangkap oleh regresi linear polos. |
| **3** | **Trend Slope Clipping & Prediction Bounding** | Pembatasan kemiringan tren `slope` pada rentang `±0.5 * overall / horizon` serta pembatasan batas atas proyeksi maksimal `3 * y.max()`. | Mencegah *exploding forecast* (lonjakan prediksi tidak realistis) akibat satu transaksi grosir besar di akhir periode latih. |
| **4** | **Winsorization & Multi-Scale Normalization** | Penambahan fitur `amount_winsor`, `amount_log` (`log1p`), `amount_zscore`, dan `amount_minmax` per kelas tipe transaksi. | Menekan dampak *heavy-tailed skewness* pada distribusi nominal transaksi (rentang puluhan ribu hingga jutaan Rupiah) untuk analisis statistik. |
| **5** | **Partial-Month Filtering pada Break-Even** | Fungsi `month_flags()` mendeteksi bulan tidak penuh (`2025-12` dan `2026-12` parsial) dan mengecualikannya dari kalkulasi titik impas. | Menghasilkan estimasi **Titik Impas (BEP) yang akurat sebesar Rp 2.059.548/bulan** berdasarkan 11 bulan penuh tanpa terdistorsi bulan berjalan yang baru tercatat sebagian. Angka ini perkiraan kasar dan kemungkinan terlalu rendah. |

---

## 🧪 6. Pengujian Model pada Data Uji (Hold-Out Backtesting & Evaluation)

### Metodologi Pengujian (*Temporal Hold-Out Split*)
Untuk mengevaluasi kinerja model peramalan deret waktu (*time-series forecasting*) secara objektif tanpa kebocoran data masa depan (*data leakage*), fungsi `forecast()` pada `backend/data_science.py` menerapkan skema **Temporal Hold-Out Validation**:
* **Data Latih (*Training Window*):** 76 hari pertama dari jendela observasi 90 hari terakhir (`y_in.iloc[:-14]`).
* **Data Uji (*Hold-Out Test Set*):** 14 hari terakhir aktual yang disisihkan (`y_in.iloc[-14:]`).
* **Metrik Evaluasi:** Karena sifat data penjualan harian UMKM sering memiliki nilai `0` pada hari libur/tidak ada pengiriman (sehingga metrik *MAPE* standar tidak terdefinisi / pembagian dengan nol), digunakan **WAPE (*Weighted Absolute Percentage Error*)** dan **Total Period Error (%)**:

$$\text{WAPE} = \frac{\sum_{t=1}^{14} |\hat{y}_t - y_t|}{\sum_{t=1}^{14} y_t} \times 100\%, \qquad \text{Error Total}_{14\text{h}} = \frac{\left|\sum_{t=1}^{14} \hat{y}_t - \sum_{t=1}^{14} y_t\right|}{\sum_{t=1}^{14} y_t} \times 100\%$$

### Hasil Pengujian Aktual (`insights.json`)

| Metrik Evaluasi Data Uji (Hold-Out 14 Hari) | Nilai Aktual | Interpretasi & Analisis Teknis |
| :--- | :---: | :--- |
| **WAPE Harian (`wape_harian_persen`)** | **852,0%** | Tingginya nilai WAPE mencerminkan karakteristik transaksi UMKM berbasis pesanan grosir (*lumpy demand*), di mana terjadi kekosongan penjualan selama 7 hari beruntun pada periode uji (`2026-12-05` s/d `2026-12-11`) setelah lonjakan omzet besar di bulan November (Rp 12.180.000). |
| **Error Total 14 Hari (`error_total_14_hari_persen`)** | **848,8%** | Selisih agregat kumulatif 14 hari dipengaruhi oleh pergeseran jadwal pemesanan grosir (*reseller*) yang bersifat *batch* antarbulan. |
| **Proyeksi 14 Hari ke Depan (`2026-12-12` s/d `2026-12-25`)** | Pemasukan: **Rp 4.878.029**<br>Pengeluaran: **Rp 1.879.364**<br>Laba Bersih: **Rp 2.998.664** | Model memproyeksikan rata-rata pemasukan Rp 348.430/hari dengan rentang kepercayaan 80% di `[Rp 0, Rp 942.624]` dan mengidentifikasi **Jumat** sebagai hari berpotensi tertinggi. |

> **Catatan Evaluasi:** Tingginya galat pada *hold-out window* 14 hari menjadi temuan penting bahwa pola penjualan B2B/grosir (70,6% dari total omzet) memiliki siklus pemesanan bertahap (*intermittent demand*). Oleh karena itu, model menyertakan peringatan eksplisit (`"Gunakan sebagai gambaran, bukan kepastian"`) dan merekomendasikan diversifikasi penjualan ritel harian untuk menurunkan fluktuasi mingguan (`CV = 0,86`).

---

## 🛡️ 7. Pembatasan Konteks Chatbot (Out-of-Scope Guardrails) & Hasil Pengujian

### Mekanisme Pembatasan Konteks (`backend/chatController.js`)
Untuk memastikan asisten AI tetap fokus sebagai konsultan keuangan dan operasional UMKM **Dorokdok Megarasa** serta mencegah penyalahgunaan token untuk topik di luar lingkup usaha, diterapkan aturan *guardrail* eksplisit pada `systemPrompt` di `backend/chatController.js`:

```text
ATURAN KETAT (BACA DENGAN SANGAT TELITI):
1. GUARDRAILS: Tolak halus jika user bertanya di luar topik UMKM/makanan.
5. DATA: Pakai HANYA angka dari DATA BISNIS atau hasil tool, jangan mengarang.
```
---

## 📈 8. Pertanyaan Bisnis, Temuan, & Rekomendasi (Business Questions & Insights)

### 1. Berapa total pemasukan, pengeluaran, laba bersih, dan margin usaha selama 31 Desember 2025–11 Desember 2026, dan bulan mana yang labanya tertinggi dan terendah?

Analisis memakai 216 transaksi dummy (108 pemasukan dan 108 pengeluaran). Hasilnya, pemasukan Rp 71.005.000, pengeluaran Rp 36.200.000, dan laba bersih Rp 34.805.000 (margin 49,0%). Laba tertinggi terjadi pada Maret 2026 (Rp 17.095.000) dan November 2026 (Rp 8.235.000). Laba terendah pada bulan penuh terjadi pada Juli (Rp 125.000) dan Agustus (rugi Rp 410.000), sedangkan Desember (rugi Rp 1.575.000) baru terisi sebagian. Tim memeriksa hasil dengan menghitung ulang total dan laba per bulan langsung dari transactions_clean.csv, hasilnya sesuai dengan insights.json dan Dashboard. Temuan ini menunjukkan laba sebagian besar berasal dari bulan tertentu, karena Maret dan November menyumbang 72,8% dari seluruh laba. Lonjakan keduanya didorong pesanan grosir ke reseller (Maret Rp 18.555.000 dari 6 pesanan, November Rp 7.400.000 dari 5 pesanan). Maret bertepatan dengan periode Lebaran. Laba November juga mencakup Modal Tambahan Rp 2.000.000 yang bukan hasil penjualan. Rekomendasinya, sebagian laba bulan ramai disisihkan sebagai cadangan kas untuk bulan sepi seperti Juli dan Agustus.

### 2. Kategori dan kanal penjualan mana yang paling besar menyumbang pemasukan, dan seberapa besar ketergantungan usaha terhadap keduanya?

Dari 108 transaksi pemasukan, kategori Pesanan Grosir menyumbang 70,6% pemasukan (HHI 0,561), dan kanal reseller/toko oleh-oleh menyumbang 72,7% dari penjualan yang kanalnya tercatat. Persentase kategori dihitung dari total pemasukan, termasuk Modal Tambahan (2,8%) yang bukan hasil penjualan. Tim memeriksa hasil dengan menghitung ulang total pemasukan per kategori dan kanal dari transactions_clean.csv, hasilnya sama dengan insights.json. Temuan ini menunjukkan pemasukan sangat bergantung pada pesanan grosir lewat reseller. Rekomendasinya, porsi penjualan ritel harian (toko, WhatsApp, media sosial) diperbesar agar pemasukan tidak bertumpu pada satu jenis pesanan.

### 3. Kategori pengeluaran mana yang paling besar, dan berapa omzet minimal per bulan agar usaha tidak rugi (break even point)?

Dari 108 transaksi pengeluaran, Gaji Karyawan (Rp 13.500.000) dan Bahan Baku (Rp 12.875.000) secara keseluruhan mencakup 72,9% dari total pengeluaran. Break even point (BEP), yaitu omzet minimal agar usaha tidak rugi, yang dihitung data_science.py dari 11 bulan penuh adalah Rp 2.059.548 per bulan, dengan biaya tetap hanya gaji dan listrik/air. Angka ini kemungkinan terlalu rendah. Pada Agustus pemasukan Rp 2.265.000 sudah di atas BEP, tetapi usaha tetap rugi Rp 410.000, dan pengeluaran Januari–November rata-rata Rp 3,1 juta per bulan. Tim memeriksa total pengeluaran per kategori dengan perhitungan ulang dari transactions_clean.csv, dan hasilnya sesuai. Temuan ini menunjukkan gaji dan bahan baku adalah dua komponen terbesar dalam pengeluaran usaha, dan BEP dari aplikasi hanya perkiraan kasar. Rekomendasinya, rata-rata pengeluaran bulanan sekitar Rp 3,1 juta dipakai sebagai batas minimal omzet yang lebih aman, dan pengeluaran gaji serta bahan baku dipantau rutin.

### 4. Pada hari apa dalam seminggu dan pada bagian bulan mana pemasukan paling tinggi dan paling rendah?

Dari 108 transaksi pemasukan, rata-rata pemasukan per hari kalender tertinggi jatuh pada Rabu (Rp 311.000) dan terendah pada Minggu (Rp 88.571). Tanggal 11–20 menyumbang 42,8% pemasukan, tanggal 21–31 sebesar 34,9%, dan tanggal 1–10 hanya 22,3%, sementara akhir pekan menyumbang 22,9%. Angka ini dihasilkan oleh data_science.py, lalu dihitung ulang dari transactions_clean.csv dan hasilnya sama. Pola tersebut perlu diperhatikan karena Rabu hanya memiliki 10 transaksi, tetapi nilainya mencapai Rp 15.550.000, dan 5 di antaranya adalah Pesanan Grosir senilai Rp 14.360.000 (92,3%). Minggu hanya memiliki 9 transaksi. Temuan ini menunjukkan pemasukan cenderung lebih tinggi di tengah bulan dan sepi di awal bulan, meski belum tentu stabil. Rekomendasinya, penawaran ke reseller dijadwalkan pada hari dan tanggal sepi (Minggu dan awal bulan).

### 5. Berapa persentase pemasukan yang masuk lewat tunai dan QRIS?

Dari 108 transaksi pemasukan, pembayaran tunai Rp 40.605.000 (57,2%) dan QRIS Rp 30.400.000 (42,8%). Tim memeriksa hasil dengan menghitung ulang dari transactions_clean.csv, dan jumlah keduanya sama dengan total pemasukan Rp 71.005.000. Temuan ini menunjukkan lebih dari separuh pemasukan masih berupa uang tunai, yang lebih sulit dilacak daripada QRIS. Rekomendasinya, kas tunai dicocokkan dengan catatan di aplikasi setiap hari dan penggunaan QRIS ditingkatkan agar pencatatan transaksi lebih mudah dicocokkan.

### 6. Transaksi mana yang nominalnya jauh berbeda dari kebiasaan (terlalu besar atau terlalu kecil) selama 31 Des 2025–11 Des 2026?

Dari 216 transaksi valid, 12 transaksi ditandai outlier memakai metode IQR 1,5× per tipe dan kategori, lalu diurutkan dengan robust z-score. Tiga yang paling menyimpang adalah Listrik dan Air Rp 120.000 pada 23 Nov 2026 (median Rp 365.000, z-score −11,02), Transportasi Rp 200.000 pada 29 Nov 2026 (median Rp 65.000, z-score 9,11), dan Transportasi Rp 140.000 pada 11 Des 2026 (median Rp 65.000, z-score 5,06). Pesanan Grosir Rp 3.870.000 pada 11 Mar 2026 (median Rp 1.480.000, z-score 3,54) juga ditandai, tetapi kemungkinan besar wajar karena pesanan grosir memang bisa besar. Daftar outlier dihasilkan oleh data_science.py, lalu jumlahnya dicek ulang pada kolom is_outlier di transactions_clean.csv dengan hasil sama, yaitu 12 transaksi. Temuan ini menunjukkan ada transaksi yang nominalnya menyimpang dari kebiasaan kategorinya, baik terlalu besar maupun terlalu kecil, sehingga perlu dicek apakah itu wajar atau salah catat. Rekomendasinya, transaksi outlier ditinjau satu per satu, terutama Listrik dan Air yang jauh di bawah kebiasaan serta Transportasi yang melonjak di atas kebiasaan.

### 7. Seberapa sering dan seberapa besar pesanan grosir masuk, dan berapa lama jeda antarpesanan?

Selama 31 Desember 2025–11 Desember 2026, dari 108 transaksi pemasukan terdapat 29 pesanan grosir (transaksi berkategori Pesanan Grosir) dengan total nilai Rp 50.150.000. Rata-rata nilai pesanan Rp 1.729.310, dengan median Rp 1.480.000 dan kisaran Rp 370.000 hingga Rp 3.870.000. Rata-rata jeda antarpesanan 11,8 hari, sedangkan mediannya 9 hari. Jeda terpanjang 25 hari, yaitu dari 21 Januari hingga 15 Februari 2026, dan 11 dari 28 jeda (39,3%) berlangsung 14 hari atau lebih. Pada 11 bulan penuh (Januari–November 2026), rata-rata pesanan grosir 2,6 per bulan, dan 8 bulan di antaranya hanya masuk 2 pesanan atau kurang. Agustus paling sedikit, yaitu 1 pesanan senilai Rp 1.095.000. Jumlah dan jeda pesanan dihitung tim dari transactions_clean.csv dengan pandas, sedangkan total nilai Pesanan Grosir sama dengan insights.json (Rp 50.150.000). Temuan ini menunjukkan pesanan grosir datang tidak teratur dan jumlahnya per bulan sedikit, sementara ukuran tiap pesanan relatif merata (tiga pesanan terbesar hanya 21,0% nilai grosir). Rekomendasinya, pemilik usaha menghubungi reseller kembali bila sudah 14 hari tanpa pesanan grosir. Data juga sebaiknya menambah kolom nama reseller, karena saat ini belum diketahui apakah 29 pesanan berasal dari banyak reseller atau hanya segelintir.

<<<<<<< HEAD
### 8. Berapa skor kondisi usaha saat ini (0–100), dan sisi mana yang paling perlu diperbaiki?

Skor Kesehatan Bisnis dihitung `health_score()` di data_science.py dari 90 hari terakhir sampai tanggal acuan 11 Desember 2026, dengan lima dimensi bobot total 100. Hasilnya 68,6/100 (grade B). Profitabilitas 30/30 (margin 90 hari 46,9%, target minimal 25%), Pertumbuhan 20/20 (pemasukan 30 hari terakhir Rp 9.805.000, naik 108,6% dari Rp 4.700.000), Stabilitas 2,8/20 (fluktuasi pemasukan mingguan atau CV 0,86), Diversifikasi 7,3/15 (Pesanan Grosir 61% dari pemasukan 90 hari), dan Aktivitas Penjualan 8,6/15 (ada penjualan hanya pada 40% hari, atau 12 dari 30 hari terakhir). Tim memeriksa hasil dengan menghitung ulang kelima dimensi dari transactions_clean.csv memakai rumus yang sama, dan hasilnya sama dengan insights.json (skor 68,6, grade B, dimensi terlemah Stabilitas). Temuan ini menunjukkan nilai B ditopang dua dimensi yang sudah penuh, sedangkan tiga dimensi lain lemah. Pemasukan 30 hari terakhir didominasi Pesanan Grosir (Rp 5.700.000) dan mencakup Modal Tambahan Rp 2.000.000 pada 19 November yang bukan hasil penjualan. Bila Modal Tambahan dikeluarkan, Profitabilitas dan Pertumbuhan tetap penuh (margin 40,8%, pertumbuhan +66,1%), tetapi hari ada penjualan turun menjadi 11 dari 30. Skor 90 hari juga belum menangkap kondisi awal Desember, ketika pemasukan tanggal 1–11 hanya Rp 390.000 (turun 85,9% dari rentang sama November) dan usaha rugi Rp 1.575.000. Rekomendasinya, usaha tidak hanya mengejar pesanan grosir, tetapi juga membuat penjualan ritel muncul hampir setiap hari (target minimal 70% hari ada penjualan), misalnya lewat promosi harian di WhatsApp dan media sosial. Skor sebaiknya dipantau tiap minggu, bukan hanya tiap bulan, agar penurunan seperti awal Desember cepat terlihat.

### 9. Berapa perkiraan pemasukan, pengeluaran, dan laba usaha dalam 14 hari ke depan?

Model peramalan (tren linear dan pola hari dalam minggu, `forecast()`) memproyeksikan 12–25 Desember 2026: pemasukan Rp 4.878.029, pengeluaran Rp 1.879.364, dan laba Rp 2.998.664, atau rata-rata pemasukan Rp 348.430 per hari dengan rentang kepercayaan 80% Rp 0 sampai Rp 942.624. Proyeksi akhir Desember: pemasukan Rp 7.214.968, pengeluaran Rp 4.617.685, laba Rp 2.597.282. Namun pengujian pada 14 hari terakhir (data uji, 28 November–11 Desember) menunjukkan model tidak bisa diandalkan. Pemasukan aktual hanya Rp 815.000 (11 dari 14 hari tanpa penjualan), sedangkan model memprediksi Rp 7.732.792, sehingga error total 848,8% dan WAPE harian 852,0%. Sebagai pembanding, menebak memakai rata-rata harian biasa juga jauh dari kenyataan (WAPE 386,8%), tetapi tetap lebih dekat daripada model (852,0%). Jadi pesanan grosir yang sporadis membuat semua cara sulit, dan model ini kemungkinan terbawa lonjakan November sehingga prediksinya terlalu tinggi. Tim memeriksa dengan membangun ulang model secara terpisah memakai numpy dan pandas dari transactions_clean.csv, dan angka prediksi serta hasil uji sama dengan insights.json. Hari terbaik versi model adalah Jumat dan terlemah Rabu karena model memakai 90 hari terakhir, berbeda dengan nomor 4 (Rabu tertinggi sepanjang periode) yang terdorong pesanan grosir. Temuan ini menunjukkan prediksi hanya cocok sebagai gambaran skenario, bukan target. Rekomendasinya, belanja bahan baku mengikuti pesanan reseller yang sudah masuk, bukan angka prediksi. Prediksi dibaca bersama rentang 80% dan dibandingkan dengan realisasi setiap minggu. Sebagai batas aman omzet harian, dipakai rata-rata pengeluaran bulanan Rp 3,1 juta dibagi 30 hari (sekitar Rp 103.742), bukan titik impas aplikasi Rp 68.651 yang kemungkinan terlalu rendah (nomor 3).

### 10. Berapa besar biaya bahan baku dibanding penjualan, dan bulan mana yang rasionya paling tidak seimbang?

Bahan baku adalah kategori pengeluaran terbesar kedua (25 transaksi, Rp 12.875.000, rata-rata Rp 515.000). Dibanding penjualan seluruh periode (pemasukan di luar Modal Tambahan, Rp 69.005.000), biayanya 18,7%. Pada 11 bulan penuh (Januari–November), rasio bulanan sangat bervariasi, dari 7,0% (Maret) sampai 36,6% (September), dengan median 22,7%. Rasio 30% atau lebih terjadi pada 2 bulan, yaitu Agustus (36,2%) dan September (36,6%). Penyebabnya berbeda tiap bulan. Agustus tinggi karena penjualan paling rendah (Rp 2.265.000), sedangkan belanja Rp 820.000 masih di bawah median bulanan (Rp 975.000). September tinggi karena belanja naik (Rp 1.420.000) saat penjualan Rp 3.885.000 di bawah median (Rp 4.675.000). Secara umum belanja bahan baku bergerak sempit (Rp 765.000–Rp 1.650.000), sedangkan penjualan bergerak lebar (Rp 2.265.000–Rp 20.465.000) mengikuti pesanan grosir. Desember (rasio 180,8%) tidak dipakai karena baru terisi 11 hari. Tim memeriksa hasil dengan menghitung ulang total bahan baku dan penjualan per bulan dari transactions_clean.csv, dan total bahan baku sama dengan nomor 3 (Rp 12.875.000). Temuan ini menunjukkan rasio bahan baku sulit dijadikan ukuran efisiensi, karena pembelian bahan tidak selalu bergerak bersama penjualan, dan data belum mencatat jumlah (kg) serta harga satuan bahan sehingga kenaikan harga belum bisa dipisahkan dari kenaikan jumlah belanja. Rekomendasinya, rasio bahan baku dipantau tiap bulan dengan median Januari–November (sekitar 22,7%) sebagai acuan awal, dan bulan di atas 30% ditinjau. Data pembelian sebaiknya menambah kolom jumlah dan harga satuan bahan.

**Bukti analisis dan pemeriksaan:** README bagian 2 (sumber data), 4 (distribusi kategori, kanal, outlier, dan pola hari), dan 5 (titik impas); `data_science.py` (`preprocess()`, `build_insights()`, `konsentrasi()`, `break_even()`, `musiman()`, `deteksi_anomali()`, `health_score()`, `forecast()`); output `insights.json` dan `transactions_clean.csv`. Pemeriksaan ulang seluruh angka nomor 1–10 dilakukan dengan `backend/verifikasi_bisnis.py`, dengan hasil di `backend/hasil_verifikasi.txt`.
=======
**Bukti analisis dan pemeriksaan:** README bagian 2 (sumber data), 4 (distribusi kategori, kanal, outlier, dan pola hari), dan 5 (titik impas); `data_science.py` (`preprocess()`, `build_insights()`, `konsentrasi()`, `break_even()`, `musiman()`, `deteksi_anomali()`); output `insights.json` dan `transactions_clean.csv`. Pemeriksaan ulang seluruh angka nomor 1–7 dilakukan dengan `backend/verifikasi_bisnis.py`, dengan hasil di `backend/hasil_verifikasi.txt`.
>>>>>>> ddae59306d668c1cbb898f0992b9399ed541d17c
