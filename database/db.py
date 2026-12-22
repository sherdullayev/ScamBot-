from pathlib import Path
from typing import Any
import aiosqlite
import asyncpg


SCHEMA_SQL_SQLITE = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    tg_id INTEGER PRIMARY KEY,
    username TEXT,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    is_banned INTEGER NOT NULL DEFAULT 0,
    joined_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS blacklist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_tg_id INTEGER,
    target_username TEXT,
    target_name TEXT,
    phone TEXT,
    card TEXT,
    category TEXT NOT NULL,
    amount TEXT,
    description TEXT NOT NULL,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    reject_reason TEXT,
    channel_msg_id INTEGER,
    reporter_id INTEGER NOT NULL,
    reviewer_id INTEGER,
    created_at TEXT NOT NULL,
    reviewed_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_blacklist_tg_id ON blacklist(target_tg_id);
CREATE INDEX IF NOT EXISTS idx_blacklist_username ON blacklist(target_username);
CREATE INDEX IF NOT EXISTS idx_blacklist_phone ON blacklist(phone);
CREATE INDEX IF NOT EXISTS idx_blacklist_card ON blacklist(card);
CREATE INDEX IF NOT EXISTS idx_blacklist_status ON blacklist(status);

CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tg_id INTEGER UNIQUE NOT NULL,
    username TEXT,
    display_name TEXT NOT NULL,
    role_type TEXT NOT NULL DEFAULT 'reseller',
    specialty TEXT NOT NULL,
    trades_count INTEGER NOT NULL DEFAULT 0,
    claimed_trades INTEGER NOT NULL DEFAULT 0,
    reviews_url TEXT,
    bio TEXT,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    reject_reason TEXT,
    channel_msg_id INTEGER,
    reviewer_id INTEGER,
    created_at TEXT NOT NULL,
    approved_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_profiles_username ON profiles(username);
CREATE INDEX IF NOT EXISTS idx_profiles_status ON profiles(status);

CREATE TABLE IF NOT EXISTS trade_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    tg_id INTEGER NOT NULL,
    trades_added INTEGER NOT NULL,
    note TEXT,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    reviewer_id INTEGER,
    created_at TEXT NOT NULL,
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS appeals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    blacklist_id INTEGER NOT NULL,
    applicant_id INTEGER NOT NULL,
    reason TEXT NOT NULL,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    admin_note TEXT,
    reviewer_id INTEGER,
    created_at TEXT NOT NULL,
    reviewed_at TEXT,
    FOREIGN KEY (blacklist_id) REFERENCES blacklist(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS nominations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    period_type TEXT NOT NULL,
    description TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    winner_profile_id INTEGER,
    created_by INTEGER,
    created_at TEXT NOT NULL,
    closed_at TEXT
);

CREATE TABLE IF NOT EXISTS nominees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nomination_id INTEGER NOT NULL,
    profile_id INTEGER NOT NULL,
    UNIQUE(nomination_id, profile_id),
    FOREIGN KEY (nomination_id) REFERENCES nominations(id) ON DELETE CASCADE,
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS votes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nomination_id INTEGER NOT NULL,
    nominee_id INTEGER NOT NULL,
    voter_tg_id INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(nomination_id, voter_tg_id),
    FOREIGN KEY (nomination_id) REFERENCES nominations(id) ON DELETE CASCADE,
    FOREIGN KEY (nominee_id) REFERENCES nominees(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


SCHEMA_SQL_POSTGRES = """
CREATE TABLE IF NOT EXISTS users (
    tg_id BIGINT PRIMARY KEY,
    username TEXT,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    is_banned INTEGER NOT NULL DEFAULT 0,
    joined_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS blacklist (
    id SERIAL PRIMARY KEY,
    target_tg_id BIGINT,
    target_username TEXT,
    target_name TEXT,
    phone TEXT,
    card TEXT,
    category TEXT NOT NULL,
    amount TEXT,
    description TEXT NOT NULL,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    reject_reason TEXT,
    channel_msg_id BIGINT,
    reporter_id BIGINT NOT NULL,
    reviewer_id BIGINT,
    created_at TEXT NOT NULL,
    reviewed_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_blacklist_tg_id ON blacklist(target_tg_id);
CREATE INDEX IF NOT EXISTS idx_blacklist_username ON blacklist(target_username);
CREATE INDEX IF NOT EXISTS idx_blacklist_phone ON blacklist(phone);
CREATE INDEX IF NOT EXISTS idx_blacklist_card ON blacklist(card);
CREATE INDEX IF NOT EXISTS idx_blacklist_status ON blacklist(status);

CREATE TABLE IF NOT EXISTS profiles (
    id SERIAL PRIMARY KEY,
    tg_id BIGINT UNIQUE NOT NULL,
    username TEXT,
    display_name TEXT NOT NULL,
    role_type TEXT NOT NULL DEFAULT 'reseller',
    specialty TEXT NOT NULL,
    trades_count INTEGER NOT NULL DEFAULT 0,
    claimed_trades INTEGER NOT NULL DEFAULT 0,
    reviews_url TEXT,
    bio TEXT,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    reject_reason TEXT,
    channel_msg_id BIGINT,
    reviewer_id BIGINT,
    created_at TEXT NOT NULL,
    approved_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_profiles_username ON profiles(username);
CREATE INDEX IF NOT EXISTS idx_profiles_status ON profiles(status);

CREATE TABLE IF NOT EXISTS trade_logs (
    id SERIAL PRIMARY KEY,
    profile_id INTEGER NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    tg_id BIGINT NOT NULL,
    trades_added INTEGER NOT NULL,
    note TEXT,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    reviewer_id BIGINT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS appeals (
    id SERIAL PRIMARY KEY,
    blacklist_id INTEGER NOT NULL REFERENCES blacklist(id) ON DELETE CASCADE,
    applicant_id BIGINT NOT NULL,
    reason TEXT NOT NULL,
    evidence_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    admin_note TEXT,
    reviewer_id BIGINT,
    created_at TEXT NOT NULL,
    reviewed_at TEXT
);

CREATE TABLE IF NOT EXISTS nominations (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    period_type TEXT NOT NULL,
    description TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    winner_profile_id INTEGER,
    created_by BIGINT,
    created_at TEXT NOT NULL,
    closed_at TEXT
);

CREATE TABLE IF NOT EXISTS nominees (
    id SERIAL PRIMARY KEY,
    nomination_id INTEGER NOT NULL REFERENCES nominations(id) ON DELETE CASCADE,
    profile_id INTEGER NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    UNIQUE(nomination_id, profile_id)
);

CREATE TABLE IF NOT EXISTS votes (
    id SERIAL PRIMARY KEY,
    nomination_id INTEGER NOT NULL REFERENCES nominations(id) ON DELETE CASCADE,
    nominee_id INTEGER NOT NULL REFERENCES nominees(id) ON DELETE CASCADE,
    voter_tg_id BIGINT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(nomination_id, voter_tg_id)
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def _to_pg_placeholders(sql: str) -> str:
    """SQLite '?' parametrlarini PostgreSQL '$1, $2, ...' ga aylantiradi."""
    out: list[str] = []
    idx = 1
    in_single_quote = False
    i = 0
    while i < len(sql):
        ch = sql[i]
        if ch == "'":
            out.append(ch)
            if in_single_quote and i + 1 < len(sql) and sql[i + 1] == "'":
                out.append("'")
                i += 1
            else:
                in_single_quote = not in_single_quote
        elif ch == "?" and not in_single_quote:
            out.append(f"${idx}")
            idx += 1
        else:
            out.append(ch)
        i += 1
    return "".join(out)


class Database:
    def __init__(self, db_path: Path, database_url: str | None = None):
        self.db_path = db_path
        self.database_url = database_url
        self.conn: aiosqlite.Connection | None = None
        self.pool: asyncpg.Pool | None = None

    @property
    def is_postgres(self) -> bool:
        return bool(self.database_url)

    async def connect(self) -> None:
        if self.database_url:
            self.pool = await asyncpg.create_pool(
                dsn=self.database_url,
                min_size=1,
                max_size=5,
                max_inactive_connection_lifetime=60,
                command_timeout=30,
            )
            async with self.pool.acquire() as conn:
                await conn.execute(SCHEMA_SQL_POSTGRES)
        else:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = await aiosqlite.connect(self.db_path)
            self.conn.row_factory = aiosqlite.Row
            await self.conn.executescript(SCHEMA_SQL_SQLITE)
            await self.conn.commit()

    async def close(self) -> None:
        if self.pool is not None:
            await self.pool.close()
            self.pool = None
        if self.conn is not None:
            await self.conn.close()
            self.conn = None

    async def execute(self, sql: str, params: tuple[Any, ...] = ()) -> None:
        if self.pool is not None:
            pg_sql = _to_pg_placeholders(sql)
            async with self.pool.acquire() as conn:
                await conn.execute(pg_sql, *params)
            return
        assert self.conn is not None
        await self.conn.execute(sql, params)
        await self.conn.commit()

    async def execute_insert(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        if self.pool is not None:
            pg_sql = _to_pg_placeholders(sql).rstrip().rstrip(";") + " RETURNING id"
            async with self.pool.acquire() as conn:
                new_id = await conn.fetchval(pg_sql, *params)
            return int(new_id)
        assert self.conn is not None
        cur = await self.conn.execute(sql, params)
        await self.conn.commit()
        return int(cur.lastrowid)

    async def fetchone(self, sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        if self.pool is not None:
            pg_sql = _to_pg_placeholders(sql)
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(pg_sql, *params)
            return dict(row) if row else None
        assert self.conn is not None
        cur = await self.conn.execute(sql, params)
        row = await cur.fetchone()
        return dict(row) if row else None

    async def fetchall(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        if self.pool is not None:
            pg_sql = _to_pg_placeholders(sql)
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(pg_sql, *params)
            return [dict(r) for r in rows]
        assert self.conn is not None
        cur = await self.conn.execute(sql, params)
        rows = await cur.fetchall()
        return [dict(r) for r in rows]

    async def fetchval(self, sql: str, params: tuple[Any, ...] = ()) -> Any:
        if self.pool is not None:
            pg_sql = _to_pg_placeholders(sql)
            async with self.pool.acquire() as conn:
                return await conn.fetchval(pg_sql, *params)
        assert self.conn is not None
        cur = await self.conn.execute(sql, params)
        row = await cur.fetchone()
        return row[0] if row else None
