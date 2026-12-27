"""
Delta Pulse V7 Quant Engine — Otomatik Arka Plan Veri & CLV Pipeline'ı (pipeline.py)
- GitHub Actions cron (her 15 dk) ile çalışır; Streamlit UI'dan %100 bağımsızdır.
- Yaptığı işler:
  1) ESPN'den 20+ lig/kupa fikstür ve canlı/biten skorları çeker -> v7_matches upsert
  2) The-Odds-API'den 4-Kıta (EU, UK, US, AU) No-Vig + BTTS + Totals oranlarını çeker -> v7_odds_snapshots insert
     * Kickoff'a <= 20 dk kala snapshot_type='CLOSING' olarak işaretlenir!
  3) Yaklaşan maçlar için quant_engine.evaluate_match_v7() çalıştırır -> v7_picks upsert
  4) CLOSING oranı yakalanan PENDING pick'ler için gerçek CLV = ((pick_eu_odd / closing_eu_odd) - 1) * 100 yazar
  5) Biten (FT) maçların PENDING pick'lerini sonuçlandırır (WON/LOST/Brier/net_units)
"""
import os
import sys
import requests
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from db import SupabaseV7Client
import quant_engine as qe

ACTIVE_LEAGUES = [
    ("uefa.champions", "🏆 UEFA ŞAMPİYONLAR LİGİ"),
    ("uefa.europa", "🏆 UEFA AVRUPA LİGİ"),
    ("uefa.europa.conf", "🏆 UEFA KONFERANS LİGİ"),
    ("tur.1", "TÜRKİYE SÜPER LİG"),
    ("tur.2", "TÜRKİYE 1. LİG"),
    ("eng.1", "İNGİLTERE PREMIER LİG"),
    ("eng.2", "İNGİLTERE CHAMPIONSHIP"),
    ("esp.1", "İSPANYA LA LIGA"),
    ("esp.2", "İSPANYA LA LIGA 2"),
    ("ita.1", "İTALYA SERIE A"),
    ("ita.2", "İTALYA SERIE B"),
    ("ger.1", "ALMANYA BUNDESLIGA"),
    ("ger.2", "ALMANYA BUNDESLIGA 2"),
    ("fra.1", "FRANSA LIGUE 1"),
    ("fra.2", "FRANSA LIGUE 2"),
    ("ned.1", "HOLLANDA EREDIVISIE"),
    ("ned.2", "HOLLANDA EERSTE DIVISIE"),
    ("por.1", "PORTEKİZ LIGA"),
    ("sco.1", "İSKOÇYA PREMIERSHIP"),
]

ODDS_API_SPORTS = [
    "soccer_uefa_champs_league", "soccer_uefa_europa_league", "soccer_uefa_europa_conference_league",
    "soccer_turkey_super_league", "soccer_turkey_1_lig",
    "soccer_epl", "soccer_efl_champ", "soccer_spl",
    "soccer_spain_la_liga", "soccer_spain_segunda_division",
    "soccer_italy_serie_a", "soccer_italy_serie_b",
    "soccer_germany_bundesliga", "soccer_germany_bundesliga2",
    "soccer_france_ligue_one", "soccer_france_ligue_two",
    "soccer_netherlands_eredivisie", "soccer_netherlands_eerste_divisie",
    "soccer_portugal_primeira_liga",
]

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"})


def _get_stat(comp_side: dict, keys: list) -> int:
    for st in ((comp_side or {}).get("statistics") or []):
        if st.get("name") in keys:
            return qe.safe_int(st.get("displayValue"), 0)
    return 0


def fetch_espn_events(league_tuple):
    slug, lig_name = league_tuple
    base_url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard"
    today_tr = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y%m%d")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    }
    merged = {}
    for url in (base_url, f"{base_url}?dates={today_tr}"):
        try:
            r = requests.get(url, headers=headers, timeout=10.0)
            if r.status_code != 200:
                print(f"⚠️ ESPN HTTP {r.status_code} [{slug}]")
                continue
            for ev in (r.json().get("events") or []):
                eid = str(ev.get("id") or "")
                if eid:
                    merged[eid] = ev
        except Exception as e:
            print(f"⚠️ ESPN hata [{slug}]: {e}")
    return slug, lig_name, list(merged.values())


def fetch_odds_api_map(api_key: str) -> dict:
    if not api_key:
        print("⚠️ THE_ODDS_API_KEY tanımlı değil, oran çekimi atlanıyor.")
        return {}

    # Ön yoklama (Probe): kota bitik veya <= 50 ise kalan 18 lige hiç istek atma
    try:
        r_chk = SESSION.get(f"https://api.the-odds-api.com/v4/sports/?apiKey={api_key}", timeout=5.0)
        rem_h = r_chk.headers.get("x-requests-remaining")
        if r_chk.status_code in (401, 402, 429) or (rem_h is not None and str(rem_h).isdigit() and int(rem_h) <= 50):
            print(f"🛡️ OddsAPI kota freni devrede (HTTP:{r_chk.status_code} | Kalan:{rem_h}) — tarama atlandı.")
            return {}
    except Exception:
        return {}

    def _one(sp):
        url = f"https://api.the-odds-api.com/v4/sports/{sp}/odds/?regions=eu,uk&markets=h2h,totals,btts&oddsFormat=decimal&apiKey={api_key}"
        try:
            r = SESSION.get(url, timeout=6.0)
            if r.status_code == 200:
                return r.json() or []
            if r.status_code in (401, 402, 429):
                return []
            if r.status_code == 422:
                url2 = f"https://api.the-odds-api.com/v4/sports/{sp}/odds/?regions=eu,uk&markets=h2h,totals&oddsFormat=decimal&apiKey={api_key}"
                r2 = SESSION.get(url2, timeout=5.0)
                if r2.status_code == 200:
                    return r2.json() or []
        except Exception:
            pass
        return []

    eu_k = {"pinnacle", "marathonbet", "betclic", "unibet_eu", "1xbet", "winamax_fr", "coolbet"}
    uk_k = {"williamhill", "betfair_ex_uk", "skybet", "paddypower", "ladbrokes_uk", "virginbet"}
    us_k = {"draftkings", "fanduel", "betmgm", "caesars", "bovada", "betrivers"}
    au_k = {"sportsbet", "tab", "pointsbetau", "neds", "ladbrokes_au"}

    out = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for items in ex.map(_one, ODDS_API_SPORTS):
            for it in items:
                hk = qe.norm_team_key(it.get("home_team"))
                ak = qe.norm_team_key(it.get("away_team"))
                if not hk or not ak:
                    continue
                bms = it.get("bookmakers") or []
                if not bms:
                    continue
                h_l, d_l, a_l, o25_l, u25_l, by_l, bn_l = [], [], [], [], [], [], []
                reg_h = {"eu": [], "uk": [], "us": [], "au": []}
                for b in bms:
                    bk = str(b.get("key") or "").lower()
                    bh = bd = ba = 0.0
                    for m in (b.get("markets") or []):
                        mk = m.get("key")
                        if mk == "h2h":
                            for o in (m.get("outcomes") or []):
                                p = qe.safe_float(o.get("price"), 0.0)
                                nm = str(o.get("name") or "")
                                if "draw" in nm.lower(): bd = p
                                elif qe.norm_team_key(nm) == hk: bh = p
                                elif qe.norm_team_key(nm) == ak: ba = p
                        elif mk == "totals":
                            for o in (m.get("outcomes") or []):
                                if abs(qe.safe_float(o.get("point"), 0.0) - 2.5) < 0.05:
                                    p = qe.safe_float(o.get("price"), 0.0)
                                    if "over" in str(o.get("name") or "").lower(): o25_l.append(p)
                                    elif "under" in str(o.get("name") or "").lower(): u25_l.append(p)
                        elif mk == "btts":
                            for o in (m.get("outcomes") or []):
                                p = qe.safe_float(o.get("price"), 0.0)
                                nl = str(o.get("name") or "").strip().lower()
                                if nl == "yes": by_l.append(p)
                                elif nl == "no": bn_l.append(p)
                    if bh > 1.02 and bd > 1.02 and ba > 1.02:
                        h_l.append(bh); d_l.append(bd); a_l.append(ba)
                        inv3 = (1.0 / bh) + (1.0 / bd) + (1.0 / ba)
                        ph_nv = ((1.0 / bh) / inv3) * 100.0
                        if bk in eu_k: reg_h["eu"].append(ph_nv)
                        elif bk in uk_k: reg_h["uk"].append(ph_nv)
                        elif bk in us_k: reg_h["us"].append(ph_nv)
                        elif bk in au_k: reg_h["au"].append(ph_nv)

                if not h_l:
                    continue
                dh, dd, da = qe.harm_odd_avg(h_l), qe.harm_odd_avg(d_l), qe.harm_odd_avg(a_l)
                inv3 = (1.0 / dh) + (1.0 / dd) + (1.0 / da)
                nv_h = round(((1.0 / dh) / inv3) * 100.0, 2)
                nv_d = round(((1.0 / dd) / inv3) * 100.0, 2)
                nv_a = round(((1.0 / da) / inv3) * 100.0, 2)

                do25, du25 = qe.harm_odd_avg(o25_l), qe.harm_odd_avg(u25_l)
                nv_o25 = round(((1.0 / do25) / ((1.0 / do25) + (1.0 / du25))) * 100.0, 2) if (do25 > 1.02 and du25 > 1.02) else 0.0

                dby, dbn = qe.harm_odd_avg(by_l), qe.harm_odd_avg(bn_l)
                nv_btts = round(((1.0 / dby) / ((1.0 / dby) + (1.0 / dbn))) * 100.0, 2) if (dby > 1.02 and dbn > 1.02) else 0.0

                reg_means = [sum(v) / len(v) for v in reg_h.values() if v]
                reg_spread = round(max(reg_means) - min(reg_means), 2) if len(reg_means) >= 2 else 0.0

                out[f"{hk}_{ak}"] = {
                    "source": "ODDS_API",
                    "bm_count": len(h_l),
                    "reg_spread": reg_spread,
                    "nv_home": nv_h, "nv_draw": nv_d, "nv_away": nv_a,
                    "nv_o25": nv_o25, "nv_btts": nv_btts,
                    "dec_home": dh, "dec_draw": dd, "dec_away": da,
                    "dec_o25": do25 or None, "dec_u25": du25 or None,
                    "dec_btts_yes": dby or None, "dec_btts_no": dbn or None,
                }
    return out


def _pick_closing_odd_for_market(mc: str, oa: dict):
    if not oa:
        return None
    if mc == "BTTS_YES": return oa.get("dec_btts_yes")
    if mc == "BTTS_NO": return oa.get("dec_btts_no")
    if mc == "FT_O25": return oa.get("dec_o25")
    if mc == "FT_U25": return oa.get("dec_u25")
    if mc == "HOME_WIN": return oa.get("dec_home")
    if mc == "AWAY_WIN": return oa.get("dec_away")
    return None


def run_pipeline():
    now_utc = datetime.now(timezone.utc)
    print(f"🚀 [V7 Pipeline] Başlatıldı: {now_utc.isoformat()}")
    db = SupabaseV7Client()
    oa_key = os.environ.get("THE_ODDS_API_KEY", "").strip()
    _force_oa = os.environ.get("FORCE_ODDS_API", "").strip() == "1"
    _in_oa_window = (now_utc.minute < 15 and now_utc.hour in (8, 12, 16, 20))
    if _force_oa or _in_oa_window:
        oa_map = fetch_odds_api_map(oa_key)
    else:
        print(f"🛡️ OddsAPI pencere dışı (UTC {now_utc.strftime('%H:%M')}) — 0 kredi ile sadece ESPN/FT akışı çalışıyor.")
        oa_map = {}
    print(f"🌍 4-Kıta OddsAPI haritası: {len(oa_map)} maç")

    match_rows = []
    snap_rows = []
    pick_rows = []
    ft_lookup = {}
    closing_odds_by_match = {}

    with ThreadPoolExecutor(max_workers=10) as ex:
        sb_res = list(ex.map(fetch_espn_events, ACTIVE_LEAGUES))

    print(f"📡 ESPN toplam ham maç: {sum(len(x[2]) for x in sb_res)}")
    seen_ids = set()
    for slug, lig_name, events in sb_res:
        for ev in events:
            ev_id = str(ev.get("id") or "").strip()
            if not ev_id or ev_id in seen_ids:
                continue
            seen_ids.add(ev_id)

            comp = (ev.get("competitions") or [{}])[0]
            st_type = (comp.get("status") or ev.get("status") or {}).get("type") or {}
            state = str(st_type.get("state") or "pre").lower()
            st_name = str(st_type.get("name") or "").upper()
            if any(x in st_name for x in ("POSTPONED", "CANCELED", "ABANDONED")):
                continue

            comps = comp.get("competitors") or []
            if len(comps) < 2:
                continue
            hc = next((x for x in comps if x.get("homeAway") == "home"), comps[0])
            ac = next((x for x in comps if x.get("homeAway") == "away"), comps[1])
            h_name = str((hc.get("team") or {}).get("shortDisplayName") or (hc.get("team") or {}).get("name") or "Home")
            a_name = str((ac.get("team") or {}).get("shortDisplayName") or (ac.get("team") or {}).get("name") or "Away")

            ko_raw = str(ev.get("date") or "").strip()
            if len(ko_raw) == 17 and ko_raw.endswith("Z"):
                ko_raw = ko_raw[:-1] + ":00+00:00"
            else:
                ko_raw = ko_raw.replace("Z", "+00:00")
            try:
                ko_dt = datetime.fromisoformat(ko_raw).astimezone(timezone.utc)
            except Exception as e:
                print(f"⚠️ Tarih parse hatası [{ev_id}]: {ko_raw} -> {e}")
                continue
            mins_to_ko = (ko_dt - now_utc).total_seconds() / 60.0

            status_v7 = "FT" if state == "post" else ("LIVE" if state == "in" else "PRE")
            h_sc = qe.safe_int(hc.get("score"), 0) if status_v7 in ("LIVE", "FT") else None
            a_sc = qe.safe_int(ac.get("score"), 0) if status_v7 in ("LIVE", "FT") else None
            h_cor = _get_stat(hc, ["wonCorners", "corners"])
            a_cor = _get_stat(ac, ["wonCorners", "corners"])
            cards = _get_stat(hc, ["yellowCards", "yellowCard"]) + _get_stat(ac, ["yellowCards", "yellowCard"]) + _get_stat(hc, ["redCards", "redCard"]) + _get_stat(ac, ["redCards", "redCard"])

            match_rows.append({
                "match_id": ev_id,
                "league_slug": slug,
                "league_name": lig_name,
                "home_team": h_name,
                "away_team": a_name,
                "kickoff_utc": ko_dt.isoformat(),
                "status": status_v7,
                "ft_home": h_sc,
                "ft_away": a_sc,
                "home_shots": _get_stat(hc, ["totalShots", "shotsSummary"]),
                "away_shots": _get_stat(ac, ["totalShots", "shotsSummary"]),
                "home_sot": _get_stat(hc, ["shotsOnTarget", "onGoal"]),
                "away_sot": _get_stat(ac, ["shotsOnTarget", "onGoal"]),
                "home_corners": h_cor,
                "away_corners": a_cor,
                "cor_data_valid": (h_cor + a_cor) > 0,
                "total_cards": cards,
                "cards_valid": cards > 0,
                "updated_at": now_utc.isoformat(),
            })

            if status_v7 == "FT":
                ft_lookup[ev_id] = {
                    "ft_home": h_sc or 0, "ft_away": a_sc or 0,
                    "tot_cor": h_cor + a_cor, "cor_valid": (h_cor + a_cor) > 0,
                    "tot_cards": cards, "cards_valid": cards > 0,
                }
                continue

            oa_key_m = f"{qe.norm_team_key(h_name)}_{qe.norm_team_key(a_name)}"
            oa_m = qe.match_in_odds_map(h_name, a_name, oa_map)
            if oa_m and status_v7 == "PRE" and -5 <= mins_to_ko <= 1440:
                snap_type = "CLOSING" if mins_to_ko <= 20 else ("OPENING" if mins_to_ko >= 360 else "INTRADAY")
                snap_rows.append({
                    "match_id": ev_id,
                    "snapshot_type": snap_type,
                    **oa_m,
                    "captured_at": now_utc.isoformat(),
                })
                if snap_type == "CLOSING":
                    closing_odds_by_match[ev_id] = oa_m

                # Quant değerlendirme ve pick üretimi
                ctx = {
                    "league_slug": slug, "home_team": h_name, "away_team": a_name,
                    "h_mom": qe.true_form_momentum(hc.get("form", "")),
                    "a_mom": qe.true_form_momentum(ac.get("form", "")),
                    "lineup_official": False,
                }
                pick_res = qe.evaluate_match_v7(ctx, oa_m, odd_mode="IDDAA_130")
                pick_res["match_id"] = ev_id
                pick_rows.append(pick_res)

    if match_rows:
        n_m = db.upsert_matches(match_rows)
        print(f"  ✅ v7_matches upsert: {n_m}")
    if snap_rows:
        n_s = db.insert_odds_snapshots(snap_rows)
        print(f"  ✅ v7_odds_snapshots insert: {n_s} (CLOSING: {len(closing_odds_by_match)})")
    if pick_rows:
        n_p = db.upsert_picks(pick_rows)
        print(f"  ✅ v7_picks upsert: {n_p}")

    # 4) Gerçek CLV Güncellemesi & FT Sonuçlandırma (PENDING Pick'ler)
    pending = db.select("v7_picks", params={"result": "eq.PENDING", "limit": "500"})
    updates = []
    for p in pending:
        mid = str(p.get("match_id") or "")
        changed = False
        upd = dict(p)

        # Kapanış oranı (CLV) yakalandıysa kaydet
        if mid in closing_odds_by_match and not upd.get("closing_eu_odd"):
            c_odd = _pick_closing_odd_for_market(upd.get("market_code"), closing_odds_by_match[mid])
            if c_odd and c_odd > 1.02:
                upd["closing_eu_odd"] = round(float(c_odd), 3)
                upd["clv_pct"] = qe.compute_clv_pct(qe.safe_float(upd.get("pick_eu_odd")), float(c_odd))
                changed = True

        # Maç bittiyse sonuçlandır
        if mid in ft_lookup:
            ft = ft_lookup[mid]
            res = qe.evaluate_ft_outcome(
                upd.get("market_code"), ft["ft_home"], ft["ft_away"],
                ft["tot_cor"], ft["tot_cards"], ft["cor_valid"], ft["cards_valid"]
            )
            upd["result"] = res
            upd["settled_at"] = now_utc.isoformat()
            if res in ("WON", "LOST"):
                p_fin = qe.safe_float(upd.get("p_final"), 60.0) / 100.0
                tr_o = qe.safe_float(upd.get("pick_tr_odd"), 1.35)
                upd["brier_score"] = round((p_fin - (1.0 if res == "WON" else 0.0)) ** 2, 4)
                upd["net_units"] = round(tr_o - 1.0, 3) if res == "WON" else -1.0
            changed = True

        if changed:
            upd.pop("id", None)
            updates.append(upd)

    if updates:
        n_u = db.upsert_picks(updates)
        print(f"  ✅ v7_picks CLV/FT güncelleme: {n_u}")

    print("🏁 [V7 Pipeline] Tamamlandı.")


if __name__ == "__main__":
    run_pipeline()
