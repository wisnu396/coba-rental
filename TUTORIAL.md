# 📖 TUTORIAL LENGKAP - CHATBOT TELEGRAM RENTAL KENDARAAN
## Cara Setup, Jalankan, dan Onlinekan 24 Jam

---

## ✅ LANGKAH 1: BUAT BOT TELEGRAM (DAPAT TOKEN)

1. Buka Telegram → cari **@BotFather**
2. Kirim perintah: `/newbot`
3. Masukkan **nama bot** (contoh: `Bali Ride Rental`)
4. Masukkan **username bot** — harus diakhiri `bot`
   (contoh: `baliride_rental_bot`)
5. BotFather akan memberi **TOKEN** seperti ini:
   ```
   1234567890:ABCDefGHIjklMNOpqrSTUvwxYZ
   ```
6. **Simpan token ini!** Jangan dibagikan ke siapapun.

---

## ✅ LANGKAH 2: DAPATKAN CHAT ID ADMIN

1. Buka Telegram → cari **@userinfobot**
2. Kirim sembarang pesan ke bot itu
3. Bot akan balas dengan info kamu, catat **Id** nya
   (contoh: `123456789`)
4. Chat ID ini digunakan untuk menerima notifikasi pesanan

---

## ✅ LANGKAH 3: SETUP DI KOMPUTER LOKAL (UNTUK TEST)

```bash
# Install Python 3.10+ jika belum ada
# Cek versi Python
python --version

# Buat folder project
mkdir rental_bot
cd rental_bot

# Salin file bot.py dan requirements.txt ke folder ini

# Install library
pip install -r requirements.txt

# Edit bot.py — isi TOKEN dan ADMIN_CHAT_ID kamu
# Cari baris ini di bot.py:
# TOKEN = os.environ.get("TELEGRAM_TOKEN", "MASUKKAN_TOKEN_BOT_KAMU_DISINI")
# ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "MASUKKAN_CHAT_ID_ADMIN")
# Ganti string default dengan token dan chat ID kamu

# Jalankan bot untuk test
python bot.py
```

Jika berhasil, akan muncul:
```
🤖 Bot Rental Kendaraan BALI RIDE sedang berjalan...
```

Buka Telegram → cari bot kamu → kirim `/start`

---

## ✅ LANGKAH 4: ONLINEKAN 24 JAM (3 PILIHAN)

---

### 🥇 PILIHAN A: RAILWAY (GRATIS, TERMUDAH)

**Railway** adalah platform cloud gratis yang cocok untuk bot Telegram.

#### Langkah-langkah:

**1. Daftar di Railway**
- Buka: https://railway.app
- Klik "Start a New Project"
- Login dengan akun GitHub

**2. Siapkan file di GitHub**

Buat akun GitHub di https://github.com jika belum ada, lalu:

```bash
# Di folder rental_bot, buat file Procfile
echo "worker: python bot.py" > Procfile

# Init git
git init
git add .
git commit -m "first commit"

# Buat repo baru di github.com, lalu:
git remote add origin https://github.com/USERNAME/rental-bot.git
git push -u origin main
```

**3. Deploy di Railway**
- Klik "New Project" → "Deploy from GitHub repo"
- Pilih repo `rental-bot` kamu
- Klik "Add Variables" → tambahkan:
  - `TELEGRAM_TOKEN` = token bot kamu
  - `ADMIN_CHAT_ID` = chat ID admin kamu
- Klik "Deploy"
- Selesai! Bot langsung online 24 jam ✅

---

### 🥈 PILIHAN B: RENDER (GRATIS)

**Render** juga gratis dan mudah digunakan.

**1. Daftar di https://render.com**

**2. Buat file tambahan:**

```python
# Buat file keep_alive.py
from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()
```

**3. Edit bot.py** — tambahkan di bagian paling atas:
```python
from keep_alive import keep_alive
```
Dan di dalam fungsi `main()` sebelum `app.run_polling()`:
```python
keep_alive()
```

**4. Tambahkan flask ke requirements.txt:**
```
python-telegram-bot==20.7
flask==3.0.0
```

**5. Di Render:**
- New → Web Service
- Connect GitHub repo
- Build Command: `pip install -r requirements.txt`
- Start Command: `python bot.py`
- Tambah Environment Variables:
  - `TELEGRAM_TOKEN` = token kamu
  - `ADMIN_CHAT_ID` = chat ID kamu
- Klik "Create Web Service"

---

### 🥉 PILIHAN C: VPS (BERBAYAR, PALING STABIL)

Jika mau lebih stabil, sewa VPS murah (Rp 30.000–80.000/bulan):
- **Contabo**: https://contabo.com
- **IDCloudHost**: https://idcloudhost.com
- **Niagahoster**: https://www.niagahoster.co.id/vps-hosting

**Setelah dapat VPS (Ubuntu):**

```bash
# SSH ke VPS
ssh root@IP_VPS_KAMU

# Update sistem
apt update && apt upgrade -y

# Install Python
apt install python3 python3-pip -y

# Upload file ke VPS (dari komputer lokal)
# Menggunakan SCP:
scp bot.py requirements.txt root@IP_VPS:/home/

# Di VPS, install library
cd /home
pip3 install -r requirements.txt

# Install screen agar bot tetap jalan walaupun terminal ditutup
apt install screen -y

# Buat sesi screen baru
screen -S rental_bot

# Jalankan bot
TELEGRAM_TOKEN="token_kamu" ADMIN_CHAT_ID="chat_id_kamu" python3 bot.py

# Tekan CTRL+A lalu CTRL+D untuk detach dari screen
# Bot tetap berjalan di background!

# Untuk melihat bot kembali:
screen -r rental_bot
```

**Atau gunakan systemd agar otomatis restart:**

```bash
# Buat file service
nano /etc/systemd/system/rentalbot.service
```

Isi dengan:
```ini
[Unit]
Description=Rental Bot Telegram
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/home
Environment="TELEGRAM_TOKEN=TOKEN_KAMU"
Environment="ADMIN_CHAT_ID=CHAT_ID_KAMU"
ExecStart=/usr/bin/python3 /home/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Aktifkan service
systemctl daemon-reload
systemctl enable rentalbot
systemctl start rentalbot

# Cek status
systemctl status rentalbot

# Lihat log
journalctl -u rentalbot -f
```

---

## ✅ LANGKAH 5: KUSTOMISASI BOT

Edit bagian ini di `bot.py` sesuai bisnis kamu:

```python
# ─── GANTI INFORMASI BISNIS ───
NAMA_RENTAL     = "Rental Kendaraan BALI RIDE"   # ← nama usaha kamu
NOMOR_WA        = "6281234567890"                 # ← nomor WA kamu
ALAMAT          = "Jl. Raya Kuta No. 88, Bali"   # ← alamat kamu
JAM_OPERASIONAL = "24 Jam / 7 Hari"

# ─── GANTI DAFTAR KENDARAAN ───
KENDARAAN = {
    "motor": [
        {"id": "m1", "nama": "Honda Beat", "harga_hari": 75_000, "stok": 5, "catatan": "Matic"},
        # Tambah kendaraan sesuai stok kamu
    ],
    "mobil": [
        {"id": "c1", "nama": "Toyota Avanza", "harga_hari": 350_000, "stok": 2, "catatan": "Manual"},
        # Tambah kendaraan sesuai stok kamu
    ],
}
```

---

## 📋 RINGKASAN FILE YANG DIBUTUHKAN

| File              | Fungsi                              |
|-------------------|-------------------------------------|
| `bot.py`          | Kode utama bot                      |
| `requirements.txt`| Daftar library Python yang dipakai  |
| `Procfile`        | (Railway) Perintah untuk menjalankan|
| `keep_alive.py`   | (Render) Menjaga bot tetap aktif    |

---

## 🔧 TROUBLESHOOTING

| Masalah | Solusi |
|---------|--------|
| Bot tidak merespons | Cek TOKEN sudah benar |
| Notif admin tidak masuk | Cek ADMIN_CHAT_ID sudah benar |
| Error `ModuleNotFoundError` | Jalankan `pip install -r requirements.txt` |
| Bot mati setelah beberapa jam | Gunakan Railway/VPS, bukan PC lokal |
| `Conflict: terminated by other getUpdates` | Bot berjalan 2x di tempat berbeda, matikan salah satu |

---

## 💡 TIPS

- **Test dulu** di komputer lokal sebelum deploy
- **Jangan share** TOKEN bot ke siapapun
- **Backup** file bot.py secara rutin
- Gunakan **Railway** jika mau yang paling mudah dan gratis
- Gunakan **VPS** jika mau yang paling stabil jangka panjang

---

*Selamat! Bot rental kendaraan kamu sekarang bisa melayani pelanggan 24 jam otomatis! 🎉*
