"""
Delta Pulse V7 Quant Engine — Sadece Okuyan (Read-Only) Streamlit Arayüzü (app_v7.py)
- Veritabanına ASLA yazmaz; tüm veriyi arka planda 15 dk'da bir çalışan GitHub Actions pipeline'ının
  doldurduğu PostgreSQL tablolarından (v7_matches, v7_picks, v7_odds_snapshots) okur.
- @st.cache_resource + @st.cache_data(ttl=60) ile anlık (<0.4 sn) sayfa yüklemesi.
- Gerçek CLV (Closing Line Value), 1/4 Kelly kasa yönetimi, sürüm A/B karşılaştırması ve DP-MİNİ V7 çıktısı.
"""
from datetime import datetime, timedelta, timezone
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
.block-container { padding-top: 0.7rem !important; padding-bottom: 1.5rem !important; max-width: 1180px !important; }
.dp-card { background: #161b22; border: 1px solid #30363d; border-radius: 10px; padding: 11px 14px; margin-bottom: 9px; color: #e6edf3; font-size: 13px; line-height: 1.5; }
.dp-ak { border-left: 4px solid #58a6ff !important; background: linear-gradient(90deg, rgba(56,139,253,0.16) 0%, rgba(22,27,34,0.96) 70%) !important; }
.dp-green { border-left: 4px solid #3fb950 !important; background: linear-gradient(90deg, rgba(46,160,67,0.14) 0%, rgba(22,27,34,0.96) 70%) !important; }
.dp-orange { border-left: 4px solid #d29922 !important; background: linear-gradient(90deg, rgba(210,153,34,0.13) 0%, rgba(22,27,34,0.96) 70%) !important; }
.dp-red { border-left: 4px solid #f85149 !important; background: linear-gradient(90deg, rgba(248,81,73,0.12) 0%, rgba(22,27,34,0.96) 70%) !important; }
.dp-live { border-left: 4px solid #f85149 !important; background: linear-gradient(90deg, rgba(218,54,51,0.18) 0%, rgba(22,27,34,0.96) 65%) !important; }
.dp-pill { padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 800; background: rgba(13,17,23,0.8); border: 1px solid rgba(255,255,255,0.12); }
</style>
""", unsafe_allow_html=True)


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

    settled_picks = db.get_settled_picks(limit=1500)
    clv_summary = db.get_clv_summary()
    return {
        "active_matches": active_matches,
        "finished_matches": finished_matches,
        "active_picks": active_picks,
        "settled_picks": settled_picks,
        "clv_summary": clv_summary,
        "loaded_at": datetime.now(TR_TZ).strftime("%d.%m.%Y %H:%M:%S"),
    }


def _fmt_tr_time(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(str(iso_str).replace("Z", "+00:00")).astimezone(TR_TZ)
        return dt.strftime("%d.%m %H:%M")
    except Exception:
        return "—"


def _pick_map_by_match(picks: list) -> dict:
    """Her match_id için en güncel (CONFIRMED_XI öncelikli) tahmini seçer."""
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


def _build_dp_mini_v7(active_matches, pick_map, clv_summary) -> str:
    now_s = datetime.now(TR_TZ).strftime("%Y%m%d %H:%M")
    clv_s = f"{clv_summary['avg_clv_pct']:+.2f}%" if clv_summary.get("avg_clv_pct") is not None else "Bekleniyor"
    head = (
        f"⚡ DP-MİNİ V7.0 [{now_s}] SQL-ReadOnly | "
        f"Karne:{clv_summary['wins']}/{clv_summary['total_picks']}(%{clv_summary['win_rate_pct']}) | "
        f"ROI:{clv_summary['roi_pct']:+.1f}% | CLV:{clv_s} (N:{clv_summary['clv_sample_n']})"
    )
    lines = [head]
    for m in active_matches:
        mid = str(m.get("match_id") or "")
        p = pick_map.get(mid) or {}
        st_lbl = "CANLI" if m.get("status") == "LIVE" else "ÖNÜ"
        t_s = _fmt_tr_time(m.get("kickoff_utc", ""))
        sc_s = f" {m.get('ft_home', 0)}-{m.get('ft_away', 0)}" if st_lbl == "CANLI" else ""
        sel = p.get("selection_label") or "⏭️ NET PAS"
        pf = p.get("p_final") or 50
        eu_o = p.get("pick_eu_odd")
        tr_o = p.get("pick_tr_odd")
        kelly = p.get("kelly_stake_pct") or 0.0
        odd_s = f"@TR:{tr_o:.2f}/EU:{eu_o:.2f}" if (tr_o and eu_o) else "—"
        k_s = f"|Kelly:%{kelly:.1f}" if kelly > 0 else ""
        lines.append(
            f"{st_lbl}|{t_s}|{m.get('league_name','')}|{m.get('home_team','')} vs {m.get('away_team','')}{sc_s}"
            f"|%{pf:.0f}|Q:{p.get('dq_grade','B')}|{p.get('compat_state','—')}|-> {sel} ({odd_s}{k_s})"
        )
    return "\n".join(lines)


# ==================== ANA EKRAN ====================
col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    st.markdown("## ⚡ DELTA PULSE V7 — Sharp Odds & Quant Engine *(Read-Only SQL)*")
with col_h2:
    if st.button("🔄 Veriyi Yenile", use_container_width=True):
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
settled_picks = data["settled_picks"]
settled_pick_map = _pick_map_by_match(settled_picks)

# Üst KPI Şeridi
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("🏆 Toplam Karne", f"{clv['wins']}/{clv['total_picks']}", f"%{clv['win_rate_pct']} İsabet")
k2.metric("💰 Sabit Kasa Net", f"{clv['net_units']:+.2f} u", f"ROI: {clv['roi_pct']:+.2f}%")
clv_disp = f"{clv['avg_clv_pct']:+.2f}%" if clv["avg_clv_pct"] is not None else "Toplanıyor"
k3.metric("🎯 Ortalama CLV", clv_disp, f"N = {clv['clv_sample_n']} Kapanış")
brier_disp = f"{clv['avg_brier']:.4f}" if clv["avg_brier"] is not None else "—"
k4.metric("📐 Ortalama Brier", brier_disp, "Düşük = Daha İyi")
k5.metric("📡 Aktif Bülten", f"{len(active_matches)} Maç", f"Son Senk: {data['loaded_at'][-8:]}")

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Aktif Bülten (PRE & LIVE)",
    "📈 CLV & Sürüm A/B Analizi",
    "🏁 Biten Maçlar Arşivi (FT)",
    "📋 DP-MİNİ V7 Kopyala",
])

# -------------------- TAB 1: AKTİF BÜLTEN --------------------
with tab1:
    c_f1, c_f2, c_f3 = st.columns([2, 2, 1.5])
    leagues = ["🌍 Tüm Ligler"] + sorted({str(m.get("league_name") or "") for m in active_matches if m.get("league_name")})
    sel_lig = c_f1.selectbox("🏆 Lig Filtresi", leagues)
    sel_mode = c_f2.radio("🎯 Gösterim", ["🔥 Sadece Aktif Sinyaller", "💎 Sadece Ana Kasa", "📋 Tümü (PAS Dahil)"], horizontal=True)
    bankroll_tl = c_f3.number_input("💼 Kasa (TL) — 1/4 Kelly", min_value=500, max_value=1_000_000, value=5482, step=250)

    shown = 0
    for m in active_matches:
        if sel_lig != "🌍 Tüm Ligler" and m.get("league_name") != sel_lig:
            continue
        mid = str(m.get("match_id") or "")
        p = active_pick_map.get(mid) or {}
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
        pf = p.get("p_final") or 50.0
        pm = p.get("p_model") or 0.0
        pmk = p.get("p_market") or 0.0
        tr_o = p.get("pick_tr_odd")
        eu_o = p.get("pick_eu_odd")
        kelly_pct = float(p.get("kelly_stake_pct") or 0.0)
        stake_tl = int(round(bankroll_tl * (kelly_pct / 100.0))) if kelly_pct > 0 else 0
        odd_html = f"🇹🇷 <b>@{tr_o:.2f}</b> (Avr: @{eu_o:.2f})" if (tr_o and eu_o) else "—"
        kelly_html = f" | 💼 <b>1/4 Kelly: %{kelly_pct:.1f} (~{stake_tl:,} TL)</b>" if stake_tl > 0 else ""

        st.markdown(
            f"<div class='dp-card {cls}'>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;font-size:11.5px;color:#c9d1d9;'>"
            f"<span>🕒 <b>{t_str}</b> • {m.get('league_name','')} • Q:{p.get('dq_grade','B')} • <code>{p.get('stage','PRE')}</code></span>"
            f"<span class='dp-pill' style='color:{pill_col};'>{pill_txt} • %{pf:.0f}</span></div>"
            f"<div style='font-size:15.5px;font-weight:800;margin:5px 0;color:#fff;'>{m.get('home_team','')}{sc_html}{m.get('away_team','')}</div>"
            f"<div style='font-size:11.5px;color:#8b949e;'>🅰️ Büro: <code>{p.get('unit_a_script','—')}</code> × 🅱️ Saha: <code>{p.get('unit_b_script','—')}</code> ➔ <b>{p.get('compat_state','—')}</b> | Saha:%{pm:.0f} • Büro:%{pmk:.0f}</div>"
            f"<div style='margin-top:6px;padding-top:6px;border-top:1px solid #30363d;font-size:12.5px;'>"
            f"🎯 <b>Karar:</b> <b style='color:{pill_col};'>{sel_lbl}</b>  |  {odd_html}{kelly_html}</div></div>",
            unsafe_allow_html=True,
        )

    if shown == 0:
        st.info("Bu filtrede aktif maç bulunmuyor. Pipeline her 15 dakikada bir yeni maçları otomatik ekler.")

# -------------------- TAB 2: CLV & SÜRÜM A/B ANALİZİ --------------------
with tab2:
    st.markdown("### 📈 Sürüm Bazlı A/B Performans & CLV Karşılaştırması")
    ver_agg = {}
    mkt_agg = {}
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
    st.markdown("### 📋 DP-MİNİ V7.0 (Hızlı Paylaşım & Analiz Çıktısı)")
    mini_txt = _build_dp_mini_v7(active_matches, active_pick_map, clv)
    st.code(mini_txt, language="text")
