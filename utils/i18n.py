from typing import Any

LANGUAGES: dict[str, str] = {
    "uz": "🇺🇿 O'zbekcha",
    "en": "🇬🇧 English",
    "ru": "🇷🇺 Русский",
    "ar": "🇸🇦 العربية",
    "de": "🇩🇪 Deutsch",
    "tg": "🇹🇯 Тоҷикӣ",
    "zh": "🇨🇳 中文",
    "tr": "🇹🇷 Türkçe",
}

DEFAULT_LANG = "uz"

TEXTS: dict[str, dict[str, str]] = {
    "uz": {
        "btn_search": "🔍 Tekshirish (Baza)",
        "btn_blacklist": "📋 Qora ro'yxat",
        "btn_report": "🚨 Shikoyat yuborish",
        "btn_profiles": "🛡 Reseller / Admin profillari",
        "btn_nominations": "🏆 Nominatsiyalar (Oy / Yil)",
        "btn_appeal": "⚖️ Apellyatsiya",
        "btn_help": "ℹ️ Qoidalar va Yordam",
        "btn_lang": "🌐 Til / Language",
        "btn_admin_panel": "⚙️ Admin Panel",
        "btn_cancel": "❌ Bekor qilish",
        "btn_skip": "⏭ O'tkazib yuborish",
        "btn_done": "✅ Tayyor, davom etish",
        "choose_lang": "🌐 <b>Kerakli tilni tanlang:</b>",
        "lang_saved": "✅ Til o'zgartirildi: <b>{lang_name}</b>",
        "welcome": (
            "🛡 <b>@uzscambase — Rasmiy Tekshiruv va Qora Ro'yxat Boti</b>\n\n"
            "Bu bot orqali siz:\n"
            "• 🔍 Savdodan oldin shaxsni (ID, @username, karta, telefon) tekshirishingiz\n"
            "• 📋 Botning o'zida Qora ro'yxatni jonli ko'rib borishingiz\n"
            "• 🚨 Firibgar yoki muammoli shaxslar ustidan dalillar bilan shikoyat yuborishingiz\n"
            "• 🛡 50+ savdo bilan tasdiqlangan Reseller/Garant profili olishingiz\n"
            "• 🏆 Oy va yil nominatsiyalarida ovoz berishingiz\n"
            "• ⚖️ Qora ro'yxat bo'yicha apellyatsiya topshirishingiz mumkin.\n\n"
            "📊 <b>Baza holati:</b> {bl_count} ta qora ro'yxat | {prof_count} ta tasdiqlangan profil\n\n"
            "Kerakli bo'limni tanlang 👇"
        ),
        "help": (
            "ℹ️ <b>@uzscambase Qoidalari va Yordam</b>\n\n"
            "1️⃣ <b>Tekshiruv va Qora ro'yxat:</b> Xavfsizlik uchun karta va telefon raqamlari yashirilgan holda ko'rsatiladi, lekin qidiruvda to'liq raqam bo'yicha ham topiladi.\n"
            "2️⃣ <b>Shikoyat yuborish:</b> Faqat haqiqiy dalillar (chek, skrinshot) bilan ariza yuboring.\n"
            "3️⃣ <b>Reseller profili:</b> Kamida <b>{min_trades}+</b> savdo dalillarini taqdim etish zarur.\n"
            "4️⃣ <b>Apellyatsiya:</b> Muammo hal qilingan bo'lsa, kelishuv dalillari bilan apellyatsiya yuboring.\n"
            "5️⃣ <b>Tilni o'zgartirish:</b> /lang buyrug'i yoki 🌐 tugmasi orqali.\n\n"
            "📢 Rasmiy kanal: {channel_url}"
        ),
        "cancelled": "❌ Jarayon bekor qilindi.",
        "cancelled_short": "Bekor qilindi",
        "not_subscribed": "❌ Hali kanalga obuna bo'lmagansiz!",
        "subscribed_ok": "✅ Obuna tasdiqlandi!",
        "subscribed_welcome": "✅ Obunangiz tasdiqlandi! Endi botning barcha imkoniyatlaridan foydalanishingiz mumkin.",
        "not_found": "ℹ️ Ushbu yozuv topilmadi yoki bazadan o'chirilgan.",
        "report_category": "🚨 <b>Shikoyat toifasini tanlang:</b>",
    },
    "en": {
        "btn_search": "🔍 Search (Database)",
        "btn_blacklist": "📋 Blacklist",
        "btn_report": "🚨 Submit Report",
        "btn_profiles": "🛡 Reseller / Admin Profiles",
        "btn_nominations": "🏆 Nominations (Month / Year)",
        "btn_appeal": "⚖️ Appeal",
        "btn_help": "ℹ️ Rules & Help",
        "btn_lang": "🌐 Language",
        "btn_admin_panel": "⚙️ Admin Panel",
        "btn_cancel": "❌ Cancel",
        "btn_skip": "⏭ Skip",
        "btn_done": "✅ Done, continue",
        "choose_lang": "🌐 <b>Please select your language:</b>",
        "lang_saved": "✅ Language updated: <b>{lang_name}</b>",
        "welcome": (
            "🛡 <b>@uzscambase — Official Verification & Blacklist Bot</b>\n\n"
            "With this bot you can:\n"
            "• 🔍 Check a person (ID, @username, card, phone) before trading\n"
            "• 📋 Browse the live Blacklist right inside the bot\n"
            "• 🚨 Report scammers with proof and screenshots\n"
            "• 🛡 Get a verified Reseller/Escrow profile with 50+ trades\n"
            "• 🏆 Vote in monthly and yearly nominations\n"
            "• ⚖️ Submit an appeal for a blacklist entry.\n\n"
            "📊 <b>Database:</b> {bl_count} blacklisted | {prof_count} verified profiles\n\n"
            "Choose a section below 👇"
        ),
        "help": (
            "ℹ️ <b>@uzscambase Rules & Help</b>\n\n"
            "1️⃣ <b>Search & Blacklist:</b> Sensitive numbers are masked for safety, but searchable by full number.\n"
            "2️⃣ <b>Reports:</b> Only submit real evidence (receipts, chat screenshots).\n"
            "3️⃣ <b>Reseller Profile:</b> Requires at least <b>{min_trades}+</b> verified trades.\n"
            "4️⃣ <b>Appeals:</b> If an issue is resolved, submit an appeal with proof.\n"
            "5️⃣ <b>Language:</b> Use /lang or the 🌐 button anytime.\n\n"
            "📢 Official channel: {channel_url}"
        ),
        "cancelled": "❌ Action cancelled.",
        "cancelled_short": "Cancelled",
        "not_subscribed": "❌ You haven't subscribed to the channel yet!",
        "subscribed_ok": "✅ Subscription confirmed!",
        "subscribed_welcome": "✅ Subscription confirmed! You can now use all features of the bot.",
        "not_found": "ℹ️ Entry not found or removed from the database.",
        "report_category": "🚨 <b>Select report category:</b>",
    },
    "ru": {
        "btn_search": "🔍 Проверить (База)",
        "btn_blacklist": "📋 Чёрный список",
        "btn_report": "🚨 Подать жалобу",
        "btn_profiles": "🛡 Профили Reseller / Admin",
        "btn_nominations": "🏆 Номинации (Месяц / Год)",
        "btn_appeal": "⚖️ Апелляция",
        "btn_help": "ℹ️ Правила и помощь",
        "btn_lang": "🌐 Язык / Language",
        "btn_admin_panel": "⚙️ Админ-панель",
        "btn_cancel": "❌ Отмена",
        "btn_skip": "⏭ Пропустить",
        "btn_done": "✅ Готово, продолжить",
        "choose_lang": "🌐 <b>Выберите язык:</b>",
        "lang_saved": "✅ Язык изменён: <b>{lang_name}</b>",
        "welcome": (
            "🛡 <b>@uzscambase — Официальный бот проверки и чёрного списка</b>\n\n"
            "С помощью этого бота вы можете:\n"
            "• 🔍 Проверить человека (ID, @username, карта, телефон) перед сделкой\n"
            "• 📋 Просматривать чёрный список прямо в боте\n"
            "• 🚨 Подать жалобу на мошенников с доказательствами\n"
            "• 🛡 Получить проверенный профиль Reseller/Гаранта (50+ сделок)\n"
            "• 🏆 Голосовать в номинациях месяца и года\n"
            "• ⚖️ Подать апелляцию по записи в чёрном списке.\n\n"
            "📊 <b>База данных:</b> {bl_count} в ЧС | {prof_count} проверенных профилей\n\n"
            "Выберите нужный раздел 👇"
        ),
        "help": (
            "ℹ️ <b>Правила и помощь @uzscambase</b>\n\n"
            "1️⃣ <b>Проверка и ЧС:</b> Номера карт и телефонов скрыты для безопасности, но ищутся по полному номеру.\n"
            "2️⃣ <b>Жалобы:</b> Отправляйте только реальные доказательства (чеки, скриншоты).\n"
            "3️⃣ <b>Профиль Reseller:</b> Требуется минимум <b>{min_trades}+</b> подтверждённых сделок.\n"
            "4️⃣ <b>Апелляция:</b> Если проблема решена, подайте апелляцию с доказательствами.\n"
            "5️⃣ <b>Смена языка:</b> Команда /lang или кнопка 🌐.\n\n"
            "📢 Официальный канал: {channel_url}"
        ),
        "cancelled": "❌ Действие отменено.",
        "cancelled_short": "Отменено",
        "not_subscribed": "❌ Вы ещё не подписались на канал!",
        "subscribed_ok": "✅ Подписка подтверждена!",
        "subscribed_welcome": "✅ Подписка подтверждена! Теперь вам доступны все функции бота.",
        "not_found": "ℹ️ Запись не найдена или удалена из базы.",
        "report_category": "🚨 <b>Выберите категорию жалобы:</b>",
    },
    "ar": {
        "btn_search": "🔍 بحث (القاعدة)",
        "btn_blacklist": "📋 القائمة السوداء",
        "btn_report": "🚨 إرسال بلاغ",
        "btn_profiles": "🛡 ملفات البائعين / المشرفين",
        "btn_nominations": "🏆 الترشيحات (شهر / سنة)",
        "btn_appeal": "⚖️ استئناف",
        "btn_help": "ℹ️ القواعد والمساعدة",
        "btn_lang": "🌐 اللغة / Language",
        "btn_admin_panel": "⚙️ لوحة المشرف",
        "btn_cancel": "❌ إلغاء",
        "btn_skip": "⏭ تخطي",
        "btn_done": "✅ تم، متابعة",
        "choose_lang": "🌐 <b>اختر لغتك:</b>",
        "lang_saved": "✅ تم تغيير اللغة: <b>{lang_name}</b>",
        "welcome": (
            "🛡 <b>@uzscambase — بوت التحقق والقائمة السوداء الرسمي</b>\n\n"
            "يمكنك عبر هذا البوت:\n"
            "• 🔍 التحقق من الشخص (ID، اسم المستخدم، بطاقة، هاتف) قبل التعامل\n"
            "• 📋 تصفح القائمة السوداء مباشرة داخل البوت\n"
            "• 🚨 الإبلاغ عن المحتالين مع الأدلة\n"
            "• 🛡 الحصول على ملف موثق مع أكثر من 50 صفقة\n"
            "• 🏆 التصويت في ترشيحات الشهر والسنة\n"
            "• ⚖️ تقديم استئناف لإزالة سجل.\n\n"
            "📊 <b>حالة القاعدة:</b> {bl_count} في القائمة السوداء | {prof_count} ملف موثق\n\n"
            "اختر القسم المطلوب 👇"
        ),
        "help": (
            "ℹ️ <b>قواعد ومساعدة @uzscambase</b>\n\n"
            "1️⃣ <b>البحث:</b> يتم إخفاء الأرقام الحساسة للحماية ويمكن البحث بالرقم الكامل.\n"
            "2️⃣ <b>البلاغات:</b> أرسل فقط أدلة حقيقية (إيصالات ولقطات شاشة).\n"
            "3️⃣ <b>ملف البائع:</b> يتطلب <b>{min_trades}+</b> صفقة موثقة على الأقل.\n"
            "4️⃣ <b>الاستئناف:</b> إذا تم حل المشكلة، أرسل استئنافاً مع الأدلة.\n"
            "5️⃣ <b>اللغة:</b> عبر الأمر /lang أو زر 🌐.\n\n"
            "📢 القناة الرسمية: {channel_url}"
        ),
        "cancelled": "❌ تم إلغاء العملية.",
        "cancelled_short": "تم الإلغاء",
        "not_subscribed": "❌ لم تشترك في القناة بعد!",
        "subscribed_ok": "✅ تم تأكيد الاشتراك!",
        "subscribed_welcome": "✅ تم تأكيد اشتراكك! يمكنك الآن استخدام جميع ميزات البوت.",
        "not_found": "ℹ️ لم يتم العثور على السجل.",
        "report_category": "🚨 <b>اختر فئة البلاغ:</b>",
    },
    "de": {
        "btn_search": "🔍 Prüfen (Datenbank)",
        "btn_blacklist": "📋 Blacklist",
        "btn_report": "🚨 Meldung senden",
        "btn_profiles": "🛡 Reseller / Admin Profile",
        "btn_nominations": "🏆 Nominierungen (Monat / Jahr)",
        "btn_appeal": "⚖️ Einspruch",
        "btn_help": "ℹ️ Regeln & Hilfe",
        "btn_lang": "🌐 Sprache / Language",
        "btn_admin_panel": "⚙️ Admin-Panel",
        "btn_cancel": "❌ Abbrechen",
        "btn_skip": "⏭ Überspringen",
        "btn_done": "✅ Fertig, weiter",
        "choose_lang": "🌐 <b>Bitte wählen Sie Ihre Sprache:</b>",
        "lang_saved": "✅ Sprache geändert: <b>{lang_name}</b>",
        "welcome": (
            "🛡 <b>@uzscambase — Offizieller Prüf- & Blacklist-Bot</b>\n\n"
            "Mit diesem Bot können Sie:\n"
            "• 🔍 Personen (ID, @username, Karte, Telefon) vor dem Handel prüfen\n"
            "• 📋 Die aktuelle Blacklist direkt im Bot durchsuchen\n"
            "• 🚨 Betrüger mit Beweisen melden\n"
            "• 🛡 Ein verifiziertes Reseller-Profil (50+ Trades) erhalten\n"
            "• 🏆 In Monats- und Jahresnominierungen abstimmen\n"
            "• ⚖️ Einspruch gegen einen Eintrag einlegen.\n\n"
            "📊 <b>Datenbank:</b> {bl_count} Einträge | {prof_count} verifizierte Profile\n\n"
            "Wählen Sie einen Bereich 👇"
        ),
        "help": (
            "ℹ️ <b>@uzscambase Regeln & Hilfe</b>\n\n"
            "1️⃣ <b>Suche:</b> Sensible Nummern werden maskiert angezeigt, sind aber vollständig suchbar.\n"
            "2️⃣ <b>Meldungen:</b> Bitte nur echte Beweise (Belege, Screenshots) senden.\n"
            "3️⃣ <b>Reseller-Profil:</b> Mindestens <b>{min_trades}+</b> verifizierte Trades erforderlich.\n"
            "4️⃣ <b>Einspruch:</b> Bei gelöstem Problem bitte mit Nachweisen einreichen.\n"
            "5️⃣ <b>Sprache:</b> Über /lang oder die 🌐 Taste ändern.\n\n"
            "📢 Offizieller Kanal: {channel_url}"
        ),
        "cancelled": "❌ Vorgang abgebrochen.",
        "cancelled_short": "Abgebrochen",
        "not_subscribed": "❌ Sie haben den Kanal noch nicht abonniert!",
        "subscribed_ok": "✅ Abo bestätigt!",
        "subscribed_welcome": "✅ Abo bestätigt! Sie können nun alle Funktionen nutzen.",
        "not_found": "ℹ️ Eintrag nicht gefunden oder gelöscht.",
        "report_category": "🚨 <b>Wählen Sie die Kategorie:</b>",
    },
    "tg": {
        "btn_search": "🔍 Санҷиш (База)",
        "btn_blacklist": "📋 Рӯйхати сиёҳ",
        "btn_report": "🚨 Шикоят фиристодан",
        "btn_profiles": "🛡 Профилҳои Reseller / Admin",
        "btn_nominations": "🏆 Номинатсияҳо (Моҳ / Сол)",
        "btn_appeal": "⚖️ Апеллятсия",
        "btn_help": "ℹ️ Қоидаҳо ва Ёрӣ",
        "btn_lang": "🌐 Забон / Language",
        "btn_admin_panel": "⚙️ Панели админ",
        "btn_cancel": "❌ Бекор кардан",
        "btn_skip": "⏭ Гузарондан",
        "btn_done": "✅ Тайёр, давом додан",
        "choose_lang": "🌐 <b>Забони лозимиро интихоб кунед:</b>",
        "lang_saved": "✅ Забон иваз шуд: <b>{lang_name}</b>",
        "welcome": (
            "🛡 <b>@uzscambase — Боти расмии санҷиш ва рӯйхати сиёҳ</b>\n\n"
            "Тавассути ин бот шумо метавонед:\n"
            "• 🔍 Пеш аз савдо шахсро (ID, @username, корт, телефон) санҷед\n"
            "• 📋 Рӯйхати сиёҳро мустақиман дар бот бинед\n"
            "• 🚨 Бо далелҳо дар бораи қаллобон шикоят фиристед\n"
            "• 🛡 Профили тасдиқшудаи Reseller/Гарант гиред (50+ савдо)\n"
            "• 🏆 Дар номинатсияҳои моҳу сол овоз диҳед\n"
            "• ⚖️ Апеллятсия пешниҳод кунед.\n\n"
            "📊 <b>Ҳолати база:</b> {bl_count} дар рӯйхати сиёҳ | {prof_count} профили тасдиқшуда\n\n"
            "Бахши лозимиро интихоб кунед 👇"
        ),
        "help": (
            "ℹ️ <b>Қоидаҳо ва ёрии @uzscambase</b>\n\n"
            "1️⃣ <b>Санҷиш:</b> Рақамҳои ҳассос барои бехатарӣ пинҳон карда мешаванд.\n"
            "2️⃣ <b>Шикоят:</b> Танҳо далелҳои воқеӣ (чек, скриншот) фиристед.\n"
            "3️⃣ <b>Профили Reseller:</b> Ҳадди ақал <b>{min_trades}+</b> савдо лозим аст.\n"
            "4️⃣ <b>Апеллятсия:</b> Агар мушкил ҳал шуда бошад, бо далел фиристед.\n"
            "5️⃣ <b>Забон:</b> Тавассути /lang ё тугмаи 🌐.\n\n"
            "📢 Канали расмӣ: {channel_url}"
        ),
        "cancelled": "❌ Амал бекор карда шуд.",
        "cancelled_short": "Бекор шуд",
        "not_subscribed": "❌ Шумо ҳанӯз ба канал обуна нашудаед!",
        "subscribed_ok": "✅ Обуна тасдиқ шуд!",
        "subscribed_welcome": "✅ Обуна тасдиқ шуд! Акнун метавонед аз ҳамаи имкониятҳои бот истифода баред.",
        "not_found": "ℹ️ Сабт ёфт нашуд.",
        "report_category": "🚨 <b>Категорияи шикоятро интихоб кунед:</b>",
    },
    "zh": {
        "btn_search": "🔍 查询（数据库）",
        "btn_blacklist": "📋 黑名单",
        "btn_report": "🚨 提交举报",
        "btn_profiles": "🛡 认证卖家 / 担保",
        "btn_nominations": "🏆 评选（月度 / 年度）",
        "btn_appeal": "⚖️ 申诉",
        "btn_help": "ℹ️ 规则与帮助",
        "btn_lang": "🌐 语言 / Language",
        "btn_admin_panel": "⚙️ 管理面板",
        "btn_cancel": "❌ 取消",
        "btn_skip": "⏭ 跳过",
        "btn_done": "✅ 完成，继续",
        "choose_lang": "🌐 <b>请选择您的语言：</b>",
        "lang_saved": "✅ 语言已切换为：<b>{lang_name}</b>",
        "welcome": (
            "🛡 <b>@uzscambase — 官方查询与黑名单机器人</b>\n\n"
            "通过本机器人您可以：\n"
            "• 🔍 交易前查询对方（ID、@用户名、银行卡、电话）\n"
            "• 📋 直接在机器人内浏览实时黑名单\n"
            "• 🚨 提交带证据的诈骗举报\n"
            "• 🛡 申请 50+ 笔交易认证的卖家/担保资料\n"
            "• 🏆 参与月度与年度评选投票\n"
            "• ⚖️ 提交黑名单申诉。\n\n"
            "📊 <b>数据库状态：</b> {bl_count} 条黑名单 | {prof_count} 个认证资料\n\n"
            "请选择功能 👇"
        ),
        "help": (
            "ℹ️ <b>@uzscambase 规则与帮助</b>\n\n"
            "1️⃣ <b>查询：</b> 敏感号码会脱敏显示，但支持完整号码搜索。\n"
            "2️⃣ <b>举报：</b> 请仅提交真实证据（转账凭证、聊天截图）。\n"
            "3️⃣ <b>认证资料：</b> 至少需要 <b>{min_trades}+</b> 笔已核实交易。\n"
            "4️⃣ <b>申诉：</b> 如问题已解决，请附凭证提交申诉。\n"
            "5️⃣ <b>切换语言：</b> 使用 /lang 或点击 🌐 按钮。\n\n"
            "📢 官方频道：{channel_url}"
        ),
        "cancelled": "❌ 操作已取消。",
        "cancelled_short": "已取消",
        "not_subscribed": "❌ 您尚未订阅频道！",
        "subscribed_ok": "✅ 订阅已确认！",
        "subscribed_welcome": "✅ 订阅已确认！现在可以使用全部功能。",
        "not_found": "ℹ️ 未找到该记录或已被删除。",
        "report_category": "🚨 <b>请选择举报类型：</b>",
    },
    "tr": {
        "btn_search": "🔍 Sorgula (Veritabanı)",
        "btn_blacklist": "📋 Kara Liste",
        "btn_report": "🚨 Şikayet Gönder",
        "btn_profiles": "🛡 Reseller / Admin Profilleri",
        "btn_nominations": "🏆 Adaylıklar (Ay / Yıl)",
        "btn_appeal": "⚖️ İtiraz",
        "btn_help": "ℹ️ Kurallar ve Yardım",
        "btn_lang": "🌐 Dil / Language",
        "btn_admin_panel": "⚙️ Admin Paneli",
        "btn_cancel": "❌ İptal",
        "btn_skip": "⏭ Atla",
        "btn_done": "✅ Tamam, devam et",
        "choose_lang": "🌐 <b>Lütfen dilinizi seçin:</b>",
        "lang_saved": "✅ Dil değiştirildi: <b>{lang_name}</b>",
        "welcome": (
            "🛡 <b>@uzscambase — Resmi Doğrulama ve Kara Liste Botu</b>\n\n"
            "Bu bot ile:\n"
            "• 🔍 Ticaret öncesi kişiyi (ID, @username, kart, telefon) kontrol edebilir\n"
            "• 📋 Kara listeyi doğrudan bot içinde görüntüleyebilir\n"
            "• 🚨 Dolandırıcıları kanıtlarıyla şikayet edebilir\n"
            "• 🛡 50+ işlemle onaylı Reseller/Garantör profili alabilir\n"
            "• 🏆 Aylık ve yıllık adaylıklarda oy kullanabilir\n"
            "• ⚖️ Kara liste kayıtlarına itiraz edebilirsiniz.\n\n"
            "📊 <b>Veritabanı:</b> {bl_count} kara liste | {prof_count} onaylı profil\n\n"
            "Bir bölüm seçin 👇"
        ),
        "help": (
            "ℹ️ <b>@uzscambase Kurallar ve Yardım</b>\n\n"
            "1️⃣ <b>Sorgulama:</b> Hassas numaralar güvenlik için gizlenir ancak tam numarayla aranabilir.\n"
            "2️⃣ <b>Şikayetler:</b> Yalnızca gerçek kanıtlar (dekont, ekran görüntüsü) gönderin.\n"
            "3️⃣ <b>Reseller Profili:</b> En az <b>{min_trades}+</b> doğrulanmış işlem gerekir.\n"
            "4️⃣ <b>İtiraz:</b> Sorun çözüldüyse kanıtlarıyla itiraz gönderin.\n"
            "5️⃣ <b>Dil değiştirme:</b> /lang komutu veya 🌐 butonu ile.\n\n"
            "📢 Resmi kanal: {channel_url}"
        ),
        "cancelled": "❌ İşlem iptal edildi.",
        "cancelled_short": "İptal edildi",
        "not_subscribed": "❌ Henüz kanala abone olmadınız!",
        "subscribed_ok": "✅ Abonelik onaylandı!",
        "subscribed_welcome": "✅ Aboneliğiniz onaylandı! Artık botun tüm özelliklerini kullanabilirsiniz.",
        "not_found": "ℹ️ Kayıt bulunamadı veya silindi.",
        "report_category": "🚨 <b>Şikayet kategorisini seçin:</b>",
    },
}


def t(lang: str | None, key: str, **kwargs: Any) -> str:
    code = lang if lang in TEXTS else DEFAULT_LANG
    template = TEXTS[code].get(key) or TEXTS[DEFAULT_LANG].get(key, key)
    if kwargs:
        return template.format(**kwargs)
    return template


def all_btn_texts(key: str) -> set[str]:
    return {data[key] for data in TEXTS.values() if key in data}
