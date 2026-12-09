"""
Delta Pulse V7 Quant Engine — Supabase PostgreSQL Veri Katmanı (db.py)
- Tek JSON blob yerine 4 ilişkisel tablo: v7_matches, v7_odds_snapshots, v7_picks, v7_users
- Atomik upsert (on_conflict), toplu (batch) yazım ve sadece-okuyan UI sorguları
- Sıfır açık anahtar: tüm kimlik bilgileri ortam değişkenlerinden veya st.secrets'tan okunur
"""
import os
import math
import requests
from requests.adapters import HTTPAdapter
from datetime import datetime, timezone


def _load_env_or_secret(key_name: str, default: str = "") -> str:
    val = os.environ.get(key_name, "").strip()
    if val:
        return val
    try:
        import streamlit as st
        if hasattr(st, "secrets") and key_name in st.secrets:
            return str(st.secrets[key_name]).strip()
    except Exception:
        pass
    return default


def _build_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": "DeltaPulse-V7-QuantEngine/1.0"})
    adapter = HTTPAdapter(pool_connections=20, pool_maxsize=20, max_retries=2)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s


def _clean_value(v):
    if isinstance(v, float):
        return None if (math.isnan(v) or math.isinf(v)) else v
    if isinstance(v, dict):
        return {str(k): _clean_value(val) for k, val in v.items() if str(k) != "mat"}
    if isinstance(v, (list, tuple, set)):
        return [_clean_value(x) for x in v]
    return v


def _clean_rows(rows):
    return [_clean_value(r) for r in rows if isinstance(r, dict)]


class SupabaseV7Client:
    """Supabase PostgREST üzerinden atomik ilişkisel DB istemcisi."""

    def __init__(self, url: str = "", key: str = ""):
        self.url = (url or _load_env_or_secret("SUPABASE_URL")).rstrip("/")
        self.key = key or _load_env_or_secret("SUPABASE_KEY")
        self.session = _build_session()
        if not self.url or not self.key:
            raise ValueError("SUPABASE_URL ve SUPABASE_KEY tanımlı olmalıdır.")

    def _headers(self, prefer: str = "") -> dict:
        h = {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if prefer:
            h["Prefer"] = prefer
        return h

    def _endpoint(self, table: str) -> str:
        return f"{self.url}/rest/v1/{table}"

    # ------------------------------------------------------------------
    # GENEL OKUMA & ATOMİK UPSERT
    # ------------------------------------------------------------------
    def select(self, table: str, params: dict = None, timeout: float = 8.0) -> list:
        r = self.session.get(
            self._endpoint(table),
            headers=self._headers(),
            params=params or {},
            timeout=timeout,
        )
        r.raise_for_status()
        data = r.json()
        return data if isinstance(data, list) else []

    def upsert_batch(
        self,
        table: str,
        rows: list,
        on_conflict: str,
        chunk_size: int = 100,
        timeout: float = 12.0,
    ) -> int:
        if not rows:
            return 0
        cleaned = _clean_rows(rows)
        total_written = 0
        headers = self._headers(prefer="resolution=merge-duplicates,return=minimal")
        url = f"{self._endpoint(table)}?on_conflict={on_conflict}"
        for i in range(0, len(cleaned), chunk_size):
            batch = cleaned[i : i + chunk_size]
            r = self.session.post(url, headers=headers, json=batch, timeout=timeout)
            if r.status_code not in (200, 201, 204):
                raise RuntimeError(f"Upsert hatası [{table}] HTTP {r.status_code}: {r.text[:300]}")
            total_written += len(batch)
        return total_written

    def insert_batch(self, table: str, rows: list, chunk_size: int = 100, timeout: float = 12.0) -> int:
        if not rows:
            return 0
        cleaned = _clean_rows(rows)
        total_written = 0
        headers = self._headers(prefer="return=minimal")
        url = self._endpoint(table)
        for i in range(0, len(cleaned), chunk_size):
            batch = cleaned[i : i + chunk_size]
            r = self.session.post(url, headers=headers, json=batch, timeout=timeout)
            if r.status_code not in (200, 201, 204):
                raise RuntimeError(f"Insert hatası [{table}] HTTP {r.status_code}: {r.text[:300]}")
            total_written += len(batch)
        return total_written

    # ------------------------------------------------------------------
    # ESKİ dp_store BLOB OKUYUCU (Yalnızca Migrasyon İçin)
    # ------------------------------------------------------------------
    def fetch_legacy_dp_store(self, doc_id: str = "dp_vault_m50_pro") -> dict:
        rows = self.select("dp_store", params={"id": f"eq.{doc_id}", "select": "payload"})
        if rows and isinstance(rows[0], dict) and isinstance(rows[0].get("payload"), dict):
            return rows[0]["payload"]
        return {}

    # ------------------------------------------------------------------
    # V7 TABLO YARDIMCILARI
    # ------------------------------------------------------------------
    def upsert_matches(self, match_rows: list) -> int:
        return self.upsert_batch("v7_matches", match_rows, on_conflict="match_id")

    def upsert_picks(self, pick_rows: list) -> int:
        return self.upsert_batch("v7_picks", pick_rows, on_conflict="match_id,model_version,stage")

    def insert_odds_snapshots(self, snap_rows: list) -> int:
        return self.insert_batch("v7_odds_snapshots", snap_rows)

    def upsert_users(self, user_rows: list) -> int:
        return self.upsert_batch("v7_users", user_rows, on_conflict="device_uid")

    # ------------------------------------------------------------------
    # SADECE OKUYAN UI SORGULARI (SELECT)
    # ------------------------------------------------------------------
    def get_active_bulletin_matches(self, limit: int = 120) -> list:
        return self.select(
            "v7_matches",
            params={
                "status": "in.(PRE,LIVE)",
                "order": "kickoff_utc.asc",
                "limit": str(limit),
            },
        )

    def get_recent_finished_matches(self, limit: int = 100) -> list:
        return self.select(
            "v7_matches",
            params={
                "status": "eq.FT",
                "order": "kickoff_utc.desc",
                "limit": str(limit),
            },
        )

    def get_picks_by_matches(self, match_ids: list) -> list:
        if not match_ids:
            return []
        joined = ",".join(str(m) for m in match_ids[:150])
        return self.select(
            "v7_picks",
            params={
                "match_id": f"in.({joined})",
                "order": "created_at.desc",
            },
        )

    def get_settled_picks(self, model_version: str = "", limit: int = 1000) -> list:
        params = {
            "result": "in.(WON,LOST,PASS,VOID_NO_DATA)",
            "order": "settled_at.desc.nullslast,created_at.desc",
            "limit": str(limit),
        }
        if model_version:
            params["model_version"] = f"eq.{model_version}"
        return self.select("v7_picks", params=params)

    def get_clv_summary(self, model_version: str = "") -> dict:
        """Gerçek kapanış oranına göre CLV & ROI özeti hesaplar."""
        rows = self.get_settled_picks(model_version=model_version, limit=2000)
        clv_vals = [float(r["clv_pct"]) for r in rows if r.get("clv_pct") is not None]
        active = [r for r in rows if r.get("result") in ("WON", "LOST")]
        wins = sum(1 for r in active if r.get("result") == "WON")
        net_u = sum(float(r.get("net_units") or 0.0) for r in active)
        brier_vals = [float(r["brier_score"]) for r in active if r.get("brier_score") is not None]
        return {
            "total_picks": len(active),
            "wins": wins,
            "win_rate_pct": round((wins * 100.0 / len(active)), 1) if active else 0.0,
            "net_units": round(net_u, 2),
            "roi_pct": round((net_u * 100.0 / len(active)), 2) if active else 0.0,
            "avg_brier": round(sum(brier_vals) / len(brier_vals), 4) if brier_vals else None,
            "clv_sample_n": len(clv_vals),
            "avg_clv_pct": round(sum(clv_vals) / len(clv_vals), 2) if clv_vals else None,
        }
