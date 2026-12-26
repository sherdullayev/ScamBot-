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
        "btn_search": "⚡️ Tekshirish (Baza)",
        "btn_blacklist": "🗂 Qora ro'yxat",
        "btn_report": "🔥 Shikoyat yuborish",
        "btn_profiles": "⚜️ Reseller / Adminlar",
        "btn_nominations": "🏆 Nominatsiyalar",
        "btn_appeal": "⚖️ Apellyatsiya",
        "btn_referral": "💎 Referal / Top",
        "btn_help": "✨ Qoidalar va Yordam",
        "btn_contact": "👑 Adminga bog'lanish",
        "btn_lang": "🌐 Til / Language",
        "btn_admin_panel": "👑 Admin Panel",
        "btn_cancel": "✖️ Bekor qilish",
        "btn_skip": "⏭ O'tkazib yuborish",
        "btn_done": "✨ Tayyor, davom etish",
        "choose_lang": "🌐 <b>Avval kerakli tilni tanlang:</b>",
        "lang_saved": "✨ Til tanlandi: <b>{lang_name}</b>",
        "welcome": (
            "👑 <b>@uzscambase — VIP Tekshiruv va Qora Ro'yxat Boti</b>\n\n"
            "Bu bot orqali siz:\n"
            "• ⚡️ Savdodan oldin shaxsni (ID, @username, karta, telefon) tekshirishingiz\n"
            "• 🗂 Botning o'zida Qora ro'yxatni jonli ko'rib borishingiz\n"
            "• 🔥 Firibgar yoki muammoli shaxslar ustidan dalillar bilan shikoyat yuborishingiz\n"
            "• ⚜️ 50+ savdo bilan tasdiqlangan Reseller/Garant profili olishingiz\n"
            "• 🏆 Oy va yil nominatsiyalarida ovoz berishingiz\n"
            "• 💎 Do'stlarni taklif qilib, sovrinli o'rinlar uchun kurashishingiz mumkin.\n\n"
            "📊 <b>Baza holati:</b> {bl_count} ta qora ro'yxat | {prof_count} ta tasdiqlangan profil\n\n"
            "Kerakli bo'limni tanlang ✨"
        ),
        "help": (
            "✨ <b>@uzscambase Qoidalari va Yordam</b>\n\n"
            "1️⃣ <b>Tekshiruv:</b> Xavfsizlik uchun karta va telefon raqamlari yashirilgan holda ko'rsatiladi.\n"
            "2️⃣ <b>Shikoyat:</b> Faqat haqiqiy dalillar (chek, skrinshot) bilan ariza yuboring.\n"
            "3️⃣ <b>Reseller profili:</b> Kamida <b>{min_trades}+</b> savdo dalillarini taqdim etish zarur.\n"
            "4️⃣ <b>Apellyatsiya:</b> Muammo hal qilingan bo'lsa, kelishuv dalillari bilan apellyatsiya yuboring.\n"
            "5️⃣ <b>Til:</b> /lang buyrug'i yoki 🌐 tugmasi orqali.\n\n"
            "📢 Rasmiy kanal: {channel_url}"
        ),
        "referral_info": (
            "💎 <b>Referal dasturi va Top reyting</b>\n\n"
            "🛡 <i>Bot maksimal darajada scam holatlarning oldini olish uchun harakat qilmoqda — siz ham o'z hissangizni qo'shing!</i>\n\n"
            "🏆 <b>Eng ko'p odam qo'shganlar taqdirlanadi:</b>\n"
            "🥇 Top-1: <b>200,000 UZS</b>\n"
            "🥈 Top-2: <b>150,000 UZS</b>\n"
            "🥉 Top-3: <b>100,000 UZS</b>\n\n"
            "🔗 <b>Sizning referal linkingiz:</b>\n<code>{ref_link}</code>\n\n"
            "🎯 <b>Siz qo'shganlar (tasdiqlangan):</b> <b>{ref_count}</b> ta\n"
            "<i>⚠️ Har bir qo'shilgan foydalanuvchi bot aytgan kanal va guruhlarga obuna bo'lishi shart, aks holda referal hisobiga kirmaydi.</i>\n\n"
            "👑 <b>TOP Referallar:</b>\n{leaderboard}"
        ),
        "ref_new_bonus": "💎 Tabriklaymiz! Sizning referal linkingiz orqali yangi foydalanuvchi barcha kanallarga obuna bo'ldi!\n🎯 Jami tasdiqlangan referallaringiz: <b>{count}</b> ta",
        "cancelled": "✖️ Jarayon bekor qilindi.",
        "cancelled_short": "Bekor qilindi",
        "not_subscribed": "🔐 Hali barcha kanal va guruhlarga obuna bo'lmagansiz!",
        "subscribed_ok": "✨ Obuna tasdiqlandi!",
        "subscribed_welcome": "✨ Obunangiz tasdiqlandi! Endi botning barcha VIP imkoniyatlaridan foydalanishingiz mumkin.",
        "not_found": "ℹ️ Ushbu yozuv topilmadi yoki bazadan o'chirilgan.",
        "report_category": "🔥 <b>Shikoyat toifasini tanlang:</b>",
        "contact_admin": "👑 <b>Administrator bilan bog'lanish:</b>\n\nSavol, taklif yoki tezkor yordam uchun:\n👉 @scambase_ad",
        "rep_opt_prompt": "⚡️ <b>Ushbu shikoyat bo'yicha qanday yordam kerak?</b>",
        "rep_opt_post": "📢 Kanalga hoziroq post qo'yishingizni xohlayman",
        "rep_opt_help": "🤝 Hal qilishga amaliy yordam berishingizni xohlayman",
    },
    "en": {
        "btn_search": "⚡️ Search (Database)",
        "btn_blacklist": "🗂 Blacklist",
        "btn_report": "🔥 Submit Report",
        "btn_profiles": "⚜️ Resellers / Admins",
        "btn_nominations": "🏆 Nominations",
        "btn_appeal": "⚖️ Appeal",
        "btn_referral": "💎 Referral / Top",
        "btn_help": "✨ Rules & Help",
        "btn_contact": "👑 Contact Admin",
        "btn_lang": "🌐 Language",
        "btn_admin_panel": "👑 Admin Panel",
        "btn_cancel": "✖️ Cancel",
        "btn_skip": "⏭ Skip",
        "btn_done": "✨ Done, continue",
        "choose_lang": "🌐 <b>Please select your language first:</b>",
        "lang_saved": "✨ Language selected: <b>{lang_name}</b>",
        "welcome": (
            "👑 <b>@uzscambase — VIP Verification & Blacklist Bot</b>\n\n"
            "With this bot you can:\n"
            "• ⚡️ Check a person (ID, @username, card, phone) before trading\n"
            "• 🗂 Browse the live Blacklist inside the bot\n"
            "• 🔥 Report scammers with proof and screenshots\n"
            "• ⚜️ Get a verified Reseller/Escrow profile (50+ trades)\n"
            "• 🏆 Vote in monthly and yearly nominations\n"
            "• 💎 Invite friends and win cash prizes.\n\n"
            "📊 <b>Database:</b> {bl_count} blacklisted | {prof_count} verified profiles\n\n"
            "Choose a section below ✨"
        ),
        "help": (
            "✨ <b>@uzscambase Rules & Help</b>\n\n"
            "1️⃣ <b>Search:</b> Sensitive numbers are masked for safety.\n"
            "2️⃣ <b>Reports:</b> Submit only real evidence (receipts, screenshots).\n"
            "3️⃣ <b>Reseller Profile:</b> Requires at least <b>{min_trades}+</b> verified trades.\n"
            "4️⃣ <b>Appeals:</b> If resolved, submit an appeal with proof.\n"
            "5️⃣ <b>Language:</b> Use /lang or the 🌐 button anytime.\n\n"
            "📢 Official channel: {channel_url}"
        ),
        "referral_info": (
            "💎 <b>Referral Program & Top Leaderboard</b>\n\n"
            "🛡 <i>The bot works hard to prevent scams — contribute and invite others too!</i>\n\n"
            "🏆 <b>Top inviters win prizes:</b>\n"
            "🥇 Top-1: <b>200,000 UZS</b>\n"
            "🥈 Top-2: <b>150,000 UZS</b>\n"
            "🥉 Top-3: <b>100,000 UZS</b>\n\n"
            "🔗 <b>Your referral link:</b>\n<code>{ref_link}</code>\n\n"
            "🎯 <b>Your verified referrals:</b> <b>{ref_count}</b>\n"
            "<i>⚠️ Referred users must subscribe to all required channels & groups to count.</i>\n\n"
            "👑 <b>TOP Referrals:</b>\n{leaderboard}"
        ),
        "ref_new_bonus": "💎 Congrats! A user you invited subscribed to all required channels!\n🎯 Your total verified referrals: <b>{count}</b>",
        "cancelled": "✖️ Action cancelled.",
        "cancelled_short": "Cancelled",
        "not_subscribed": "🔐 You haven't subscribed to all required channels yet!",
        "subscribed_ok": "✨ Subscription confirmed!",
        "subscribed_welcome": "✨ Subscription confirmed! You can now use all VIP features.",
        "not_found": "ℹ️ Entry not found or removed.",
        "report_category": "🔥 <b>Select report category:</b>",
        "contact_admin": "👑 <b>Contact Administrator:</b>\n\nFor questions, proposals or urgent help:\n👉 @scambase_ad",
        "rep_opt_prompt": "⚡️ <b>How would you like us to handle this report?</b>",
        "rep_opt_post": "📢 Please post to the channel immediately",
        "rep_opt_help": "🤝 Please provide practical help to resolve it",
    },
    "ru": {
        "btn_search": "⚡️ Проверить (База)",
        "btn_blacklist": "🗂 Чёрный список",
        "btn_report": "🔥 Подать жалобу",
        "btn_profiles": "⚜️ Reseller / Админы",
        "btn_nominations": "🏆 Номинации",
        "btn_appeal": "⚖️ Апелляция",
        "btn_referral": "💎 Реферал / Топ",
        "btn_help": "✨ Правила и помощь",
        "btn_contact": "👑 Связь с админом",
        "btn_lang": "🌐 Язык / Language",
        "btn_admin_panel": "👑 Админ-панель",
        "btn_cancel": "✖️ Отмена",
        "btn_skip": "⏭ Пропустить",
        "btn_done": "✨ Готово, продолжить",
        "choose_lang": "🌐 <b>Сначала выберите язык:</b>",
        "lang_saved": "✨ Язык выбран: <b>{lang_name}</b>",
        "welcome": (
            "👑 <b>@uzscambase — VIP бот проверки и чёрного списка</b>\n\n"
            "С помощью этого бота вы можете:\n"
            "• ⚡️ Проверить человека (ID, @username, карта, телефон) перед сделкой\n"
            "• 🗂 Просматривать чёрный список прямо в боте\n"
            "• 🔥 Подать жалобу на мошенников с доказательствами\n"
            "• ⚜️ Получить проверенный профиль Reseller/Гаранта (50+ сделок)\n"
            "• 🏆 Голосовать в номинациях месяца и года\n"
            "• 💎 Приглашать друзей и выигрывать призы.\n\n"
            "📊 <b>База данных:</b> {bl_count} в ЧС | {prof_count} проверенных профилей\n\n"
            "Выберите нужный раздел ✨"
        ),
        "help": (
            "✨ <b>Правила и помощь @uzscambase</b>\n\n"
            "1️⃣ <b>Проверка:</b> Номера карт и телефонов скрыты для безопасности.\n"
            "2️⃣ <b>Жалобы:</b> Отправляйте только реальные доказательства.\n"
            "3️⃣ <b>Профиль Reseller:</b> Требуется минимум <b>{min_trades}+</b> сделок.\n"
            "4️⃣ <b>Апелляция:</b> Если проблема решена, подайте апелляцию.\n"
            "5️⃣ <b>Язык:</b> Команда /lang или кнопка 🌐.\n\n"
            "📢 Официальный канал: {channel_url}"
        ),
        "referral_info": (
            "💎 <b>Реферальная программа и Топ</b>\n\n"
            "🛡 <i>Бот максимально старается предотвратить мошенничество — внесите и свой вклад!</i>\n\n"
            "🏆 <b>Призы для лучших:</b>\n"
            "🥇 Top-1: <b>200,000 UZS</b>\n"
            "🥈 Top-2: <b>150,000 UZS</b>\n"
            "🥉 Top-3: <b>100,000 UZS</b>\n\n"
            "🔗 <b>Ваша реферальная ссылка:</b>\n<code>{ref_link}</code>\n\n"
            "🎯 <b>Ваши подтверждённые рефералы:</b> <b>{ref_count}</b>\n"
            "<i>⚠️ Пользователь должен подписаться на все обязательные каналы и группы, иначе реферал не засчитается.</i>\n\n"
            "👑 <b>ТОП Рефералы:</b>\n{leaderboard}"
        ),
        "ref_new_bonus": "💎 Поздравляем! Приглашённый пользователь подписался на все каналы!\n🎯 Всего подтверждённых рефералов: <b>{count}</b>",
        "cancelled": "✖️ Действие отменено.",
        "cancelled_short": "Отменено",
        "not_subscribed": "🔐 Вы ещё не подписались на все каналы и группы!",
        "subscribed_ok": "✨ Подписка подтверждена!",
        "subscribed_welcome": "✨ Подписка подтверждена! Теперь доступны все VIP функции.",
        "not_found": "ℹ️ Запись не найдена или удалена.",
        "report_category": "🔥 <b>Выберите категорию жалобы:</b>",
        "contact_admin": "👑 <b>Связаться с администратором:</b>\n\nПо вопросам, предложениям и срочной помощи:\n👉 @scambase_ad",
        "rep_opt_prompt": "⚡️ <b>Какая помощь нужна по этой жалобе?</b>",
        "rep_opt_post": "📢 Опубликовать пост в канале прямо сейчас",
        "rep_opt_help": "🤝 Практическая помощь в решении проблемы",
    },
    "ar": {
        "btn_search": "⚡️ بحث (القاعدة)",
        "btn_blacklist": "🗂 القائمة السوداء",
        "btn_report": "🔥 إرسال بلاغ",
        "btn_profiles": "⚜️ البائعون / المشرفون",
        "btn_nominations": "🏆 الترشيحات",
        "btn_appeal": "⚖️ استئناف",
        "btn_referral": "💎 الإحالة / الأفضل",
        "btn_help": "✨ القواعد والمساعدة",
        "btn_contact": "👑 تواصل مع المشرف",
        "btn_lang": "🌐 اللغة / Language",
        "btn_admin_panel": "👑 لوحة المشرف",
        "btn_cancel": "✖️ إلغاء",
        "btn_skip": "⏭ تخطي",
        "btn_done": "✨ تم، متابعة",
        "choose_lang": "🌐 <b>اختر لغتك أولاً:</b>",
        "lang_saved": "✨ تم اختيار اللغة: <b>{lang_name}</b>",
        "welcome": (
            "👑 <b>@uzscambase — بوت VIP للتحقق والقائمة السوداء</b>\n\n"
            "📊 <b>القاعدة:</b> {bl_count} في القائمة السوداء | {prof_count} ملف موثق\n\n"
            "اختر القسم المطلوب ✨"
        ),
        "help": "✨ <b>قواعد ومساعدة @uzscambase</b>\n\n📢 القناة الرسمية: {channel_url}",
        "referral_info": (
            "💎 <b>برنامج الإحالة وأفضل الأعضاء</b>\n\n"
            "🛡 <i>يعمل البوت بأقصى طاقته لمنع الاحتيال — ساهم معنا!</i>\n\n"
            "🥇 Top-1: <b>200,000 UZS</b>\n🥈 Top-2: <b>150,000 UZS</b>\n🥉 Top-3: <b>100,000 UZS</b>\n\n"
            "🔗 <code>{ref_link}</code>\n🎯 عدد إحالاتك المؤكدة: <b>{ref_count}</b>\n\n👑 <b>TOP:</b>\n{leaderboard}"
        ),
        "ref_new_bonus": "💎 مبروك! تم تأكيد إحالة جديدة! المجموع: <b>{count}</b>",
        "cancelled": "✖️ تم إلغاء العملية.",
        "cancelled_short": "تم الإلغاء",
        "not_subscribed": "🔐 يرجى الاشتراك في جميع القنوات والمجموعات!",
        "subscribed_ok": "✨ تم تأكيد الاشتراك!",
        "subscribed_welcome": "✨ تم تأكيد اشتراكك! يمكنك استخدام البوت الآن.",
        "not_found": "ℹ️ لم يتم العثور على السجل.",
        "report_category": "🔥 <b>اختر فئة البلاغ:</b>",
        "contact_admin": "👑 <b>تواصل مع المشرف:</b>\n\n👉 @scambase_ad",
        "rep_opt_prompt": "⚡️ <b>ما المساعدة التي تريدها؟</b>",
        "rep_opt_post": "📢 نشر في القناة فوراً",
        "rep_opt_help": "🤝 مساعدة عملية لحل المشكلة",
    },
    "de": {
        "btn_search": "⚡️ Prüfen (Datenbank)",
        "btn_blacklist": "🗂 Blacklist",
        "btn_report": "🔥 Meldung senden",
        "btn_profiles": "⚜️ Reseller / Admins",
        "btn_nominations": "🏆 Nominierungen",
        "btn_appeal": "⚖️ Einspruch",
        "btn_referral": "💎 Empfehlung / Top",
        "btn_help": "✨ Regeln & Hilfe",
        "btn_contact": "👑 Admin kontaktieren",
        "btn_lang": "🌐 Sprache / Language",
        "btn_admin_panel": "👑 Admin-Panel",
        "btn_cancel": "✖️ Abbrechen",
        "btn_skip": "⏭ Überspringen",
        "btn_done": "✨ Fertig, weiter",
        "choose_lang": "🌐 <b>Bitte wählen Sie zuerst Ihre Sprache:</b>",
        "lang_saved": "✨ Sprache gewählt: <b>{lang_name}</b>",
        "welcome": (
            "👑 <b>@uzscambase — VIP Prüf- & Blacklist-Bot</b>\n\n"
            "📊 <b>Datenbank:</b> {bl_count} Einträge | {prof_count} verifizierte Profile\n\n"
            "Wählen Sie einen Bereich ✨"
        ),
        "help": "✨ <b>@uzscambase Regeln & Hilfe</b>\n\n📢 Offizieller Kanal: {channel_url}",
        "referral_info": (
            "💎 <b>Empfehlungsprogramm & Top</b>\n\n"
            "🛡 <i>Der Bot verhindert Betrug — tragen auch Sie dazu bei!</i>\n\n"
            "🥇 Top-1: <b>200,000 UZS</b>\n🥈 Top-2: <b>150,000 UZS</b>\n🥉 Top-3: <b>100,000 UZS</b>\n\n"
            "🔗 <code>{ref_link}</code>\n🎯 Bestätigte Einladungen: <b>{ref_count}</b>\n\n👑 <b>TOP:</b>\n{leaderboard}"
        ),
        "ref_new_bonus": "💎 Glückwunsch! Neue bestätigte Einladung! Gesamt: <b>{count}</b>",
        "cancelled": "✖️ Vorgang abgebrochen.",
        "cancelled_short": "Abgebrochen",
        "not_subscribed": "🔐 Bitte abonnieren Sie zuerst alle Kanäle und Gruppen!",
        "subscribed_ok": "✨ Abo bestätigt!",
        "subscribed_welcome": "✨ Abo bestätigt! Sie können nun alle VIP-Funktionen nutzen.",
        "not_found": "ℹ️ Eintrag nicht gefunden.",
        "report_category": "🔥 <b>Wählen Sie die Kategorie:</b>",
        "contact_admin": "👑 <b>Administrator kontaktieren:</b>\n\n👉 @scambase_ad",
        "rep_opt_prompt": "⚡️ <b>Wie sollen wir vorgehen?</b>",
        "rep_opt_post": "📢 Sofort im Kanal veröffentlichen",
        "rep_opt_help": "🤝 Praktische Hilfe zur Lösung",
    },
    "tg": {
        "btn_search": "⚡️ Санҷиш (База)",
        "btn_blacklist": "🗂 Рӯйхати сиёҳ",
        "btn_report": "🔥 Шикоят фиристодан",
        "btn_profiles": "⚜️ Reseller / Админҳо",
        "btn_nominations": "🏆 Номинатсияҳо",
        "btn_appeal": "⚖️ Апеллятсия",
        "btn_referral": "💎 Реферал / Топ",
        "btn_help": "✨ Қоидаҳо ва Ёрӣ",
        "btn_contact": "👑 Тамос бо админ",
        "btn_lang": "🌐 Забон / Language",
        "btn_admin_panel": "👑 Панели админ",
        "btn_cancel": "✖️ Бекор кардан",
        "btn_skip": "⏭ Гузарондан",
        "btn_done": "✨ Тайёр, давом додан",
        "choose_lang": "🌐 <b>Аввал забонро интихоб кунед:</b>",
        "lang_saved": "✨ Забон интихоб шуд: <b>{lang_name}</b>",
        "welcome": (
            "👑 <b>@uzscambase — Боти VIP санҷиш ва рӯйхати сиёҳ</b>\n\n"
            "📊 <b>База:</b> {bl_count} дар рӯйхати сиёҳ | {prof_count} профил\n\n"
            "Бахши лозимиро интихоб кунед ✨"
        ),
        "help": "✨ <b>Қоидаҳо ва ёрии @uzscambase</b>\n\n📢 Канали расмӣ: {channel_url}",
        "referral_info": (
            "💎 <b>Барномаи рефералӣ ва Топ</b>\n\n"
            "🛡 <i>Бот барои пешгирии қаллобӣ кӯшиш мекунад — шумо низ саҳм гузоред!</i>\n\n"
            "🥇 Top-1: <b>200,000 UZS</b>\n🥈 Top-2: <b>150,000 UZS</b>\n🥉 Top-3: <b>100,000 UZS</b>\n\n"
            "🔗 <code>{ref_link}</code>\n🎯 Тасдиқшуда: <b>{ref_count}</b>\n\n👑 <b>TOP:</b>\n{leaderboard}"
        ),
        "ref_new_bonus": "💎 Табрик! Реферали нав тасдиқ шуд! Ҳамагӣ: <b>{count}</b>",
        "cancelled": "✖️ Амал бекор карда шуд.",
        "cancelled_short": "Бекор шуд",
        "not_subscribed": "🔐 Лутфан ба ҳамаи каналҳо ва гурӯҳҳо обуна шавед!",
        "subscribed_ok": "✨ Обуна тасдиқ шуд!",
        "subscribed_welcome": "✨ Обуна тасдиқ шуд! Акнун метавонед истифода баред.",
        "not_found": "ℹ️ Сабт ёфт нашуд.",
        "report_category": "🔥 <b>Категорияи шикоятро интихоб кунед:</b>",
        "contact_admin": "👑 <b>Тамос бо администратор:</b>\n\n👉 @scambase_ad",
        "rep_opt_prompt": "⚡️ <b>Чӣ гуна кӯмак лозим аст?</b>",
        "rep_opt_post": "📢 Ҳозир дар канал ҷойгир кунед",
        "rep_opt_help": "🤝 Кӯмаки амалӣ барои ҳалли мушкил",
    },
    "zh": {
        "btn_search": "⚡️ 查询（数据库）",
        "btn_blacklist": "🗂 黑名单",
        "btn_report": "🔥 提交举报",
        "btn_profiles": "⚜️ 认证卖家 / 担保",
        "btn_nominations": "🏆 评选",
        "btn_appeal": "⚖️ 申诉",
        "btn_referral": "💎 邀请 / 排行榜",
        "btn_help": "✨ 规则与帮助",
        "btn_contact": "👑 联系管理员",
        "btn_lang": "🌐 语言 / Language",
        "btn_admin_panel": "👑 管理面板",
        "btn_cancel": "✖️ 取消",
        "btn_skip": "⏭ 跳过",
        "btn_done": "✨ 完成，继续",
        "choose_lang": "🌐 <b>请先选择您的语言：</b>",
        "lang_saved": "✨ 已选择语言：<b>{lang_name}</b>",
        "welcome": (
            "👑 <b>@uzscambase — VIP 查询与黑名单机器人</b>\n\n"
            "📊 <b>数据库：</b> {bl_count} 条黑名单 | {prof_count} 个认证资料\n\n"
            "请选择功能 ✨"
        ),
        "help": "✨ <b>@uzscambase 规则与帮助</b>\n\n📢 官方频道：{channel_url}",
        "referral_info": (
            "💎 <b>邀请奖励与排行榜</b>\n\n"
            "🛡 <i>机器人全力防范诈骗，欢迎贡献您的力量！</i>\n\n"
            "🥇 Top-1: <b>200,000 UZS</b>\n🥈 Top-2: <b>150,000 UZS</b>\n🥉 Top-3: <b>100,000 UZS</b>\n\n"
            "🔗 <code>{ref_link}</code>\n🎯 有效邀请：<b>{ref_count}</b>\n\n👑 <b>TOP:</b>\n{leaderboard}"
        ),
        "ref_new_bonus": "💎 恭喜！新增 1 位有效邀请！总计：<b>{count}</b>",
        "cancelled": "✖️ 操作已取消。",
        "cancelled_short": "已取消",
        "not_subscribed": "🔐 请先订阅所有必需的频道和群组！",
        "subscribed_ok": "✨ 订阅已确认！",
        "subscribed_welcome": "✨ 订阅已确认！现在可以使用全部 VIP 功能。",
        "not_found": "ℹ️ 未找到该记录。",
        "report_category": "🔥 <b>请选择举报类型：</b>",
        "contact_admin": "👑 <b>联系管理员：</b>\n\n👉 @scambase_ad",
        "rep_opt_prompt": "⚡️ <b>您希望我们如何处理？</b>",
        "rep_opt_post": "📢 立即发布到频道",
        "rep_opt_help": "🤝 提供实际协助解决",
    },
    "tr": {
        "btn_search": "⚡️ Sorgula (Veritabanı)",
        "btn_blacklist": "🗂 Kara Liste",
        "btn_report": "🔥 Şikayet Gönder",
        "btn_profiles": "⚜️ Reseller / Adminler",
        "btn_nominations": "🏆 Adaylıklar",
        "btn_appeal": "⚖️ İtiraz",
        "btn_referral": "💎 Referans / Top",
        "btn_help": "✨ Kurallar ve Yardım",
        "btn_contact": "👑 Adminle İletişim",
        "btn_lang": "🌐 Dil / Language",
        "btn_admin_panel": "👑 Admin Paneli",
        "btn_cancel": "✖️ İptal",
        "btn_skip": "⏭ Atla",
        "btn_done": "✨ Tamam, devam et",
        "choose_lang": "🌐 <b>Lütfen önce dilinizi seçin:</b>",
        "lang_saved": "✨ Dil seçildi: <b>{lang_name}</b>",
        "welcome": (
            "👑 <b>@uzscambase — VIP Doğrulama ve Kara Liste Botu</b>\n\n"
            "📊 <b>Veritabanı:</b> {bl_count} kara liste | {prof_count} onaylı profil\n\n"
            "Bir bölüm seçin ✨"
        ),
        "help": "✨ <b>@uzscambase Kurallar ve Yardım</b>\n\n📢 Resmi kanal: {channel_url}",
        "referral_info": (
            "💎 <b>Referans Programı ve Top Sıralama</b>\n\n"
            "🛡 <i>Bot dolandırıcılığı önlemek için çalışıyor — siz de katkıda bulunun!</i>\n\n"
            "🥇 Top-1: <b>200,000 UZS</b>\n🥈 Top-2: <b>150,000 UZS</b>\n🥉 Top-3: <b>100,000 UZS</b>\n\n"
            "🔗 <code>{ref_link}</code>\n🎯 Onaylı referanslarınız: <b>{ref_count}</b>\n\n👑 <b>TOP:</b>\n{leaderboard}"
        ),
        "ref_new_bonus": "💎 Tebrikler! Yeni onaylı referansınız var! Toplam: <b>{count}</b>",
        "cancelled": "✖️ İşlem iptal edildi.",
        "cancelled_short": "İptal edildi",
        "not_subscribed": "🔐 Önce tüm kanal ve gruplara abone olun!",
        "subscribed_ok": "✨ Abonelik onaylandı!",
        "subscribed_welcome": "✨ Aboneliğiniz onaylandı! Tüm VIP özellikler açık.",
        "not_found": "ℹ️ Kayıt bulunamadı.",
        "report_category": "🔥 <b>Şikayet kategorisini seçin:</b>",
        "contact_admin": "👑 <b>Yönetici ile iletişim:</b>\n\n👉 @scambase_ad",
        "rep_opt_prompt": "⚡️ <b>Nasıl yardımcı olmamızı istersiniz?</b>",
        "rep_opt_post": "📢 Hemen kanalda paylaşın",
        "rep_opt_help": "🤝 Çözüm için pratik yardım",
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
