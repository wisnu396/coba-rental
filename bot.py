#!/usr/bin/env python3
"""
=================================================
  CHATBOT TELEGRAM - RENTAL KENDARAAN 24 JAM
  Dibuat dengan python-telegram-bot v20+
=================================================
"""

import os
import logging
from datetime import datetime
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
    ContextTypes,
)

# ─────────────────────────────────────────────
#  KONFIGURASI
# ─────────────────────────────────────────────
TOKEN = os.environ.get("TELEGRAM_TOKEN", "8525793742:AAE-mSDOBvozbHK3fdW5Om8N8UcQFTijMgw")

ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "6621915564")  # Notif ke admin
NAMA_RENTAL    = "Rental Kendaraan BALI RIDE"
NOMOR_WA       = "6281234567890"
ALAMAT         = "Jl. Raya Kuta No. 88, Bali"
JAM_OPERASIONAL = "24 Jam / 7 Hari"

# ─────────────────────────────────────────────
#  DATA KENDARAAN
# ─────────────────────────────────────────────
KENDARAAN = {
    "motor": [
        {"id": "m1", "nama": "Honda Beat",    "harga_hari": 75_000,  "stok": 5, "catatan": "Matic, BBM Pertamax"},
        {"id": "m2", "nama": "Honda Vario",   "harga_hari": 85_000,  "stok": 3, "catatan": "Matic, BBM Pertamax"},
        {"id": "m3", "nama": "Yamaha NMAX",   "harga_hari": 120_000, "stok": 2, "catatan": "Matic Premium"},
        {"id": "m4", "nama": "Honda PCX",     "harga_hari": 130_000, "stok": 2, "catatan": "Matic Premium"},
    ],
    "mobil": [
        {"id": "c1", "nama": "Toyota Avanza", "harga_hari": 350_000, "stok": 2, "catatan": "Manual, 7 Seat"},
        {"id": "c2", "nama": "Daihatsu Xenia","harga_hari": 350_000, "stok": 1, "catatan": "Manual, 7 Seat"},
        {"id": "c3", "nama": "Toyota Innova", "harga_hari": 500_000, "stok": 1, "catatan": "Diesel, 8 Seat"},
        {"id": "c4", "nama": "Honda HRV",     "harga_hari": 550_000, "stok": 1, "catatan": "Matic, SUV"},
    ],
}

# ─────────────────────────────────────────────
#  STATE UNTUK ConversationHandler
# ─────────────────────────────────────────────
(
    PILIH_KATEGORI,
    PILIH_KENDARAAN,
    INPUT_NAMA,
    INPUT_TANGGAL_MULAI,
    INPUT_TANGGAL_SELESAI,
    INPUT_NO_HP,
    INPUT_LOKASI_ANTAR,
    KONFIRMASI,
) = range(8)

# ─────────────────────────────────────────────
#  LOGGING
# ─────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("bot.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════
#  HELPER FUNCTIONS
# ═══════════════════════════════════════════════

def rupiah(angka: int) -> str:
    return f"Rp {angka:,.0f}".replace(",", ".")


def get_kendaraan_by_id(kid: str):
    for kategori in KENDARAAN.values():
        for k in kategori:
            if k["id"] == kid:
                return k
    return None


def hitung_hari(tgl_mulai: str, tgl_selesai: str) -> int | None:
    try:
        fmt = "%d-%m-%Y"
        d1 = datetime.strptime(tgl_mulai, fmt)
        d2 = datetime.strptime(tgl_selesai, fmt)
        delta = (d2 - d1).days
        return delta if delta > 0 else None
    except Exception:
        return None


def keyboard_utama():
    return ReplyKeyboardMarkup(
        [
            ["🏍️ Sewa Motor",    "🚗 Sewa Mobil"],
            ["📋 Cek Pesanan",   "❓ FAQ"],
            ["📍 Lokasi & Kontak","💬 Hubungi Admin"],
        ],
        resize_keyboard=True,
        input_field_placeholder="Pilih menu...",
    )


# ═══════════════════════════════════════════════
#  COMMAND HANDLERS
# ═══════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nama = update.effective_user.first_name or "Kak"
    teks = (
        f"🏖️ *Selamat datang di {NAMA_RENTAL}!*\n\n"
        f"Halo *{nama}* 👋\n"
        f"Kami melayani sewa kendaraan di Bali selama *{JAM_OPERASIONAL}*.\n\n"
        f"Silakan pilih menu di bawah ini untuk mulai memesan 👇"
    )
    await update.message.reply_text(teks, parse_mode="Markdown", reply_markup=keyboard_utama())


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks = (
        "📌 *CARA MENGGUNAKAN BOT INI:*\n\n"
        "1️⃣ Ketuk *🏍️ Sewa Motor* atau *🚗 Sewa Mobil*\n"
        "2️⃣ Pilih kendaraan yang tersedia\n"
        "3️⃣ Isi data pemesanan (nama, tanggal, dll)\n"
        "4️⃣ Konfirmasi pesanan\n"
        "5️⃣ Admin akan menghubungi Anda via WhatsApp\n\n"
        "❓ Ada pertanyaan? Ketuk *💬 Hubungi Admin*"
    )
    await update.message.reply_text(teks, parse_mode="Markdown", reply_markup=keyboard_utama())


# ═══════════════════════════════════════════════
#  INFO MENU
# ═══════════════════════════════════════════════

async def lokasi_kontak(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks = (
        f"📍 *LOKASI & KONTAK {NAMA_RENTAL}*\n\n"
        f"🏠 *Alamat:*\n{ALAMAT}\n\n"
        f"📞 *WhatsApp:* +{NOMOR_WA}\n"
        f"⏰ *Jam Operasional:* {JAM_OPERASIONAL}\n\n"
        f"💡 _Anda juga bisa pesan langsung lewat bot ini!_"
    )
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 Chat WhatsApp", url=f"https://wa.me/{NOMOR_WA}")],
        [InlineKeyboardButton("🗺️ Buka Google Maps", url="https://maps.google.com/?q=Kuta,Bali")],
    ])
    await update.message.reply_text(teks, parse_mode="Markdown", reply_markup=keyboard)


async def faq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks = (
        "❓ *FAQ - PERTANYAAN UMUM*\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🔑 *Apa syarat sewa kendaraan?*\n"
        "→ KTP / Paspor asli (dititipkan selama sewa)\n"
        "→ SIM A (mobil) / SIM C (motor) yang masih berlaku\n\n"
        "💳 *Metode pembayaran apa saja?*\n"
        "→ Transfer Bank (BCA, BRI, Mandiri)\n"
        "→ QRIS / GoPay / OVO / Dana\n"
        "→ Tunai (bayar di tempat)\n\n"
        "🚚 *Apakah ada antar-jemput?*\n"
        "→ Ya! Antar ke hotel/bandara gratis dalam radius 5 km\n"
        "→ Di luar radius: Rp 20.000/km\n\n"
        "⛽ *Apakah BBM sudah termasuk?*\n"
        "→ Tidak, BBM ditanggung penyewa\n\n"
        "🛡️ *Apakah ada asuransi?*\n"
        "→ Ya, termasuk asuransi dasar\n\n"
        "❌ *Bagaimana jika membatalkan?*\n"
        "→ H-1 sebelum sewa: refund 100%\n"
        "→ H-0 (hari H): refund 50%\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )
    await update.message.reply_text(teks, parse_mode="Markdown", reply_markup=keyboard_utama())


async def hubungi_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 WhatsApp Admin", url=f"https://wa.me/{NOMOR_WA}?text=Halo+admin+saya+ingin+bertanya")],
    ])
    await update.message.reply_text(
        f"👤 *Hubungi Admin Kami*\n\n"
        f"Admin kami siap membantu *24 jam*!\n"
        f"Klik tombol di bawah untuk chat langsung via WhatsApp 👇",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )


# ═══════════════════════════════════════════════
#  DAFTAR KENDARAAN
# ═══════════════════════════════════════════════

async def tampil_daftar_motor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["kategori"] = "motor"
    teks = "🏍️ *DAFTAR MOTOR TERSEDIA*\n\n"
    buttons = []
    for k in KENDARAAN["motor"]:
        stok_info = f"✅ Stok: {k['stok']}" if k["stok"] > 0 else "❌ Habis"
        teks += (
            f"*{k['nama']}*\n"
            f"💰 {rupiah(k['harga_hari'])}/hari\n"
            f"📝 {k['catatan']} | {stok_info}\n\n"
        )
        if k["stok"] > 0:
            buttons.append([InlineKeyboardButton(
                f"🏍️ Pesan {k['nama']} - {rupiah(k['harga_hari'])}/hari",
                callback_data=f"pesan_{k['id']}"
            )])
    buttons.append([InlineKeyboardButton("⬅️ Kembali ke Menu", callback_data="menu_utama")])
    await update.message.reply_text(teks, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(buttons))
    return PILIH_KENDARAAN


async def tampil_daftar_mobil(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["kategori"] = "mobil"
    teks = "🚗 *DAFTAR MOBIL TERSEDIA*\n\n"
    buttons = []
    for k in KENDARAAN["mobil"]:
        stok_info = f"✅ Stok: {k['stok']}" if k["stok"] > 0 else "❌ Habis"
        teks += (
            f"*{k['nama']}*\n"
            f"💰 {rupiah(k['harga_hari'])}/hari\n"
            f"📝 {k['catatan']} | {stok_info}\n\n"
        )
        if k["stok"] > 0:
            buttons.append([InlineKeyboardButton(
                f"🚗 Pesan {k['nama']} - {rupiah(k['harga_hari'])}/hari",
                callback_data=f"pesan_{k['id']}"
            )])
    buttons.append([InlineKeyboardButton("⬅️ Kembali ke Menu", callback_data="menu_utama")])
    await update.message.reply_text(teks, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(buttons))
    return PILIH_KENDARAAN


# ═══════════════════════════════════════════════
#  ALUR PEMESANAN (ConversationHandler)
# ═══════════════════════════════════════════════

async def pilih_kendaraan_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "menu_utama":
        await query.message.reply_text("Menu utama:", reply_markup=keyboard_utama())
        return ConversationHandler.END

    kid = query.data.replace("pesan_", "")
    kendaraan = get_kendaraan_by_id(kid)
    if not kendaraan:
        await query.message.reply_text("❌ Kendaraan tidak ditemukan.")
        return ConversationHandler.END

    context.user_data["kendaraan"] = kendaraan
    await query.message.reply_text(
        f"✅ Kamu memilih: *{kendaraan['nama']}*\n"
        f"💰 Harga: *{rupiah(kendaraan['harga_hari'])}/hari*\n\n"
        f"📝 *Langkah 1/5*\n"
        f"Silakan masukkan *nama lengkap* kamu:",
        parse_mode="Markdown",
    )
    return INPUT_NAMA


async def input_nama(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nama = update.message.text.strip()
    if len(nama) < 3:
        await update.message.reply_text("❌ Nama terlalu pendek. Masukkan nama lengkap:")
        return INPUT_NAMA
    context.user_data["nama_pemesan"] = nama
    await update.message.reply_text(
        f"👤 Nama: *{nama}*\n\n"
        f"📝 *Langkah 2/5*\n"
        f"Masukkan *tanggal mulai sewa* (format: DD-MM-YYYY)\n"
        f"Contoh: `25-12-2025`",
        parse_mode="Markdown",
    )
    return INPUT_TANGGAL_MULAI


async def input_tanggal_mulai(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tgl = update.message.text.strip()
    try:
        datetime.strptime(tgl, "%d-%m-%Y")
        # Pastikan tanggal tidak di masa lalu
        if datetime.strptime(tgl, "%d-%m-%Y").date() < datetime.now().date():
            await update.message.reply_text("❌ Tanggal tidak boleh di masa lalu! Masukkan ulang:")
            return INPUT_TANGGAL_MULAI
    except ValueError:
        await update.message.reply_text("❌ Format salah! Gunakan DD-MM-YYYY\nContoh: `25-12-2025`", parse_mode="Markdown")
        return INPUT_TANGGAL_MULAI

    context.user_data["tgl_mulai"] = tgl
    await update.message.reply_text(
        f"📅 Tanggal mulai: *{tgl}*\n\n"
        f"📝 *Langkah 3/5*\n"
        f"Masukkan *tanggal selesai sewa* (format: DD-MM-YYYY)\n"
        f"Contoh: `28-12-2025`",
        parse_mode="Markdown",
    )
    return INPUT_TANGGAL_SELESAI


async def input_tanggal_selesai(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tgl = update.message.text.strip()
    try:
        datetime.strptime(tgl, "%d-%m-%Y")
    except ValueError:
        await update.message.reply_text("❌ Format salah! Gunakan DD-MM-YYYY\nContoh: `28-12-2025`", parse_mode="Markdown")
        return INPUT_TANGGAL_SELESAI

    tgl_mulai = context.user_data["tgl_mulai"]
    hari = hitung_hari(tgl_mulai, tgl)
    if hari is None:
        await update.message.reply_text("❌ Tanggal selesai harus setelah tanggal mulai! Masukkan ulang:")
        return INPUT_TANGGAL_SELESAI

    context.user_data["tgl_selesai"] = tgl
    context.user_data["jumlah_hari"] = hari
    total = hari * context.user_data["kendaraan"]["harga_hari"]
    context.user_data["total_harga"] = total

    await update.message.reply_text(
        f"📅 Durasi sewa: *{hari} hari*\n"
        f"💰 Estimasi total: *{rupiah(total)}*\n\n"
        f"📝 *Langkah 4/5*\n"
        f"Masukkan *nomor HP / WhatsApp* kamu:\n"
        f"Contoh: `08123456789`",
        parse_mode="Markdown",
    )
    return INPUT_NO_HP


async def input_no_hp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    no_hp = update.message.text.strip().replace(" ", "").replace("-", "")
    if not no_hp.isdigit() or len(no_hp) < 9:
        await update.message.reply_text("❌ Nomor HP tidak valid! Masukkan ulang:")
        return INPUT_NO_HP

    context.user_data["no_hp"] = no_hp
    await update.message.reply_text(
        f"📞 No HP: *{no_hp}*\n\n"
        f"📝 *Langkah 5/5*\n"
        f"Masukkan *lokasi antar kendaraan* (nama hotel/alamat)\n"
        f"Atau ketik `Ambil sendiri` jika akan mengambil di tempat kami.",
        parse_mode="Markdown",
    )
    return INPUT_LOKASI_ANTAR


async def input_lokasi_antar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lokasi = update.message.text.strip()
    context.user_data["lokasi_antar"] = lokasi

    # Tampilkan ringkasan pesanan
    d = context.user_data
    k = d["kendaraan"]
    teks = (
        f"📋 *RINGKASAN PESANAN*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🚗 Kendaraan : *{k['nama']}*\n"
        f"👤 Nama      : *{d['nama_pemesan']}*\n"
        f"📅 Mulai     : *{d['tgl_mulai']}*\n"
        f"📅 Selesai   : *{d['tgl_selesai']}*\n"
        f"⏳ Durasi    : *{d['jumlah_hari']} hari*\n"
        f"📞 No HP     : *{d['no_hp']}*\n"
        f"📍 Antar ke  : *{d['lokasi_antar']}*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 *Total Estimasi: {rupiah(d['total_harga'])}*\n\n"
        f"⚠️ _Harga final dikonfirmasi oleh admin_\n\n"
        f"Apakah data sudah benar?"
    )
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Ya, Konfirmasi!", callback_data="konfirmasi_ya"),
            InlineKeyboardButton("❌ Batalkan", callback_data="konfirmasi_tidak"),
        ]
    ])
    await update.message.reply_text(teks, parse_mode="Markdown", reply_markup=keyboard)
    return KONFIRMASI


async def konfirmasi_pesanan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "konfirmasi_tidak":
        await query.message.reply_text(
            "❌ Pesanan dibatalkan.\nSilakan mulai lagi dari menu utama.",
            reply_markup=keyboard_utama(),
        )
        context.user_data.clear()
        return ConversationHandler.END

    # Buat nomor pesanan unik
    now = datetime.now()
    no_pesanan = f"BR{now.strftime('%d%m%y%H%M%S')}"
    context.user_data["no_pesanan"] = no_pesanan

    d = context.user_data
    k = d["kendaraan"]
    user = query.from_user

    # Notif ke admin
    pesan_admin = (
        f"🔔 *PESANAN BARU MASUK!*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 No Pesanan : `{no_pesanan}`\n"
        f"🆔 User ID    : `{user.id}`\n"
        f"👤 Username   : @{user.username or '-'}\n"
        f"🚗 Kendaraan  : {k['nama']}\n"
        f"👤 Pemesan    : {d['nama_pemesan']}\n"
        f"📅 Mulai      : {d['tgl_mulai']}\n"
        f"📅 Selesai    : {d['tgl_selesai']}\n"
        f"⏳ Durasi     : {d['jumlah_hari']} hari\n"
        f"📞 No HP      : {d['no_hp']}\n"
        f"📍 Antar ke   : {d['lokasi_antar']}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 Total Est  : {rupiah(d['total_harga'])}\n"
        f"📅 Waktu      : {now.strftime('%d/%m/%Y %H:%M:%S')} WITA"
    )

    try:
        if ADMIN_CHAT_ID and ADMIN_CHAT_ID != "MASUKKAN_CHAT_ID_ADMIN":
            await context.bot.send_message(
                chat_id=int(ADMIN_CHAT_ID),
                text=pesan_admin,
                parse_mode="Markdown",
            )
    except Exception as e:
        logger.error(f"Gagal kirim notif admin: {e}")

    # Balas ke user
    wa_link = f"https://wa.me/{NOMOR_WA}?text=Halo+admin,+saya+sudah+pesan+kendaraan.+No+pesanan+saya:+{no_pesanan}"
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 Konfirmasi via WhatsApp", url=wa_link)],
    ])

    await query.message.reply_text(
        f"🎉 *PESANAN BERHASIL DIKIRIM!*\n\n"
        f"📌 No. Pesanan: `{no_pesanan}`\n\n"
        f"✅ Pesanan kamu sudah kami terima!\n"
        f"Admin akan menghubungi kamu dalam *30 menit* untuk konfirmasi dan pembayaran.\n\n"
        f"📞 Atau klik tombol di bawah untuk konfirmasi langsung via WhatsApp 👇",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )

    await query.message.reply_text(
        "Ada yang bisa kami bantu lagi? 😊",
        reply_markup=keyboard_utama(),
    )

    context.user_data.clear()
    return ConversationHandler.END


async def batalkan_pemesanan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Batalkan proses pemesanan kapan saja dengan /batal"""
    context.user_data.clear()
    await update.message.reply_text(
        "❌ Proses pemesanan dibatalkan.\nKamu bisa mulai lagi kapan saja!",
        reply_markup=keyboard_utama(),
    )
    return ConversationHandler.END


# ═══════════════════════════════════════════════
#  CEK PESANAN TERAKHIR
# ═══════════════════════════════════════════════

async def cek_pesanan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 *CEK STATUS PESANAN*\n\n"
        "Untuk cek status pesanan kamu, silakan hubungi admin dengan menyebutkan *No. Pesanan* kamu.\n\n"
        f"💬 WhatsApp: +{NOMOR_WA}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("💬 Chat Admin Sekarang", url=f"https://wa.me/{NOMOR_WA}")]
        ]),
    )


# ═══════════════════════════════════════════════
#  FALLBACK - Pesan tidak dikenal
# ═══════════════════════════════════════════════

async def pesan_tidak_dikenal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Maaf, saya tidak mengerti pesan kamu.\n\n"
        "Silakan gunakan tombol menu di bawah ini 👇",
        reply_markup=keyboard_utama(),
    )


# ═══════════════════════════════════════════════
#  MAIN - JALANKAN BOT
# ═══════════════════════════════════════════════

def main():
    if TOKEN == "MASUKKAN_TOKEN_BOT_KAMU_DISINI":
        print("❌ ERROR: Isi TOKEN bot kamu di bot.py atau set env variable TELEGRAM_TOKEN")
        return

    print(f"🤖 Bot {NAMA_RENTAL} sedang berjalan...")
    print(f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("✅ Tekan CTRL+C untuk menghentikan.\n")

    app = Application.builder().token(TOKEN).build()

    # ConversationHandler untuk alur pemesanan motor
    conv_motor = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^🏍️ Sewa Motor$"), tampil_daftar_motor)],
        states={
            PILIH_KENDARAAN:      [CallbackQueryHandler(pilih_kendaraan_callback)],
            INPUT_NAMA:           [MessageHandler(filters.TEXT & ~filters.COMMAND, input_nama)],
            INPUT_TANGGAL_MULAI:  [MessageHandler(filters.TEXT & ~filters.COMMAND, input_tanggal_mulai)],
            INPUT_TANGGAL_SELESAI:[MessageHandler(filters.TEXT & ~filters.COMMAND, input_tanggal_selesai)],
            INPUT_NO_HP:          [MessageHandler(filters.TEXT & ~filters.COMMAND, input_no_hp)],
            INPUT_LOKASI_ANTAR:   [MessageHandler(filters.TEXT & ~filters.COMMAND, input_lokasi_antar)],
            KONFIRMASI:           [CallbackQueryHandler(konfirmasi_pesanan)],
        },
        fallbacks=[CommandHandler("batal", batalkan_pemesanan)],
        allow_reentry=True,
    )

    # ConversationHandler untuk alur pemesanan mobil
    conv_mobil = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^🚗 Sewa Mobil$"), tampil_daftar_mobil)],
        states={
            PILIH_KENDARAAN:      [CallbackQueryHandler(pilih_kendaraan_callback)],
            INPUT_NAMA:           [MessageHandler(filters.TEXT & ~filters.COMMAND, input_nama)],
            INPUT_TANGGAL_MULAI:  [MessageHandler(filters.TEXT & ~filters.COMMAND, input_tanggal_mulai)],
            INPUT_TANGGAL_SELESAI:[MessageHandler(filters.TEXT & ~filters.COMMAND, input_tanggal_selesai)],
            INPUT_NO_HP:          [MessageHandler(filters.TEXT & ~filters.COMMAND, input_no_hp)],
            INPUT_LOKASI_ANTAR:   [MessageHandler(filters.TEXT & ~filters.COMMAND, input_lokasi_antar)],
            KONFIRMASI:           [CallbackQueryHandler(konfirmasi_pesanan)],
        },
        fallbacks=[CommandHandler("batal", batalkan_pemesanan)],
        allow_reentry=True,
    )

    # Daftarkan semua handler
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("batal", batalkan_pemesanan))
    app.add_handler(conv_motor)
    app.add_handler(conv_mobil)
    app.add_handler(MessageHandler(filters.Regex("^📍 Lokasi & Kontak$"), lokasi_kontak))
    app.add_handler(MessageHandler(filters.Regex("^❓ FAQ$"), faq))
    app.add_handler(MessageHandler(filters.Regex("^💬 Hubungi Admin$"), hubungi_admin))
    app.add_handler(MessageHandler(filters.Regex("^📋 Cek Pesanan$"), cek_pesanan))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, pesan_tidak_dikenal))

    # Jalankan bot (polling)
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
