from aiogram.fsm.state import State, StatesGroup


class SearchState(StatesGroup):
    waiting_query = State()


class ReportState(StatesGroup):
    category = State()
    target_identity = State()
    phone = State()
    card = State()
    amount = State()
    description = State()
    evidence = State()
    confirm = State()


class ResellerApplyState(StatesGroup):
    role_type = State()
    specialty = State()
    claimed_trades = State()
    reviews_url = State()
    bio = State()
    evidence = State()
    confirm = State()


class TradeLogState(StatesGroup):
    trades_count = State()
    note = State()
    evidence = State()


class AppealState(StatesGroup):
    blacklist_id = State()
    reason = State()
    evidence = State()
    confirm = State()


class AdminRejectState(StatesGroup):
    waiting_reason = State()


class AdminBroadcastState(StatesGroup):
    waiting_message = State()
    confirm = State()


class AdminNominationState(StatesGroup):
    period_type = State()
    title = State()
    description = State()
    nominees = State()


class AdminManualEntryState(StatesGroup):
    waiting_ban_id = State()
    waiting_unban_id = State()
    waiting_mod_id = State()
    waiting_remove_mod_id = State()
    waiting_delete_bl_id = State()
    waiting_promote_reseller = State()
