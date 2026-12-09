"""
Delta Pulse V7.3 Quant Engine — Kompakt KPI + Zengin Read-Only Streamlit Arayüzü (app_v7.py)
- Veritabanına ASLA yazmaz (100% Read-Only SQL: v7_matches, v7_picks, v7_odds_snapshots).
- @st.cache_resource + @st.cache_data(ttl=60) ile anlık sayfa yüklemesi.
- Kompakt 2 satırlı üst KPI şeridi (Karne yanında % isabet, Sabit Kasa/ROI, CLV, Brier, Aktif Bülten)
- 4-Kıta No-Vig olasılık & oran şeridi + Açılış->Güncel oran hareketi
- Açılır panelde On-Demand 2D Yeşil Taktik Futbol Sahası (ESPN İlk 11, diziliş, forma no, eksikler & istatistik)
"""
from datetime import datetime, timedelta, timezone
import html
import math
import requests
import streamlit as st
from db import SupabaseV7Client

TR_TZ = timezone(timedelta(hours=3))

st.set_page_config(
    page_title="Delta Pulse V7 — Sharp Odds & Quant Engine",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
header[data-testid="stHeader"], .stAppHeader, .stAppToolbar, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"], #MainMenu, footer {
    display: none !important; visibility: hidden !important; height: 0px !important;
}
.block-container { padding-top: 0.6rem !important; padding-bottom: 1.8rem !important; max-width: 1220px !important; }

/* Kompakt 2 Satırlı KPI Şeridi */
.kpi-grid-r1 {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px;
    margin-bottom: 7px;
}
.kpi-grid-r2 {
    display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px;
    margin-bottom: 12px;
}
.kpi-box {
    background: #161b22; border: 1px solid #30363d; border-radius: 9px;
    padding: 7px 12px; display: flex; justify-content: space-between; align-items: center;
}
.kpi-lbl { font-size: 11px; color: #8b949e; font-weight: 700; letter-spacing: 0.2px; }
.kpi-val { font-size: 15px; color: #f0f6fc; font-weight: 800; line-height: 1.2; }
.kpi-pct { font-size: 12.5px; color: #56d364; font-weight: 800; margin-left: 5px; }
.kpi-sub { font-size: 11px; color: #79c0ff; font-weight: 700; text-align: right; }
.kpi-sub-neg { color: #ff7b72; }
.kpi-sub-pos { color: #56d364; }
@media (max-width: 680px) {
    .kpi-grid-r1 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .kpi-grid-r2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .kpi-val { font-size: 13.5px; }
}

.dp-card {
    background: #161b22; border: 1px solid #30363d; border-radius: 12px;
    padding: 13px 16px; margin-bottom: 6px; color: #e6edf3; font-size: 13px; line-height: 1.5;
    box-shadow: 0 3px 12px rgba(0,0,0,0.28);
}
.dp-ak { border-left: 5px solid #58a6ff !important; background: linear-gradient(90deg, rgba(56,139,253,0.18) 0%, rgba(22,27,34,0.97) 65%) !important; }
.dp-green { border-left: 5px solid #3fb950 !important; background: linear-gradient(90deg, rgba(46,160,67,0.16) 0%, rgba(22,27,34,0.97) 65%) !important; }
.dp-orange { border-left: 5px solid #d29922 !important; background: linear-gradient(90deg, rgba(210,153,34,0.15) 0%, rgba(22,27,34,0.97) 65%) !important; }
.dp-red { border-left: 5px solid #f85149 !important; background: linear-gradient(90deg, rgba(248,81,73,0.12) 0%, rgba(22,27,34,0.97) 65%) !important; }
.dp-live { border-left: 5px solid #ff4d4f !important; background: linear-gradient(90deg, rgba(218,54,51,0.22) 0%, rgba(22,27,34,0.97) 65%) !important; }
.dp-pill {
    padding: 3px 9px; border-radius: 6px; font-size: 11px; font-weight: 800;
    background: rgba(13,17,23,0.85); border: 1px solid rgba(255,255,255,0.14);
}
.dp-odds-grid {
    display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px;
    margin: 8px 0 8px 0;
}
.dp-odd-box {
    background: rgba(13,17,23,0.75); border: 1px solid #30363d; border-radius: 8px;
    padding: 5px 8px; text-align: center;
}
.dp-odd-lbl { font-size: 10px; color: #8b949e; font-weight: 700; text-transform: uppercase; letter-spacing: 0.4px; }
.dp-odd-val { font-size: 13px; color: #f0f6fc; font-weight: 800; margin-top: 1px; }
.dp-odd-sub { font-size: 10.5px; color: #79c0ff; }
.dp-meta-strip {
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    font-size: 11.5px; color: #9da7b3; margin-top: 6px;
}
.dp-tag {
    background: rgba(48,54,61,0.55); border: 1px solid rgba(255,255,255,0.08);
    padding: 2px 7px; border-radius: 5px; font-size: 11px; color: #c9d1d9;
}
.dp-tag-warn { background: rgba(248,81,73,0.18); border-color: rgba(248,81,73,0.45); color: #ff7b72; }
.dp-tag-ok { background: rgba(63,185,80,0.16); border-color: rgba(63,185,80,0.4); color: #56d364; }

.dp-side-row {
    margin-top: 6px; padding: 6px 10px; border-radius: 7px;
    background: rgba(13,17,23,0.68); border: 1px dashed #30363d;
    font-size: 12px; color: #c9d1d9; display: flex; flex-wrap: wrap;
    justify-content: space-between; align-items: center; gap: 6px;
}
.dp-side-badge {
    color: #d29922; font-weight: 800;
}
.dp-side-alt {
    font-size: 11px; color: #8b949e;
}

/* 2D Yeşil Taktik Futbol Sahası */
.pitch-wrap {
    position: relative; width: 100%; max-width: 780px; margin: 8px auto;
    aspect-ratio: 16 / 10; min-height: 360px;
    background: repeating-linear-gradient(90deg, #1b5e20 0px, #1b5e20 42px, #216e27 42px, #216e27 84px);
    border: 2px solid rgba(255,255,255,0.72); border-radius: 10px; overflow: hidden;
    box-shadow: inset 0 0 30px rgba(0,0,0,0.35), 0 6px 18px rgba(0,0,0,0.4);
}
.pitch-midline {
    position: absolute; top: 0; bottom: 0; left: 50%; width: 2px;
    background: rgba(255,255,255,0.55); transform: translateX(-50%);
}
.pitch-circle {
    position: absolute; top: 50%; left: 50%; width: 92px; height: 92px;
    border: 2px solid rgba(255,255,255,0.55); border-radius: 50%;
    transform: translate(-50%, -50%);
}
.pitch-box-l {
    position: absolute; top: 22%; bottom: 22%; left: 0; width: 14%;
    border: 2px solid rgba(255,255,255,0.55); border-left: none;
}
.pitch-box-r {
    position: absolute; top: 22%; bottom: 22%; right: 0; width: 14%;
    border: 2px solid rgba(255,255,255,0.55); border-right: none;
}
.pitch-player {
    position: absolute; transform: translate(-50%, -50%);
    display: flex; flex-direction: column; align-items: center; z-index: 3;
    width: 74px; text-align: center;
}
.pitch-dot {
    width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center;
    justify-content: center; font-size: 11px; font-weight: 900; color: #fff;
    border: 2px solid #ffffff; box-shadow: 0 2px 6px rgba(0,0,0,0.55);
}
.pitch-dot-h { background: #1f6feb; }
.pitch-dot-a { background: #da3633; }
.pitch-dot-gk { background: #d29922; color: #0d1117; }
.pitch-name {
    margin-top: 2px; padding: 1px 4px; border-radius: 4px;
    background: rgba(13,17,23,0.82); color: #f0f6fc; font-size: 9.5px; font-weight: 700;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 76px;
}
.pitch-header {
    display: flex; justify-content: space-between; align-items: center;
    padding: 6px 10px; background: #0d1117; border: 1px solid #30363d;
    border-radius: 8px; margin-bottom: 6px; font-size: 12px; font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

SCRIPT_TR = {
    "3_1_FAV_OPEN": "Açık & Favori Dominant (3-1 Tarzı)",
    "2_0_FAV_DOM": "Kontrollü Favori Üstünlüğü (2-0 Tarzı)",
    "2_1_BTTS_OVER": "Karşılıklı Gol & Tempolu (2-1 Tarzı)",
    "1_0_TACTICAL_UNDER": "Taktiksel & Düşük Skor (1-0 / 0-0)",
    "BALANCED": "Dengeli / Kararsız Senaryo",
}

COMPAT_TR = {
    "EXACT_CONSENSUS": "✅ Tam Mutabakat (Büro = Saha)",
    "COMPATIBLE_BRIDGE": "🟢 Uyumlu Köprü (Aynı Yön)",
    "BOOK_LEAD": "🟡 Büro Öncülüğü (Saha Dengeli)",
    "FIELD_LEAD": "🟡 Saha Öncülüğü (Büro Dengeli)",
    "NEUTRAL_IDLE": "⚪ Nötr / Avantaj Yok",
    "HARD_CONFLICT": "🔴 Sert Çatışma / Tuzak Kalkanı",
}


@st.cache_resource
def get_db_client() -> SupabaseV7Client:
    return SupabaseV7Client()


@st.cache_data(ttl=60, show_spinner=False)
def load_v7_dashboard_data():
    db = get_db_client()
    active_matches = db.get_active_bulletin_matches(limit=150)
    finished_matches = db.get_recent_finished_matches(limit=120)

    active_ids = [str(m["match_id"]) for m in active_matches if m.get("match_id")]
    active_picks = db.get_picks_by_matches(active_ids) if active_ids else []

    snaps_latest = {}
    snaps_opening = {}
    snaps_history = {}
    if active_ids:
        for i in range(0, len(active_ids), 40):
            chunk = active_ids[i : i + 40]
            try:
                rows = db.select(
                    "v7_odds_snapshots",
                    params={
                        "match_id": f"in.({','.join(chunk)})",
                        "order": "captured_at.desc",
                        "limit": "400",
                    },
                )
            except Exception:
                rows = []
            for r in rows:
                mid = str(r.get("match_id") or "")
                if not mid:
                    continue
                if mid not in snaps_latest:
                    snaps_latest[mid] = r
                snaps_opening[mid] = r
                snaps_history.setdefault(mid, []).append(r)

    settled_picks = db.get_settled_picks(limit=1500)
    clv_summary = db.get_clv_summary()
    return {
        "active_matches": active_matches,
        "finished_matches": finished_matches,
        "active_picks": active_picks,
        "snaps_latest": snaps_latest,
        "snaps_opening": snaps_opening,
        "snaps_history": snaps_history,
        "settled_picks": settled_picks,
        "clv_summary": clv_summary,
        "loaded_at": datetime.now(TR_TZ).strftime("%d.%m.%Y %H:%M:%S"),
    }


@st.cache_data(ttl=120, show_spinner=False)
def fetch_espn_match_detail(league_slug: str, match_id: str) -> dict:
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_slug}/summary?event={match_id}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    }
    try:
        r = requests.get(url, headers=headers, timeout=7.0)
        if r.status_code != 200:
            return {"ok": False, "error": f"ESPN HTTP {r.status_code}"}
        js = r.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}

    rosters_out = []
    for ros in (js.get("rosters") or [])[:2]:
        team = ros.get("team") or {}
        t_name = team.get("shortDisplayName") or team.get("displayName") or "Takım"
        formation = ros.get("formation") or ""
        starters, subs = [], []
        for entry in (ros.get("roster") or []):
            ath = entry.get("athlete") or {}
            pos = (entry.get("position") or {}).get("abbreviation") or ""
            p_obj = {
                "name": ath.get("shortName") or ath.get("displayName") or "Oyuncu",
                "jersey": str(entry.get("jersey") or ath.get("jersey") or ""),
                "pos": pos.upper(),
                "place": entry.get("formationPlace"),
                "subbed_out": bool(entry.get("subbedOut")),
                "subbed_in": bool(entry.get("subbedIn")),
            }
            if entry.get("starter"):
                starters.append(p_obj)
            else:
                subs.append(p_obj)
        rosters_out.append({
            "team": t_name,
            "home_away": ros.get("homeAway") or "",
            "formation": formation,
            "starters": starters,
            "subs": subs,
        })

    injuries_out = []
    for inj_grp in (js.get("injuries") or []):
        t_nm = (inj_grp.get("team") or {}).get("shortDisplayName") or ""
        for item in (inj_grp.get("injuries") or []):
            ath = (item.get("athlete") or {}).get("displayName") or ""
            st_i = item.get("status") or item.get("shortComment") or ""
            if ath:
                injuries_out.append(f"**{t_nm}:** {ath} ({st_i})")

    stats_out = []
    bs_teams = ((js.get("boxscore") or {}).get("teams") or [])
    if len(bs_teams) == 2:
        s0 = {s.get("name"): s.get("displayValue") for s in (bs_teams[0].get("statistics") or [])}
        s1 = {s.get("name"): s.get("displayValue") for s in (bs_teams[1].get("statistics") or [])}
        t0 = (bs_teams[0].get("team") or {}).get("shortDisplayName") or "Ev"
        t1 = (bs_teams[1].get("team") or {}).get("shortDisplayName") or "Dep"
        wanted = [
            ("possessionPct", "Topla Oynama %"),
            ("totalShots", "Toplam Şut"),
            ("shotsOnTarget", "İsabetli Şut"),
            ("wonCorners", "Korner"),
            ("foulsCommitted", "Faul"),
            ("yellowCards", "Sarı Kart"),
        ]
        for k, lbl in wanted:
            if k in s0 or k in s1:
                stats_out.append({"İstatistik": lbl, t0: s0.get(k, "—"), t1: s1.get(k, "—")})

    venue = ((js.get("gameInfo") or {}).get("venue") or {}).get("fullName") or ""
    officials = [o.get("displayName") for o in ((js.get("gameInfo") or {}).get("officials") or []) if o.get("displayName")]
    referee = officials[0] if officials else ""

    return {
        "ok": True,
        "rosters": rosters_out,
        "injuries": injuries_out,
        "stats": stats_out,
        "venue": venue,
        "referee": referee,
    }


def _parse_formation_lines(formation: str, n_outfield: int = 10) -> list:
    parts = []
    for tok in str(formation or "").replace(" ", "").split("-"):
        if tok.isdigit() and int(tok) > 0:
            parts.append(int(tok))
    if sum(parts) == n_outfield and len(parts) >= 2:
        return parts
    if n_outfield == 10:
        return [4, 3, 3]
    return [max(1, n_outfield)]


def _assign_pitch_coords(starters: list, formation: str, is_home: bool) -> list:
    if not starters:
        return []
    gk_idx = next((i for i, p in enumerate(starters) if p["pos"] in ("G", "GK")), 0)
    gk = starters[gk_idx]
    outfield = [p for i, p in enumerate(starters) if i != gk_idx]
    if all(p.get("place") is not None for p in outfield):
        try:
            outfield = sorted(outfield, key=lambda x: int(x["place"]))
        except Exception:
            pass

    lines = _parse_formation_lines(formation, len(outfield))
    coords = []
    gk_x = 6.5 if is_home else 93.5
    coords.append({**gk, "x": gk_x, "y": 50.0, "is_gk": True})

    n_lines = len(lines)
    idx = 0
    for li, count in enumerate(lines):
        frac = (li + 0.5) / max(1, n_lines)
        x = (14.0 + frac * 31.0) if is_home else (86.0 - frac * 31.0)
        for pi in range(count):
            if idx >= len(outfield):
                break
            y = ((pi + 1) / (count + 1)) * 88.0 + 6.0
            coords.append({**outfield[idx], "x": round(x, 1), "y": round(y, 1), "is_gk": False})
            idx += 1
    return coords


def render_2d_pitch_html(home_ros: dict, away_ros: dict) -> str:
    h_coords = _assign_pitch_coords(home_ros.get("starters") or [], home_ros.get("formation", ""), is_home=True)
    a_coords = _assign_pitch_coords(away_ros.get("starters") or [], away_ros.get("formation", ""), is_home=False)

    dots_html = []
    for p in h_coords:
        cls = "pitch-dot-gk" if p["is_gk"] else "pitch-dot-h"
        nm = html.escape(p["name"].split(" ")[-1][:12])
        no = html.escape(p["jersey"] or "•")
        dots_html.append(
            f"<div class='pitch-player' style='left:{p['x']}%;top:{p['y']}%;'>"
            f"<div class='pitch-dot {cls}'>{no}</div>"
            f"<div class='pitch-name'>{nm}</div></div>"
        )
    for p in a_coords:
        cls = "pitch-dot-gk" if p["is_gk"] else "pitch-dot-a"
        nm = html.escape(p["name"].split(" ")[-1][:12])
        no = html.escape(p["jersey"] or "•")
        dots_html.append(
            f"<div class='pitch-player' style='left:{p['x']}%;top:{p['y']}%;'>"
            f"<div class='pitch-dot {cls}'>{no}</div>"
            f"<div class='pitch-name'>{nm}</div></div>"
        )

    h_f = f" ({home_ros.get('formation')})" if home_ros.get("formation") else ""
    a_f = f" ({away_ros.get('formation')})" if away_ros.get("formation") else ""
    header = (
        f"<div class='pitch-header'>"
        f"<span style='color:#58a6ff;'>🔵 {html.escape(home_ros.get('team','Ev'))}{html.escape(h_f)}</span>"
        f"<span style='color:#8b949e;font-size:11px;'>2D TAKTİK SAHA DİZİLİŞİ</span>"
        f"<span style='color:#ff7b72;'>{html.escape(away_ros.get('team','Dep'))}{html.escape(a_f)} 🔴</span>"
        f"</div>"
    )
    pitch = (
        f"<div class='pitch-wrap'>"
        f"<div class='pitch-midline'></div>"
        f"<div class='pitch-circle'></div>"
        f"<div class='pitch-box-l'></div>"
        f"<div class='pitch-box-r'></div>"
        f"{''.join(dots_html)}"
        f"</div>"
    )
    return header + pitch


def _fmt_tr_time(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(str(iso_str).replace("Z", "+00:00")).astimezone(TR_TZ)
        return dt.strftime("%d.%m %H:%M")
    except Exception:
        return "—"


def _pick_map_by_match(picks: list) -> dict:
    out = {}
    for p in picks:
        mid = str(p.get("match_id") or "")
        if not mid:
            continue
        prev = out.get(mid)
        if prev is None:
            out[mid] = p
        elif p.get("stage") == "CONFIRMED_XI" and prev.get("stage") != "CONFIRMED_XI":
            out[mid] = p
    return out


def _trend_arrow(open_v, cur_v) -> str:
    try:
        o, c = float(open_v), float(cur_v)
        if o <= 1.01 or c <= 1.01:
            return ""
        diff = c - o
        if diff <= -0.04:
            return " <span style='color:#3fb950;' title='Oran düştü (para girişi)'>↘️</span>"
        if diff >= 0.04:
            return " <span style='color:#f85149;' title='Oran yükseldi'>↗️</span>"
    except Exception:
        pass
    return ""


def _poisson_ge(lam: float, k: int) -> float:
    """P(X >= k) for Poisson(lam)."""
    if lam <= 0.05:
        return 0.0
    cdf = 0.0
    term = math.exp(-lam)
    for i in range(k):
        if i > 0:
            term *= lam / i
        cdf += term
    return max(0.0, min(1.0, 1.0 - cdf))


def _solve_lambda_from_o25(p_o25_pct: float) -> float:
    target = max(0.15, min(0.88, p_o25_pct / 100.0))
    lo, hi = 0.8, 5.2
    for _ in range(18):
        mid = (lo + hi) / 2.0
        if _poisson_ge(mid, 3) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def _compute_side_picks(p: dict, sn: dict, m: dict) -> tuple:
    """
    Seçenek A (Hibrit): Ana Karar/CLV'yi bozmadan her maç için (NET PAS dahil)
    en güçlü Yan Karar / Eğilim + alternatif yan pazar (1X/X2, 1.5Ü, Takım 1.5Ü, Korner, Kart) üretir.
    """
    if not sn:
        return None, None

    nv_h = float(sn.get("nv_home") or 0.0)
    nv_d = float(sn.get("nv_draw") or 0.0)
    nv_a = float(sn.get("nv_away") or 0.0)
    nv_o25 = float(sn.get("nv_o25") or 0.0)
    nv_btts = float(sn.get("nv_btts") or 0.0)

    if (nv_h + nv_d + nv_a) < 50:
        return None, None

    nv_u25 = max(0.0, 100.0 - nv_o25) if nv_o25 > 0 else 0.0
    nv_btts_no = max(0.0, 100.0 - nv_btts) if nv_btts > 0 else 0.0
    nv_1x = nv_h + nv_d
    nv_x2 = nv_a + nv_d

    lam_tot = _solve_lambda_from_o25(nv_o25 if nv_o25 > 0 else 48.0)
    denom = max(1.0, nv_h + nv_a)
    h_share = max(0.22, min(0.78, 0.5 + (nv_h - nv_a) / (denom * 2.1)))
    lam_h = lam_tot * h_share
    lam_a = lam_tot * (1.0 - h_share)

    p_o15 = _poisson_ge(lam_tot, 2) * 100.0
    p_h15 = _poisson_ge(lam_h, 2) * 100.0
    p_a15 = _poisson_ge(lam_a, 2) * 100.0

    # Korner & Kart eğilimleri (senaryo + tempo bazlı)
    p_cor85 = min(76.0, max(45.0, 50.0 + (lam_tot - 2.35) * 14.0 + abs(nv_h - nv_a) * 0.12))
    closeness = max(0.0, 35.0 - abs(nv_h - nv_a))
    p_card35 = min(74.0, max(46.0, 52.0 + closeness * 0.45))

    def _tr_odd(prob_pct: float, dec_odd=None) -> float:
        if dec_odd and float(dec_odd) > 1.05:
            return round(max(1.05, float(dec_odd) * 0.875), 2)
        if prob_pct <= 5.0:
            return 9.99
        return round(max(1.06, (100.0 / prob_pct) * 0.875), 2)

    h_lbl = str(m.get("home_team") or "Ev")
    a_lbl = str(m.get("away_team") or "Dep")

    candidates = [
        {"code": "DC_1X", "label": f"1X Çifte Şans ({h_lbl})", "prob": nv_1x, "odd": _tr_odd(nv_1x)},
        {"code": "DC_X2", "label": f"X2 Çifte Şans ({a_lbl})", "prob": nv_x2, "odd": _tr_odd(nv_x2)},
        {"code": "O15", "label": "Maç 1.5 Gol Üst", "prob": p_o15, "odd": _tr_odd(p_o15)},
        {"code": "H_O15", "label": f"{h_lbl} 1.5 Gol Üst", "prob": p_h15, "odd": _tr_odd(p_h15)},
        {"code": "A_O15", "label": f"{a_lbl} 1.5 Gol Üst", "prob": p_a15, "odd": _tr_odd(p_a15)},
        {"code": "MS1", "label": f"MS 1 ({h_lbl})", "prob": nv_h, "odd": _tr_odd(nv_h, sn.get("dec_home"))},
        {"code": "MS2", "label": f"MS 2 ({a_lbl})", "prob": nv_a, "odd": _tr_odd(nv_a, sn.get("dec_away"))},
        {"code": "O25", "label": "Maç 2.5 Gol Üst", "prob": nv_o25, "odd": _tr_odd(nv_o25, sn.get("dec_o25"))},
        {"code": "U25", "label": "Maç 2.5 Gol Alt", "prob": nv_u25, "odd": _tr_odd(nv_u25)},
        {"code": "BTTS_Y", "label": "KG Var", "prob": nv_btts, "odd": _tr_odd(nv_btts, sn.get("dec_btts_yes"))},
        {"code": "BTTS_N", "label": "KG Yok", "prob": nv_btts_no, "odd": _tr_odd(nv_btts_no)},
        {"code": "COR85", "label": "8.5 Korner Üst", "prob": p_cor85, "odd": _tr_odd(p_cor85)},
        {"code": "CARD35", "label": "3.5 Kart Üst", "prob": p_card35, "odd": _tr_odd(p_card35)},
    ]

    # Ana karar seçiliyse aynı pazarı yan karardan çıkar
    main_mc = str(p.get("market_code") or "PASS").upper()
    main_lbl = str(p.get("selection_label") or "").lower()
    filtered = []
    for c in candidates:
        if c["prob"] < 54.0:
            continue
        if main_mc != "PASS":
            if c["code"] == main_mc:
                continue
            if ("2.5 gol alt" in main_lbl and c["code"] == "U25") or ("2.5 gol üst" in main_lbl and c["code"] == "O25"):
                continue
            if ("kg var" in main_lbl and c["code"] == "BTTS_Y") or ("kazanır" in main_lbl and c["code"] in ("MS1", "MS2")):
                continue
        # İddaa bandı bonusu (1.25 - 2.35 arası öncelikli)
        odd_bonus = 6.0 if 1.25 <= c["odd"] <= 2.35 else (-4.0 if c["odd"] < 1.15 else 0.0)
        c["score"] = c["prob"] + odd_bonus
        filtered.append(c)

    if not filtered:
        return None, None

    filtered.sort(key=lambda x: x["score"], reverse=True)
    primary = filtered[0]
    # Alternatif olarak farklı bir aile (ör. korner/kart/1.5Ü) seç
    alt = next((x for x in filtered[1:] if x["code"] != primary["code"]), None)
    return primary, alt


def _explain_decision(p: dict, snap: dict) -> str:
    if not snap:
        return "⏳ Bu maç henüz 24 saatlik likidite penceresine girmedi veya 4-Kıta OddsAPI eşleşmesi bekleniyor."
    compat = p.get("compat_state") or "—"
    mc = p.get("market_code") or "PASS"
    bm = snap.get("bm_count") or 0
    sp = float(snap.get("reg_spread") or 0.0)
    if mc == "PASS":
        if compat == "HARD_CONFLICT":
            return f"🛡️ **Tuzak / Çatışma Kalkanı:** Kıta makası (`%{sp:.1f}`) yüksek veya Büro ({SCRIPT_TR.get(p.get('unit_a_script',''), '—')}) ile Saha ({SCRIPT_TR.get(p.get('unit_b_script',''), '—')}) ters yön gösteriyor. Sermaye koruması gereği **NET PAS**."
        return f"⏭️ **Değer Eşiği Altında:** {bm} büro ortalamasında `%{p.get('p_final',50):.1f}` nihai güven veya İddaa oran bandı (`1.30–2.45`) yakalanamadığı için **NET PAS** geçildi."
    return (
        f"🎯 **Neden Bu Tercih?** Büro senaryosu (*{SCRIPT_TR.get(p.get('unit_a_script',''), '—')}*) ile "
        f"Dixon-Coles saha modeli (*{SCRIPT_TR.get(p.get('unit_b_script',''), '—')}*) **{COMPAT_TR.get(compat, compat)}** "
        f"verdi. {bm} uluslararası büro (kıta makası `%{sp:.1f}`) baz alınarak nihai olasılık **%{p.get('p_final',0):.1f}** hesaplandı."
    )


def _build_dp_mini_v7(active_matches, pick_map, snap_map, clv_summary) -> str:
    now_s = datetime.now(TR_TZ).strftime("%Y%m%d %H:%M")
    clv_s = f"{clv_summary['avg_clv_pct']:+.2f}%" if clv_summary.get("avg_clv_pct") is not None else "Bekleniyor"
    head = (
        f"⚡ DP-MİNİ V7.3 [{now_s}] SQL-ReadOnly | "
        f"Karne:{clv_summary['wins']}/{clv_summary['total_picks']}(%{clv_summary['win_rate_pct']}) | "
        f"ROI:{clv_summary['roi_pct']:+.1f}% | CLV:{clv_s} (N:{clv_summary['clv_sample_n']})"
    )
    lines = [head]
    for m in active_matches:
        mid = str(m.get("match_id") or "")
        p = pick_map.get(mid) or {}
        sn = snap_map.get(mid) or {}
        st_lbl = "CANLI" if m.get("status") == "LIVE" else "ÖNÜ"
        t_s = _fmt_tr_time(m.get("kickoff_utc", ""))
        sc_s = f" {m.get('ft_home', 0)}-{m.get('ft_away', 0)}" if st_lbl == "CANLI" else ""
        sel = p.get("selection_label") or "⏭️ NET PAS"
        pf = p.get("p_final") or 50
        eu_o = p.get("pick_eu_odd")
        tr_o = p.get("pick_tr_odd")
        bm = sn.get("bm_count") or 0
        odd_s = f"@TR:{tr_o:.2f}/EU:{eu_o:.2f}" if (tr_o and eu_o) else "—"
        bm_s = f"|BM:{bm}" if bm else ""
        lines.append(
            f"{st_lbl}|{t_s}|{m.get('league_name','')}|{m.get('home_team','')} vs {m.get('away_team','')}{sc_s}"
            f"|%{pf:.0f}|Q:{p.get('dq_grade','B')}{bm_s}|{p.get('compat_state','—')}|-> {sel} ({odd_s})"
        )
    return "\n".join(lines)


# ==================== ANA EKRAN ====================
col_h1, col_h2 = st.columns([4.5, 1])
with col_h1:
    st.markdown("### ⚡ DELTA PULSE V7.3 — Sharp Odds, Taktik Saha & Quant Engine")
with col_h2:
    if st.button("🔄 Yenile", use_container_width=True):
        load_v7_dashboard_data.clear()
        st.rerun()

try:
    data = load_v7_dashboard_data()
except Exception as e:
    st.error(f"❌ Supabase V7 bağlantı hatası: {e}")
    st.stop()

clv = data["clv_summary"]
active_matches = data["active_matches"]
finished_matches = data["finished_matches"]
active_pick_map = _pick_map_by_match(data["active_picks"])
snaps_latest = data["snaps_latest"]
snaps_opening = data["snaps_opening"]
snaps_history = data["snaps_history"]
settled_picks = data["settled_picks"]
settled_pick_map = _pick_map_by_match(settled_picks)

# Kompakt 2 Satırlı Üst KPI Şeridi
roi_cls = "kpi-sub-pos" if clv["roi_pct"] >= 0 else "kpi-sub-neg"
clv_disp = f"{clv['avg_clv_pct']:+.2f}%" if clv["avg_clv_pct"] is not None else "Toplanıyor"
clv_cls = "kpi-sub-pos" if (clv["avg_clv_pct"] or 0) > 0 else ("kpi-sub-neg" if (clv["avg_clv_pct"] or 0) < 0 else "")
brier_disp = f"{clv['avg_brier']:.4f}" if clv["avg_brier"] is not None else "—"

st.markdown(
    f"<div class='kpi-grid-r1'>"
    f"  <div class='kpi-box'>"
    f"    <div><div class='kpi-lbl'>🏆 TOPLAM KARNE</div><div class='kpi-val'>{clv['wins']}/{clv['total_picks']}<span class='kpi-pct'>(%{clv['win_rate_pct']})</span></div></div>"
    f"    <div class='kpi-sub'>İsabet</div>"
    f"  </div>"
    f"  <div class='kpi-box'>"
    f"    <div><div class='kpi-lbl'>💰 SABİT KASA NET</div><div class='kpi-val'>{clv['net_units']:+.2f} u</div></div>"
    f"    <div class='kpi-sub {roi_cls}'>ROI {clv['roi_pct']:+.2f}%</div>"
    f"  </div>"
    f"  <div class='kpi-box'>"
    f"    <div><div class='kpi-lbl'>🎯 ORTALAMA CLV</div><div class='kpi-val {clv_cls}'>{clv_disp}</div></div>"
    f"    <div class='kpi-sub'>N = {clv['clv_sample_n']} Kapanış</div>"
    f"  </div>"
    f"</div>"
    f"<div class='kpi-grid-r2'>"
    f"  <div class='kpi-box'>"
    f"    <div><div class='kpi-lbl'>📐 ORTALAMA BRIER</div><div class='kpi-val'>{brier_disp}</div></div>"
    f"    <div class='kpi-sub'>Düşük = Daha İyi</div>"
    f"  </div>"
    f"  <div class='kpi-box'>"
    f"    <div><div class='kpi-lbl'>📡 AKTİF BÜLTEN</div><div class='kpi-val'>{len(active_matches)} Maç</div></div>"
    f"    <div class='kpi-sub'>Son Senk: {data['loaded_at'][-8:]}</div>"
    f"  </div>"
    f"</div>",
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Aktif Bülten & 2D Saha (PRE & LIVE)",
    "📈 CLV & Sürüm A/B Analizi",
    "🏁 Biten Maçlar Arşivi (FT)",
    "📋 DP-MİNİ V7 Kopyala",
])

# -------------------- TAB 1: ZENGİN AKTİF BÜLTEN + 2D SAHA --------------------
with tab1:
    c_f1, c_f2, c_f3 = st.columns([2, 2.3, 1.4])
    leagues = ["🌍 Tüm Ligler"] + sorted({str(m.get("league_name") or "") for m in active_matches if m.get("league_name")})
    sel_lig = c_f1.selectbox("🏆 Lig Filtresi", leagues)
    sel_mode = c_f2.radio(
        "🎯 Gösterim",
        ["📋 Tümü (PAS Dahil)", "🔥 Sadece Aktif Sinyaller", "💎 Sadece Ana Kasa"],
        horizontal=True,
    )
    only_24h = c_f3.checkbox("⏱️ Sadece Oranı Gelenler", value=False)

    shown = 0
    for m in active_matches:
        if sel_lig != "🌍 Tüm Ligler" and m.get("league_name") != sel_lig:
            continue
        mid = str(m.get("match_id") or "")
        p = active_pick_map.get(mid) or {}
        sn = snaps_latest.get(mid) or {}
        sn_open = snaps_opening.get(mid) or {}

        if only_24h and not sn:
            continue

        is_pass = (not p) or (p.get("market_code") == "PASS") or (p.get("result") == "PASS")
        is_ak = bool(p.get("is_ana_kasa"))

        if sel_mode == "🔥 Sadece Aktif Sinyaller" and is_pass:
            continue
        if sel_mode == "💎 Sadece Ana Kasa" and not is_ak:
            continue

        shown += 1
        is_live = (m.get("status") == "LIVE")
        cls = "dp-live" if is_live else ("dp-ak" if is_ak else ("dp-red" if is_pass else ("dp-green" if (p.get("p_final") or 0) >= 64 else "dp-orange")))
        pill_txt = "🔴 CANLI" if is_live else ("💎 ANA KASA" if is_ak else ("🔴 NET PAS" if is_pass else "🟢 MUTABAKAT"))
        pill_col = "#ff7b72" if (is_live or is_pass) else ("#79c0ff" if is_ak else "#56d364")

        t_str = _fmt_tr_time(m.get("kickoff_utc", ""))
        sc_html = f" <span style='color:#ffd33d;'>{m.get('ft_home', 0)} - {m.get('ft_away', 0)}</span> " if is_live else " vs "
        sel_lbl = p.get("selection_label") or "⏭️ NET PAS (Avantaj Yok)"
        pf = float(p.get("p_final") or 50.0)
        pm = float(p.get("p_model") or 0.0)
        pmk = float(p.get("p_market") or 0.0)
        tr_o = p.get("pick_tr_odd")
        eu_o = p.get("pick_eu_odd")
        cl_o = p.get("closing_eu_odd")
        clv_v = p.get("clv_pct")
        kelly_pct = float(p.get("kelly_stake_pct") or 0.0)

        odd_html = f"🇹🇷 <b>@{tr_o:.2f}</b> (Avr: @{eu_o:.2f})" if (tr_o and eu_o) else "—"
        clv_html = f" | 🎯 Kapanış: <b>@{cl_o:.2f}</b> (CLV: <b>{clv_v:+.2f}%</b>)" if (cl_o and clv_v is not None) else ""
        kelly_html = f" | 📐 1/4 Kelly: <b>%{kelly_pct:.1f}</b>" if kelly_pct > 0 else ""

        if sn:
            bm_cnt = sn.get("bm_count") or 0
            spread = float(sn.get("reg_spread") or 0.0)
            sp_cls = "dp-tag-warn" if spread >= 5.5 else "dp-tag-ok"
            odds_boxes = (
                f"<div class='dp-odds-grid'>"
                f"<div class='dp-odd-box'><div class='dp-odd-lbl'>MS 1</div><div class='dp-odd-val'>@{sn.get('dec_home') or '—'}{_trend_arrow(sn_open.get('dec_home'), sn.get('dec_home'))}</div><div class='dp-odd-sub'>No-Vig %{sn.get('nv_home') or 0:.1f}</div></div>"
                f"<div class='dp-odd-box'><div class='dp-odd-lbl'>BERABERLİK</div><div class='dp-odd-val'>@{sn.get('dec_draw') or '—'}{_trend_arrow(sn_open.get('dec_draw'), sn.get('dec_draw'))}</div><div class='dp-odd-sub'>No-Vig %{sn.get('nv_draw') or 0:.1f}</div></div>"
                f"<div class='dp-odd-box'><div class='dp-odd-lbl'>MS 2</div><div class='dp-odd-val'>@{sn.get('dec_away') or '—'}{_trend_arrow(sn_open.get('dec_away'), sn.get('dec_away'))}</div><div class='dp-odd-sub'>No-Vig %{sn.get('nv_away') or 0:.1f}</div></div>"
                f"<div class='dp-odd-box'><div class='dp-odd-lbl'>2.5 ÜST</div><div class='dp-odd-val'>@{sn.get('dec_o25') or '—'}{_trend_arrow(sn_open.get('dec_o25'), sn.get('dec_o25'))}</div><div class='dp-odd-sub'>No-Vig %{sn.get('nv_o25') or 0:.1f}</div></div>"
                f"<div class='dp-odd-box'><div class='dp-odd-lbl'>KG VAR</div><div class='dp-odd-val'>@{sn.get('dec_btts_yes') or '—'}{_trend_arrow(sn_open.get('dec_btts_yes'), sn.get('dec_btts_yes'))}</div><div class='dp-odd-sub'>No-Vig %{sn.get('nv_btts') or 0:.1f}</div></div>"
                f"</div>"
            )
            meta_tags = (
                f"<div class='dp-meta-strip'>"
                f"<span class='dp-tag'>🌍 {bm_cnt} Büro (4-Kıta)</span>"
                f"<span class='dp-tag {sp_cls}'>📊 Kıta Makası: %{spread:.1f}</span>"
                f"<span class='dp-tag'>🅰️ {SCRIPT_TR.get(p.get('unit_a_script',''), p.get('unit_a_script','—'))}</span>"
                f"<span class='dp-tag'>🅱️ {SCRIPT_TR.get(p.get('unit_b_script',''), p.get('unit_b_script','—'))}</span>"
                f"<span class='dp-tag'>{COMPAT_TR.get(p.get('compat_state',''), '—')}</span>"
                f"</div>"
            )
        else:
            odds_boxes = ""
            meta_tags = (
                f"<div class='dp-meta-strip'>"
                f"<span class='dp-tag'>⏳ 24 saat penceresi / 4-Kıta oran eşleşmesi bekleniyor</span>"
                f"</div>"
            )

        side_main, side_alt = _compute_side_picks(p, sn, m)
        if side_main:
            side_title = "🔸 PAS Eğilimi (En Yakın):" if is_pass else "🔸 Yan Karar:"
            alt_html = (
                f"<span class='dp-side-alt'>Alt. Pazar: <b>{html.escape(side_alt['label'])}</b> (%{side_alt['prob']:.0f} • ~@{side_alt['odd']:.2f})</span>"
                if side_alt else ""
            )
            side_html = (
                f"<div class='dp-side-row'>"
                f"<span><span class='dp-side-badge'>{side_title}</span> "
                f"<b>{html.escape(side_main['label'])}</b> "
                f"(<b>%{side_main['prob']:.0f}</b> • 🇹🇷 ~@{side_main['odd']:.2f})</span>"
                f"{alt_html}</div>"
            )
        else:
            side_html = ""

        st.markdown(
            f"<div class='dp-card {cls}'>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;font-size:11.5px;color:#c9d1d9;'>"
            f"<span>🕒 <b>{t_str}</b> • {html.escape(str(m.get('league_name','')))} • Kalite: <b>Q:{p.get('dq_grade','B')}</b> • <code>{p.get('stage','PRE')}</code></span>"
            f"<span class='dp-pill' style='color:{pill_col};'>{pill_txt} • %{pf:.0f}</span></div>"
            f"<div style='font-size:16.5px;font-weight:800;margin:6px 0 4px 0;color:#fff;'>{html.escape(str(m.get('home_team','')))}{sc_html}{html.escape(str(m.get('away_team','')))}</div>"
            f"{odds_boxes}"
            f"{meta_tags}"
            f"<div style='margin-top:8px;padding-top:7px;border-top:1px solid #30363d;font-size:12.8px;'>"
            f"🎯 <b>Karar:</b> <b style='color:{pill_col};'>{html.escape(str(sel_lbl))}</b>  |  {odd_html}{kelly_html}{clv_html}"
            f"  <span style='float:right;font-size:11.5px;color:#8b949e;'>Saha: %{pm:.0f} • Büro: %{pmk:.0f}</span></div>"
            f"{side_html}</div>",
            unsafe_allow_html=True,
        )

        with st.expander(f"🏟️ Detay, Karar Gerekçesi & 2D Taktik Saha — {m.get('home_team','')} vs {m.get('away_team','')}", expanded=False):
            st.markdown(_explain_decision(p, sn))

            hist = snaps_history.get(mid) or []
            if hist:
                h_rows = []
                for hr in hist[:6]:
                    h_rows.append({
                        "Saat (TR)": _fmt_tr_time(hr.get("captured_at", "")),
                        "Tip": hr.get("snapshot_type", ""),
                        "Büro": hr.get("bm_count", 0),
                        "MS1": hr.get("dec_home"),
                        "X": hr.get("dec_draw"),
                        "MS2": hr.get("dec_away"),
                        "2.5Ü": hr.get("dec_o25"),
                        "KG Var": hr.get("dec_btts_yes"),
                        "Makas %": hr.get("reg_spread"),
                    })
                st.caption("📈 Oran Hareket Geçmişi (v7_odds_snapshots)")
                st.dataframe(h_rows, use_container_width=True, hide_index=True)

            load_key = f"pitch_{mid}"
            if st.button("⚽ İlk 11 & 2D Taktik Sahayı Yükle (Canlı ESPN)", key=load_key):
                st.session_state[f"show_{load_key}"] = True

            if st.session_state.get(f"show_{load_key}"):
                with st.spinner("ESPN kadro, diziliş ve saha verileri çekiliyor..."):
                    det = fetch_espn_match_detail(str(m.get("league_slug") or "eng.1"), mid)
                if not det.get("ok"):
                    st.warning(f"ESPN detay alınamadı: {det.get('error')}")
                else:
                    if det.get("venue") or det.get("referee"):
                        st.caption(f"🏟️ Stat: **{det.get('venue') or '—'}**  |  🏁 Hakem: **{det.get('referee') or '—'}**")

                    rosters = det.get("rosters") or []
                    if len(rosters) == 2 and (rosters[0]["starters"] or rosters[1]["starters"]):
                        h_ros = next((r for r in rosters if r.get("home_away") == "home"), rosters[0])
                        a_ros = next((r for r in rosters if r.get("home_away") == "away"), rosters[1])
                        st.markdown(render_2d_pitch_html(h_ros, a_ros), unsafe_allow_html=True)

                        c_s1, c_s2 = st.columns(2)
                        with c_s1:
                            st.markdown(f"**🔵 {h_ros['team']} Yedekler:** " + (", ".join(f"#{x['jersey']} {x['name']}" for x in h_ros["subs"][:9]) or "—"))
                        with c_s2:
                            st.markdown(f"**🔴 {a_ros['team']} Yedekler:** " + (", ".join(f"#{x['jersey']} {x['name']}" for x in a_ros["subs"][:9]) or "—"))
                    else:
                        st.info("⏳ Resmi İlk 11 henüz açıklanmadı (genellikle maçtan ~60 dk önce yayınlanır). Açıklandığında bu butona bastığında oyuncular 2D yeşil sahada dizilecektir.")

                    if det.get("injuries"):
                        st.markdown("🩹 **Sakat / Eksik Oyuncular:**")
                        st.markdown(" • ".join(det["injuries"][:10]))

                    if det.get("stats"):
                        st.caption("📊 Maç İstatistikleri")
                        st.dataframe(det["stats"], use_container_width=True, hide_index=True)

    if shown == 0:
        st.info("Bu filtrede aktif maç bulunmuyor. Pipeline her 15 dakikada bir yeni maçları otomatik ekler.")

# -------------------- TAB 2: CLV & SÜRÜM A/B ANALİZİ --------------------
with tab2:
    st.markdown("### 📈 Sürüm Bazlı A/B Performans & CLV Karşılaştırması")
    ver_agg, mkt_agg = {}, {}
    for p in settled_picks:
        if p.get("result") not in ("WON", "LOST"):
            continue
        ver = str(p.get("model_version") or "LEGACY").split("_")[0]
        mc = str(p.get("market_code") or "OTHER")
        won = (p.get("result") == "WON")
        nu = float(p.get("net_units") or 0.0)
        br = float(p.get("brier_score")) if p.get("brier_score") is not None else None
        clv_v = float(p.get("clv_pct")) if p.get("clv_pct") is not None else None

        for grp_dict, key in ((ver_agg, ver), (mkt_agg, mc)):
            rec = grp_dict.setdefault(key, {"w": 0, "t": 0, "u": 0.0, "b_sum": 0.0, "b_n": 0, "c_sum": 0.0, "c_n": 0})
            rec["t"] += 1
            if won:
                rec["w"] += 1
            rec["u"] += nu
            if br is not None:
                rec["b_sum"] += br
                rec["b_n"] += 1
            if clv_v is not None:
                rec["c_sum"] += clv_v
                rec["c_n"] += 1

    if ver_agg:
        ver_rows = []
        for k, v in sorted(ver_agg.items(), key=lambda kv: kv[1]["t"], reverse=True):
            ver_rows.append({
                "Sürüm": k,
                "İsabet": f"{v['w']}/{v['t']} (%{round(v['w']*100.0/v['t'], 1)})",
                "Net (u)": round(v["u"], 2),
                "ROI %": f"{(v['u']*100.0/v['t']):+.1f}%",
                "Ort. Brier": round(v["b_sum"] / v["b_n"], 4) if v["b_n"] else None,
                "Ort. CLV %": f"{(v['c_sum']/v['c_n']):+.2f}% (N={v['c_n']})" if v["c_n"] else "—",
            })
        st.dataframe(ver_rows, use_container_width=True, hide_index=True)

    st.markdown("### 🎯 Pazar Bazlı Performans")
    if mkt_agg:
        mkt_rows = []
        for k, v in sorted(mkt_agg.items(), key=lambda kv: kv[1]["t"], reverse=True):
            mkt_rows.append({
                "Pazar Kodu": k,
                "İsabet": f"{v['w']}/{v['t']} (%{round(v['w']*100.0/v['t'], 1)})",
                "Net (u)": round(v["u"], 2),
                "ROI %": f"{(v['u']*100.0/v['t']):+.1f}%",
                "Ort. CLV %": f"{(v['c_sum']/v['c_n']):+.2f}%" if v["c_n"] else "—",
            })
        st.dataframe(mkt_rows, use_container_width=True, hide_index=True)

# -------------------- TAB 3: ARŞİV (FT) --------------------
with tab3:
    st.markdown("### 🏁 Son Biten Maçlar (SQL Arşivi)")
    ft_rows = []
    for m in finished_matches[:80]:
        mid = str(m.get("match_id") or "")
        p = settled_pick_map.get(mid) or {}
        if not p or p.get("result") not in ("WON", "LOST"):
            continue
        res_ico = "✅ WON" if p.get("result") == "WON" else "❌ LOST"
        clv_c = f"{float(p['clv_pct']):+.2f}%" if p.get("clv_pct") is not None else "—"
        ft_rows.append({
            "Tarih": _fmt_tr_time(m.get("kickoff_utc", "")),
            "Lig": m.get("league_name", ""),
            "Maç": f"{m.get('home_team','')} {m.get('ft_home',0)}-{m.get('ft_away',0)} {m.get('away_team','')}",
            "Tercih": p.get("selection_label", ""),
            "Güven": f"%{p.get('p_final', 0):.0f}",
            "Oran (EU)": p.get("pick_eu_odd") or "—",
            "Kapanış": p.get("closing_eu_odd") or "—",
            "CLV": clv_c,
            "Sonuç": res_ico,
            "Net (u)": p.get("net_units"),
        })
    if ft_rows:
        st.dataframe(ft_rows, use_container_width=True, hide_index=True)
    else:
        st.info("Henüz sonuçlanmış maç kaydı görünmüyor.")

# -------------------- TAB 4: DP-MİNİ V7 --------------------
with tab4:
    st.markdown("### 📋 DP-MİNİ V7.3 (Hızlı Paylaşım & Analiz Çıktısı)")
    mini_txt = _build_dp_mini_v7(active_matches, active_pick_map, snaps_latest, clv)
    st.code(mini_txt, language="text")
