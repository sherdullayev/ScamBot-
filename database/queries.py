from typing import Any
from database.db import Database
from utils.helpers import now_str, normalize_username, normalize_digits


class Repository:
    def __init__(self, db: Database):
        self.db = db

    # ------------------------------------------------------------------
    # Users & Roles
    # ------------------------------------------------------------------
    async def upsert_user(self, tg_id: int, username: str | None, full_name: str) -> None:
        clean_uname = normalize_username(username)
        await self.db.execute(
            """
            INSERT INTO users (tg_id, username, full_name, joined_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(tg_id) DO UPDATE SET
                username = excluded.username,
                full_name = excluded.full_name
            """,
            (tg_id, clean_uname, full_name, now_str()),
        )

    async def get_user(self, tg_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM users WHERE tg_id = ?", (tg_id,))

    async def set_user_ban(self, tg_id: int, is_banned: bool) -> None:
        await self.db.execute(
            "UPDATE users SET is_banned = ? WHERE tg_id = ?",
            (1 if is_banned else 0, tg_id),
        )

    async def set_user_role(self, tg_id: int, role: str) -> None:
        await self.db.execute("UPDATE users SET role = ? WHERE tg_id = ?", (role, tg_id))

    async def is_admin(self, tg_id: int, super_admin_ids: tuple[int, ...]) -> bool:
        if tg_id in super_admin_ids:
            return True
        user = await self.get_user(tg_id)
        return bool(user and user["role"] in {"moderator", "super_admin"})

    async def list_admins(self, super_admin_ids: tuple[int, ...]) -> list[dict[str, Any]]:
        rows = await self.db.fetchall(
            "SELECT * FROM users WHERE role IN ('moderator', 'super_admin') ORDER BY joined_at DESC"
        )
        known_ids = {r["tg_id"] for r in rows}
        for sid in super_admin_ids:
            if sid not in known_ids:
                rows.insert(0, {"tg_id": sid, "username": None, "full_name": "Super Admin", "role": "super_admin"})
        return rows

    async def get_all_active_user_ids(self) -> list[int]:
        rows = await self.db.fetchall("SELECT tg_id FROM users WHERE is_banned = 0")
        return [int(r["tg_id"]) for r in rows]

    # ------------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------------
    async def get_setting(self, key: str, default: str | None = None) -> str | None:
        row = await self.db.fetchone("SELECT value FROM settings WHERE key = ?", (key,))
        return str(row["value"]) if row else default

    async def set_setting(self, key: str, value: str) -> None:
        await self.db.execute(
            """
            INSERT INTO settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )

    # ------------------------------------------------------------------
    # Blacklist (Qora ro'yxat)
    # ------------------------------------------------------------------
    async def create_blacklist_entry(
        self,
        *,
        target_tg_id: int | None,
        target_username: str | None,
        target_name: str | None,
        phone: str | None,
        card: str | None,
        category: str,
        amount: str | None,
        description: str,
        evidence_json: str,
        reporter_id: int,
        status: str = "pending",
        reviewer_id: int | None = None,
    ) -> int:
        clean_uname = normalize_username(target_username)
        clean_phone = normalize_digits(phone)
        clean_card = normalize_digits(card)
        reviewed_at = now_str() if status != "pending" else None

        return await self.db.execute_insert(
            """
            INSERT INTO blacklist (
                target_tg_id, target_username, target_name, phone, card,
                category, amount, description, evidence_json, status,
                reporter_id, reviewer_id, created_at, reviewed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                target_tg_id,
                clean_uname,
                target_name,
                clean_phone,
                clean_card,
                category,
                amount,
                description,
                evidence_json,
                status,
                reporter_id,
                reviewer_id,
                now_str(),
                reviewed_at,
            ),
        )

    async def get_blacklist_entry(self, entry_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM blacklist WHERE id = ?", (entry_id,))

    async def update_blacklist_status(
        self,
        entry_id: int,
        *,
        status: str,
        reviewer_id: int,
        reject_reason: str | None = None,
        channel_msg_id: int | None = None,
    ) -> None:
        await self.db.execute(
            """
            UPDATE blacklist
            SET status = ?,
                reviewer_id = ?,
                reject_reason = COALESCE(?, reject_reason),
                channel_msg_id = COALESCE(?, channel_msg_id),
                reviewed_at = ?
            WHERE id = ?
            """,
            (status, reviewer_id, reject_reason, channel_msg_id, now_str(), entry_id),
        )

    async def count_prior_blacklist_matches(
        self,
        *,
        exclude_id: int,
        target_tg_id: int | None,
        target_username: str | None,
        phone: str | None,
        card: str | None,
    ) -> int:
        conditions: list[str] = []
        params: list[Any] = [exclude_id]
        if target_tg_id:
            conditions.append("target_tg_id = ?")
            params.append(target_tg_id)
        if target_username:
            conditions.append("target_username = ?")
            params.append(normalize_username(target_username))
        if phone:
            conditions.append("phone = ?")
            params.append(normalize_digits(phone))
        if card:
            conditions.append("card = ?")
            params.append(normalize_digits(card))

        if not conditions:
            return 0

        sql = (
            "SELECT COUNT(*) AS cnt FROM blacklist "
            "WHERE id != ? AND status IN ('approved', 'resolved') "
            f"AND ({' OR '.join(conditions)})"
        )
        val = await self.db.fetchval(sql, tuple(params))
        return int(val or 0)

    async def search_blacklist(
        self,
        *,
        tg_id: int | None = None,
        username: str | None = None,
        digits: str | None = None,
        raw: str | None = None,
    ) -> list[dict[str, Any]]:
        conditions: list[str] = []
        params: list[Any] = []

        if tg_id:
            conditions.append("target_tg_id = ?")
            params.append(tg_id)
        if username:
            conditions.append("target_username = ?")
            params.append(username.lower())
        if digits:
            conditions.append("phone LIKE ?")
            params.append(f"%{digits}%")
            conditions.append("card LIKE ?")
            params.append(f"%{digits}%")
        if raw and raw.lstrip("#").isdigit() and len(raw.lstrip("#")) <= 6:
            conditions.append("id = ?")
            params.append(int(raw.lstrip("#")))

        if not conditions:
            return []

        sql = (
            "SELECT * FROM blacklist "
            "WHERE status IN ('approved', 'resolved') "
            f"AND ({' OR '.join(conditions)}) "
            "ORDER BY id DESC LIMIT 10"
        )
        return await self.db.fetchall(sql, tuple(params))

    async def list_recent_blacklist(self, limit: int = 10) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            "SELECT * FROM blacklist WHERE status = 'approved' ORDER BY id DESC LIMIT ?",
            (limit,),
        )

    async def count_blacklist(self, *, filter_key: str = "all") -> int:
        where, params = self._blacklist_filter_clause(filter_key)
        val = await self.db.fetchval(f"SELECT COUNT(*) AS cnt FROM blacklist WHERE {where}", params)
        return int(val or 0)

    async def list_blacklist_paginated(
        self,
        *,
        filter_key: str = "all",
        limit: int = 8,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        where, params = self._blacklist_filter_clause(filter_key)
        return await self.db.fetchall(
            f"SELECT * FROM blacklist WHERE {where} ORDER BY id DESC LIMIT ? OFFSET ?",
            (*params, limit, offset),
        )

    @staticmethod
    def _blacklist_filter_clause(filter_key: str) -> tuple[str, tuple[Any, ...]]:
        if filter_key == "scam":
            return "status = 'approved' AND category = 'scam'", ()
        if filter_key == "problematic":
            return "status = 'approved' AND category = 'problematic'", ()
        if filter_key == "resolved":
            return "status = 'resolved'", ()
        return "status IN ('approved', 'resolved')", ()

    # ------------------------------------------------------------------
    # Profiles (Reseller / Garant / Admin)
    # ------------------------------------------------------------------
    async def upsert_profile_application(
        self,
        *,
        tg_id: int,
        username: str | None,
        display_name: str,
        role_type: str,
        specialty: str,
        claimed_trades: int,
        reviews_url: str | None,
        bio: str | None,
        evidence_json: str,
        status: str = "pending",
        reviewer_id: int | None = None,
    ) -> int:
        clean_uname = normalize_username(username)
        trades_count = claimed_trades if status == "approved" else 0
        approved_at = now_str() if status == "approved" else None

        await self.db.execute(
            """
            INSERT INTO profiles (
                tg_id, username, display_name, role_type, specialty,
                trades_count, claimed_trades, reviews_url, bio,
                evidence_json, status, reviewer_id, created_at, approved_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(tg_id) DO UPDATE SET
                username = excluded.username,
                display_name = excluded.display_name,
                role_type = excluded.role_type,
                specialty = excluded.specialty,
                claimed_trades = excluded.claimed_trades,
                trades_count = CASE
                    WHEN excluded.status = 'approved' THEN GREATEST(profiles.trades_count, excluded.trades_count)
                    ELSE profiles.trades_count
                END,
                reviews_url = excluded.reviews_url,
                bio = excluded.bio,
                evidence_json = excluded.evidence_json,
                status = excluded.status,
                reject_reason = NULL,
                reviewer_id = excluded.reviewer_id,
                approved_at = COALESCE(excluded.approved_at, profiles.approved_at)
            """
            if self.db.is_postgres
            else """
            INSERT INTO profiles (
                tg_id, username, display_name, role_type, specialty,
                trades_count, claimed_trades, reviews_url, bio,
                evidence_json, status, reviewer_id, created_at, approved_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(tg_id) DO UPDATE SET
                username = excluded.username,
                display_name = excluded.display_name,
                role_type = excluded.role_type,
                specialty = excluded.specialty,
                claimed_trades = excluded.claimed_trades,
                trades_count = CASE
                    WHEN excluded.status = 'approved' THEN MAX(profiles.trades_count, excluded.trades_count)
                    ELSE profiles.trades_count
                END,
                reviews_url = excluded.reviews_url,
                bio = excluded.bio,
                evidence_json = excluded.evidence_json,
                status = excluded.status,
                reject_reason = NULL,
                reviewer_id = excluded.reviewer_id,
                approved_at = COALESCE(excluded.approved_at, profiles.approved_at)
            """,
            (
                tg_id,
                clean_uname,
                display_name,
                role_type,
                specialty,
                trades_count,
                claimed_trades,
                reviews_url,
                bio,
                evidence_json,
                status,
                reviewer_id,
                now_str(),
                approved_at,
            ),
        )
        row = await self.db.fetchone("SELECT id FROM profiles WHERE tg_id = ?", (tg_id,))
        assert row is not None
        return int(row["id"])

    async def get_profile(self, profile_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM profiles WHERE id = ?", (profile_id,))

    async def get_profile_by_tg_id(self, tg_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM profiles WHERE tg_id = ?", (tg_id,))

    async def approve_profile(
        self,
        profile_id: int,
        *,
        reviewer_id: int,
        channel_msg_id: int | None = None,
    ) -> None:
        fn = "GREATEST" if self.db.is_postgres else "MAX"
        await self.db.execute(
            f"""
            UPDATE profiles
            SET status = 'approved',
                trades_count = {fn}(trades_count, claimed_trades),
                reviewer_id = ?,
                channel_msg_id = COALESCE(?, channel_msg_id),
                approved_at = COALESCE(approved_at, ?)
            WHERE id = ?
            """,
            (reviewer_id, channel_msg_id, now_str(), profile_id),
        )

    async def reject_profile(self, profile_id: int, *, reviewer_id: int, reason: str) -> None:
        await self.db.execute(
            """
            UPDATE profiles
            SET status = 'rejected',
                reject_reason = ?,
                reviewer_id = ?
            WHERE id = ?
            """,
            (reason, reviewer_id, profile_id),
        )

    async def list_approved_profiles(self, role_type: str | None = None, limit: int = 30) -> list[dict[str, Any]]:
        if role_type:
            return await self.db.fetchall(
                """
                SELECT * FROM profiles
                WHERE status = 'approved' AND role_type = ?
                ORDER BY trades_count DESC, id ASC LIMIT ?
                """,
                (role_type, limit),
            )
        return await self.db.fetchall(
            """
            SELECT * FROM profiles
            WHERE status = 'approved'
            ORDER BY trades_count DESC, id ASC LIMIT ?
            """,
            (limit,),
        )

    async def search_profiles(self, *, tg_id: int | None = None, username: str | None = None) -> list[dict[str, Any]]:
        conditions: list[str] = []
        params: list[Any] = []
        if tg_id:
            conditions.append("tg_id = ?")
            params.append(tg_id)
        if username:
            conditions.append("username = ?")
            params.append(username.lower())
        if not conditions:
            return []

        sql = f"SELECT * FROM profiles WHERE status = 'approved' AND ({' OR '.join(conditions)})"
        return await self.db.fetchall(sql, tuple(params))

    # ------------------------------------------------------------------
    # Trade logs (Tasdiqlangan resellerlarning yangi savdolari)
    # ------------------------------------------------------------------
    async def create_trade_log(
        self,
        *,
        profile_id: int,
        tg_id: int,
        trades_added: int,
        note: str | None,
        evidence_json: str,
    ) -> int:
        return await self.db.execute_insert(
            """
            INSERT INTO trade_logs (profile_id, tg_id, trades_added, note, evidence_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (profile_id, tg_id, trades_added, note, evidence_json, now_str()),
        )

    async def get_trade_log(self, log_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM trade_logs WHERE id = ?", (log_id,))

    async def review_trade_log(self, log_id: int, *, approved: bool, reviewer_id: int) -> dict[str, Any] | None:
        log = await self.get_trade_log(log_id)
        if not log or log["status"] != "pending":
            return None
        new_status = "approved" if approved else "rejected"
        await self.db.execute(
            "UPDATE trade_logs SET status = ?, reviewer_id = ? WHERE id = ?",
            (new_status, reviewer_id, log_id),
        )
        if approved:
            await self.db.execute(
                "UPDATE profiles SET trades_count = trades_count + ? WHERE id = ?",
                (log["trades_added"], log["profile_id"]),
            )
        return await self.get_trade_log(log_id)

    # ------------------------------------------------------------------
    # Appeals (Apellyatsiyalar)
    # ------------------------------------------------------------------
    async def create_appeal(
        self,
        *,
        blacklist_id: int,
        applicant_id: int,
        reason: str,
        evidence_json: str,
    ) -> int:
        return await self.db.execute_insert(
            """
            INSERT INTO appeals (blacklist_id, applicant_id, reason, evidence_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (blacklist_id, applicant_id, reason, evidence_json, now_str()),
        )

    async def get_appeal(self, appeal_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM appeals WHERE id = ?", (appeal_id,))

    async def update_appeal_status(
        self,
        appeal_id: int,
        *,
        status: str,
        reviewer_id: int,
        admin_note: str | None = None,
    ) -> None:
        await self.db.execute(
            """
            UPDATE appeals
            SET status = ?,
                reviewer_id = ?,
                admin_note = COALESCE(?, admin_note),
                reviewed_at = ?
            WHERE id = ?
            """,
            (status, reviewer_id, admin_note, now_str(), appeal_id),
        )

    # ------------------------------------------------------------------
    # Nominations & Voting
    # ------------------------------------------------------------------
    async def create_nomination(
        self,
        *,
        title: str,
        period_type: str,
        description: str | None,
        created_by: int,
        nominee_profile_ids: list[int] | None = None,
    ) -> int:
        nom_id = await self.db.execute_insert(
            """
            INSERT INTO nominations (title, period_type, description, is_active, created_by, created_at)
            VALUES (?, ?, ?, 1, ?, ?)
            """,
            (title, period_type, description, created_by, now_str()),
        )
        if nominee_profile_ids:
            for pid in nominee_profile_ids:
                await self.db.execute(
                    "INSERT INTO nominees (nomination_id, profile_id) VALUES (?, ?) ON CONFLICT DO NOTHING",
                    (nom_id, pid),
                )
        return nom_id

    async def add_nominee(self, nomination_id: int, profile_id: int) -> None:
        await self.db.execute(
            "INSERT INTO nominees (nomination_id, profile_id) VALUES (?, ?) ON CONFLICT DO NOTHING",
            (nomination_id, profile_id),
        )

    async def get_nomination(self, nomination_id: int) -> dict[str, Any] | None:
        return await self.db.fetchone("SELECT * FROM nominations WHERE id = ?", (nomination_id,))

    async def list_nominations(self, active_only: bool = True) -> list[dict[str, Any]]:
        if active_only:
            return await self.db.fetchall("SELECT * FROM nominations WHERE is_active = 1 ORDER BY id DESC")
        return await self.db.fetchall("SELECT * FROM nominations ORDER BY id DESC LIMIT 20")

    async def get_nomination_standings(self, nomination_id: int) -> list[dict[str, Any]]:
        return await self.db.fetchall(
            """
            SELECT
                n.id AS nominee_id,
                p.id AS profile_id,
                p.tg_id,
                p.username,
                p.display_name,
                p.role_type,
                p.trades_count,
                COUNT(v.id) AS vote_count
            FROM nominees n
            JOIN profiles p ON p.id = n.profile_id
            LEFT JOIN votes v ON v.nominee_id = n.id
            WHERE n.nomination_id = ?
            GROUP BY n.id, p.id, p.tg_id, p.username, p.display_name, p.role_type, p.trades_count
            ORDER BY vote_count DESC, p.trades_count DESC
            """,
            (nomination_id,),
        )

    async def cast_vote(self, nomination_id: int, nominee_id: int, voter_tg_id: int) -> bool:
        row = await self.db.fetchone(
            """
            INSERT INTO votes (nomination_id, nominee_id, voter_tg_id, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (nomination_id, voter_tg_id) DO NOTHING
            RETURNING id
            """,
            (nomination_id, nominee_id, voter_tg_id, now_str()),
        )
        return row is not None

    async def get_user_vote(self, nomination_id: int, voter_tg_id: int) -> int | None:
        row = await self.db.fetchone(
            "SELECT nominee_id FROM votes WHERE nomination_id = ? AND voter_tg_id = ?",
            (nomination_id, voter_tg_id),
        )
        return int(row["nominee_id"]) if row else None

    async def close_nomination(self, nomination_id: int) -> dict[str, Any] | None:
        standings = await self.get_nomination_standings(nomination_id)
        winner_pid = standings[0]["profile_id"] if standings else None
        await self.db.execute(
            """
            UPDATE nominations
            SET is_active = 0,
                winner_profile_id = ?,
                closed_at = ?
            WHERE id = ?
            """,
            (winner_pid, now_str(), nomination_id),
        )
        return standings[0] if standings else None

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------
    async def get_stats(self) -> dict[str, int]:
        queries = {
            "users": "SELECT COUNT(*) FROM users",
            "banned_users": "SELECT COUNT(*) FROM users WHERE is_banned = 1",
            "blacklist_pending": "SELECT COUNT(*) FROM blacklist WHERE status = 'pending'",
            "blacklist_approved": "SELECT COUNT(*) FROM blacklist WHERE status = 'approved'",
            "blacklist_resolved": "SELECT COUNT(*) FROM blacklist WHERE status = 'resolved'",
            "profiles_approved": "SELECT COUNT(*) FROM profiles WHERE status = 'approved'",
            "profiles_pending": "SELECT COUNT(*) FROM profiles WHERE status = 'pending'",
            "appeals_pending": "SELECT COUNT(*) FROM appeals WHERE status = 'pending'",
            "active_nominations": "SELECT COUNT(*) FROM nominations WHERE is_active = 1",
        }
        stats: dict[str, int] = {}
        for key, sql in queries.items():
            val = await self.db.fetchval(sql)
            stats[key] = int(val or 0)
        return stats
