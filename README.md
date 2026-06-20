# Telegram Bot Parser QRIS — PREVIEW_ONLY

Bot Python ini adalah client ringan untuk ingest dan preview Telegram Parser QRIS. Bot tidak melakukan approve, tidak mengirim task queue, dan tidak menjalankan local worker.

## 1. Membuat bot melalui BotFather

1. Buka chat `@BotFather` di Telegram.
2. Jalankan `/newbot`.
3. Tentukan nama dan username bot.
4. Simpan token bot dengan aman. Jangan kirim token melalui chat atau memasukkannya ke source code.
5. Opsional: gunakan `/setcommands` dan daftarkan command yang tercantum di bawah.

## 2. Menyiapkan `.env`

Salin `.env.example` menjadi `.env`, lalu isi:

```text
TELEGRAM_BOT_TOKEN=token_dari_botfather
PARSER_QRIS_BASE_URL=https://domain-parser-kamu.vercel.app
TELEGRAM_PARSER_QRIS_API_TOKEN=token_yang_sama_dengan_environment_parser_qris
ALLOWED_TELEGRAM_IDS=123456789,987654321
BOT_MODE=PREVIEW_ONLY
```

`ALLOWED_TELEGRAM_IDS` berisi ID numerik Telegram yang dipisahkan koma. Jangan masukkan username. Bot menolak semua ID yang tidak terdaftar.

API Parser QRIS saat ini memakai satu router `/api/telegram-parser-qris?action=...`. Bot sudah menggunakan kontrak router tersebut.

## 3. Install dependency

Windows PowerShell:

```powershell
cd parser-qris-telegram-bot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Linux/macOS:

```bash
cd parser-qris-telegram-bot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 4. Menjalankan bot lokal

Dari folder `parser-qris-telegram-bot`:

```bash
python -m bot.main
```

Bot menggunakan long polling dan tidak membutuhkan webhook Telegram pada tahap ini.

## 5. Test `/start`

Kirim:

```text
/start
```

ID yang terdaftar akan menerima daftar command. ID lain akan menerima penolakan akses.

## 6. Test `/raw_bonus`

1. Kirim `/raw_bonus 2026-06-21`.
2. Kirim raw deposit sebagai pesan berikutnya.
3. Bot mengirim raw tersebut ke action `ingest` dengan source `telegram-parser-qris`.
4. Bot menampilkan batch code, status preview, total rows, ready, skipped, dan manual review.

Contoh raw CSV:

```csv
Login ID,Member ID,Member Name,Application Time (GMT+8),Payment,Payment Method,Currency,Amount,Fee,Status
TESTUSER1,1001,Member Satu,06/21/2026 10:00:00,QRIS IM,QRIS,IDR,100.00,0.70,Approved
```

## 7. Test `/upload_bonus`

1. Kirim `/upload_bonus 2026-06-21`.
2. Upload `.csv`, `.tsv`, `.xlsx`, atau `.xls` sebagai pesan berikutnya.
3. File disimpan sementara di `bot/storage/uploads/`, dikirim multipart ke Parser QRIS, lalu dihapus pada blok cleanup.
4. Jika API menolak format file, bot menampilkan error ringkas dan tidak menyimpan file lebih lama.

## 8. Command batch

```text
/list_batch
/preview_batch TPQ-YYYYMMDD-CODE
/cancel_batch TPQ-YYYYMMDD-CODE
/approve_batch TPQ-YYYYMMDD-CODE
```

`/preview_batch` menampilkan maksimal 20 item. `/approve_batch` hanya menampilkan informasi bahwa mode ini belum mendukung approve/release.

Catatan: endpoint list/detail/cancel dapat menolak API token jika deployment Parser QRIS masih mensyaratkan session operator/superadmin. Bot akan menampilkan penolakan tersebut dan tidak mencoba bypass autentikasi.

## 9. Cek hasil di dashboard Parser QRIS

1. Login ke dashboard Parser QRIS.
2. Buka tab Parser QRIS/Parser Depo.
3. Klik **Refresh Batch Telegram** pada bagian **Input dari Telegram**.
4. Buka tab Bonus Harian.
5. Klik **Refresh Preview Telegram**.
6. Pastikan source `telegram-parser-qris` dan status `WAITING_SUPERADMIN_APPROVAL`.

## 10. Keamanan dan mode operasi

- `BOT_MODE` wajib `PREVIEW_ONLY`.
- Token tidak dicetak ke log atau chat.
- Semua command melalui allowlist Telegram ID.
- File upload dihapus setelah percobaan ingest selesai.
- Tidak ada approve otomatis, Hermes, task queue, atau release worker.

## 11. Rollback

Hentikan proses bot, lalu hapus folder `parser-qris-telegram-bot/`. Bot tidak mengubah file Parser QRIS utama maupun schema database.
