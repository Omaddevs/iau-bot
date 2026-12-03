# Universitet murojaatlar boti

Talabalar, xodimlar va ota-onalar uchun shikoyat va takliflar boti (🇺🇿 / 🇷🇺 / 🇬🇧).
Texnologiyalar: Python 3.11+, aiogram 3, SQLite.

## Ishga tushirish

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # so'ng BOT_TOKEN va SUPER_ADMIN_IDS ni to'ldiring
python bot.py
```

## Imkoniyatlar

**Foydalanuvchi uchun**
- 3 til: o'zbek, rus, ingliz (istalgan vaqtda almashtirish mumkin)
- 📝 Shikoyat yuborish va 💡 Taklif yuborish: kategoriya, keyin anonim yoki ism bilan (F.I.Sh, telefon, fakultet), matn yoki rasm/video/hujjat, oldindan ko'rish, so'ng yuborish
- 📋 Mening murojaatlarim: holat va ma'muriyat javoblari
- Holat o'zgarganda va javob kelganda bildirishnoma
- Murojaat yakunlanganda xizmatni 1–5 ⭐ bilan baholash
- Spamdan himoya: 24 soatda `DAILY_LIMIT` tagacha murojaat

**Admin uchun** (`/admin` yoki «🛠 Admin panel»)
- Har bir yangi murojaat barcha adminlarga chiroyli kartochka ko'rinishida keladi
- Holatlar: 🆕 Qabul qilindi → 👀 Ko'rib chiqilmoqda → ⚙️ Jarayonda → ✅ Yakunlandi / 🚫 Rad etildi
- Holat o'zgarsa, kartochka barcha adminlarda avtomatik yangilanadi
- ✍️ Javob yozish: javob foydalanuvchiga uning tilidagi shablon bilan boradi
- 📜 Tarix: kim, qachon, nima qilgani
- 📥 Yangi / 📂 barcha murojaatlar: filtr va sahifalash
- 🔎 Murojaatni ID bo'yicha qidirish
- 📊 Statistika: turlar, holatlar, kategoriyalar, davrlar, o'rtacha hal qilish vaqti, o'rtacha baho
- 👥 Adminlar: qo'shish (ID yoki forward orqali) va o'chirish. Buni faqat bosh admin qila oladi
- 📢 Barcha foydalanuvchilarga xabar yuborish
- 📤 **Excel eksport filtrlar bilan.** Tur, holat, kategoriya, davr (bugun, kecha, 7 yoki 30 kun, shu yoki o'tgan oy, shu yil, ixtiyoriy sana oralig'i) va anonimlik bo'yicha filtrlanadi. Panel filtrga mos murojaatlar sonini darhol ko'rsatadi. Fayldagi varaqlar:
  - **Umumiy statistika**: asosiy ko'rsatkichlar; holat, kategoriya, oylar va fakultetlar bo'yicha jadvallar va 3 ta diagramma
  - **Barcha murojaatlar**, **Shikoyatlar**, **Takliflar**: Excel jadvallari, ularda saralash va filtrlash ishlaydi. Holatlar rangli, sanalar Excel sana formatida
  - **Javoblar tarixi**: kim, qachon, qaysi holatni qo'ygani yoki qanday javob yozgani

Anonim murojaatlarda yuboruvchining ma'lumotlari adminlarga ko'rsatilmaydi va Excelga ham yozilmaydi.

## Tuzilma

```
bot.py                 ishga tushirish
app/config.py          .env sozlamalari
app/db.py              SQLite
app/texts.py           3 tildagi matnlar
app/keyboards.py       tugmalar
app/services.py        kartochkalar va bildirishnomalar
app/handlers/user.py   start, til, mening murojaatlarim, baholash
app/handlers/appeal.py murojaat yuborish jarayoni
app/handlers/admin.py  admin panel
```
