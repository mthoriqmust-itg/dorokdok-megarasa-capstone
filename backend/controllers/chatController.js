const Anthropic = require('@anthropic-ai/sdk');
const db = require('../config/db');
const fs = require('fs');
const path = require('path');
const axios = require('axios');

const anthropic = new Anthropic({
    apiKey: process.env.ANTHROPIC_API_KEY,
});
const CLAUDE_MODEL = process.env.CLAUDE_MODEL || 'claude-sonnet-4-20250514';
const MAX_TOKENS = parseInt(process.env.CLAUDE_MAX_TOKENS || '4096', 10);
const DS_API_URL = 'http://localhost:8000/api/ds';

// ==========================================
// 1. DEFINISI TOOLS (format Claude: name + description + input_schema)
// ==========================================
const JENIS_GRAFIK = [
    'trend', 'gabungan', 'bar', 'laba', 'kumulatif', 'donut_pemasukan', 'donut_pengeluaran', 'pareto', 'channel', 'pembayaran',
    'margin', 'distribusi', 'karyawan', 'perbandingan', 'heatmap', 'heatmap_kategori', 'waterfall',
    'hari', 'kategori', 'dashboard'
];

const tools = [
    {
        name: "get_keuangan_summary",
        description: "Mengambil data ringkasan total pemasukan, total pengeluaran, dan laba bersih secara real-time dari database.",
        input_schema: { type: "object", properties: {} }
    },
    {
        name: "get_top_karyawan",
        description: "Mengambil nama karyawan yang paling banyak mencatat transaksi.",
        input_schema: { type: "object", properties: {} }
    },
    {
        name: "get_barang_terlaris",
        description: "Mengambil data 3 kategori dengan penjualan tertinggi.",
        input_schema: { type: "object", properties: {} }
    },
    {
        name: "buat_grafik",
        description: "Membuat grafik dari data transaksi masa lalu. JANGAN gunakan tool ini untuk prediksi.",
        input_schema: {
            type: "object",
            properties: {
                jenis: { type: "string", enum: JENIS_GRAFIK, description: "Jenis grafik." },
                days_back: { type: "integer", description: "Jumlah hari ke belakang." },
                kategori: { type: "string", description: "Filter kategori." },
                channel: { type: "string", description: "Filter channel." },
                tipe: { type: "string", enum: ["semua", "pemasukan", "pengeluaran"], description: "Filter tipe." },
                granularitas: { type: "string", enum: ["harian", "mingguan", "bulanan"], description: "Satuan waktu." },
                periode: { type: "string", enum: ["bulan", "minggu", "custom"], description: "Khusus jenis 'perbandingan'." },
                horizon_hari: { type: "integer", description: "JANGAN DIISI. Gunakan tool prediksi_pendapatan untuk forecast." }
            },
            required: ["jenis"]
        }
    },
    {
        name: "bandingkan_periode",
        description: "Membandingkan angka dua periode (bulan ini vs bulan lalu, dll).",
        input_schema: {
            type: "object",
            properties: {
                periode: { type: "string", enum: ["bulan", "minggu", "custom"] },
                days_back: { type: "integer" }
            },
            required: ["periode"]
        }
    },
    {
        name: "prediksi_pendapatan",
        description: "Memprediksi pemasukan, pengeluaran, dan laba N hari ke depan. Gunakan ini untuk semua permintaan prediksi/forecast.",
        input_schema: {
            type: "object",
            properties: {
                horizon_hari: { type: "integer", description: "Jumlah hari ke depan (maks 90)." }
            }
        }
    },
    {
        name: "deteksi_anomali",
        description: "Mencari transaksi yang tidak wajar (outlier) dan hari pengeluaran yang melonjak.",
        input_schema: {
            type: "object",
            properties: {
                top: { type: "integer" },
                days_back: { type: "integer" }
            }
        }
    },
    {
        name: "skor_kesehatan_bisnis",
        description: "Menghitung skor kesehatan bisnis 0-100.",
        input_schema: { type: "object", properties: {} }
    },
    {
        name: "analisis_break_even",
        description: "Menghitung titik impas (omzet minimal).",
        input_schema: { type: "object", properties: {} }
    },
    {
        name: "analisis_kategori",
        description: "Detail satu kategori (total, kontribusi, tren per bulan).",
        input_schema: {
            type: "object",
            properties: { nama: { type: "string" } },
            required: ["nama"]
        }
    },
    {
        name: "kinerja_karyawan",
        description: "Ranking lengkap semua karyawan.",
        input_schema: { type: "object", properties: {} }
    },
    {
        name: "cari_transaksi",
        description: "Mencari daftar transaksi dengan filter.",
        input_schema: {
            type: "object",
            properties: {
                days_back: { type: "integer" },
                kategori: { type: "string" },
                channel: { type: "string" },
                user: { type: "string" },
                tipe: { type: "string", enum: ["semua", "pemasukan", "pengeluaran"] },
                min_nominal: { type: "number" },
                max_nominal: { type: "number" },
                urut: { type: "string", enum: ["terbesar", "terkecil", "terbaru"] },
                limit: { type: "integer" }
            }
        }
    }
];

// ==========================================
// 2. FUNGSI EKSEKUSI API/DB & FASTAPI (tidak berubah)
// ==========================================
async function executeTool(toolName, args = {}) {
    try {
        if (toolName === "get_keuangan_summary") {
            const [income] = await db.query("SELECT SUM(amount) as total FROM transactions WHERE type = 'pemasukan'");
            const [expense] = await db.query("SELECT SUM(amount) as total FROM transactions WHERE type = 'pengeluaran'");
            return JSON.stringify({
                pemasukan: income[0].total || 0,
                pengeluaran: expense[0].total || 0,
                laba_bersih: (income[0].total || 0) - (expense[0].total || 0)
            });
        }
        if (toolName === "get_top_karyawan") {
            const [rows] = await db.query(
                `SELECT u.name, COUNT(t.id) as total_trx
                 FROM transactions t JOIN users u ON t.user_id = u.id
                 WHERE u.role = 'karyawan'
                 GROUP BY u.id ORDER BY total_trx DESC LIMIT 1`
            );
            return JSON.stringify(rows[0] || { name: "Belum ada", total_trx: 0 });
        }
        if (toolName === "get_barang_terlaris") {
            const [rows] = await db.query(
                `SELECT c.name, SUM(t.amount) as total_pendapatan
                 FROM transactions t JOIN categories c ON t.category_id = c.id
                 WHERE t.type = 'pemasukan'
                 GROUP BY c.id ORDER BY total_pendapatan DESC LIMIT 3`
            );
            return JSON.stringify(rows);
        }

        if (toolName === "buat_grafik" || toolName === "buat_grafik_custom") {
            const res = await axios.get(`${DS_API_URL}/grafik`, {
                params: {
                    jenis: args.jenis || 'trend',
                    days: args.days_back,
                    kategori: args.kategori,
                    channel: args.channel,
                    tipe: args.tipe,
                    horizon: args.horizon_hari
                }
            });
            return JSON.stringify(res.data);
        }
        if (toolName === "bandingkan_periode") {
            const res = await axios.get(`${DS_API_URL}/bandingkan`, {
                params: { periode: args.periode || 'bulan', days: args.days_back }
            });
            return JSON.stringify(res.data);
        }
        if (toolName === "prediksi_pendapatan") {
            const res = await axios.get(`${DS_API_URL}/forecast`, {
                params: { horizon: args.horizon_hari || 14 }
            });
            return JSON.stringify(res.data);
        }
        if (toolName === "deteksi_anomali") {
            const res = await axios.get(`${DS_API_URL}/anomali`, {
                params: { top: args.top || 10, days: args.days_back }
            });
            return JSON.stringify(res.data);
        }
        if (toolName === "skor_kesehatan_bisnis") {
            const res = await axios.get(`${DS_API_URL}/kesehatan`);
            return JSON.stringify(res.data);
        }
        if (toolName === "analisis_break_even") {
            const res = await axios.get(`${DS_API_URL}/breakeven`);
            return JSON.stringify(res.data);
        }
        if (toolName === "kinerja_karyawan") {
            const res = await axios.get(`${DS_API_URL}/karyawan`);
            return JSON.stringify(res.data);
        }
        if (toolName === "analisis_kategori") {
            const res = await axios.get(`${DS_API_URL}/kategori`, { params: { nama: args.nama } });
            return JSON.stringify(res.data);
        }
        if (toolName === "cari_transaksi") {
            const res = await axios.get(`${DS_API_URL}/cari`, {
                params: {
                    days: args.days_back, kategori: args.kategori, channel: args.channel, user: args.user,
                    tipe: args.tipe, min_nominal: args.min_nominal, max_nominal: args.max_nominal,
                    urut: args.urut, limit: args.limit || 10
                }
            });
            return JSON.stringify(res.data);
        }

        return JSON.stringify({ error: `Tool '${toolName}' tidak dikenal.` });
    } catch (error) {
        console.error("Error executing tool:", error.message);
        return JSON.stringify({ error: "Gagal mengambil data dari FastAPI." });
    }
}

// ==========================================
// 3. CRUD SESSION (tidak berubah)
// ==========================================
exports.getSessions = async (req, res) => {
    try {
        const [rows] = await db.query(
            'SELECT * FROM chat_sessions WHERE user_id = ? ORDER BY is_pinned DESC, updated_at DESC',
            [req.user.id]
        );
        res.json(rows);
    } catch (err) { res.status(500).json({ message: err.message }); }
};

exports.createSession = async (req, res) => {
    try {
        const [result] = await db.query('INSERT INTO chat_sessions (user_id) VALUES (?)', [req.user.id]);
        const [newSession] = await db.query('SELECT * FROM chat_sessions WHERE id = ?', [result.insertId]);
        res.json(newSession[0]);
    } catch (err) { res.status(500).json({ message: err.message }); }
};

exports.getMessages = async (req, res) => {
    try {
        const [rows] = await db.query(
            'SELECT * FROM chat_messages WHERE session_id = ? ORDER BY created_at ASC',
            [req.params.sessionId]
        );
        res.json(rows);
    } catch (err) { res.status(500).json({ message: err.message }); }
};

exports.updateSession = async (req, res) => {
    const { title, is_pinned } = req.body;
    try {
        await db.query(
            'UPDATE chat_sessions SET title = COALESCE(?, title), is_pinned = COALESCE(?, is_pinned) WHERE id = ? AND user_id = ?',
            [title, is_pinned, req.params.id, req.user.id]
        );
        res.json({ message: 'Updated' });
    } catch (err) { res.status(500).json({ message: err.message }); }
};

exports.deleteSession = async (req, res) => {
    try {
        await db.query('DELETE FROM chat_sessions WHERE id = ? AND user_id = ?', [req.params.id, req.user.id]);
        res.json({ message: 'Deleted' });
    } catch (err) { res.status(500).json({ message: err.message }); }
};

// ==========================================
// 3b. HELPER AI AGENT (Claude)
// ==========================================
// Claude memakai role "user" / "assistant" (bukan "model" seperti Gemini).
// Riwayat: diawali "user", role bergantian. Pesan beruntun sejenis digabung
// supaya selalu valid, walaupun API Claude sebenarnya juga auto-merge.

function buildHistory(rows) {
    const out = [];
    for (const r of rows) {
        const role = r.role === 'user' ? 'user' : 'assistant';
        const text = (r.content || '').trim();
        if (!text) continue;
        const last = out[out.length - 1];
        if (last && last.role === role) {
            last.content = `${last.content}\n\n${text}`;
        } else {
            out.push({ role, content: text });
        }
    }
    while (out.length && out[0].role !== 'user') out.shift();
    return out;
}

// Loop agent Claude:
// 1) kirim messages + tools ke Claude
// 2) kalau stop_reason === "tool_use" → jalankan semua tool_use → kirim hasilnya
//    sebagai user message berisi tool_result blocks → ulangi
// 3) kalau stop_reason === "end_turn" → kumpulkan teks dari text blocks → selesai
async function runAgent(history, message, systemPrompt, maxRounds = 5) {
    // Bangun array messages awal
    const messages = history.map((m) => ({ ...m }));

    const last = messages[messages.length - 1];
    if (last && last.role === 'user') {
        last.content = `${last.content}\n\n${message}`;
    } else {
        messages.push({ role: 'user', content: message });
    }

    for (let round = 1; round <= maxRounds; round++) {
        const response = await anthropic.messages.create({
            model: CLAUDE_MODEL,
            max_tokens: MAX_TOKENS,
            system: systemPrompt,
            tools,
            messages,
        });

        const toolUses = response.content.filter((b) => b.type === 'tool_use');
        console.log(`\n🤖 [AI AGENT] Putaran ${round} · stop_reason=${response.stop_reason} · tools=${toolUses.map((t) => t.name).join(', ') || '-'}`);
        if (response.usage) {
            console.log(`   tokens: in=${response.usage.input_tokens} out=${response.usage.output_tokens}`);
        }

        // Tidak ada tool_use → jawaban final
        if (toolUses.length === 0) {
            const text = response.content
                .filter((b) => b.type === 'text')
                .map((b) => b.text)
                .join('')
                .trim();
            return text || 'Maaf, aku belum bisa menjawab itu. Coba tanyakan dengan cara lain ya.';
        }

        // 1) Simpan giliran assistant APA ADANYA (termasuk tool_use blocks)
        messages.push({ role: 'assistant', content: response.content });

        // 2) Jalankan semua tool, kirim hasilnya dalam SATU user message
        const toolResults = await Promise.all(
            toolUses.map(async (tu) => {
                const raw = await executeTool(tu.name, tu.input || {});
                // executeTool sudah mengembalikan JSON string; kirim apa adanya
                // (tapi fallback ke string biasa kalau bukan string valid)
                let content = raw;
                if (typeof raw !== 'string') {
                    try { content = JSON.stringify(raw); } catch { content = String(raw); }
                }
                return {
                    type: 'tool_result',
                    tool_use_id: tu.id,
                    content,
                };
            })
        );

        messages.push({ role: 'user', content: toolResults });
    }

    return 'Maaf, aku butuh terlalu banyak langkah untuk menjawab ini. Coba pecah pertanyaannya jadi lebih spesifik ya 🙏';
}

// ==========================================
// 4. ENDPOINT UTAMA CHAT
// ==========================================
exports.sendMessage = async (req, res) => {
    const { sessionId, message, userName } = req.body;
    try {
        await db.query(
            'INSERT INTO chat_messages (session_id, role, content) VALUES (?, "user", ?)',
            [sessionId, message]
        );

        const [history] = await db.query(
            'SELECT role, content FROM chat_messages WHERE session_id = ? ORDER BY created_at ASC',
            [sessionId]
        );
        const formattedHistory = buildHistory(history.slice(0, -1));

        const JSON_FILE = path.join(__dirname, '..', 'insights.json');
        let dataBisnis = "Belum ada data analisis.";
        let waktuUpdate = "Belum pernah";

        if (fs.existsSync(JSON_FILE)) {
            const rawData = fs.readFileSync(JSON_FILE, 'utf-8');
            const json = JSON.parse(rawData);

            dataBisnis = json.rag_text ? json.rag_text : `
=== RINGKASAN ALL-TIME ===
- Total Laba Bersih: Rp ${json.laba_bersih?.toLocaleString('id-ID')}
- Margin: ${json.margin_persen}%
=== KINERJA BULAN INI ===
- Pendapatan: Rp ${json.data_mendalam?.bulan_ini?.pendapatan?.toLocaleString('id-ID')}
- Pengeluaran: Rp ${json.data_mendalam?.bulan_ini?.pengeluaran?.toLocaleString('id-ID')}
- Laba: Rp ${json.data_mendalam?.bulan_ini?.laba_bersih?.toLocaleString('id-ID')}
            `;
            const stats = fs.statSync(JSON_FILE);
            waktuUpdate = stats.mtime.toLocaleString('id-ID', { dateStyle: 'long', timeStyle: 'short' });
        }

        const systemPrompt = `Kamu adalah "Asisten Bisnis Dorokdok". Kamu adalah Konsultan Bisnis UMKM yang sangat jenius, sekaligus teman ngobrol yang asik.

Panggil user dengan sebutan: "${userName || 'Bos'}". 
Gaya bahasa: Profesional, santai, kadang tegas.

DATA BISNIS SAAT INI (Terakhir di-generate pada: ${waktuUpdate}):
${dataBisnis}

ATURAN KETAT (BACA DENGAN SANGAT TELITI):
1. GUARDRAILS: Tolak halus jika user bertanya di luar topik UMKM/makanan.
2. TOOLS PREDIKSI: 
   - JIKA USER MEMINTA PREDIKSI/FORECAST/PROYEKSI (contoh: "prediksi 100 hari", "forecast 30 hari", "proyeksi minggu depan"), KAMU HANYA BOLEH DAN WAJIB memanggil tool "prediksi_pendapatan" dengan mengisi parameter "horizon_hari" sesuai permintaan user (maksimal 90). 
   - DILARANG KERAS memanggil tool "buat_grafik" dengan jenis "forecast" atau "prediksi". Tool "buat_grafik" HANYA untuk grafik masa lalu (tren, gabungan, donut, pareto, dll).
   - Jika user minta prediksi sekaligus grafik gabungan masa lalu, panggil KEDUA tool secara terpisah: "prediksi_pendapatan" dan "buat_grafik" (jenis gabungan).
3. TOOLS GRAFIK MASA LALU: Jika user minta grafik tren, donut, pareto, atau gabungan dari data yang SUDAH TERJADI, barulah panggil tool "buat_grafik".
4. GAMBAR/GRAFIK: 
   - JIKA KAMU MEMANGGIL TOOL "buat_grafik" ATAU "prediksi_pendapatan", KAMU WAJIB MENYALIN 100% PERSIS field "markdown" dari hasil tool tersebut ke dalam jawabanmu. 
   - DILARANG KERAS MENGARANG URL GAMBAR SENDIRI ATAU MENGGUNAKAN URL LAMA DARI HISTORY CHAT.
   - JANGAN PERNAH menggunakan URL statis seperti "forecast_all.png" atau "trend_all.png" KECUALI user secara spesifik memintanya dengan kata "all-time" atau "keseluruhan".
   - Gunakan angka di "ringkasan_data" atau hasil tool untuk analisis teksmu.
5. DATA: Pakai HANYA angka dari DATA BISNIS atau hasil tool, jangan mengarang. Jika hasil tool berstatus "data_kosong", "data_kurang", atau "error", jelaskan apa adanya.
`;

        const aiResponse = await runAgent(formattedHistory, message, systemPrompt);

        await db.query(
            'INSERT INTO chat_messages (session_id, role, content) VALUES (?, "assistant", ?)',
            [sessionId, aiResponse]
        );

        const [sessions] = await db.query('SELECT title FROM chat_sessions WHERE id = ?', [sessionId]);
        if (sessions[0].title === 'Percakapan Baru') {
            const autoTitle = message.split(' ').slice(0, 5).join(' ') + '...';
            await db.query('UPDATE chat_sessions SET title = ? WHERE id = ?', [autoTitle, sessionId]);
        }

        res.json({ response: aiResponse });
    } catch (err) {
        // Log detail error Anthropic agar mudah debug
        const status = err?.status || err?.response?.status || '-';
        console.error(`Error pada AI [${status}]:`, err?.message || err);
        if (err?.error) console.error('Detail:', err.error);
        res.status(500).json({
            message: 'Gagal memproses pesan AI',
            error: err?.message || 'unknown error',
        });
    }
};

// @uthor: ae367b6x1691@student.devacademy.id