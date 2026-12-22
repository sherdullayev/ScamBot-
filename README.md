# `@uzscambase` Telegram Boti

`@uzscambase` loyihasi uchun avtomatlashtirilgan **Qora ro'yxat (bot interfeysida), Tekshiruv (Search + Inline), Reseller/Garant/Admin profillari, Oy va Yil Nominatsiyalari hamda Apellyatsiya** tizimi.

## Asosiy Imkoniyatlar
- **📋 Qora ro'yxat (Bot interfeysida):** Tasdiqlangan qora ro'yxat kanalga tashlanmaydi — to'g'ridan-to'g'ri bot ichida filtrlash (`Hammasi`, `Scam`, `Muammoli`, `Hal qilingan`), sahifalash va dalillarni ko'rish imkoniyati bilan ishlaydi. Karta va telefon raqamlari xavfsizlik uchun yashirilgan (`9860 ******** 9012`, `+998 *** ** 4567`) holda ko'rsatiladi.
- **🔍 Tekshirish (Baza) + Inline rejim:** `@username`, Telegram ID, forward qilingan xabar, telefon yoki karta raqam bo'yicha tezkor tekshirish.
- **🚨 Shikoyat yuborish:** Dalillar (rasm/video/hujjat) bilan ariza yuborish, admin guruhida dublikat ogohlantirishi bilan ko'rib chiqish va tasdiqlangach bot bazasiga qo'shish.
- **🛡 Reseller / Garant / Admin profillari:** Kamida `50+` savdo dalillari bilan Reseller/Garant maqomiga ariza topshirish va yangi savdolarni qo'shib reytingni oshirish.
- **🏆 Oy va Yil Nominatsiyalari:** Adminlar yaratadigan nominatsiyalarda kanal obunachilari ovoz beradi (1 foydalanuvchi = 1 ovoz), natijalar kanalga chiqariladi.
- **⚖️ Apellyatsiya:** Qora ro'yxatdagi muammo hal qilinganida dalillar bilan murojaat qilish va `#halqilindi` statusiga o'tkazish.
- **⚙️ Admin Panel (`/admin`):** Statistika, majburiy obunani yoqish/o'chirish, broadcast (barchaga xabar yuborish), ban/unban, moderatorlar va nominatsiyalar boshqaruvi.

## Ishga Tushirish

1. Virtual muhit yarating va kutubxonalarni o'rnating:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. `.env.example` dan `.env` fayl yarating va ma'lumotlarni to'ldiring:
   ```powershell
   Copy-Item .env.example .env
   ```
   `.env` ichida:
   - `BOT_TOKEN` — `@BotFather` dan olingan token
   - `CHANNEL_ID` — `@uzscambase` (majburiy obuna va reseller/nominatsiya e'lonlari uchun bot kanalda **Admin** bo'lishi kerak)
   - `ADMIN_GROUP_ID` — arizalar kelib tushadigan adminlar guruhi ID si (bot guruhda bo'lishi kerak)
   - `SUPER_ADMIN_IDS` — o'zingizning Telegram ID raqamingiz
   - Inline rejim ishlashi uchun `@BotFather` da `/setinline` ni yoqing.

3. Botni ishga tushiring:
   ```powershell
   python bot.py
   ```

## Linux VPS (Oracle Cloud Always Free / Ubuntu) ga 24/7 o'rnatish

1. Loyihani serverga ko'chiring (masalan `/opt/ScamBot` ga) va `.env` faylini birga joylang.
2. O'rnatish skriptini ishga tushiring:
   ```bash
   chmod +x deploy/setup_vps.sh
   ./deploy/setup_vps.sh /opt/ScamBot
   ```
3. Holat va loglarni tekshiring:
   ```bash
   sudo systemctl status scambot
   sudo journalctl -u scambot -f
   ```
4. Botni yangilagandan so'ng qayta ishga tushirish:
   ```bash
   sudo systemctl restart scambot
   ```
   > **Maslahat:** Ma'lumotlar bazasi (`data/scambot.db`) ni vaqti-vaqti bilan zaxira nusxa (backup) qilib turing.

## Kartasiz 100% Tekin Hosting: Neon (PostgreSQL) + Render yoki Koyeb

1. **Neon.tech (Bepul PostgreSQL baza):**
   - `neon.tech` da GitHub bilan kiring (karta so'ramaydi).
   - Yangi loyiha yarating va `postgresql://...` ko'rinishidagi **Connection String** ni nusxalang — bu `DATABASE_URL` bo'ladi.
2. **GitHub ga yuklash:**
   - Loyihani shaxsiy (Private) GitHub repozitoriyasiga joylang (`.env` fayli `.gitignore` tufayli yuklanmaydi).
3. **Render.com (yoki Koyeb.com) da ishga tushirish:**
   - `render.com` ga GitHub bilan kiring -> **New Web Service** (yoki **Blueprint** `render.yaml` orqali).
   - Start command: `python bot.py`, Health Check Path: `/health`.
   - **Environment Variables** ga kiriting:
     - `BOT_TOKEN`
     - `DATABASE_URL` (Neon dan olingan havola)
     - `CHANNEL_ID=@uzscambase`
     - `CHANNEL_URL=https://t.me/uzscambase`
     - `ADMIN_GROUP_ID=-1003836529970`
     - `SUPER_ADMIN_IDS=5930382549`
     - `WEBHOOK_SECRET` (istalgan maxfiy matn)
     - *(Koyeb ishlatsangiz, qo'shimcha ravishda `WEBHOOK_BASE_URL=https://sizning-domeningiz.koyeb.app` ni ham qo'shing; Render da `RENDER_EXTERNAL_URL` avtomatik olinadi).*
