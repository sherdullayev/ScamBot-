from typing import Any
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def report_category_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔴 Scam (Firibgarlik)", callback_data="rep_cat:scam")],
            [InlineKeyboardButton(text="🟠 Muammoli (Qarz / Kelishuv buzilishi)", callback_data="rep_cat:problematic")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="fsm_cancel")],
        ]
    )


def report_action_kb(post_label: str, help_label: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=post_label, callback_data="rep_act:post")],
            [InlineKeyboardButton(text=help_label, callback_data="rep_act:help")],
            [InlineKeyboardButton(text="✖️ Bekor qilish", callback_data="fsm_cancel")],
        ]
    )


def report_confirm_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📤 Adminlarga yuborish", callback_data="rep_submit")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="fsm_cancel")],
        ]
    )


def admin_report_review_kb(entry_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tasdiqlash (Bazaga qo'shish)", callback_data=f"adm_bl:approve:{entry_id}")],
            [
                InlineKeyboardButton(text="❌ Rad etish", callback_data=f"adm_bl:reject:{entry_id}"),
                InlineKeyboardButton(text="🚫 Yuboruvchini Ban", callback_data=f"adm_bl:ban:{entry_id}"),
            ],
        ]
    )


def blacklist_browser_kb(
    entries: list[dict[str, Any]],
    *,
    page: int,
    total_pages: int,
    filter_key: str,
) -> InlineKeyboardMarkup:
    def _tab(key: str, label: str) -> InlineKeyboardButton:
        prefix = "• " if filter_key == key else ""
        return InlineKeyboardButton(text=f"{prefix}{label}", callback_data=f"bl_list:{key}:0")

    rows: list[list[InlineKeyboardButton]] = [
        [_tab("all", "Hammasi"), _tab("scam", "🔴 Scam"), _tab("problematic", "🟠 Muammoli")],
        [_tab("resolved", "✅ Hal qilingan")],
    ]

    for e in entries:
        badge = "🔴" if e["category"] == "scam" else "🟠"
        if e["status"] == "resolved":
            badge = "✅"
        ident = f"@{e['target_username']}" if e.get("target_username") else f"ID:{e.get('target_tg_id') or '?'}"
        amount = e.get("amount") or "—"
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{badge} #{e['id']} | {ident} | {amount}",
                    callback_data=f"bl_view:{e['id']}:{filter_key}:{page}",
                )
            ]
        )

    nav: list[InlineKeyboardButton] = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"bl_list:{filter_key}:{page - 1}"))
    if page + 1 < total_pages:
        nav.append(InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"bl_list:{filter_key}:{page + 1}"))
    if nav:
        rows.append(nav)

    return InlineKeyboardMarkup(inline_keyboard=rows)


def blacklist_entry_back_kb(filter_key: str, page: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Ro'yxatga qaytish", callback_data=f"bl_list:{filter_key}:{page}")]
        ]
    )


def profiles_hub_kb(has_approved_profile: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(text="🛡 Resellerlar", callback_data="prof_list:reseller"),
            InlineKeyboardButton(text="🤝 Garantlar", callback_data="prof_list:garant"),
        ],
        [InlineKeyboardButton(text="👑 Adminlar", callback_data="prof_list:admin")],
        [InlineKeyboardButton(text="📝 Reseller / Garant bo'lish (50+ savdo)", callback_data="prof_apply")],
        [InlineKeyboardButton(text="👤 Mening profilim", callback_data="prof_mine")],
    ]
    if has_approved_profile:
        rows.append([InlineKeyboardButton(text="➕ Yangi savdo hisobotini qo'shish", callback_data="prof_add_trade")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def reseller_role_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛡 Reseller (50+ savdo)", callback_data="res_role:reseller")],
            [InlineKeyboardButton(text="🤝 Garant (50+ savdo)", callback_data="res_role:garant")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="fsm_cancel")],
        ]
    )


def reseller_confirm_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📤 Arizani yuborish", callback_data="res_submit")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="fsm_cancel")],
        ]
    )


def admin_profile_review_kb(profile_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Tasdiqlash + Kanal", callback_data=f"adm_prof:publish:{profile_id}"),
                InlineKeyboardButton(text="☑️ Faqat Profil", callback_data=f"adm_prof:approve:{profile_id}"),
            ],
            [InlineKeyboardButton(text="❌ Rad etish", callback_data=f"adm_prof:reject:{profile_id}")],
        ]
    )


def admin_trade_review_kb(log_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Savdolarni qo'shish", callback_data=f"adm_trade:approve:{log_id}"),
                InlineKeyboardButton(text="❌ Rad etish", callback_data=f"adm_trade:reject:{log_id}"),
            ]
        ]
    )


def appeal_confirm_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📤 Apellyatsiyani yuborish", callback_data="app_submit")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="fsm_cancel")],
        ]
    )


def admin_appeal_review_kb(appeal_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Hal qilindi (Bazani yangilash)", callback_data=f"adm_app:resolve:{appeal_id}")],
            [InlineKeyboardButton(text="🗑 Bazadan butunlay o'chirish", callback_data=f"adm_app:delete:{appeal_id}")],
            [InlineKeyboardButton(text="❌ Rad etish", callback_data=f"adm_app:reject:{appeal_id}")],
        ]
    )


def nominations_list_kb(nominations: list[dict[str, Any]], show_top: bool = True) -> InlineKeyboardMarkup:
    rows = []
    for nom in nominations:
        badge = "📅" if nom["period_type"] == "monthly" else "🏅"
        status = "🟢" if nom["is_active"] else "🔒"
        rows.append([InlineKeyboardButton(text=f"{badge} {status} {nom['title']}", callback_data=f"nom_open:{nom['id']}")])
    if show_top:
        rows.append([InlineKeyboardButton(text="📊 TOP-10 Resellerlar reytingi", callback_data="nom_top_resellers")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def nomination_vote_kb(
    nomination_id: int,
    standings: list[dict[str, Any]],
    user_voted_nominee_id: int | None,
    is_active: bool,
) -> InlineKeyboardMarkup:
    rows = []
    if is_active:
        for item in standings:
            mark = "✅ " if user_voted_nominee_id == item["nominee_id"] else "🗳 "
            rows.append(
                [
                    InlineKeyboardButton(
                        text=f"{mark}{item['display_name']} ({item['vote_count']} ovoz)",
                        callback_data=f"nom_vote:{nomination_id}:{item['nominee_id']}",
                    )
                ]
            )
    rows.append([InlineKeyboardButton(text="🔄 Yangilash", callback_data=f"nom_open:{nomination_id}")])
    rows.append([InlineKeyboardButton(text="⬅️ Nominatsiyalar ro'yxati", callback_data="nom_back")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_panel_kb(force_sub_enabled: bool) -> InlineKeyboardMarkup:
    sub_label = "🔔 Majburiy obuna: YOQILGAN" if force_sub_enabled else "🔕 Majburiy obuna: O'CHIRILGAN"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📊 Statistika", callback_data="adm_menu:stats")],
            [
                InlineKeyboardButton(text="🏆 Nominatsiya yaratish", callback_data="adm_menu:new_nom"),
                InlineKeyboardButton(text="🔒 Nominatsiyani yopish", callback_data="adm_menu:close_nom"),
            ],
            [
                InlineKeyboardButton(text="📢 Broadcast (Xabar tarqatish)", callback_data="adm_menu:broadcast"),
                InlineKeyboardButton(text=sub_label, callback_data="adm_menu:toggle_sub"),
            ],
            [
                InlineKeyboardButton(text="🚫 Ban qilish", callback_data="adm_menu:ban"),
                InlineKeyboardButton(text="✅ Bandan chiqarish", callback_data="adm_menu:unban"),
            ],
            [
                InlineKeyboardButton(text="👮 Moderator qo'shish", callback_data="adm_menu:add_mod"),
                InlineKeyboardButton(text="➖ Moderator olish", callback_data="adm_menu:del_mod"),
            ],
            [
                InlineKeyboardButton(text="🗑 Qora ro'yxatdan o'chirish", callback_data="adm_menu:del_bl"),
                InlineKeyboardButton(text="👑 Admin profil yaratish", callback_data="adm_menu:add_admin_prof"),
            ],
            [
                InlineKeyboardButton(text="🔐 Majburiy obuna kanallari", callback_data="adm_menu:req_channels"),
            ],
            [
                InlineKeyboardButton(text="📅 Referal tugash sanasi", callback_data="adm_menu:ref_deadline"),
            ],
        ]
    )


def admin_nom_period_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📅 Oy nominatsiyasi", callback_data="adm_nom_per:monthly"),
                InlineKeyboardButton(text="🏅 Yil nominatsiyasi", callback_data="adm_nom_per:yearly"),
            ],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="fsm_cancel")],
        ]
    )


def admin_broadcast_confirm_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Barchaga yuborish", callback_data="adm_bc_send")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="fsm_cancel")],
        ]
    )
