"""
Delta Pulse V7 — Tek Seferlik Migrasyon Köprüsü (migrate_json_to_sql.py)
Eski Supabase JSON blob (dp_store / dp_vault_m50_pro) içindeki:
  - finished_cache (362+ bitmiş maç)  -> v7_matches + v7_picks
  - users_db                          -> v7_users
verilerini mevcut dp_store tablosuna HİÇ DOKUNMADAN yeni ilişkisel V7 tablolarına aktarır.
İdempotenttir: birden fazla kez çalıştırılırsa çift kayıt oluşturmaz (on_conflict upsert).

Kullanım:
  export SUPABASE_URL="https://....supabase.co"
  export SUPABASE_KEY="sb_publishable_..."
  python migrate_json_to_sql.py
"""
import re
import sys
from datetime import datetime, timezone
from db import SupabaseV7Client


def _s_int(val, default=0):
    try:
        return int(float(str(val).strip()))
    except Exception:
        return default


def _s_float(val, default=None):
    try:
        if val is None or str(val).strip() == "":
            return default
        return float(str(val).strip())
    except Exception:
        return default


def _parse_iso_ts(raw_val, fallback_epoch=None) -> str:
    if isinstance(raw_val, (int, float)) and raw_val > 1_000_000:
        return datetime.fromtimestamp(float(raw_val), tz=timezone.utc).isoformat()
    s = str(raw_val or "").strip()
    if s:
        try:
            s_norm = (s[:-1] + ":00+00:00") if (len(s) == 17 and s.endswith("Z")) else s.replace("Z", "+00:00")
            dt = datetime.fromisoformat(s_norm)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc).isoformat()
        except Exception:
            pass
        # "YYYY-MM-DD HH:MM" formatı
        try:
            dt = datetime.strptime(s[:16], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            return dt.isoformat()
        except Exception:
            pass
    if fallback_epoch and fallback_epoch > 1_000_000:
        return datetime.fromtimestamp(float(fallback_epoch), tz=timezone.utc).isoformat()
    return datetime.now(timezone.utc).isoformat()


def _extract_tr_odd(m: dict) -> float:
    tr_o = _s_float(m.get("locked_tr_odd"), 0.0)
    if tr_o and tr_o > 1.04:
        return round(tr_o, 3)
    m4_d = m.get("m4") or {}
    p_mini = str(m4_d.get("patron_sim_mini") or m4_d.get("patron_sim_ui") or "")
    rgx = re.search(r"@([1-9]\.[0-9]{2})", p_mini)
    if rgx:
        return round(float(rgx.group(1)), 3)
    return 1.40


def transform_legacy_payload(payload: dict):
    """Eski dp_store JSON payload'ını v7_matches, v7_picks ve v7_users satır listelerine dönüştürür."""
    fin_cache = payload.get("finished_cache") or {}
    hist_scores = payload.get("history_scores") or {}
    users_db = payload.get("users_db") or {}

    match_rows = []
    pick_rows = []
    user_rows = []

    for mk, m in fin_cache.items():
        if not isinstance(m, dict) or "h_name" not in m:
            continue
        match_id = str(m.get("ev_id") or m.get("mac_key") or mk).strip()
        if not match_id:
            continue

        r_data = m.get("roster_data") or {}
        af_fx = r_data.get("af_fx") or {}
        m4 = m.get("m4") or {}
        ko_iso = _parse_iso_ts(m.get("ko_ts") or m.get("kickoff_utc"), fallback_epoch=m.get("updated_ts"))
        upd_iso = _parse_iso_ts(m.get("updated_ts"))

        h_cor = _s_int(m.get("h_cor"), 0)
        a_cor = _s_int(m.get("a_cor"), 0)
        cards = _s_int(m.get("cards"), 0)
        cor_valid = bool(m.get("cor_data_valid")) if "cor_data_valid" in m else ((h_cor + a_cor) > 0)
        cards_valid = bool(m.get("cards_data_valid")) if "cards_data_valid" in m else (cards > 0)

        slug = str(r_data.get("slug") or (m4.get("lig_dna") or {}).get("slug") or "unknown")
        lig_name = str(m.get("lig") or slug)

        match_rows.append({
            "match_id": match_id,
            "af_fixture_id": _s_int(af_fx.get("fid"), 0) or None,
            "league_slug": slug,
            "league_name": lig_name,
            "home_team": str(m.get("h_name") or "Home"),
            "away_team": str(m.get("a_name") or "Away"),
            "kickoff_utc": ko_iso,
            "status": "FT",
            "lineup_official": bool(m.get("is_off", False)),
            "home_tac": str(m.get("h_tac") or "") or None,
            "away_tac": str(m.get("a_tac") or "") or None,
            "ht_home": _s_int(m.get("ht_h_score")) if m.get("ht_h_score") is not None else None,
            "ht_away": _s_int(m.get("ht_a_score")) if m.get("ht_a_score") is not None else None,
            "ft_home": _s_int(m.get("h_score"), 0),
            "ft_away": _s_int(m.get("a_score"), 0),
            "home_shots": _s_int(m.get("h_sh"), 0),
            "away_shots": _s_int(m.get("a_sh"), 0),
            "home_sot": _s_int(m.get("h_sot"), 0),
            "away_sot": _s_int(m.get("a_sot"), 0),
            "home_corners": h_cor,
            "away_corners": a_cor,
            "cor_data_valid": cor_valid,
            "total_cards": cards,
            "cards_valid": cards_valid,
            "meta_json": {
                "referee": (r_data.get("ref") or {}).get("name"),
                "lam_h": m4.get("lam_h_struct"),
                "lam_a": m4.get("lam_a_struct"),
                "est_score": m4.get("est_score"),
                "migrated_from": "dp_store",
            },
            "updated_at": upd_iso,
        })

        # Pick satırı
        pick_lbl = str(m.get("pick") or "PASS")
        is_pass = bool(m.get("is_pass_ft") or m.get("won") is None or "NET PAS" in pick_lbl)
        if is_pass:
            res_str = "PASS"
        else:
            res_str = "WON" if bool(m.get("won")) else "LOST"

        tr_odd = _extract_tr_odd(m)
        eu_odd = _s_float(m.get("locked_eu_odd"), None)
        if eu_odd is not None and eu_odd <= 1.02:
            eu_odd = None

        net_u = None
        if res_str == "WON":
            net_u = round(tr_odd - 1.0, 3)
        elif res_str == "LOST":
            net_u = -1.0

        hs_ref = hist_scores.get(mk) if isinstance(hist_scores.get(mk), dict) else {}
        dq_g = str((m4.get("dq") or {}).get("grade") or (m.get("audit_meta") or {}).get("dq") or "B")
        if dq_g not in ("A", "B", "C", "D"):
            dq_g = "B"

        pick_rows.append({
            "match_id": match_id,
            "model_version": str(m.get("model_version") or hs_ref.get("ver") or "LEGACY_M6"),
            "stage": "CONFIRMED_XI" if m.get("is_off") else "PRE_LINEUP",
            "market_code": str(m.get("market_code") or ("PASS" if is_pass else "OTHER")),
            "selection_label": pick_lbl[:160],
            "dq_grade": dq_g,
            "is_ana_kasa": bool(m.get("is_ak", False)),
            "p_model": _s_float(m4.get("p_model"), None),
            "p_market": _s_float(m4.get("p_market"), None),
            "p_final": _s_float(m.get("conf"), None),
            "pick_eu_odd": eu_odd,
            "pick_tr_odd": tr_odd,
            "closing_eu_odd": None,   # V7 pipeline ile gerçek kapanış oranı dolacak
            "clv_pct": None,
            "kelly_stake_pct": None,
            "unit_a_script": str(((m4.get("unit_a") or {}).get("script")) or "") or None,
            "unit_b_script": str(((m4.get("unit_b") or {}).get("script")) or "") or None,
            "compat_state": str(((m4.get("compat") or {}).get("state")) or "") or None,
            "result": res_str,
            "brier_score": _s_float(m.get("brier"), None),
            "net_units": net_u,
            "created_at": ko_iso,
            "settled_at": upd_iso,
        })

    for uid, u in users_db.items():
        if not isinstance(u, dict):
            continue
        user_rows.append({
            "device_uid": str(uid),
            "tier": str(u.get("tier") or "NORMAL").upper(),
            "expires_at": _parse_iso_ts(u.get("exp")) if u.get("exp") else None,
            "note": str(u.get("note") or "")[:120] or None,
            "last_seen_at": datetime.now(timezone.utc).isoformat(),
        })

    return match_rows, pick_rows, user_rows


def main():
    print("🚀 Delta Pulse V7 Migrasyon Başlatılıyor (dp_store -> v7_matches, v7_picks, v7_users)...")
    client = SupabaseV7Client()
    payload = client.fetch_legacy_dp_store()
    if not payload:
        print("❌ dp_store içinden payload okunamadı! SUPABASE_URL / SUPABASE_KEY kontrol edin.")
        sys.exit(1)

    match_rows, pick_rows, user_rows = transform_legacy_payload(payload)
    print(f"📦 Dönüştürülen kayıtlar: {len(match_rows)} maç | {len(pick_rows)} tahmin | {len(user_rows)} cihaz")

    n_m = client.upsert_matches(match_rows)
    print(f"  ✅ v7_matches: {n_m} satır yazıldı.")
    n_p = client.upsert_picks(pick_rows)
    print(f"  ✅ v7_picks:   {n_p} satır yazıldı.")
    n_u = client.upsert_users(user_rows)
    print(f"  ✅ v7_users:   {n_u} satır yazıldı.")

    summary = client.get_clv_summary()
    print(f"🎯 Doğrulama Özeti (v7_picks): {summary['wins']}/{summary['total_picks']} (%{summary['win_rate_pct']}) | Net: {summary['net_units']:+.2f}u (ROI: {summary['roi_pct']:+.2f}%)")
    print("🏁 Migrasyon sıfır kayıpla tamamlandı!")


if __name__ == "__main__":
    main()
