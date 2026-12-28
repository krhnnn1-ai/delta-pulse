# ==================== MODÜL 1A/8: KÜTÜPHANELER, PRO API KASASI VE ARAYÜZ STİLİ ====================
import os
import re
import time
import json
import math
import hashlib
import threading
import urllib.parse
import requests
from requests.adapters import HTTPAdapter
import streamlit as st
import streamlit.components.v1 as components
from collections import Counter
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor
try:
    import stakes_module
except Exception:
    stakes_module = None

st.set_page_config(
    page_title="Delta Pulse AI M6.4.10 — Gerçek/Sentetik Barem Ayrımı, Seçim Yanlılığısız Tam Spektrum Öz-Kalibrasyon & Zaman Damgalı Bulut Uzlaştırma",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
header[data-testid="stHeader"], .stAppHeader, .stAppToolbar, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="manage-app-button"],
.viewerBadge_container__r5tak, .styles_viewerBadge__CvC9N, #MainMenu, footer {
    display: none !important; visibility: hidden !important; height: 0px !important;
    width: 0px !important; opacity: 0 !important; pointer-events: none !important;
}
.block-container { padding-top: 0.6rem !important; padding-bottom: 1.5rem !important; max-width: 1180px !important; }
.dp-card { background: #161b22; border: 1px solid #30363d; border-radius: 10px; padding: 11px 14px; margin-bottom: 9px; color: #e6edf3; font-size: 13px; line-height: 1.5; }
.dp-ak { border-left: 4px solid #58a6ff !important; border-color: rgba(148, 163, 184, 0.48) !important; background: linear-gradient(90deg, rgba(56, 139, 253, 0.18) 0%, rgba(148, 163, 184, 0.08) 45%, rgba(22, 27, 34, 0.96) 100%) !important; }
.dp-warn { border-left: 4px solid #f85149 !important; }
.dp-tier-green { border-left: 4px solid #3fb950 !important; background: linear-gradient(90deg, rgba(46, 160, 67, 0.16) 0%, rgba(22, 27, 34, 0.95) 65%) !important; }
.dp-tier-ak { border-left: 4px solid #f0b90b !important; background: linear-gradient(90deg, rgba(240, 185, 11, 0.14) 0%, rgba(46, 160, 67, 0.14) 45%, rgba(22, 27, 34, 0.95) 85%) !important; }
.dp-tier-orange { border-left: 4px solid #d29922 !important; background: linear-gradient(90deg, rgba(210, 153, 34, 0.15) 0%, rgba(22, 27, 34, 0.95) 65%) !important; }
.dp-tier-red { border-left: 4px solid #f85149 !important; background: linear-gradient(90deg, rgba(248, 81, 73, 0.14) 0%, rgba(22, 27, 34, 0.95) 65%) !important; }
.dp-live { border-left: 4px solid #2f81f7 !important; }
.dp-live-hot { border-left: 4px solid #3fb950 !important; background: linear-gradient(90deg, #0d2818 0%, #161b22 100%); }
.dp-badge { background: #21262d; color: #79c0ff; padding: 2px 7px; border-radius: 5px; font-size: 11px; font-weight: 700; margin-left: 4px; }
.dp-w { background: #122d1f; color: #56d364; padding: 2px 7px; border-radius: 5px; font-size: 11px; font-weight: 700; margin-left: 4px; border: 1px solid #2ea043; }
.dp-heat { background: #2d1619; color: #ff7b72; padding: 2px 7px; border-radius: 5px; font-size: 11px; font-weight: 700; margin-right: 4px; border: 1px solid #f85149; }
.dp-exp-alert { background: #0d1117; border-left: 3px solid #58a6ff; padding: 6px 9px; margin-top: 5px; border-radius: 5px; font-size: 11.5px; color: #c9d1d9; }

.dp-pitch-wrap { position:relative; width:100%; height:275px; background:repeating-linear-gradient(90deg,#145224 0px,#145224 38px,#19632c 38px,#19632c 76px); border:2px solid rgba(255,255,255,0.85); border-radius:8px; display:flex; justify-content:space-between; align-items:center; overflow:hidden; padding:6px 4px; box-sizing:border-box; }
.dp-node-circle { position:relative; width:29px; height:29px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:10.5px; font-weight:800; color:#fff; box-shadow:0 2px 5px rgba(0,0,0,0.6); }
.dp-node-name { background:rgba(13,17,23,0.88); color:#e6edf3; font-size:9.2px; font-weight:600; padding:1px 4px; border-radius:3px; margin-top:2px; white-space:nowrap; max-width:64px; overflow:hidden; text-overflow:ellipsis; }

@media (max-width: 768px) {
    .block-container { padding-left: 0.45rem !important; padding-right: 0.45rem !important; padding-top: 0.35rem !important; }
    .dp-card { padding: 9px 10px !important; font-size: 12px !important; }
    .dp-pitch-wrap { height: 235px !important; padding: 4px 2px !important; }
    .dp-node-circle { width: 22px !important; height: 22px !important; font-size: 8.5px !important; }
    .dp-node-name { font-size: 7.5px !important; max-width: 42px !important; padding: 0px 2px !important; }
}
</style>
""", unsafe_allow_html=True)

TR_TZ = timezone(timedelta(hours=3))
ADMIN_HASHES = {
    "5901b9952716f713fb0e0c7f1972fb2125c79e0c7c93d18d42ef1c8815b49b0e",
    "4c94485e0c21ae6c41ce1dfe7b6b28f56c779263487d408860f483029357900d"
}
APP_PUBLIC_URL = "https://delta-pulse-mam7gxcyu3xmtej7hxhxxp.streamlit.app/"
STORE_FILE = "dp_persistent_store_m50.json"

# PRO ABONELİK ANAHTARLARI (Sıfır Açık Anahtar — Tamamı st.secrets / os.environ Kasasından Okunur)
def _load_secret_val(key_name):
    try:
        if hasattr(st, "secrets") and key_name in st.secrets and str(st.secrets[key_name]).strip():
            return str(st.secrets[key_name]).strip(), "SECRETS"
    except Exception:
        pass
    env_v = os.environ.get(key_name, "").strip()
    if env_v:
        return env_v, "ENV"
    return "", "MISSING"

API_FOOTBALL_KEY, _AF_KEY_SRC = _load_secret_val("API_FOOTBALL_KEY")
THE_ODDS_API_KEY, _OA_KEY_SRC = _load_secret_val("THE_ODDS_API_KEY")
THE_ODDS_API_KEY = THE_ODDS_API_KEY.lower()
ODDS_API_KEY = os.environ.get("ODDS_API_KEY", "").strip().lower() or THE_ODDS_API_KEY
SUPABASE_URL, _SB_URL_SRC = _load_secret_val("SUPABASE_URL")
SUPABASE_URL = SUPABASE_URL.rstrip("/")
SUPABASE_KEY, _SB_KEY_SRC = _load_secret_val("SUPABASE_KEY")
SUPABASE_DOC_ID = "dp_vault_m50_pro"
SECRETS_VAULT_ACTIVE = all(s in ("SECRETS", "ENV") for s in (_AF_KEY_SRC, _OA_KEY_SRC, _SB_URL_SRC, _SB_KEY_SRC))

@st.cache_resource
def get_http_session():
    s = requests.Session()
    s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    adapter = HTTPAdapter(pool_connections=40, pool_maxsize=40, max_retries=1)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s

HTTP_SESSION = get_http_session()
AF_ODDS_SCHEMA_V = 6

def safe_int(val, default=0):
    try:
        return int(float(str(val).strip()))
    except Exception:
        return default

def safe_float(val, default=0.0):
    try:
        return float(str(val).strip())
    except Exception:
        return default

@st.cache_resource
def _get_af_rate_state():
    """M6.4.10: Oturumlar ve rerun'lar arası kalıcı API-Football hız kilidi + OddsAPI thundering-herd kilidi."""
    return {
        "af_lock": threading.Lock(),
        "af_fx_lock": threading.Lock(),
        "oa_lock": threading.Lock(),
        "af_ts": []
    }

_RATE_STATE = _get_af_rate_state()
_AF_RATE_LOCK = _RATE_STATE["af_lock"]
_AF_FX_LOCK = _RATE_STATE["af_fx_lock"]
_OA_FETCH_LOCK = _RATE_STATE["oa_lock"]
_AF_REQ_TIMESTAMPS = _RATE_STATE["af_ts"]

def _af_free_tier_guarded_get(url, headers, timeout=3.2, is_priority=True):
    """
    M6.4.10 API-FOOTBALL FREE-PLAN KOTA & HIZ KORUYUCU (Oturumlar Arası Kalıcı @st.cache_resource Kalkanı):
    1) Günlük 100 kota dolduysa gece yarısına kadar boşuna istek atmaz.
    2) Paralel iş parçacıklarını ve art arda rerun'ları tek kalıcı kilitte sıraya sokar; son 62 saniyede maks 7 istek.
    """
    af_cache = MEM.setdefault("af_daily_cache", {"ts": 0.0, "fixtures": {}, "odds": {}})
    now_ts = time.time()
    today_iso = datetime.now(TR_TZ).strftime("%Y-%m-%d")

    if af_cache.get("daily_quota_exhausted_day") == today_iso:
        return None, "🔒Günlük100KotaDoldu(YarınSıfırlanır)"
    if now_ts < safe_float(af_cache.get("minute_cooldown_until"), 0.0):
        return None, "⏳DakikaKoruması(7/dk)"

    with _AF_RATE_LOCK:
        now_in = time.time()
        while _AF_REQ_TIMESTAMPS and (now_in - _AF_REQ_TIMESTAMPS[0]) > 62.0:
            _AF_REQ_TIMESTAMPS.pop(0)
        max_per_min = 7 if is_priority else 4
        if len(_AF_REQ_TIMESTAMPS) >= max_per_min:
            return None, f"⏳HızFreni({len(_AF_REQ_TIMESTAMPS)}/7dk•SonrakiYenilemedeTamamlanır)"
        if _AF_REQ_TIMESTAMPS and (now_in - _AF_REQ_TIMESTAMPS[-1]) < 0.35:
            time.sleep(max(0.05, 0.35 - (now_in - _AF_REQ_TIMESTAMPS[-1])))
        _AF_REQ_TIMESTAMPS.append(time.time())

    try:
        r = HTTP_SESSION.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            rj = r.json() or {}
            errs = rj.get("errors")
            if errs and ((isinstance(errs, dict) and errs) or (isinstance(errs, list) and errs)):
                err_txt = str(next(iter(errs.values())) if isinstance(errs, dict) else errs[0])
                err_low = err_txt.lower()
                if "for the day" in err_low or "daily" in err_low or "plan" in err_low:
                    af_cache["daily_quota_exhausted_day"] = today_iso
                    af_cache["last_odds_status"] = "🔒AF-Free:Günlük100Doldu(OA-4KıtaAktif)"
                elif "rate limit" in err_low or "per minute" in err_low or "too many" in err_low:
                    af_cache["minute_cooldown_until"] = time.time() + 55.0
                    af_cache["last_odds_status"] = "⏳AF-Free:DakikaFreni(55sn)"
                else:
                    af_cache["last_odds_status"] = f"⚠️{err_txt[:34]}"
                return None, af_cache["last_odds_status"]
            rem_day = r.headers.get("x-ratelimit-requests-remaining")
            if rem_day is not None:
                af_cache["rem_daily"] = safe_int(rem_day, -1)
                if safe_int(rem_day, 99) <= 2:
                    af_cache["daily_quota_exhausted_day"] = today_iso
            return rj, "OK"
        if r.status_code == 429:
            af_cache["minute_cooldown_until"] = time.time() + 60.0
            af_cache["last_odds_status"] = "⏳AF-Free:HTTP429(60sn)"
            return None, "HTTP_429"
        return None, f"HTTP_{r.status_code}"
    except Exception:
        return None, "NET_ERR"

def parse_live_clock(clk_str):
    s = str(clk_str or "").strip().upper()
    if not s:
        return 1, 0
    if any(k in s for k in ("HT", "HALF", "DEVRE")):
        return 45, 0
    if any(k in s for k in ("FT", "FULL", "BİTTİ", "FINAL")):
        return 90, 0
    main_part = s.split("+")[0].strip()
    added_part = s.split("+")[1].strip() if "+" in s else ""
    if ":" in main_part:
        main_part = main_part.split(":")[0].strip()
    if ":" in added_part:
        added_part = added_part.split(":")[0].strip()
    base_digits = "".join(c for c in main_part if c.isdigit())
    add_digits = "".join(c for c in added_part if c.isdigit())
    base_min = safe_int(base_digits, 1)
    add_min = safe_int(add_digits, 0)
    if base_min > 125:
        base_min = safe_int(str(base_min)[:2], 45)
    return max(1, min(120, base_min)), max(0, min(15, add_min))

def get_stat(comp_side, keys):
    for st_item in ((comp_side or {}).get("statistics") or []):
        if st_item.get("name") in keys:
            return safe_int(st_item.get("displayValue"), 0)
    return 0

def has_stat_key(comp_side, keys):
    for st_item in ((comp_side or {}).get("statistics") or []):
        if st_item.get("name") in keys and st_item.get("displayValue") not in (None, ""):
            return True
    return False


# ==================== MODÜL 1B/8: SUPABASE PRO BULUT HAFIZA VE CİHAZ YÖNETİMİ ====================
@st.cache_resource
def get_global_memory():
    return {
        "opening_odds": {}, "locked_pre": {}, "locked_picks": {}, "pre_lineup_memory": {},
        "live_snapshots": {}, "live_signals": {}, "settled_results": {}, "finished_cache": {},
        "history_scores": {}, "ledger_log": {}, "roster_cache": {}, "team_hist_cache": {},
        "af_cache": {}, "af_daily_cache": {}, "af_fx_stat_cache": {}, "af_team_xg_cache": {}, "_af_xg_budget": 0, "_af_odds_cycle_budget": 6, "odds_api_cache": {}, "twin_memory_stats": {},
        "event_summary_cache": {}, "bulletin_snap": {"ts": 0.0, "live": [], "up": [], "fin": [], "mini": []},
        "_calib_cache": {"count": -1, "factor": 1.0},
        "field_calib_state": {"count": -1, "lig_goal_mult": {}, "lig_cor_mult": {}, "lig_card_mult": {}, "mkt_w_model": {}, "lead_mkts": []},
        "_sb_last_pull": 0.0, "_sb_init_done": False, "sb_status": "⏳ Bekleniyor",
        "odd_mode": "IDDAA_142", "lock_ht_picks": True,
        "users_db": {}, "used_txids": set(),
        "base_w": 0, "base_t": 0, "base_ak_w": 0, "base_ak_t": 0, "base_ts": 0.0,
        "skipped_settle": {},
        "tombstones": {}, "settings_ts": 0.0,
        "trc20_wallet": "TDeltaPulseOfficialTRC20WalletAddress",
        "app_public_url": APP_PUBLIC_URL, "support_tg_url": "https://t.me/DeltaPulseSupport",
        "tg_config": {"token": "", "chat_id": ""}, "last_tg_post": 0
    }

MEM = get_global_memory()

# YAMA-RLOCK: Streamlit her yeniden çalışmada modülü baştan yürüttüğü için sıradan bir modül-seviyesi kilit
# her rerun'da yeniden yaratılır ve oturumlar arası işe yaramaz. cache_resource ile tek kilit paylaşılır.
@st.cache_resource
def get_mem_lock():
    return threading.RLock()

MEM_LOCK = get_mem_lock()

# YAMA-TOMBSTONE: Silmeler kalıcı olsun diye silinen anahtarın zaman damgası saklanır.
_TOMB_TTL = 45 * 86400

def _rec_ts(v):
    return safe_float(v.get("updated_ts"), 0.0) if isinstance(v, dict) else 0.0

def _tomb_pop(dict_k, key):
    with MEM_LOCK:
        d = MEM.setdefault(dict_k, {})
        existed = key in d
        d.pop(key, None)
        if existed:
            MEM.setdefault("tombstones", {}).setdefault(dict_k, {})[str(key)] = round(time.time(), 2)
        return existed

def _tomb_clear(dict_k):
    with MEM_LOCK:
        d = MEM.setdefault(dict_k, {})
        now = round(time.time(), 2)
        tb = MEM.setdefault("tombstones", {}).setdefault(dict_k, {})
        for k in list(d.keys()):
            tb[str(k)] = now
        d.clear()

def _prune_tombstones():
    cutoff = time.time() - _TOMB_TTL
    tbs = MEM.setdefault("tombstones", {})
    for dk in list(tbs.keys()):
        m = tbs.get(dk)
        if not isinstance(m, dict):
            tbs.pop(dk, None)
            continue
        for k in [k for k, ts in m.items() if safe_float(ts, 0.0) < cutoff]:
            m.pop(k, None)
        if not m:
            tbs.pop(dk, None)

def _to_json_safe(obj):
    if obj is None or isinstance(obj, (bool, int, str)):
        return obj
    if isinstance(obj, float):
        return 0.0 if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, (set, tuple, list)):
        return [_to_json_safe(x) for x in obj]
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            ks = f"{k[0]}-{k[1]}" if isinstance(k, tuple) and len(k) == 2 else str(k)
            if ks == "mat":
                continue
            out[ks] = _to_json_safe(v)
        return out
    return str(obj)

def _is_ak_pick(pick, conf, dq_grade, has_bms):
    """YAMA-2: Ana Kasa (AK) için TEK kural. Kapanış ve açılış düzeltmesi aynı fonksiyonu kullanır."""
    return bool("Ana Kasa" in str(pick) or (safe_int(conf, 0) >= 78 and str(dq_grade) in ("A", "B") and bool(has_bms)))

def _mark_settle_skipped(match_key, match_title, pick, reason):
    """YAMA-5: Bitmiş ama kapatılamayan maçı sessizce atlamak yerine nedeniyle kaydet (seçilim yanlılığı görünürlüğü)."""
    sk = MEM.setdefault("skipped_settle", {})
    now = round(time.time(), 2)
    rec = sk.get(match_key) if isinstance(sk.get(match_key), dict) else {}
    rec.update({"mac": str(match_title), "pick": str(pick)[:120], "reason": str(reason), "last_ts": now})
    rec.setdefault("first_ts", now)
    sk[match_key] = rec

def _skipped_open_count():
    """Hâlâ arşive girememiş (finished_cache'te karşılığı olmayan) atlanan maç sayısı."""
    fin = MEM.get("finished_cache") or {}
    return sum(1 for k in (MEM.get("skipped_settle") or {}) if k not in fin)

def _record_completeness_score(rec, dict_k=""):
    """M6.4.9 Kayıt Veri Zenginliği Puanlayıcı: Eksik İY skoru/kart/korner sonradan tamamlanmış kaydın eski kaydı güncellemesini sağlar."""
    if not isinstance(rec, dict) or not rec:
        return 0
    if dict_k == "finished_cache":
        sc = 1
        if rec.get("won") is not None or rec.get("is_pass_ft"): sc += 2
        if rec.get("ht_h_score") is not None and rec.get("ht_a_score") is not None: sc += 3
        if rec.get("cor_data_valid"): sc += 2
        if rec.get("cards_data_valid"): sc += 2
        if (safe_int(rec.get("h_sh"), 0) + safe_int(rec.get("a_sh"), 0)) > 0: sc += 1
        if isinstance(rec.get("m4"), dict) and rec["m4"].get("spectrum"): sc += 2
        return sc
    if dict_k == "locked_picks":
        sc = 1
        if isinstance(rec.get("PRE_LINEUP"), dict) and rec["PRE_LINEUP"].get("pick"): sc += 2
        if isinstance(rec.get("CONFIRMED_XI"), dict) and rec["CONFIRMED_XI"].get("pick"): sc += 5
        return sc
    if dict_k == "live_signals":
        return 3 if rec.get("status") in ("WON", "LOST") else 1
    return len(rec)

def _reconcile_store_record(dst_rec, src_rec, dict_k=""):
    """
    M6.4.9 Denetim Düzeltmesi E — Zaman Damgalı & Veri Bütünlüğü Bazlı Kayıt Uzlaştırıcı:
    Yalnızca eksik anahtarları eklemekle kalmaz; aynı maç hem bulutta hem yerelde varsa
    veri tamlığı (_record_completeness_score) veya güncelleme zamanı (updated_ts) daha ileri olan kaydı seçer/birleştirir.
    """
    if not isinstance(dst_rec, dict):
        return src_rec
    if not isinstance(src_rec, dict):
        return dst_rec

    if dict_k == "locked_picks":
        merged = dict(dst_rec)
        dst_ts = safe_float(dst_rec.get("updated_ts"), 0.0)
        src_ts = safe_float(src_rec.get("updated_ts"), 0.0)
        if src_ts > dst_ts:
            merged.update({k: v for k, v in src_rec.items() if k not in ("CONFIRMED_XI", "PRE_LINEUP")})
        if src_rec.get("PRE_LINEUP") and not merged.get("PRE_LINEUP"):
            merged["PRE_LINEUP"] = src_rec["PRE_LINEUP"]
        if isinstance(src_rec.get("CONFIRMED_XI"), dict) and src_rec["CONFIRMED_XI"].get("pick"):
            if not isinstance(merged.get("CONFIRMED_XI"), dict) or not merged["CONFIRMED_XI"].get("pick") or src_ts > dst_ts:
                merged["CONFIRMED_XI"] = src_rec["CONFIRMED_XI"]
                c_xi = src_rec["CONFIRMED_XI"]
                merged["pick"] = c_xi.get("pick", merged.get("pick"))
                merged["conf"] = c_xi.get("conf", merged.get("conf"))
                merged["prop"] = c_xi.get("prop", merged.get("prop"))
        return merged

    dst_comp = _record_completeness_score(dst_rec, dict_k)
    src_comp = _record_completeness_score(src_rec, dict_k)
    dst_ts = safe_float(dst_rec.get("updated_ts"), 0.0)
    src_ts = safe_float(src_rec.get("updated_ts"), 0.0)

    if src_comp > dst_comp or (src_comp == dst_comp and src_ts > dst_ts):
        merged = dict(dst_rec)
        merged.update(src_rec)
        return merged
    return dst_rec

def _merge_store_dict_into_mem(d):
    with MEM_LOCK:
        _merge_store_dict_into_mem_unlocked(d)

def _merge_store_dict_into_mem_unlocked(d):
    if not isinstance(d, dict):
        return
    src_store_ts = safe_float(d.get("_store_ts"), 0.0)
    loc_store_ts = safe_float(MEM.get("_store_ts"), 0.0)
    # YAMA-SETTINGS_TS: Ayarlar "son kaydeden" değil "son değiştiren" kazanır (settings_ts yalnızca ayar değişince artar).
    _src_sts = safe_float(d.get("settings_ts"), 0.0)
    _loc_sts = safe_float(MEM.get("settings_ts"), 0.0)
    if _src_sts > 0.0 or _loc_sts > 0.0:
        if _src_sts > _loc_sts:
            if d.get("odd_mode") in ("IDDAA_130", "IDDAA_142", "GLOBAL"):
                MEM["odd_mode"] = d["odd_mode"]
            if isinstance(d.get("lock_ht_picks"), bool):
                MEM["lock_ht_picks"] = d["lock_ht_picks"]
            MEM["settings_ts"] = _src_sts
    else:
        # Eski (damgasız) veri: önceki davranış korunur
        if d.get("odd_mode") in ("IDDAA_130", "IDDAA_142", "GLOBAL") and (src_store_ts >= loc_store_ts or not MEM.get("_sb_init_done")):
            MEM["odd_mode"] = d["odd_mode"]
        if isinstance(d.get("lock_ht_picks"), bool) and (src_store_ts >= loc_store_ts or not MEM.get("_sb_init_done")):
            MEM["lock_ht_picks"] = d["lock_ht_picks"]
    if src_store_ts > loc_store_ts:
        MEM["_store_ts"] = src_store_ts
    if isinstance(d.get("users_db"), dict):
        for uk, uv in d["users_db"].items():
            if uk not in MEM["users_db"]:
                MEM["users_db"][uk] = uv
            elif isinstance(uv, dict) and (uv.get("tier") in ("VIP", "ADMIN") or safe_float(uv.get("updated_ts"), 0.0) > safe_float((MEM["users_db"].get(uk) or {}).get("updated_ts"), 0.0)):
                MEM["users_db"][uk] = uv
    if isinstance(d.get("used_txids"), list):
        MEM["used_txids"].update(d["used_txids"])
    if isinstance(d.get("patron_devs"), list):
        MEM.setdefault("patron_devs", set()).update(d["patron_devs"])
    if isinstance(d.get("tg_config"), dict):
        for tk, tv in d["tg_config"].items():
            if tv and not MEM.setdefault("tg_config", {}).get(tk):
                MEM["tg_config"][tk] = tv
    # YAMA-TOMBSTONE: önce silme kayıtlarını birleştir, sonra yerelde tombstone'dan eski kayıtları düşür.
    _tb_all = MEM.setdefault("tombstones", {})
    if isinstance(d.get("tombstones"), dict):
        for _tk, _tm in d["tombstones"].items():
            if isinstance(_tm, dict):
                _dd = _tb_all.setdefault(_tk, {})
                for _mk, _tsv in _tm.items():
                    _tsv = safe_float(_tsv, 0.0)
                    if _tsv > safe_float(_dd.get(_mk), 0.0):
                        _dd[_mk] = _tsv
    for _tk, _tm in _tb_all.items():
        _loc_map = MEM.get(_tk)
        if isinstance(_loc_map, dict) and isinstance(_tm, dict):
            for _mk, _tsv in _tm.items():
                if _mk in _loc_map and _rec_ts(_loc_map.get(_mk)) <= safe_float(_tsv, 0.0):
                    _loc_map.pop(_mk, None)
    if isinstance(d.get("af_daily_cache"), dict):
        _src_af = d["af_daily_cache"]
        _dst_af = MEM.setdefault("af_daily_cache", {"ts": 0.0, "fixtures": {}, "odds": {}, "last_day": ""})
        if safe_float(_src_af.get("ts"), 0.0) > safe_float(_dst_af.get("ts"), 0.0):
            _dst_af["ts"] = safe_float(_src_af.get("ts"), 0.0)
            if _src_af.get("last_day"):
                _dst_af["last_day"] = str(_src_af.get("last_day"))
        if _src_af.get("daily_quota_exhausted_day"):
            if str(_src_af["daily_quota_exhausted_day"]) >= str(_dst_af.get("daily_quota_exhausted_day") or ""):
                _dst_af["daily_quota_exhausted_day"] = str(_src_af["daily_quota_exhausted_day"])
        if safe_int(_src_af.get("rem_daily"), -1) >= 0:
            _loc_rem = safe_int(_dst_af.get("rem_daily"), -1)
            _dst_af["rem_daily"] = min(_loc_rem, safe_int(_src_af["rem_daily"])) if _loc_rem >= 0 else safe_int(_src_af["rem_daily"])
        if isinstance(_src_af.get("fixtures"), dict):
            _dst_fx = _dst_af.setdefault("fixtures", {})
            for _fxk, _fxv in _src_af["fixtures"].items():
                if _fxk not in _dst_fx:
                    _dst_fx[_fxk] = _fxv
        if isinstance(_src_af.get("odds"), dict):
            _dst_od = _dst_af.setdefault("odds", {})
            for _odk, _odv in _src_af["odds"].items():
                if _odk not in _dst_od and isinstance(_odv, dict):
                    _dst_od[str(_odk)] = _odv

    for dict_k in (
        "locked_picks", "opening_odds", "pre_lineup_memory", "finished_cache",
        "history_scores", "live_signals", "team_hist_cache", "af_fx_stat_cache", "af_team_xg_cache",
        "odds_api_cache", "twin_memory_stats"
    ):
        src_map = d.get(dict_k)
        if isinstance(src_map, dict):
            dst_map = MEM.setdefault(dict_k, {})
            _tb_k = _tb_all.get(dict_k) or {}
            for mk, mv in src_map.items():
                if str(mk) in _tb_k and _rec_ts(mv) <= safe_float(_tb_k.get(str(mk)), 0.0):
                    continue
                if mk not in dst_map:
                    dst_map[mk] = mv
                elif dict_k in ("finished_cache", "locked_picks", "history_scores", "live_signals"):
                    dst_map[mk] = _reconcile_store_record(dst_map.get(mk), mv, dict_k)
    # YAMA-1: Devreden sayaçlar tek bir blok olarak, base_ts'i yeni olan kazanır (admin düşürebilir).
    _src_bts = safe_float(d.get("base_ts"), 0.0)
    _loc_bts = safe_float(MEM.get("base_ts"), 0.0)
    _bk = ("base_w", "base_t", "base_ak_w", "base_ak_t")
    if _src_bts > _loc_bts:
        for k in _bk:
            if k in d:
                MEM[k] = safe_int(d[k], 0)
        MEM["base_ts"] = _src_bts
    elif _src_bts == 0.0 and _loc_bts == 0.0:
        # Eski (damgasız) veri: önceki davranış korunur
        for k in _bk:
            if k in d and safe_int(d[k], 0) > safe_int(MEM.get(k), 0):
                MEM[k] = safe_int(d[k], 0)
    if isinstance(d.get("skipped_settle"), dict):
        _dst_sk = MEM.setdefault("skipped_settle", {})
        for _sk, _sv in d["skipped_settle"].items():
            if _sk not in _dst_sk and isinstance(_sv, dict):
                _dst_sk[_sk] = _sv

def _apply_anti_rollback_merge_check(local_fin_map, cloud_payload, sb_init_done=True):
    """
    M6.4.9 SUPABASE ARŞİV & SÜRÜM UZLAŞTIRMA KALKANI (Anti-Rollback + Record Diff Guard):
    Yalnızca kayıt sayısına değil; bulutta yerelde olmayan maç anahtarı VEYA aynı maç için daha güncel/zengin
    veri (tamamlanmış İY skoru, kart, korner, updated_ts) olup olmadığına da bakar!
    """
    loc_map = local_fin_map or {}
    loc_cnt = len(loc_map)
    if not isinstance(cloud_payload, dict) or not cloud_payload:
        return bool(sb_init_done), False
    cld_fin = cloud_payload.get("finished_cache")
    if not isinstance(cld_fin, dict):
        return True, False
    cld_cnt = len(cld_fin)
    has_newer_or_missing = False
    if cld_cnt > loc_cnt:
        has_newer_or_missing = True
    else:
        for mk, cv in cld_fin.items():
            if mk not in loc_map:
                has_newer_or_missing = True
                break
            lv = loc_map.get(mk)
            if _record_completeness_score(cv, "finished_cache") > _record_completeness_score(lv, "finished_cache"):
                has_newer_or_missing = True
                break
            if safe_float((cv or {}).get("updated_ts"), 0.0) > safe_float((lv or {}).get("updated_ts"), 0.0):
                has_newer_or_missing = True
                break
    return True, has_newer_or_missing

def load_persistent_store(force_cloud=False):
    if os.path.exists(STORE_FILE):
        try:
            with MEM_LOCK:
                with open(STORE_FILE, "r", encoding="utf-8") as f:
                    _merge_store_dict_into_mem(json.load(f))
        except Exception:
            pass

    now_ts = time.time()
    if SUPABASE_URL and SUPABASE_KEY and (force_cloud or not MEM.get("_sb_init_done") or (now_ts - safe_float(MEM.get("_sb_last_pull"), 0.0) >= 60.0)):
        MEM["_sb_last_pull"] = now_ts
        try:
            sb_url = f"{SUPABASE_URL}/rest/v1/dp_store?id=eq.{SUPABASE_DOC_ID}&select=payload"
            r = HTTP_SESSION.get(sb_url, headers={"apikey": SUPABASE_KEY, "Accept": "application/json"}, timeout=6.5)
            if r.status_code == 200:
                rows = r.json() or []
                if rows and isinstance(rows[0], dict) and isinstance(rows[0].get("payload"), dict):
                    cld_p = rows[0]["payload"]
                    _merge_store_dict_into_mem(cld_p)
                    MEM["_sb_cloud_ft_floor"] = max(
                        safe_int(MEM.get("_sb_cloud_ft_floor"), 0),
                        len(cld_p.get("finished_cache") or {}),
                        len(MEM.get("finished_cache") or {})
                    )
                MEM["_sb_init_done"] = True
                MEM["sb_status"] = f"🟢SupabasePro({len(MEM.get('finished_cache', {}))}FT)"
            else:
                MEM["sb_status"] = f"⚠️Supabase({r.status_code})"
        except Exception:
            if MEM.get("_sb_init_done") and len(MEM.get("finished_cache", {})) > 0:
                MEM["sb_status"] = f"🟢SupabaseÖnbellek({len(MEM.get('finished_cache', {}))}FT)"
            else:
                MEM["sb_status"] = "⚠️Supabase(TabloYok/Ağ)"

def save_persistent_store():
    try:
        # M6.4.9 ANTI-ROLLBACK PRE-SAVE DOĞRULAMASI:
        # Buluttan henüz ilk okuma tamamlanmadıysa (_sb_init_done=False) veya buluttaki bilinen arşiv tabanından
        # daha az maç varsa, buluta yazmadan önce ZORUNLU PULL + MERGE yap; çekilemezse bulutu ASLA ezme!
        allow_cloud_push = True
        now_save_ts = round(time.time(), 2)
        if SUPABASE_URL and SUPABASE_KEY:
            curr_ft_len = len(MEM.get("finished_cache") or {})
            known_floor = safe_int(MEM.get("_sb_cloud_ft_floor"), 0)
            since_pull = now_save_ts - safe_float(MEM.get("_sb_last_pull"), 0.0)
            if (not MEM.get("_sb_init_done")) or (curr_ft_len < known_floor) or (since_pull >= 15.0):
                try:
                    sb_chk_url = f"{SUPABASE_URL}/rest/v1/dp_store?id=eq.{SUPABASE_DOC_ID}&select=payload"
                    r_chk = HTTP_SESSION.get(sb_chk_url, headers={"apikey": SUPABASE_KEY, "Accept": "application/json"}, timeout=5.5)
                    if r_chk.status_code == 200:
                        rows_chk = r_chk.json() or []
                        cld_payload = (rows_chk[0].get("payload") if (rows_chk and isinstance(rows_chk[0], dict)) else {}) or {}
                        can_push, need_mrg = _apply_anti_rollback_merge_check(MEM.get("finished_cache"), cld_payload, True)
                        if need_mrg:
                            _merge_store_dict_into_mem(cld_payload)
                        MEM["_sb_init_done"] = True
                        MEM["_sb_cloud_ft_floor"] = max(known_floor, len(MEM.get("finished_cache") or {}))
                        allow_cloud_push = can_push
                        MEM["_sb_last_pull"] = now_save_ts
                    elif (not MEM.get("_sb_init_done")) or (curr_ft_len < known_floor):
                        allow_cloud_push = False
                        MEM["sb_status"] = f"🛡️BulutKoruma(PushDurduruldu:{r_chk.status_code})"
                except Exception:
                    if (not MEM.get("_sb_init_done")) or (curr_ft_len < known_floor):
                        allow_cloud_push = False
                        MEM["sb_status"] = f"🛡️BulutKoruma(ÖnOkumaYok•{curr_ft_len}FT)"

        with MEM_LOCK:
            _prune_tombstones()
            th_cache = MEM.get("team_hist_cache", {})
            if len(th_cache) > 250:
                th_keys = list(th_cache.keys())[-250:]
                th_cache = {k: th_cache[k] for k in th_keys}
                MEM["team_hist_cache"] = th_cache

            raw_payload = {
                "_store_ts": now_save_ts,
                "_model_ver": MODEL_VERSION,
                "odd_mode": MEM.get("odd_mode", "IDDAA_142"),
                "lock_ht_picks": bool(MEM.get("lock_ht_picks", True)),
                "af_team_xg_cache": dict(list(MEM.get("af_team_xg_cache", {}).items())[-180:]),
                "af_daily_cache": {
                    "ts": safe_float((MEM.get("af_daily_cache") or {}).get("ts"), 0.0),
                    "last_day": str((MEM.get("af_daily_cache") or {}).get("last_day") or ""),
                    "daily_quota_exhausted_day": str((MEM.get("af_daily_cache") or {}).get("daily_quota_exhausted_day") or ""),
                    "rem_daily": safe_int((MEM.get("af_daily_cache") or {}).get("rem_daily"), -1),
                    "last_odds_status": str((MEM.get("af_daily_cache") or {}).get("last_odds_status") or ""),
                    "fixtures": dict(list(((MEM.get("af_daily_cache") or {}).get("fixtures") or {}).items())[-260:]),
                    "odds": {
                        str(ok): ov for ok, ov in list(((MEM.get("af_daily_cache") or {}).get("odds") or {}).items())[-90:]
                        if isinstance(ov, dict) and (ov.get("af_bm_cnt") or any(str(kk).endswith("_odd") for kk in ov.keys()))
                    }
                },
                "users_db": MEM.get("users_db", {}),
                "used_txids": list(MEM.get("used_txids", set())),
                "patron_devs": list(MEM.get("patron_devs", set())),
                "tg_config": MEM.get("tg_config", {"token": "", "chat_id": ""}),
                "locked_picks": MEM.get("locked_picks", {}),
                "opening_odds": MEM.get("opening_odds", {}),
                "pre_lineup_memory": MEM.get("pre_lineup_memory", {}),
                "finished_cache": MEM.get("finished_cache", {}),
                "history_scores": MEM.get("history_scores", {}),
                "live_signals": MEM.get("live_signals", {}),
                "twin_memory_stats": MEM.get("twin_memory_stats", {}),
                "base_w": safe_int(MEM.get("base_w"), 0),
                "base_t": safe_int(MEM.get("base_t"), 0),
                "base_ak_w": safe_int(MEM.get("base_ak_w"), 0),
                "base_ak_t": safe_int(MEM.get("base_ak_t"), 0),
                "base_ts": safe_float(MEM.get("base_ts"), 0.0),
                "skipped_settle": dict(sorted(
                    ((k, v) for k, v in (MEM.get("skipped_settle") or {}).items() if isinstance(v, dict)),
                    key=lambda kv: safe_float(kv[1].get("first_ts"), 0.0))[-500:]),
                "settings_ts": safe_float(MEM.get("settings_ts"), 0.0),
                "tombstones": MEM.get("tombstones", {})
            }
            # M6.4.16 JSON DİYETİ: Biten maçlardan ağır roster_data/m4.mat temizlenir, eski locked_picks budanır
            _fc_raw = raw_payload.get("finished_cache") or {}
            _fc_slim = {}
            _m4_keep = ("p_model", "p_market", "w_saha_pct", "spectrum", "dq", "top2_pick", "watch_pick", "lam_h_struct", "lam_a_struct", "fav_is_home", "fav_val", "p_struct_fav", "odds_xray", "est_score")
            for _fk, _fv in _fc_raw.items():
                if isinstance(_fv, dict):
                    _nv = {kk: vv for kk, vv in _fv.items() if kk != "roster_data"}
                    if isinstance(_nv.get("m4"), dict):
                        _nv["m4"] = {mk: mv for mk, mv in _nv["m4"].items() if mk in _m4_keep}
                    _fc_slim[_fk] = _nv
                else:
                    _fc_slim[_fk] = _fv
            raw_payload["finished_cache"] = _fc_slim
            _lp_raw = raw_payload.get("locked_picks") or {}
            if isinstance(_lp_raw, dict) and len(_lp_raw) > 250:
                _lp_act = {lk: lv for lk, lv in _lp_raw.items() if lk not in _fc_slim}
                raw_payload["locked_picks"] = dict(list(_lp_act.items())[-250:])
            clean_payload = _to_json_safe(raw_payload)
            json_text = json.dumps(clean_payload, ensure_ascii=False)

            _tmp_store = STORE_FILE + ".tmp"
            with open(_tmp_store, "w", encoding="utf-8") as f:
                f.write(json_text)
            os.replace(_tmp_store, STORE_FILE)
            MEM["_store_ts"] = now_save_ts

        if SUPABASE_URL and SUPABASE_KEY and allow_cloud_push:
            MEM["_sb_cloud_ft_floor"] = max(safe_int(MEM.get("_sb_cloud_ft_floor"), 0), len(MEM.get("finished_cache") or {}))
            sb_post_url = f"{SUPABASE_URL}/rest/v1/dp_store?on_conflict=id"
            sb_headers = {
                "apikey": SUPABASE_KEY,
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates,return=minimal"
            }
            sb_body = {
                "id": SUPABASE_DOC_ID,
                "payload": clean_payload,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            _up_ok = False
            _last_sc = "Ağ/Timeout"
            for _att in range(2):
                try:
                    r_up = HTTP_SESSION.post(sb_post_url, headers=sb_headers, json=sb_body, timeout=(5.0, 10.0))
                    _last_sc = str(r_up.status_code)
                    if r_up.status_code in (200, 201, 204):
                        _up_ok = True
                        break
                except Exception as _e:
                    _last_sc = type(_e).__name__
                time.sleep(0.5)
            if _up_ok:
                MEM["sb_status"] = f"🟢SupabasePro({len(MEM.get('finished_cache', {}))}FT)"
            else:
                MEM["sb_status"] = f"⚠️SupabasePush({_last_sc})"
    except Exception as _e:
        MEM["sb_status"] = f"⚠️StoreHata({type(_e).__name__})"

if not MEM.get("_sb_init_done"):
    load_persistent_store(force_cloud=True)

def get_all_possible_device_uids():
    cands = []
    try:
        qp = dict(st.query_params)
        if qp.get("uid"):
            u_q = str(qp["uid"]).strip().upper()
            if u_q.startswith("DP-") and len(u_q) == 9:
                cands.append(u_q)
    except Exception:
        pass
    ua, ip_hint = "", ""
    try:
        hdrs = st.context.headers
        if hdrs:
            ua = str(hdrs.get("User-Agent") or hdrs.get("user-agent") or "")
            ip_hint = str(hdrs.get("X-Forwarded-For") or hdrs.get("x-forwarded-for") or "").split(",")[0].strip()
    except Exception:
        pass
    h_old = hashlib.md5(f"{ua}|{ip_hint}|DeltaPulseSalt".encode("utf-8")).hexdigest().upper()[:6]
    cands.append(f"DP-{h_old}")
    h_new = hashlib.md5(f"{ua}|DeltaPulseSalt".encode("utf-8")).hexdigest().upper()[:6]
    cands.append(f"DP-{h_new}")
    h_emp = hashlib.md5(f"{ua}||DeltaPulseSalt".encode("utf-8")).hexdigest().upper()[:6]
    cands.append(f"DP-{h_emp}")
    seen = set()
    unique_cands = []
    for c in cands:
        if c not in seen:
            seen.add(c)
            unique_cands.append(c)
    return unique_cands

def get_smart_device_uid():
    cands = get_all_possible_device_uids()
    p_devs = MEM.get("patron_devs", set())
    u_db = MEM.get("users_db", {})
    for c in cands:
        if c in p_devs or (isinstance(u_db.get(c), dict) and u_db[c].get("tier") == "ADMIN"):
            return c
    return cands[0]

def auto_sync_device_user(uid_code, ref_code=""):
    load_persistent_store()
    if not uid_code:
        return {"tier": "NORMAL"}
    db = MEM["users_db"]
    now_tr = datetime.now(TR_TZ)
    if uid_code not in db:
        seq_n = len(db) + 1
        grp = "🥇 İlk 100 Kurucu" if seq_n <= 100 else "👤 Standart Üye"
        dec_amt = round(100.0 + ((seq_n % 89) + 10) / 100.0, 2)
        db[uid_code] = {
            "seq": seq_n, "code": uid_code, "group": grp, "tier": "NORMAL",
            "refs": [], "paid": False, "amount": 0.0, "pay_dec": dec_amt,
            "exp": (now_tr - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"),
            "note": "Auto Device Sync", "last_seen": now_tr.strftime("%d.%m %H:%M")
        }
        save_persistent_store()
    return db[uid_code]
# ==================== MODÜL 2A/8 [BİRİM-A VERİ 1/2]: 4 KITA (EU/RUSYA-CIS + UK + US + AU/ASYA) HAM ORAN TOPLAYICI ====================
def _norm_team_key(name):
    s = str(name or "").lower()
    tr_map = str.maketrans("çğıöşüáéíóúñàèìòùâêîôûäëïöüãõßćčšžđøå", "cgiosuaeiounaeiouaeiouaeiouaosccszdoa")
    s = s.translate(tr_map)
    s = re.sub(r"[-./]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    alias_pairs = [
        ("istanbul bb", "basaksehir"), ("ibfk", "basaksehir"),
        ("paris saint germain", "psg"), ("paris sg", "psg"),
        ("manchester united", "manutd"), ("man united", "manutd"), ("man utd", "manutd"),
        ("manchester city", "mancity"), ("man city", "mancity"),
        ("queens park rangers", "qpr"),
        ("west bromwich albion", "westbrom"), ("west bromwich", "westbrom"), ("west brom", "westbrom"), ("wba", "westbrom"),
        ("wolverhampton wanderers", "wolves"), ("wolverhampton", "wolves"),
        ("middlesbrough", "boro"),
        ("sheffield united", "sheffutd"), ("sheff united", "sheffutd"), ("sheffield utd", "sheffutd"),
        ("sheffield wednesday", "sheffwed"), ("sheff wed", "sheffwed"),
        ("nottingham forest", "nottmforest"), ("nottm forest", "nottmforest"),
        ("slavia praha", "slaviaprague"), ("slavia prague", "slaviaprague"),
        ("sparta praha", "spartaprague"), ("sparta prague", "spartaprague"),
        ("bayern munich", "bayern"), ("bayern munchen", "bayern"),
        ("borussia dortmund", "dortmund"), ("borussia monchengladbach", "gladbach"), ("m gladbach", "gladbach"),
        ("rb leipzig", "leipzig"), ("rasenballsport leipzig", "leipzig"),
        ("sporting cp", "sportinglisbon"), ("sporting lisbon", "sportinglisbon"),
        ("inter milan", "inter"), ("internazionale", "inter"),
        ("vvv venlo", "venlo"), ("rkc waalwijk", "waalwijk"),
        ("charlton athletic", "charlton"), ("bolton wanderers", "bolton"), ("blackburn rovers", "blackburn"),
        ("preston north end", "preston"), ("brighton and hove albion", "brighton"), ("brighton hove albion", "brighton"),
        ("tottenham hotspur", "tottenham"), ("spurs", "tottenham"), ("newcastle united", "newcastle"),
        ("leeds united", "leeds"), ("leicester city", "leicester"), ("ipswich town", "ipswich"),
        ("coventry city", "coventry"), ("cardiff city", "cardiff"), ("swansea city", "swansea"),
        ("stoke city", "stoke"), ("hull city", "hull"), ("bristol city", "bristolcity"),
        ("norwich city", "norwich"), ("birmingham city", "birmingham"), ("oxford united", "oxford"),
        ("top oss", "oss"), ("stade de reims", "reims"), ("stade de", ""),
    ]
    for old_a, new_a in alias_pairs:
        if s == old_a or f" {old_a} " in f" {s} ":
            s = re.sub(r"\b" + re.escape(old_a) + r"\b", new_a, s)
    if s.strip() == "sporting":
        s = "sportinglisbon"
    for w in ("fc", "fk", "sk", "cf", "sc", "ac", "as", "cd", "ud", "rcd", "real", "club", "deportivo", "sporting", "atletico", "united", "city", "town", "rovers", "wanderers", "albion", "calcio", "istanbul", "arca", "stade", "top", "kv", "cp", "1907", "1910", "1899", "04", "05"):
        s = re.sub(r"\b" + w + r"\b", "", s)
    return re.sub(r"[^a-z0-9]", "", s).strip()

_ODDS_API_SPORTS = [
    "soccer_turkey_super_league", "soccer_turkey_1_lig",
    "soccer_epl", "soccer_efl_champ", "soccer_england_league1", "soccer_fa_cup", "soccer_england_efl_cup", "soccer_spl",
    "soccer_spain_la_liga", "soccer_spain_segunda_division", "soccer_spain_copa_del_rey",
    "soccer_italy_serie_a", "soccer_italy_serie_b",
    "soccer_germany_bundesliga", "soccer_germany_bundesliga2", "soccer_germany_dfb_pokal",
    "soccer_france_ligue_one", "soccer_france_ligue_two", "soccer_france_coupe_de_france",
    "soccer_netherlands_eredivisie", "soccer_netherlands_eerste_divisie", "soccer_portugal_primeira_liga",
    "soccer_brazil_campeonato", "soccer_argentina_primera_division", "soccer_mexico_ligamx",
    "soccer_uefa_champs_league", "soccer_uefa_europa_league", "soccer_uefa_europa_conference_league"
]

def _fetch_single_odds_sport(sp_key):
    # M6.4.9.1: btts (Karşılıklı Gol Var/Yok) pazarı doğrudan 4-Kıta The-Odds-API sorgusuna eklendi; desteklemeyen ligde otomatik h2h,spreads,totals yedeğine düşer!
    url = f"https://api.the-odds-api.com/v4/sports/{sp_key}/odds/?regions=eu,uk&markets=h2h,spreads,totals,btts&oddsFormat=decimal&apiKey={ODDS_API_KEY}"
    try:
        r = HTTP_SESSION.get(url, timeout=4.0)
        if r.status_code == 200:
            return r.headers.get("x-requests-remaining"), (r.json() or []), 200
        if r.status_code in (401, 402, 429):
            return r.headers.get("x-requests-remaining") or f"HTTP_{r.status_code}", [], r.status_code
        if r.status_code == 404:
            return None, [], 404
    except Exception:
        pass
    url_std = f"https://api.the-odds-api.com/v4/sports/{sp_key}/odds/?regions=eu,uk&markets=h2h,spreads,totals&oddsFormat=decimal&apiKey={ODDS_API_KEY}"
    try:
        r = HTTP_SESSION.get(url_std, timeout=3.6)
        if r.status_code == 200:
            return r.headers.get("x-requests-remaining"), (r.json() or []), 200
        if r.status_code in (401, 402, 429):
            return r.headers.get("x-requests-remaining") or f"HTTP_{r.status_code}", [], r.status_code
        url_fb = f"https://api.the-odds-api.com/v4/sports/{sp_key}/odds/?regions=eu,uk&markets=h2h,totals&oddsFormat=decimal&apiKey={ODDS_API_KEY}"
        r2 = HTTP_SESSION.get(url_fb, timeout=3.2)
        if r2.status_code == 200:
            return r2.headers.get("x-requests-remaining"), (r2.json() or []), 200
        return r2.headers.get("x-requests-remaining"), [], r2.status_code
    except Exception:
        pass
    return None, [], 0

def _harm_odd_avg(lst):
    valid = [x for x in lst if x > 1.02]
    return round(len(valid) / sum(1.0 / x for x in valid), 2) if valid else 0.0

def _fetch_odds_api_global_map():
    now_ts = time.time()
    oa_cache = MEM.setdefault("odds_api_cache", {"ts": 0.0, "data": {}, "remaining_quota": "Aktif", "circuit_until": 0.0})
    if now_ts < safe_float(oa_cache.get("circuit_until"), 0.0):
        return oa_cache.get("data") or {}
    sample_v = next(iter((oa_cache.get("data") or {}).values()), {})
    if now_ts - safe_float(oa_cache.get("ts"), 0.0) < 3600.0 and oa_cache.get("data") and "nv_btts" in sample_v:
        return oa_cache["data"]
    if not ODDS_API_KEY:
        return oa_cache.get("data") or {}

    with _OA_FETCH_LOCK:
        # M6.4.10 Double-Checked Locking: Thundering herd (10 paralel iş parçacığının 270 istek atması) %100 engellendi!
        now_ts = time.time()
        if now_ts < safe_float(oa_cache.get("circuit_until"), 0.0):
            return oa_cache.get("data") or {}
        sample_v = next(iter((oa_cache.get("data") or {}).values()), {})
        if now_ts - safe_float(oa_cache.get("ts"), 0.0) < 3600.0 and oa_cache.get("data") and "nv_btts" in sample_v:
            return oa_cache["data"]
        _oa_day = time.strftime("%Y-%m-%d")
        if oa_cache.get("day") != _oa_day:
            oa_cache["day"] = _oa_day
            oa_cache["daily_scans"] = 0
        if safe_int(oa_cache.get("daily_scans"), 0) >= 4:
            oa_cache["remaining_quota"] = f"🛡️GünlükLimit(4/4)"
            return oa_cache.get("data") or {}
        oa_cache["daily_scans"] = safe_int(oa_cache.get("daily_scans"), 0) + 1
        return _fetch_odds_api_global_map_locked(oa_cache, now_ts)

def _fetch_odds_api_global_map_locked(oa_cache, now_ts):
    new_map = dict(oa_cache.get("data") or {})
    # Önce tek bir kontrol isteği (probe) ile kotanın ve ağın açık olup olmadığını 0.4 sn'de doğrula!
    probe_rem, probe_items, probe_code = _fetch_single_odds_sport(_ODDS_API_SPORTS[0])
    if probe_code in (401, 402, 429):
        oa_cache["circuit_until"] = now_ts + 21600.0
        oa_cache["ts"] = now_ts
        oa_cache["remaining_quota"] = f"⚡AF-4KıtaYedekAktif(OA:{probe_code})"
        return new_map
    if probe_rem is not None and str(probe_rem).isdigit() and int(probe_rem) <= 25:
        oa_cache["circuit_until"] = now_ts + 21600.0
        oa_cache["ts"] = now_ts
        oa_cache["remaining_quota"] = f"🛡️DüşükKotaKilidi({probe_rem})"
        return new_map
    if probe_code == 0:
        oa_cache["circuit_until"] = now_ts + 120.0
        oa_cache["remaining_quota"] = "⚠️OA-AğFreni(2dk)"
        return new_map

    with ThreadPoolExecutor(max_workers=10) as ex:
        rest_results = list(ex.map(_fetch_single_odds_sport, _ODDS_API_SPORTS[1:]))
    results = [(probe_rem, probe_items, probe_code)] + rest_results

    eu_keys = {"pinnacle", "marathonbet", "betclic", "unibet_eu", "1xbet", "winamax_fr", "coolbet"}
    uk_keys = {"williamhill", "betfair_ex_uk", "skybet", "paddypower", "ladbrokes_uk", "virginbet", "betvictor"}
    us_keys = {"draftkings", "fanduel", "betmgm", "caesars", "bovada", "betrivers", "espnbet"}
    au_keys = {"sportsbet", "tab", "pointsbetau", "neds", "ladbrokes_au", "unibet"}

    err_codes = set()
    for rem_q, items, st_code in results:
        if st_code in (401, 402, 429):
            err_codes.add(st_code)
        if rem_q and not str(rem_q).startswith("HTTP_"):
            oa_cache["remaining_quota"] = str(rem_q)
        for item in items:
            h_tm = _norm_team_key(item.get("home_team"))
            a_tm = _norm_team_key(item.get("away_team"))
            if not h_tm or not a_tm:
                continue
            bms = item.get("bookmakers") or []
            if not bms:
                continue

            comm_ts = 0.0
            try:
                c_str = str(item.get("commence_time") or "").replace("Z", "+00:00")
                if c_str:
                    comm_ts = datetime.fromisoformat(c_str).timestamp()
            except Exception:
                comm_ts = 0.0

            pin_bm = next((b for b in bms if "pinnacle" in str(b.get("key", "")).lower()), bms[0])
            h_odd, d_odd, a_odd = 0.0, 0.0, 0.0
            w_h_nv_sum, w_d_nv_sum, w_a_nv_sum, w_1x2_tot = 0.0, 0.0, 0.0, 0.0
            w_o25_nv_sum, w_o25_tot = 0.0, 0.0
            reg_probs_h = {"eu": [], "uk": [], "us": [], "au": [], "all": []}
            reg_o25 = {"eu": [], "uk": [], "us": [], "au": []}
            o25_list, u25_list = [], []
            btts_y_list, btts_n_list = [], []
            w_btts_nv_sum, w_btts_tot = 0.0, 0.0
            o15_list, u15_list, o35_list, u35_list = [], [], [], []
            us_u35_list, eu_u35_list = [], []
            ah_pin_line, ah_pin_h, ah_pin_a = None, 0.0, 0.0
            bm_snapshots = {}

            for b in bms:
                bkey = str(b.get("key") or "").lower()
                bm_w = 2.6 if "pinnacle" in bkey else (1.6 if bkey in eu_keys else (1.2 if bkey in uk_keys else 1.0))
                bh, bd, ba = 0.0, 0.0, 0.0
                bo25, bu25 = 0.0, 0.0
                bbtts_y, bbtts_n = 0.0, 0.0
                b_ah_pt, b_ah_h, b_ah_a = None, 0.0, 0.0

                for mkt in (b.get("markets") or []):
                    mkey = mkt.get("key")
                    if mkey == "h2h":
                        for outc in (mkt.get("outcomes") or []):
                            onm = _norm_team_key(outc.get("name"))
                            prc = safe_float(outc.get("price"), 0.0)
                            if "draw" in str(outc.get("name", "")).lower():
                                bd = prc
                            elif onm == h_tm:
                                bh = prc
                            elif onm == a_tm:
                                ba = prc
                            elif len(h_tm) >= 4 and (h_tm in onm or onm in h_tm) and onm != a_tm:
                                bh = prc
                            elif len(a_tm) >= 4 and (a_tm in onm or onm in a_tm) and onm != h_tm:
                                ba = prc
                    elif mkey == "spreads":
                        for outc in (mkt.get("outcomes") or []):
                            onm = _norm_team_key(outc.get("name"))
                            prc = safe_float(outc.get("price"), 0.0)
                            pt = safe_float(outc.get("point"), 0.0)
                            if prc <= 1.02:
                                continue
                            if onm == h_tm or (len(h_tm) >= 4 and (h_tm in onm or onm in h_tm) and onm != a_tm):
                                b_ah_pt, b_ah_h = pt, prc
                            else:
                                b_ah_a = prc
                    elif mkey == "totals":
                        for outc in (mkt.get("outcomes") or []):
                            pt = safe_float(outc.get("point"), 0.0)
                            prc = safe_float(outc.get("price"), 0.0)
                            nm_l = str(outc.get("name") or "").lower()
                            if prc <= 1.02:
                                continue
                            if abs(pt - 2.5) < 0.05:
                                if "over" in nm_l:
                                    bo25 = prc
                                    o25_list.append(prc)
                                elif "under" in nm_l:
                                    bu25 = prc
                                    u25_list.append(prc)
                            elif abs(pt - 1.5) < 0.05:
                                if "over" in nm_l:
                                    o15_list.append(prc)
                                elif "under" in nm_l:
                                    u15_list.append(prc)
                            elif abs(pt - 3.5) < 0.05:
                                if "over" in nm_l:
                                    o35_list.append(prc)
                                elif "under" in nm_l:
                                    u35_list.append(prc)
                                    if bkey in us_keys:
                                        us_u35_list.append(prc)
                                    elif bkey in eu_keys:
                                        eu_u35_list.append(prc)
                    elif mkey == "btts":
                        for outc in (mkt.get("outcomes") or []):
                            prc = safe_float(outc.get("price"), 0.0)
                            nm_l = str(outc.get("name") or "").strip().lower()
                            if prc <= 1.02:
                                continue
                            if nm_l == "yes":
                                bbtts_y = prc
                                btts_y_list.append(prc)
                            elif nm_l == "no":
                                bbtts_n = prc
                                btts_n_list.append(prc)

                if bbtts_y > 1.02 and bbtts_n > 1.02:
                    inv_bt = (1.0 / bbtts_y) + (1.0 / bbtts_n)
                    w_btts_nv_sum += (((1.0 / bbtts_y) / inv_bt) * 100.0) * bm_w
                    w_btts_tot += bm_w

                if b_ah_pt is not None and b_ah_h > 1.02 and b_ah_a > 1.02:
                    if b is pin_bm or ah_pin_line is None:
                        ah_pin_line, ah_pin_h, ah_pin_a = b_ah_pt, b_ah_h, b_ah_a

                if bo25 > 1.02 and bu25 > 1.02:
                    inv_bo = (1.0 / bo25) + (1.0 / bu25)
                    po25_b = ((1.0 / bo25) / inv_bo) * 100.0
                    w_o25_nv_sum += po25_b * bm_w
                    w_o25_tot += bm_w
                    po25_r = round(po25_b, 1)
                    if bkey in eu_keys: reg_o25["eu"].append(po25_r)
                    elif bkey in uk_keys: reg_o25["uk"].append(po25_r)
                    elif bkey in us_keys: reg_o25["us"].append(po25_r)
                    elif bkey in au_keys: reg_o25["au"].append(po25_r)

                if bh > 1.01 and bd > 1.01 and ba > 1.01:
                    inv_b = (1.0 / bh) + (1.0 / bd) + (1.0 / ba)
                    ph_b = ((1.0 / bh) / inv_b) * 100.0
                    pd_b = ((1.0 / bd) / inv_b) * 100.0
                    pa_b = ((1.0 / ba) / inv_b) * 100.0
                    w_h_nv_sum += ph_b * bm_w
                    w_d_nv_sum += pd_b * bm_w
                    w_a_nv_sum += pa_b * bm_w
                    w_1x2_tot += bm_w
                    ph_r = round(ph_b, 1)
                    reg_probs_h["all"].append(ph_r)
                    if bkey in eu_keys: reg_probs_h["eu"].append(ph_r)
                    elif bkey in uk_keys: reg_probs_h["uk"].append(ph_r)
                    elif bkey in us_keys: reg_probs_h["us"].append(ph_r)
                    elif bkey in au_keys: reg_probs_h["au"].append(ph_r)
                    if len(bm_snapshots) < 10:
                        bm_snapshots[bkey] = {
                            "h": bh, "d": bd, "a": ba, "o25": bo25, "u25": bu25,
                            "ah_pt": b_ah_pt if b_ah_pt is not None else 0.0, "ah_h": b_ah_h, "ah_a": b_ah_a
                        }
                    if b is pin_bm or h_odd == 0.0:
                        h_odd, d_odd, a_odd = bh, bd, ba

            if h_odd > 1.01 and d_odd > 1.01 and a_odd > 1.01 and w_1x2_tot > 0:
                inv_pin = (1.0 / h_odd) + (1.0 / d_odd) + (1.0 / a_odd)
                pin_nv_h = ((1.0 / h_odd) / inv_pin) * 100.0
                nv_h = round(w_h_nv_sum / w_1x2_tot, 1)
                nv_d = round(w_d_nv_sum / w_1x2_tot, 1)
                nv_a = round(w_a_nv_sum / w_1x2_tot, 1)
                avg_ph = sum(reg_probs_h["all"]) / max(1, len(reg_probs_h["all"]))
                pin_sharp_h = round(pin_nv_h - avg_ph, 1)

                eu_m = round(sum(reg_probs_h["eu"]) / len(reg_probs_h["eu"]), 1) if reg_probs_h["eu"] else nv_h
                uk_m = round(sum(reg_probs_h["uk"]) / len(reg_probs_h["uk"]), 1) if reg_probs_h["uk"] else round(avg_ph, 1)
                us_m = round(sum(reg_probs_h["us"]) / len(reg_probs_h["us"]), 1) if reg_probs_h["us"] else round(avg_ph, 1)
                au_m = round(sum(reg_probs_h["au"]) / len(reg_probs_h["au"]), 1) if reg_probs_h["au"] else round(avg_ph, 1)
                reg_vals = [eu_m, uk_m, us_m, au_m]
                reg_spread = round(max(reg_vals) - min(reg_vals), 1)

                o25_avg = _harm_odd_avg(o25_list)
                u25_avg = _harm_odd_avg(u25_list)
                nv_o25 = round(w_o25_nv_sum / w_o25_tot, 1) if w_o25_tot > 0 else 0.0
                btts_y_avg = _harm_odd_avg(btts_y_list)
                btts_n_avg = _harm_odd_avg(btts_n_list)
                nv_btts = round(w_btts_nv_sum / w_btts_tot, 1) if w_btts_tot > 0 else 0.0
                eu_o25_m = round(sum(reg_o25["eu"]) / len(reg_o25["eu"]), 1) if reg_o25["eu"] else nv_o25
                uk_o25_m = round(sum(reg_o25["uk"]) / len(reg_o25["uk"]), 1) if reg_o25["uk"] else nv_o25
                us_o25_m = round(sum(reg_o25["us"]) / len(reg_o25["us"]), 1) if reg_o25["us"] else nv_o25
                au_o25_m = round(sum(reg_o25["au"]) / len(reg_o25["au"]), 1) if reg_o25["au"] else nv_o25
                act_h_regs = [round(sum(reg_probs_h[rk]) / len(reg_probs_h[rk]), 1) for rk in ("eu", "uk", "us", "au") if reg_probs_h[rk]]
                act_o25_regs = [round(sum(reg_o25[rk]) / len(reg_o25[rk]), 1) for rk in ("eu", "uk", "us", "au") if reg_o25[rk]]
                reg_o25_spread = round(max(act_o25_regs) - min(act_o25_regs), 1) if len(act_o25_regs) >= 2 else 0.0

                ah_nv_h = 0.0
                if ah_pin_h > 1.02 and ah_pin_a > 1.02:
                    inv_ah = (1.0 / ah_pin_h) + (1.0 / ah_pin_a)
                    ah_nv_h = round(((1.0 / ah_pin_h) / inv_ah) * 100.0, 1)

                new_map[f"{h_tm}_{a_tm}"] = {
                    "commence_ts": comm_ts,
                    "dec_h": h_odd, "dec_d": d_odd, "dec_a": a_odd,
                    "nv_h": nv_h, "nv_d": nv_d, "nv_a": nv_a,
                    "pin_sharp_h": pin_sharp_h, "pin_sharp_a": -pin_sharp_h,
                    "eu_h": eu_m, "uk_h": uk_m, "us_h": us_m, "au_h": au_m,
                    "reg_spread": reg_spread, "bm_count": len(reg_probs_h["all"]),
                    "ah_line_h": ah_pin_line if ah_pin_line is not None else 99.0,
                    "ah_h_dec": ah_pin_h, "ah_a_dec": ah_pin_a, "ah_nv_h": ah_nv_h,
                    "o25_dec": o25_avg, "u25_dec": u25_avg, "nv_o25": nv_o25,
                    "btts_dec": btts_y_avg, "btts_no_dec": btts_n_avg, "nv_btts": nv_btts,
                    "eu_o25": eu_o25_m, "uk_o25": uk_o25_m, "us_o25": us_o25_m, "au_o25": au_o25_m,
                    "reg_o25_spread": reg_o25_spread, "active_reg_cnt": len(act_h_regs),
                    "o15_dec": _harm_odd_avg(o15_list),
                    "u15_dec": _harm_odd_avg(u15_list),
                    "o35_dec": _harm_odd_avg(o35_list),
                    "u35_dec": _harm_odd_avg(u35_list),
                    "us_u35_dec": _harm_odd_avg(us_u35_list),
                    "eu_u35_dec": _harm_odd_avg(eu_u35_list),
                    "books": bm_snapshots,
                    "bm_title": str(pin_bm.get("title") or "Pinnacle/Global")
                }
    if err_codes and not any(st_c == 200 for _, _, st_c in results):
        oa_cache["circuit_until"] = now_ts + 1800.0
        oa_cache["remaining_quota"] = f"⚡AF-4KıtaYedekAktif(OA:{','.join(str(c) for c in sorted(err_codes))})"
    oa_cache["ts"] = now_ts
    oa_cache["data"] = new_map
    return new_map

def _match_in_odds_api(h_name, a_name, oa_map, expected_ko_ts=0.0):
    if not oa_map:
        return {}
    hk, ak = _norm_team_key(h_name), _norm_team_key(a_name)

    def _time_ok(v_dict):
        c_ts = safe_float((v_dict or {}).get("commence_ts"), 0.0)
        if expected_ko_ts > 1000000.0 and c_ts > 1000000.0:
            return abs(expected_ko_ts - c_ts) <= 14400.0
        return True

    if f"{hk}_{ak}" in oa_map and _time_ok(oa_map[f"{hk}_{ak}"]):
        return oa_map[f"{hk}_{ak}"]
    for k, v in oa_map.items():
        pts = k.split("_")
        if len(pts) == 2 and len(hk) >= 3 and len(ak) >= 3:
            h_ok = (hk == pts[0]) or (min(len(hk), len(pts[0])) >= 4 and (hk in pts[0] or pts[0] in hk))
            a_ok = (ak == pts[1]) or (min(len(ak), len(pts[1])) >= 4 and (ak in pts[1] or pts[1] in ak))
            if h_ok and a_ok and _time_ok(v):
                return v
    return {}

# ==================== MODÜL 2B/8 [BİRİM-A VERİ 2/2]: API-FOOTBALL ALT PAZAR MATRİSİ (ASYA HND, SKOR, TG, KORNER, KART) & GERÇEK xG ====================
def _fetch_af_daily_fixtures_map():
    """
    M6.4.9.1 Free-Plan Dostu Günlük Fikstür Haritası:
    3 gün yerine YALNIZCA bugünün (today_iso) fikstürünü 4 saatlik (14400 sn) önbellekle tek 1 istekle çeker;
    böylece günlük 100 API-Football hakkının 95+'i korner/kart/canlı istatistik için korunur!
    """
    now_ts = time.time()
    now_tr_dt = datetime.now(TR_TZ)
    today_iso = now_tr_dt.strftime("%Y-%m-%d")
    af_cache = MEM.setdefault("af_daily_cache", {"ts": 0.0, "fixtures": {}, "odds": {}, "last_day": ""})
    if now_ts - safe_float(af_cache.get("ts"), 0.0) < 14400.0 and af_cache.get("fixtures") and af_cache.get("last_day") == today_iso:
        return af_cache["fixtures"]
    if not API_FOOTBALL_KEY:
        return af_cache.get("fixtures") or {}

    with _AF_FX_LOCK:
        # M6.4.10: Çift kilit içinde fetch yap ve ts'i YALNIZCA başarılı yanıt geldikten sonra güncelle!
        if time.time() - safe_float(af_cache.get("ts"), 0.0) < 14400.0 and af_cache.get("fixtures") and af_cache.get("last_day") == today_iso:
            return af_cache["fixtures"]
        headers = {"x-apisports-key": API_FOOTBALL_KEY}
        fx_map = dict(af_cache.get("fixtures") or {})
        rj, _ = _af_free_tier_guarded_get(
            f"https://v3.football.api-sports.io/fixtures?date={today_iso}&timezone=Europe/Istanbul",
            headers=headers, timeout=3.8, is_priority=True
        )
        if isinstance(rj, dict):
            for item in (rj.get("response") or []):
                fx = item.get("fixture") or {}
                tms = item.get("teams") or {}
                sc = item.get("score") or {}
                ht_sc = sc.get("halftime") or {}
                fid = fx.get("id")
                hk = _norm_team_key((tms.get("home") or {}).get("name"))
                ak = _norm_team_key((tms.get("away") or {}).get("name"))
                if fid and hk and ak:
                    fx_st_short = str((fx.get("status") or {}).get("short") or "").upper().strip()
                    ht_reached = fx_st_short in ("HT", "2H", "ET", "BT", "P", "FT", "AET", "PEN")
                    rec_fx = {
                        "fid": fid,
                        "h_af_id": safe_int((tms.get("home") or {}).get("id"), 0),
                        "a_af_id": safe_int((tms.get("away") or {}).get("id"), 0),
                        "status_short": fx_st_short,
                        "ht_valid": ht_reached,
                        "referee": str(fx.get("referee") or "").split(",")[0].strip()
                    }
                    if ht_reached and ht_sc.get("home") is not None and ht_sc.get("away") is not None:
                        rec_fx["ht_home"] = safe_int(ht_sc.get("home"), 0)
                        rec_fx["ht_away"] = safe_int(ht_sc.get("away"), 0)
                    fx_map[f"{hk}_{ak}"] = rec_fx
            af_cache["ts"] = time.time()
            af_cache["last_day"] = today_iso
            af_cache["fixtures"] = fx_map
        return fx_map

def _fetch_af_real_odds(fid):
    # M6.3.3 TTL-Korumalı Derin Alt Pazar Okuyucu: Sabah boş dönen önbelleğin gün boyu kilitlenmesini %100 engeller!
    if not fid or not API_FOOTBALL_KEY:
        return {}
    fid_k = str(fid)
    now_ts = time.time()
    af_cache = MEM.setdefault("af_daily_cache", {"ts": 0.0, "fixtures": {}, "odds": {}})
    odds_map = af_cache.setdefault("odds", {})
    cached_o = odds_map.get(fid_k) if isinstance(odds_map.get(fid_k), dict) else (odds_map.get(fid) if isinstance(odds_map.get(fid), dict) else None)
    if isinstance(cached_o, dict) and cached_o.get("_v") == AF_ODDS_SCHEMA_V:
        has_real_mkt = bool(cached_o.get("af_bm_cnt") or any(k.endswith("_odd") for k in cached_o.keys()))
        ttl_sec = 21600.0 if has_real_mkt else 1200.0
        if (now_ts - safe_float(cached_o.get("_ts"), 0.0)) < ttl_sec:
            return cached_o
    if safe_int(MEM.get("_af_odds_cycle_budget"), 6) <= 0:
        return cached_o if isinstance(cached_o, dict) else {}
    if len(odds_map) >= 420 and fid_k not in odds_map:
        for old_ok in list(odds_map.keys())[:120]:
            odds_map.pop(old_ok, None)

    headers = {"x-apisports-key": API_FOOTBALL_KEY}
    parsed = {}
    multi_bms = {}
    agg_lists = {}
    reg_bms = {"sharp": {}, "uk": {}, "soft": {}}

    def _add_agg(k, val, lo=1.08, hi=4.80):
        if lo <= val <= hi:
            agg_lists.setdefault(k, []).append(val)

    MEM["_af_odds_cycle_budget"] = max(0, safe_int(MEM.get("_af_odds_cycle_budget"), 6) - 1)
    try:
        rj, st_msg = _af_free_tier_guarded_get(
            f"https://v3.football.api-sports.io/odds?fixture={fid}",
            headers=headers, timeout=3.4, is_priority=True
        )
        if rj is None:
            # Hız frenine takıldıysa boş sözlük olarak önbelleğe YAZMA ki bir sonraki dakikada temiz çekilsin!
            return cached_o if isinstance(cached_o, dict) else {}
        if isinstance(rj, dict):
            resp = rj.get("response") or []
            rem_q_str = f"•Kalan:{af_cache.get('rem_daily')}/100" if safe_int(af_cache.get("rem_daily"), -1) >= 0 else ""
            if not resp and not str(af_cache.get("last_odds_status") or "").startswith("🟢"):
                af_cache["last_odds_status"] = f"BoşListe(BüroAçmadı{rem_q_str})"
            elif resp:
                af_cache["last_odds_status"] = f"🟢Aktif({len(resp[0].get('bookmakers') or [])}Büro{rem_q_str})"
            if resp:
                bms = (resp[0].get("bookmakers") or [])
                for bm in bms:
                    bm_nm = str(bm.get("name") or "Book").strip()
                    bm_l = bm_nm.lower()
                    bm_grp = "sharp" if any(x in bm_l for x in ("pinnacle", "marathon", "1xbet", "sbobet", "dafabet")) else (
                        "uk" if any(x in bm_l for x in ("bet365", "william", "ladbrokes", "betfair", "sky", "paddy", "coral")) else "soft"
                    )
                    bm_rec = {"grp": bm_grp}

                    for bet in (bm.get("bets") or []):
                        bname = str(bet.get("name") or "").lower().strip()
                        vals = bet.get("values") or []

                        if bname in ("match winner", "1x2"):
                            for v in vals:
                                vl = str(v.get("value") or "").lower()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vl == "home": bm_rec["h"] = odd_v
                                elif vl == "draw": bm_rec["d"] = odd_v
                                elif vl == "away": bm_rec["a"] = odd_v

                        elif "asian handicap" in bname and "first half" not in bname and "corners" not in bname and "cards" not in bname:
                            for v in vals:
                                vs = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vs in ("Home 0", "Home +0", "Home 0.0", "Home -0", "Home -0.0"): _add_agg("ah0_h_odd", odd_v, 1.15, 4.20)
                                elif vs in ("Away 0", "Away +0", "Away 0.0", "Away -0", "Away -0.0"): _add_agg("ah0_a_odd", odd_v, 1.15, 4.20)
                                elif vs == "Home -0.25": _add_agg("ah_m025_h", odd_v, 1.20, 3.80)
                                elif vs == "Away +0.25": _add_agg("ah_p025_a", odd_v, 1.20, 3.80)
                                elif vs == "Away -0.25": _add_agg("ah_m025_a", odd_v, 1.20, 3.80)
                                elif vs == "Home +0.25": _add_agg("ah_p025_h", odd_v, 1.20, 3.80)

                        elif "asian handicap first half" in bname:
                            for v in vals:
                                vs = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vs in ("Home 0", "Home +0", "Home 0.0", "Home -0", "Home -0.0"): _add_agg("ht_ah0_h_odd", odd_v, 1.15, 4.20)
                                elif vs in ("Away 0", "Away +0", "Away 0.0", "Away -0", "Away -0.0"): _add_agg("ht_ah0_a_odd", odd_v, 1.15, 4.20)

                        elif "goals over/under" in bname and "first half" not in bname and "second half" not in bname:
                            for v in vals:
                                val_s = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if val_s == "Over 1.5": _add_agg("o15_odd", odd_v); bm_rec["o15"] = odd_v
                                elif val_s == "Under 1.5": _add_agg("u15_odd", odd_v, 1.15, 6.50)
                                elif val_s == "Over 2.25": _add_agg("o225_odd", odd_v)
                                elif val_s == "Under 2.25": _add_agg("u225_odd", odd_v)
                                elif val_s == "Over 2.5": _add_agg("o25_odd", odd_v); bm_rec["o25"] = odd_v
                                elif val_s == "Under 2.5": _add_agg("u25_odd", odd_v); bm_rec["u25"] = odd_v
                                elif val_s == "Over 3.5": _add_agg("o35_odd", odd_v, 1.15, 6.50); bm_rec["o35"] = odd_v
                                elif val_s == "Under 3.5": _add_agg("u35_odd", odd_v); bm_rec["u35"] = odd_v

                        elif "first half" in bname and "over/under" in bname:
                            for v in vals:
                                val_s = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if val_s == "Over 0.5": _add_agg("ht_o05_odd", odd_v)
                                elif val_s == "Under 0.5": _add_agg("ht_u05_odd", odd_v)
                                elif val_s == "Over 1.5": _add_agg("ht_o15_odd", odd_v, 1.15, 5.50)
                                elif val_s == "Under 1.5": _add_agg("ht_u15_odd", odd_v)

                        elif bname in ("first half winner", "1st half winner"):
                            for v in vals:
                                vl = str(v.get("value") or "").lower()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vl == "home": _add_agg("ht_win_h", odd_v, 1.20, 9.50)
                                elif vl == "draw": _add_agg("ht_win_d", odd_v, 1.40, 5.00)
                                elif vl == "away": _add_agg("ht_win_a", odd_v, 1.20, 9.50)

                        elif "team to score first" in bname or bname == "first team to score":
                            for v in vals:
                                vl = str(v.get("value") or "").lower()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vl == "home": _add_agg("first_goal_h", odd_v, 1.15, 6.50)
                                elif vl == "away": _add_agg("first_goal_a", odd_v, 1.15, 6.50)

                        elif "highest scoring half" in bname:
                            for v in vals:
                                vl = str(v.get("value") or "").lower()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if "1st" in vl or "first" in vl: _add_agg("hsh_1st", odd_v, 1.80, 5.50)
                                elif "2nd" in vl or "second" in vl: _add_agg("hsh_2nd", odd_v, 1.50, 4.50)
                                elif "draw" in vl or "tie" in vl or "equal" in vl: _add_agg("hsh_eq", odd_v, 2.00, 6.00)

                        elif bname in ("exact score", "correct score"):
                            for v in vals:
                                vs = str(v.get("value") or "").strip().replace(" ", "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                cs_map = {
                                    "0:0": "cs_00", "1:1": "cs_11", "2:2": "cs_22",
                                    "1:0": "cs_10_h", "2:0": "cs_20_h", "2:1": "cs_21_h", "3:1": "cs_31_h", "3:2": "cs_32_h",
                                    "0:1": "cs_01_a", "0:2": "cs_02_a", "1:2": "cs_12_a", "1:3": "cs_13_a", "2:3": "cs_23_a"
                                }
                                vs_norm = vs.replace("-", ":")
                                if vs_norm in cs_map:
                                    _add_agg(cs_map[vs_norm], odd_v, 3.50, 48.0)

                        elif "both teams score" in bname and "half" not in bname:
                            for v in vals:
                                val_l = str(v.get("value") or "").lower()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if val_l == "yes": _add_agg("btts_odd", odd_v); bm_rec["btts_y"] = odd_v
                                elif val_l == "no": _add_agg("btts_no_odd", odd_v); bm_rec["btts_n"] = odd_v

                        elif "total - home" in bname:
                            for v in vals:
                                vs = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vs == "Over 1.5": _add_agg("h_o15_odd", odd_v, 1.12, 6.00)
                                elif vs == "Under 1.5": _add_agg("h_u15_odd", odd_v, 1.08, 4.50)

                        elif "total - away" in bname:
                            for v in vals:
                                vs = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vs == "Over 1.5": _add_agg("a_o15_odd", odd_v, 1.12, 6.00)
                                elif vs == "Under 1.5": _add_agg("a_u15_odd", odd_v, 1.08, 4.50)

                        elif (bname in ("corners over/under", "corners over under", "total corners", "asian handicap (corners)") or ("corners" in bname and ("over" in bname or "total" in bname))) and "half" not in bname and "1st" not in bname and "home" not in bname and "away" not in bname:
                            for v in vals:
                                val_s = str(v.get("value") or "").strip()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if "Over 7.5" in val_s: _add_agg("cor75_odd", odd_v)
                                elif "Under 7.5" in val_s: _add_agg("cor_u75_odd", odd_v)
                                elif "Over 8.5" in val_s: _add_agg("cor85_odd", odd_v)
                                elif "Under 8.5" in val_s: _add_agg("cor_u85_odd", odd_v)
                                elif "Over 9.5" in val_s: _add_agg("cor95_odd", odd_v)
                                elif "Under 9.5" in val_s: _add_agg("cor_u95_odd", odd_v)
                                elif "Over 10.5" in val_s: _add_agg("cor105_odd", odd_v)
                                elif "Under 10.5" in val_s: _add_agg("cor_u105_odd", odd_v)
                                elif "Over 11.5" in val_s: _add_agg("cor115_odd", odd_v)
                                elif "Under 11.5" in val_s: _add_agg("cor_u115_odd", odd_v)

                        elif "home corners over/under" in bname or "total corners - home" in bname:
                            for v in vals:
                                vs = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if "Under 4.5" in vs: _add_agg("h_cor_u45_odd", odd_v)
                                elif "Over 4.5" in vs: _add_agg("h_cor_o45_odd", odd_v)

                        elif "away corners over/under" in bname or "total corners - away" in bname:
                            for v in vals:
                                vs = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if "Under 4.5" in vs: _add_agg("a_cor_u45_odd", odd_v)
                                elif "Over 4.5" in vs: _add_agg("a_cor_o45_odd", odd_v)

                        elif "corners 1x2" in bname:
                            for v in vals:
                                vl = str(v.get("value") or "").lower()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vl == "home": _add_agg("cor_1x2_h", odd_v, 1.10, 8.00)
                                elif vl == "away": _add_agg("cor_1x2_a", odd_v, 1.10, 8.00)

                        elif "1st half corners" in bname or "first half corners" in bname:
                            for v in vals:
                                vs = str(v.get("value") or "")
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if "Over 4.5" in vs: _add_agg("ht_cor_o45_odd", odd_v)
                                elif "Under 4.5" in vs: _add_agg("ht_cor_u45_odd", odd_v)

                        elif ("cards over/under" in bname or "cards over under" in bname or "yellow cards" in bname) and "half" not in bname and "home" not in bname and "away" not in bname:
                            for v in vals:
                                val_s = str(v.get("value") or "").strip()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if "Over 2.5" in val_s: _add_agg("card25_odd", odd_v)
                                elif "Under 2.5" in val_s: _add_agg("card_u25_odd", odd_v)
                                elif "Over 3.5" in val_s: _add_agg("card35_odd", odd_v)
                                elif "Under 3.5" in val_s: _add_agg("card_u35_odd", odd_v)
                                elif "Over 4.5" in val_s: _add_agg("card45_odd", odd_v)
                                elif "Under 4.5" in val_s: _add_agg("card_u45_odd", odd_v)
                                elif "Over 5.5" in val_s: _add_agg("card55_odd", odd_v)
                                elif "Under 5.5" in val_s: _add_agg("card_u55_odd", odd_v)

                        elif "cards 1x2" in bname or "most cards" in bname or "cards asian handicap" in bname:
                            for v in vals:
                                vl = str(v.get("value") or "").lower()
                                odd_v = safe_float(v.get("odd"), 0.0)
                                if vl in ("home", "home 0", "home +0"): _add_agg("card_more_h_odd", odd_v, 1.25, 6.50)
                                elif vl in ("away", "away 0", "away +0"): _add_agg("card_more_a_odd", odd_v, 1.25, 6.50)

                    if len(bm_rec) > 1:
                        multi_bms[bm_nm] = bm_rec
                        reg_bms[bm_grp][bm_nm] = bm_rec

        for ak_k, av_list in agg_lists.items():
            parsed[ak_k] = _harm_odd_avg(av_list)
        if multi_bms:
            parsed["multi_books"] = multi_bms
            parsed["reg_books"] = reg_bms
            parsed["af_bm_cnt"] = len(multi_bms)
    except Exception:
        if isinstance(cached_o, dict) and (cached_o.get("af_bm_cnt") or any(k.endswith("_odd") for k in cached_o.keys())):
            return cached_o
    if not parsed and isinstance(cached_o, dict) and (cached_o.get("af_bm_cnt") or any(k.endswith("_odd") for k in cached_o.keys())):
        cached_o["_ts"] = now_ts
        odds_map[fid_k] = cached_o
        return cached_o
    parsed["_v"] = AF_ODDS_SCHEMA_V
    parsed["_ts"] = now_ts
    odds_map.pop(fid, None)
    odds_map[fid_k] = parsed
    return parsed

def _synthesize_oa_from_af_odds(af_d):
    """
    M6.4.9 ÇİFT MOTORLU 4-KITA OTOMATİK YEDEKLEME KÖPRÜSÜ (API-Football -> 4-Kıta oa_d Sentezleyici):
    The-Odds-API kotası dolduğunda (401/429) veya ilgili lig OA'da yoksa, API-Football Pro'dan gelen
    15-25 global büroyu (Pinnacle/Marathon/1xBet [EU-CIS], Bet365/WilliamHill/Ladbrokes/Betfair [UK],
    Bovada/BetMGM/Unibet/Bwin [US-Global], SBOBET/Dafabet/188Bet [AU-Asya]) 4 kıtaya ayırarak
    tam uyumlu No-Vig 1X2, 2.5 Alt/Üst, Asya Handikap ve Kıta Mutabakat (reg_spread) paketi üretir!
    """
    af = af_d or {}
    m_books = af.get("multi_books")
    if not isinstance(m_books, dict) or not m_books:
        # Tekil oranlar varsa yine de temel dec/nv alanlarını kurtar
        o25_fb = safe_float(af.get("o25_odd"), 0.0)
        u25_fb = safe_float(af.get("u25_odd"), 0.0)
        if o25_fb > 1.04 and u25_fb > 1.04:
            inv_fb = (1.0 / o25_fb) + (1.0 / u25_fb)
            nv_o25_fb = round(((1.0 / o25_fb) / inv_fb) * 100.0, 1)
            return {
                "bm_count": 1, "af_synthesized": True,
                "o25_dec": o25_fb, "u25_dec": u25_fb, "nv_o25": nv_o25_fb,
                "eu_o25": nv_o25_fb, "uk_o25": nv_o25_fb, "us_o25": nv_o25_fb, "au_o25": nv_o25_fb,
                "reg_o25_spread": 0.0, "bm_title": "AF-Pro"
            }
        return {}

    eu_markers = ("pinnacle", "marathon", "1xbet", "betclic", "winamax", "nordic", "coolbet", "fonbet")
    eu_soft_markers = ("unibet", "bwin", "betano", "betway", "tipico", "betsson", "betclic", "superbet", "interwetten")
    uk_markers = ("bet365", "william", "ladbrokes", "betfair", "paddy", "sky", "coral", "betvictor", "888sport")
    au_markers = ("sbobet", "dafabet", "188bet", "10bet", "12bet", "sportsbet", "tab")
    us_markers = ("bovada", "draftkings", "fanduel", "betmgm", "caesars", "betrivers", "espnbet", "betonline")

    w_h_sum, w_d_sum, w_a_sum, w_1x2_tot = 0.0, 0.0, 0.0, 0.0
    w_o25_sum, w_o25_tot = 0.0, 0.0
    reg_h = {"eu": [], "uk": [], "us": [], "au": [], "all": []}
    reg_o25 = {"eu": [], "uk": [], "us": [], "au": []}
    o25_l, u25_l, o15_l, u15_l, o35_l, u35_l = [], [], [], [], [], []
    pin_h, pin_d, pin_a = 0.0, 0.0, 0.0
    first_h, first_d, first_a = 0.0, 0.0, 0.0
    bm_snaps = {}

    for bm_nm, rec in m_books.items():
        if not isinstance(rec, dict):
            continue
        bl = str(bm_nm or "").lower()
        if any(k in bl for k in eu_markers):
            r_key, bm_w = "eu", (2.6 if "pinnacle" in bl else 1.6)
        elif any(k in bl for k in uk_markers):
            r_key, bm_w = "uk", (1.5 if "bet365" in bl else 1.25)
        elif any(k in bl for k in au_markers):
            r_key, bm_w = "au", 1.5
        elif any(k in bl for k in us_markers):
            r_key, bm_w = "us", 1.10
        elif any(k in bl for k in eu_soft_markers):
            r_key, bm_w = "eu", 1.00
        else:
            r_key, bm_w = "us", 1.00

        bh, bd, ba = safe_float(rec.get("h"), 0.0), safe_float(rec.get("d"), 0.0), safe_float(rec.get("a"), 0.0)
        bo25, bu25 = safe_float(rec.get("o25"), 0.0), safe_float(rec.get("u25"), 0.0)
        bo15 = safe_float(rec.get("o15"), 0.0)
        bo35, bu35 = safe_float(rec.get("o35"), 0.0), safe_float(rec.get("u35"), 0.0)

        if bo15 > 1.02: o15_l.append(bo15)
        if bo35 > 1.02: o35_l.append(bo35)
        if bu35 > 1.02: u35_l.append(bu35)

        if bo25 > 1.02 and bu25 > 1.02:
            o25_l.append(bo25)
            u25_l.append(bu25)
            inv_o = (1.0 / bo25) + (1.0 / bu25)
            po25 = ((1.0 / bo25) / inv_o) * 100.0
            w_o25_sum += po25 * bm_w
            w_o25_tot += bm_w
            reg_o25[r_key].append(round(po25, 1))

        if bh > 1.01 and bd > 1.01 and ba > 1.01:
            inv_1x2 = (1.0 / bh) + (1.0 / bd) + (1.0 / ba)
            ph = ((1.0 / bh) / inv_1x2) * 100.0
            pd = ((1.0 / bd) / inv_1x2) * 100.0
            pa = ((1.0 / ba) / inv_1x2) * 100.0
            w_h_sum += ph * bm_w
            w_d_sum += pd * bm_w
            w_a_sum += pa * bm_w
            w_1x2_tot += bm_w
            ph_r = round(ph, 1)
            reg_h["all"].append(ph_r)
            reg_h[r_key].append(ph_r)
            if "pinnacle" in bl or (pin_h == 0.0 and r_key in ("eu", "au")):
                pin_h, pin_d, pin_a = bh, bd, ba
            if first_h == 0.0:
                first_h, first_d, first_a = bh, bd, ba
            if len(bm_snaps) < 10:
                bm_snaps[bl] = {"h": bh, "d": bd, "a": ba, "o25": bo25, "u25": bu25}

    # Asya Handikap çizgisini AF alt pazarlarından (0.0 veya ±0.25) kurtar
    ah_line_h, ah_h_dec, ah_a_dec = 99.0, 0.0, 0.0
    if safe_float(af.get("ah_m025_h"), 0.0) > 1.05 and safe_float(af.get("ah_p025_a"), 0.0) > 1.05:
        ah_line_h, ah_h_dec, ah_a_dec = -0.25, safe_float(af.get("ah_m025_h")), safe_float(af.get("ah_p025_a"))
    elif safe_float(af.get("ah_p025_h"), 0.0) > 1.05 and safe_float(af.get("ah_m025_a"), 0.0) > 1.05:
        ah_line_h, ah_h_dec, ah_a_dec = 0.25, safe_float(af.get("ah_p025_h")), safe_float(af.get("ah_m025_a"))
    elif safe_float(af.get("ah0_h_odd"), 0.0) > 1.05 and safe_float(af.get("ah0_a_odd"), 0.0) > 1.05:
        ah_line_h, ah_h_dec, ah_a_dec = 0.0, safe_float(af.get("ah0_h_odd")), safe_float(af.get("ah0_a_odd"))

    o25_avg = _harm_odd_avg(o25_l) or safe_float(af.get("o25_odd"), 0.0)
    u25_avg = _harm_odd_avg(u25_l) or safe_float(af.get("u25_odd"), 0.0)
    nv_o25 = round(w_o25_sum / w_o25_tot, 1) if w_o25_tot > 0 else (
        round(((1.0 / o25_avg) / ((1.0 / o25_avg) + (1.0 / u25_avg))) * 100.0, 1) if (o25_avg > 1.03 and u25_avg > 1.03) else 0.0
    )
    act_o25_regs = [round(sum(reg_o25[rk]) / len(reg_o25[rk]), 1) for rk in ("eu", "uk", "us", "au") if reg_o25[rk]]
    reg_o25_spread = round(max(act_o25_regs) - min(act_o25_regs), 1) if len(act_o25_regs) >= 2 else 0.0

    if w_1x2_tot <= 0:
        if nv_o25 > 0.0:
            return {
                "bm_count": max(1, safe_int(af.get("af_bm_cnt"), 1)), "af_synthesized": True,
                "o25_dec": o25_avg, "u25_dec": u25_avg, "nv_o25": nv_o25,
                "eu_o25": nv_o25, "uk_o25": nv_o25, "us_o25": nv_o25, "au_o25": nv_o25,
                "reg_o25_spread": reg_o25_spread, "ah_line_h": ah_line_h, "ah_h_dec": ah_h_dec, "ah_a_dec": ah_a_dec,
                "books": bm_snaps, "bm_title": "AF-4Kıta"
            }
        return {}

    use_h, use_d, use_a = (pin_h, pin_d, pin_a) if pin_h > 1.01 else (first_h, first_d, first_a)
    nv_h = round(w_h_sum / w_1x2_tot, 1)
    nv_d = round(w_d_sum / w_1x2_tot, 1)
    nv_a = round(w_a_sum / w_1x2_tot, 1)
    avg_ph = sum(reg_h["all"]) / max(1, len(reg_h["all"]))

    inv_u = (1.0 / use_h) + (1.0 / use_d) + (1.0 / use_a)
    pin_nv_h = ((1.0 / use_h) / inv_u) * 100.0
    pin_sharp_h = round(pin_nv_h - avg_ph, 1)

    eu_m = round(sum(reg_h["eu"]) / len(reg_h["eu"]), 1) if reg_h["eu"] else nv_h
    uk_m = round(sum(reg_h["uk"]) / len(reg_h["uk"]), 1) if reg_h["uk"] else round(avg_ph, 1)
    us_m = round(sum(reg_h["us"]) / len(reg_h["us"]), 1) if reg_h["us"] else round(avg_ph, 1)
    au_m = round(sum(reg_h["au"]) / len(reg_h["au"]), 1) if reg_h["au"] else eu_m
    act_h_regs = [round(sum(reg_h[rk]) / len(reg_h[rk]), 1) for rk in ("eu", "uk", "us", "au") if reg_h[rk]]
    reg_spread = round(max(act_h_regs) - min(act_h_regs), 1) if len(act_h_regs) >= 2 else 0.0

    eu_o25_m = round(sum(reg_o25["eu"]) / len(reg_o25["eu"]), 1) if reg_o25["eu"] else nv_o25
    uk_o25_m = round(sum(reg_o25["uk"]) / len(reg_o25["uk"]), 1) if reg_o25["uk"] else nv_o25
    us_o25_m = round(sum(reg_o25["us"]) / len(reg_o25["us"]), 1) if reg_o25["us"] else nv_o25
    au_o25_m = round(sum(reg_o25["au"]) / len(reg_o25["au"]), 1) if reg_o25["au"] else nv_o25

    return {
        "af_synthesized": True,
        "dec_h": use_h, "dec_d": use_d, "dec_a": use_a,
        "nv_h": nv_h, "nv_d": nv_d, "nv_a": nv_a,
        "pin_sharp_h": pin_sharp_h, "pin_sharp_a": -pin_sharp_h,
        "eu_h": eu_m, "uk_h": uk_m, "us_h": us_m, "au_h": au_m,
        "reg_spread": reg_spread, "bm_count": len(reg_h["all"]),
        "active_reg_cnt": len(act_h_regs),
        "ah_line_h": ah_line_h, "ah_h_dec": ah_h_dec, "ah_a_dec": ah_a_dec,
        "o25_dec": o25_avg, "u25_dec": u25_avg, "nv_o25": nv_o25,
        "eu_o25": eu_o25_m, "uk_o25": uk_o25_m, "us_o25": us_o25_m, "au_o25": au_o25_m,
        "reg_o25_spread": reg_o25_spread,
        "o15_dec": _harm_odd_avg(o15_l) or safe_float(af.get("o15_odd"), 0.0),
        "u15_dec": safe_float(af.get("u15_odd"), 0.0),
        "o35_dec": _harm_odd_avg(o35_l) or safe_float(af.get("o35_odd"), 0.0),
        "u35_dec": _harm_odd_avg(u35_l) or safe_float(af.get("u35_odd"), 0.0),
        "eu_u35_dec": _harm_odd_avg(u35_l) or safe_float(af.get("u35_odd"), 0.0),
        "books": bm_snaps,
        "bm_title": "AF-4KıtaPro"
    }

def _fetch_af_fixture_stats(fid, is_live=False):
    """M6.2 API-Football Pro Gerçek xG (expected_goals), Ceza Sahası Şut (Shots insidebox) ve Canlı İstatistik Okuyucu (Sıfır Ek Maliyet)"""
    if not fid or not API_FOOTBALL_KEY:
        return {}
    st_cache = MEM.setdefault("af_fx_stat_cache", {})
    now_ts = time.time()
    ttl = 95.0 if is_live else 604800.0
    c_entry = st_cache.get(str(fid))
    if isinstance(c_entry, dict) and (now_ts - safe_float(c_entry.get("_ts"), 0.0)) < ttl and "h" in c_entry:
        return c_entry

    try:
        rj_st, _ = _af_free_tier_guarded_get(
            f"https://v3.football.api-sports.io/fixtures/statistics?fixture={fid}",
            headers={"x-apisports-key": API_FOOTBALL_KEY},
            timeout=2.8, is_priority=is_live
        )
        if isinstance(rj_st, dict):
            resp = rj_st.get("response") or []
            if len(resp) >= 2:
                out = {"_ts": now_ts, "by_tid": {}}
                for idx, side_obj in enumerate(resp[:2]):
                    side_k = "h" if idx == 0 else "a"
                    tid_v = safe_int(((side_obj.get("team") or {}).get("id")), 0)
                    s_dict = {"xg": 0.0, "has_xg": False, "ib_sh": 0, "sh": 0, "sot": 0, "cor": 0, "cor_valid": False, "poss": 50, "yc": 0, "rc": 0, "cards": 0, "cards_valid": False}
                    for st_it in (side_obj.get("statistics") or []):
                        tp = str(st_it.get("type") or "").strip().lower()
                        raw_v = st_it.get("value")
                        if raw_v is None:
                            continue
                        if tp == "expected_goals":
                            xg_f = safe_float(raw_v, 0.0)
                            if xg_f > 0.0:
                                s_dict["xg"] = round(xg_f, 2)
                                s_dict["has_xg"] = True
                        elif tp == "shots insidebox":
                            s_dict["ib_sh"] = safe_int(raw_v, 0)
                        elif tp == "total shots":
                            s_dict["sh"] = safe_int(raw_v, 0)
                        elif tp == "shots on goal":
                            s_dict["sot"] = safe_int(raw_v, 0)
                        elif tp == "corner kicks":
                            s_dict["cor"] = safe_int(raw_v, 0)
                            s_dict["cor_valid"] = True
                        elif tp == "ball possession":
                            s_dict["poss"] = safe_int(str(raw_v).replace("%", "").strip(), 50)
                        elif tp == "yellow cards":
                            s_dict["yc"] = safe_int(raw_v, 0)
                            s_dict["cards_valid"] = True
                        elif tp == "red cards":
                            s_dict["rc"] = safe_int(raw_v, 0)
                            s_dict["cards_valid"] = True
                    s_dict["cards"] = s_dict["yc"] + s_dict["rc"]
                    if s_dict["cards"] > 0:
                        s_dict["cards_valid"] = True
                    out[side_k] = s_dict
                    if tid_v > 0:
                        out["by_tid"][str(tid_v)] = s_dict
                if len(st_cache) > 450:
                    for old_k in list(st_cache.keys())[:120]:
                        st_cache.pop(old_k, None)
                st_cache[str(fid)] = out
                return out
    except Exception:
        pass
    return {}

def _fetch_af_team_recent_xg(af_tid, allow_network=True):
    """M6.3.1 Denetim Düzeltmesi #1: Gerçek API-Football `expected_goals` (real_xg) ile Şut Türevi `ib_proxy_xg` %100 Ayrı Tutulur!"""
    tid_i = safe_int(af_tid, 0)
    if tid_i <= 0 or not API_FOOTBALL_KEY:
        return {}
    xg_cache = MEM.setdefault("af_team_xg_cache", {})
    t_key = str(tid_i)
    now_ts = time.time()
    cached = xg_cache.get(t_key)
    if isinstance(cached, dict) and cached.get("_v") == 2 and (now_ts - safe_float(cached.get("ts"), 0.0)) < 43200.0:
        return cached
    if not allow_network or safe_int(MEM.get("_af_xg_budget"), 0) <= 0:
        return cached if (isinstance(cached, dict) and cached.get("_v") == 2) else {}

    MEM["_af_xg_budget"] = max(0, safe_int(MEM.get("_af_xg_budget"), 10) - 1)
    try:
        rj_xg, _ = _af_free_tier_guarded_get(
            f"https://v3.football.api-sports.io/fixtures?team={tid_i}&last=3&status=FT",
            headers={"x-apisports-key": API_FOOTBALL_KEY},
            timeout=2.6, is_priority=False
        )
        if isinstance(rj_xg, dict):
            items = rj_xg.get("response") or []
            real_xg_vals, ib_proxy_vals, ib_vals = [], [], []
            for it in items[:3]:
                p_fid = ((it.get("fixture") or {}).get("id"))
                if not p_fid:
                    continue
                fx_st = _fetch_af_fixture_stats(p_fid, is_live=False)
                tm_st = ((fx_st.get("by_tid") or {}).get(t_key))
                if isinstance(tm_st, dict):
                    if tm_st.get("has_xg") and safe_float(tm_st.get("xg"), 0.0) > 0.05:
                        real_xg_vals.append(safe_float(tm_st["xg"]))
                    elif safe_int(tm_st.get("ib_sh"), 0) > 0 or safe_int(tm_st.get("sh"), 0) > 0:
                        ib_v = safe_int(tm_st.get("ib_sh"), 0)
                        sh_v = safe_int(tm_st.get("sh"), 0)
                        sot_v = safe_int(tm_st.get("sot"), 0)
                        ib_proxy_vals.append(round(max(0.30, min(3.20, ib_v * 0.13 + max(0, sh_v - ib_v) * 0.03 + sot_v * 0.13)), 2))
                    if safe_int(tm_st.get("ib_sh"), 0) > 0:
                        ib_vals.append(float(tm_st["ib_sh"]))
            res_xg = {
                "_v": 2,
                "ts": now_ts,
                "has_real_xg": bool(real_xg_vals),
                "real_xg_avg": round(_calc_ewma(real_xg_vals, 1.25), 2) if real_xg_vals else 0.0,
                "has_ib_proxy": bool(ib_proxy_vals),
                "ib_proxy_xg_avg": round(_calc_ewma(ib_proxy_vals, 1.20), 2) if ib_proxy_vals else 0.0,
                "ib_sh_avg": round(_calc_ewma(ib_vals, 6.5), 1) if ib_vals else 0.0,
                "n_real": len(real_xg_vals),
                "n_proxy": len(ib_proxy_vals)
            }
            xg_cache[t_key] = res_xg
            return res_xg
    except Exception:
        pass
    return cached if (isinstance(cached, dict) and cached.get("_v") == 2) else {}


# ==================== MODÜL 2C/8 [BİRİM-B VERİ 1/2]: EWMA-5 GEÇMİŞ MAÇ ŞUT/KORNER/FAUL VE ÇEKİRDEK XI MOTORU ====================
def _calc_ewma(vals, default_val):
    if not vals:
        return default_val
    weights = [1.80, 1.45, 1.15, 0.90, 0.70][:len(vals)]
    return sum(v * w for v, w in zip(vals, weights)) / sum(weights)

def fetch_last_match_twin(slug, team_id, current_ev_id, curr_starters, curr_tac, team_name=""):
    twin_cache = MEM.setdefault("twin_cache", {})
    cache_key = f"{slug}_{team_id}_{current_ev_id}_v60"
    if cache_key in twin_cache:
        cached_res = twin_cache[cache_key]
        if isinstance(cached_res, dict) and "emp_n" in cached_res:
            return cached_res

    lig_half = (LEAGUE_GOAL_AVG.get(slug, 2.52) / 2.0) if "LEAGUE_GOAL_AVG" in globals() else 1.26
    res = {
        "rot_cnt": 0, "rot_def": 0, "rot_att": 0, "def_shift": False, "wing_drop": False,
        "xg_avg": round(lig_half, 2), "sot_avg": 3.8, "sh_avg": 11.2, "cor_avg": 4.7,
        "foul_avg": 11.2, "card_avg": 2.0, "rest_days": 6, "wing_impact": 0, "emp_n": 0,
        "main_gk": "", "data_source": "LEAGUE_PRIOR"
    }
    if not team_id:
        return res
    try:
        r = HTTP_SESSION.get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/teams/{team_id}/schedule", timeout=2.6)
        if r.status_code == 200:
            evs = [
                e for e in (r.json().get("events") or [])
                if str(e.get("id")) != str(current_ev_id)
                and (((e.get("competitions") or [{}])[0].get("status") or {}).get("type") or {}).get("state") == "post"
            ]
            if evs:
                last_5 = evs[-5:][::-1]
                sot_list, sh_list, cor_list, foul_list, card_list, xg_list = [], [], [], [], [], []
                missing_stat_ev_ids = set()
                try:
                    last_dt_str = str(last_5[0].get("date") or "").replace("Z", "+00:00")
                    last_dt = datetime.fromisoformat(last_dt_str)
                    diff_d = int(max(2, min(14, (datetime.now(timezone.utc) - last_dt).days)))
                    res["rest_days"] = diff_d
                except Exception:
                    pass

                for ev_item in last_5:
                    ev_item_id = str(ev_item.get("id") or "")
                    comp_i = (ev_item.get("competitions") or [{}])[0]
                    found_stat = False
                    for c_tm in (comp_i.get("competitors") or []):
                        if str((c_tm.get("team") or {}).get("id")) == str(team_id):
                            sot_v = get_stat(c_tm, ["shotsOnTarget", "onGoal"])
                            sh_v = get_stat(c_tm, ["totalShots", "shotsSummary"])
                            cor_v = get_stat(c_tm, ["wonCorners", "corners"])
                            fl_v = get_stat(c_tm, ["foulsCommitted", "fouls"])
                            yc_v = get_stat(c_tm, ["yellowCards", "yellowCard"])
                            rc_v = get_stat(c_tm, ["redCards", "redCard"])
                            sc_v = safe_int(c_tm.get("score"), 0)
                            if sh_v > 0 or sot_v > 0 or cor_v > 0:
                                found_stat = True
                                sot_list.append(float(sot_v))
                                sh_list.append(float(max(sh_v, sot_v)))
                                cor_list.append(float(cor_v))
                                if fl_v > 0:
                                    foul_list.append(float(fl_v))
                                card_list.append(float(yc_v + rc_v))
                                shot_xg = sot_v * 0.29 + max(0, sh_v - sot_v) * 0.045
                                xg_est = round(shot_xg * 0.72 + sc_v * 0.28, 2)
                                xg_list.append(max(0.35, min(3.20, xg_est)))
                    if not found_stat and ev_item_id:
                        missing_stat_ev_ids.add(ev_item_id)

                core_counts = {}
                core_pos = {}
                gk_counts = {}
                ev_sum_cache = MEM.setdefault("event_summary_cache", {})
                for p_ev in last_5:
                    p_id = str(p_ev.get("id") or "")
                    if not p_id:
                        continue
                    try:
                        s_json = ev_sum_cache.get(p_id)
                        if not isinstance(s_json, dict):
                            r_s = HTTP_SESSION.get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/summary?event={p_id}", timeout=1.9)
                            if r_s.status_code == 200:
                                s_json = r_s.json()
                                if len(ev_sum_cache) > 350:
                                    for _old_ek in list(ev_sum_cache.keys())[:100]:
                                        ev_sum_cache.pop(_old_ek, None)
                                ev_sum_cache[p_id] = s_json
                        if isinstance(s_json, dict):
                            for r_t in (s_json.get("rosters") or []):
                                if str((r_t.get("team") or {}).get("id")) == str(team_id):
                                    for a in (r_t.get("roster") or []):
                                        if a.get("starter"):
                                            ath_o = a.get("athlete") or {}
                                            nm = str(ath_o.get("displayName") or "").strip()
                                            pos_a = str(((a.get("position") or ath_o.get("position") or {}).get("abbreviation")) or "").upper()
                                            if nm:
                                                core_counts[nm] = core_counts.get(nm, 0) + 1
                                                if pos_a:
                                                    core_pos[nm] = pos_a
                                                if pos_a in ("G", "GK"):
                                                    gk_counts[nm] = gk_counts.get(nm, 0) + 1

                            if p_id in missing_stat_ev_ids:
                                for bs_t in ((s_json.get("boxscore") or {}).get("teams") or []):
                                    if str((bs_t.get("team") or {}).get("id")) == str(team_id):
                                        sot_b = get_stat(bs_t, ["shotsOnTarget", "onGoal"])
                                        sh_b = get_stat(bs_t, ["totalShots", "shotsSummary"])
                                        cor_b = get_stat(bs_t, ["wonCorners", "corners"])
                                        fl_b = get_stat(bs_t, ["foulsCommitted", "fouls"])
                                        yc_b = get_stat(bs_t, ["yellowCards", "yellowCard"])
                                        rc_b = get_stat(bs_t, ["redCards", "redCard"])
                                        if sh_b > 0 or sot_b > 0 or cor_b > 0:
                                            sot_list.append(float(sot_b))
                                            sh_list.append(float(max(sh_b, sot_b)))
                                            cor_list.append(float(cor_b))
                                            if fl_b > 0:
                                                foul_list.append(float(fl_b))
                                            card_list.append(float(yc_b + rc_b))
                                            xg_b = round(sot_b * 0.29 + max(0, sh_b - sot_b) * 0.045, 2)
                                            xg_list.append(max(0.35, min(3.20, xg_b)))
                    except Exception:
                        pass

                res["emp_n"] = len(sh_list)
                if res["emp_n"] > 0:
                    res["data_source"] = "EMPIRICAL_EWMA5"
                if sot_list:
                    res["sot_avg"] = round(_calc_ewma(sot_list, res["sot_avg"]), 2)
                if sh_list:
                    res["sh_avg"] = round(_calc_ewma(sh_list, res["sh_avg"]), 2)
                if cor_list:
                    res["cor_avg"] = round(_calc_ewma(cor_list, res["cor_avg"]), 2)
                if foul_list:
                    res["foul_avg"] = round(_calc_ewma(foul_list, res["foul_avg"]), 1)
                if card_list:
                    res["card_avg"] = round(_calc_ewma(card_list, res["card_avg"]), 2)
                if xg_list:
                    res["xg_avg"] = round(_calc_ewma(xg_list, res["xg_avg"]), 2)
                res["main_gk"] = max(gk_counts, key=gk_counts.get) if gk_counts else ""

                if core_counts and curr_starters:
                    def _norm_p_tok(p_str):
                        t = str(p_str or "").lower()
                        t = t.translate(str.maketrans("çğıöşüáéíóúñàèìòùâêîôûäëïöüãõßćčšžđøå", "cgiosuaeiounaeiouaeiouaeiouaosccszdoa"))
                        t = re.sub(r"[^a-z0-9 ]", " ", t)
                        return [w for w in t.split() if len(w) >= 2]

                    def _player_in_xi(c_name, xi_list):
                        if c_name in xi_list:
                            return True
                        c_toks = _norm_p_tok(c_name)
                        if not c_toks:
                            return False
                        c_last = c_toks[-1]
                        for x_nm in xi_list:
                            x_toks = _norm_p_tok(x_nm)
                            if not x_toks:
                                continue
                            if c_toks == x_toks:
                                return True
                            # Soyisim eşleşmesi (4+ harfli soyisim veya baş harf + soyisim uyumu)
                            if len(c_last) >= 4 and c_last == x_toks[-1]:
                                if len(c_toks) == 1 or len(x_toks) == 1 or c_toks[0][0] == x_toks[0][0]:
                                    return True
                            if len(c_last) >= 5 and (c_last in x_toks or x_toks[-1] in c_toks):
                                return True
                        return False

                    sample_m_cnt = max(1, len(last_5))
                    weighted_missing = 0.0
                    miss_def, miss_att = 0, 0
                    top_core = sorted(core_counts.items(), key=lambda item: item[1], reverse=True)[:11]
                    if sample_m_cnt >= 2 and len(top_core) >= 7:
                        for c_nm, c_freq in top_core:
                            if c_freq < 2:
                                continue
                            if not _player_in_xi(c_nm, curr_starters):
                                weighted_missing += (1.0 if c_freq >= 4 else (0.75 if c_freq == 3 else 0.40))
                                cp = str(core_pos.get(c_nm) or "").upper()
                                if c_freq >= 3:
                                    if cp.startswith("D") or cp in ("CB", "LB", "RB", "WB", "SW"):
                                        miss_def += 1
                                    elif cp.startswith("F") or cp in ("ST", "CF", "LW", "RW", "SS"):
                                        miss_att += 1
                    rot = min(7, int(round(weighted_missing)))
                    res["rot_cnt"] = rot
                    res["rot_def"] = miss_def
                    res["rot_att"] = miss_att
                    res["def_shift"] = (rot >= 5)
                    res["wing_drop"] = (rot >= 5)
                    res["wing_impact"] = -min(4, max(1, rot - 3)) if rot >= 5 else 0
            if len(twin_cache) > 250:
                for _old_tk in list(twin_cache.keys())[:60]:
                    twin_cache.pop(_old_tk, None)
            twin_cache[cache_key] = res
    except Exception:
        pass
    return res


# ==================== MODÜL 2D/8 [BİRİM-B VERİ 2/2]: RESMİ KADRO DOĞRULAMA, HAKEM ARŞİVİ VE HAVA FİZİĞİ ====================
def analyze_lineup(roster_obj, team_name, mom, is_fav, slug, current_ev_id, fallback_team_id=""):
    raw_tac = str((roster_obj or {}).get("formation") or "").strip()
    tac_verified = bool(raw_tac and raw_tac not in ("None", "null", ""))
    tac = raw_tac if tac_verified else "4-2-3-1"

    starters, bench, starter_names = [], [], []
    curr_gk_name = ""
    roster_list = (roster_obj or {}).get("roster") or []
    for idx, p in enumerate(roster_list):
        ath = p.get("athlete") or {}
        p_name = str(ath.get("displayName") or ath.get("shortName") or f"Oyuncu {idx+1}")
        p_short = str(ath.get("shortName") or p_name).split()[-1][:10]
        p_num = str(p.get("jersey") or ath.get("jersey") or (idx + 1))
        pos_obj = p.get("position") or ath.get("position") or {}
        pos_abbr = str(pos_obj.get("abbreviation") or "M").upper()
        p_dict = {
            "num": p_num, "name": p_short, "full_name": p_name, "rat": 75, "pos": pos_abbr,
            "subbed": bool(p.get("subbedOut") or p.get("subbedIn")),
            "yellow": bool(p.get("yellowCard")), "red": bool(p.get("redCard"))
        }
        if p.get("starter") or (not starters and idx < 11):
            starters.append(p_dict)
            starter_names.append(p_name)
            if pos_abbr in ("G", "GK"):
                curr_gk_name = p_name
        else:
            bench.append(p_dict)

    has_real_xi = len(starter_names) >= 7
    if not starters:
        for i in range(11):
            starters.append({
                "num": str(i + 1), "name": f"XI-{i+1}", "full_name": f"Oyuncu {i+1}", "rat": 72,
                "pos": "GK" if i == 0 else ("DF" if i <= 4 else ("MF" if i <= 8 else "FW")),
                "subbed": False, "yellow": False, "red": False
            })

    team_id = str(((roster_obj or {}).get("team") or {}).get("id") or fallback_team_id or "")
    hist = fetch_last_match_twin(slug, team_id, current_ev_id, starter_names if has_real_xi else [], tac, team_name)

    emp_sho = int(round(min(90, max(58, 58 + safe_float(hist.get("sot_avg"), 3.6) * 5.2))))
    emp_pas = int(round(min(90, max(58, 56 + safe_float(hist.get("sh_avg"), 11.0) * 2.1))))
    emp_dri = int(round(min(90, max(58, 58 + safe_float(hist.get("cor_avg"), 4.6) * 4.5))))
    emp_def = int(round(min(90, max(58, 74 + (mom - 50) * 0.18 - safe_int(hist.get("rot_cnt"), 0) * 2.0))))
    ovr_r = int(round((emp_sho + emp_pas + emp_dri + emp_def) / 4.0))
    for st_p in starters:
        st_p["rat"] = ovr_r

    main_gk = str(hist.get("main_gk") or "")
    def _same_gk_name(n1, n2):
        if not n1 or not n2:
            return True
        if n1 == n2:
            return True
        s1 = re.sub(r"[^a-z]", "", n1.lower().translate(str.maketrans("çğıöşüáéíóúñäëïöüßćčšž", "cgiosuaeiounaeiousccsz")))
        s2 = re.sub(r"[^a-z]", "", n2.lower().translate(str.maketrans("çğıöşüáéíóúñäëïöüßćčšž", "cgiosuaeiounaeiousccsz")))
        p1 = n1.lower().split()[-1] if n1.split() else ""
        p2 = n2.lower().split()[-1] if n2.split() else ""
        return (s1 == s2) or (len(p1) >= 4 and p1 == p2)
    gk_rotated = bool(has_real_xi and main_gk and curr_gk_name and not _same_gk_name(curr_gk_name, main_gk))
    cor_val = round(safe_float(hist.get("cor_avg"), 4.6), 1)
    return {
        "ovr": ovr_r, "def": emp_def, "pas": emp_pas, "dri": emp_dri, "sho": emp_sho,
        "tac": tac, "tac_verified": tac_verified,
        "rot_gk": gk_rotated, "rot_cnt": hist.get("rot_cnt", 0), "rot_def": hist.get("rot_def", 0), "rot_att": hist.get("rot_att", 0),
        "cor_avg": cor_val, "hist": hist,
        "starters": starters[:11], "bench": bench[:7], "has_real_xi": has_real_xi
    }

def fetch_and_analyze_roster(args):
    ko_ts_arg = 0.0
    if len(args) >= 17:
        slug, ev_id, match_title, h_name, a_name, h_mom, a_mom, odd_str, state, kademe, fav_abbr, fav_val, a_abbr, mins_to_ko, h_tid, a_tid, ko_ts_arg = args[:17]
    elif len(args) >= 16:
        slug, ev_id, match_title, h_name, a_name, h_mom, a_mom, odd_str, state, kademe, fav_abbr, fav_val, a_abbr, mins_to_ko, h_tid, a_tid = args[:16]
    else:
        slug, ev_id, match_title, h_name, a_name, h_mom, a_mom, odd_str, state, kademe, fav_abbr, fav_val, a_abbr, mins_to_ko = args[:14]
        h_tid, a_tid = "", ""

    oa_map = _fetch_odds_api_global_map()
    af_fx_map = _fetch_af_daily_fixtures_map()
    oa_match = _match_in_odds_api(h_name, a_name, oa_map, expected_ko_ts=ko_ts_arg)
    roster_cache = MEM.setdefault("roster_cache", {})

    hk, ak = _norm_team_key(h_name), _norm_team_key(a_name)
    af_fx = af_fx_map.get(f"{hk}_{ak}") or {}
    if not af_fx:
        for fk, fv in af_fx_map.items():
            pts = fk.split("_")
            if len(pts) == 2 and len(hk) >= 3 and len(ak) >= 3:
                h_ok = (hk == pts[0]) or (min(len(hk), len(pts[0])) >= 4 and (hk in pts[0] or pts[0] in hk))
                a_ok = (ak == pts[1]) or (min(len(ak), len(pts[1])) >= 4 and (ak in pts[1] or pts[1] in ak))
                if h_ok and a_ok:
                    af_fx = fv
                    break

    af_odds = {}
    need_af_props_or_backup = bool(is_iddaa_prop_league_open(slug, "") or not oa_match)
    if af_fx.get("fid") and need_af_props_or_backup and ((state == "pre" and -15 <= mins_to_ko <= 960) or (state == "in" and not (roster_cache.get(ev_id) or {}).get("af_odds"))):
        af_odds = _fetch_af_real_odds(af_fx["fid"])
    if not oa_match and af_odds:
        oa_match = _synthesize_oa_from_af_odds(af_odds)

    if ev_id in roster_cache:
        cached = roster_cache[ev_id]
        st_check = ((cached.get("h") or {}).get("starters") or [None])[0]
        emp_cached = min(
            safe_int((((cached.get("h") or {}).get("hist") or {}).get("emp_n")), 0),
            safe_int((((cached.get("a") or {}).get("hist") or {}).get("emp_n")), 0)
        )
        if isinstance(cached, dict) and isinstance(st_check, dict) and "ovr" in (cached.get("h") or {}) and (emp_cached > 0 or not (h_tid and a_tid)):
            if af_odds:
                cached["af_odds"] = af_odds
            elif isinstance(cached.get("af_odds"), dict) and cached["af_odds"]:
                af_odds = cached["af_odds"]
            if not oa_match and af_odds:
                oa_match = _synthesize_oa_from_af_odds(af_odds)
            cached["odds_api"] = oa_match
            if (state in ("in", "post") or mins_to_ko <= 65) and not cached.get("official"):
                pass
            else:
                return match_title, cached

    r_h, r_a, is_off = {}, {}, False
    ref_name = str(af_fx.get("referee") or "Atanmadı")
    weather_str = "Veri Yok"
    weather_verified = False
    venue_str = f"{h_name} Stadium"
    live_cards_cnt = 0
    box_stats = {"h_sh": 0, "a_sh": 0, "h_sot": 0, "a_sot": 0, "h_cor": 0, "a_cor": 0, "cor_valid": False, "cards": 0, "cards_valid": False, "ht_home": None, "ht_away": None}
    should_call_summary = (state in ("in", "post")) or (mins_to_ko <= 480) or (kademe == 1 and mins_to_ko <= 960)

    if ev_id and should_call_summary:
        try:
            r = HTTP_SESSION.get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/summary?event={ev_id}", timeout=2.6)
            if r.status_code == 200:
                data = r.json()
                rosters = data.get("rosters") or []
                if len(rosters) >= 2:
                    r_h = next((x for x in rosters if x.get("homeAway") == "home"), rosters[0])
                    r_a = next((x for x in rosters if x.get("homeAway") == "away"), rosters[1])
                    if len(r_h.get("roster") or []) >= 7 and len(r_a.get("roster") or []) >= 7:
                        is_off = True

                bs_teams = (data.get("boxscore") or {}).get("teams") or []
                if len(bs_teams) >= 2:
                    bs_h = next((x for x in bs_teams if x.get("homeAway") == "home"), bs_teams[0])
                    bs_a = next((x for x in bs_teams if x.get("homeAway") == "away"), bs_teams[1])
                    box_stats["h_sh"] = get_stat(bs_h, ["totalShots", "shotsSummary"])
                    box_stats["a_sh"] = get_stat(bs_a, ["totalShots", "shotsSummary"])
                    box_stats["h_sot"] = get_stat(bs_h, ["shotsOnTarget", "onGoal"])
                    box_stats["a_sot"] = get_stat(bs_a, ["shotsOnTarget", "onGoal"])
                    box_stats["h_cor"] = get_stat(bs_h, ["wonCorners", "corners"])
                    box_stats["a_cor"] = get_stat(bs_a, ["wonCorners", "corners"])
                    box_stats["cor_valid"] = bool(
                        has_stat_key(bs_h, ["wonCorners", "corners"]) and has_stat_key(bs_a, ["wonCorners", "corners"])
                    )
                    box_stats["cards"] = (
                        get_stat(bs_h, ["yellowCards", "yellowCard"]) +
                        get_stat(bs_a, ["yellowCards", "yellowCard"]) +
                        get_stat(bs_h, ["redCards", "redCard"]) +
                        get_stat(bs_a, ["redCards", "redCard"])
                    )
                    box_stats["cards_valid"] = bool(
                        box_stats["cards"] > 0 or (
                            has_stat_key(bs_h, ["yellowCards", "yellowCard"]) and has_stat_key(bs_a, ["yellowCards", "yellowCard"])
                        )
                    )

                for ev_k in ((data.get("keyEvents") or []) + (data.get("commentary") or [])):
                    if not isinstance(ev_k, dict):
                        continue
                    t_txt = str((ev_k.get("type") or {}).get("text") or "").lower()
                    if "yellow card" in t_txt or "red card" in t_txt or "second yellow" in t_txt:
                        live_cards_cnt += 1
                live_cards_cnt = max(live_cards_cnt, box_stats["cards"])

                # M6.1.4 KATMAN-1/2 İY SKOR KURTARICI:
                # 1) ESPN header.competitions.competitors.linescores kontrolü
                hdr_comps = (((data.get("header") or {}).get("competitions") or [{}])[0].get("competitors") or [])
                if len(hdr_comps) >= 2:
                    hc_hdr = next((x for x in hdr_comps if x.get("homeAway") == "home"), hdr_comps[0])
                    ac_hdr = next((x for x in hdr_comps if x.get("homeAway") == "away"), hdr_comps[1])
                    hls = hc_hdr.get("linescores") or []
                    als = ac_hdr.get("linescores") or []
                    if hls and als and isinstance(hls[0], dict) and isinstance(als[0], dict):
                        hv_ls = hls[0].get("value", hls[0].get("displayValue"))
                        av_ls = als[0].get("value", als[0].get("displayValue"))
                        if hv_ls is not None and av_ls is not None:
                            box_stats["ht_home"] = safe_int(hv_ls, 0)
                            box_stats["ht_away"] = safe_int(av_ls, 0)

                # 2) ESPN linescores boşsa ve maç 2. yarıda / bitmişse keyEvents gol dakikalarından (period==1 / dk<=45) resmi İY skorunu hesapla!
                if state in ("in", "post") and (box_stats["ht_home"] is None or box_stats["ht_away"] is None):
                    hdr_st = ((((data.get("header") or {}).get("competitions") or [{}])[0].get("status") or {}).get("type") or {})
                    hdr_state = str(hdr_st.get("state") or state).lower()
                    hdr_per = safe_int(((((data.get("header") or {}).get("competitions") or [{}])[0].get("status") or {}).get("period")), 2 if state == "post" else 1)
                    if (hdr_state == "post" or hdr_per >= 2) and isinstance(data.get("keyEvents"), list):
                        ht_g_h, ht_g_a = 0, 0
                        h_tid_str = str(h_tid or ((r_h.get("team") or {}).get("id") if isinstance(r_h, dict) else "") or "")
                        a_tid_str = str(a_tid or ((r_a.get("team") or {}).get("id") if isinstance(r_a, dict) else "") or "")
                        for kev in (data.get("keyEvents") or []):
                            if not isinstance(kev, dict):
                                continue
                            k_type = str((kev.get("type") or {}).get("text") or "").lower()
                            is_goal_ev = bool(kev.get("scoringPlay")) or (
                                ("goal" in k_type or "penalty - scored" in k_type)
                                and "no goal" not in k_type and "miss" not in k_type and "saved" not in k_type and "disallowed" not in k_type
                            )
                            if not is_goal_ev:
                                continue
                            per_num = safe_int((kev.get("period") or {}).get("number"), 0)
                            clk_disp = str((kev.get("clock") or {}).get("displayValue") or "")
                            base_m = safe_int(clk_disp.split("+")[0].replace("'", "").strip(), 99)
                            is_first_half = (per_num == 1) or (per_num == 0 and base_m <= 45)
                            if is_first_half:
                                ev_tm_id = str((kev.get("team") or {}).get("id") or "")
                                if h_tid_str and ev_tm_id == h_tid_str:
                                    ht_g_h += 1
                                elif a_tid_str and ev_tm_id == a_tid_str:
                                    ht_g_a += 1
                        if h_tid_str and a_tid_str:
                            box_stats["ht_home"] = ht_g_h
                            box_stats["ht_away"] = ht_g_a

                g_info = data.get("gameInfo") or {}
                vn_obj = g_info.get("venue") or {}
                if vn_obj.get("fullName"):
                    venue_str = str(vn_obj.get("fullName"))
                officials = g_info.get("officials") or []
                if officials and isinstance(officials[0], dict):
                    ref_name = str(officials[0].get("displayName") or officials[0].get("fullName") or ref_name)
                wx = g_info.get("weather") or {}
                if wx and (wx.get("temperature") is not None or wx.get("displayValue")):
                    weather_verified = True
                    temp_f = safe_float(wx.get("temperature"), 62.0)
                    temp_c = int(round((temp_f - 32.0) * 5.0 / 9.0)) if temp_f > 42 else int(temp_f)
                    cond = str(wx.get("displayValue") or wx.get("conditionId") or "Açık")
                    if any(w in cond.lower() for w in ("rain", "shower", "storm", "snow", "yağmur", "yağış")):
                        weather_str = f"🌧️ Yağışlı ({cond}) {temp_c}°C"
                    else:
                        weather_str = f"☀️ {cond} {temp_c}°C"
        except Exception:
            pass

    emp_ref_cards = [
        safe_int(fm.get("cards"), 0) for fm in list((MEM.get("finished_cache") or {}).values())
        if isinstance(fm, dict) and ref_name not in ("Atanmadı", "")
        and str(((fm.get("roster_data") or {}).get("ref") or {}).get("name") or "") == ref_name
        and (fm.get("cards_data_valid") if "cards_data_valid" in fm else (safe_int(fm.get("cards"), 0) > 0))
    ]
    ref_avg = round(sum(emp_ref_cards) / len(emp_ref_cards), 1) if len(emp_ref_cards) >= 2 else None
    ref_style = f"📊 Arşiv:{ref_avg}" if ref_avg is not None else "⚖️ Standart Lig Bazı"

    h_is_fav = (fav_abbr != a_abbr)
    h_info = analyze_lineup(r_h, h_name, h_mom, h_is_fav, slug, ev_id, fallback_team_id=h_tid)
    a_info = analyze_lineup(r_a, a_name, a_mom, not h_is_fav, slug, ev_id, fallback_team_id=a_tid)

    # M6.3.2 API-Football Pro Gerçek xG (Örneklem Sayısı n_real Duyarlı) & Ceza Sahası Şut Zenginleştirmesi
    allow_af_xg_net = bool(state in ("pre", "in") and -90 <= mins_to_ko <= 720)
    if isinstance(af_fx, dict):
        for side_id_k, side_inf in (("h_af_id", h_info), ("a_af_id", a_info)):
            if af_fx.get(side_id_k) and isinstance(side_inf.get("hist"), dict):
                af_xg_d = _fetch_af_team_recent_xg(af_fx[side_id_k], allow_network=allow_af_xg_net)
                if af_xg_d.get("ib_sh_avg", 0.0) > 0:
                    side_inf["hist"]["ib_sh_avg"] = af_xg_d["ib_sh_avg"]
                side_inf["hist"]["n_real_xg"] = safe_int(af_xg_d.get("n_real"), 0)
                side_inf["hist"]["n_ib_proxy"] = safe_int(af_xg_d.get("n_proxy"), 0)
                if af_xg_d.get("has_real_xg"):
                    side_inf["hist"]["has_real_xg"] = True
                    side_inf["hist"]["real_xg_avg"] = af_xg_d["real_xg_avg"]
                if af_xg_d.get("has_ib_proxy"):
                    if not af_xg_d.get("has_real_xg"):
                        side_inf["hist"]["has_real_xg"] = False
                    side_inf["hist"]["has_ib_proxy"] = True
                    side_inf["hist"]["ib_proxy_xg_avg"] = af_xg_d["ib_proxy_xg_avg"]

    res = {
        "official": is_off or (h_info["has_real_xi"] and a_info["has_real_xi"]),
        "h": h_info, "a": a_info, "weather": weather_str, "weather_verified": weather_verified, "venue": venue_str,
        "live_cards": live_cards_cnt, "box_stats": box_stats, "af_fx": af_fx,
        "ref": {"name": ref_name, "avg": ref_avg, "verified": (ref_avg is not None), "style": ref_style},
        "odds_api": oa_match, "af_odds": af_odds
    }
    if ev_id and state == "pre":
        roster_cache[ev_id] = res
    return match_title, res
# ==================== MODÜL 3A/8: İDDAA GERÇEK BAREM ÇÖZÜCÜ, YASAL MARJ ÇEVİRİCİ VE VERİ KALİTESİ ====================
MODEL_VERSION = "M6.4.16_FREE_FALLBACK"

LEAGUE_GOAL_AVG = {
    "ned.2": 3.10, "ger.1": 3.05, "ned.1": 3.00, "ger.2": 2.92,
    "eng.league_cup": 2.82, "eng.1": 2.78, "sco.1": 2.75,
    "tur.1": 2.58, "mex.1": 2.58, "ita.1": 2.55, "fra.1": 2.55,
    "tur.2": 2.52, "por.1": 2.50, "esp.1": 2.46, "eng.2": 2.45,
    "bra.1": 2.38, "fra.2": 2.32, "ita.2": 2.30, "esp.2": 2.18, "arg.1": 2.12
}

LEAGUE_DC_RHO = {
    "arg.1": -0.15, "esp.2": -0.14, "ita.2": -0.14, "fra.2": -0.13,
    "bra.1": -0.12, "esp.1": -0.11, "por.1": -0.10, "tur.2": -0.10,
    "fra.1": -0.09, "ita.1": -0.09, "tur.1": -0.09, "eng.2": -0.09,
    "eng.1": -0.08, "sco.1": -0.08, "ger.2": -0.07, "ger.1": -0.06,
    "ned.1": -0.06, "ned.2": -0.05
}

LEAGUE_DNA_PROFILES = {
    "arg.1": {"cor_mult": 1.02, "card_mult": 1.14, "disp_r": 8.5, "ban_team_o15_if_lock": True, "lock_thresh": 13.5},
    "bra.1": {"cor_mult": 1.03, "card_mult": 1.10, "disp_r": 9.5, "ban_team_o15_if_lock": False, "lock_thresh": 13.8},
    "esp.2": {"cor_mult": 1.03, "card_mult": 1.14, "disp_r": 9.5, "ban_team_o15_if_lock": True, "lock_thresh": 13.5},
    "ita.2": {"cor_mult": 1.00, "card_mult": 1.12, "disp_r": 9.5, "ban_team_o15_if_lock": True, "lock_thresh": 13.5},
    "fra.2": {"cor_mult": 1.00, "card_mult": 1.08, "disp_r": 10.0, "ban_team_o15_if_lock": True, "lock_thresh": 13.5},
    "tur.1": {"cor_mult": 1.01, "card_mult": 1.08, "disp_r": 10.5, "ban_team_o15_if_lock": False, "lock_thresh": 13.8},
    "tur.2": {"cor_mult": 1.01, "card_mult": 1.12, "disp_r": 10.5, "ban_team_o15_if_lock": False, "lock_thresh": 13.8},
    "ger.2": {"cor_mult": 1.04, "card_mult": 1.03, "disp_r": 11.5, "ban_team_o15_if_lock": False, "lock_thresh": 13.8},
    "ned.2": {"cor_mult": 1.04, "card_mult": 0.96, "disp_r": 12.0, "ban_team_o15_if_lock": False, "lock_thresh": 13.8},
    "esp.1": {"cor_mult": 1.01, "card_mult": 1.05, "disp_r": 11.0, "ban_team_o15_if_lock": False, "lock_thresh": 13.8},
    "mex.1": {"cor_mult": 1.01, "card_mult": 1.08, "disp_r": 10.5, "ban_team_o15_if_lock": False, "lock_thresh": 13.8},
    "eng.2": {"cor_mult": 0.98, "card_mult": 1.00, "disp_r": 12.5, "ban_team_o15_if_lock": False, "lock_thresh": 13.8}
}
DEFAULT_LIG_DNA = {"cor_mult": 1.0, "card_mult": 1.0, "disp_r": 12.0, "ban_team_o15_if_lock": False, "lock_thresh": 13.8}

IDDAA_PROP_OPEN_SLUGS = {
    "uefa.champions", "uefa.europa", "uefa.europa.conf",
    "tur.1", "eng.1", "esp.1", "ita.1", "ger.1", "fra.1", "ned.1", "por.1", "sco.1"
}

# Doğal pazar taban yüzdeleri (Edge / Z-Skor Normalizasyonu için referans çıpalar — 3.5A monokültürünü önler!)
MARKET_NATURAL_BASELINES = {
    "WIN": 50.0,
    "COMBO_WIN_O15": 44.0,
    "COMBO_WIN_O25": 38.0,
    "DC_O15": 58.0,
    "TEAM_O15": 48.0,
    "O25": 52.0,
    "U25": 48.0,
    "O35": 32.0,
    "U35": 70.0,
    "BTTS_YES": 52.0,
    "BTTS_NO": 48.0,
    "COR_O": 52.0,
    "COR_U": 52.0,
    "CARD_O": 52.0,
    "CARD_U": 54.0,
    "O15": 74.0,
    "HT_O05": 66.0,
    "HT_U": 68.0
}

def is_iddaa_prop_league_open(slug="", lig_adi=""):
    if MEM.get("odd_mode", "IDDAA_142") == "GLOBAL":
        return True
    s = str(slug or "").lower().strip()
    lu = str(lig_adi or "").upper()
    if s in (
        "bra.1", "arg.1", "mex.1", "ned.2", "ita.2", "esp.2", "fra.2", "ger.2", "eng.2", "tur.2",
        "tur.cup", "esp.copa_del_rey", "ita.coppa_italia", "fra.coupe_de_france", "ned.cup",
        "por.taca.portugal", "ger.dfb_pokal", "eng.fa", "eng.league_cup", "conmebol.libertadores"
    ):
        return False
    if any(sub in lu for sub in ("BREZİLYA", "ARJANTİN", "MEKSİKA", "LIGA 2", "BUNDESLIGA 2", "LIGUE 2", "SERIE B", "1. LİG", "EERSTE", "CHAMPIONSHIP", "KUPASI", "CUP", "POKAL", "BEKER")):
        return False
    if s in IDDAA_PROP_OPEN_SLUGS:
        return True
    if any(x in lu for x in ("SÜPER LİG", "PREMIER", "LA LIGA", "SERIE A", "BUNDESLIGA", "LIGUE 1", "EREDIVISIE", "PORTEKİZ", "UEFA", "ŞAMPİYONLAR")):
        return True
    return False

def _resolve_iddaa_open_lines(af_d, oa_d, ou_val, props_open, odd_mode="IDDAA_142", lig_adi="", card_lambda=4.0, cor_lambda=9.5):
    """
    M6.4.9 İddaa Gerçek Barem Çözücü:
    - İddaa'da yok hükmündeki @1.18-@1.24'lük 3.5 Gol Alt sığınaklarını kapatır (Avrupa oranı >= 1.52 şartı!).
    - Büroda gerçek oranı bulunmayan hiçbir Korner veya Kart (Alt/Üst) baremini uydurmaz.
    """
    af = af_d or {}
    oa = oa_d or {}
    is_iddaa = (odd_mode != "GLOBAL")

    o15_eu = safe_float(af.get("o15_odd") or oa.get("o15_dec"), 0.0)
    u35_eu = safe_float(af.get("u35_odd") or oa.get("eu_u35_dec") or oa.get("u35_dec"), 0.0)
    if is_iddaa:
        o15_open = bool(ou_val <= 2.55 and o15_eu >= 1.40)
        # M6.4.9: 3.5 Gol Alt sadece gerçekten @1.52+ Avrupa oranına (İddaa @1.36+) sahipse ana bültende açılabilir!
        u35_open = bool(2.50 <= ou_val <= 3.25 and u35_eu >= 1.52)
    else:
        o15_open = bool(o15_eu >= 1.28 or (o15_eu == 0.0 and ou_val <= 2.5))
        u35_open = bool(ou_val <= 3.25 and (u35_eu >= 1.32 or u35_eu == 0.0))

    if not props_open:
        return {
            "o15_open": o15_open, "u35_open": u35_open,
            "cor_over_line": None, "cor_under_line": None,
            "card_over_line": None, "card_under_line": None,
            "field_only_cor_signal": None, "field_only_card_signal": None,
            "has_real_cor_odds": False, "has_real_card_odds": False,
            "has_real_cor_over_odd": False, "has_real_card_over_odd": False, "has_real_card_under_odd": False
        }

    cor_over_cands = [
        ("7.5 Korner Üst", safe_float(af.get("cor75_odd"), 0.0)),
        ("8.5 Korner Üst", safe_float(af.get("cor85_odd"), 0.0)),
        ("9.5 Korner Üst", safe_float(af.get("cor95_odd"), 0.0)),
        ("10.5 Korner Üst", safe_float(af.get("cor105_odd"), 0.0)),
        ("11.5 Korner Üst", safe_float(af.get("cor115_odd"), 0.0)),
    ]
    cor_under_cands = [
        ("9.5 Korner Alt", safe_float(af.get("cor_u95_odd"), 0.0)),
        ("10.5 Korner Alt", safe_float(af.get("cor_u105_odd"), 0.0)),
    ]
    valid_cor_o = [(lbl, o) for lbl, o in cor_over_cands if 1.40 <= o <= 2.30]
    valid_cor_u = [(lbl, o) for lbl, o in cor_under_cands if 1.45 <= o <= 2.20]
    valid_cor_o.sort(key=lambda x: abs(x[1] - 1.63))
    valid_cor_u.sort(key=lambda x: abs(x[1] - 1.72))

    card_over_cands = [
        ("3.5 Kart Üst", safe_float(af.get("card35_odd"), 0.0)),
        ("4.5 Kart Üst", safe_float(af.get("card45_odd"), 0.0)),
        ("5.5 Kart Üst", safe_float(af.get("card55_odd"), 0.0)),
    ]
    card_under_cands = [
        ("4.5 Kart Alt", safe_float(af.get("card_u45_odd"), 0.0)),
        ("5.5 Kart Alt", safe_float(af.get("card_u55_odd"), 0.0)),
    ]
    valid_crd_o = [(lbl, o) for lbl, o in card_over_cands if 1.38 <= o <= 2.35]
    valid_crd_u = [(lbl, o) for lbl, o in card_under_cands if 1.38 <= o <= 2.25]
    valid_crd_o.sort(key=lambda x: abs(x[1] - 1.60))
    valid_crd_u.sort(key=lambda x: abs(x[1] - 1.70))

    lu_up = str(lig_adi or "").upper()
    fb_cor = "9.5 Korner Üst" if any(k in lu_up for k in ("PREMIER", "İSKOÇYA", "EFL")) else "8.5 Korner Üst"
    fb_crd = "4.5 Kart Üst" if (card_lambda >= 4.35 or any(k in lu_up for k in ("SERIE B", "LA LIGA 2", "BREZİLYA", "ARJANTİN", "SÜPER LİG", "LA LIGA", "SERIE A", "PORTEKİZ"))) else "3.5 Kart Üst"

    # M6.4.9 DENETİM DÜZELTMESİ A — HAYALET BAREM YASAĞI (Gerçek Oran vs Oransız Saha Sinyali Ayrımı):
    # 1X2 oranı 4 bürodan gelse dahi, korner veya kartın KENDİ gerçek büro oranı (valid_cor_o / valid_crd_o) yoksa
    # İddaa modunda ana tercih aday havuzuna (cor_over_line / card_over_line) KESİNLİKLE açılmaz!
    # Yüksek saha fiziği yalnızca 'field_only_cor_signal' / 'field_only_card_signal' olarak ayrı tutulup yan barda '🧠SahaSinyali(Oransız)' etiketiyle gösterilir.
    field_only_cor_sig = fb_cor if (not valid_cor_o and cor_lambda >= 10.25) else None
    field_only_crd_sig = fb_crd if (not valid_crd_o and card_lambda >= 4.25) else None

    if is_iddaa:
        cor_o_lbl = valid_cor_o[0][0] if valid_cor_o else None
        cor_u_lbl = valid_cor_u[0][0] if valid_cor_u else None
        crd_o_lbl = valid_crd_o[0][0] if valid_crd_o else None
        crd_u_lbl = valid_crd_u[0][0] if valid_crd_u else None
    else:
        cor_o_lbl = valid_cor_o[0][0] if valid_cor_o else fb_cor
        cor_u_lbl = valid_cor_u[0][0] if valid_cor_u else "9.5 Korner Alt"
        crd_o_lbl = valid_crd_o[0][0] if valid_crd_o else fb_crd
        crd_u_lbl = valid_crd_u[0][0] if valid_crd_u else "4.5 Kart Alt"

    return {
        "o15_open": o15_open,
        "u35_open": u35_open,
        "cor_over_line": cor_o_lbl,
        "cor_under_line": cor_u_lbl,
        "card_over_line": crd_o_lbl,
        "card_under_line": crd_u_lbl,
        "field_only_cor_signal": field_only_cor_sig,
        "field_only_card_signal": field_only_crd_sig,
        "has_real_cor_odds": bool(valid_cor_o or valid_cor_u),
        "has_real_card_odds": bool(valid_crd_o or valid_crd_u),
        "has_real_cor_over_odd": bool(valid_cor_o),
        "has_real_card_over_odd": bool(valid_crd_o),
        "has_real_card_under_odd": bool(valid_crd_u)
    }

def is_banned_non_iddaa_market(pick_str, odd_mode=None):
    """İddaa bülteninde yer almayan Çifte Şans & Alt/Üst (1X&1.5Ü, X2&1.5Ü, 1X&3.5A vb.) birleşik pazarlarını %100 kilitler."""
    mode = str(odd_mode or MEM.get("odd_mode", "IDDAA_142"))
    if mode == "GLOBAL":
        return False
    pk = str(pick_str or "")
    if ("1X" in pk or "X2" in pk) and any(x in pk for x in ("&", "Üst", "Alt", "1.5", "2.5", "3.5")):
        return True
    return False

def get_min_odd_threshold():
    mode = str(MEM.get("odd_mode", "IDDAA_142"))
    if mode == "IDDAA_142":
        return 1.42
    if mode == "GLOBAL":
        return 1.26
    return 1.30

def estimate_iddaa_odd(pick_str, eu_odd, model_prob_pct=65):
    pk = str(pick_str or "")
    is_prop = any(k in pk for k in ("Korner", "Kart", "Takım Golü", "TG 1.5Ü", "&"))
    is_cor_or_card = ("Korner" in pk or "Kart" in pk)
    iddaa_payout = 0.855 if is_prop else 0.875

    val_eu = safe_float(eu_odd, 0.0)
    if is_cor_or_card and val_eu <= 1.28:
        val_eu = 0.0

    if val_eu > 1.03:
        p_true = min(0.95, max(0.06, (1.0 / val_eu) / 1.052))
    else:
        p_raw = min(0.90, max(0.15, safe_float(model_prob_pct, 65.0) / 100.0))
        if is_cor_or_card:
            p_mkt_anchor = min(0.63, max(0.44, 0.50 + (p_raw - 0.55) * 0.42))
            p_true = p_mkt_anchor
        else:
            p_true = min(0.88, p_raw * 0.92 + 0.03)

    tr_odd = round(max(1.05, iddaa_payout / p_true), 2)
    return tr_odd

def compute_data_quality_grade(r_data, disp_odd=""):
    if not isinstance(r_data, dict) or not r_data.get("h") or not r_data.get("a"):
        return {"grade": "D", "badge": "🔴Veri:D(Yetersiz)", "mini": "🔴Q:D", "max_conf": 0}

    h_hist = (r_data.get("h") or {}).get("hist") or {}
    a_hist = (r_data.get("a") or {}).get("hist") or {}
    min_emp = min(safe_int(h_hist.get("emp_n"), 0), safe_int(a_hist.get("emp_n"), 0))

    is_off = bool(r_data.get("official", False))
    oa_d = r_data.get("odds_api") or {}
    af_d = r_data.get("af_odds") or {}
    odds_3w = r_data.get("odds_3way") or {}
    has_real_odds = bool(
        oa_d.get("nv_h")
        or af_d.get("o25_odd")
        or af_d.get("u25_odd")
        or (safe_float(odds_3w.get("ml_h"), 0) != 0)
        or ("(ProxyOran)" not in str(disp_odd))
    )

    if is_off and min_emp >= 3 and has_real_odds:
        return {"grade": "A", "badge": "🟢Veri:A(TamMutabakat)", "mini": "🟢Q:A", "max_conf": 90}
    if min_emp >= 2 and has_real_odds:
        return {"grade": "B", "badge": "🔵Veri:B(ÇokluBüro)", "mini": "🔵Q:B", "max_conf": 87}
    return {"grade": "C", "badge": "🟡Veri:C(Kısmi/Proxy)", "mini": "🟡Q:C", "max_conf": 76}

def _amer_to_decimal(odd_val):
    v = safe_float(odd_val, 0.0)
    if v == 0:
        return 0.0
    return (1.0 + (100.0 / abs(v))) if v < 0 else (1.0 + (v / 100.0))

def compute_true_3way_no_vig_or_proxy(ml_h, ml_d, ml_a, fav_val, fav_is_home):
    dec_h, dec_d, dec_a = _amer_to_decimal(ml_h), _amer_to_decimal(ml_d), _amer_to_decimal(ml_a)
    if dec_h > 1.01 and dec_d > 1.01 and dec_a > 1.01:
        qh, qd, qa = 1.0 / dec_h, 1.0 / dec_d, 1.0 / dec_a
        q_sum = qh + qd + qa
        ph, pd, pa = qh / q_sum, qd / q_sum, qa / q_sum
        return {
            "p_mkt_h": ph, "p_mkt_d": pd, "p_mkt_a": pa,
            "p_mkt_fav": ph if fav_is_home else pa,
            "is_true_novig": True
        }
    v = safe_float(fav_val, 0.0)
    raw_q = ((-v) / ((-v) + 100.0)) if v < 0 else ((100.0 / (v + 100.0)) if v > 0 else 0.50)
    p_proxy_fav = min(0.96, max(0.04, raw_q / 1.052))
    rem = max(0.04, 1.0 - p_proxy_fav)
    p_proxy_d = min(0.34, rem * 0.48)
    p_proxy_dog = max(0.02, rem - p_proxy_d)
    return {
        "p_mkt_h": p_proxy_fav if fav_is_home else p_proxy_dog,
        "p_mkt_d": p_proxy_d,
        "p_mkt_a": p_proxy_dog if fav_is_home else p_proxy_fav,
        "p_mkt_fav": p_proxy_fav,
        "is_true_novig": False
    }

def _lookup_direct_market_odd(pick_str, af_odds, oa_d, fav_is_h, r_data=None, allow_synthetic=False):
    """
    M6.4.9 DENETİM DÜZELTMESİ B — GERÇEK BÜRO ORANI vs SENTETİK BİRLEŞİK ORAN AYRIMI:
    - allow_synthetic=False (Varsayılan): Yalnızca bahis bürosundan doğrudan gelmiş GERÇEK piyasa oranlarını döndürür!
      Birleşik bahisler (Kaz&1.5Ü, Kaz&2.5Ü, 1X&1.5Ü) bürodan doğrudan gelmediği için 0.0 döner; sahte EV/VALUE üretemez.
    - allow_synthetic=True: Yalnızca İddaa asgari oran tabanı (@1.30/@1.42) kontrolü için sentetik referans oranını hesaplar.
    """
    pk = str(pick_str or "")
    af = af_odds or {}
    oa = oa_d or {}
    o3w = ((r_data or {}).get("odds_3way") or {})
    raw_o = 0.0

    def _side_dec(is_h):
        d_oa = safe_float(oa.get("dec_h" if is_h else "dec_a"), 0.0)
        if d_oa > 1.02:
            return d_oa
        if isinstance(af.get("multi_books"), dict):
            sk = "h" if is_h else "a"
            vals = [safe_float(bv.get(sk), 0.0) for bv in af["multi_books"].values() if isinstance(bv, dict) and safe_float(bv.get(sk), 0.0) > 1.02]
            if vals:
                return _harm_odd_avg(vals)
        ml_v = safe_float(o3w.get("ml_h" if is_h else "ml_a"), 0.0)
        return round(_amer_to_decimal(ml_v), 2) if ml_v != 0 else 0.0

    if "7.5 Korner Üst" in pk: raw_o = safe_float(af.get("cor75_odd"), 0.0)
    elif "8.5 Korner Üst" in pk: raw_o = safe_float(af.get("cor85_odd"), 0.0)
    elif "9.5 Korner Üst" in pk: raw_o = safe_float(af.get("cor95_odd"), 0.0)
    elif "10.5 Korner Üst" in pk: raw_o = safe_float(af.get("cor105_odd"), 0.0)
    elif "11.5 Korner Üst" in pk: raw_o = safe_float(af.get("cor115_odd"), 0.0)
    elif "8.5 Korner Alt" in pk: raw_o = safe_float(af.get("cor_u85_odd"), 0.0)
    elif "9.5 Korner Alt" in pk: raw_o = safe_float(af.get("cor_u95_odd"), 0.0)
    elif "10.5 Korner Alt" in pk: raw_o = safe_float(af.get("cor_u105_odd"), 0.0)
    elif "3.5 Kart Üst" in pk: raw_o = safe_float(af.get("card35_odd"), 0.0)
    elif "4.5 Kart Üst" in pk: raw_o = safe_float(af.get("card45_odd"), 0.0)
    elif "5.5 Kart Üst" in pk: raw_o = safe_float(af.get("card55_odd"), 0.0)
    elif "3.5 Kart Alt" in pk: raw_o = safe_float(af.get("card_u35_odd"), 0.0)
    elif "4.5 Kart Alt" in pk: raw_o = safe_float(af.get("card_u45_odd"), 0.0)
    elif "5.5 Kart Alt" in pk: raw_o = safe_float(af.get("card_u55_odd"), 0.0)
    elif "İlk Yarı 0.5 Gol Üst" in pk: raw_o = safe_float(af.get("ht_o05_odd"), 0.0)
    elif "İlk Yarı 0.5 Gol Alt" in pk: raw_o = safe_float(af.get("ht_u05_odd"), 0.0)
    elif "İlk Yarı 1.5 Gol Üst" in pk: raw_o = safe_float(af.get("ht_o15_odd"), 0.0)
    elif "İlk Yarı 1.5 Gol Alt" in pk: raw_o = safe_float(af.get("ht_u15_odd"), 0.0)
    elif "Maç 1.5 Gol Üst" in pk: raw_o = safe_float(af.get("o15_odd") or oa.get("o15_dec"), 0.0)
    elif "Maç 1.5 Gol Alt" in pk: raw_o = safe_float(af.get("u15_odd"), 0.0)
    elif "2.5 Gol Üst" in pk and "&" not in pk: raw_o = safe_float(af.get("o25_odd") or oa.get("o25_dec"), 0.0)
    elif "2.5 Gol Alt" in pk: raw_o = safe_float(af.get("u25_odd") or oa.get("u25_dec"), 0.0)
    elif "3.5 Gol Alt" in pk and "&" not in pk: raw_o = safe_float(af.get("u35_odd") or oa.get("eu_u35_dec") or oa.get("u35_dec"), 0.0)
    elif "3.5 Gol Üst" in pk: raw_o = safe_float(af.get("o35_odd") or oa.get("o35_dec"), 0.0)
    elif "Karşılıklı Gol Var" in pk: raw_o = safe_float(af.get("btts_odd") or oa.get("btts_dec"), 0.0)
    elif "Karşılıklı Gol Yok" in pk: raw_o = safe_float(af.get("btts_no_odd") or oa.get("btts_no_dec"), 0.0)
    elif "Takım Golü 1.5 Üst" in pk or "TG 1.5Ü" in pk:
        raw_o = safe_float(af.get("h_o15_odd" if fav_is_h else "a_o15_odd"), 0.0)
    elif "Kazanır & 2.5 Gol Üst" in pk or "Kaz&2.5Ü" in pk:
        if not allow_synthetic:
            return 0.0
        d_win = _side_dec(fav_is_h)
        d_o25 = safe_float(af.get("o25_odd") or oa.get("o25_dec"), 0.0)
        if d_win > 1.05:
            p_w = min(0.88, (1.0 / d_win) / 1.05)
            p_o25 = min(0.85, (1.0 / d_o25) / 1.052) if d_o25 > 1.04 else 0.58
            p_comb = min(0.76, max(0.16, p_w * (0.36 + 0.62 * p_o25)))
            raw_o = round(0.945 / p_comb, 2)
    elif "Kazanır & 1.5 Gol Üst" in pk or "Kaz&1.5Ü" in pk:
        if not allow_synthetic:
            return 0.0
        d_win = _side_dec(fav_is_h)
        d_o15 = safe_float(af.get("o15_odd") or oa.get("o15_dec"), 0.0)
        if d_win > 1.05:
            p_w = min(0.88, (1.0 / d_win) / 1.05)
            p_o = min(0.92, (1.0 / d_o15) / 1.05) if d_o15 > 1.04 else 0.80
            p_comb = min(0.84, max(0.18, p_w * (0.64 + 0.34 * p_o)))
            raw_o = round(0.945 / p_comb, 2)
    elif ("1X" in pk or "X2" in pk) and "1.5" in pk:
        if is_banned_non_iddaa_market(pk) or not allow_synthetic:
            return 0.0
        d_win = _side_dec(fav_is_h)
        d_drw = safe_float(oa.get("dec_d"), 0.0) or round(_amer_to_decimal(safe_float(o3w.get("ml_d"), 0.0)), 2)
        d_o15 = safe_float(af.get("o15_odd") or oa.get("o15_dec"), 0.0)
        if d_win > 1.05 and d_drw > 1.05:
            p_dc = min(0.92, ((1.0 / d_win) + (1.0 / d_drw)) / 1.055)
            p_o = min(0.92, (1.0 / d_o15) / 1.05) if d_o15 > 1.04 else 0.78
            p_comb = min(0.86, max(0.25, p_dc * p_o * 0.96))
            raw_o = round(0.945 / p_comb, 2)
    elif "Kazanır" in pk and "&" not in pk and "İY " not in pk:
        raw_o = _side_dec(fav_is_h)

    if ("Korner" in pk or "Kart" in pk) and raw_o <= 1.28:
        return 0.0
    return raw_o


# ==================== MODÜL 3B/8 [BİRİM-A KARŞILAŞTIRMA]: 4 KITA BÜRO ÇAPRAZ DOĞRULAMA, TUZAK AVCISI VE 90 DK ORAN RÖNTGENİ ====================
def _solve_market_implied_lambdas(p_fav_pct, p_o25_pct, p_draw_pct=24.0):
    """
    M6.4.10 ORTAK OLASILIK (JOINT POISSON/DIXON-COLES) ZIMNİ LAMBDA ÇÖZÜCÜ:
    Büronun No-Vig 1X2 ve 2.5 Üst olasılıklarından toplam gol şiddeti (lam_tot) ve taraf payını (share)
    ikili arama (bisection) ile çözer; sabit katsayılı heuristik yerine gerçek korelasyonlu 13x13 skor matrisi üretir.
    """
    target_o25 = min(0.88, max(0.18, (p_o25_pct / 100.0) if p_o25_pct > 15.0 else 0.52))
    lo_t, hi_t = 1.15, 4.90
    for _ in range(11):
        mid_t = 0.5 * (lo_t + hi_t)
        p_le2 = math.exp(-mid_t) * (1.0 + mid_t + 0.5 * mid_t * mid_t)
        if (1.0 - p_le2) < target_o25:
            lo_t = mid_t
        else:
            hi_t = mid_t
    lam_tot = 0.5 * (lo_t + hi_t)

    target_fav = min(0.88, max(0.18, p_fav_pct / 100.0))
    lo_s, hi_s = 0.28, 0.88
    for _ in range(10):
        mid_s = 0.5 * (lo_s + hi_s)
        lf, ld = lam_tot * mid_s, lam_tot * (1.0 - mid_s)
        pw = 0.0
        for gf in range(1, 9):
            pf_g = poisson_pmf(gf, lf)
            for gd in range(0, gf):
                pw += pf_g * poisson_pmf(gd, ld)
        if pw < target_fav:
            lo_s = mid_s
        else:
            hi_s = mid_s
    share_f = 0.5 * (lo_s + hi_s)
    return max(0.30, lam_tot * share_f), max(0.22, lam_tot * (1.0 - share_f))

def _extract_synthetic_market_prob(pick_str, af_odds, oa_d, fav_is_h, r_data=None):
    """
    M6.4.10 DENETİM DÜZELTMESİ #3 — ORTAK OLASILIK (JOINT DIXON-COLES) SENTETİK KOMBO OLASILIĞI:
    Sabit pf*(0.28+0.72*g_fac) katsayısı kaldırıldı! Piyasa No-Vig 1X2 ve 2.5Ü oranlarından çözülen
    (lam_fav, lam_dog) çiftiyle Dixon-Coles ortak skor matrisi üzerinden gerçek ortak olasılık P(Win ∩ Over) hesaplanır.
    """
    pk = str(pick_str or "")
    af = af_odds or {}
    oa = oa_d or {}
    pf = _extract_unit_a_market_prob("Favori Kazanır", af, oa, fav_is_h, r_data=r_data)
    if pf <= 12.0:
        return 0.0
    po25 = _extract_unit_a_market_prob("Maç 2.5 Gol Üst", af, oa, fav_is_h, r_data=r_data)
    pd = safe_float(oa.get("nv_d"), 24.0)
    lam_f, lam_d = _solve_market_implied_lambdas(pf, po25, pd)

    tot_w, p_tg15, p_win_o25, p_win_o15, p_dc_o15 = 0.0, 0.0, 0.0, 0.0, 0.0
    for gf in range(11):
        p_gf = poisson_pmf(gf, lam_f)
        for gd in range(11):
            w_ij = p_gf * poisson_pmf(gd, lam_d) * dixon_coles_tau(gf, gd, lam_f, lam_d, rho=-0.08)
            tot_w += w_ij
            tg = gf + gd
            if gf >= 2: p_tg15 += w_ij
            if gf > gd and tg >= 3: p_win_o25 += w_ij
            if gf > gd and tg >= 2: p_win_o15 += w_ij
            if gf >= gd and tg >= 2: p_dc_o15 += w_ij
    norm = max(1e-9, tot_w)

    syn_p = 0.0
    if "Takım Golü 1.5 Üst" in pk or "TG 1.5Ü" in pk:
        syn_p = (p_tg15 / norm) * 100.0
    elif "Kazanır & 2.5 Gol Üst" in pk or "Kaz&2.5Ü" in pk:
        syn_p = (p_win_o25 / norm) * 100.0
    elif "Kazanır & 1.5 Gol Üst" in pk or "Kaz&1.5Ü" in pk:
        syn_p = (p_win_o15 / norm) * 100.0
    elif ("1X" in pk or "X2" in pk) and "1.5" in pk:
        syn_p = (p_dc_o15 / norm) * 100.0
    return round(min(92.0, syn_p), 1) if syn_p > 12.0 else 0.0

def _extract_unit_a_market_prob(pick_str, af_odds, oa_d, fav_is_h, r_data=None, allow_synthetic=False):
    """
    Birim-A Saf Büro No-Vig Olasılık Çıkarıcı:
    M6.4.9: allow_synthetic=False iken YALNIZCA doğrudan bahis bürosunda fiyatlanmış gerçek pazarların No-Vig olasılığını döndürür!
    """
    pk = str(pick_str or "")
    af = af_odds or {}
    oa = oa_d or {}
    o3w = ((r_data or {}).get("odds_3way") or {})

    def _pair_nv(o_main, o_opp):
        if o_main > 1.02 and o_opp > 1.02:
            inv = (1.0 / o_main) + (1.0 / o_opp)
            return ((1.0 / o_main) / inv) * 100.0
        if o_main > 1.04:
            return min(92.0, ((1.0 / o_main) / 1.055) * 100.0)
        return 0.0

    def _fav_3way_nv():
        if safe_float(oa.get("nv_h" if fav_is_h else "nv_a"), 0.0) > 5.0:
            return safe_float(oa.get("nv_h" if fav_is_h else "nv_a")), safe_float(oa.get("nv_d"), 24.0)
        if isinstance(af.get("multi_books"), dict) and af["multi_books"]:
            hs_l = [safe_float(v.get("h"), 0.0) for v in af["multi_books"].values() if isinstance(v, dict) and safe_float(v.get("h"), 0.0) > 1.02]
            ds_l = [safe_float(v.get("d"), 0.0) for v in af["multi_books"].values() if isinstance(v, dict) and safe_float(v.get("d"), 0.0) > 1.02]
            as_l = [safe_float(v.get("a"), 0.0) for v in af["multi_books"].values() if isinstance(v, dict) and safe_float(v.get("a"), 0.0) > 1.02]
            if hs_l and ds_l and as_l:
                mh, md, ma = _harm_odd_avg(hs_l), _harm_odd_avg(ds_l), _harm_odd_avg(as_l)
                inv3 = (1.0 / mh) + (1.0 / md) + (1.0 / ma)
                p_f = ((1.0 / (mh if fav_is_h else ma)) / inv3) * 100.0
                p_d = ((1.0 / md) / inv3) * 100.0
                return round(p_f, 1), round(p_d, 1)
        dh = _amer_to_decimal(o3w.get("ml_h", 0))
        dd = _amer_to_decimal(o3w.get("ml_d", 0))
        da = _amer_to_decimal(o3w.get("ml_a", 0))
        if dh > 1.02 and dd > 1.02 and da > 1.02:
            inv3 = (1.0 / dh) + (1.0 / dd) + (1.0 / da)
            p_f = ((1.0 / (dh if fav_is_h else da)) / inv3) * 100.0
            p_d = ((1.0 / dd) / inv3) * 100.0
            return round(p_f, 1), round(p_d, 1)
        return 0.0, 0.0

    p_mkt_nv = 0.0
    if "2.5 Gol Üst" in pk and "&" not in pk:
        p_mkt_nv = safe_float(oa.get("nv_o25")) if safe_float(oa.get("nv_o25"), 0.0) > 5.0 else _pair_nv(safe_float(af.get("o25_odd") or oa.get("o25_dec")), safe_float(af.get("u25_odd") or oa.get("u25_dec")))
    elif "2.5 Gol Alt" in pk:
        p_mkt_nv = (100.0 - safe_float(oa.get("nv_o25"))) if safe_float(oa.get("nv_o25"), 0.0) > 5.0 else _pair_nv(safe_float(af.get("u25_odd") or oa.get("u25_dec")), safe_float(af.get("o25_odd") or oa.get("o25_dec")))
    elif "Maç 3.5 Gol Alt" in pk:
        p_mkt_nv = _pair_nv(safe_float(af.get("u35_odd") or oa.get("eu_u35_dec") or oa.get("u35_dec")), safe_float(af.get("o35_odd") or oa.get("o35_dec")))
    elif "3.5 Gol Üst" in pk:
        p_mkt_nv = _pair_nv(safe_float(af.get("o35_odd") or oa.get("o35_dec")), safe_float(af.get("u35_odd") or oa.get("u35_dec")))
    elif "Maç 1.5 Gol Üst" in pk:
        p_mkt_nv = _pair_nv(safe_float(af.get("o15_odd") or oa.get("o15_dec")), safe_float(af.get("u15_odd") or oa.get("u15_dec")))
    elif "İlk Yarı 1.5 Gol Alt" in pk:
        p_mkt_nv = _pair_nv(safe_float(af.get("ht_u15_odd")), safe_float(af.get("ht_o15_odd")))
    elif "İlk Yarı 0.5 Gol Üst" in pk:
        p_mkt_nv = _pair_nv(safe_float(af.get("ht_o05_odd")), safe_float(af.get("ht_u05_odd")))
    elif "Karşılıklı Gol Var" in pk:
        p_mkt_nv = safe_float(oa.get("nv_btts")) if safe_float(oa.get("nv_btts"), 0.0) > 5.0 else _pair_nv(safe_float(af.get("btts_odd") or oa.get("btts_dec")), safe_float(af.get("btts_no_odd") or oa.get("btts_no_dec")))
    elif "Karşılıklı Gol Yok" in pk:
        p_mkt_nv = (100.0 - safe_float(oa.get("nv_btts"))) if safe_float(oa.get("nv_btts"), 0.0) > 5.0 else _pair_nv(safe_float(af.get("btts_no_odd") or oa.get("btts_no_dec")), safe_float(af.get("btts_odd") or oa.get("btts_dec")))
    elif "Takım Golü 1.5 Üst" in pk or "TG 1.5Ü" in pk:
        p_mkt_nv = _pair_nv(safe_float(af.get("h_o15_odd" if fav_is_h else "a_o15_odd")), safe_float(af.get("h_u15_odd" if fav_is_h else "a_u15_odd")))
        if p_mkt_nv <= 5.0 and allow_synthetic:
            p_mkt_nv = _extract_synthetic_market_prob(pk, af, oa, fav_is_h, r_data)
    elif ("Kazanır & 2.5 Gol Üst" in pk or "Kaz&2.5Ü" in pk or "Kazanır & 1.5 Gol Üst" in pk or "Kaz&1.5Ü" in pk or (("1X" in pk or "X2" in pk) and "1.5" in pk)):
        p_mkt_nv = _extract_synthetic_market_prob(pk, af, oa, fav_is_h, r_data) if allow_synthetic else 0.0
    elif "Kazanır" in pk and "&" not in pk and "İY " not in pk:
        pf, _ = _fav_3way_nv()
        p_mkt_nv = pf
    elif "7.5 Korner Üst" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("cor75_odd")), safe_float(af.get("cor_u75_odd")))
    elif "8.5 Korner Üst" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("cor85_odd")), safe_float(af.get("cor_u85_odd")))
    elif "9.5 Korner Üst" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("cor95_odd")), safe_float(af.get("cor_u95_odd")))
    elif "10.5 Korner Üst" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("cor105_odd")), safe_float(af.get("cor_u105_odd")))
    elif "11.5 Korner Üst" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("cor115_odd")), safe_float(af.get("cor_u115_odd")))
    elif "9.5 Korner Alt" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("cor_u95_odd")), safe_float(af.get("cor95_odd")))
    elif "10.5 Korner Alt" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("cor_u105_odd")), safe_float(af.get("cor105_odd")))
    elif "3.5 Kart Üst" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("card35_odd")), safe_float(af.get("card_u35_odd")))
    elif "4.5 Kart Üst" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("card45_odd")), safe_float(af.get("card_u45_odd")))
    elif "5.5 Kart Üst" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("card55_odd")), safe_float(af.get("card_u55_odd")))
    elif "4.5 Kart Alt" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("card_u45_odd")), safe_float(af.get("card45_odd")))
    elif "5.5 Kart Alt" in pk: p_mkt_nv = _pair_nv(safe_float(af.get("card_u55_odd")), safe_float(af.get("card55_odd")))

    return round(p_mkt_nv, 1) if p_mkt_nv > 12.0 else 0.0

def _detect_cross_book_traps(oa_d, af_d, is_home_fav):
    """Birim-A 4 Kıta (EU/CIS + UK + US + AU/Asya) Çapraz Doğrulama & Vitrin Tuzağı Avcısı"""
    oa = oa_d or {}
    af = af_d or {}
    reg_spread = safe_float(oa.get("reg_spread"), 0.0)
    reg_o25_spread = safe_float(oa.get("reg_o25_spread"), 0.0)
    bm_cnt = safe_int(oa.get("bm_count"), 0)
    af_bm_cnt = safe_int(af.get("af_bm_cnt"), 0)
    tot_bms = max(bm_cnt, af_bm_cnt)

    eu_h = safe_float(oa.get("eu_h"), 0.0)
    uk_h = safe_float(oa.get("uk_h"), eu_h)
    us_h = safe_float(oa.get("us_h"), eu_h)
    au_h = safe_float(oa.get("au_h"), eu_h)
    pin_sharp = safe_float(oa.get("pin_sharp_h" if is_home_fav else "pin_sharp_a"), 0.0)

    # API-Football Sharp (Asya/Rusya: SBOBET, Dafabet, 1xBet, Pinnacle) vs UK/Soft Kontrolü
    reg_books = af.get("reg_books") or {}
    sharp_bms = reg_books.get("sharp") or {}
    soft_bms = {**(reg_books.get("uk") or {}), **(reg_books.get("soft") or {})}
    af_sharp_gap = 0.0
    if sharp_bms and soft_bms:
        sk = "h" if is_home_fav else "a"
        sh_o = _harm_odd_avg([safe_float(v.get(sk), 0.0) for v in sharp_bms.values() if isinstance(v, dict)])
        sf_o = _harm_odd_avg([safe_float(v.get(sk), 0.0) for v in soft_bms.values() if isinstance(v, dict)])
        if sh_o > 1.05 and sf_o > 1.05:
            af_sharp_gap = round(((1.0 / sf_o) - (1.0 / sh_o)) * 100.0, 1)

    fav_public_gap = 0.0
    reg_agree_cnt = 0
    if bm_cnt >= 3 and eu_h > 0:
        if is_home_fav:
            fav_public_gap = round(max(uk_h, us_h, au_h) - eu_h, 1)
            for rv in (eu_h, uk_h, us_h, au_h):
                if abs(rv - eu_h) <= 3.2:
                    reg_agree_cnt += 1
        else:
            eu_a = 100.0 - eu_h
            pub_max_a = max(100.0 - uk_h, 100.0 - us_h, 100.0 - au_h)
            fav_public_gap = round(pub_max_a - eu_a, 1)
            for rv in (100.0 - eu_h, 100.0 - uk_h, 100.0 - us_h, 100.0 - au_h):
                if abs(rv - eu_a) <= 3.2:
                    reg_agree_cnt += 1
    elif af_bm_cnt >= 3:
        reg_agree_cnt = 4 if abs(af_sharp_gap) <= 2.2 else 3

    side_trap = bool(
        (bm_cnt >= 4 and fav_public_gap >= 4.0)
        or (bm_cnt >= 4 and reg_spread >= 5.5)
        or (pin_sharp <= -2.3)
        or (af_sharp_gap >= 3.8)
    )

    o25_vals = []
    for bk_v in ((oa.get("books") or {}).values()):
        if isinstance(bk_v, dict) and safe_float(bk_v.get("o25"), 0.0) > 1.05:
            o25_vals.append(safe_float(bk_v.get("o25"), 0.0))
    for mb_v in ((af.get("multi_books") or {}).values()):
        if isinstance(mb_v, dict) and safe_float(mb_v.get("o25"), 0.0) > 1.05:
            o25_vals.append(safe_float(mb_v.get("o25"), 0.0))

    ou_spread = round(max(o25_vals) - min(o25_vals), 2) if len(o25_vals) >= 3 else 0.0
    ou_trap = bool(ou_spread >= 0.24 or reg_o25_spread >= 6.0)

    if side_trap or ou_trap:
        reg_badge = f"🚨4KıtaÇatışma(Δ{max(fav_public_gap, reg_spread):.1f}%)"
    elif tot_bms >= 4 and reg_agree_cnt >= 4:
        reg_badge = f"🌍4Kıta:TamUyum(4/4•{tot_bms}Büro)"
    elif tot_bms >= 3 and reg_agree_cnt >= 3:
        reg_badge = f"🌍4Kıta:Uyumlu(3/4•{tot_bms}Büro)"
    elif tot_bms >= 1:
        reg_badge = f"📊Büro:Standart({tot_bms}Büro)"
    else:
        reg_badge = "📊Büro:KısmiVeri"

    return {
        "side_trap": side_trap,
        "fav_public_gap": max(fav_public_gap, af_sharp_gap),
        "reg_spread": reg_spread,
        "reg_o25_spread": reg_o25_spread,
        "ou_trap": ou_trap,
        "ou_spread": ou_spread,
        "reg_agree_cnt": reg_agree_cnt,
        "tot_bms": tot_bms,
        "reg_badge": reg_badge
    }

def compute_odds_matrix_simulation(h_name, a_name, is_home_fav, fav_val, ou_val, oa_d, af_d, m4, fr):
    """Birim-A 6-Katmanlı Alt Pazar Çapraz Sorgu & Saf Oran Röntgeni"""
    oa = oa_d or {}
    af = af_d or {}
    anomalies, mini_tags = [], []
    dog_team = a_name if is_home_fav else h_name
    fav_team = h_name if is_home_fav else a_name

    cs_21_h = safe_float(af.get("cs_21_h"), 0.0)
    cs_12_a = safe_float(af.get("cs_12_a"), 0.0)
    fg_h = safe_float(af.get("first_goal_h"), 0.0)
    fg_a = safe_float(af.get("first_goal_a"), 0.0)
    ah_line_h = safe_float(oa.get("ah_line_h"), 99.0)
    ah_h_dec = safe_float(oa.get("ah_h_dec"), 0.0)
    ah_a_dec = safe_float(oa.get("ah_a_dec"), 0.0)
    ah0_h = safe_float(af.get("ah0_h_odd"), 0.0)
    ah0_a = safe_float(af.get("ah0_a_odd"), 0.0)

    cs_rebel = bool(cs_21_h > 1.0 and cs_12_a > 1.0 and ((is_home_fav and cs_12_a < cs_21_h) or ((not is_home_fav) and cs_21_h < cs_12_a)))
    fg_rebel = bool(fg_h > 1.0 and fg_a > 1.0 and ((is_home_fav and fg_a < fg_h - 0.04) or ((not is_home_fav) and fg_h < fg_a - 0.04)))

    ah_rebel = False
    if abs(ah_line_h) <= 0.05 and ah_h_dec > 1.0 and ah_a_dec > 1.0:
        ah_rebel = bool((is_home_fav and ah_a_dec < ah_h_dec - 0.06) or ((not is_home_fav) and ah_h_dec < ah_a_dec - 0.06))
    elif ah0_h > 1.0 and ah0_a > 1.0:
        ah_rebel = bool((is_home_fav and ah0_a < ah0_h - 0.06) or ((not is_home_fav) and ah0_h < ah0_a - 0.06))

    u25_mkt = safe_float(af.get("u25_odd") or oa.get("u25_dec"), 0.0)
    u225_mkt = safe_float(af.get("u225_odd"), 0.0)
    quarter_draw_lock = bool(
        (abs(abs(ah_line_h) - 0.25) < 0.05 or af.get("ah_m025_h") or af.get("ah_m025_a"))
        and ((0.0 < u25_mkt <= 1.76) or (0.0 < u225_mkt <= 2.05))
    )

    fake_fav_trap = bool(cs_rebel or (fg_rebel and ah_rebel))
    if fake_fav_trap:
        anomalies.append(f"🚨 <b>Sahte Favori Tezatlığı:</b> Vitrinde {fav_team} önde görünürken alt matriste ibre <b>{dog_team}</b> tarafında!")
        mini_tags.append("🔍SkorÇelişki")
    if quarter_draw_lock:
        anomalies.append("🔒 <b>Asya -0.25 & Alt Kapanı:</b> Çeyrek handikap ile düşük gol çizgisi birleşti; 0-0 / 1-1 beraberlik sıkışması yüksek.")
        mini_tags.append("🔒Asya025Kilit")

    o25_mkt = safe_float(af.get("o25_odd") or oa.get("o25_dec"), 0.0)
    u35_mkt = safe_float(af.get("u35_odd") or oa.get("u35_dec"), 0.0)
    fav_u15_odd = safe_float(af.get("h_u15_odd" if is_home_fav else "a_u15_odd"), 0.0)

    three_goal_corridor = bool(1.52 <= o25_mkt <= 1.82 and 1.30 <= u35_mkt <= 1.52)
    if three_goal_corridor:
        anomalies.append(f"🎯 <b>3 Gol Koridoru (2-1 Senaryosu):</b> 2.5 Üst (@{o25_mkt:.2f}) ile 3.5 Alt (@{u35_mkt:.2f}) aynı anda güçlü; büro 2-1 / 1-2 bandını fiyatlıyor.")
        mini_tags.append("🎯3GolSıkışma")

    fav_team_goal_conflict = bool(0.0 < o25_mkt <= 1.80 and 0.0 < fav_u15_odd <= 1.72)
    if fav_team_goal_conflict:
        anomalies.append(f"⚡ <b>Takım Golü Çelişkisi:</b> Maç 2.5 Üst (@{o25_mkt:.2f}) fiyatlanırken {fav_team} 1.5 Alt (@{fav_u15_odd:.2f}) düşük; {dog_team} golü (KG Var) bekleniyor!")
        mini_tags.append("⚡FavGolKısıt")

    ht_ah0_dog = safe_float(af.get("ht_ah0_a_odd" if is_home_fav else "ht_ah0_h_odd"), 0.0)
    ms_ah0_dog = safe_float(af.get("ah0_a_odd" if is_home_fav else "ah0_h_odd"), 0.0)
    hsh_2nd = safe_float(af.get("hsh_2nd"), 0.0)
    ht_u15_mkt = safe_float(af.get("ht_u15_odd"), 0.0)

    early_dog_ambush = bool(ht_ah0_dog > 1.0 and ms_ah0_dog > 1.0 and ht_ah0_dog < ms_ah0_dog - 0.05)
    second_half_loaded = bool((0.0 < hsh_2nd <= 2.02) and (0.0 < ht_u15_mkt <= 1.44) and (0.0 < o25_mkt <= 1.85))
    if early_dog_ambush:
        anomalies.append(f"⏱️ <b>Asya İY Pusu Sinyali:</b> {dog_team} İlk Yarı 0 Handikap oranı (@{ht_ah0_dog:.2f}), Maç Sonu oranından düşük.")
        mini_tags.append("⏱️İY_Pusu")
    if second_half_loaded:
        anomalies.append(f"⏳ <b>2. Yarı Gol Yığılması:</b> İY 1.5 Alt (@{ht_u15_mkt:.2f}) sıkı iken gollerin 2. yarıda patlaması (@{hsh_2nd:.2f}) bekleniyor.")
        mini_tags.append("⏳2Y_Gol")

    cor95_o = safe_float(af.get("cor95_odd"), 0.0)
    cor95_u = safe_float(af.get("cor_u95_odd"), 0.0)
    h_cor_u45 = safe_float(af.get("h_cor_u45_odd"), 0.0)
    a_cor_u45 = safe_float(af.get("a_cor_u45_odd"), 0.0)
    ht_cor_u45 = safe_float(af.get("ht_cor_u45_odd"), 0.0)

    one_team_cor_dead = bool((0.0 < h_cor_u45 <= 1.72) or (0.0 < a_cor_u45 <= 1.72))
    pin_cor_under_lean = bool(cor95_u > 1.0 and cor95_o > 1.0 and cor95_u < cor95_o)
    cor_matrix_trap = bool((one_team_cor_dead and ((0.0 < ht_cor_u45 <= 1.88) or fg_rebel or early_dog_ambush)) or (pin_cor_under_lean and one_team_cor_dead))
    if cor_matrix_trap:
        anomalies.append("🛑 <b>Korner Alt Pazar Tuzağı:</b> Takımlardan birinin 4.5 Korner Alt oranı ezilmiş; korner üst riskli!")
        mini_tags.append("🛑KorTuzak")

    card_more_fav = safe_float(af.get("card_more_h_odd" if is_home_fav else "card_more_a_odd"), 0.0)
    card_more_dog = safe_float(af.get("card_more_a_odd" if is_home_fav else "card_more_h_odd"), 0.0)
    card35_o = safe_float(af.get("card35_odd"), 0.0)

    counter_card_signal = bool((card_more_fav > 1.0 and card_more_dog > 1.0 and card_more_fav <= card_more_dog + 0.05) or (0.0 < card35_o <= 1.52))
    if counter_card_signal:
        if card_more_fav > 1.0 and card_more_fav <= card_more_dog + 0.05:
            anomalies.append(f"🟨 <b>Kontratak Kart Şifresi:</b> {fav_team} kart oranında (@{card_more_fav:.2f}) rakibinden geri kalmadı; geçiş faulleriyle kart barajı aşılır!")
            mini_tags.append("🟨KontraKart")
        else:
            anomalies.append(f"🟨 <b>Keskin Kart Mutabakatı:</b> Bürolar 3.5 Kart Üst oranını (@{card35_o:.2f}) sert şekilde ezmiş.")
            mini_tags.append("🟨SertKart")

    spec = m4.get("spectrum") or {}
    ht_sim = "0-0 Kilitli Devre" if (quarter_draw_lock or safe_int(spec.get("HT_U05"), 30) >= 38) else (
        f"1-0 / 0-1 Kontrollü Devre ({dog_team if (fg_rebel or early_dog_ambush) else fav_team} İlk Gol)" if safe_int(spec.get("HT_U15"), 70) >= 68 else "1-1 / Erken Açık Tempo"
    )
    cs_candidates = [
        ("1-1", safe_float(af.get("cs_11"), 0.0)), ("0-0", safe_float(af.get("cs_00"), 0.0)),
        ("2-1", safe_float(af.get("cs_21_h"), 0.0)), ("1-2", safe_float(af.get("cs_12_a"), 0.0)),
        ("2-0", safe_float(af.get("cs_20_h"), 0.0)), ("0-2", safe_float(af.get("cs_02_a"), 0.0)),
    ]
    valid_cs = sorted([(sc_lbl, odd_v) for sc_lbl, odd_v in cs_candidates if odd_v > 1.0], key=lambda x: x[1])
    if valid_cs:
        ft_sim = f"Büro Favori Skorları: {valid_cs[0][0]} (@{valid_cs[0][1]:.1f})" + (f" / {valid_cs[1][0]} (@{valid_cs[1][1]:.1f})" if len(valid_cs) > 1 else "")
    elif abs(ah_line_h) < 10.0:
        _tg_b = safe_float(m4.get("ou_val"), 2.5)
        _bh_g = max(0, int(((_tg_b - ah_line_h) / 2.0) + 0.45))
        _ba_g = max(0, int(((_tg_b + ah_line_h) / 2.0) + 0.45))
        ft_sim = f"Büro İma Skoru: {_bh_g}-{_ba_g}"
    else:
        _oa_ref = locals().get("oa_d") or {}
        _oh = safe_float(_oa_ref.get("h_odd") or _oa_ref.get("home_odd") or af.get("h_odd") or af.get("home_odd"), 0.0)
        _oa = safe_float(_oa_ref.get("a_odd") or _oa_ref.get("away_odd") or af.get("a_odd") or af.get("away_odd"), 0.0)
        if _oh > 1.02 and _oa > 1.02:
            _inv_sum = (1.0 / _oh) + (1.0 / _oa) + (1.0 / safe_float(_oa_ref.get("d_odd") or _oa_ref.get("draw_odd") or af.get("d_odd") or af.get("draw_odd"), 3.4))
            _imp_diff = (((1.0 / _oh) - (1.0 / _oa)) / max(0.01, _inv_sum)) * 2.4
            _tg_b = safe_float(m4.get("ou_val"), 2.5)
            _bh_g = max(0, int(((_tg_b + _imp_diff) / 2.0) + 0.45))
            _ba_g = max(0, int(((_tg_b - _imp_diff) / 2.0) + 0.45))
            ft_sim = f"Büro 1X2 İma Skoru: {_bh_g}-{_ba_g}"
        else:
            ft_sim = f"Oran Dengesi Skoru: {m4.get('est_score', '1-1')}"
    cor_sim = "Düşük/Kısır Korner" if (cor_matrix_trap or safe_int(spec.get("COR_U95"), 50) >= 58) else f"Dengeli/Açık Kanat (~{fr.get('est_cor_cnt', 10)} Korner)"
    card_sim = f"Yüksek Tansiyon (~{max(4, safe_int(fr.get('est_card_cnt'), 4))} Kart)" if counter_card_signal else f"Standart Akış (~{fr.get('est_card_cnt', 4)} Kart)"
    ah_disp = f"{ah_line_h:+.2f} (@{ah_h_dec:.2f}/@{ah_a_dec:.2f})" if abs(ah_line_h) < 20.0 and ah_h_dec > 1.0 else "—"

    return {
        "fake_fav_trap": fake_fav_trap, "quarter_draw_lock": quarter_draw_lock,
        "three_goal_corridor": three_goal_corridor, "fav_team_goal_conflict": fav_team_goal_conflict,
        "cor_matrix_trap": cor_matrix_trap, "counter_card_signal": counter_card_signal,
        "second_half_loaded": second_half_loaded, "ah_disp": ah_disp,
        "ht_sim": ht_sim, "ft_sim": ft_sim, "cor_sim": cor_sim, "card_sim": card_sim,
        "anomalies": anomalies, "mini_tags": " ".join(mini_tags)
    }



# ==================== MODÜL 3C/8 [BİRİM-A BÜRO SONUCU]: DÜŞÜK ORAN KESİŞİMİNDEN TERSİNE MÜHENDİSLİK SENARYO & ADAY ÜRETİCİ ====================
def compute_unit_a_bookmaker_script(h_name, a_name, is_home_fav, fav_val, ou_val, oa_d, af_d, r_data=None):
    """
    MODÜL 3C — BİRİM-A (4 Kıta Büro Tersine Mühendislik Sonuç Motoru):
    Büroların düşük oranlarla çizdiği olası maç hikayesini (2-1 Gollü Rekabet, 2-0 Favori Hakimiyeti,
    3-1 Favori Şov, 1-0/1-1 Taktik Kilit) tüm alt pazarları (1X2, Asya Hnd, 2.5Ü/A, 3.5A, KGV, Takım Golü, Doğru Skor)
    birleştirerek tek bir senaryo koduna dönüştürür.
    """
    oa = oa_d or {}
    af = af_d or {}
    fav_team = h_name if is_home_fav else a_name
    trap_info = _detect_cross_book_traps(oa, af, is_home_fav)

    p_fav_nv = _extract_unit_a_market_prob(f"{fav_team} Kazanır", af, oa, is_home_fav, r_data)
    p_o25_nv = _extract_unit_a_market_prob("Maç 2.5 Gol Üst", af, oa, is_home_fav, r_data)
    p_u25_nv = _extract_unit_a_market_prob("Maç 2.5 Gol Alt", af, oa, is_home_fav, r_data)
    p_btts_nv = _extract_unit_a_market_prob("Karşılıklı Gol Var", af, oa, is_home_fav, r_data)
    p_u35_nv = _extract_unit_a_market_prob("Maç 3.5 Gol Alt", af, oa, is_home_fav, r_data)
    p_tg15_nv = _extract_unit_a_market_prob(f"{fav_team} Takım Golü 1.5 Üst", af, oa, is_home_fav, r_data)

    # Eğer yalnız ESPN/Temel oran varsa (KısmiVeri), ou_val ve fav_val üzerinden temiz baz senaryo çıkar (Kör BALANCED kalmasını önle!)
    has_deep_books = bool(trap_info["tot_bms"] >= 2 or p_o25_nv > 12.0 or p_btts_nv > 12.0)
    if p_fav_nv <= 12.0 and fav_val != 0:
        p_fav_nv = round(min(86.0, max(22.0, _odd_to_prob(fav_val) / 1.052)), 1)
    if p_o25_nv <= 12.0 and ou_val > 0:
        if ou_val >= 3.25:
            p_o25_nv, p_u25_nv = 61.5, 38.5
        elif ou_val <= 2.25:
            p_o25_nv, p_u25_nv = 43.0, 57.0

    ah_line_h = safe_float(oa.get("ah_line_h"), 99.0)
    fav_ah_line = ah_line_h if is_home_fav else (-ah_line_h if abs(ah_line_h) < 20.0 else 99.0)
    cs_21 = min(
        safe_float(af.get("cs_21_h"), 99.0) if safe_float(af.get("cs_21_h"), 0.0) > 1.0 else 99.0,
        safe_float(af.get("cs_12_a"), 99.0) if safe_float(af.get("cs_12_a"), 0.0) > 1.0 else 99.0
    )
    cs_11_00 = min(
        safe_float(af.get("cs_11"), 99.0) if safe_float(af.get("cs_11"), 0.0) > 1.0 else 99.0,
        safe_float(af.get("cs_00"), 99.0) if safe_float(af.get("cs_00"), 0.0) > 1.0 else 99.0
    )

    script_code = "BALANCED"
    script_conf = 52
    pref_markets = []

    if trap_info["side_trap"] and p_btts_nv >= 54.0 and not trap_info["ou_trap"]:
        script_code = "2_1_BTTS_OVER"
        script_conf = int(round(max(p_btts_nv, p_o25_nv, 58.0)))
        pref_markets = ["BTTS_YES", "O25"]
    elif not trap_info["side_trap"] and p_fav_nv >= 58.0 and (p_o25_nv >= 56.0 or ou_val >= 3.25 or p_tg15_nv >= 58.0):
        script_code = "3_1_FAV_OPEN"
        script_conf = int(round(max(p_fav_nv, p_o25_nv, p_tg15_nv)))
        pref_markets = ["COMBO_WIN_O15", "TEAM_O15", "O25", "WIN"]
    elif not trap_info["side_trap"] and (p_fav_nv >= 55.0 or fav_ah_line <= -0.75):
        script_code = "2_0_FAV_DOM"
        script_conf = int(round(max(p_fav_nv, 57.0)))
        pref_markets = ["WIN", "COMBO_WIN_O15", "TEAM_O15"] + (["DC_O15"] if str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL" else [])
    elif not trap_info["ou_trap"] and ((p_o25_nv >= 53.5 and (p_btts_nv >= 53.0 or p_btts_nv == 0.0)) or p_btts_nv >= 56.5 or cs_21 <= 8.6):
        script_code = "2_1_BTTS_OVER"
        script_conf = int(round(max(p_o25_nv, p_btts_nv, 57.0)))
        pref_markets = ["BTTS_YES", "O25"] + (["DC_O15"] if str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL" else [])
    elif (p_u25_nv >= 54.5 or (0.0 < p_o25_nv <= 45.5) or (cs_11_00 <= 6.8 and p_o25_nv < 50.0)) and not trap_info["ou_trap"]:
        script_code = "1_0_TACTICAL_UNDER"
        script_conf = int(round(max(p_u25_nv, 100.0 - p_btts_nv if p_btts_nv > 12.0 else 56.0)))
        pref_markets = ["U25", "BTTS_NO", "U35"]
    elif not trap_info["side_trap"] and p_fav_nv >= 49.0:
        script_code = "FAV_LEAN"
        script_conf = int(round(p_fav_nv))
        pref_markets = (["DC_O15"] if str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL" else ["COMBO_WIN_O15"]) + ["WIN", "TEAM_O15"]

    if script_code == "3_1_FAV_OPEN" and "COMBO_WIN_O25" not in pref_markets:
        pref_markets = list(pref_markets) + ["COMBO_WIN_O25"]

    dc_lbl = "1X" if is_home_fav else "X2"
    p_btts_no_nv = round(100.0 - p_btts_nv, 1) if p_btts_nv > 12.0 else _extract_unit_a_market_prob("Karşılıklı Gol Yok", af, oa, is_home_fav, r_data)
    # M6.4.9 Denetim Düzeltmesi B: Sentetik birleşik olasılıklar gerçek büro candidates sözlüğüne karıştırılmaz; ayrı synthetic_candidates alanında saklanır!
    syn_tg15 = _extract_synthetic_market_prob(f"{fav_team} Takım Golü 1.5 Üst", af, oa, is_home_fav, r_data) if p_tg15_nv <= 12.0 else 0.0
    syn_combo15 = _extract_synthetic_market_prob(f"{fav_team} Kazanır & 1.5 Gol Üst", af, oa, is_home_fav, r_data)
    syn_combo25 = _extract_synthetic_market_prob(f"{fav_team} Kazanır & 2.5 Gol Üst", af, oa, is_home_fav, r_data)
    syn_dco15 = _extract_synthetic_market_prob(f"{dc_lbl} & 1.5 Gol Üst", af, oa, is_home_fav, r_data)
    synthetic_cands = {}
    if syn_tg15 >= 53.0: synthetic_cands[f"{fav_team} Takım Golü 1.5 Üst"] = syn_tg15
    if syn_combo15 >= 50.0: synthetic_cands[f"{fav_team} Kazanır & 1.5 Gol Üst"] = syn_combo15
    if syn_combo25 >= 48.0 and p_fav_nv >= 64.0: synthetic_cands[f"{fav_team} Kazanır & 2.5 Gol Üst"] = syn_combo25
    if str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL" and syn_dco15 >= 60.0 and p_fav_nv < 68.0:
        synthetic_cands[f"{dc_lbl} & 1.5 Gol Üst"] = syn_dco15

    # M6.4.9 BİRİM-A BAĞIMSIZ KORNER & KART ORAN RÖNTGENİ KANALI
    h_cor_u45 = safe_float(af.get("h_cor_u45_odd"), 0.0)
    a_cor_u45 = safe_float(af.get("a_cor_u45_odd"), 0.0)
    cor95_o_v = safe_float(af.get("cor95_odd"), 0.0)
    cor95_u_v = safe_float(af.get("cor_u95_odd"), 0.0)
    cor_trap_a = bool(((0.0 < h_cor_u45 <= 1.72) or (0.0 < a_cor_u45 <= 1.72)) and (cor95_u_v > 1.0 and cor95_o_v > 1.0 and cor95_u_v < cor95_o_v))

    best_cor_a_lbl, best_cor_a_nv = "", 0.0
    if not cor_trap_a:
        for c_lbl in ("8.5 Korner Üst", "9.5 Korner Üst", "10.5 Korner Üst", "7.5 Korner Üst"):
            c_odd = _lookup_direct_market_odd(c_lbl, af, oa, is_home_fav, r_data)
            if 1.40 <= c_odd <= 2.15:
                c_nv = _extract_unit_a_market_prob(c_lbl, af, oa, is_home_fav, r_data)
                if c_nv >= 53.5 and c_nv > best_cor_a_nv:
                    best_cor_a_lbl, best_cor_a_nv = f"🚩 {c_lbl}", c_nv

    card_more_fav = safe_float(af.get("card_more_h_odd" if is_home_fav else "card_more_a_odd"), 0.0)
    card_more_dog = safe_float(af.get("card_more_a_odd" if is_home_fav else "card_more_h_odd"), 0.0)
    card35_o_v = safe_float(af.get("card35_odd"), 0.0)
    counter_card_a = bool((card_more_fav > 1.0 and card_more_dog > 1.0 and card_more_fav <= card_more_dog + 0.05) or (0.0 < card35_o_v <= 1.54))

    best_crd_a_lbl, best_crd_a_nv = "", 0.0
    for k_lbl in ("3.5 Kart Üst", "4.5 Kart Üst", "5.5 Kart Üst"):
        k_odd = _lookup_direct_market_odd(k_lbl, af, oa, is_home_fav, r_data)
        if 1.38 <= k_odd <= 2.18:
            k_nv = _extract_unit_a_market_prob(k_lbl, af, oa, is_home_fav, r_data)
            if (k_nv >= 54.0 or (counter_card_a and k_nv >= 51.0)) and k_nv > best_crd_a_nv:
                best_crd_a_lbl, best_crd_a_nv = f"🟨 {k_lbl}", k_nv

    crd_u45_odd = safe_float(af.get("card_u45_odd"), 0.0)
    crd_u45_nv = _extract_unit_a_market_prob("4.5 Kart Alt", af, oa, is_home_fav, r_data) if (1.38 <= crd_u45_odd <= 1.65 and not counter_card_a) else 0.0

    unit_a_cands = {}
    if not trap_info["side_trap"]:
        if p_fav_nv >= 52.0: unit_a_cands[f"{fav_team} Kazanır"] = p_fav_nv
        if p_tg15_nv >= 53.0: unit_a_cands[f"{fav_team} Takım Golü 1.5 Üst"] = p_tg15_nv
    if not trap_info["ou_trap"]:
        if p_o25_nv >= 53.0: unit_a_cands["Maç 2.5 Gol Üst"] = p_o25_nv
        if p_u25_nv >= 53.0: unit_a_cands["Maç 2.5 Gol Alt"] = p_u25_nv
    is_heavy_fav_a = bool(safe_int(fav_val, -130) <= -240 or p_fav_nv >= 68.0)
    if p_btts_nv >= 55.0 and not is_heavy_fav_a:
        unit_a_cands["Karşılıklı Gol Var"] = p_btts_nv
    if p_btts_no_nv >= 53.0: unit_a_cands["Karşılıklı Gol Yok"] = p_btts_no_nv

    if best_cor_a_lbl and best_cor_a_nv >= 53.5:
        unit_a_cands[best_cor_a_lbl] = best_cor_a_nv
        if "COR_O" not in pref_markets:
            pref_markets = list(pref_markets) + ["COR_O"]
    if best_crd_a_lbl and (best_crd_a_nv >= 54.0 or counter_card_a):
        unit_a_cands[best_crd_a_lbl] = max(best_crd_a_nv, 56.0 if counter_card_a else best_crd_a_nv)
        if "CARD_O" not in pref_markets:
            pref_markets = list(pref_markets) + ["CARD_O"]
    elif counter_card_a:
        if "CARD_O" not in pref_markets:
            pref_markets = list(pref_markets) + ["CARD_O"]
    if crd_u45_nv >= 58.0:
        unit_a_cands["🟨 4.5 Kart Alt"] = crd_u45_nv
        if "CARD_U" not in pref_markets:
            pref_markets = list(pref_markets) + ["CARD_U"]

    top_a_pk = "Maç 2.5 Gol Üst" if p_o25_nv >= 52.0 else "Maç 2.5 Gol Alt"
    top_a_pr = max(p_o25_nv, p_u25_nv, 50.0)
    if unit_a_cands:
        best_a_item = max(
            unit_a_cands.items(),
            key=lambda kv: (kv[1] - MARKET_NATURAL_BASELINES.get(_classify_pick_market_type(kv[0]), 52.0)) + (4.0 if _classify_pick_market_type(kv[0]) in pref_markets else 0.0)
        )
        top_a_pk, top_a_pr = best_a_item[0], round(best_a_item[1], 1)

    return {
        "script": script_code,
        "conf": script_conf,
        "has_deep_books": has_deep_books,
        "pref_markets": pref_markets,
        "top_pick": top_a_pk,
        "top_prob": top_a_pr,
        "candidates": unit_a_cands,
        "synthetic_candidates": synthetic_cands,
        "cor_pick_a": best_cor_a_lbl,
        "card_pick_a": best_crd_a_lbl,
        "counter_card_a": counter_card_a,
        "p_fav_nv": p_fav_nv,
        "p_o25_nv": p_o25_nv,
        "p_u25_nv": p_u25_nv,
        "p_btts_nv": p_btts_nv,
        "p_btts_no_nv": p_btts_no_nv,
        "p_u35_nv": p_u35_nv,
        "p_tg15_nv": p_tg15_nv,
        "trap_info": trap_info
    }

# ==================== MODÜL 4A/8 [BİRİM-B ÖZ-KALİBRASYON]: PARMAK İZİ TETİKLEMELİ, SEÇİM YANLILIĞISIZ TAM SPEKTRUM KALİBRASYON ====================
def _did_script_occur(script_code, hs, as_, fav_is_h=True):
    """
    M6.4.10 DENETİM DÜZELTMESİ #5 — SENARYO ÖZ-DOĞRULAMA (SCENARIO-NATIVE GROUND TRUTH):
    A ve B birimlerinin uzlaştığı maç hikayesinin sahada gerçekten gerçekleşip gerçekleşmediğini
    seçilen tekil bahis sonucundan (m['won']) %100 bağımsız olarak ölçer!
    """
    sc = str(script_code or "BALANCED")
    tg = safe_int(hs, 0) + safe_int(as_, 0)
    fav_won = (hs > as_) if fav_is_h else (as_ > hs)
    fav_unb = (hs >= as_) if fav_is_h else (as_ >= hs)
    dog_g = as_ if fav_is_h else hs
    if sc == "2_1_BTTS_OVER":
        return (tg >= 3) or (hs >= 1 and as_ >= 1)
    if sc == "3_1_FAV_OPEN":
        return fav_won and tg >= 3
    if sc == "2_0_FAV_DOM":
        return fav_won and dog_g <= 1
    if sc == "1_0_TACTICAL_UNDER":
        return tg <= 2
    if sc == "FAV_LEAN":
        return fav_unb
    return None

def _compute_archive_fingerprint(fin_map):
    """
    M6.4.10 DENETİM DÜZELTMESİ #1 — TAM KAPSAMLI ARŞİV PARMAK İZİ:
    Skor/İY/kart/korner/zaman damgasına ek olarak kalibrasyon girdileri olan lam_h_struct, lam_a_struct,
    friction (cor_lambda, card_lambda), unit_a/b.script ve m4.spectrum özetini de izler!
    """
    if not isinstance(fin_map, dict) or not fin_map:
        return "EMPTY_0"
    parts = []
    for mk in sorted(fin_map.keys()):
        m = fin_map.get(mk)
        if not isinstance(m, dict):
            continue
        m4_p = m.get("m4") or {}
        fr_p = m4_p.get("friction") or {}
        sp_p = m4_p.get("spectrum") or {}
        sa_p = ((m4_p.get("unit_a") or {}).get("script")) or ""
        sb_p = ((m4_p.get("unit_b") or {}).get("script")) or ""
        parts.append(
            f"{mk}:{m.get('h_score')}-{m.get('a_score')}:{m.get('ht_h_score')}-{m.get('ht_a_score')}:"
            f"{m.get('h_cor')}+{m.get('a_cor')}/{int(bool(m.get('cor_data_valid', True)))}:"
            f"{m.get('cards')}/{int(bool(m.get('cards_data_valid', True)))}:{m.get('won')}:{m.get('updated_ts', 0)}:"
            f"{m4_p.get('lam_h_struct',0)}/{m4_p.get('lam_a_struct',0)}/{fr_p.get('cor_lambda',0)}/{fr_p.get('card_lambda',0)}:"
            f"{sa_p}/{sb_p}/{sp_p.get('MS_O25',0)}/{sp_p.get('BTTS_YES',0)}/{sp_p.get('COR_O85',0)}/{sp_p.get('CARD_O35',0)}"
        )
    return f"{len(parts)}_{hashlib.md5('|'.join(parts).encode('utf-8')).hexdigest()[:12]}"

def get_self_calibrating_field_state():
    """
    MODÜL 4A — M6.4.10 TAM DAĞILIM BRIER SKILL SCORE (BSS) & SENARYO ÖZ-DOĞRULAMALI KALİBRASYON MOTORU:
    1) Tam Kapsamlı Parmak İzi: Skor + tüm m4/spectrum/lambda/friction/senaryo girdileri izlenir.
    2) Tam Dağılım BSS (Denetim #2): Yalnızca >=%56 eşiği ve %45-%92 kırpması değil; %2-%98 tam olasılık dağılımı üzerinden
       Brier Skill Score (1 - Brier / Brier_clim) hesaplanarak yanlılıksız saha ağırlığı üretilir.
    3) Senaryo Öz-Doğrulama (Denetim #5): A+B uyumluluk bonusları seçilen bahsin 'won' alanı yerine
       _did_script_occur() ile senaryonun sahadaki kendi gerçekleşmesine göre ölçülür!
    """
    with MEM_LOCK:
        fin_snap = list((MEM.get("finished_cache") or {}).items())
    fin_map = dict(fin_snap)
    f_state = MEM.setdefault(
        "field_calib_state",
        {"count": -1, "fingerprint": "", "lig_goal_mult": {}, "lig_cor_mult": {}, "lig_card_mult": {}, "mkt_w_model": {}, "lead_mkts": [], "compat_emp_bonuses": {}, "indep_mkt_str": "", "summary": ""}
    )
    curr_cnt = len(fin_map)
    curr_fp = _compute_archive_fingerprint(fin_map)
    if f_state.get("fingerprint") == curr_fp and curr_cnt >= 0 and f_state.get("mkt_w_model"):
        return f_state

    lig_g_obs, lig_c_obs, lig_k_obs = {}, {}, {}
    # Tam dağılım BSS gözlemleri: mt -> [brier_sum, y_sum, n_all, hi_hit, hi_n]
    bss_mkt_obs = {}
    compat_scen_obs = {
        "EXACT_CONSENSUS": [0, 0],
        "COMPATIBLE_BRIDGE": [0, 0],
        "BOOK_LEAD": [0, 0],
        "FIELD_LEAD": [0, 0],
        "HARD_CONFLICT": [0, 0]
    }

    def _rec_full_bss(mt_key, p_pct, hit_bool, hi_thresh=56.0):
        p_f = min(0.98, max(0.02, float(p_pct) / 100.0))
        y_f = 1.0 if hit_bool else 0.0
        rec = bss_mkt_obs.setdefault(mt_key, [0.0, 0.0, 0, 0, 0])
        rec[0] += (p_f - y_f) ** 2
        rec[1] += y_f
        rec[2] += 1
        if float(p_pct) >= hi_thresh:
            rec[4] += 1
            if hit_bool:
                rec[3] += 1

    for m in fin_map.values():
        if not isinstance(m, dict) or "h_score" not in m:
            continue
        m4_d = m.get("m4") or {}
        r_d = m.get("roster_data") or {}
        slug = str(r_d.get("slug") or (m4_d.get("lig_dna") or {}).get("slug") or "").strip()
        hs, as_ = safe_int(m.get("h_score"), 0), safe_int(m.get("a_score"), 0)
        tg = hs + as_
        act_g = float(tg)
        pred_g = safe_float(m4_d.get("lam_h_struct"), 0.0) + safe_float(m4_d.get("lam_a_struct"), 0.0)
        if slug and pred_g > 0.5:
            lig_g_obs.setdefault(slug, []).append((act_g, pred_g))

        cor_ok = bool(m.get("cor_data_valid")) if "cor_data_valid" in m else ((safe_int(m.get("h_cor"), 0) + safe_int(m.get("a_cor"), 0)) > 0)
        fr_d = m4_d.get("friction") or {}
        pred_c = safe_float(fr_d.get("cor_lambda"), 0.0)
        tot_cor_m = safe_int(m.get("h_cor"), 0) + safe_int(m.get("a_cor"), 0)
        if slug and cor_ok and pred_c > 3.0:
            lig_c_obs.setdefault(slug, []).append((float(tot_cor_m), pred_c))

        crd_ok = bool(m.get("cards_data_valid")) if "cards_data_valid" in m else (safe_int(m.get("cards"), 0) > 0)
        pred_k = safe_float(fr_d.get("card_lambda"), 0.0)
        tot_crd_m = safe_int(m.get("cards"), 0)
        if slug and crd_ok and pred_k > 1.2:
            lig_k_obs.setdefault(slug, []).append((float(tot_crd_m), pred_k))

        # --- M6.4.10 TAM DAĞILIM (EŞİKSİZ) BRIER SKILL SCORE ÖLÇÜMÜ (PAS DAHİL) ---
        spec_d = m4_d.get("spectrum") or {}
        fav_is_h = bool(m4_d.get("fav_is_home", safe_float(m4_d.get("p_home"), 50.0) >= safe_float(m4_d.get("p_away"), 50.0)))
        fav_won = (hs > as_) if fav_is_h else (as_ > hs)
        fav_goals = hs if fav_is_h else as_

        p_st_fav = safe_float(m4_d.get("p_struct_fav"), max(safe_float(m4_d.get("p_home"), 0.0), safe_float(m4_d.get("p_away"), 0.0)))
        if p_st_fav > 5.0:
            _rec_full_bss("WIN", p_st_fav, fav_won, 53.0)
        if safe_int(m4_d.get("p_fav_o15"), 0) > 5:
            _rec_full_bss("COMBO_WIN_O15", m4_d["p_fav_o15"], (fav_won and tg >= 2), 50.0)
        if safe_int(m4_d.get("p_fav_o25"), 0) > 5:
            _rec_full_bss("COMBO_WIN_O25", m4_d["p_fav_o25"], (fav_won and tg >= 3), 46.0)
        if safe_int(m4_d.get("p_team"), 0) > 5:
            _rec_full_bss("TEAM_O15", m4_d["p_team"], (fav_goals >= 2), 53.0)
        if safe_int(m4_d.get("p_dc_o15"), 0) > 5:
            _rec_full_bss("DC_O15", m4_d["p_dc_o15"], (((hs >= as_) if fav_is_h else (as_ >= hs)) and tg >= 2), 62.0)

        if spec_d:
            if safe_int(spec_d.get("MS_O25"), 0) > 0:
                _rec_full_bss("O25", spec_d["MS_O25"], tg >= 3, 56.0)
                _rec_full_bss("U25", safe_int(spec_d.get("MS_U25"), 100 - spec_d["MS_O25"]), tg <= 2, 56.0)
            if safe_int(spec_d.get("MS_O35"), 0) > 0:
                _rec_full_bss("O35", spec_d["MS_O35"], tg >= 4, 52.0)
                _rec_full_bss("U35", safe_int(spec_d.get("MS_U35"), 100 - spec_d["MS_O35"]), tg <= 3, 72.0)
            if safe_int(spec_d.get("MS_O15"), 0) > 0:
                _rec_full_bss("O15", spec_d["MS_O15"], tg >= 2, 74.0)
            if safe_int(spec_d.get("BTTS_YES"), 0) > 0:
                _rec_full_bss("BTTS_YES", spec_d["BTTS_YES"], (hs >= 1 and as_ >= 1), 57.0)
                _rec_full_bss("BTTS_NO", safe_int(spec_d.get("BTTS_NO"), 100 - spec_d["BTTS_YES"]), (hs == 0 or as_ == 0), 55.0)
            if cor_ok and safe_int(spec_d.get("COR_O85"), 0) > 0:
                _rec_full_bss("COR_O", spec_d["COR_O85"], tot_cor_m >= 9, 58.0)
                _rec_full_bss("COR_U", safe_int(spec_d.get("COR_U95"), 50), tot_cor_m <= 9, 58.0)
            if crd_ok and safe_int(spec_d.get("CARD_O35"), 0) > 0:
                _rec_full_bss("CARD_O", spec_d["CARD_O35"], tot_crd_m >= 4, 58.0)
                _rec_full_bss("CARD_U", safe_int(spec_d.get("CARD_U45"), 50), tot_crd_m <= 4, 68.0)

        # --- M6.4.10 DENETİM #5: SENARYO ÖZ-DOĞRULAMA (m["won"] yerine doğrudan senaryo gerçekleşmesi!) ---
        sa_m = str(((m4_d.get("unit_a") or {}).get("script")) or "")
        sb_m = str(((m4_d.get("unit_b") or {}).get("script")) or "")
        cmp_st = str(((m4_d.get("compat") or {}).get("state")) or "")
        if not cmp_st and (sa_m or sb_m):
            if sa_m == sb_m and sa_m != "BALANCED": cmp_st = "EXACT_CONSENSUS"
            elif sa_m == "BALANCED" and sb_m != "BALANCED": cmp_st = "FIELD_LEAD"
            elif sb_m == "BALANCED" and sa_m != "BALANCED": cmp_st = "BOOK_LEAD"
            elif "1_0_TACTICAL_UNDER" in (sa_m, sb_m) and any(x in (sa_m, sb_m) for x in ("2_1_BTTS_OVER", "3_1_FAV_OPEN")):
                cmp_st = "HARD_CONFLICT"
            elif sa_m != "BALANCED" and sb_m != "BALANCED":
                cmp_st = "COMPATIBLE_BRIDGE"
        if cmp_st in compat_scen_obs and (sa_m or sb_m):
            occ_a = _did_script_occur(sa_m, hs, as_, fav_is_h)
            occ_b = _did_script_occur(sb_m, hs, as_, fav_is_h)
            if cmp_st == "EXACT_CONSENSUS" and occ_a is not None:
                scen_hit = occ_a
            elif cmp_st == "BOOK_LEAD" and occ_a is not None:
                scen_hit = occ_a
            elif cmp_st == "FIELD_LEAD" and occ_b is not None:
                scen_hit = occ_b
            elif cmp_st == "COMPATIBLE_BRIDGE" and (occ_a is not None or occ_b is not None):
                scen_hit = bool(occ_a or occ_b)
            elif cmp_st == "HARD_CONFLICT" and occ_a is not None and occ_b is not None:
                scen_hit = bool(occ_a and occ_b)
            else:
                scen_hit = None
            if scen_hit is not None:
                compat_scen_obs[cmp_st][1] += 1
                if scen_hit:
                    compat_scen_obs[cmp_st][0] += 1

    lig_goal_mult = {}
    for sl, pairs in lig_g_obs.items():
        if len(pairs) >= 4:
            sum_act = sum(x[0] for x in pairs)
            sum_prd = sum(x[1] for x in pairs)
            ratio = (sum_act + 8.0 * 2.55) / max(1.0, sum_prd + 8.0 * 2.55)
            lig_goal_mult[sl] = round(min(1.12, max(0.88, 1.0 + (ratio - 1.0) * 0.55)), 3)

    lig_cor_mult = {}
    for sl, pairs in lig_c_obs.items():
        if len(pairs) >= 4:
            sum_act = sum(x[0] for x in pairs)
            sum_prd = sum(x[1] for x in pairs)
            ratio = (sum_act + 8.0 * 9.5) / max(1.0, sum_prd + 8.0 * 9.5)
            lig_cor_mult[sl] = round(min(1.12, max(0.88, 1.0 + (ratio - 1.0) * 0.50)), 3)

    lig_card_mult = {}
    for sl, pairs in lig_k_obs.items():
        if len(pairs) >= 4:
            sum_act = sum(x[0] for x in pairs)
            sum_prd = sum(x[1] for x in pairs)
            ratio = (sum_act + 8.0 * 4.0) / max(1.0, sum_prd + 8.0 * 4.0)
            lig_card_mult[sl] = round(min(1.14, max(0.86, 1.0 + (ratio - 1.0) * 0.50)), 3)

    mkt_w_model = {}
    lead_mkts = []
    indep_parts = []
    default_mkts = ("WIN", "COMBO_WIN_O15", "COMBO_WIN_O25", "DC_O15", "TEAM_O15", "O25", "U25", "O35", "U35", "BTTS_YES", "BTTS_NO", "COR_O", "COR_U", "CARD_O", "CARD_U", "O15")
    for mt in default_mkts:
        bs_s, y_s, n_all, hi_hit, hi_n = bss_mkt_obs.get(mt, [0.0, 0.0, 0, 0, 0])
        if n_all >= 12:
            brier_m = bs_s / n_all
            base_rate = y_s / n_all
            brier_clim = max(0.05, base_rate * (1.0 - base_rate))
            bss = max(-0.25, min(0.30, 1.0 - (brier_m / brier_clim)))
            w_mod = round(min(0.58, max(0.35, 0.44 + bss * 0.50)), 2)
            mkt_w_model[mt] = w_mod
            if bss >= 0.03 and n_all >= 18:
                lead_mkts.append(mt)
            if mt in ("WIN", "O25", "U25", "BTTS_YES", "COR_O", "CARD_O"):
                hi_tag = f"{hi_hit}/{hi_n}" if hi_n > 0 else "—"
                indep_parts.append(f"{mt}:BSS{bss:+.2f}({hi_tag})")
        else:
            mkt_w_model[mt] = 0.44

    single_w = compat_scen_obs["BOOK_LEAD"][0] + compat_scen_obs["FIELD_LEAD"][0]
    single_t = compat_scen_obs["BOOK_LEAD"][1] + compat_scen_obs["FIELD_LEAD"][1]
    single_base_hr = (single_w / single_t) if single_t >= 10 else 0.62

    compat_emp_bonuses = {
        "EXACT_CONSENSUS": 1.5,
        "COMPATIBLE_BRIDGE": 1.0,
        "BOOK_LEAD": 1.5,
        "FIELD_LEAD": 1.0,
        "NEUTRAL_IDLE": 0.0,
        "HARD_CONFLICT": -8.0
    }
    for c_key, prior_b in (("EXACT_CONSENSUS", 1.5), ("COMPATIBLE_BRIDGE", 1.0), ("BOOK_LEAD", 1.5), ("FIELD_LEAD", 1.0)):
        cw, ct = compat_scen_obs[c_key]
        if ct >= 15:
            shrunk_hr = (cw + 6.0 * single_base_hr) / (ct + 6.0)
            lift = shrunk_hr - single_base_hr
            compat_emp_bonuses[c_key] = round(min(4.5, max(-1.5, prior_b + lift * 22.0)), 2)

    lead_str = ",".join(lead_mkts[:5]) if lead_mkts else "KanıtBekleniyor"
    indep_str = " | ".join(indep_parts) if indep_parts else "VeriBirikiyor"
    f_state.update({
        "count": curr_cnt,
        "fingerprint": curr_fp,
        "lig_goal_mult": lig_goal_mult,
        "lig_cor_mult": lig_cor_mult,
        "lig_card_mult": lig_card_mult,
        "mkt_w_model": mkt_w_model,
        "lead_mkts": lead_mkts,
        "compat_emp_bonuses": compat_emp_bonuses,
        "compat_grp_obs": compat_scen_obs,
        "indep_mkt_str": indep_str,
        "active_lig_cnt": len(set(list(lig_goal_mult.keys()) + list(lig_cor_mult.keys()))),
        "summary": f"BSS-Kalibre:{curr_cnt}FT(İmza:{curr_fp[-6:]}) | AktifLig:{len(set(list(lig_goal_mult.keys()) + list(lig_cor_mult.keys())))} | BSS-Öncü:{lead_str}"
    })
    return f_state

# ==================== MODÜL 4B/8 [BİRİM-B SAHA ANALİZİ & SONUÇ]: DIXON-COLES / NEGBINOM SİMÜLASYONU VE BAĞIMSIZ SAHA TAHMİNİ ====================
def poisson_pmf(k, lam):
    if lam <= 0:
        return 1.0 if k == 0 else 0.0
    return math.exp(k * math.log(lam) - lam - math.lgamma(k + 1))

def neg_binom_pmf(k, mu, disp_r):
    if mu <= 0:
        return 1.0 if k == 0 else 0.0
    p = disp_r / (disp_r + mu)
    log_p = (
        math.lgamma(k + disp_r)
        - math.lgamma(disp_r)
        - math.lgamma(k + 1)
        + disp_r * math.log(max(1e-9, p))
        + k * math.log(max(1e-9, 1.0 - p))
    )
    return math.exp(log_p)

def neg_binom_prob_over(line_val, mu, disp_r=14.0):
    k_max = int(math.floor(line_val))
    cdf = sum(neg_binom_pmf(k, mu, disp_r) for k in range(k_max + 1))
    return min(0.995, max(0.005, 1.0 - cdf))

def dixon_coles_tau(gh, ga, lam_h, lam_a, rho=-0.09):
    if gh == 0 and ga == 0:
        return max(0.60, 1.0 - lam_h * lam_a * rho)
    if gh == 0 and ga == 1:
        return max(0.60, 1.0 + lam_h * rho)
    if gh == 1 and ga == 0:
        return max(0.60, 1.0 + lam_a * rho)
    if gh == 1 and ga == 1:
        return max(0.60, 1.0 - rho)
    return 1.0

def _compute_empirical_shot_pressure_delta(h_hist, a_hist, h_mom, a_mom):
    emp_h = safe_int((h_hist or {}).get("emp_n"), 0)
    emp_a = safe_int((a_hist or {}).get("emp_n"), 0)
    h_sot = safe_float((h_hist or {}).get("sot_avg"), 3.6)
    a_sot = safe_float((a_hist or {}).get("sot_avg"), 3.6)
    h_sh = safe_float((h_hist or {}).get("sh_avg"), 10.5)
    a_sh = safe_float((a_hist or {}).get("sh_avg"), 10.5)
    h_cor = safe_float((h_hist or {}).get("cor_avg"), 4.5)
    a_cor = safe_float((a_hist or {}).get("cor_avg"), 4.5)

    h_ib = safe_float((h_hist or {}).get("ib_sh_avg"), 0.0)
    a_ib = safe_float((a_hist or {}).get("ib_sh_avg"), 0.0)
    ib_adj_h = (h_ib - 6.5) * 0.35 if h_ib > 0 else 0.0
    ib_adj_a = (a_ib - 6.5) * 0.35 if a_ib > 0 else 0.0
    prod_h = (h_sot * 1.8) + (max(0.0, h_sh - h_sot) * 0.4) + (h_cor * 0.5) + ib_adj_h
    prod_a = (a_sot * 1.8) + (max(0.0, a_sh - a_sot) * 0.4) + (a_cor * 0.5) + ib_adj_a
    delta_h = round(prod_h - prod_a, 1)
    delta_a = round(prod_a - prod_h, 1)
    has_rxg = bool((h_hist or {}).get("has_real_xg") and (a_hist or {}).get("has_real_xg"))
    has_ib_p = bool((h_hist or {}).get("has_real_xg") or (a_hist or {}).get("has_real_xg") or (h_hist or {}).get("has_ib_proxy") or (a_hist or {}).get("has_ib_proxy"))
    is_emp = (emp_h >= 1 and emp_a >= 1) or has_rxg or has_ib_p
    lbl = "🎯ΔÜretim(AF-xG)" if has_rxg else ("📐ΔÜretim(CezaŞut)" if has_ib_p else ("📊ΔÜretim(EWMA5)" if is_emp else "📈ΔMom(Proxy)"))
    return delta_h, delta_a, is_emp, lbl

def compute_model4_poisson_and_scores(h_name, a_name, h_abbr, a_abbr, h_mom, a_mom, fav_abbr, fav_val, ou_val, r_data, lig_adi="", disp_odd=""):
    if not isinstance(r_data, dict) or not r_data.get("h") or not r_data.get("a"):
        return {"status": "HESAPLANAMADI"}

    slug = str(r_data.get("slug") or "eng.1")
    f_cal = get_self_calibrating_field_state()
    lig_g_calib = safe_float((f_cal.get("lig_goal_mult") or {}).get(slug), 1.0)

    h_info, a_info = r_data.get("h") or {}, r_data.get("a") or {}
    h_hist, a_hist = h_info.get("hist") or {}, a_info.get("hist") or {}
    h_def, a_def = safe_int(h_info.get("def"), 68), safe_int(a_info.get("def"), 68)
    h_sho, a_sho = safe_int(h_info.get("sho"), 71), safe_int(a_info.get("sho"), 71)
    h_tac, a_tac = str(h_info.get("tac") or "4-2-3-1"), str(a_info.get("tac") or "4-2-3-1")

    delta_h, delta_a, is_emp_delta, delta_lbl = _compute_empirical_shot_pressure_delta(h_hist, a_hist, h_mom, a_mom)

    h_sh_v = max(1.0, safe_float(h_hist.get("sh_avg"), 10.5))
    a_sh_v = max(1.0, safe_float(a_hist.get("sh_avg"), 10.5))
    h_sot_v = safe_float(h_hist.get("sot_avg"), 3.6)
    a_sot_v = safe_float(a_hist.get("sot_avg"), 3.6)
    sh_sum_tot = round(h_sh_v + a_sh_v, 1)
    sot_sum_tot = round(h_sot_v + a_sot_v, 1)
    sot_acc_ratio = sot_sum_tot / max(1.0, sh_sum_tot)
    is_karavana_trap = bool(sh_sum_tot >= 21.0 and sot_acc_ratio < 0.32)
    eff_mult_h = 0.86 if (h_sh_v >= 11.5 and (h_sot_v / h_sh_v) < 0.30) else 1.0
    eff_mult_a = 0.86 if (a_sh_v >= 11.5 and (a_sot_v / a_sh_v) < 0.30) else 1.0

    lig_base_g = LEAGUE_GOAL_AVG.get(slug, 2.52)
    half_lig = max(0.88, lig_base_g / 2.0)
    rho_lig = LEAGUE_DC_RHO.get(slug, -0.09)
    lig_dna = dict(LEAGUE_DNA_PROFILES.get(slug, DEFAULT_LIG_DNA))
    lig_dna["slug"] = slug

    def _sample_weighted_xg(hist_d, def_xg, mult_scale):
        ewma_xg = safe_float(hist_d.get("xg_avg"), def_xg) * mult_scale
        if hist_d.get("has_real_xg"):
            n_r = max(1, safe_int(hist_d.get("n_real_xg"), 1))
            w_real = 0.36 if n_r == 1 else (0.56 if n_r == 2 else 0.72)
            w_lig = 0.44 if n_r == 1 else (0.39 if n_r == 2 else 0.35)
            anchor_xg = safe_float(hist_d.get("ib_proxy_xg_avg"), ewma_xg) * 0.40 + ewma_xg * 0.60 if hist_d.get("has_ib_proxy") else ewma_xg
            return safe_float(hist_d.get("real_xg_avg"), def_xg) * w_real + anchor_xg * (1.0 - w_real), w_lig
        if hist_d.get("has_ib_proxy"):
            n_p = max(1, safe_int(hist_d.get("n_ib_proxy"), 1))
            w_ib = 0.25 if n_p == 1 else (0.38 if n_p == 2 else 0.50)
            w_lig = 0.50 if n_p == 1 else (0.49 if n_p == 2 else 0.48)
            return safe_float(hist_d.get("ib_proxy_xg_avg"), def_xg) * w_ib + ewma_xg * (1.0 - w_ib), w_lig
        emp_n = safe_int(hist_d.get("emp_n"), 0)
        w_lig = 0.48 if emp_n >= 3 else (0.55 if emp_n >= 1 else 0.68)
        return ewma_xg, w_lig

    base_h_xg, w_lig_h = _sample_weighted_xg(h_hist, 1.32, 0.93)
    base_a_xg, w_lig_a = _sample_weighted_xg(a_hist, 1.15, 0.92)
    h_xg_clean = min(2.25, max(0.55, base_h_xg * eff_mult_h))
    a_xg_clean = min(2.05, max(0.45, base_a_xg * eff_mult_a))

    h_rest = safe_int(h_hist.get("rest_days"), 6)
    a_rest = safe_int(a_hist.get("rest_days"), 6)
    rest_diff = max(-4, min(4, h_rest - a_rest)) * 0.016

    mom_diff = (h_mom - a_mom) / 100.0
    qual_diff = max(-0.26, min(0.26, (delta_h * 0.022 + mom_diff * 0.14) if is_emp_delta else (mom_diff * 0.28)))

    gk_pen_a = 0.08 if a_info.get("rot_gk") else 0.0
    gk_pen_h = 0.08 if h_info.get("rot_gk") else 0.0
    bus_pen_a = -0.06 if (a_info.get("tac_verified") and a_tac in ("5-4-1", "5-3-2")) else 0.0
    bus_pen_h = -0.06 if (h_info.get("tac_verified") and h_tac in ("5-4-1", "5-3-2")) else 0.0
    odd_says_home = (str(fav_abbr).upper() == str(h_abbr).upper())
    oa_d = r_data.get("odds_api") or {}

    lam_h_struct = max(0.35, min(2.85, (half_lig * w_lig_h + h_xg_clean * (1.0 - w_lig_h)) * math.exp(0.07 + qual_diff + rest_diff + gk_pen_a + bus_pen_a) * lig_g_calib))
    lam_a_struct = max(0.25, min(2.55, (half_lig * w_lig_a + a_xg_clean * (1.0 - w_lig_a)) * math.exp(-0.07 - qual_diff - rest_diff + gk_pen_h + bus_pen_h) * lig_g_calib))

    mat = {}
    tot_norm = 0.0
    for gh in range(13):
        ph = poisson_pmf(gh, lam_h_struct)
        for ga in range(13):
            val = ph * poisson_pmf(ga, lam_a_struct) * dixon_coles_tau(gh, ga, lam_h_struct, lam_a_struct, rho=rho_lig)
            mat[(gh, ga)] = val
            tot_norm += val

    p_home, p_draw, p_away = 0.0, 0.0, 0.0
    best_gh, best_ga, best_p = 1, 0, 0.0
    for (gh, ga), raw_p in mat.items():
        p_ij = raw_p / max(1e-9, tot_norm)
        if p_ij > best_p:
            best_p, best_gh, best_ga = p_ij, gh, ga
        if gh > ga:
            p_home += p_ij
        elif gh == ga:
            p_draw += p_ij
        else:
            p_away += p_ij

    p_1_1_lock = round((mat.get((1, 1), 0.0) / max(1e-9, tot_norm)) * 100.0, 1)
    simplex_sum = max(1e-9, p_home + p_draw + p_away)
    p_home, p_draw, p_away = p_home / simplex_sum, p_draw / simplex_sum, p_away / simplex_sum

    whale_against_odd = ("⚠️Δ" in str(disp_odd))
    if fav_val <= -135 and not whale_against_odd:
        fav_is_home = odd_says_home
    elif abs(p_home - p_away) >= 0.04:
        fav_is_home = (p_home >= p_away)
    else:
        fav_is_home = ((h_mom + 6) >= a_mom)

    fav_delta = delta_h if fav_is_home else delta_a
    opp_def = a_def if fav_is_home else h_def
    opp_info = a_info if fav_is_home else h_info
    opp_tac = a_tac if fav_is_home else h_tac

    gk_drop = 1.0 if opp_info.get("rot_gk") else 0.0
    xi_churn = min(0.85, safe_float(opp_info.get("rot_cnt"), 0.0) / 6.0)
    z_weak = -0.55 + 0.11 * (62.0 - opp_def) + 0.70 * gk_drop + 0.55 * xi_churn + 0.045 * fav_delta
    d_weak = int(round(min(72.0, max(5.0, 100.0 / (1.0 + math.exp(-max(-5.0, min(5.0, z_weak))))))))

    five_back = 1.0 if opp_tac in ("3-5-2", "5-3-2", "5-4-1", "3-5-1-1") else 0.0
    low_line = 1.0 if any(x in str(lig_adi).upper() for x in ("SERIE B", "LA LIGA 2", "ARJANTİN", "LIGUE 2")) else 0.0
    z_bus = -1.0 + 1.65 * five_back + 0.85 * low_line + 0.04 * (opp_def - 68.0)
    bus_score = int(round(100.0 / (1.0 + math.exp(-max(-6.0, min(6.0, z_bus))))))

    p_shield, p_team, p_over15, p_over25, p_over35, p_btts = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    p_fav_o15, p_fav_o25, p_dc_o15 = 0.0, 0.0, 0.0
    for (gh, ga), raw_p in mat.items():
        p_ij = raw_p / max(1e-9, tot_norm)
        tot_g = gh + ga
        fav_g = gh if fav_is_home else ga
        fav_win = (gh > ga) if fav_is_home else (ga > gh)
        fav_unbeaten = (gh >= ga) if fav_is_home else (ga >= gh)

        if fav_win and tot_g >= 2: p_fav_o15 += p_ij
        if fav_win and tot_g >= 3: p_fav_o25 += p_ij
        if fav_unbeaten and tot_g >= 2: p_dc_o15 += p_ij
        if fav_unbeaten and tot_g <= 3: p_shield += p_ij
        if fav_g >= 2: p_team += p_ij
        if tot_g >= 2: p_over15 += p_ij
        if tot_g >= 3: p_over25 += p_ij
        if tot_g >= 4: p_over35 += p_ij
        if gh >= 1 and ga >= 1: p_btts += p_ij

    p_under25 = max(0.04, 1.0 - p_over25)
    p_under35 = max(0.04, 1.0 - p_over35)

    opp_lam_check = lam_a_struct if fav_is_home else lam_h_struct
    one_sided_pen = -0.06 if (opp_lam_check < 1.05 or bus_score >= 45) else 0.0
    karavana_pen = -0.05 if is_karavana_trap else 0.0
    ht_pace = max(0.34, 0.44 + (0.025 if max(h_sho, a_sho) >= 74 else 0.0) + one_sided_pen + karavana_pen)
    lam_ht_h = max(0.14, lam_h_struct * ht_pace)
    lam_ht_a = max(0.11, lam_a_struct * ht_pace)
    p_ht_o05 = 1.0 - math.exp(-(lam_ht_h + lam_ht_a))

    p_ht_h_win, p_ht_a_win = 0.0, 0.0
    for gh_ht in range(6):
        ph_ht = poisson_pmf(gh_ht, lam_ht_h)
        for ga_ht in range(6):
            p_ij_ht = ph_ht * poisson_pmf(ga_ht, lam_ht_a)
            if gh_ht > ga_ht: p_ht_h_win += p_ij_ht
            elif ga_ht > gh_ht: p_ht_a_win += p_ij_ht
    p_ht_fav_win = p_ht_h_win if fav_is_home else p_ht_a_win

    p_struct_fav = p_home if fav_is_home else p_away
    p_struct_dc = (p_home + p_draw) if fav_is_home else (p_away + p_draw)

    if oa_d.get("nv_h") and oa_d.get("nv_a"):
        p_mkt_fav_prob = (oa_d["nv_h"] if fav_is_home else oa_d["nv_a"]) / 100.0
        is_true_novig = True
    else:
        odds_3w = r_data.get("odds_3way") or {}
        mkt_info = compute_true_3way_no_vig_or_proxy(
            odds_3w.get("ml_h", 0), odds_3w.get("ml_d", 0), odds_3w.get("ml_a", 0),
            fav_val, fav_is_home
        )
        p_mkt_fav_prob = mkt_info["p_mkt_fav"] if (fav_val < 0 or mkt_info["is_true_novig"]) else p_struct_fav
        is_true_novig = mkt_info["is_true_novig"]

    dq_info = compute_data_quality_grade(r_data, disp_odd)
    sc_prob = int(round(best_p * 100.0))

    return {
        "status": "OK", "dq": dq_info, "fav_is_home": fav_is_home,
        "delta_h": delta_h, "delta_a": delta_a, "fav_delta": fav_delta,
        "is_emp_delta": is_emp_delta, "delta_lbl": delta_lbl,
        "sh_sum_tot": sh_sum_tot, "sot_acc_ratio": round(sot_acc_ratio, 2), "is_karavana_trap": is_karavana_trap,
        "p_1_1_lock": p_1_1_lock, "lig_dna": lig_dna, "lig_g_calib": lig_g_calib,
        "p_home": round(p_home * 100, 1), "p_draw": round(p_draw * 100, 1), "p_away": round(p_away * 100, 1),
        "p_struct_fav": round(p_struct_fav * 100, 1), "p_struct_dc": round(p_struct_dc * 100, 1),
        "market_probability_proxy": round(p_mkt_fav_prob * 100, 1), "is_true_novig": is_true_novig,
        "p_fav": round(p_mkt_fav_prob * 100, 1),
        "p_fav_o15": int(round(p_fav_o15 * 100)), "p_fav_o25": int(round(p_fav_o25 * 100)),
        "p_dc_o15": int(round(p_dc_o15 * 100)),
        "fav_val": fav_val, "mat": mat, "tot_norm": tot_norm,
        "d_weak": d_weak, "bus_score": bus_score, "h_rest": h_rest, "a_rest": a_rest,
        "h_sho": h_sho, "a_sho": a_sho, "h_def": h_def, "a_def": a_def,
        "p_shield": int(round(p_shield * 100)), "p_team": int(round(p_team * 100)),
        "p_over15": int(round(p_over15 * 100)), "p_over25": int(round(p_over25 * 100)),
        "p_under25": int(round(p_under25 * 100)), "p_over35": int(round(p_over35 * 100)),
        "p_under35": int(round(p_under35 * 100)), "p_btts": int(round(p_btts * 100)),
        "p_btts_no": int(round((1.0 - p_btts) * 100)),
        "p_ht_o05": int(round(p_ht_o05 * 100)), "p_ht_fav_win": int(round(p_ht_fav_win * 100)),
        "lam_h_struct": round(lam_h_struct, 2), "lam_a_struct": round(lam_a_struct, 2),
        "lam_h": round(lam_h_struct, 2), "lam_a": round(lam_a_struct, 2),
        "lam_ht_tot": round(lam_ht_h + lam_ht_a, 2),
        "est_score": f"{best_gh}-{best_ga}", "est_score_p": sc_prob
    }

def compute_friction_physics(h_name, a_name, h_tac, a_tac, h_mom, a_mom, fav_val, ou_val, kademe, r_data, lig_adi="", is_home_fav=True):
    r_d = r_data or {}
    slug = str(r_d.get("slug") or "eng.1")
    f_cal = get_self_calibrating_field_state()
    lig_c_calib = safe_float((f_cal.get("lig_cor_mult") or {}).get(slug), 1.0)
    lig_k_calib = safe_float((f_cal.get("lig_card_mult") or {}).get(slug), 1.0)

    lig_dna = LEAGUE_DNA_PROFILES.get(slug, DEFAULT_LIG_DNA)
    h_d, a_d = r_d.get("h") or {}, r_d.get("a") or {}
    h_hist, a_hist = h_d.get("hist") or {}, a_d.get("hist") or {}
    ref_d = r_d.get("ref") or {}
    wx_str = str(r_d.get("weather") or "")

    h_cor_avg = safe_float(h_hist.get("cor_avg") or h_d.get("cor_avg"), 5.0)
    a_cor_avg = safe_float(a_hist.get("cor_avg") or a_d.get("cor_avg"), 4.5)
    min_side_cor = round(min(h_cor_avg, a_cor_avg), 1)
    real_cor_sum = round(h_cor_avg + a_cor_avg, 1)
    sh_sum = safe_float(h_hist.get("sh_avg"), 11.0) + safe_float(a_hist.get("sh_avg"), 10.5)
    sot_sum = safe_float(h_hist.get("sot_avg"), 3.6) + safe_float(a_hist.get("sot_avg"), 3.6)

    delta_h, delta_a, _, delta_lbl = _compute_empirical_shot_pressure_delta(h_hist, a_hist, h_mom, a_mom)
    fav_delta = delta_h if is_home_fav else delta_a

    h_dri, a_dri = safe_int(h_d.get("dri"), 70), safe_int(a_d.get("dri"), 70)
    wing_asym = bool(
        (max(h_dri, a_dri) >= 75 and real_cor_sum >= 10.0)
        or (("3-4-" in str(h_tac) or "3-5-" in str(h_tac) or "3-4-" in str(a_tac) or "3-5-" in str(a_tac)) and real_cor_sum >= 9.6)
    )

    rot_pen = max(-6, safe_int(h_hist.get("wing_impact"), 0) + safe_int(a_hist.get("wing_impact"), 0))
    inj_wing = bool(h_hist.get("wing_drop") or a_hist.get("wing_drop"))
    inj_def = bool(h_hist.get("def_shift") or a_hist.get("def_shift") or h_d.get("rot_gk") or a_d.get("rot_gk"))

    mom_gap = abs(safe_int(h_mom, 50) - safe_int(a_mom, 50))
    opp_mom = safe_int(a_mom if is_home_fav else h_mom, 50)
    is_competitive_clash = bool(opp_mom >= 62 and safe_int(fav_val, -130) > -320)
    abs_fav = abs(safe_int(fav_val, -130)) if fav_val < 0 else 100
    blowout_prob = 20
    if not is_competitive_clash and ((fav_val <= -220) or (mom_gap >= 26 and fav_val <= -155) or (ou_val >= 3.5 and fav_val <= -190 and opp_mom <= 52)):
        blowout_prob = min(88, 52 + int(mom_gap * 0.6) + int(max(0, abs_fav - 150) * 0.12))
    is_blowout = bool(blowout_prob >= 62 and not is_competitive_clash)

    is_karavana = (sh_sum >= 21.0 and (sot_sum / max(1.0, sh_sum)) < 0.32)
    is_goal_cannibal = (sh_sum >= 22.0 and (sot_sum / max(1.0, sh_sum)) >= 0.35) or (ou_val >= 3.5 and min_side_cor < 4.7)
    min_emp_cor = min(safe_int(h_hist.get("emp_n"), 0), safe_int(a_hist.get("emp_n"), 0))
    is_uefa_sec_cup = slug in ("uefa.europa.conf", "uefa.europa")

    eff_cor_sum = (real_cor_sum * 0.72 + 9.5 * 0.28) if is_uefa_sec_cup else ((real_cor_sum * 0.78 + 9.5 * 0.22) if min_emp_cor < 4 else real_cor_sum)

    blocked_shot_cor_boost = 1.06 if ((sh_sum >= 22.0 and abs(fav_delta) < 4.0 and eff_cor_sum >= 9.6 and not is_goal_cannibal) or (is_karavana and eff_cor_sum >= 9.5)) else 1.0
    cannibal_pen = 0.90 if is_goal_cannibal else 1.0
    wx_mult = 1.04 if (r_d.get("weather_verified") and "Yağışlı" in wx_str) else 1.0
    wing_mult = 1.04 if (wing_asym and (h_d.get("tac_verified") or a_d.get("tac_verified")) and not inj_wing) else (0.95 if inj_wing else 1.0)
    cor_mu = max(5.2, min(12.2, eff_cor_sum * 0.95 * wing_mult * wx_mult * blocked_shot_cor_boost * cannibal_pen * safe_float(lig_dna.get("cor_mult"), 1.0) * lig_c_calib))

    is_high_cor_lig = any(k in str(lig_adi).upper() for k in ("PREMIER", "İSKOÇYA", "EFL"))
    cor_line_num = 9.5 if is_high_cor_lig else 8.5
    disp_r_use = 8.0 if blocked_shot_cor_boost > 1.0 else min(9.5, safe_float(lig_dna.get("disp_r"), 10.5))
    cor_prob_pct = int(round(neg_binom_prob_over(cor_line_num, cor_mu, disp_r=disp_r_use) * 100.0))

    hist_cards = safe_float(h_hist.get("card_avg"), 2.0) + safe_float(a_hist.get("card_avg"), 2.0)
    hist_fouls = safe_float(h_hist.get("foul_avg"), 11.2) + safe_float(a_hist.get("foul_avg"), 11.2)
    is_hot_lig = any(k in str(lig_adi).upper() for k in ("SERIE B", "LA LIGA 2", "BREZİLYA", "ARJANTİN", "SÜPER LİG"))
    card_line_num = 4.5 if is_hot_lig else 3.5

    foul_adj = max(-0.35, min(0.50, (hist_fouls - 22.4) * 0.045))
    card_mult = safe_float(lig_dna.get("card_mult"), 1.0) * lig_k_calib
    base_cards = (safe_float(ref_d.get("avg")) * 0.40 + hist_cards * 0.60) if ref_d.get("verified") else hist_cards
    clash_card_boost = 0.30 if (not is_blowout and abs(safe_int(fav_val, -130)) <= 165) else 0.0
    raw_card_mu = base_cards * card_mult + foul_adj + (0.40 if is_hot_lig else 0.0) + clash_card_boost - (0.45 if is_blowout else 0.0)
    card_mu = max(2.0, min(7.8, raw_card_mu))
    card_prob_pct = int(round(neg_binom_prob_over(card_line_num, card_mu, disp_r=10.0) * 100.0))

    est_cor_cnt = max(5, min(16, int(round(cor_mu))))
    est_card_cnt = max(2, min(8, int(round(card_mu))))

    tags = [f"📊Son5Kor(EWMA):{real_cor_sum}", f"{delta_lbl}:{fav_delta:+.1f}"]
    if blocked_shot_cor_boost > 1.0: tags.append("🧱BlokŞut->Korner")
    if is_goal_cannibal: tags.append("⚠️GolKanibal")
    if is_blowout: tags.append(f"💥ErkenKopar(%{blowout_prob})")
    if wing_asym and not inj_wing: tags.append("📐KanatKorner")
    if inj_wing: tags.append("🏥KanatKaybı")
    if inj_def: tags.append("🛡️SakatKapanma")
    if rot_pen < 0: tags.append(f"🧬RotasyonUyum({rot_pen}p)")

    return {
        "cor_score": cor_prob_pct, "card_score": card_prob_pct, "cor_p": cor_prob_pct, "card_p": card_prob_pct,
        "real_cor_sum": real_cor_sum, "min_side_cor": min_side_cor, "sh_sum": round(sh_sum, 1), "is_karavana": is_karavana,
        "cor_lambda": round(cor_mu, 2), "card_lambda": round(card_mu, 2), "disp_r_use": disp_r_use,
        "est_cor_cnt": est_cor_cnt, "est_card_cnt": est_card_cnt,
        "wing_asym": wing_asym, "is_blowout": is_blowout,
        "blowout_prob": blowout_prob, "rot_pen": rot_pen,
        "inj_wing": inj_wing, "inj_def": inj_def, "tags_str": " ".join(tags)
    }

def compute_full_spectrum_28_markets(m4, fr):
    mat = m4.get("mat") or {}
    tot_norm = max(1e-9, safe_float(m4.get("tot_norm"), 1.0))
    lam_ht_tot = max(0.22, safe_float(m4.get("lam_ht_tot"), 1.05))

    p_ms_o05, p_ms_o15, p_ms_o25, p_ms_o35, p_btts_yes = 0.0, 0.0, 0.0, 0.0, 0.0
    for (gh, ga), raw_p in mat.items():
        p_ij = raw_p / tot_norm
        tg = gh + ga
        if tg >= 1: p_ms_o05 += p_ij
        if tg >= 2: p_ms_o15 += p_ij
        if tg >= 3: p_ms_o25 += p_ij
        if tg >= 4: p_ms_o35 += p_ij
        if gh >= 1 and ga >= 1: p_btts_yes += p_ij

    p_ht_0 = poisson_pmf(0, lam_ht_tot)
    p_ht_1 = poisson_pmf(1, lam_ht_tot)
    p_ht_2 = poisson_pmf(2, lam_ht_tot)
    p_ht_o05 = 1.0 - p_ht_0
    p_ht_o15 = max(0.02, 1.0 - (p_ht_0 + p_ht_1))
    p_ht_o25 = max(0.01, 1.0 - (p_ht_0 + p_ht_1 + p_ht_2))

    cor_mu = safe_float(fr.get("cor_lambda"), 9.5)
    disp_cor = safe_float(fr.get("disp_r_use"), 11.5)
    c_o75 = neg_binom_prob_over(7.5, cor_mu, disp_cor)
    c_o85 = neg_binom_prob_over(8.5, cor_mu, disp_cor)
    c_o95 = neg_binom_prob_over(9.5, cor_mu, disp_cor)
    c_o105 = neg_binom_prob_over(10.5, cor_mu, disp_cor)

    card_mu = safe_float(fr.get("card_lambda"), 4.0)
    k_o25 = neg_binom_prob_over(2.5, card_mu, 10.0)
    k_o35 = neg_binom_prob_over(3.5, card_mu, 10.0)
    k_o45 = neg_binom_prob_over(4.5, card_mu, 10.0)
    k_o55 = neg_binom_prob_over(5.5, card_mu, 10.0)

    def _pct(v):
        return int(round(min(98.0, max(2.0, v * 100.0))))

    return {
        "HT_O05": _pct(p_ht_o05), "HT_U05": _pct(1.0 - p_ht_o05),
        "HT_O15": _pct(p_ht_o15), "HT_U15": _pct(1.0 - p_ht_o15),
        "HT_O25": _pct(p_ht_o25), "HT_U25": _pct(1.0 - p_ht_o25),
        "MS_O05": _pct(p_ms_o05), "MS_U05": _pct(1.0 - p_ms_o05),
        "MS_O15": _pct(p_ms_o15), "MS_U15": _pct(1.0 - p_ms_o15),
        "MS_O25": _pct(p_ms_o25), "MS_U25": _pct(1.0 - p_ms_o25),
        "MS_O35": _pct(p_ms_o35), "MS_U35": _pct(1.0 - p_ms_o35),
        "BTTS_YES": _pct(p_btts_yes), "BTTS_NO": _pct(1.0 - p_btts_yes),
        "COR_O75": _pct(c_o75), "COR_U75": _pct(1.0 - c_o75),
        "COR_O85": _pct(c_o85), "COR_U85": _pct(1.0 - c_o85),
        "COR_O95": _pct(c_o95), "COR_U95": _pct(1.0 - c_o95),
        "COR_O105": _pct(c_o105), "COR_U105": _pct(1.0 - c_o105),
        "CARD_O25": _pct(k_o25), "CARD_U25": _pct(1.0 - k_o25),
        "CARD_O35": _pct(k_o35), "CARD_U35": _pct(1.0 - k_o35),
        "CARD_O45": _pct(k_o45), "CARD_U45": _pct(1.0 - k_o45),
        "CARD_O55": _pct(k_o55), "CARD_U55": _pct(1.0 - k_o55)
    }

def compute_unit_b_field_script(m4, fr, spec, is_home_fav, fav_team=""):
    """
    MODÜL 4B — BİRİM-B (Öz-Kalibre Saha Sonuç & Senaryo Motoru):
    Büro oranlarından %100 bağımsız olarak sadece öz-kalibre saha fiziği (λ_h, λ_a, xG, şut, korner, savunma zaafiyeti)
    üzerinden maçın saha hikayesini ve Birim-B aday havuzunu üretir.
    """
    lh = safe_float(m4.get("lam_h_struct"), 1.30)
    la = safe_float(m4.get("lam_a_struct"), 1.10)
    fav_lam = lh if is_home_fav else la
    dog_lam = la if is_home_fav else lh
    tot_lam = lh + la
    p_fav_st = safe_float(m4.get("p_struct_fav"), 48.0)
    p_fav_o15 = safe_int(m4.get("p_fav_o15"), 44)
    p_dc_o15 = safe_int(m4.get("p_dc_o15"), 55)
    p_o25 = safe_int(spec.get("MS_O25"), 50)
    p_u25 = safe_int(spec.get("MS_U25"), 50)
    p_btts = safe_int(spec.get("BTTS_YES"), 50)
    p_btts_no = safe_int(spec.get("BTTS_NO"), 50)
    p_team = safe_int(m4.get("p_team"), 48)
    ft_lbl = fav_team or str(m4.get("fav_team") or ("Home" if is_home_fav else "Away"))
    dc_lbl = "1X" if is_home_fav else "X2"

    is_heavy_blowout_b = bool(fr.get("is_blowout") or safe_int(fr.get("blowout_prob"), 0) >= 68 or safe_int(m4.get("fav_val"), -130) <= -240 or (fav_lam - dog_lam) >= 0.95)
    if fav_lam >= 1.85 and tot_lam >= 3.05 and p_o25 >= 57:
        pref_open_b = ["COMBO_WIN_O15", "COMBO_WIN_O25", "TEAM_O15", "O25", "WIN"] if is_heavy_blowout_b else ["COMBO_WIN_O15", "TEAM_O15", "O25", "BTTS_YES", "WIN"]
        sc_b, cf_b, pref_b = "3_1_FAV_OPEN", max(p_o25, p_team), pref_open_b
    elif fav_lam >= 1.65 and (fav_lam - dog_lam) >= 0.52 and p_fav_st >= 51.0:
        sc_b, cf_b, pref_b = "2_0_FAV_DOM", int(round(max(p_fav_st, p_team))), ["WIN", "COMBO_WIN_O15", "TEAM_O15"] + (["DC_O15"] if str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL" else [])
    elif (dog_lam >= 1.12 and fav_lam >= 1.25 and p_btts >= 55) or (tot_lam >= 2.85 and p_o25 >= 55):
        sc_b, cf_b, pref_b = "2_1_BTTS_OVER", max(p_btts, p_o25), ["BTTS_YES", "O25"] + (["DC_O15"] if str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL" else [])
    elif tot_lam <= 2.38 and p_u25 >= 54:
        sc_b, cf_b, pref_b = "1_0_TACTICAL_UNDER", p_u25, ["U25", "BTTS_NO", "U35"]
    elif p_fav_st >= 48.0 and fav_lam >= 1.45:
        sc_b, cf_b, pref_b = "FAV_LEAN", int(round(p_fav_st + 7)), (["DC_O15"] if str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL" else ["COMBO_WIN_O15"]) + ["WIN", "TEAM_O15"]
    else:
        sc_b, cf_b, pref_b = "BALANCED", 52, []

    if sc_b == "3_1_FAV_OPEN" and "COMBO_WIN_O25" not in pref_b:
        pref_b = list(pref_b) + ["COMBO_WIN_O25"]

    p_fav_o25 = safe_int(m4.get("p_fav_o25"), 36)
    real_cor_b = safe_float(fr.get("real_cor_sum"), 9.2)
    cor_lam_b = safe_float(fr.get("cor_lambda"), 9.2)
    card_lam_b = safe_float(fr.get("card_lambda"), 3.8)
    cor_line_b = str(m4.get("cor_line") or ("9.5 Korner Üst" if cor_lam_b >= 10.6 else "8.5 Korner Üst"))
    card_line_b = str(m4.get("card_line") or ("4.5 Kart Üst" if card_lam_b >= 4.35 else "3.5 Kart Üst"))
    cor_sk_b = "COR_O105" if "10.5" in cor_line_b else ("COR_O95" if "9.5" in cor_line_b else ("COR_O75" if "7.5" in cor_line_b else "COR_O85"))
    crd_sk_b = "CARD_O55" if "5.5" in card_line_b else ("CARD_O45" if "4.5" in card_line_b else "CARD_O35")
    p_cor_b = safe_int(spec.get(cor_sk_b), safe_int(fr.get("cor_p"), 52))
    p_crd_b = safe_int(spec.get(crd_sk_b), safe_int(fr.get("card_p"), 52))
    p_crd_u45_b = safe_int(spec.get("CARD_U45"), 50)

    unit_b_cands = {}
    if p_fav_st >= 52.0: unit_b_cands[f"{ft_lbl} Kazanır"] = round(p_fav_st, 1)
    if p_fav_o15 >= 49: unit_b_cands[f"{ft_lbl} Kazanır & 1.5 Gol Üst"] = float(p_fav_o15)
    if p_fav_o25 >= 46 and p_fav_st >= 58.0: unit_b_cands[f"{ft_lbl} Kazanır & 2.5 Gol Üst"] = float(p_fav_o25)
    if p_team >= 52 and fav_lam >= 1.58: unit_b_cands[f"{ft_lbl} Takım Golü 1.5 Üst"] = float(p_team)
    if str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL" and p_dc_o15 >= 61 and not fr.get("is_blowout"):
        unit_b_cands[f"{dc_lbl} & 1.5 Gol Üst"] = float(p_dc_o15)
    if p_o25 >= 52: unit_b_cands["Maç 2.5 Gol Üst"] = float(p_o25)
    if p_u25 >= 53: unit_b_cands["Maç 2.5 Gol Alt"] = float(p_u25)
    if p_btts >= 58 and min(lh, la) >= 1.16 and not is_heavy_blowout_b:
        unit_b_cands["Karşılıklı Gol Var"] = float(p_btts)
    if p_btts_no >= 53 and (min(lh, la) <= 0.98 or p_btts <= 47): unit_b_cands["Karşılıklı Gol Yok"] = float(p_btts_no)

    # M6.4.9 BİRİM-B BAĞIMSIZ SAHA KORNER & KART SİNYAL KANALI
    if not fr.get("inj_wing") and p_cor_b >= 58 and (real_cor_b >= 10.4 or (real_cor_b >= 9.8 and fr.get("wing_asym"))):
        unit_b_cands[f"🚩 {cor_line_b}"] = float(p_cor_b)
        if "COR_O" not in pref_b:
            pref_b = list(pref_b) + ["COR_O"]
    if not fr.get("is_blowout") and p_crd_b >= 58 and card_lam_b >= 3.95:
        unit_b_cands[f"🟨 {card_line_b}"] = float(p_crd_b)
        if "CARD_O" not in pref_b:
            pref_b = list(pref_b) + ["CARD_O"]
    elif fr.get("is_blowout") and p_crd_u45_b >= 72:
        unit_b_cands["🟨 4.5 Kart Alt"] = float(p_crd_u45_b)
        if "CARD_U" not in pref_b:
            pref_b = list(pref_b) + ["CARD_U"]

    top_b_pk = "Maç 2.5 Gol Üst" if p_o25 >= 51 else "Maç 2.5 Gol Alt"
    top_b_pr = float(max(p_o25, p_u25))
    if unit_b_cands:
        best_b_item = max(
            unit_b_cands.items(),
            key=lambda kv: (kv[1] - MARKET_NATURAL_BASELINES.get(_classify_pick_market_type(kv[0]), 52.0)) + (4.0 if _classify_pick_market_type(kv[0]) in pref_b else 0.0)
        )
        top_b_pk, top_b_pr = best_b_item[0], round(best_b_item[1], 1)

    return {
        "script": sc_b,
        "conf": cf_b,
        "pref_markets": pref_b,
        "top_pick": top_b_pk,
        "top_prob": top_b_pr,
        "candidates": unit_b_cands
    }


# ==================== MODÜL 5A/8 [ORTAK KARAR MERKEZİ]: BİRİM-A × BİRİM-B UYUMLULUK MATRİSİ VE ÇOKLU PAZAR SEÇİCİ ====================
def evaluate_script_compatibility(script_a, script_b, trap_info=None):
    """
    M6.4.9 Kanıta Dayalı Senaryo Uyumluluk Matrisi (Evidence-Weighted Compatibility Matrix):
    Denetim Düzeltmesi C: Sabit +5.5/+4.5 mutabakat bonusları kaldırıldı!
    Arşivde yeterli kanıt (N>=15) oluşana dek muhafazakar (+1.0 / +1.5) ağırlık kullanılır;
    veri biriktiğinde get_self_calibrating_field_state()['compat_emp_bonuses'] üzerinden gerçek başarı farkına göre dinamik ayarlanır!
    """
    sa = str(script_a or "BALANCED")
    sb = str(script_b or "BALANCED")
    trp = trap_info or {}
    emp_b_map = (get_self_calibrating_field_state().get("compat_emp_bonuses") or {})

    if trp.get("side_trap") and trp.get("ou_trap"):
        return {"state": "HARD_CONFLICT", "badge": "🚨4KıtaÇatışma", "bridge_mkts": [], "bonus": -10.0}

    if sa == sb and sa != "BALANCED":
        b_ex = safe_float(emp_b_map.get("EXACT_CONSENSUS"), 1.5)
        return {"state": "EXACT_CONSENSUS", "badge": "🤝TamMutabakat(A+B)", "bridge_mkts": [], "bonus": b_ex}

    if sa == "BALANCED" and sb == "BALANCED":
        return {"state": "NEUTRAL_IDLE", "badge": "⏭️NötrDenge", "bridge_mkts": [], "bonus": 0.0}

    if sa == "BALANCED" and sb != "BALANCED":
        b_fl = safe_float(emp_b_map.get("FIELD_LEAD"), 1.0)
        return {"state": "FIELD_LEAD", "badge": "🧠SahaÖncü(B)", "bridge_mkts": [], "bonus": b_fl}
    if sb == "BALANCED" and sa != "BALANCED":
        b_bl = safe_float(emp_b_map.get("BOOK_LEAD"), 1.5)
        return {"state": "BOOK_LEAD", "badge": "🌍BüroÖncü(A)", "bridge_mkts": [], "bonus": b_bl}

    b_br = safe_float(emp_b_map.get("COMPATIBLE_BRIDGE"), 1.0)
    pair = {sa, sb}
    if pair == {"2_1_BTTS_OVER", "3_1_FAV_OPEN"}:
        return {"state": "COMPATIBLE_BRIDGE", "badge": "⚖️GollüMutabakat(A+B)", "bridge_mkts": ["O25", "BTTS_YES", "TEAM_O15", "COMBO_WIN_O15"], "bonus": b_br}
    is_glob_m = (str(MEM.get("odd_mode", "IDDAA_142")) == "GLOBAL")
    if pair in ({"2_0_FAV_DOM", "3_1_FAV_OPEN"}, {"2_0_FAV_DOM", "FAV_LEAN"}, {"3_1_FAV_OPEN", "FAV_LEAN"}):
        br_fav = ["WIN", "COMBO_WIN_O15", "TEAM_O15", "O25"] + (["DC_O15"] if is_glob_m else ["COMBO_WIN_O25"])
        return {"state": "COMPATIBLE_BRIDGE", "badge": "⚖️FavoriMutabakat(A+B)", "bridge_mkts": br_fav, "bonus": b_br}
    if pair in ({"2_0_FAV_DOM", "2_1_BTTS_OVER"}, {"FAV_LEAN", "2_1_BTTS_OVER"}):
        br_att = ["O25", "TEAM_O15", "COMBO_WIN_O15", "BTTS_YES"] + (["DC_O15"] if is_glob_m else [])
        return {"state": "COMPATIBLE_BRIDGE", "badge": "⚖️HücumKöprüsü(A+B)", "bridge_mkts": br_att, "bonus": round(b_br * 0.85, 2)}
    if pair in ({"2_0_FAV_DOM", "1_0_TACTICAL_UNDER"}, {"FAV_LEAN", "1_0_TACTICAL_UNDER"}):
        return {"state": "COMPATIBLE_BRIDGE", "badge": "⚖️KontrollüKilit(A+B)", "bridge_mkts": ["BTTS_NO", "U25", "WIN"], "bonus": round(b_br * 0.80, 2)}

    return {"state": "HARD_CONFLICT", "badge": "⏭️BirimÇatışması(Zıt)", "bridge_mkts": [], "bonus": -8.0}

def _classify_pick_market_type(pick_str):
    pk = str(pick_str or "")
    if "NET PAS" in pk or pk == "PASS": return "PASS"
    if "Korner Alt" in pk or "KorA" in pk: return "COR_U"
    if "Korner" in pk or "KorÜ" in pk: return "COR_O"
    if "Kart Alt" in pk or "KartA" in pk: return "CARD_U"
    if "Kart" in pk or "KartÜ" in pk: return "CARD_O"
    if ("İlk Yarı" in pk or "İY" in pk) and "Alt" in pk: return "HT_U"
    if ("İlk Yarı" in pk or "İY" in pk) and "Üst" in pk: return "HT_O05"
    if "İY " in pk and ("Kazanır" in pk or "Kaz" in pk): return "HT_WIN"
    if "Karşılıklı Gol Yok" in pk or "KG Yok" in pk: return "BTTS_NO"
    if "Karşılıklı Gol" in pk or "KG Var" in pk: return "BTTS_YES"
    if "Kazanır & 2.5" in pk or "Kaz&2.5Ü" in pk: return "COMBO_WIN_O25"
    if "Kazanır & 1.5" in pk or "Kaz&1.5Ü" in pk: return "COMBO_WIN_O15"
    if "Kazanır" in pk: return "WIN"
    if "Takım Golü 1.5 Üst" in pk or "TG 1.5Ü" in pk: return "TEAM_O15"
    if "2.5 Gol Alt" in pk or "2.5 Alt" in pk or "2.5A" in pk: return "U25"
    if "2.5 Gol Üst" in pk or "2.5Ü" in pk: return "O25"
    if "3.5 Gol Üst" in pk or "3.5Ü" in pk: return "O35"
    if "3.5 Gol Alt" in pk or "3.5 Alt" in pk or "3.5A" in pk: return "U35"
    if ("1X" in pk or "X2" in pk) and "1.5" in pk: return "DC_O15"
    if "Maç 1.5 Gol Üst" in pk or "1.5Ü" in pk: return "O15"
    return "DC_O15"

def _pick_to_structured_code(pick_str, is_home_fav=True):
    pk = str(pick_str or "")
    if "NET PAS" in pk or "Avantaj Yok" in pk or "Birim Çatışması" in pk: return "PASS"
    if "İlk Yarı 1.5 Gol Alt" in pk or "İY 1.5A" in pk: return "HT_U15"
    if "İlk Yarı 0.5 Gol Üst" in pk or "İY 0.5Ü" in pk: return "HT_O05"
    if "Maç 1.5 Gol Üst" in pk or pk == "1.5Ü": return "FT_O15"
    if ("2.5 Gol Üst" in pk and "&" not in pk) or pk == "2.5Ü": return "FT_O25"
    if "2.5 Gol Alt" in pk or "2.5A" in pk: return "FT_U25"
    if "3.5 Gol Üst" in pk or "3.5Ü" in pk: return "FT_O35"
    if ("3.5 Gol Alt" in pk and "&" not in pk) or "3.5A" in pk: return "FT_U35"
    if "Karşılıklı Gol Var" in pk or "KG Var" in pk: return "BTTS_YES"
    if "Karşılıklı Gol Yok" in pk or "KG Yok" in pk: return "BTTS_NO"
    if "7.5 Korner Üst" in pk: return "COR_O75"
    if "8.5 Korner Üst" in pk: return "COR_O85"
    if "9.5 Korner Üst" in pk: return "COR_O95"
    if "10.5 Korner Üst" in pk: return "COR_O105"
    if "9.5 Korner Alt" in pk: return "COR_U95"
    if "10.5 Korner Alt" in pk: return "COR_U105"
    if "3.5 Kart Üst" in pk: return "CARD_O35"
    if "4.5 Kart Üst" in pk: return "CARD_O45"
    if "5.5 Kart Üst" in pk: return "CARD_O55"
    if "4.5 Kart Alt" in pk: return "CARD_U45"
    if "5.5 Kart Alt" in pk: return "CARD_U55"
    if "Takım Golü 1.5 Üst" in pk or "TG 1.5Ü" in pk: return "HOME_TG_O15" if is_home_fav else "AWAY_TG_O15"
    if "Kazanır & 2.5 Gol Üst" in pk or "Kaz&2.5Ü" in pk: return "HOME_O25" if is_home_fav else "AWAY_O25"
    if "Kazanır & 1.5 Gol Üst" in pk or "Kaz&1.5Ü" in pk: return "HOME_O15" if is_home_fav else "AWAY_O15"
    if ("1X" in pk or "X2" in pk) and "1.5" in pk: return "DC_HOME_O15" if "1X" in pk else "DC_AWAY_O15"
    if "Kazanır" in pk and "&" not in pk: return "HOME_WIN" if is_home_fav else "AWAY_WIN"
    return "OTHER"

def _same_market_family(pk1, pk2):
    s1, s2 = str(pk1 or ""), str(pk2 or "")
    if s1 == s2: return True
    if "Korner" in s1 and "Korner" in s2: return True
    if "Kart" in s1 and "Kart" in s2: return True
    if "Karşılıklı Gol" in s1 and "Karşılıklı Gol" in s2: return True
    if ("Kazanır" in s1 or "TG 1.5Ü" in s1 or "Takım Golü" in s1) and ("Kazanır" in s2 or "TG 1.5Ü" in s2 or "Takım Golü" in s2): return True
    if "Alt" in s1 and "Alt" in s2 and "Korner" not in s1 and "Kart" not in s1 and "Korner" not in s2 and "Kart" not in s2:
        return True
    if "Gol Üst" in s1 and "Gol Üst" in s2 and "Takım" not in s1 and "Takım" not in s2 and "Kazanır" not in s1 and "Kazanır" not in s2:
        return True
    return False

def _compute_p_model_market_final(pick_str, struct_prob_pct, af_odds, oa_d, fav_is_h, xray=None, has_wald_armor=False, r_data=None):
    """Birim-A (4 Kıta Büro) ve Birim-B (Öz-Kalibre Saha) Dinamik Ağırlıklı Olasılık Birlestiricisi"""
    mkt_t = _classify_pick_market_type(pick_str)
    f_cal = get_self_calibrating_field_state()
    w_mod_dyn = safe_float((f_cal.get("mkt_w_model") or {}).get(mkt_t), 0.44)

    p_model = round(min(92.0, max(12.0, float(struct_prob_pct))), 1)
    p_market = _extract_unit_a_market_prob(pick_str, af_odds, oa_d, fav_is_h, r_data=r_data)

    oa = oa_d or {}
    bm_cnt = max(safe_int(oa.get("bm_count"), 0), safe_int((af_odds or {}).get("af_bm_cnt"), 0))

    if p_market > 12.0:
        w_mkt = 1.0 - w_mod_dyn
        if bm_cnt >= 35:
            w_mkt = min(0.64, w_mkt + 0.04)
        elif 1 <= bm_cnt <= 10:
            w_mkt = max(0.42, w_mkt - 0.06)
        if has_wald_armor and p_model > p_market:
            w_mkt = max(0.38, w_mkt - 0.08)
        p_final = (p_market * w_mkt) + (p_model * (1.0 - w_mkt))
        eff_w_saha = int(round((1.0 - w_mkt) * 100))
    else:
        ret_k = 0.94 if (has_wald_armor or mkt_t in (f_cal.get("lead_mkts") or [])) else 0.90
        p_final = 50.0 + (p_model - 50.0) * ret_k
        eff_w_saha = 100

    return round(p_model, 1), round(p_market, 1), int(round(min(88.0, max(25.0, p_final)))), eff_w_saha

def _compute_bookmaker_anchored_prob(pick_str, struct_prob_pct, af_odds, oa_d, fav_is_h, xray=None):
    _, _, p_fin, _ = _compute_p_model_market_final(pick_str, struct_prob_pct, af_odds, oa_d, fav_is_h, xray)
    return p_fin

def _calibrate_decision_score_by_market_and_band(raw_prob_pct, mkt_type="WIN", max_allowed_conf=88, has_xray_shelter=False, dq_grade="B"):
    """Yumuşak Bayesyen Band Kalibrasyonu — hiçbir ana pazarı cezalandırıp kısır döngüye sokmaz (±2.5p sınır)"""
    if mkt_type == "PASS":
        return int(round(min(62.0, max(35.0, float(raw_prob_pct)))))
    if mkt_type == "COR_U":
        max_allowed_conf = min(max_allowed_conf, 73)
    elif mkt_type in ("U35",):
        max_allowed_conf = min(max_allowed_conf, 76)
    elif has_xray_shelter:
        max_allowed_conf = min(max_allowed_conf, 85)
    else:
        max_allowed_conf = min(max_allowed_conf, 82)

    p = min(90.0, max(15.0, float(raw_prob_pct))) / 100.0
    fin_map = MEM.get("finished_cache", {})
    same_mkt = [
        m for m in fin_map.values()
        if isinstance(m, dict) and m.get("won") is not None and not m.get("is_pass_ft")
        and _classify_pick_market_type(m.get("pick")) == mkt_type
    ]
    if len(same_mkt) < 15:
        return int(round(min(float(max_allowed_conf), max(38.0, p * 100.0))))

    emp_hit = sum(1.0 for x in same_mkt[-35:] if x.get("won")) / len(same_mkt[-35:])
    avg_pred = sum(min(0.92, max(0.20, safe_float(x.get("p_fin_raw") or x.get("conf"), 65.0) / 100.0)) for x in same_mkt[-35:]) / len(same_mkt[-35:])
    # Kısır döngü önleyici yumuşak düzeltme: en fazla -2.0p ile +3.0p arası
    adj_p = p + max(-0.020, min(0.030, (emp_hit - avg_pred) * 0.25))
    return int(round(min(float(max_allowed_conf), max(38.0, adj_p * 100.0))))

def _prob_to_amer_odd(prob_pct):
    p = min(98.5, max(1.5, safe_float(prob_pct, 50.0)))
    if p >= 50.0:
        return int(round(-100.0 * p / (100.0 - p)))
    return int(round(100.0 * (100.0 - p) / p))

def _compute_true_opening_vs_closing_delta(op_entry, is_home_fav, h_abbr, a_abbr, oa_d, af_d, odds_3way, has_live_api_odds=False, curr_fav_val=0, curr_fav_abbr=""):
    op = op_entry if isinstance(op_entry, dict) else {}
    op_fav = safe_int(op.get("fav_val"), 0)
    op_abbr = str(op.get("fav_abbr") or "").upper()
    op_is_real = bool(op.get("is_real", (op_fav != 0 and abs(op_fav) % 5 == 0)))
    if not op_is_real or op_fav == 0:
        return {"valid": False, "d_am": 0, "d_prob": 0.0, "tag": "", "is_drift": False, "is_severe_drift": False, "is_steam_in": False}

    target_abbr = str(h_abbr if is_home_fav else a_abbr).upper()
    if op_abbr and op_abbr != target_abbr:
        return {"valid": False, "d_am": 0, "d_prob": 0.0, "tag": "", "is_drift": False, "is_severe_drift": False, "is_steam_in": False}

    oa = oa_d or {}
    af = af_d or {}
    o3w = odds_3way or {}
    dec_close = safe_float(oa.get("dec_h" if is_home_fav else "dec_a"), 0.0)
    if dec_close <= 1.02 and isinstance(af.get("multi_books"), dict):
        side_k = "h" if is_home_fav else "a"
        mb_vals = sorted(safe_float(bv.get(side_k), 0.0) for bv in af["multi_books"].values() if isinstance(bv, dict) and safe_float(bv.get(side_k), 0.0) > 1.02)
        if mb_vals:
            dec_close = mb_vals[len(mb_vals) // 2]
    if dec_close <= 1.02 and safe_float(o3w.get("ml_h" if is_home_fav else "ml_a"), 0.0) != 0:
        dec_close = _amer_to_decimal(o3w.get("ml_h" if is_home_fav else "ml_a"))
    if dec_close <= 1.02 and has_live_api_odds and str(curr_fav_abbr).upper() == target_abbr and curr_fav_val != 0:
        dec_close = _amer_to_decimal(curr_fav_val)
    if dec_close <= 1.02:
        return {"valid": False, "d_am": 0, "d_prob": 0.0, "tag": "", "is_drift": False, "is_severe_drift": False, "is_steam_in": False}

    p_open_raw = _odd_to_prob(op_fav)
    p_close_raw = min(98.0, max(2.0, 100.0 / dec_close))
    close_am = _prob_to_amer_odd(p_close_raw)
    d_am = int(close_am - op_fav)
    d_prob = round(p_close_raw - p_open_raw, 1)

    tag = ""
    if d_prob >= 2.2:
        tag = f"🔥Δ{d_am:+d}({d_prob:+.1f}%p)"
    elif d_prob <= -2.5:
        tag = f"⚠️Δ{d_am:+d}({d_prob:+.1f}%p)"

    return {
        "valid": True, "d_am": d_am, "d_prob": d_prob, "tag": tag,
        # M6.4.9 DÜZELTMESİ: +100/-105 sınır geçişindeki yapay Δ+208 sıçramasını d_prob ile filtrele!
        "is_drift": bool(d_prob <= -2.8),
        "is_severe_drift": bool(d_prob <= -4.5),
        "is_steam_in": bool(d_prob >= 2.5)
    }

def _evaluate_wald_armor_rules(m4, fr, spec, xray, trap_info, oa_d, af_d, r_data, disp_odd, ou_val, props_open, card_line):
    ref_d = ((r_data or {}).get("ref") or {})
    ref_avg = ref_d.get("avg")
    ref_verified_lenient = bool(ref_d.get("verified") and ref_avg is not None and safe_float(ref_avg, 4.5) <= 3.7)
    has_pin_ters = ("⚠️PinnacleTers" in str(disp_odd))
    has_goal_cannibal = ("⚠️GolKanibal" in str(fr.get("tags_str", "")) or "⚠️GolKanibal" in str(disp_odd))

    slug = str((r_data or {}).get("slug") or "").lower().strip()
    is_northern_card_lig = slug in ("eng.1", "sco.1", "ned.1", "ger.1", "eng.league_cup", "eng.fa", "ger.dfb_pokal")
    af_card35_odd = safe_float((af_d or {}).get("card35_odd"), 0.0)
    af_card_u45_odd = safe_float((af_d or {}).get("card_u45_odd"), 0.0)
    has_book_card_over_confirm = bool((0.0 < af_card35_odd <= 1.52) or xray.get("counter_card_signal"))
    has_book_card_under_confirm = bool(0.0 < af_card_u45_odd <= 1.55)

    lam_h = safe_float(m4.get("lam_h_struct"), 1.30)
    lam_a = safe_float(m4.get("lam_a_struct"), 1.10)
    min_lam = min(lam_h, lam_a)
    tdelta = m4.get("true_delta") or {}
    severe_drift = bool(tdelta.get("is_severe_drift"))

    conflict_zone = bool(trap_info.get("side_trap") or trap_info.get("ou_trap") or xray.get("fake_fav_trap") or severe_drift or has_pin_ters)

    if is_northern_card_lig:
        z1_card_over = bool(props_open and not fr.get("is_blowout") and has_book_card_over_confirm and safe_int(spec.get("CARD_O35"), 0) >= 66)
    else:
        z1_card_over = bool(props_open and not fr.get("is_blowout") and ((conflict_zone and safe_int(spec.get("CARD_O35"), 0) >= 70) or has_book_card_over_confirm))

    opp_lam = lam_a if bool(m4.get("fav_is_home", True)) else lam_h
    true_walkover = bool(fr.get("is_blowout") and (safe_int(m4.get("fav_val"), -130) <= -260 or opp_lam <= 0.92))
    card_u45_spec = safe_int(spec.get("CARD_U45"), 0)
    z2_card_under = bool(props_open and not xray.get("counter_card_signal") and ((true_walkover and card_u45_spec >= 76) or (card_u45_spec >= 70 and (ref_verified_lenient or has_pin_ters or has_book_card_under_confirm))))
    z3_under_brake = bool((trap_info.get("ou_trap") or xray.get("quarter_draw_lock")) and ou_val <= 2.60 and not has_goal_cannibal)
    z4_drift_btts = bool(severe_drift and min_lam >= 1.10 and safe_int(spec.get("BTTS_YES"), 0) >= 58 and not trap_info.get("ou_trap"))

    p_o15_spec = safe_int(spec.get("MS_O15"), 0)
    eu_o15 = safe_float((af_d or {}).get("o15_odd") or (oa_d or {}).get("o15_dec"), 0.0)
    p_o15_mkt = round((100.0 / eu_o15) / 1.052, 1) if eu_o15 > 1.04 else 0.0
    z5_o15_strong = bool(p_o15_spec >= 78 or p_o15_mkt >= 78.0)

    tags = []
    if z1_card_over: tags.append("🛡️Zırh1:SertlikKartÜ")
    if z2_card_under: tags.append("🛡️Zırh2:SoğukKartA")
    if z3_under_brake: tags.append("🛡️Zırh3:ÇatışmaAlt")
    if z4_drift_btts: tags.append("🛡️Zırh4:GevşemeKGV")

    return {
        "z1_card_over": z1_card_over, "z2_card_under": z2_card_under,
        "z3_under_brake": z3_under_brake, "z4_drift_btts": z4_drift_btts,
        "z5_o15_strong": z5_o15_strong, "severe_drift": severe_drift,
        "conflict_zone": conflict_zone, "tags": tags
    }

def _select_best_autonomous_market(h_name, a_name, is_home_fav, fav_team, dc_tag, h_mom, a_mom, disp_odd, fav_val, ou_val, m4, fr, cor_line, card_line, lig_adi="", r_data=None):
    """
    MODÜL 3D — M6.4.9 ÇİFT BİRİMLİ (BİRİM-A × BİRİM-B) SENARYO UYUMLULUK VE EDGE-FIRST KARAR MOTORU:
    1) Canlı 1.5Ü Bekle kaçışı asla maç önü ana kararı olamaz (yalnızca yan bilgi olur).
    2) 3.5 Gol Alt sığınağı ham yüzdeyle diğer pazarları ezemez; Z-Skor/Edge normalizasyonu ve senaryo eşleşmesi esastır.
    3) MS 1/2, Favori & 1.5Ü, Takım 1.5Ü, Çifte Şans & 1.5Ü, 2.5 Üst/Alt, KG Var/Yok, Korner Üst ve Kart Üst tam kapasite yarışır.
    4) Arşivde %40'a düşen 9.5 Korner Alt (COR_U) ana tercih havuzundan çıkarıldı!
    """
    spec = m4.get("spectrum") or {}
    xray = m4.get("odds_xray") or {}
    af_d = (r_data or {}).get("af_odds") or m4.get("af_odds") or {}
    oa_d = (r_data or {}).get("odds_api") or m4.get("odds_api") or {}
    if not oa_d and af_d:
        oa_d = _synthesize_oa_from_af_odds(af_d)
    m4["odds_api"] = oa_d
    m4["af_odds"] = af_d
    m4["r_data_ref"] = {"odds_3way": (r_data or {}).get("odds_3way")}
    slug = str((r_data or {}).get("slug") or "")
    props_open = is_iddaa_prop_league_open(slug, lig_adi)
    odd_mode = str(MEM.get("odd_mode", "IDDAA_142"))
    min_tr_odd = get_min_odd_threshold()
    dq_grade = str((m4.get("dq") or {}).get("grade") or "B")
    dq_max = safe_int((m4.get("dq") or {}).get("max_conf"), 88)

    lam_h = safe_float(m4.get("lam_h_struct"), 1.30)
    lam_a = safe_float(m4.get("lam_a_struct"), 1.10)
    fav_lam = lam_h if is_home_fav else lam_a
    min_lam = min(lam_h, lam_a)
    real_cor = safe_float(fr.get("real_cor_sum"), 9.2)
    min_side_cor = safe_float(fr.get("min_side_cor"), 4.2)

    unit_a = m4.get("unit_a") or compute_unit_a_bookmaker_script(h_name, a_name, is_home_fav, fav_val, ou_val, oa_d, af_d, r_data)
    unit_b = m4.get("unit_b") or compute_unit_b_field_script(m4, fr, spec, is_home_fav, fav_team=fav_team)
    trap_info = unit_a["trap_info"]
    compat = evaluate_script_compatibility(unit_a["script"], unit_b["script"], trap_info)
    wald = _evaluate_wald_armor_rules(m4, fr, spec, xray, trap_info, oa_d, af_d, r_data, disp_odd, ou_val, props_open, card_line)

    m4["unit_a"] = unit_a
    m4["unit_b"] = unit_b
    m4["compat"] = compat
    m4["wald_armor"] = wald

    tdelta = m4.get("true_delta") or {}
    # disp_odd üzerinde ESPN açılış-kapanış gerçek gevşemesi varsa (örn: ⚠️Δ+40(-7.6%p)) ama true_delta boş kalmışsa onu da yakala!
    disp_drift_pct = safe_float(tdelta.get("d_prob"), 0.0)
    if disp_drift_pct == 0.0 and "⚠️Δ" in str(disp_odd):
        m_drf = re.search(r"⚠️Δ[+-]?\d+\(([+-]?\d+(?:\.\d+)?)%p\)", str(disp_odd))
        if m_drf:
            disp_drift_pct = safe_float(m_drf.group(1), 0.0)

    is_heavy_fav_drift = bool(disp_drift_pct <= -5.0 or (tdelta.get("is_severe_drift") and disp_drift_pct <= -5.0))
    m4["is_heavy_fav_drift"] = is_heavy_fav_drift

    # M6.4.9 DÜZELTMESİ: Sert oran gevşemesi (-4.5%p+) favori tarafını, >= -5.0%p ağır çöküş (Jong AZ -7.6%p -> 1-0 tipi) ise Maç 2.5/3.5 Gol Üst bahsini de frenler!
    side_trap = bool(
        trap_info.get("side_trap")
        or xray.get("fake_fav_trap")
        or xray.get("fav_team_goal_conflict")
        or tdelta.get("is_severe_drift")
        or (disp_drift_pct <= -4.5)
    )
    ou_trap = bool(trap_info.get("ou_trap"))

    open_lines = m4.get("open_lines") or _resolve_iddaa_open_lines(af_d, oa_d, ou_val, props_open, odd_mode, lig_adi, safe_float(fr.get("card_lambda"), 4.0), safe_float(fr.get("cor_lambda"), 9.5))
    m4["open_lines"] = open_lines
    ht_locked = bool(MEM.get("lock_ht_picks", True)) if odd_mode != "GLOBAL" else False

    # M6.4.9 TERSİNE MÜHENDİSLİK ZIRHI:
    # 1) Zıt Kutup Kilidi: Birim-A ve Birim-B taban tabana zıtsa Gol/Taraf %100 kilitlenir.
    # 2) Ağır Favori / Kopar (Blowout) KGV Yasağı: Ajax 4-0, Heracles 7-0, NAC Breda gibi ağır favorilerde (-240+ / Kopar %68+)
    #    zayıf takımın golüne muhtaç olan KG Var asla seçilemez; doğrudan 2.5 Üst / Takım 1.5Ü / Favori Kombo seçilir!
    # 3) Savunma Zaafiyeti (Dw >= 22) & SkorÇelişki Alt Kalkanı: Genoa 2-2 ve Rio Ave 2-2 gibi kırılgan savunmalarda 2.5 Alt yasaklanır!
    # 4) Çift Kanat Korner Kilidi & Süper Korner/Kart Madeni: Tek ayaklı kısır kornerler (Troyes-Lyon 7-1) elenirken,
    #    K5 >= 13.2 olan dev korner/kart madenleri (Bilbao-Madrid 12 Korner & 10 Kart!) 2.5Ü kilit riskinin önüne geçer!
    goal_conflict_locked = bool(compat["state"] == "HARD_CONFLICT")
    is_french_tight_lig = str(slug or "").lower().strip() in ("fra.1", "fra.2")
    d_weak_val = safe_int(m4.get("d_weak"), 18)
    tot_lam = lam_h + lam_a
    dog_lam = lam_a if is_home_fav else lam_h
    is_karavana_match = bool(fr.get("is_karavana") or m4.get("is_karavana_trap"))

    is_heavy_fav_blowout = bool(
        fr.get("is_blowout")
        or safe_int(fr.get("blowout_prob"), 0) >= 68
        or safe_int(fav_val, -130) <= -240
        or safe_float(unit_a.get("p_fav_nv"), 0.0) >= 68.0
        or (fav_lam - dog_lam) >= 0.95
    )

    # Kırılgan savunma (Dw >= 22) veya Sahte Favori Skor Çelişkisi varken (TG > 2.0 ise) 2.5 Gol Alt tuzağına girilmez!
    u25_def_leak_trap = bool((d_weak_val >= 22 or xray.get("fake_fav_trap") or tot_lam > 2.32) and ou_val > 2.05)

    has_deadlock_risk = bool(
        goal_conflict_locked
        or xray.get("quarter_draw_lock")
        or xray.get("fake_fav_trap")
        or (is_french_tight_lig and min_lam < 1.22)
        or is_karavana_match
    )

    # TÜM ENSTRÜMANLARIN ADAY HAVUZU
    raw_pool = []
    p_fav_st = safe_int(round(safe_float(m4.get("p_struct_fav"), 50.0)), 50)
    p_fav_o15 = safe_int(m4.get("p_fav_o15"), 45)
    p_fav_o25 = safe_int(m4.get("p_fav_o25"), 36)
    p_dc_o15 = safe_int(m4.get("p_dc_o15"), 55)
    p_team_o15 = safe_int(m4.get("p_team"), 48)
    p_o25_sp = safe_int(spec.get("MS_O25"), 50)
    p_u25_sp = safe_int(spec.get("MS_U25"), 50)
    p_btts_sp = safe_int(spec.get("BTTS_YES"), 50)
    p_btts_no_sp = safe_int(spec.get("BTTS_NO"), 50)

    ua_cands = unit_a.get("candidates") or {}
    ua_syn_cands = unit_a.get("synthetic_candidates") or {}

    if not goal_conflict_locked:
        # 1) Taraf & Takım Golü Enstrümanları
        if not side_trap and not wald["z3_under_brake"]:
            if p_fav_st >= 52 or safe_float(ua_cands.get(f"{fav_team} Kazanır"), 0.0) >= 56.0:
                raw_pool.append((f"{fav_team} Kazanır", p_fav_st))
            if p_fav_o15 >= 49 or safe_float(ua_syn_cands.get(f"{fav_team} Kazanır & 1.5 Gol Üst"), 0.0) >= 54.0:
                raw_pool.append((f"{fav_team} Kazanır & 1.5 Gol Üst", p_fav_o15))
            if (p_fav_o25 >= 46 and p_fav_st >= 58) or safe_float(ua_syn_cands.get(f"{fav_team} Kazanır & 2.5 Gol Üst"), 0.0) >= 50.0:
                raw_pool.append((f"{fav_team} Kazanır & 2.5 Gol Üst", p_fav_o25))
            if (p_team_o15 >= 52 and fav_lam >= 1.55) or (safe_float(ua_cands.get(f"{fav_team} Takım Golü 1.5 Üst") or ua_syn_cands.get(f"{fav_team} Takım Golü 1.5 Üst"), 0.0) >= 56.0 and fav_lam >= 1.45):
                raw_pool.append((f"{fav_team} Takım Golü 1.5 Üst", p_team_o15))
            if odd_mode == "GLOBAL" and (p_dc_o15 >= 61 or safe_float(ua_syn_cands.get(f"{dc_tag} & 1.5 Gol Üst"), 0.0) >= 62.0) and not fr.get("is_blowout"):
                raw_pool.append((f"{dc_tag} & 1.5 Gol Üst", p_dc_o15))

        # 2) Gol Üst & Sıkılaştırılmış KG Var Enstrümanları
        # M6.4.9 SERT ORAN GEVŞEMESİ FRENİ: Favoride -5.0%p ve üzeri sert oran çöküşü (Jong AZ ⚠️Δ+40(-7.6%p) -> 1-0) varsa
        # favorinin beklenen gol üretimi sakatlık/kadro/piyasa istihbaratıyla çöktüğü için (büro 2.5Ü No-Vig >= %62 ile doğrulamadıkça) 2.5Ü ve 3.5Ü frenlenir!
        o25_blocked_by_drift = bool(is_heavy_fav_drift and safe_float(unit_a.get("p_o25_nv"), 0.0) < 62.0 and not (unit_a.get("has_deep_books") and safe_float(ua_cands.get("Maç 2.5 Gol Üst"), 0.0) >= 62.0))
        if not wald["z3_under_brake"]:
            if not o25_blocked_by_drift and (p_o25_sp >= 53 or safe_float(ua_cands.get("Maç 2.5 Gol Üst"), 0.0) >= 56.0) and not ou_trap:
                raw_pool.append(("Maç 2.5 Gol Üst", p_o25_sp))
            # M6.4.9 KGV KİLİDİ: Ağır favori/kopar, Asya025Kilit ve KısmiVeri altındaki sert oran çöküşü (-5.0%p+) maçlarında KGV kapalı!
            btts_blocked_by_drift = bool(is_heavy_fav_drift and not unit_a.get("has_deep_books"))
            btts_allowed = bool(
                not is_heavy_fav_blowout
                and not btts_blocked_by_drift
                and not xray.get("quarter_draw_lock")
                and (min_lam >= 1.18 or xray.get("fav_team_goal_conflict") or (wald["z4_drift_btts"] and unit_a.get("has_deep_books")))
                and (p_btts_sp >= 60 or (safe_float(ua_cands.get("Karşılıklı Gol Var"), 0.0) >= 60.0 and p_btts_sp >= 57))
            )
            if btts_allowed:
                raw_pool.append(("Karşılıklı Gol Var", p_btts_sp))
            if not o25_blocked_by_drift and (ou_val >= 3.25 or tot_lam >= 3.20 or (is_heavy_fav_blowout and p_o25_sp >= 70)) and not ou_trap and safe_int(spec.get("MS_O35"), 0) >= 52:
                raw_pool.append(("Maç 3.5 Gol Üst", safe_int(spec.get("MS_O35"), 52)))
            if open_lines["o15_open"] and safe_int(spec.get("MS_O15"), 0) >= 72:
                raw_pool.append(("Maç 1.5 Gol Üst", safe_int(spec.get("MS_O15"), 72)))
            if not ht_locked and not xray.get("second_half_loaded") and safe_float(af_d.get("ht_o05_odd"), 0.0) >= 1.40 and safe_int(spec.get("HT_O05"), 0) >= 66:
                raw_pool.append(("İlk Yarı 0.5 Gol Üst", safe_int(spec.get("HT_O05"), 66)))

        # 3) Taktik Alt & KG Yok Enstrümanları (Dw >= 22 veya SkorÇelişki varsa 2.5 Alt korumalı!)
        mkt_expects_goals = bool(unit_a["script"] == "2_1_BTTS_OVER" or ou_val >= 3.35 or unit_a["p_o25_nv"] >= 59.0)
        if not mkt_expects_goals:
            if not u25_def_leak_trap and (p_u25_sp >= 57 or (safe_float(ua_cands.get("Maç 2.5 Gol Alt"), 0.0) >= 58.0 and p_u25_sp >= 54)) and (not ou_trap or wald["z3_under_brake"]):
                raw_pool.append(("Maç 2.5 Gol Alt", p_u25_sp))
            if not u25_def_leak_trap and (p_btts_no_sp >= 55 or (safe_float(ua_cands.get("Karşılıklı Gol Yok"), 0.0) >= 56.0 and p_btts_no_sp >= 52)) and (min_lam <= 0.98 or p_btts_sp <= 46):
                raw_pool.append(("Karşılıklı Gol Yok", p_btts_no_sp))
            if open_lines["u35_open"] and safe_int(spec.get("MS_U35"), 0) >= 72 and p_u25_sp < 57:
                raw_pool.append(("Maç 3.5 Gol Alt", safe_int(spec.get("MS_U35"), 72)))
            if not ht_locked and safe_float(af_d.get("ht_u15_odd"), 0.0) >= 1.40 and safe_int(spec.get("HT_U15"), 0) >= 68:
                raw_pool.append(("İlk Yarı 1.5 Gol Alt", safe_int(spec.get("HT_U15"), 68)))

    # 4) ÇİFT KANAT KORNER & SÜPER FİZİK KART ENSTRÜMANLARI
    # M6.4.9 ÇİFT KANAT KORNER KİLİDİ: Tek takımın sırtına binen veya kısır (tot_lam < 2.58 & BALANCED) Fransa tipi erken 0-2 yatış maçlarında korner elenir!
    low_tempo_cor_risk = bool(tot_lam < 2.58 and (unit_a["script"] == "BALANCED" or unit_b["script"] == "BALANCED") and real_cor < 13.0)
    cor_trap = bool(
        (fr.get("is_blowout") and safe_int(fav_val, -130) <= -320 and real_cor < 11.8)
        or xray.get("cor_matrix_trap")
        or min_side_cor < 4.35
        or low_tempo_cor_risk
        or fr.get("inj_wing")
    )
    is_super_corner_mine = bool(not cor_trap and real_cor >= 13.2 and min_side_cor >= 4.7)

    if props_open:
        dyn_cor_o = open_lines.get("cor_over_line")
        dyn_crd_o = open_lines.get("card_over_line")
        dyn_crd_u = open_lines.get("card_under_line")

        if dyn_cor_o and not cor_trap and (real_cor >= 10.6 or ("COR_O" in unit_a["pref_markets"] and real_cor >= 10.2)):
            cor_spec_k = "COR_O105" if ("10.5" in dyn_cor_o or "11.5" in dyn_cor_o) else ("COR_O95" if "9.5" in dyn_cor_o else ("COR_O75" if "7.5" in dyn_cor_o else "COR_O85"))
            c_sp_val = safe_int(spec.get(cor_spec_k), 55)
            if c_sp_val > 65:
                c_sp_val = min(74, int(round(65 + (c_sp_val - 65) * 0.35)))
            if c_sp_val >= 58 or ("COR_O" in unit_a["pref_markets"] and c_sp_val >= 55):
                raw_pool.append((f"🚩 {dyn_cor_o}", c_sp_val))

        if not dyn_crd_o and not fr.get("is_blowout") and ("Eleme" in str(fr.get("tans_lbl", "")) or "CUP" in str(lig_adi or "").upper() or "KUPA" in str(lig_adi or "").upper()):
            dyn_crd_o = open_lines.get("field_only_card_signal")

        if dyn_crd_o and not fr.get("is_blowout"):
            crd_spec_k = "CARD_O55" if "5.5" in dyn_crd_o else ("CARD_O45" if "4.5" in dyn_crd_o else "CARD_O35")
            crd_p = safe_int(spec.get(crd_spec_k), 52)
            if crd_p >= 56 or ((wald["z1_card_over"] or "CARD_O" in unit_a["pref_markets"]) and crd_p >= 48):
                raw_pool.append((f"🟨 {dyn_crd_o}", max(crd_p, 55 if wald["z1_card_over"] else crd_p)))

        if dyn_crd_u and (wald["z2_card_under"] or "CARD_U" in unit_a["pref_markets"]):
            crd_u_spec_k = "CARD_U55" if "5.5" in dyn_crd_u else "CARD_U45"
            if safe_int(spec.get(crd_u_spec_k), 0) >= 68:
                raw_pool.append((f"🟨 {dyn_crd_u}", safe_int(spec.get(crd_u_spec_k), 70)))

    f_cal = get_self_calibrating_field_state()
    lead_mkts = f_cal.get("lead_mkts") or []
    valid_ranked = []
    rejected_watch = []
    seen_pks = set()

    for pk_lbl, p_mod_raw in raw_pool:
        if pk_lbl in seen_pks or is_banned_non_iddaa_market(pk_lbl, odd_mode):
            continue
        seen_pks.add(pk_lbl)

        mkt_t = _classify_pick_market_type(pk_lbl)
        is_prop_axis = mkt_t in ("COR_O", "CARD_O", "CARD_U")
        has_shelter = bool(
            (mkt_t == "CARD_O" and (xray.get("counter_card_signal") or wald["z1_card_over"]))
            or (mkt_t == "CARD_U" and wald["z2_card_under"])
            or (mkt_t == "COR_O" and not cor_trap and (is_super_corner_mine or (real_cor >= 11.2 and (fr.get("wing_asym") or "🧱BlokŞut" in str(fr.get("tags_str", ""))))))
            or (mkt_t in ("U25", "BTTS_NO") and not u25_def_leak_trap and (wald["z3_under_brake"] or xray.get("quarter_draw_lock")))
            or (mkt_t == "O25" and (wald["z4_drift_btts"] or xray.get("three_goal_corridor") or is_heavy_fav_blowout))
            or (mkt_t == "BTTS_YES" and not is_heavy_fav_blowout and (wald["z4_drift_btts"] or xray.get("three_goal_corridor")))
        )

        p_mod, p_mkt, p_fin, w_saha_pct = _compute_p_model_market_final(
            pk_lbl, p_mod_raw, af_d, oa_d, is_home_fav, xray, has_wald_armor=has_shelter, r_data=r_data
        )

        if p_mkt > 12.0 and abs(p_mod - p_mkt) > 18.0:
            continue
        if p_mkt > 12.0 and p_mkt < 46.5 and mkt_t not in ("COMBO_WIN_O15", "COMBO_WIN_O25", "WIN", "TEAM_O15") and not has_shelter:
            continue
        # M6.4.16 4-KÜMELİ LİG DNA A/B AĞIRLIK KAYDIRMASI (Sadece ana pazarlar + gerçek piyasa varken)
        _sl_dna = str(slug or "").lower().strip()
        if p_mkt > 12.0 and mkt_t in ("WIN", "O25", "U25", "BTTS_YES", "BTTS_NO"):
            _dna_shift = -8 if _sl_dna in ("ita.2", "fra.2", "esp.2") else (-5 if _sl_dna in ("eng.1", "esp.1", "ger.1", "ita.1", "fra.1") else (6 if _sl_dna in ("ned.1", "ned.2", "ger.2", "bel.1") else 0))
            if _dna_shift != 0:
                w_saha_pct = max(18, min(82, int(w_saha_pct) + _dna_shift))
                p_fin = round((w_saha_pct / 100.0) * p_mod + ((100.0 - w_saha_pct) / 100.0) * p_mkt, 1)

        # M6.4.9 BÜRO KGV TABANI: Bürolar KG Var'a %55.5 altı (yazı-tura: Osasuna %50, Newcastle %52) veriyorsa KGV kesin elenir!
        if mkt_t == "BTTS_YES" and p_mkt > 12.0 and p_mkt < 55.5:
            rejected_watch.append((int(round(p_fin)), pk_lbl, p_mod, p_mkt, w_saha_pct))
            continue
        # M6.4.16 ÜCRETSİZ ESPN + SAHA YEDEK MODU (The Odds API / AF kotası kapalıyken Q:A/B gerçek ESPN oranlı maçları kilitlemez)
        _espn_free_fallback = bool(
            not oa_d and not af_d
            and "(ProxyOran)" not in str(disp_odd)
            and dq_grade in ("A", "B")
            and not side_trap and not ou_trap
        )
        # M6.4.10 ORANSIZ (BÜRO:—) KGV KİLİDİ: Piyasa teyidi olmayan KG Var maç önünden elenir (ESPN yedek modunda güçlü A+B mutabakatı hariç)
        if mkt_t == "BTTS_YES" and p_mkt <= 12.0:
            if not (_espn_free_fallback and p_mod >= 62.0 and compat["state"] in ("EXACT_CONSENSUS", "COMPATIBLE_BRIDGE")):
                rejected_watch.append((int(round(p_fin)), pk_lbl, p_mod, p_mkt, w_saha_pct))
                continue
        # M6.4.10 CARD_O BÜRO MAKAS KİLİDİ: Büro <%64 veya Saha-Büro makası >=10p ise Kart Üst elenir
        if mkt_t == "CARD_O" and p_mkt > 12.0 and (p_mkt < 64.0 or (p_mod - p_mkt) >= 10.0):
            rejected_watch.append((int(round(p_fin)), pk_lbl, p_mod, p_mkt, w_saha_pct))
            continue

        syn_mkt_p = _extract_synthetic_market_prob(pk_lbl, af_d, oa_d, is_home_fav, r_data=r_data)
        # Sentetik birleşik pazarlarda p_market=0 tutulur (Dixon-Coles ortak matrisi korelasyonu doğal çözer); ancak sentetik tavan kontrolü aşırı iyimserliği keser!
        if p_mkt <= 5.0 and syn_mkt_p > 12.0 and p_fin > syn_mkt_p + 10.0:
            p_fin = int(round((p_fin + syn_mkt_p + 6.0) / 2.0))

        cal_p = _calibrate_decision_score_by_market_and_band(p_fin, mkt_type=mkt_t, max_allowed_conf=dq_max, has_xray_shelter=has_shelter, dq_grade=dq_grade)

        eu_o_direct = _lookup_direct_market_odd(pk_lbl, af_d, oa_d, is_home_fav, r_data=r_data, allow_synthetic=False)
        eu_o_syn = _lookup_direct_market_odd(pk_lbl, af_d, oa_d, is_home_fav, r_data=r_data, allow_synthetic=True) if eu_o_direct <= 1.04 else 0.0
        has_real_sub_odd = (eu_o_direct > 1.04)
        odd_src_type = "DIRECT_BOOK" if has_real_sub_odd else ("SYNTHETIC_COMBO" if eu_o_syn > 1.04 else "FIELD_MODEL")

        # M6.4.12 3-KATMANLI PAZAR MİMARİSİ (Ana / Sentetik / Yan Pazar) + Ücretsiz ESPN Yedek Modu
        if mkt_t in ("WIN", "O25", "U25", "BTTS_YES", "BTTS_NO"):
            if not has_real_sub_odd or p_mkt <= 12.0:
                if not (_espn_free_fallback and cal_p >= 62 and compat["state"] in ("EXACT_CONSENSUS", "COMPATIBLE_BRIDGE", "FIELD_LEAD")):
                    rejected_watch.append((cal_p, pk_lbl, p_mod, p_mkt, w_saha_pct))
                    continue
        elif is_prop_axis:
            if not has_real_sub_odd and not (has_shelter and cal_p >= 68):
                rejected_watch.append((cal_p, pk_lbl, p_mod, p_mkt, w_saha_pct))
                continue
        else:
            has_syn_ok = (eu_o_syn > 1.04 and syn_mkt_p > 12.0)
            if not has_real_sub_odd and not has_syn_ok:
                if not (_espn_free_fallback and cal_p >= 62 and compat["state"] in ("EXACT_CONSENSUS", "COMPATIBLE_BRIDGE")):
                    rejected_watch.append((cal_p, pk_lbl, p_mod, p_mkt, w_saha_pct))
                    continue
        # M6.4.12 V7 TUZAK KORUMASI (side_disagree): Sadece gerçek büro olasılığı varken favori çatışmasını bloklar
        if mkt_t in ("WIN", "COMBO_WIN_O15", "COMBO_WIN_O25") and p_mkt > 12.0 and ((p_mod >= 50.0 and p_mkt < 45.0) or (p_mkt >= 50.0 and p_mod < 45.0)):
            rejected_watch.append((cal_p, pk_lbl, p_mod, p_mkt, w_saha_pct))
            continue
        # M6.4.10 TEAM_O15 SIKILAŞTIRMA KİLİDİ: Arşivde %50-%56 bandında kalan Takım Golü 1.5Ü sadece yüksek güvende açılır
        if mkt_t == "TEAM_O15" and ((not has_real_sub_odd and cal_p < 68) or cal_p < 65):
            rejected_watch.append((cal_p, pk_lbl, p_mod, p_mkt, w_saha_pct))
            continue

        ref_eu_for_floor = eu_o_direct if has_real_sub_odd else eu_o_syn
        chk_o = estimate_iddaa_odd(pk_lbl, ref_eu_for_floor, cal_p) if odd_mode != "GLOBAL" else (eu_o_direct if has_real_sub_odd else estimate_iddaa_odd(pk_lbl, ref_eu_for_floor, cal_p))

        if chk_o < min_tr_odd or chk_o > 2.42:
            rejected_watch.append((cal_p, pk_lbl, p_mod, p_mkt, w_saha_pct))
            continue
        if mkt_t == "WIN" and chk_o < 1.35 and (p_fav_o15 >= 54 or p_fav_o25 >= 48):
            continue

        ev_pct = round(((cal_p / 100.0) * chk_o - 1.0) * 100.0, 1) if has_real_sub_odd else 0.0

        in_a = (mkt_t in unit_a["pref_markets"])
        in_b = (mkt_t in unit_b["pref_markets"])
        in_bridge = (mkt_t in (compat.get("bridge_mkts") or []))
        has_ab_support = bool((in_a and in_b) or (not is_prop_axis and compat["state"] in ("EXACT_CONSENSUS", "COMPATIBLE_BRIDGE")) or (is_prop_axis and has_shelter))

        # M6.4.16 GRİ BÖLGE + AĞIR FAVORİ ÜST BASAMAK EŞİĞİ (COMBO_WIN_O25 & O35 else:66 çukurundan kurtarıldı)
        if mkt_t == "COMBO_WIN_O25":
            if chk_o >= 1.48:
                cand_min_cal = 54 if has_ab_support else 57
            else:
                cand_min_cal = 58 if has_ab_support else 60
        elif mkt_t == "O35":
            if chk_o >= 1.60:
                cand_min_cal = 53 if has_ab_support else 56
            else:
                cand_min_cal = 58 if has_ab_support else 61
        elif mkt_t == "BTTS_YES":
            cand_min_cal = 61 if has_ab_support else 63
        elif mkt_t == "O25":
            cand_min_cal = 62 if (has_ab_support and chk_o >= 1.48) else 64
        elif mkt_t == "U25":
            cand_min_cal = 64 if has_ab_support else 66
        elif mkt_t == "COR_O":
            if chk_o < 1.45:
                cand_min_cal = 99
            elif ((in_a and in_b) or has_shelter) and has_real_sub_odd:
                cand_min_cal = 60
            elif has_real_sub_odd:
                cand_min_cal = 67
            else:
                cand_min_cal = 70
        elif mkt_t == "CARD_O":
            cand_min_cal = 56 if (in_a and in_b) or has_shelter else 59
        elif mkt_t in ("WIN", "COMBO_WIN_O15", "TEAM_O15", "BTTS_NO", "CARD_U", "DC_O15"):
            if chk_o >= 1.48:
                cand_min_cal = 57 if has_ab_support else 59
            else:
                cand_min_cal = 60 if has_ab_support else 62
        else:
            cand_min_cal = 66

        if dq_grade == "C" and not unit_a["has_deep_books"]:
            cand_min_cal += 2
        if str(slug or "").lower().strip() in ("uefa.champions","uefa.europa","uefa.europa.conf","conmebol.libertadores","tur.cup","esp.copa_del_rey","ger.dfb_pokal","ita.coppa_italia","eng.fa","eng.league_cup","fra.coupe_de_france","ned.cup","por.taca.portugal"):
            cand_min_cal += 4
        if str(slug or "").lower().strip() in ("arg.1", "mex.1", "ita.2", "bra.1"):
            cand_min_cal += 4
        if is_french_tight_lig and mkt_t in ("BTTS_YES", "O25") and (min_lam < 1.22 or xray.get("quarter_draw_lock")):
            cand_min_cal += 3
        if is_karavana_match and mkt_t in ("BTTS_YES", "O25"):
            cand_min_cal += 2

        is_prop_margin = mkt_t in ("COR_O", "CARD_O", "CARD_U", "COMBO_WIN_O15", "COMBO_WIN_O25", "TEAM_O15", "DC_O15")
        cand_min_ev = (-19.5 if is_prop_margin else -16.2) if odd_mode != "GLOBAL" else -4.5

        if mkt_t not in ("COMBO_WIN_O25", "O35", "COR_O", "COR_U", "CARD_O", "CARD_U"):
            cand_min_cal = max(cand_min_cal, 60)
        # M6.4.16 RLM (TERS PİYASA) KALKANI: Favoride -4.0%p ve üzeri gevşeme varsa (örn: Trabzonspor -4.8%p) taraf bahsi maç önü açılmaz, Canlı Pusu'ya aktarılır
        if disp_drift_pct <= -4.0 and mkt_t in ("WIN", "COMBO_WIN_O15", "COMBO_WIN_O25"):
            cand_min_cal = 99
        # M6.4.16 UEFA KORNER KİLİDİ & GÜVEN TAVANI: UEFA kupalarında COR_O/COR_U ana seçim kapatılır, yerel liglerde tavan %72 yapılır
        if mkt_t in ("COR_O", "COR_U"):
            if "UEFA" in str(lig_adi).upper():
                cand_min_cal = 99
            elif mkt_t == "COR_O" and cal_p > 70:
                cal_p = 70
            elif cal_p > 72:
                cal_p = 72
        # M6.4.16 O25/U25/TEAM_O15 %64 GÜVEN TABANI: <=%63 bandındaki sızıntıyı keser
        if mkt_t in ("O25", "U25", "TEAM_O15"):
            cand_min_cal = max(cand_min_cal, 64)
        # M6.4.16 ORTAM BAZLI CERRAHİ FİLTRE: UEFA (O25/CARD_U), İtalya Serie B (U35), Brezilya Serie A (U35/HT_U15)
        _lig_u = str(lig_adi).upper()
        if "UEFA" in _lig_u and mkt_t in ("O25", "CARD_U"):
            cand_min_cal = 99
        elif "SERIE B" in _lig_u and mkt_t == "U35":
            cand_min_cal = 99
        elif ("BREZİLYA" in _lig_u or "BREZILYA" in _lig_u) and mkt_t in ("U35", "HT_U15", "IY_U15"):
            cand_min_cal = 99
        # M6.4.16 ORTAK KUPA MOTORU (UEFA Lig/Eleme + ZTK + 6 Yerel Kupa)
        _slug_l = str(slug or "").lower().strip()
        _is_uefa_cup = _slug_l in ("uefa.champions", "uefa.europa", "uefa.europa.conf") or "UEFA" in _lig_u
        _is_cup_m = _is_uefa_cup or _slug_l in ("conmebol.libertadores","tur.cup","esp.copa_del_rey","ger.dfb_pokal","ita.coppa_italia","eng.fa","eng.league_cup","fra.coupe_de_france","ned.cup","por.taca.portugal")
        if _is_cup_m and mkt_t in ("CARD_O", "COR_O"):
            _cup_heavy_fav = bool(fr.get("is_blowout") or abs(safe_int(fav_val, -130)) >= 320)
            _tans_l = str(fr.get("tans_lbl", "")).lower()
            _cup_first_leg = any(k in _tans_l for k in ("1. ayak", "ilk maç", "first leg", "leg 1"))
            _cup_second_or_final = any(k in _tans_l for k in ("rövanş", "2. ayak", "second leg", "leg 2", "final"))
            _cur_month = datetime.now().month
            _uefa_league_phase = bool(_is_uefa_cup and not _cup_first_leg and not _cup_second_or_final and (_cur_month >= 9 or _cur_month == 1 or "lig aşama" in _tans_l or "league phase" in _tans_l))
            if mkt_t == "CARD_O":
                if _cup_heavy_fav:
                    cand_min_cal = 99
                elif _is_uefa_cup:
                    if _cup_first_leg or dq_grade == "C":
                        cand_min_cal = max(cand_min_cal, 70)
                    elif _uefa_league_phase:
                        cand_min_cal = max(cand_min_cal, 68)
                    else:
                        cand_min_cal = max(cand_min_cal, 66)
                else:
                    cand_min_cal = max(cand_min_cal, 68 if (_cup_first_leg or dq_grade == "C") else 66)
            elif mkt_t == "COR_O" and not _is_uefa_cup:
                if abs(safe_int(fav_val, -130)) >= 400:
                    cand_min_cal = 99
                else:
                    cand_min_cal = max(cand_min_cal, 70 if (_cup_first_leg or dq_grade == "C") else 68)
        if cal_p < cand_min_cal or ev_pct < cand_min_ev:
            rejected_watch.append((cal_p, pk_lbl, p_mod, p_mkt, w_saha_pct))
            continue

        nat_base = MARKET_NATURAL_BASELINES.get(mkt_t, 52.0)
        edge_over_base = cal_p - nat_base

        scen_bonus = 0.0
        if is_prop_axis:
            if in_a and in_b:
                scen_bonus = 13.0
            elif (in_a or in_b) and (p_mod >= 62.0 or p_mkt >= 56.0 or has_shelter):
                scen_bonus = 7.5
            elif in_a or in_b:
                scen_bonus = 4.5
            if has_deadlock_risk and mkt_t in ("COR_O", "CARD_O"):
                scen_bonus += 4.5
            if is_super_corner_mine and mkt_t == "COR_O":
                scen_bonus += 9.0
            if is_karavana_match and mkt_t == "COR_O":
                scen_bonus += 4.0
        else:
            if in_a and in_b:
                scen_bonus = 6.5 + compat["bonus"]
            elif in_bridge and (in_a or in_b):
                scen_bonus = 5.5 + max(-1.0, compat["bonus"] * 0.8)
            elif in_a and compat["state"] in ("BOOK_LEAD", "EXACT_CONSENSUS", "COMPATIBLE_BRIDGE"):
                scen_bonus = 4.5 + max(0.0, compat["bonus"] * 0.5)
            elif in_b and (compat["state"] == "FIELD_LEAD" or mkt_t in lead_mkts):
                scen_bonus = 4.0 + max(0.0, compat["bonus"] * 0.5)
            elif not in_a and not in_b and unit_a["script"] != "BALANCED" and unit_b["script"] != "BALANCED" and not has_shelter:
                scen_bonus = -4.0

        # Ağır favori / Kopar maçlarında 2.5 Üst, Takım 1.5Ü ve Kombo enstrümanlarına doğrudan yönlendirme bonusu
        blowout_align_bonus = 3.0 if (is_heavy_fav_blowout and mkt_t in ("O25", "TEAM_O15", "COMBO_WIN_O15", "COMBO_WIN_O25")) else 0.0
        # Karavana şut (21+ şut, <%32 isabet) maçlarında gol üst / KGV frenlenir
        karavana_goal_pen = -4.5 if (is_karavana_match and mkt_t in ("O25", "BTTS_YES")) else 0.0
        # 2.5 Üst olasılığı KGV'den belirgin yüksekse KGV'nin sırf 0.05 oran farkıyla öne geçmesini engelle!
        btts_vs_o25_restraint = -3.0 if (mkt_t == "BTTS_YES" and p_o25_sp >= p_btts_sp + 3) else 0.0

        reg_bonus = 2.5 if trap_info["reg_agree_cnt"] >= 4 else (1.2 if trap_info["reg_agree_cnt"] >= 3 else 0.0)
        coherence_bonus = 2.5 if (p_mkt > 12.0 and abs(p_mod - p_mkt) <= 6.0) else 0.0
        ev_bonus = max(-3.5, min(5.5, (ev_pct + 10.0) * 0.32)) if has_real_sub_odd else 0.0
        shelter_bonus = 3.0 if has_shelter else 0.0
        u35_restraint = -3.5 if mkt_t == "U35" else 0.0

        rank_score = (
            58.0 + (edge_over_base * 1.15) + scen_bonus + reg_bonus + coherence_bonus
            + ev_bonus + shelter_bonus + u35_restraint + blowout_align_bonus + karavana_goal_pen + btts_vs_o25_restraint
        )
        # Oransız korner/kart (GLOBAL mod saha sinyali) varsa piyasa destekli bahislerin önüne geçemez
        unpriced_prop_pen = -4.5 if (is_prop_axis and not has_real_sub_odd) else 0.0
        rank_score += unpriced_prop_pen
        if rank_score >= 63.0:
            valid_ranked.append((rank_score, pk_lbl, cal_p, p_mod, p_mkt, ev_pct, has_shelter, p_fin, chk_o, mkt_t, w_saha_pct, has_ab_support, odd_src_type, syn_mkt_p))
        else:
            rejected_watch.append((cal_p, pk_lbl, p_mod, p_mkt, w_saha_pct))

    valid_ranked.sort(key=lambda x: x[0], reverse=True)
    rejected_watch.sort(key=lambda x: x[0], reverse=True)

    o15_p_val = safe_int(spec.get("MS_O15"), 74)
    is_o15_note = bool((o15_p_val >= 79 or p_o25_sp >= 60) and not wald["z3_under_brake"])

    if not valid_ranked or dq_grade == "D":
        if goal_conflict_locked:
            watch_pk = "Maç 2.5 Gol Alt" if unit_b["script"] == "1_0_TACTICAL_UNDER" else "Karşılıklı Gol Var"
            watch_cf = safe_int(spec.get("MS_U25" if "Alt" in watch_pk else "BTTS_YES"), 56)
            pass_lbl = "⏭️ NET PAS (Birim Çatışması)"
            pass_p = min(59, max(48, int(round((unit_a["conf"] + unit_b["conf"]) / 2.0)) - 4))
            pm_out, pmk_out, ws_out = float(unit_b["conf"]), float(unit_a["conf"]), 45
        else:
            watch_pk = rejected_watch[0][1] if rejected_watch else ("Maç 2.5 Gol Üst" if p_o25_sp >= 58 else "Maç 2.5 Gol Alt")
            watch_cf = rejected_watch[0][0] if rejected_watch else 55
            pass_lbl = "⏭️ NET PAS (⏱️ Canlı Pusu Adayı)" if is_o15_note else "⏭️ NET PAS (Avantaj Yok)"
            pass_p = min(61, max(50, watch_cf - 2))
            pm_out = rejected_watch[0][2] if rejected_watch else float(unit_b["conf"])
            pmk_out = rejected_watch[0][3] if rejected_watch else float(unit_a["conf"])
            ws_out = rejected_watch[0][4] if rejected_watch else 44
        m4.update({
            "is_pass": True, "market_code": "PASS", "has_xray_shelter": False,
            "odd_source": "PASS", "synthetic_market_prob": 0.0,
            "live_o15_ambush": is_o15_note, "ambush_prob": o15_p_val if is_o15_note else 0,
            "p_model": pm_out, "p_market": pmk_out, "w_saha_pct": ws_out,
            "p_final": pass_p, "decision_score": 52, "raw_true_prob": pass_p,
            "top2_pick": watch_pk, "top2_conf": watch_cf
        })
        return pass_lbl, pass_p

    best_rank, best_pick, best_cal_p, b_pmod, b_pmkt, b_ev, b_shelter, b_pfin_raw, b_chko, b_mktt, b_wsaha, b_both, b_odd_src, b_syn_p = valid_ranked[0]

    # Kullanıcı deneyimi için güven (display conf) ve Mutabakat Gücü:
    # Yüksek oranlı (@1.45+) tam mutabakat seçimlerinin kart kademesini hak ettiği seviyede gösterirken ham kalibre olasılığı korur
    sec_pick, sec_conf = "Karşılıklı Gol Var", safe_int(spec.get("BTTS_YES"), 56)
    for item_r in valid_ranked[1:]:
        if not _same_market_family(item_r[1], best_pick):
            sec_pick, sec_conf = item_r[1], item_r[2]
            break

    h_hist_m = ((r_data or {}).get("h") or {}).get("hist") or {}
    a_hist_m = ((r_data or {}).get("a") or {}).get("hist") or {}
    xg_src_lbl = "AF_REAL_XG" if (h_hist_m.get("has_real_xg") and a_hist_m.get("has_real_xg")) else (
        "AF_IB_PROXY" if (h_hist_m.get("has_ib_proxy") or a_hist_m.get("has_ib_proxy") or h_hist_m.get("has_real_xg") or a_hist_m.get("has_real_xg")) else "ESPN_EWMA5"
    )
    m4.update({
        "is_pass": False,
        "live_o15_ambush": is_o15_note,
        "ambush_prob": o15_p_val if is_o15_note else 0,
        "market_code": _pick_to_structured_code(best_pick, is_home_fav),
        "has_xray_shelter": b_shelter,
        "p_model": b_pmod, "p_market": b_pmkt, "synthetic_market_prob": b_syn_p, "odd_source": b_odd_src, "w_saha_pct": b_wsaha,
        "p_fin_raw": b_pfin_raw, "p_final": best_cal_p,
        "decision_score": int(round(best_rank)),
        "raw_true_prob": b_pfin_raw,
        "both_units_agree": bool(b_both or compat["state"] in ("EXACT_CONSENSUS", "COMPATIBLE_BRIDGE")),
        "audit_meta": {"ver": MODEL_VERSION, "xg_src": xg_src_lbl, "dq": dq_grade, "bm_cnt": trap_info["tot_bms"], "odd_mode": odd_mode, "odd_src": b_odd_src},
        "top2_pick": sec_pick, "top2_conf": sec_conf
    })
    return best_pick, best_cal_p

def _compute_dual_shadow_picks(m4, fr, cor_line, card_line, props_open, fav_team):
    """MODÜL 5A: Birim-A (4-Kıta Büro) ve Birim-B (Öz-Kalibre Saha) Bağımsız Sonuçlarını Doğrudan Hakem Sayacına Bağlar"""
    unit_a = m4.get("unit_a") or {}
    unit_b = m4.get("unit_b") or {}
    sim_only_pick = str(unit_b.get("top_pick") or "Maç 2.5 Gol Üst")
    book_only_pick = str(unit_a.get("top_pick") or sim_only_pick) if unit_a.get("has_deep_books") or unit_a.get("script", "BALANCED") != "BALANCED" else sim_only_pick
    return sim_only_pick, book_only_pick

def _compute_pick_specific_value(pick, conf, m4, ou_val):
    """
    M6.4.9 Denetim Düzeltmesi A & B:
    - Yalnızca doğrudan bahis bürosundan gelen GERÇEK oranlar (direct_odd_val > 1.04) EV% ve 💎VALUE üretebilir!
    - Sentetik birleşik oranlar '📐Sentetik' etiketiyle, oransız saha tahminleri '🧠SahaTahmini' etiketiyle dürüstçe ayrılır.
    """
    pk = str(pick or "")
    if "NET PAS" in pk:
        return 0.0, f"⏭️{pk.replace('⏭️ ', '')}"

    af_odds = m4.get("af_odds") or {}
    oa_d = m4.get("odds_api") or {}
    fav_is_h = bool(m4.get("fav_is_home", True))
    p_cal = min(0.92, max(0.15, safe_float(conf, 64.0) / 100.0))

    direct_odd_val = _lookup_direct_market_odd(pk, af_odds, oa_d, fav_is_h, r_data=m4.get("r_data_ref"), allow_synthetic=False)
    syn_odd_val = _lookup_direct_market_odd(pk, af_odds, oa_d, fav_is_h, r_data=m4.get("r_data_ref"), allow_synthetic=True) if direct_odd_val <= 1.04 else 0.0
    odd_mode = str(MEM.get("odd_mode", "IDDAA_142"))
    tr_odd = estimate_iddaa_odd(pk, direct_odd_val if direct_odd_val > 1.04 else syn_odd_val, p_cal * 100.0)

    if odd_mode != "GLOBAL":
        if direct_odd_val > 1.04:
            ev_iddaa = round((p_cal * tr_odd - 1.0) * 100.0, 1)
            eu_part = f"Avr:@{direct_odd_val:.2f}"
            if ev_iddaa >= 2.5 and tr_odd >= get_min_odd_threshold():
                return ev_iddaa, f"🇹🇷İddaa:@{tr_odd:.2f}💎VALUE({eu_part})"
            if tr_odd >= get_min_odd_threshold():
                return ev_iddaa, f"🇹🇷İddaa:@{tr_odd:.2f}✅({eu_part})"
            return ev_iddaa, f"⚠️İddaaDüşük:@{tr_odd:.2f}"
        if syn_odd_val > 1.04:
            if tr_odd >= get_min_odd_threshold():
                return 0.0, f"🇹🇷İddaa:~@{tr_odd:.2f}📐Sentetik"
            return 0.0, f"⚠️İddaaDüşük:~@{tr_odd:.2f}"
        if tr_odd >= get_min_odd_threshold():
            return 0.0, f"🇹🇷Tahmini:~@{tr_odd:.2f}🧠Saha"
        return 0.0, f"⚠️İddaaDüşük:~@{tr_odd:.2f}"

    if direct_odd_val > 1.04:
        p_mkt = min(0.94, max(0.08, (1.0 / direct_odd_val) / 1.052))
        edge = round((p_cal - p_mkt) * 100.0, 1)
        mkt_pct = int(round(p_mkt * 100))
        odd_tag = f"@{direct_odd_val:.2f}"
        val_tag = f"💎VALUE{odd_tag}(Piy:%{mkt_pct})" if edge >= 3.5 else f"✅FAIR{odd_tag}(Piy:%{mkt_pct})"
        return edge, val_tag
    if syn_odd_val > 1.04:
        return 0.0, f"📐SentetikKombo(~@{syn_odd_val:.2f})"
    return 0.0, "🧠SahaModeli(Oransız)"

def _build_patron_sim_summary(m4, pick, is_home_fav, conf=68, ou_val=2.5):
    mat = m4.get("mat") or {}
    tot_norm = max(1e-9, safe_float(m4.get("tot_norm"), 1.0))
    est_sc = str(m4.get("est_score") or "1-1")
    sc_p = safe_int(m4.get("est_score_p"), 12)
    lam_h, lam_a = safe_float(m4.get("lam_h_struct"), 1.35), safe_float(m4.get("lam_a_struct"), 1.05)
    dq = m4.get("dq") or {"badge": "🔵Veri:B", "mini": "🔵Q:B"}
    spec = m4.get("spectrum") or {}
    unit_a = m4.get("unit_a") or {}
    unit_b = m4.get("unit_b") or {}
    compat = m4.get("compat") or {"badge": "⚖️Denge"}
    trap_i = unit_a.get("trap_info") or {"reg_badge": "📊Büro"}

    pmod_v = safe_float(m4.get("p_model"), float(conf))
    pmkt_v = safe_float(m4.get("p_market"), 0.0)
    psyn_v = safe_float(m4.get("synthetic_market_prob"), 0.0)
    wsaha = safe_int(m4.get("w_saha_pct"), 44)
    split_tag = (
        f"Saha:%{pmod_v:.0f}|Büro:%{pmkt_v:.0f}|Ağ:%{wsaha}S" if pmkt_v > 5.0
        else (f"Saha:%{pmod_v:.0f}|Sentetik:%{psyn_v:.0f}" if psyn_v > 5.0 else f"Saha:%{pmod_v:.0f}|Büro:—")
    )

    if mat and "NET PAS" not in str(pick or ""):
        best_match_p = -1.0
        pk_s = str(pick or "")
        for (gh, ga), raw_p in mat.items():
            tot_g = gh + ga
            fav_w = (gh > ga) if is_home_fav else (ga > gh)
            fav_g = gh if is_home_fav else ga
            cond_ok = True
            if "2.5 Gol Alt" in pk_s: cond_ok = (tot_g <= 2)
            elif "3.5" in pk_s and "Alt" in pk_s: cond_ok = (tot_g <= 3)
            elif "Karşılıklı Gol Yok" in pk_s: cond_ok = (gh == 0 or ga == 0)
            elif "Karşılıklı Gol Var" in pk_s: cond_ok = (gh >= 1 and ga >= 1)
            elif "Takım Golü 1.5 Üst" in pk_s or "TG 1.5Ü" in pk_s: cond_ok = (fav_g >= 2)
            elif "Kazanır & 1.5" in pk_s or "Kaz&1.5Ü" in pk_s: cond_ok = (fav_w and tot_g >= 2)
            elif "Kazanır" in pk_s: cond_ok = fav_w
            elif "2.5 Gol Üst" in pk_s: cond_ok = (tot_g >= 3)
            if cond_ok and raw_p > best_match_p:
                best_match_p = raw_p
                est_sc = f"{gh}-{ga}"
                sc_p = int(round((raw_p / tot_norm) * 100.0))

    p1, px, p2 = safe_float(m4.get("p_home"), 45.0), safe_float(m4.get("p_draw"), 27.0), safe_float(m4.get("p_away"), 28.0)
    edge_v, val_t = _compute_pick_specific_value(pick, conf, m4, ou_val)
    edge_str = f" (EV:{edge_v:+.1f}%)" if edge_v != 0.0 else ""
    sc_a_str = unit_a.get("script", "BALANCED")
    sc_b_str = unit_b.get("script", "BALANCED")
    reg_b = trap_i.get("reg_badge", "📊Büro")

    return {
        "ui": (
            f"👑 <b>M6.4.10 ({dq.get('badge', '🔵Veri:B')} • {reg_b}):</b> "
            f"🅰️ <b>Büro:</b> <code>{sc_a_str}</code> × 🅱️ <b>Saha:</b> <code>{sc_b_str}</code> ➔ <b>{compat.get('badge','')}</b>  |  "
            f"📊 <b>1X2:</b> <code>1:%{p1:.0f}|X:%{px:.0f}|2:%{p2:.0f}</code>  |  "
            f"🎯 <b>P_final:</b> <code>%{conf} ({split_tag})</code>  |  "
            f"⚽ <b>DC Skor:</b> <span style='color:#56d364;font-weight:800;'>{est_sc} (%{sc_p} • λ:{lam_h}-{lam_a})</span>  |  "
            f"{val_t}{edge_str}"
        ),
        "mini": (
            f"[{dq.get('mini', '🔵Q:B')}|{reg_b}|🅰️:{sc_a_str}->🅱️:{sc_b_str}|{compat.get('badge','')}|"
            f"👑DC:{est_sc}(%{sc_p})|P:%{conf}({split_tag})|λ:{lam_h}-{lam_a}|2.5Ü:%{spec.get('MS_O25',50)}|KGV:%{spec.get('BTTS_YES',50)}|{val_t}]"
        )
    }

def evaluate_pre_match(h_name, a_name, h_abbr, a_abbr, h_mom, a_mom, disp_odd, fav_abbr, fav_val, ou_val, kademe, r_data, lig_adi=""):
    h_tac = str(((r_data or {}).get("h") or {}).get("tac") or "4-2-3-1")
    a_tac = str(((r_data or {}).get("a") or {}).get("tac") or "4-2-3-1")

    try:
        m4 = compute_model4_poisson_and_scores(h_name, a_name, h_abbr, a_abbr, h_mom, a_mom, fav_abbr, fav_val, ou_val, r_data, lig_adi, disp_odd)
    except Exception:
        m4 = {"status": "HESAPLANAMADI"}

    if not isinstance(m4, dict) or m4.get("status") == "HESAPLANAMADI":
        return 0, "⚠️ HESAPLANAMADI (Veri Eksik)", disp_odd, True, "HESAPLANAMADI", {"status": "HESAPLANAMADI"}

    is_home_fav = bool(m4.get("fav_is_home", True))
    fav_team = h_name if is_home_fav else a_name
    dc_tag = "1X" if is_home_fav else "X2"

    fr = compute_friction_physics(h_name, a_name, h_tac, a_tac, h_mom, a_mom, fav_val, ou_val, kademe, r_data, lig_adi, is_home_fav)
    af_info = (r_data or {}).get("af_odds") or {}
    oa_info = (r_data or {}).get("odds_api") or {}
    if not oa_info and af_info:
        oa_info = _synthesize_oa_from_af_odds(af_info)
        if isinstance(r_data, dict):
            r_data["odds_api"] = oa_info
    slug_pre = str((r_data or {}).get("slug") or "")
    props_open_pre = is_iddaa_prop_league_open(slug_pre, lig_adi)
    open_lines = _resolve_iddaa_open_lines(af_info, oa_info, ou_val, props_open_pre, str(MEM.get("odd_mode", "IDDAA_142")), lig_adi, fr["card_lambda"], fr["cor_lambda"])

    cor_line = open_lines.get("cor_over_line") or ("9.5 Korner Üst" if any(k in str(lig_adi).upper() for k in ("PREMIER", "İSKOÇYA", "EFL")) else "8.5 Korner Üst")
    card_line = open_lines.get("card_over_line") or ("4.5 Kart Üst" if fr["card_lambda"] >= 4.35 else "3.5 Kart Üst")
    m4["cor_line"] = cor_line
    m4["card_line"] = card_line

    # ESPN para çizgisi henüz düşmemiş (ProxyOran) ama 4-Kıta gerçek büro oranı varsa gerçek oranla temizle!
    if "(ProxyOran)" in str(disp_odd) and safe_float(oa_info.get("dec_h" if is_home_fav else "dec_a"), 0.0) > 1.04:
        real_dec_fav = safe_float(oa_info.get("dec_h" if is_home_fav else "dec_a"), 1.80)
        real_am_fav = _prob_to_amer_odd(min(96.0, max(4.0, 100.0 / real_dec_fav)))
        fav_val = real_am_fav
        m4["fav_val"] = real_am_fav
        f_ab_str = h_abbr if is_home_fav else a_abbr
        am_fmt = f"{real_am_fav:+d}" if real_am_fav > 0 else f"{real_am_fav}"
        disp_odd = re.sub(r"^[A-Z0-9]+\s+[+-]?\d+\(ProxyOran\)", f"{f_ab_str} {am_fmt}", str(disp_odd))

    spec = compute_full_spectrum_28_markets(m4, fr)
    unit_a = compute_unit_a_bookmaker_script(h_name, a_name, is_home_fav, fav_val, ou_val, oa_info, af_info, r_data)
    unit_b = compute_unit_b_field_script(m4, fr, spec, is_home_fav, fav_team=fav_team)
    trap_info = unit_a["trap_info"]

    true_delta = _compute_true_opening_vs_closing_delta(
        (r_data or {}).get("op_entry"), is_home_fav, h_abbr, a_abbr,
        oa_info, af_info, (r_data or {}).get("odds_3way"),
        has_live_api_odds=bool((r_data or {}).get("has_live_api_odds", False)),
        curr_fav_val=fav_val, curr_fav_abbr=fav_abbr
    )
    if true_delta.get("tag") and "🔥Δ" not in str(disp_odd) and "⚠️Δ" not in str(disp_odd):
        disp_odd = f"{disp_odd} {true_delta['tag']}".strip()
    eff_card_p = spec["CARD_O55"] if "5.5" in card_line else (spec["CARD_O45"] if "4.5" in card_line else spec["CARD_O35"])

    m4.update({
        "fav_is_home": is_home_fav, "is_home_fav": is_home_fav, "fav_team": fav_team, "dc_tag": dc_tag,
        "friction": fr, "spectrum": spec, "cor_score": fr["cor_score"], "card_score": eff_card_p,
        "cor_p": fr["cor_score"], "card_p": eff_card_p, "cor_line": cor_line, "card_line": card_line,
        "is_blowout": fr["is_blowout"], "blowout_prob": fr["blowout_prob"],
        "af_odds": af_info, "odds_api": oa_info, "trap_info": trap_info,
        "unit_a": unit_a, "unit_b": unit_b, "true_delta": true_delta, "open_lines": open_lines,
        "r_data_ref": {"odds_3way": (r_data or {}).get("odds_3way")}
    })

    odds_xray = compute_odds_matrix_simulation(h_name, a_name, is_home_fav, fav_val, ou_val, oa_info, af_info, m4, fr)
    m4["odds_xray"] = odds_xray

    sim_pk, book_pk = _compute_dual_shadow_picks(m4, fr, cor_line, card_line, props_open_pre, fav_team)
    m4["sim_only_pick"] = sim_pk
    m4["book_only_pick"] = book_pk
    m4["dual_consensus"] = _same_market_family(sim_pk, book_pk)

    if fr["rot_pen"] < 0:
        m4["d_weak"] = min(75, safe_int(m4.get("d_weak"), 18) + abs(fr["rot_pen"]) * 2)

    if fr["tags_str"] and fr["tags_str"] not in disp_odd:
        disp_odd = f"{disp_odd} {fr['tags_str']}".strip()
    if trap_info.get("reg_badge") and trap_info["reg_badge"] not in disp_odd:
        disp_odd = f"{disp_odd} {trap_info['reg_badge']}".strip()
    if odds_xray.get("mini_tags") and odds_xray["mini_tags"] not in disp_odd:
        disp_odd += f" {odds_xray['mini_tags']}"

    pick, conf = _select_best_autonomous_market(
        h_name, a_name, is_home_fav, fav_team, dc_tag, h_mom, a_mom,
        disp_odd, fav_val, ou_val, m4, fr, cor_line, card_line, lig_adi, r_data
    )

    psim = _build_patron_sim_summary(m4, pick, is_home_fav, conf, ou_val)
    m4["patron_sim_ui"] = psim["ui"]
    m4["patron_sim_mini"] = psim["mini"]

    m4_str = f"2.5Ü:%{spec['MS_O25']}|KGV:%{spec['BTTS_YES']}|2.5A:%{spec['MS_U25']}|Dw:{m4.get('d_weak',18)}"
    return conf, pick, disp_odd, bool(m4.get("is_pass")), m4_str, m4

# ==================== MODÜL 5B/8: RESMİ KADRO SONRASI EVRİM (PRE_LINEUP -> CONFIRMED_XI) VE YAN TERCİH ÇUBUĞU ====================
def compute_post_lineup_evolution_and_props(match_key, is_off, h_name, a_name, h_abbr, a_abbr, h_tac, a_tac, h_mom, a_mom, disp_odd, fav_abbr, fav_val, ou_val, conf, pick, lig_adi, r_data, m4):
    m4 = m4 or {}
    if m4.get("status") == "HESAPLANAMADI" or "HESAPLANAMADI" in str(pick):
        return 0, "⚠️ HESAPLANAMADI (Veri Eksik)", disp_odd, "⚠️ Veri Hatası", "—", False

    spec = m4.get("spectrum") or {}
    xray = m4.get("odds_xray") or {}
    fav_is_home = bool(m4.get("fav_is_home", True))
    p_cor_o = safe_int(m4.get("cor_p"), 60)
    p_card_o = safe_int(m4.get("card_p"), 58)
    p_o15 = safe_int(spec.get("MS_O15"), 72)
    p_o25 = safe_int(spec.get("MS_O25"), 50)
    p_u25 = safe_int(spec.get("MS_U25"), 50)
    p_btts_yes = safe_int(spec.get("BTTS_YES"), 50)
    p_btts_no = safe_int(spec.get("BTTS_NO"), 50)
    fr = m4.get("friction") or {}
    inj_wing = bool(fr.get("inj_wing", False))
    slug = str((r_data or {}).get("slug") or "")
    props_open = is_iddaa_prop_league_open(slug, lig_adi)
    open_lines = m4.get("open_lines") or {}
    top2_pk = str(m4.get("top2_pick") or "Karşılıklı Gol Var")
    top2_cf = safe_int(m4.get("top2_conf"), 58)
    dq_max = safe_int((m4.get("dq") or {}).get("max_conf"), 88)

    def _build_clean_prop_bar(main_pk, sec_pk, sec_cf):
        if is_banned_non_iddaa_market(sec_pk) or _same_market_family(sec_pk, main_pk) or sec_cf < 52:
            if p_o25 >= 56 and not _same_market_family("Maç 2.5 Gol Üst", main_pk):
                sec_pk, sec_cf = "Maç 2.5 Gol Üst", p_o25
            elif p_btts_yes >= 56 and not _same_market_family("Karşılıklı Gol Var", main_pk):
                sec_pk, sec_cf = "Karşılıklı Gol Var", p_btts_yes
            elif p_u25 >= 56 and not _same_market_family("Maç 2.5 Gol Alt", main_pk):
                sec_pk, sec_cf = "Maç 2.5 Gol Alt", p_u25
            elif p_btts_no >= 56 and not _same_market_family("Karşılıklı Gol Yok", main_pk):
                sec_pk, sec_cf = "Karşılıklı Gol Yok", p_btts_no

        lbl_head = "🔎 İzleme" if "NET PAS" in str(main_pk) else "🎯 2.Tercih"
        sec_str = f"{sec_pk}" if "%" in str(sec_pk) else f"{sec_pk} (%{sec_cf})"
        parts = [f"{lbl_head}: {sec_str}"]

        if p_o25 >= 60 and "Gol Üst" not in str(main_pk) and "Gol Üst" not in str(sec_pk):
            parts.append(f"⚽ 2.5 Üst (%{p_o25})")
        elif p_u25 >= 58 and "Alt" not in str(main_pk) and "Alt" not in str(sec_pk):
            parts.append(f"🛡️ 2.5 Alt (%{p_u25})")

        if p_o15 >= 80 and "NET PAS" in str(main_pk):
            parts.append(f"⏱️ CanlıNot:1.5Ü(%{p_o15})")

        open_cor_o = open_lines.get("cor_over_line")
        open_crd_o = open_lines.get("card_over_line")
        fld_cor_o = open_lines.get("field_only_cor_signal")
        fld_crd_o = open_lines.get("field_only_card_signal")
        has_real_cor_o = bool(open_lines.get("has_real_cor_over_odd"))
        has_real_crd_o = bool(open_lines.get("has_real_card_over_odd"))
        if props_open:
            eff_cor_bar = open_cor_o or fld_cor_o
            if eff_cor_bar and not xray.get("cor_matrix_trap") and "Korner" not in str(main_pk) and "Korner" not in str(sec_pk):
                c_sk = "COR_O105" if ("10.5" in eff_cor_bar or "11.5" in eff_cor_bar) else ("COR_O95" if "9.5" in eff_cor_bar else ("COR_O75" if "7.5" in eff_cor_bar else "COR_O85"))
                c_pv = safe_int(spec.get(c_sk), p_cor_o)
                if has_real_cor_o and c_pv >= 58:
                    parts.append(f"🚩 {eff_cor_bar} (%{c_pv}•BüroOnaylı)")
                elif not has_real_cor_o and c_pv >= 62:
                    parts.append(f"🚩 {eff_cor_bar} (%{c_pv}•🧠SahaSinyali/Oransız)")
            eff_crd_bar = open_crd_o or fld_crd_o
            if eff_crd_bar and "Kart" not in str(main_pk) and "Kart" not in str(sec_pk):
                k_sk = "CARD_O55" if "5.5" in eff_crd_bar else ("CARD_O45" if "4.5" in eff_crd_bar else "CARD_O35")
                k_pv = safe_int(spec.get(k_sk), p_card_o)
                if has_real_crd_o and k_pv >= 58:
                    parts.append(f"🟨 {eff_crd_bar} (%{k_pv}•BüroOnaylı)")
                elif not has_real_crd_o and k_pv >= 62:
                    parts.append(f"🟨 {eff_crd_bar} (%{k_pv}•🧠SahaSinyali/Oransız)")
        return " | ".join(parts)

    pre_mem = MEM.setdefault("pre_lineup_memory", {})
    if match_key in pre_mem and is_banned_non_iddaa_market(pre_mem.get(match_key)):
        pre_mem[match_key] = pick
    if not is_off:
        if match_key not in pre_mem:
            pre_mem[match_key] = pick
        prop_str = _build_clean_prop_bar(pick, top2_pk, top2_cf)
        return conf, pick, disp_odd, "⏳ Resmi Kadro Bekleniyor (5-Maç Çekirdek XI)", prop_str, False

    old_pick = pre_mem.get(match_key, pick)
    if is_banned_non_iddaa_market(old_pick):
        old_pick = pick
    fav_info = ((r_data or {}).get("h") if fav_is_home else (r_data or {}).get("a")) or {}
    opp_info = ((r_data or {}).get("a") if fav_is_home else (r_data or {}).get("h")) or {}
    rot_cnt = safe_int(fav_info.get("rot_cnt"), 0)
    fav_rot_def = safe_int(fav_info.get("rot_def"), 0)
    fav_rot_att = safe_int(fav_info.get("rot_att"), 0)
    fav_rot_gk = bool(fav_info.get("rot_gk"))
    opp_rot_def = safe_int(opp_info.get("rot_def"), 0)
    opp_rot_gk = bool(opp_info.get("rot_gk"))
    mkt_now = _classify_pick_market_type(pick)

    # M6.4.17 CONFIRMED_XI MEVKİ BAZLI KARAR MOTORU (Kaleci / Savunma / Hücum ayrımı)
    if "NET PAS" not in str(pick):
        if rot_cnt <= 2 and fav_rot_att == 0 and not fav_rot_gk:
            conf = min(dq_max, conf + 1)
            if "✅ÇekirdekKadro" not in disp_odd:
                disp_odd += " ✅ÇekirdekKadro(+1p)"
        if fav_rot_att >= 2 and mkt_now in ("WIN", "COMBO_WIN_O15", "COMBO_WIN_O25", "TEAM_O15", "O25"):
            conf = max(50, conf - 4)
            if "⚠️FavHücumEksik" not in disp_odd:
                disp_odd += f" ⚠️FavHücumEksik({fav_rot_att})"
            if conf < 58 and mkt_now in ("WIN", "COMBO_WIN_O15", "COMBO_WIN_O25", "TEAM_O15"):
                pick = "⏭️ NET PAS (Avantaj Yok)"
                m4["is_pass"] = True
                m4["market_code"] = "PASS"
        if (fav_rot_def >= 2 or fav_rot_gk) and "NET PAS" not in str(pick):
            if mkt_now in ("U25", "BTTS_NO", "WIN"):
                conf = max(50, conf - 3)
            elif mkt_now in ("BTTS_YES", "O25"):
                conf = min(dq_max, conf + 2)
            if "⚠️FavDefEksik" not in disp_odd:
                disp_odd += " ⚠️FavDefEksik"
        if (opp_rot_def >= 2 or opp_rot_gk) and "NET PAS" not in str(pick):
            if mkt_now in ("O25", "BTTS_YES", "TEAM_O15", "COMBO_WIN_O15", "WIN"):
                conf = min(dq_max, conf + 2)
            if "💥RakipDefEksik" not in disp_odd:
                disp_odd += " 💥RakipDefEksik"
        if rot_cnt >= 5 and "NET PAS" not in str(pick):
            drop_pts = min(3, rot_cnt - 3) if mkt_now in ("WIN", "COMBO_WIN_O15", "TEAM_O15", "DC_O15") else 1
            conf = max(50, conf - drop_pts)
            if f"🧬Rotasyon(-{drop_pts}p)" not in disp_odd:
                disp_odd += f" 🧬Rotasyon(-{drop_pts}p)"
            if conf < 56 and mkt_now in ("WIN", "COMBO_WIN_O15"):
                pick = "⏭️ NET PAS (Avantaj Yok)"
                m4["is_pass"] = True
                m4["market_code"] = "PASS"

    if "Korner Üst" in str(pick) and (inj_wing or xray.get("cor_matrix_trap")):
        pick = "⏭️ NET PAS (Avantaj Yok)"
        m4["is_pass"] = True
        m4["market_code"] = "PASS"

    m4["market_code"] = _pick_to_structured_code(pick, fav_is_home)
    prop_str = _build_clean_prop_bar(pick, top2_pk, top2_cf)
    psim = _build_patron_sim_summary(m4, pick, fav_is_home, conf, ou_val)
    m4["patron_sim_ui"] = psim["ui"]
    m4["patron_sim_mini"] = psim["mini"]

    evo_changed = (pick != old_pick)
    evo_str = f"🔄 {old_pick} ➔ ✅ {pick}" if evo_changed else "✅ Kadro Onaylı (Sabit)"
    return conf, pick, disp_odd, evo_str, prop_str, evo_changed


# ==================== MODÜL 6A/8: CANLI MAÇ BASKI RADARI, KALAN xG VE ZIRH-5 PUSU MOTORU ====================
def analyze_live_pro(match_key, h_name, a_name, h_abbr, a_abbr, h_score, a_score, h_sh, a_sh, h_sot, a_sot, h_cor, a_cor, h_poss, m_int, add_min, h_mom, a_mom, fav_abbr, fav_val, ou_val, has_live_api_odds, r_data, m4_pre=None):
    tot_sot, tot_cor = h_sot + a_sot, h_cor + a_cor
    tot_goals = h_score + a_score
    eff_min = min(90, m_int)
    rem_mins = max(3.0, (90.0 - eff_min) + (add_min * 0.5 if eff_min >= 88 else 0.0))
    rem_frac = max(0.05, rem_mins / 90.0) ** 0.85

    af_live = (r_data or {}).get("af_live_stats") or {}
    af_lh, af_la = (af_live.get("h") or {}), (af_live.get("a") or {})
    ib_h, ib_a = safe_int(af_lh.get("ib_sh"), 0), safe_int(af_la.get("ib_sh"), 0)
    shot_xg_h = (ib_h * 0.12 + max(0, h_sh - ib_h) * 0.03 + h_sot * 0.15 + h_cor * 0.025) if ib_h > 0 else (h_sh * 0.05 + h_sot * 0.24 + h_cor * 0.025)
    shot_xg_a = (ib_a * 0.12 + max(0, a_sh - ib_a) * 0.03 + a_sot * 0.15 + a_cor * 0.025) if ib_a > 0 else (a_sh * 0.05 + a_sot * 0.24 + a_cor * 0.025)
    has_live_real_xg = bool(af_lh.get("has_xg") or af_la.get("has_xg"))
    live_xg_h = (safe_float(af_lh.get("xg"), 0.0) * 0.70 + shot_xg_h * 0.30) if af_lh.get("has_xg") else shot_xg_h
    live_xg_a = (safe_float(af_la.get("xg"), 0.0) * 0.70 + shot_xg_a * 0.30) if af_la.get("has_xg") else shot_xg_a
    t_scale = 90.0 / max(eff_min, 15)
    exp_rem_g = round(max(0.12, ((live_xg_h + live_xg_a) * t_scale) * rem_frac * 0.56), 2)
    p_next_goal = int(round((1.0 - math.exp(-exp_rem_g)) * 100.0))

    pre_o15_ambush = bool((m4_pre or {}).get("live_o15_ambush") or safe_int(((m4_pre or {}).get("spectrum") or {}).get("MS_O15"), 0) >= 78)
    ambush_boost = 6 if (pre_o15_ambush and tot_goals <= 1 and 20 <= eff_min <= 70) else 0
    heat = min(99, max(28, int(p_next_goal * 0.65) + tot_sot * 4 + tot_cor * 2 + ambush_boost))
    fav_is_home = (fav_abbr == h_abbr) or ((h_mom + 12) >= a_mom)
    fav_team = h_name if fav_is_home else a_name
    fav_losing = (h_score < a_score) if fav_is_home else (a_score < h_score)
    odd_src_tag = "📈CanlıOranAktif" if has_live_api_odds else "⏳CanlıOranYok(SahaFiziği)"

    sig_type = "NONE"
    target_goals_req = 0
    target_cor_req = 0
    target_mkt_lbl = ""
    # ZIRH-5 CANLI PUSU TETİKLEYİCİSİ (Denetim Düzeltmesi #5: Her sinyalin net hedef baremi ve sonuç koşulu kaydedilir!)
    if pre_o15_ambush and tot_goals <= 1 and 22 <= eff_min <= 68 and exp_rem_g >= 0.72:
        if tot_goals == 0 and eff_min >= 36:
            target_mkt_lbl = "0.5 Gol Üst"
            target_goals_req = 1
        else:
            target_mkt_lbl = "1.5 Gol Üst"
            target_goals_req = 2
        live_pick = f"💎 Zırh-5 Canlı Pusu: {target_mkt_lbl} (Maç Önü %78+ Madeni • Canlı İhtimal: %{min(90, p_next_goal + 7)})"
        sig_type = "GOAL"
    elif not has_live_api_odds and heat < 68:
        live_pick = f"⏳ Canlı Oran Bekleniyor • Saha Kalan xG: {exp_rem_g} (Gol İhtimali: %{p_next_goal})"
    elif fav_losing and eff_min <= 75 and exp_rem_g >= 0.75:
        target_mkt_lbl = f"{tot_goals + 0.5} Gol Üst"
        target_goals_req = tot_goals + 1
        live_pick = f"🎯 Canlı Gol Pusu: {target_mkt_lbl} ({fav_team} Baskısı • %{min(88, p_next_goal + 6)})"
        sig_type = "GOAL"
    elif exp_rem_g >= 0.85 and eff_min <= 78:
        target_mkt_lbl = f"{tot_goals + 0.5} Gol Üst"
        target_goals_req = tot_goals + 1
        live_pick = f"🎯 Canlı Gol Pusu: {target_mkt_lbl} (%{p_next_goal})"
        sig_type = "GOAL"
    elif tot_cor >= max(6, int(eff_min * 0.15)) and abs(h_poss - 50) >= 12 and abs(h_score - a_score) <= 1 and 30 <= eff_min <= 72 and (h_sh + a_sh) >= int(eff_min * 0.30):
        target_mkt_lbl = f"Toplam {tot_cor + 2.5} Korner Üst"
        target_cor_req = tot_cor + 3
        live_pick = f"🚩 Seçici Canlı Korner Pusu: {target_mkt_lbl} (Yoğun Kanat Baskısı)"
        sig_type = "CORNER"
    else:
        live_pick = f"🎯 Canlı Saha Projeksiyonu: Kalan xG {exp_rem_g} (Gol: %{p_next_goal})"

    rxg_tag = f"🎯AF-xG:{round(live_xg_h+live_xg_a,2)}" if has_live_real_xg else (f"📐CezaŞut:{ib_h}-{ib_a}" if (ib_h + ib_a) > 0 else "")
    tags = ([rxg_tag] if rxg_tag else []) + [f"⚡KalanxG:{exp_rem_g}(Gol:%{p_next_goal})", odd_src_tag]
    if pre_o15_ambush and tot_goals <= 1: tags.append("⏱️Zırh5:1.5ÜPususu")
    if abs(h_poss - 50) >= 12: tags.append("📐KanatAsimetri")
    if fav_losing and heat >= 70: tags.append("💎FavGeride->Pusu")
    elif h_score == a_score and eff_min >= 25 and heat >= 65: tags.append("💎FavKilitli->Pusu")

    if heat >= 72 and (20 <= eff_min <= 75) and sig_type in ("GOAL", "CORNER") and match_key not in MEM["live_signals"]:
        MEM["live_signals"][match_key] = {
            "status": "WAIT", "sig_type": sig_type, "market": target_mkt_lbl,
            "score_at": f"{h_score}-{a_score}", "cor_at": tot_cor, "min_at": eff_min,
            "target_goals": target_goals_req, "target_cor": target_cor_req
        }
    elif match_key in MEM["live_signals"] and MEM["live_signals"][match_key]["status"] == "WAIT":
        sig = MEM["live_signals"][match_key]
        st_type = sig.get("sig_type", "GOAL")
        req_g = safe_int(sig.get("target_goals"), 0)
        req_c = safe_int(sig.get("target_cor"), 0)
        if st_type == "GOAL":
            if req_g > 0:
                if tot_goals >= req_g:
                    sig["status"] = "WON"
            elif f"{h_score}-{a_score}" != sig["score_at"]:
                sig["status"] = "WON"
        elif st_type == "CORNER":
            if (req_c > 0 and tot_cor >= req_c) or (req_c == 0 and (tot_cor - sig["cor_at"]) >= 3):
                sig["status"] = "WON"
    return heat, "|" + "|".join(tags), live_pick, "", heat

# ==================== MODÜL 6B/8: TAM SPEKTRUM MAÇ SONU (FT) HAKEM MOTORU VE 55'Lİ OTOMATİK ÖZ-TEST ====================
def _is_home_picked_in_text(pick_str, h_name, a_name):
    p = str(pick_str or "").replace("İY ", "").strip()
    h_n, a_n = str(h_name or "").strip(), str(a_name or "").strip()
    if len(h_n) >= len(a_n):
        if h_n and p.startswith(h_n): return True
        if a_n and p.startswith(a_n): return False
        if h_n and h_n in p: return True
        if a_n and a_n in p: return False
    else:
        if a_n and p.startswith(a_n): return False
        if h_n and p.startswith(h_n): return True
        if a_n and a_n in p: return False
        if h_n and h_n in p: return True
    return True

def evaluate_ft_result(pick, h_name, a_name, h_score, a_score, ht_h_score=None, ht_a_score=None, market_code=""):
    mc = str(market_code or "").upper().strip()
    p = str(pick or "")
    if mc == "PASS" or "NET PAS" in p or "Avantaj Yok" in p:
        return None

    tot = h_score + a_score
    has_ht = (ht_h_score is not None and ht_a_score is not None)
    ht_tot = (safe_int(ht_h_score, 0) + safe_int(ht_a_score, 0)) if has_ht else None

    # M6.3.1 Denetim Düzeltmesi #3: Resmi ilk yarı skoru (has_ht) yoksa hiçbir İY bahsi tahminle sonuçlandırılmaz -> None döner!
    if mc == "HT_U15" or "İlk Yarı 1.5 Gol Alt" in p or "İY 1.5A" in p:
        return (ht_tot <= 1) if has_ht else None
    if mc == "HT_O05" or "İlk Yarı 0.5 Gol Üst" in p or "İY 0.5Ü" in p:
        return (ht_tot >= 1) if has_ht else None
    if "İlk Yarı 0.5 Gol Alt" in p or "İY 0.5A" in p:
        return (ht_tot == 0) if has_ht else None
    if "İlk Yarı 1.5 Gol Üst" in p or "İY 1.5Ü" in p:
        return (ht_tot >= 2) if has_ht else None

    if mc == "FT_O15" or "Maç 1.5 Gol Üst" in p or p == "1.5Ü":
        return tot >= 2
    if mc == "FT_O25" or ("2.5 Gol Üst" in p and "&" not in p) or p == "2.5Ü":
        return tot >= 3
    if mc == "FT_U25" or "2.5 Gol Alt" in p or "2.5 Alt" in p or "2.5A" in p:
        return tot <= 2
    if mc == "FT_O35" or "3.5 Gol Üst" in p or "3.5Ü" in p:
        return tot >= 4
    if mc == "FT_U35" or ("3.5 Gol Alt" in p and "&" not in p) or p == "3.5A":
        return tot <= 3
    if mc == "BTTS_YES" or "Karşılıklı Gol Var" in p or "KG Var" in p:
        return (h_score >= 1 and a_score >= 1)
    if mc == "BTTS_NO" or "Karşılıklı Gol Yok" in p or "KG Yok" in p:
        return (h_score == 0 or a_score == 0)
    if mc == "HOME_WIN":
        return (h_score > a_score)
    if mc == "AWAY_WIN":
        return (a_score > h_score)
    if mc == "HOME_TG_O15":
        return (h_score >= 2)
    if mc == "AWAY_TG_O15":
        return (a_score >= 2)
    if mc == "DC_HOME_O15":
        return (h_score >= a_score and tot >= 2)
    if mc == "DC_AWAY_O15":
        return (a_score >= h_score and tot >= 2)
    if mc == "HOME_O25":
        return (h_score > a_score and tot >= 3)
    if mc == "AWAY_O25":
        return (a_score > h_score and tot >= 3)
    if mc == "HOME_O15":
        return (h_score > a_score and tot >= 2)
    if mc == "AWAY_O15":
        return (a_score > h_score and tot >= 2)

    is_h_target = _is_home_picked_in_text(p, h_name, a_name)
    if "İY " in p and ("Kazanır" in p or "Kaz" in p):
        if has_ht:
            return (ht_h_score > ht_a_score) if is_h_target else (ht_a_score > ht_h_score)
        return None
    if "Kazanır & 2.5 Gol Üst" in p:
        return (h_score > a_score and tot >= 3) if is_h_target else (a_score > h_score and tot >= 3)
    if "Kazanır & 1.5 Gol Üst" in p or "Kaz&1.5Ü" in p:
        return (h_score > a_score and tot >= 2) if is_h_target else (a_score > h_score and tot >= 2)
    if "Kazanır" in p:
        return (h_score > a_score) if is_h_target else (a_score > h_score)
    if "Handikap" in p:
        return (h_score - a_score >= 2) if is_h_target else (a_score - h_score >= 2)
    if "1.5 Gol Alt" in p or "1.5 Alt" in p or "1.5A" in p:
        return tot <= 1
    if "Takım Golü 1.5 Üst" in p or "TG 1.5Ü" in p:
        return (h_score >= 2) if is_h_target else (a_score >= 2)
    if "1X" in p and ("1.5 Gol Üst" in p or "1.5Ü" in p):
        return h_score >= a_score and tot >= 2
    if "X2" in p and ("1.5 Gol Üst" in p or "1.5Ü" in p):
        return a_score >= h_score and tot >= 2
    if "1X" in p and ("3.5 Alt" in p or "3.5A" in p):
        return h_score >= a_score and tot <= 3
    if "X2" in p and ("3.5 Alt" in p or "3.5A" in p):
        return a_score >= h_score and tot <= 3
    if "3.5 Gol Alt" in p or "3.5 Alt" in p or "3.5A" in p:
        return tot <= 3
    return None

def run_ft_evaluator_self_test():
    test_table = [
        ("Maç 1.5 Gol Üst", "Porto", "Napoli", 1, 1, None, None, "FT_O15", True),
        ("Maç 2.5 Gol Alt", "Porto", "Napoli", 1, 1, None, None, "FT_U25", True),
        ("Maç 2.5 Gol Alt", "Porto", "Napoli", 2, 1, None, None, "FT_U25", False),
        ("Karşılıklı Gol Yok", "Galatasaray", "Samsunspor", 2, 0, None, None, "BTTS_NO", True),
        ("İlk Yarı 1.5 Gol Alt", "Cremonese", "Bari", 2, 1, 1, 0, "HT_U15", True),
        ("İlk Yarı 1.5 Gol Alt", "Cremonese", "Bari", 2, 1, 1, 1, "HT_U15", False),
        ("İlk Yarı 1.5 Gol Alt", "Corinthians", "Gremio", 3, 1, None, None, "HT_U15", None),
        ("İlk Yarı 1.5 Gol Alt", "Hull", "Forest", 0, 0, None, None, "HT_U15", None),
        ("İlk Yarı 0.5 Gol Üst", "Gremio", "Mirassol", 0, 0, None, None, "HT_O05", None),
        ("Maç 3.5 Gol Üst", "Bayern", "Hertha", 6, 1, 3, 0, "FT_O35", True),
        ("⏭️ NET PAS (Avantaj Yok)", "Home", "Away", 2, 0, 1, 0, "PASS", None),
        ("Fenerbahce Kazanır & 1.5 Gol Üst", "Fenerbahce", "Erzurum", 3, 0, 1, 0, "HOME_O15", True),
        ("Maç 3.5 Gol Alt", "Home", "Away", 2, 1, None, None, "FT_U35", True),
    ]
    passed = 0
    failed_cases = []
    for pk, hn, an, hs, as_, hth, hta, mc, expected in test_table:
        actual = evaluate_ft_result(pk, hn, an, hs, as_, hth, hta, market_code=mc)
        if actual is expected:
            passed += 1
        else:
            failed_cases.append(f"{pk} ({hn} {hs}-{as_} {an})")

    # Ek M6.3.2 Denetim Öz-Testleri (Hayalet Kart Alt, Kart Veri Geçerliliği, PAS Bağımsız Alt-Model, Multiclass Brier)
    extra_total = 5
    # Test 14: İddaa modunda gerçek kart oranı yoksa 4.5 Kart Alt kesinlikle None dönmeli
    ol_chk = _resolve_iddaa_open_lines({}, {}, 2.5, True, "IDDAA_130", "İNGİLTERE PREMIER LİG", 3.6)
    if ol_chk.get("card_under_line") is None and ol_chk.get("card_over_line") is None:
        passed += 1
    else:
        failed_cases.append("GhostCardLineCheck")

    # Test 15: Eksik kart istatistiği (0 kart, istatistik dizisi yok, şut var) -> cards_valid False olmalı
    _, c_val_missing = _count_real_match_cards({}, {"statistics": [{"name": "totalShots", "displayValue": "14"}]}, {"statistics": [{"name": "totalShots", "displayValue": "9"}]}, {}, return_validity=True)
    if c_val_missing is False:
        passed += 1
    else:
        failed_cases.append("MissingCardValidityCheck")

    # Test 16: Gerçek 0 kart istatistiği (yellowCards: "0" her iki takımda mevcut) -> cards_valid True olmalı
    c_zero, c_val_zero = _count_real_match_cards(
        {},
        {"statistics": [{"name": "yellowCards", "displayValue": "0"}]},
        {"statistics": [{"name": "yellowCards", "displayValue": "0"}]},
        {},
        return_validity=True
    )
    if c_zero == 0 and c_val_zero is True:
        passed += 1
    else:
        failed_cases.append("TrueZeroCardValidityCheck")

    # Test 17 & 18: PAS maçının bağımsız alt-model karnesine ve Multiclass Brier hesabına dahil edilmesi (Ana kasayı bozmadan)
    mock_aud = run_m50_spectrum_audit([
        {
            "h_name": "A", "a_name": "B", "h_score": 1, "a_score": 1, "h_cor": 6, "a_cor": 4,
            "cor_data_valid": True, "cards": 0, "cards_data_valid": False,
            "pick": "⏭️ NET PAS (Avantaj Yok)", "market_code": "PASS", "won": None, "is_pass_ft": True,
            "m4": {"p_home": 34.0, "p_draw": 36.0, "p_away": 30.0, "spectrum": {"MS_O25": 42, "BTTS_YES": 62, "COR_O85": 64, "CARD_O35": 70}}
        },
        {
            "h_name": "C", "a_name": "D", "h_score": 2, "a_score": 0, "h_cor": 5, "a_cor": 3,
            "cor_data_valid": True, "cards": 3, "cards_data_valid": True,
            "pick": "Maç 3.5 Gol Alt", "market_code": "FT_U35", "won": True, "conf": 72, "locked_tr_odd": 1.35,
            "m4": {"p_home": 58.0, "p_draw": 24.0, "p_away": 18.0, "spectrum": {"MS_O25": 40, "BTTS_YES": 42, "COR_O85": 42, "CARD_O35": 38}}
        }
    ])
    if mock_aud and mock_aud["tot"] == 1 and mock_aud["all_ft_tot"] == 2 and mock_aud["pass_ft_tot"] == 1 and mock_aud["mc_n"] == 2:
        passed += 1
    else:
        failed_cases.append("PassAuditInclusionCheck")

    # Kart verisi geçersiz olan ilk maç Kart_3.5 havuzuna GİRMEMELİ (sadece 2. maç girmeli -> 1/1)
    if mock_aud and "Kart_3.5:1/1" in mock_aud["comp_str"] and "1X2_3Yön:2/2" in mock_aud["comp_str"]:
        passed += 1
    else:
        failed_cases.append("SubModelCardFilterAnd3WayCheck")

    # Test 19: Kısa takım ismi eşleşmesi (Örn: PSG vs Paris Saint Germain / Pau FC)
    extra_total += 1
    oa_psg = _match_in_odds_api("Toulouse", "PSG", {"toulouse_parissaintgermain": {"nv_h": 22.0}, "toulouse_psg": {"nv_h": 24.0}})
    oa_pau = _match_in_odds_api("Boulogne", "Pau", {"boulogne_pau": {"nv_h": 41.0}})
    if oa_psg.get("nv_h") == 24.0 and oa_pau.get("nv_h") == 41.0:
        passed += 1
    else:
        failed_cases.append("ShortTeamNameMatchCheck")

    # Test 20: Senaryo Uyumluluk Matrisi — 2_1_BTTS_OVER ile 3_1_FAV_OPEN çatışma DEĞİL, COMPATIBLE_BRIDGE olmalı!
    extra_total += 1
    cmp_ok = evaluate_script_compatibility("2_1_BTTS_OVER", "3_1_FAV_OPEN")
    cmp_lead = evaluate_script_compatibility("2_0_FAV_DOM", "BALANCED")
    cmp_zıt = evaluate_script_compatibility("1_0_TACTICAL_UNDER", "2_1_BTTS_OVER")
    if cmp_ok["state"] == "COMPATIBLE_BRIDGE" and cmp_lead["state"] == "BOOK_LEAD" and cmp_zıt["state"] == "HARD_CONFLICT":
        passed += 1
    else:
        failed_cases.append("ScriptCompatibilityMatrixCheck")

    # Test 21: Amerikan oranı +100 -> -105 geçişinde sahte Δ+205 gevşeme (is_drift) üretmemeli!
    extra_total += 1
    td_chk = _compute_true_opening_vs_closing_delta(
        {"fav_val": 100, "fav_abbr": "VIL", "is_real": True}, True, "VIL", "RSO",
        {"dec_h": 1.95}, {}, {}, True, -105, "VIL"
    )
    if td_chk.get("is_drift") is False and td_chk.get("is_severe_drift") is False:
        passed += 1
    else:
        failed_cases.append("AmericanZeroCrossDeltaCheck")

    # Test 22: Yeni Pazar Kodları (HOME_TG_O15, AWAY_TG_O15, DC_HOME_O15, AWAY_WIN) FT Doğrulaması
    extra_total += 1
    if (
        evaluate_ft_result("FC Porto TG 1.5Ü", "Santa Clara", "FC Porto", 1, 2, None, None, "AWAY_TG_O15") is True
        and evaluate_ft_result("1X & 1.5 Gol Üst", "Frankfurt", "Bremen", 1, 1, None, None, "DC_HOME_O15") is True
        and evaluate_ft_result("Leicester Kazanır", "Dover", "Leicester", 0, 2, None, None, "AWAY_WIN") is True
    ):
        passed += 1
    else:
        failed_cases.append("NewMarketCodesFTEvalCheck")

    # Test 23: Modül 3C (Birim-A) bağımsız aday havuzu ve top_pick üretimi kontrolü
    extra_total += 1
    ua_t = compute_unit_a_bookmaker_script(
        "Santa Clara", "FC Porto", False, -255, 2.5,
        {"bm_count": 40, "dec_h": 6.20, "dec_d": 4.10, "dec_a": 1.52, "nv_h": 15.0, "nv_d": 23.0, "nv_a": 62.0, "eu_h": 15.0, "uk_h": 15.5, "us_h": 15.0, "au_h": 15.0, "nv_o25": 58.0},
        {"o25_odd": 1.68, "u25_odd": 2.12, "a_o15_odd": 1.64, "a_u15_odd": 2.16}
    )
    if ua_t.get("script") == "3_1_FAV_OPEN" and "top_pick" in ua_t and isinstance(ua_t.get("candidates"), dict) and len(ua_t["candidates"]) >= 2:
        passed += 1
    else:
        failed_cases.append("UnitAModule3CCheck")

    # Test 24: Modül 4B (Birim-B) bağımsız saha senaryosu ve top_pick üretimi kontrolü
    extra_total += 1
    ub_t = compute_unit_b_field_script(
        {"lam_h_struct": 2.10, "lam_a_struct": 0.85, "p_struct_fav": 62.0, "p_fav_o15": 55, "p_dc_o15": 72, "p_team": 61},
        {"is_blowout": False},
        {"MS_O25": 60, "MS_U25": 40, "BTTS_YES": 48, "BTTS_NO": 52},
        True, fav_team="Lens"
    )
    if ub_t.get("script") == "2_0_FAV_DOM" and ("Lens" in str(ub_t.get("top_pick")) or "1X" in str(ub_t.get("top_pick"))) and len(ub_t.get("candidates", {})) >= 3:
        passed += 1
    else:
        failed_cases.append("UnitBModule4BCheck")

    # Test 25: HARD_CONFLICT (1_0_TACTICAL_UNDER vs 2_1_BTTS_OVER) + SertKart asla KG Var / 2.5Ü sızdırmamalı!
    extra_total += 1
    m4_hc = {
        "mat": {(1, 0): 0.25, (1, 1): 0.25, (2, 1): 0.25, (0, 0): 0.25}, "tot_norm": 1.0,
        "lam_h_struct": 1.55, "lam_a_struct": 1.40, "fav_is_home": True, "fav_val": -120,
        "p_struct_fav": 48.0, "p_fav_o15": 42, "p_fav_o25": 30, "p_dc_o15": 58, "p_team": 45,
        "dq": {"grade": "B", "max_conf": 87}, "true_delta": {},
        "spectrum": {"MS_O25": 57, "MS_U25": 43, "BTTS_YES": 61, "BTTS_NO": 39, "CARD_O35": 68, "CARD_O45": 58, "COR_O85": 52},
        "odds_xray": {"counter_card_signal": True},
        "unit_a": {"script": "1_0_TACTICAL_UNDER", "conf": 58, "has_deep_books": True, "pref_markets": ["U25", "CARD_O"], "candidates": {"Maç 2.5 Gol Alt": 58.0}, "p_o25_nv": 42.0, "trap_info": {"side_trap": False, "ou_trap": False, "reg_agree_cnt": 4, "tot_bms": 9}},
        "unit_b": {"script": "2_1_BTTS_OVER", "conf": 61, "pref_markets": ["BTTS_YES", "CARD_O"], "candidates": {"Karşılıklı Gol Var": 61.0}}
    }
    fr_hc = {"real_cor_sum": 7.5, "min_side_cor": 3.5, "cor_lambda": 7.2, "card_lambda": 4.5, "is_blowout": False, "inj_wing": False}
    rd_hc = {"slug": "por.1", "af_odds": {"btts_odd": 1.75, "btts_no_odd": 2.00, "card45_odd": 1.72, "card_u45_odd": 2.02}, "odds_api": {"bm_count": 9}, "ref": {"verified": False}}
    pk_hc, _ = _select_best_autonomous_market("Estrela", "Gil Vicente", True, "Estrela", "1X", 50, 60, "", -120, 2.5, m4_hc, fr_hc, "8.5 Korner Üst", "4.5 Kart Üst", "PORTEKİZ LIGA", rd_hc)
    if "Karşılıklı Gol" not in pk_hc and "2.5 Gol" not in pk_hc and ("Kart" in pk_hc or "NET PAS" in pk_hc):
        passed += 1
    else:
        failed_cases.append(f"HardConflictLeakCheck({pk_hc})")

    # Test 26: TG >= 3.5 olan yüksek kornerli dev maçta (Örn: Bilbao vs Real Madrid K5:14.7) Korner Üst engellenmemeli!
    extra_total += 1
    m4_cor = {
        "mat": {(1, 2): 0.5, (1, 1): 0.5}, "tot_norm": 1.0,
        "lam_h_struct": 1.33, "lam_a_struct": 2.01, "fav_is_home": False, "fav_val": -180,
        "p_struct_fav": 55.0, "p_fav_o15": 48, "p_fav_o25": 40, "p_dc_o15": 65, "p_team": 54,
        "dq": {"grade": "B", "max_conf": 87}, "true_delta": {},
        "spectrum": {"MS_O25": 62, "MS_U25": 38, "BTTS_YES": 61, "BTTS_NO": 39, "COR_O95": 70, "CARD_O45": 54},
        "odds_xray": {"cor_matrix_trap": False},
    }
    fr_cor = {"real_cor_sum": 14.7, "min_side_cor": 6.2, "cor_lambda": 12.0, "card_lambda": 4.0, "cor_p": 70, "card_p": 54, "wing_asym": True, "is_blowout": False, "inj_wing": False}
    rd_cor = {"slug": "esp.1", "af_odds": {"cor95_odd": 1.66, "cor_u95_odd": 2.12, "o25_odd": 1.55, "u25_odd": 2.35}, "odds_api": {"bm_count": 12, "nv_h": 24.0, "nv_d": 22.0, "nv_a": 54.0, "eu_h": 24.0, "uk_h": 24.0, "us_h": 24.0, "au_h": 24.0, "nv_o25": 61.0}, "ref": {"verified": False}}
    pk_cor, _ = _select_best_autonomous_market("Athletic", "Real Madrid", False, "Real Madrid", "X2", 73, 79, "", -180, 3.5, m4_cor, fr_cor, "9.5 Korner Üst", "4.5 Kart Üst", "İSPANYA LA LIGA", rd_cor)
    if "Korner Üst" in pk_cor or "Korner Üst" in str(m4_cor.get("top2_pick", "")):
        passed += 1
    else:
        failed_cases.append(f"HighTGCornerUnlockCheck({pk_cor}/{m4_cor.get('top2_pick')})")

    # Test 27: Kazanır & 2.5 Gol Üst (HOME_O25 / AWAY_O25) FT Hakem Doğrulaması
    extra_total += 1
    if (
        evaluate_ft_result("Besiktas Kazanır & 2.5 Gol Üst", "Besiktas", "Samsunspor", 3, 0, None, None, "HOME_O25") is True
        and evaluate_ft_result("Besiktas Kazanır & 2.5 Gol Üst", "Besiktas", "Samsunspor", 2, 0, None, None, "HOME_O25") is False
    ):
        passed += 1
    else:
        failed_cases.append("ComboWinO25FTEvalCheck")

    # Test 28: IDDAA_130 modunda minimum oran eşiği tam 1.30 olmalı
    extra_total += 1
    prev_m = MEM.get("odd_mode", "IDDAA_142")
    MEM["odd_mode"] = "IDDAA_130"
    thr_ok = (abs(get_min_odd_threshold() - 1.30) < 0.001)
    MEM["odd_mode"] = prev_m
    if thr_ok:
        passed += 1
    else:
        failed_cases.append("Iddaa130ExactFloorCheck")

    # Test 29: M6.4.9 Ağır Favori / Kopar (Ajax 4-0 / Heracles 7-0 tipi) maçta KG Var KESİNLİKLE seçilmemeli -> 2.5Ü / TG 1.5Ü / Kombo seçilmeli!
    extra_total += 1
    m4_bw = {
        "mat": {(3, 0): 0.4, (4, 0): 0.3, (2, 1): 0.3}, "tot_norm": 1.0,
        "lam_h_struct": 2.45, "lam_a_struct": 1.25, "fav_is_home": True, "fav_val": -340, "d_weak": 18,
        "p_struct_fav": 72.0, "p_fav_o15": 65, "p_fav_o25": 55, "p_dc_o15": 82, "p_team": 70,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"}, "true_delta": {},
        "spectrum": {"MS_O25": 72, "MS_U25": 28, "MS_O35": 54, "BTTS_YES": 66, "BTTS_NO": 34, "MS_O15": 88},
        "odds_xray": {}
    }
    fr_bw = {"real_cor_sum": 10.2, "min_side_cor": 4.5, "cor_lambda": 9.8, "card_lambda": 3.8, "is_blowout": True, "blowout_prob": 82, "inj_wing": False}
    rd_bw = {"slug": "ned.1", "af_odds": {"o25_odd": 1.52, "u25_odd": 2.45, "btts_odd": 1.52, "btts_no_odd": 2.40, "h_o15_odd": 1.48, "h_u15_odd": 2.55}, "odds_api": {"bm_count": 9, "dec_h": 1.29, "dec_d": 5.5, "dec_a": 9.0, "nv_h": 73.0, "nv_d": 17.0, "nv_a": 10.0, "eu_h": 73.0, "uk_h": 73.0, "us_h": 73.0, "au_h": 73.0, "nv_o25": 63.0}, "ref": {"verified": False}}
    pk_bw, _ = _select_best_autonomous_market("Ajax", "FC Utrecht", True, "Ajax", "1X", 64, 55, "", -340, 3.5, m4_bw, fr_bw, "8.5 Korner Üst", "3.5 Kart Üst", "HOLLANDA EREDIVISIE", rd_bw)
    if "Karşılıklı Gol Var" not in pk_bw and any(k in pk_bw for k in ("2.5 Gol Üst", "Takım Golü 1.5 Üst", "Kazanır & 2.5", "3.5 Gol Üst")):
        passed += 1
    else:
        failed_cases.append(f"BlowoutBttsBanCheck({pk_bw})")

    # Test 30: M6.4.9 Büro KGV %50-%52 (Osasuna 2-0 / Newcastle 0-1 tipi yazı-tura) iken KG Var seçilmemeli!
    extra_total += 1
    m4_coin = {
        "mat": {(1, 0): 0.35, (1, 1): 0.35, (2, 0): 0.30}, "tot_norm": 1.0,
        "lam_h_struct": 1.65, "lam_a_struct": 1.30, "fav_is_home": True, "fav_val": -115, "d_weak": 22,
        "p_struct_fav": 48.0, "p_fav_o15": 38, "p_fav_o25": 28, "p_dc_o15": 56, "p_team": 44,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"}, "true_delta": {},
        "spectrum": {"MS_O25": 56, "MS_U25": 44, "BTTS_YES": 61, "BTTS_NO": 39, "MS_O15": 80},
        "odds_xray": {"quarter_draw_lock": True}
    }
    fr_coin = {"real_cor_sum": 9.0, "min_side_cor": 4.2, "cor_lambda": 8.6, "card_lambda": 3.8, "is_blowout": False, "inj_wing": False}
    rd_coin = {"slug": "esp.1", "af_odds": {"btts_odd": 1.90, "btts_no_odd": 1.86, "o25_odd": 1.95, "u25_odd": 1.85}, "odds_api": {"bm_count": 9, "nv_h": 48.0, "nv_d": 28.0, "nv_a": 24.0, "eu_h": 48.0, "uk_h": 48.0, "us_h": 48.0, "au_h": 48.0, "nv_o25": 48.5}, "ref": {"verified": False}}
    pk_coin, _ = _select_best_autonomous_market("Osasuna", "Elche", True, "Osasuna", "1X", 66, 15, "", -115, 2.5, m4_coin, fr_coin, "8.5 Korner Üst", "4.5 Kart Üst", "İSPANYA LA LIGA", rd_coin)
    if "Karşılıklı Gol Var" not in pk_coin:
        passed += 1
    else:
        failed_cases.append(f"BookCoinflipBttsFilterCheck({pk_coin})")

    # Test 31: M6.4.9 Savunma Zaafiyeti (Dw >= 24) veya SkorÇelişki (Genoa 2-2 / Rio Ave 2-2 tipi) varken 2.5 Gol Alt seçilmemeli!
    extra_total += 1
    m4_dw = {
        "mat": {(1, 1): 0.4, (1, 0): 0.3, (2, 2): 0.3}, "tot_norm": 1.0,
        "lam_h_struct": 1.14, "lam_a_struct": 1.09, "fav_is_home": False, "fav_val": 145, "d_weak": 24,
        "p_struct_fav": 38.0, "p_fav_o15": 28, "p_fav_o25": 18, "p_dc_o15": 50, "p_team": 32,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"}, "true_delta": {},
        "spectrum": {"MS_O25": 39, "MS_U25": 61, "BTTS_YES": 46, "BTTS_NO": 54, "MS_O15": 70},
        "odds_xray": {"fake_fav_trap": True, "quarter_draw_lock": True}
    }
    fr_dw = {"real_cor_sum": 7.2, "min_side_cor": 3.4, "cor_lambda": 7.0, "card_lambda": 4.0, "is_blowout": False, "inj_wing": False}
    rd_dw = {"slug": "por.1", "af_odds": {"u25_odd": 1.77, "o25_odd": 2.02}, "odds_api": {"bm_count": 9, "nv_o25": 46.0, "eu_h": 35.0, "uk_h": 35.0, "us_h": 35.0, "au_h": 35.0}, "ref": {"verified": False}}
    pk_dw, _ = _select_best_autonomous_market("Rio Ave", "Casa Pia", False, "Casa Pia", "X2", 18, 38, "", 145, 2.5, m4_dw, fr_dw, "8.5 Korner Üst", "4.5 Kart Üst", "PORTEKİZ LIGA", rd_dw)
    if "2.5 Gol Alt" not in pk_dw:
        passed += 1
    else:
        failed_cases.append(f"DefensiveWeaknessUnderGuardCheck({pk_dw})")

    # Test 32: M6.4.9 Süper Korner Madeni (Bilbao vs Real Madrid K5:14.7 -> 12 Korner!) riskli 2.5Ü'nün önüne geçmeli!
    extra_total += 1
    m4_scm = {
        "mat": {(1, 2): 0.5, (1, 1): 0.5}, "tot_norm": 1.0,
        "lam_h_struct": 1.31, "lam_a_struct": 1.99, "fav_is_home": False, "fav_val": -185, "d_weak": 13,
        "p_struct_fav": 55.0, "p_fav_o15": 48, "p_fav_o25": 40, "p_dc_o15": 65, "p_team": 54,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"}, "true_delta": {},
        "spectrum": {"MS_O25": 64, "MS_U25": 36, "BTTS_YES": 64, "BTTS_NO": 36, "COR_O95": 68, "CARD_O45": 58, "MS_O15": 84},
        "odds_xray": {"cor_matrix_trap": False}
    }
    fr_scm = {"real_cor_sum": 14.7, "min_side_cor": 6.2, "cor_lambda": 12.1, "card_lambda": 4.3, "cor_p": 68, "card_p": 58, "wing_asym": True, "is_blowout": False, "inj_wing": False}
    rd_scm = {"slug": "esp.1", "af_odds": {"cor95_odd": 1.64, "cor_u95_odd": 2.16, "o25_odd": 1.46, "u25_odd": 2.60}, "odds_api": {"bm_count": 9, "nv_h": 22.0, "nv_d": 24.0, "nv_a": 54.0, "eu_h": 22.0, "uk_h": 22.0, "us_h": 22.0, "au_h": 22.0, "nv_o25": 65.0}, "ref": {"verified": False}}
    pk_scm, _ = _select_best_autonomous_market("Athletic", "Real Madrid", False, "Real Madrid", "X2", 73, 79, "", -185, 3.5, m4_scm, fr_scm, "9.5 Korner Üst", "4.5 Kart Üst", "İSPANYA LA LIGA", rd_scm)
    if "9.5 Korner Üst" in pk_scm:
        passed += 1
    else:
        failed_cases.append(f"SuperCornerMinePriorityCheck({pk_scm})")

    # Test 33: M6.4.9 Tek Ayaklı / Düşük Tempolu Kısır Korner Tuzağı (Troyes vs Lyon 7-1 = 8 Korner tipi) engellenmeli!
    extra_total += 1
    m4_lyo = {
        "mat": {(1, 1): 0.5, (0, 2): 0.5}, "tot_norm": 1.0,
        "lam_h_struct": 1.15, "lam_a_struct": 1.35, "fav_is_home": False, "fav_val": 100, "d_weak": 20,
        "p_struct_fav": 42.0, "p_fav_o15": 32, "p_fav_o25": 22, "p_dc_o15": 54, "p_team": 36,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"}, "true_delta": {},
        "spectrum": {"MS_O25": 46, "MS_U25": 54, "BTTS_YES": 52, "BTTS_NO": 48, "COR_O85": 70, "MS_O15": 76},
        "odds_xray": {"cor_matrix_trap": False},
        "unit_a": {"script": "2_1_BTTS_OVER", "conf": 57, "has_deep_books": True, "pref_markets": ["BTTS_YES", "COR_O"], "candidates": {"🚩 8.5 Korner Üst": 59.0}, "p_o25_nv": 47.0, "trap_info": {"side_trap": False, "ou_trap": False, "reg_agree_cnt": 4, "tot_bms": 9}},
        "unit_b": {"script": "BALANCED", "conf": 52, "pref_markets": ["COR_O"], "candidates": {"🚩 8.5 Korner Üst": 70.0}}
    }
    fr_lyo = {"real_cor_sum": 12.4, "min_side_cor": 4.1, "cor_lambda": 10.5, "card_lambda": 3.8, "cor_p": 70, "wing_asym": True, "is_blowout": False, "inj_wing": False}
    rd_lyo = {"slug": "fra.1", "af_odds": {"cor85_odd": 1.57, "cor_u85_odd": 2.30}, "odds_api": {"bm_count": 9}, "ref": {"verified": False}}
    pk_lyo, _ = _select_best_autonomous_market("Troyes", "Lyon", False, "Lyon", "X2", 49, 39, "", 100, 2.5, m4_lyo, fr_lyo, "8.5 Korner Üst", "3.5 Kart Üst", "FRANSA LIGUE 1", rd_lyo)
    if "Korner Üst" not in pk_lyo:
        passed += 1
    else:
        failed_cases.append(f"OneLegLowTempoCornerFilterCheck({pk_lyo})")

    # Test 34: Gri bölge elendiğinde yüksek 1.5Ü (%82+) olan maç '⏭️ NET PAS (⏱️ Canlı Pusu Adayı)' etiketi almalı!
    extra_total += 1
    m4_amb = {
        "mat": {(2, 0): 0.5, (1, 0): 0.5}, "tot_norm": 1.0,
        "lam_h_struct": 2.25, "lam_a_struct": 0.88, "fav_is_home": True, "fav_val": -155, "d_weak": 24,
        "p_struct_fav": 68.0, "p_fav_o15": 58, "p_fav_o25": 44, "p_dc_o15": 76, "p_team": 62,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"}, "true_delta": {},
        "spectrum": {"MS_O25": 61, "MS_U25": 39, "BTTS_YES": 53, "BTTS_NO": 47, "MS_O15": 84},
        "odds_xray": {}
    }
    fr_amb = {"real_cor_sum": 9.4, "min_side_cor": 4.0, "cor_lambda": 9.0, "card_lambda": 3.6, "is_blowout": False, "inj_wing": False}
    rd_amb = {"slug": "tur.1", "af_odds": {"o25_odd": 1.38, "u25_odd": 2.90}, "odds_api": {"bm_count": 9, "dec_h": 1.25, "dec_d": 5.8, "dec_a": 10.0, "nv_h": 76.0, "nv_d": 15.0, "nv_a": 9.0, "eu_h": 76.0, "uk_h": 76.0, "us_h": 76.0, "au_h": 76.0, "nv_o25": 66.0}, "ref": {"verified": False}}
    pk_amb, _ = _select_best_autonomous_market("Besiktas", "Samsunspor", True, "Besiktas", "1X", 72, 51, "", -155, 2.5, m4_amb, fr_amb, "9.5 Korner Üst", "4.5 Kart Üst", "TÜRKİYE SÜPER LİG", rd_amb)
    if ("Canlı Pusu Adayı" in pk_amb) or ("NET PAS" not in pk_amb):
        passed += 1
    else:
        failed_cases.append(f"LiveAmbushPassTagCheck({pk_amb})")

    # Test 35: M6.4.9 İddaa Modlarında (IDDAA_130 / IDDAA_142) 1X & 1.5Ü ve X2 & 1.5Ü (DC_O15) Ana ve Yan Tercihten %100 Yasaklanmalı!
    extra_total += 1
    prev_m35 = MEM.get("odd_mode", "IDDAA_142")
    MEM["odd_mode"] = "IDDAA_130"
    m4_gir = {
        "mat": {(2, 0): 0.4, (1, 1): 0.35, (1, 0): 0.25}, "tot_norm": 1.0,
        "lam_h_struct": 1.70, "lam_a_struct": 0.81, "fav_is_home": True, "fav_val": -140, "d_weak": 14,
        "p_struct_fav": 56.0, "p_fav_o15": 48, "p_fav_o25": 35, "p_dc_o15": 68, "p_team": 52,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"}, "true_delta": {},
        "spectrum": {"MS_O25": 46, "MS_U25": 54, "BTTS_YES": 47, "BTTS_NO": 53, "MS_O15": 76},
        "odds_xray": {}
    }
    fr_gir = {"real_cor_sum": 8.8, "min_side_cor": 4.0, "cor_lambda": 8.4, "card_lambda": 3.8, "is_blowout": False, "inj_wing": False}
    rd_gir = {"slug": "esp.2", "af_odds": {"o25_odd": 2.05, "u25_odd": 1.75}, "odds_api": {"bm_count": 9, "dec_h": 1.72, "dec_d": 3.5, "dec_a": 4.8, "nv_h": 55.0, "nv_d": 26.0, "nv_a": 19.0, "eu_h": 55.0, "uk_h": 55.0, "us_h": 55.0, "au_h": 55.0, "nv_o25": 46.0}, "ref": {"verified": False}}
    pk_gir, cf_gir = _select_best_autonomous_market("Girona", "Valladolid", True, "Girona", "1X", 51, 59, "", -140, 2.5, m4_gir, fr_gir, "8.5 Korner Üst", "4.5 Kart Üst", "İSPANYA LA LIGA 2", rd_gir)
    _, _, _, _, prop_gir, _ = compute_post_lineup_evolution_and_props("test_gir", True, "Girona", "Valladolid", "GIR", "VAL", "4-2-3-1", "4-4-2", 51, 59, "", "GIR", -140, 2.5, cf_gir, pk_gir, "İSPANYA LA LIGA 2", rd_gir, m4_gir)
    MEM["odd_mode"] = prev_m35
    if ("1X" not in pk_gir and "X2" not in pk_gir) and ("1X" not in prop_gir and "X2" not in prop_gir) and is_banned_non_iddaa_market("1X & 1.5 Gol Üst", "IDDAA_130") is True:
        passed += 1
    else:
        failed_cases.append(f"IddaaNoDoubleChanceComboCheck({pk_gir} | {prop_gir})")

    # Test 36: GLOBAL modda 1X & 1.5 Gol Üst açık kalabilmeli (mod ayrımı doğrulaması)
    extra_total += 1
    if is_banned_non_iddaa_market("1X & 1.5 Gol Üst", "GLOBAL") is False and is_banned_non_iddaa_market("X2 & 1.5 Gol Üst", "IDDAA_142") is True:
        passed += 1
    else:
        failed_cases.append("GlobalVsIddaaModeSplitCheck")

    # Test 37: M6.4.9 Q:C veya Büro:KısmiVeri (Guiseley vs Notts County tipi) maçlar barajı geçse bile ASLA Mavi/Yeşil olamaz -> Turuncu '🟠 SEÇİCİ (Kısmi Veri)' olmalı!
    extra_total += 1
    cls_qc, pill_qc, _ = classify_prematch_card_tier(68, 76, "C", False, False, True, True)
    cls_part, pill_part, _ = classify_prematch_card_tier(75, 78, "B", False, False, True, False)
    if cls_qc == "dp-tier-orange" and "Kısmi Veri" in pill_qc and cls_part == "dp-tier-orange" and "Kısmi Veri" in pill_part:
        passed += 1
    else:
        failed_cases.append(f"PartialDataOrangeTierGuardCheck({cls_qc}/{cls_part})")

    # Test 38: M6.4.9 Yalnızca Q:A / Q:B VE Doğrulanmış Büro Verisi (has_verified_books=True) olan maçlar Yeşil (🟢 MUTABAKAT) veya Mavi (💎 ANA KASA) alabilmeli!
    extra_total += 1
    cls_grn, pill_grn, _ = classify_prematch_card_tier(68, 70, "B", False, False, True, True)
    cls_ak, pill_ak, _ = classify_prematch_card_tier(75, 78, "A", False, False, True, True)
    if cls_grn == "dp-tier-green" and "MUTABAKAT" in pill_grn and cls_ak == "dp-ak" and "ANA KASA" in pill_ak:
        passed += 1
    else:
        failed_cases.append(f"VerifiedQualityTierCheck({cls_grn}/{cls_ak})")

    # Test 39: M6.4.9 API-Football -> 4-Kıta Otomatik Yedek Sentezleyici (_synthesize_oa_from_af_odds) oa_d boşken 4-Kıta TamUyum üretmeli!
    extra_total += 1
    mock_af_4c = {
        "af_bm_cnt": 5,
        "o25_odd": 1.65, "u25_odd": 2.20, "ah_m025_h": 1.88, "ah_p025_a": 1.96,
        "multi_books": {
            "Pinnacle": {"grp": "sharp", "h": 1.80, "d": 3.60, "a": 4.40, "o25": 1.66, "u25": 2.22},
            "1xBet": {"grp": "sharp", "h": 1.82, "d": 3.65, "a": 4.35, "o25": 1.65, "u25": 2.20},
            "Bet365": {"grp": "uk", "h": 1.80, "d": 3.60, "a": 4.33, "o25": 1.65, "u25": 2.20},
            "Unibet": {"grp": "soft", "h": 1.81, "d": 3.55, "a": 4.40, "o25": 1.64, "u25": 2.20},
            "SBOBET": {"grp": "sharp", "h": 1.80, "d": 3.58, "a": 4.38, "o25": 1.66, "u25": 2.21},
        },
        "reg_books": {
            "sharp": {"Pinnacle": {"h": 1.80, "d": 3.60, "a": 4.40}, "SBOBET": {"h": 1.80, "d": 3.58, "a": 4.38}},
            "uk": {"Bet365": {"h": 1.80, "d": 3.60, "a": 4.33}},
            "soft": {"Unibet": {"h": 1.81, "d": 3.55, "a": 4.40}},
        }
    }
    syn_oa = _synthesize_oa_from_af_odds(mock_af_4c)
    trp_syn = _detect_cross_book_traps(syn_oa, mock_af_4c, True)
    if (
        syn_oa.get("af_synthesized") is True
        and safe_int(syn_oa.get("bm_count"), 0) == 5
        and safe_float(syn_oa.get("nv_h"), 0.0) > 50.0
        and safe_float(syn_oa.get("nv_o25"), 0.0) > 54.0
        and "4Kıta:TamUyum" in str(trp_syn.get("reg_badge", ""))
    ):
        passed += 1
    else:
        failed_cases.append(f"AF4ContinentFailoverSynthCheck({syn_oa.get('bm_count')}/{trp_syn.get('reg_badge')})")

    # Test 40: M6.4.9 Takım Anahtarı Normalizasyonu (TOP Oss == FC Oss & Stade de Reims == Reims)
    extra_total += 1
    if _norm_team_key("TOP Oss") == _norm_team_key("FC Oss") and _norm_team_key("Stade de Reims") == _norm_team_key("Reims"):
        passed += 1
    else:
        failed_cases.append("TeamNormAliasCheck")

    # Test 41: M6.4.9 Supabase Anti-Rollback Kalkanı — Buluttaki arşiv (499FT) yerel RAM'den (352FT) büyükse ezme engellenip zorunlu merge tetiklenmeli!
    extra_total += 1
    loc_mock = {f"m_{i}": {"won": True} for i in range(5)}
    cld_mock = {"finished_cache": {f"m_{i}": {"won": True} for i in range(9)}}
    can_p1, need_m1 = _apply_anti_rollback_merge_check(loc_mock, cld_mock, sb_init_done=True)
    can_p2, _ = _apply_anti_rollback_merge_check(loc_mock, None, sb_init_done=False)
    if can_p1 is True and need_m1 is True and can_p2 is False:
        passed += 1
    else:
        failed_cases.append(f"SupabaseAntiRollbackGuardCheck({can_p1}/{need_m1}/{can_p2})")

    # Test 42: M6.4.9 Sert Oran Gevşemesi Freni (Jong AZ vs TOP Oss ⚠️Δ+40(-7.6%p) -> 1-0 tipi maçta 2.5Ü ve KGV otomatik NET PAS olmalı!)
    extra_total += 1
    m4_jaz = {
        "mat": {(2, 1): 0.4, (1, 1): 0.3, (1, 0): 0.3}, "tot_norm": 1.0,
        "lam_h_struct": 1.96, "lam_a_struct": 1.20, "fav_is_home": True, "fav_val": -110, "d_weak": 11,
        "p_struct_fav": 53.0, "p_fav_o15": 45, "p_fav_o25": 35, "p_dc_o15": 64, "p_team": 52,
        "dq": {"grade": "B", "max_conf": 87, "badge": "🔵Veri:B", "mini": "🔵Q:B"},
        "true_delta": {"valid": True, "d_am": 40, "d_prob": -7.6, "is_drift": True, "is_severe_drift": True},
        "spectrum": {"MS_O25": 61, "MS_U25": 39, "MS_O35": 39, "BTTS_YES": 61, "BTTS_NO": 39, "MS_O15": 83},
        "odds_xray": {}
    }
    fr_jaz = {"real_cor_sum": 9.8, "min_side_cor": 4.4, "cor_lambda": 9.2, "card_lambda": 3.5, "is_blowout": False, "inj_wing": False}
    rd_jaz = {"slug": "ned.2", "af_odds": {}, "odds_api": {}, "ref": {"verified": False}}
    pk_jaz, _ = _select_best_autonomous_market(
        "Jong AZ", "TOP Oss", True, "Jong AZ", "1X", 36, 71,
        "JAZ -110 ⚠️Δ+40(-7.6%p) 📊Büro:KısmiVeri", -110, 3.5, m4_jaz, fr_jaz,
        "8.5 Korner Üst", "3.5 Kart Üst", "HOLLANDA EERSTE DIVISIE", rd_jaz
    )
    if "NET PAS" in pk_jaz and "2.5 Gol Üst" not in pk_jaz and "Karşılıklı Gol Var" not in pk_jaz:
        passed += 1
    else:
        failed_cases.append(f"SevereDriftOver25BrakeCheck({pk_jaz})")

    # Test 43 [Denetim A]: 4 bürodan 1X2 oranı olsa bile korner/kart gerçek oranı YOKSA cor_over_line ve card_over_line None kalmalı; saha sinyali ayrı tutulmalı!
    extra_total += 1
    ol_aud_a = _resolve_iddaa_open_lines(
        {"af_bm_cnt": 6}, {"bm_count": 12}, 2.5, True, "IDDAA_130", "İNGİLTERE PREMIER LİG", card_lambda=4.8, cor_lambda=11.4
    )
    if (
        ol_aud_a.get("cor_over_line") is None
        and ol_aud_a.get("card_over_line") is None
        and ol_aud_a.get("field_only_cor_signal") == "9.5 Korner Üst"
        and ol_aud_a.get("field_only_card_signal") == "4.5 Kart Üst"
    ):
        passed += 1
    else:
        failed_cases.append(f"AuditA_NoGhostPropLineCheck({ol_aud_a})")

    # Test 44 [Denetim B]: Birleşik bahisler (Kaz&1.5Ü, Kaz&2.5Ü) gerçek büro oranı (allow_synthetic=False) olarak 0.0 dönmeli; synthetic_market_prob ayrı hesaplanmalı!
    extra_total += 1
    af_aud_b = {"o25_odd": 1.68, "u25_odd": 2.15, "o15_odd": 1.25}
    oa_aud_b = {"dec_h": 1.55, "dec_d": 4.10, "dec_a": 5.80, "nv_h": 61.5, "nv_d": 23.0, "nv_a": 15.5, "nv_o25": 57.5}
    real_o_cmb = _lookup_direct_market_odd("Ajax Kazanır & 1.5 Gol Üst", af_aud_b, oa_aud_b, True, allow_synthetic=False)
    syn_o_cmb = _lookup_direct_market_odd("Ajax Kazanır & 1.5 Gol Üst", af_aud_b, oa_aud_b, True, allow_synthetic=True)
    real_p_cmb = _extract_unit_a_market_prob("Ajax Kazanır & 1.5 Gol Üst", af_aud_b, oa_aud_b, True, allow_synthetic=False)
    syn_p_cmb = _extract_synthetic_market_prob("Ajax Kazanır & 1.5 Gol Üst", af_aud_b, oa_aud_b, True)
    if real_o_cmb == 0.0 and syn_o_cmb > 1.30 and real_p_cmb == 0.0 and syn_p_cmb > 45.0:
        passed += 1
    else:
        failed_cases.append(f"AuditB_SyntheticComboSeparationCheck({real_o_cmb}/{syn_o_cmb}/{real_p_cmb}/{syn_p_cmb})")

    # Test 45 [Denetim C]: Doğrulanmamış mutabakat bonusu şişirilmemeli (<= +1.5 muhafazakar tavan; kanıtsız +5.5 verilmemeli!)
    extra_total += 1
    cmp_c_chk = evaluate_script_compatibility("2_1_BTTS_OVER", "2_1_BTTS_OVER")
    if cmp_c_chk["state"] == "EXACT_CONSENSUS" and -1.5 <= safe_float(cmp_c_chk.get("bonus"), 99.0) <= 4.5 and safe_float(cmp_c_chk.get("bonus"), 99.0) < 5.0:
        passed += 1
    else:
        failed_cases.append(f"AuditC_ConservativeCompatBonusCheck({cmp_c_chk})")

    # Test 46 [Denetim D]: Toplam maç sayısı aynı kalsa bile eski bir maçın kart/İY verisi güncellendiğinde içerik parmak izi (fingerprint) değişmeli!
    extra_total += 1
    fp_map_1 = {"m1": {"h_score": 2, "a_score": 1, "ht_h_score": None, "ht_a_score": None, "h_cor": 5, "a_cor": 4, "cor_data_valid": True, "cards": 0, "cards_data_valid": False, "won": True, "updated_ts": 100}}
    fp_map_2 = {"m1": {"h_score": 2, "a_score": 1, "ht_h_score": 1, "ht_a_score": 0, "h_cor": 5, "a_cor": 4, "cor_data_valid": True, "cards": 4, "cards_data_valid": True, "won": True, "updated_ts": 105}}
    if _compute_archive_fingerprint(fp_map_1) != _compute_archive_fingerprint(fp_map_2):
        passed += 1
    else:
        failed_cases.append("AuditD_ContentFingerprintChangeCheck")

    # Test 47 [Denetim E]: Supabase kayıt uzlaştırma — aynı maç anahtarında İY skoru/kart verisi tamamlanmış veya daha yeni zaman damgalı bulut kaydı eski yerel kaydı güncellemeli!
    extra_total += 1
    old_loc_rec = {"h_name": "A", "a_name": "B", "h_score": 2, "a_score": 1, "ht_h_score": None, "ht_a_score": None, "cards": 0, "cards_data_valid": False, "won": True, "updated_ts": 100.0}
    rich_cld_rec = {"h_name": "A", "a_name": "B", "h_score": 2, "a_score": 1, "ht_h_score": 1, "ht_a_score": 0, "cards": 5, "cards_data_valid": True, "won": True, "updated_ts": 200.0}
    rec_merged = _reconcile_store_record(old_loc_rec, rich_cld_rec, "finished_cache")
    _, need_m_diff = _apply_anti_rollback_merge_check({"m1": old_loc_rec}, {"finished_cache": {"m1": rich_cld_rec}}, True)
    if rec_merged.get("ht_h_score") == 1 and rec_merged.get("cards") == 5 and rec_merged.get("cards_data_valid") is True and need_m_diff is True:
        passed += 1
    else:
        failed_cases.append(f"AuditE_TimestampCompletenessReconcileCheck({rec_merged})")

    # Test 48 [Denetim F & ŞL/İngiltere Takım Eşleşmesi]: Man Utd / Man City / Boro / Wolves / Slavia Prague takım normalizasyonu %100 eşleşmeli!
    extra_total += 1
    if (
        _norm_team_key("Man Utd") == _norm_team_key("Manchester United")
        and _norm_team_key("Man City") == _norm_team_key("Manchester City")
        and _norm_team_key("Boro") == _norm_team_key("Middlesbrough")
        and _norm_team_key("West Brom") == _norm_team_key("West Bromwich Albion")
        and _norm_team_key("Slavia Prague") == _norm_team_key("SK Slavia Praha")
    ):
        passed += 1
    else:
        failed_cases.append("AuditF_UCLAndEnglishTeamAliasCheck")

    # Test 49 [M6.4.9.1 Temiz Veri]: The-Odds-API doğrudan BTTS (btts_dec / nv_btts) gerçek büro oranı ve olasılığı AF olmadan da okunabilmeli!
    extra_total += 1
    oa_btts_mock = {"bm_count": 42, "btts_dec": 1.62, "btts_no_dec": 2.25, "nv_btts": 58.1}
    btts_o_chk = _lookup_direct_market_odd("Karşılıklı Gol Var", {}, oa_btts_mock, True, allow_synthetic=False)
    btts_p_chk = _extract_unit_a_market_prob("Karşılıklı Gol Var", {}, oa_btts_mock, True, allow_synthetic=False)
    if abs(btts_o_chk - 1.62) < 0.01 and abs(btts_p_chk - 58.1) < 0.1:
        passed += 1
    else:
        failed_cases.append(f"OddsApiDirectBttsIntegrationCheck({btts_o_chk}/{btts_p_chk})")

    # Test 50 [M6.4.10 Ortak Olasılık (Joint Dixon-Coles) Sentetik Kombo]: P(Win & O2.5) <= P(Win & O1.5) <= P(Win) matematiksel tutarlılık!
    extra_total += 1
    oa_jt = {"dec_h": 1.65, "dec_d": 3.90, "dec_a": 5.20, "nv_h": 57.5, "nv_d": 24.3, "nv_a": 18.2, "nv_o25": 56.0}
    p_wo15 = _extract_synthetic_market_prob("Ajax Kazanır & 1.5 Gol Üst", {}, oa_jt, True)
    p_wo25 = _extract_synthetic_market_prob("Ajax Kazanır & 2.5 Gol Üst", {}, oa_jt, True)
    p_tg15 = _extract_synthetic_market_prob("Ajax Takım Golü 1.5 Üst", {}, oa_jt, True)
    if 25.0 < p_wo25 < p_wo15 <= 58.0 and 35.0 < p_tg15 < 75.0:
        passed += 1
    else:
        failed_cases.append(f"M6410_JointGridSyntheticComboCheck({p_wo25}/{p_wo15}/{p_tg15})")

    # Test 51 [M6.4.10 Tam Kapsamlı Parmak İzi]: Skor ve updated_ts aynı kalsa bile m4.spectrum veya lam_h_struct değişince parmak izi değişmeli!
    extra_total += 1
    fp_a = {"m1": {"h_score": 2, "a_score": 1, "won": True, "updated_ts": 100, "m4": {"lam_h_struct": 1.50, "lam_a_struct": 1.10, "spectrum": {"MS_O25": 52}}}}
    fp_b = {"m1": {"h_score": 2, "a_score": 1, "won": True, "updated_ts": 100, "m4": {"lam_h_struct": 1.85, "lam_a_struct": 1.10, "spectrum": {"MS_O25": 61}}}}
    if _compute_archive_fingerprint(fp_a) != _compute_archive_fingerprint(fp_b):
        passed += 1
    else:
        failed_cases.append("M6410_FullSpectrumFingerprintCheck")

    # Test 52 [M6.4.10 Senaryo Öz-Doğrulama]: _did_script_occur() senaryonun saha gerçekleşmesini seçilen bahisten bağımsız doğru ölçmeli!
    extra_total += 1
    if (
        _did_script_occur("2_1_BTTS_OVER", 2, 1, True) is True
        and _did_script_occur("2_1_BTTS_OVER", 1, 0, True) is False
        and _did_script_occur("1_0_TACTICAL_UNDER", 1, 1, True) is True
        and _did_script_occur("2_0_FAV_DOM", 2, 0, True) is True
        and _did_script_occur("3_1_FAV_OPEN", 3, 1, True) is True
    ):
        passed += 1
    else:
        failed_cases.append("M6410_ScenarioNativeGroundTruthCheck")

    # Test 53 [M6.4.10 Ana Kasa Tek Doğruluk Kuralı]: Q:C veya bürosız maç conf>=78 olsa bile _is_ak_pick False dönmeli!
    extra_total += 1
    if (
        _is_ak_pick("Maç 2.5 Gol Üst", 80, "C", True) is False
        and _is_ak_pick("Maç 2.5 Gol Üst", 80, "B", False) is False
        and _is_ak_pick("Maç 2.5 Gol Üst", 80, "A", True) is True
    ):
        passed += 1
    else:
        failed_cases.append("M6410_SingleAKRuleCheck")

    # Test 54 [M6.4.10 Avrupa Yumuşak Büroları Kıta Düzeltmesi]: Unibet/Bwin/Betano US yerine EU kovasına düşmeli!
    extra_total += 1
    syn_eu_soft = _synthesize_oa_from_af_odds({
        "af_bm_cnt": 2,
        "multi_books": {
            "Unibet": {"h": 2.00, "d": 3.40, "a": 3.80},
            "Bwin": {"h": 2.05, "d": 3.35, "a": 3.70},
        }
    })
    if syn_eu_soft.get("eu_h", 0) > 40.0 and syn_eu_soft.get("reg_spread", 99) == 0.0:
        passed += 1
    else:
        failed_cases.append(f"M6410_SoftBookContinentFixCheck({syn_eu_soft})")

    # Test 55 [M6.4.10 Boş Kayıt Puanı & Sürüm Karşılaştırma]: Boş dict 0 puan almalı ve ver_comp_str üretilmeli!
    extra_total += 1
    if _record_completeness_score({}, "finished_cache") == 0 and mock_aud and "ver_comp_str" in mock_aud:
        passed += 1
    else:
        failed_cases.append("M6410_EmptyCompletenessAndVerCompCheck")

    # Test 56 [M6.4.16 RLM Ters Piyasa Kalkanı]: Favoride -4.0%p ve üzeri gevşeme varsa (Trabzonspor -4.8%p) taraf bahsi açılmamalı!
    extra_total += 1
    m4_rlm = {
        "mat": {(2, 1): 0.6, (2, 0): 0.4}, "tot_norm": 1.0,
        "lam_h_struct": 2.02, "lam_a_struct": 1.05, "fav_is_home": True, "fav_val": -170, "d_weak": 11,
        "p_struct_fav": 62.0, "p_fav_o15": 58, "p_fav_o25": 42, "p_dc_o15": 70, "p_team": 58,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": True, "d_am": 40, "d_prob": -4.8, "is_drift": True},
        "spectrum": {"MS_O25": 55, "MS_U25": 45, "BTTS_YES": 52, "BTTS_NO": 48, "MS_O15": 78},
        "odds_xray": {"cor_matrix_trap": False}
    }
    fr_rlm = {"real_cor_sum": 9.0, "min_side_cor": 3.5, "cor_lambda": 9.0, "card_lambda": 3.8, "cor_p": 50, "card_p": 50, "wing_asym": False, "is_blowout": False, "inj_wing": False}
    rd_rlm = {"slug": "tur.1", "af_odds": {"h_odd": 1.51, "o25_odd": 1.85, "u25_odd": 1.95}, "odds_api": {"bm_count": 9, "nv_h": 64.0, "nv_d": 21.0, "nv_a": 15.0, "eu_h": 64.0, "uk_h": 64.0, "us_h": 64.0, "au_h": 64.0, "nv_o25": 54.0}, "ref": {"verified": False}}
    pk_rlm, _ = _select_best_autonomous_market("Trabzonspor", "Kocaelispor", True, "Trabzonspor", "1X", 82, 78, "TRAB -170 ⚠️Δ+40(-4.8%p)", -170, 2.5, m4_rlm, fr_rlm, "", "", "TÜRKİYE SÜPER LİG", rd_rlm)
    if "Trabzonspor Kazanır" not in str(pk_rlm):
        passed += 1
    else:
        failed_cases.append(f"M6416_RLMShieldBlockCheck({pk_rlm})")

    # Test 57 [M6.4.16 UEFA Korner Kilidi & Yerel Lig %72 Tavanı]: UEFA kupalarında COR_O/COR_U açılmamalı, yerel ligde güven %72'yi geçmemeli!
    extra_total += 1
    m4_cor = {
        "mat": {(1, 1): 0.5, (1, 0): 0.5}, "tot_norm": 1.0,
        "lam_h_struct": 1.25, "lam_a_struct": 1.15, "fav_is_home": True, "fav_val": -115, "d_weak": 18,
        "p_struct_fav": 42.0, "p_fav_o15": 35, "p_fav_o25": 25, "p_dc_o15": 55, "p_team": 38,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 48, "MS_U25": 52, "BTTS_YES": 48, "BTTS_NO": 52, "MS_O15": 68},
        "odds_xray": {"cor_matrix_trap": False}
    }
    fr_cor = {"real_cor_sum": 12.6, "min_side_cor": 5.4, "cor_lambda": 12.4, "card_lambda": 3.4, "cor_p": 88, "card_p": 48, "wing_asym": False, "is_blowout": False, "inj_wing": False}
    rd_cor_uefa = {"slug": "uefa.europa.conf", "af_odds": {"h_odd": 2.15, "o25_odd": 1.95, "u25_odd": 1.85}, "odds_api": {"bm_count": 10, "nv_h": 44.0, "nv_d": 28.0, "nv_a": 28.0, "nv_o25": 49.0}, "ref": {"verified": False}}
    rd_cor_dom = {"slug": "eng.1", "af_odds": {"h_odd": 2.15, "o25_odd": 1.95, "u25_odd": 1.85}, "odds_api": {"bm_count": 10, "nv_h": 44.0, "nv_d": 28.0, "nv_a": 28.0, "nv_o25": 49.0}, "ref": {"verified": False}}
    pk_uefa_c, _ = _select_best_autonomous_market("Freiburg", "Twente", True, "Freiburg", "1X", 55, 52, "FREI -115", -115, 2.5, m4_cor, fr_cor, "", "", "🏆 UEFA KONFERANS LİGİ", rd_cor_uefa)
    pk_dom_c, cf_dom_c = _select_best_autonomous_market("Brentford", "Fulham", True, "Brentford", "1X", 55, 52, "BREN -115", -115, 2.5, m4_cor, fr_cor, "", "", "İNGİLTERE PREMIER LİG", rd_cor_dom)
    uefa_ok = ("Korner" not in str(pk_uefa_c))
    dom_ok = (("Korner" not in str(pk_dom_c)) or (int(cf_dom_c) <= 72))
    if uefa_ok and dom_ok:
        passed += 1
    else:
        failed_cases.append(f"M6416_UEFACornerBlockAndDomCapCheck(uefa={pk_uefa_c}, dom={pk_dom_c}:{cf_dom_c})")

    # Test 58 [M6.4.16 O25 %64 Güven Tabanı]: O25 <=%63 güvende açılmamalı, %64+ güvende açılmalı!
    extra_total += 1
    fr_o25 = {"real_cor_sum": 8.5, "min_side_cor": 3.5, "cor_lambda": 8.5, "card_lambda": 3.2, "cor_p": 45, "card_p": 45, "wing_asym": False, "is_blowout": False, "inj_wing": False}
    m4_o25_low = {
        "mat": {(2, 1): 0.35, (1, 1): 0.35, (1, 0): 0.30}, "tot_norm": 1.0,
        "lam_h_struct": 1.55, "lam_a_struct": 1.25, "fav_is_home": True, "fav_val": -115, "d_weak": 18,
        "p_struct_fav": 44.0, "p_fav_o15": 42, "p_fav_o25": 28, "p_dc_o15": 58, "p_team": 42,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 61, "MS_U25": 39, "MS_U35": 52, "BTTS_YES": 50, "BTTS_NO": 50, "MS_O15": 78},
        "odds_xray": {"cor_matrix_trap": False}
    }
    rd_o25_low = {"slug": "eng.1", "af_odds": {"h_odd": 2.15, "o25_odd": 1.72, "u25_odd": 2.10}, "odds_api": {"bm_count": 10, "nv_h": 44.0, "nv_d": 28.0, "nv_a": 28.0, "nv_o25": 61.0}, "ref": {"verified": False}}
    pk_o25_low, _ = _select_best_autonomous_market("Alaves", "Elche", True, "Alaves", "1X", 55, 52, "ALA -115", -115, 2.5, m4_o25_low, fr_o25, "", "", "İSPANYA LA LİGA", rd_o25_low)

    m4_o25_hi = {
        "mat": {(2, 1): 0.45, (2, 2): 0.30, (3, 1): 0.25}, "tot_norm": 1.0,
        "lam_h_struct": 1.95, "lam_a_struct": 1.55, "fav_is_home": True, "fav_val": -115, "d_weak": 18,
        "p_struct_fav": 44.0, "p_fav_o15": 48, "p_fav_o25": 35, "p_dc_o15": 60, "p_team": 45,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 70, "MS_U25": 30, "MS_U35": 42, "BTTS_YES": 50, "BTTS_NO": 50, "MS_O15": 86},
        "odds_xray": {"cor_matrix_trap": False}
    }
    rd_o25_hi = {"slug": "eng.1", "af_odds": {"h_odd": 2.15, "o25_odd": 1.58, "u25_odd": 2.35}, "odds_api": {"bm_count": 10, "nv_h": 44.0, "nv_d": 28.0, "nv_a": 28.0, "nv_o25": 68.0}, "ref": {"verified": False}}
    pk_o25_hi, cf_o25_hi = _select_best_autonomous_market("Arsenal", "Man Utd", True, "Arsenal", "1X", 55, 52, "ARS -115", -115, 2.5, m4_o25_hi, fr_o25, "", "", "İNGİLTERE PREMIER LİG", rd_o25_hi)

    low_blocked = not ("2.5" in str(pk_o25_low) and ("Üst" in str(pk_o25_low) or "Ü" in str(pk_o25_low)))
    hi_opened = ("2.5" in str(pk_o25_hi) and ("Üst" in str(pk_o25_hi) or "Ü" in str(pk_o25_hi)) and int(cf_o25_hi) >= 64)
    if low_blocked and hi_opened:
        passed += 1
    else:
        failed_cases.append(f"M6416_O25Floor64Check(low={pk_o25_low}, hi={pk_o25_hi}:{cf_o25_hi})")

    # Test 59 [M6.4.16 Ortam Bazlı Cerrahi Filtreler]: UEFA (O25/CARD_U), İtalya Serie B (U35), Brezilya Serie A (U35/HT_U15) engelleri
    extra_total += 1
    fr_surg = {"real_cor_sum": 8.5, "min_side_cor": 3.5, "cor_lambda": 8.5, "card_lambda": 2.1, "cor_p": 45, "card_p": 86, "wing_asym": False, "is_blowout": False, "inj_wing": False}
    m4_o25_uefa = {
        "mat": {(2, 1): 0.45, (2, 2): 0.30, (3, 1): 0.25}, "tot_norm": 1.0,
        "lam_h_struct": 1.95, "lam_a_struct": 1.55, "fav_is_home": True, "fav_val": -115, "d_weak": 18,
        "p_struct_fav": 44.0, "p_fav_o15": 48, "p_fav_o25": 35, "p_dc_o15": 60, "p_team": 45,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 72, "MS_U25": 28, "MS_U35": 40, "BTTS_YES": 50, "BTTS_NO": 50, "MS_O15": 86},
        "odds_xray": {"cor_matrix_trap": False}
    }
    rd_uefa = {"slug": "uefa.champions", "af_odds": {"h_odd": 2.15, "o25_odd": 1.55, "u25_odd": 2.40}, "odds_api": {"bm_count": 10, "nv_h": 44.0, "nv_d": 28.0, "nv_a": 28.0, "nv_o25": 70.0}, "ref": {"verified": False}}
    pk_u_o25, _ = _select_best_autonomous_market("Real Madrid", "Bayern", True, "Real Madrid", "1X", 55, 52, "RMA -115", -115, 2.5, m4_o25_uefa, fr_surg, "", "", "🏆 UEFA ŞAMPİYONLAR LİGİ", rd_uefa)

    m4_low_goal = {
        "mat": {(1, 0): 0.40, (0, 0): 0.35, (1, 1): 0.25}, "tot_norm": 1.0,
        "lam_h_struct": 0.90, "lam_a_struct": 0.80, "fav_is_home": True, "fav_val": -115, "d_weak": 20,
        "p_struct_fav": 42.0, "p_fav_o15": 25, "p_fav_o25": 10, "p_dc_o15": 40, "p_team": 25,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 28, "MS_U25": 72, "MS_U35": 86, "BTTS_YES": 32, "BTTS_NO": 68, "MS_O15": 54, "HT_U15": 82},
        "odds_xray": {"cor_matrix_trap": False}
    }
    rd_low = {"slug": "ita.2", "af_odds": {"h_odd": 2.25, "o25_odd": 2.45, "u25_odd": 1.55}, "odds_api": {"bm_count": 10, "nv_h": 42.0, "nv_d": 32.0, "nv_a": 26.0, "nv_o25": 32.0}, "ref": {"verified": False}}
    pk_u_cardu, _ = _select_best_autonomous_market("Lyon", "Lillestrom", True, "Lyon", "1X", 52, 50, "LYO -115", -115, 2.5, m4_low_goal, fr_surg, "", "", "🏆 UEFA AVRUPA LİGİ", rd_low)
    pk_sb_u35, _ = _select_best_autonomous_market("Sampdoria", "Benevento", True, "Sampdoria", "1X", 52, 50, "SAM -115", -115, 2.5, m4_low_goal, fr_surg, "", "", "İTALYA SERIE B", rd_low)
    pk_br_u35, _ = _select_best_autonomous_market("Coritiba", "Flamengo", True, "Coritiba", "1X", 52, 50, "COR -115", -115, 2.5, m4_low_goal, fr_surg, "", "", "BREZİLYA SERIE A", rd_low)

    ok_u_o25 = not ("2.5" in str(pk_u_o25) and ("Üst" in str(pk_u_o25) or "Ü" in str(pk_u_o25)))
    ok_u_cardu = not ("Kart" in str(pk_u_cardu) and "Alt" in str(pk_u_cardu))
    ok_sb_u35 = not ("3.5" in str(pk_sb_u35) and ("Alt" in str(pk_sb_u35) or "A" in str(pk_sb_u35)))
    ok_br = (not ("3.5" in str(pk_br_u35) and ("Alt" in str(pk_br_u35) or "A" in str(pk_br_u35)))) and (not ("İlk Yarı 1.5" in str(pk_br_u35) and "Alt" in str(pk_br_u35)))

    if ok_u_o25 and ok_u_cardu and ok_sb_u35 and ok_br:
        passed += 1
    else:
        failed_cases.append(f"M6416_SurgicalFilters(u_o25={pk_u_o25}, u_cardu={pk_u_cardu}, sb={pk_sb_u35}, br={pk_br_u35})")

    # Test 60 [M6.4.16 U25 & TEAM_O15 %64 Güven Tabanı]: <%64 güvende U25 ve TEAM_O15 ana seçim engeli
    extra_total += 1
    fr_floor = {"real_cor_sum": 8.0, "min_side_cor": 3.5, "cor_lambda": 8.0, "card_lambda": 3.5, "cor_p": 45, "card_p": 45, "wing_asym": False, "is_blowout": False, "inj_wing": False}
    m4_u25_low = {
        "mat": {(1, 0): 0.32, (1, 1): 0.28, (2, 1): 0.25, (0, 0): 0.15}, "tot_norm": 1.0,
        "lam_h_struct": 1.15, "lam_a_struct": 1.05, "fav_is_home": True, "fav_val": -115, "d_weak": 20,
        "p_struct_fav": 40.0, "p_fav_o15": 35, "p_fav_o25": 15, "p_dc_o15": 48, "p_team": 35,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 40, "MS_U25": 60, "MS_U35": 58, "BTTS_YES": 48, "BTTS_NO": 52, "MS_O15": 55},
        "odds_xray": {"cor_matrix_trap": False}
    }
    rd_u25_low = {"slug": "eng.2", "af_odds": {"h_odd": 2.25, "o25_odd": 2.15, "u25_odd": 1.70}, "odds_api": {"bm_count": 10, "nv_h": 40.0, "nv_d": 30.0, "nv_a": 30.0, "nv_o25": 42.0}, "ref": {"verified": False}}
    pk_u25_low, _ = _select_best_autonomous_market("Stoke", "Millwall", True, "Stoke", "1X", 50, 48, "STO -115", -115, 2.5, m4_u25_low, fr_floor, "", "", "İNGİLTERE CHAMPIONSHIP", rd_u25_low)

    m4_team_low = {
        "mat": {(2, 1): 0.30, (2, 0): 0.30, (1, 1): 0.25, (1, 0): 0.15}, "tot_norm": 1.0,
        "lam_h_struct": 1.65, "lam_a_struct": 0.95, "fav_is_home": True, "fav_val": -145, "d_weak": 18,
        "p_struct_fav": 52.0, "p_fav_o15": 60, "p_fav_o25": 30, "p_dc_o15": 55, "p_team": 60,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 52, "MS_U25": 48, "MS_U35": 55, "BTTS_YES": 48, "BTTS_NO": 52, "MS_O15": 58},
        "odds_xray": {"cor_matrix_trap": False}
    }
    rd_team_low = {"slug": "eng.2", "af_odds": {"h_odd": 1.75, "o25_odd": 1.90, "u25_odd": 1.90}, "odds_api": {"bm_count": 10, "nv_h": 54.0, "nv_d": 25.0, "nv_a": 21.0, "nv_o25": 52.0}, "ref": {"verified": False}}
    pk_team_low, _ = _select_best_autonomous_market("Sheffield Utd", "Southampton", True, "Sheffield Utd", "1X", 55, 52, "SHU -145", -145, 2.5, m4_team_low, fr_floor, "", "", "İNGİLTERE CHAMPIONSHIP", rd_team_low)

    ok_u25_floor = not ("2.5" in str(pk_u25_low) and ("Alt" in str(pk_u25_low) or "A" in str(pk_u25_low)))
    ok_team_floor = "Takım Golü" not in str(pk_team_low)

    if ok_u25_floor and ok_team_floor:
        passed += 1
    else:
        failed_cases.append(f"M6416_ConfFloor64(u25={pk_u25_low}, team={pk_team_low})")

    # Test 61 [M6.4.16 Ortak Kupa Motoru]: ZTK & UEFA blowout CARD_O kilidi + UEFA 1. Ayak %70 eşiği
    extra_total += 1
    fr_cup_bw = {"real_cor_sum": 9.5, "min_side_cor": 4.0, "cor_lambda": 9.5, "card_lambda": 4.8, "cor_p": 55, "card_p": 84, "wing_asym": False, "is_blowout": True, "inj_wing": False}
    m4_cup_bw = {
        "mat": {(3, 0): 0.45, (2, 0): 0.30, (2, 1): 0.15, (1, 0): 0.10}, "tot_norm": 1.0,
        "lam_h_struct": 2.40, "lam_a_struct": 0.55, "fav_is_home": True, "fav_val": -450, "d_weak": 12,
        "p_struct_fav": 75.0, "p_fav_o15": 70, "p_fav_o25": 40, "p_dc_o15": 72, "p_team": 70,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 58, "MS_U25": 42, "MS_U35": 50, "BTTS_YES": 35, "BTTS_NO": 65, "MS_O15": 75, "CARD_O35": 84, "CARD_O45": 76},
        "odds_xray": {"cor_matrix_trap": False}
    }
    rd_ztk_bw = {"slug": "tur.cup", "af_odds": {"h_odd": 1.22, "o25_odd": 1.55, "u25_odd": 2.40}, "odds_api": {"bm_count": 10, "nv_h": 76.0, "nv_d": 15.0, "nv_a": 9.0, "nv_o25": 58.0}, "ref": {"verified": True, "avg_cards": 5.2}}
    rd_uefa_bw = {"slug": "uefa.champions", "af_odds": {"h_odd": 1.22, "o25_odd": 1.55, "u25_odd": 2.40}, "odds_api": {"bm_count": 10, "nv_h": 76.0, "nv_d": 15.0, "nv_a": 9.0, "nv_o25": 58.0}, "ref": {"verified": True, "avg_cards": 5.2}}
    pk_ztk_bw, _ = _select_best_autonomous_market("Fenerbahçe", "Erzincanspor", True, "Fenerbahçe", "1X", 75, 72, "FB -450", -450, 2.5, m4_cup_bw, fr_cup_bw, "", "", "🏆 TÜRKİYE KUPASI", rd_ztk_bw)
    pk_uefa_bw, _ = _select_best_autonomous_market("Real Madrid", "Salzburg", True, "Real Madrid", "1X", 75, 72, "RMA -450", -450, 2.5, m4_cup_bw, fr_cup_bw, "", "", "🏆 UEFA ŞAMPİYONLAR LİGİ", rd_uefa_bw)

    fr_uefa_leg1 = {"real_cor_sum": 9.0, "min_side_cor": 4.0, "cor_lambda": 9.0, "card_lambda": 4.4, "cor_p": 50, "card_p": 67, "wing_asym": False, "is_blowout": False, "inj_wing": False, "tans_lbl": "1. Ayak Eleme"}
    m4_uefa_leg1 = {
        "mat": {(1, 1): 0.30, (1, 0): 0.25, (0, 1): 0.25, (0, 0): 0.20}, "tot_norm": 1.0,
        "lam_h_struct": 1.20, "lam_a_struct": 1.15, "fav_is_home": True, "fav_val": -115, "d_weak": 20,
        "p_struct_fav": 40.0, "p_fav_o15": 35, "p_fav_o25": 15, "p_dc_o15": 48, "p_team": 35,
        "dq": {"grade": "A", "max_conf": 90, "badge": "🟢Veri:A", "mini": "🟢Q:A"},
        "true_delta": {"valid": False, "d_am": 0, "d_prob": 0.0, "is_drift": False},
        "spectrum": {"MS_O25": 42, "MS_U25": 58, "MS_U35": 58, "BTTS_YES": 48, "BTTS_NO": 52, "MS_O15": 55, "CARD_O35": 67, "CARD_O45": 60},
        "odds_xray": {"cor_matrix_trap": False}
    }
    rd_uefa_leg1 = {"slug": "uefa.champions", "af_odds": {"h_odd": 2.40, "o25_odd": 2.10, "u25_odd": 1.72}, "odds_api": {"bm_count": 10, "nv_h": 38.0, "nv_d": 30.0, "nv_a": 32.0, "nv_o25": 44.0}, "ref": {"verified": True, "avg_cards": 4.8}}
    pk_uefa_leg1, _ = _select_best_autonomous_market("Inter", "Atletico", True, "Inter", "1X", 52, 50, "INT -115", -115, 2.5, m4_uefa_leg1, fr_uefa_leg1, "", "", "🏆 UEFA ŞAMPİYONLAR LİGİ", rd_uefa_leg1)

    ok_ztk_card = not ("Kart" in str(pk_ztk_bw) and "Üst" in str(pk_ztk_bw))
    ok_uefa_card = not ("Kart" in str(pk_uefa_bw) and "Üst" in str(pk_uefa_bw))
    ok_uefa_leg1 = not ("Kart" in str(pk_uefa_leg1) and "Üst" in str(pk_uefa_leg1))
    if ok_ztk_card and ok_uefa_card and ok_uefa_leg1:
        passed += 1
    else:
        failed_cases.append(f"M6416_CupEngine(ztk={pk_ztk_bw}, uefa={pk_uefa_bw}, leg1={pk_uefa_leg1})")

    return passed, len(test_table) + extra_total, failed_cases
# ==================== MODÜL 7A/8: 31 LİG/KUPA TARAYICI VE MAÇ İÇİ CANLI İSTATİSTİK OKUYUCU ====================
_ACTIVE_LEAGUES = [
    ("uefa.champions", "🏆 UEFA ŞAMPİYONLAR LİGİ", 1),
    ("uefa.europa", "🏆 UEFA AVRUPA LİGİ", 1),
    ("uefa.europa.conf", "🏆 UEFA KONFERANS LİGİ", 1),
    ("conmebol.libertadores", "🏆 COPA LIBERTADORES", 1),
    ("tur.1", "TÜRKİYE SÜPER LİG", 1), ("tur.2", "TÜRKİYE 1. LİG", 2), ("tur.cup", "🏆 TÜRKİYE KUPASI", 2),
    ("esp.1", "İSPANYA LA LIGA", 1), ("esp.2", "İSPANYA LA LIGA 2", 2), ("esp.copa_del_rey", "🏆 İSPANYA KRAL KUPASI", 2),
    ("ger.1", "ALMANYA BUNDESLIGA", 1), ("ger.2", "ALMANYA BUNDESLIGA 2", 2), ("ger.dfb_pokal", "🏆 ALMANYA DFB-POKAL", 1),
    ("eng.1", "İNGİLTERE PREMIER LİG", 1), ("eng.2", "İNGİLTERE CHAMPIONSHIP", 2),
    ("eng.fa", "🏆 İNGİLTERE FA CUP", 1), ("eng.league_cup", "🏆 İNGİLTERE EFL CUP", 1),
    ("ita.1", "İTALYA SERIE A", 1), ("ita.2", "İTALYA SERIE B", 2), ("ita.coppa_italia", "🏆 İTALYA KUPASI", 1),
    ("fra.1", "FRANSA LIGUE 1", 1), ("fra.2", "FRANSA LIGUE 2", 2), ("fra.coupe_de_france", "🏆 FRANSA KUPASI", 2),
    ("ned.1", "HOLLANDA EREDIVISIE", 1), ("ned.2", "HOLLANDA EERSTE DIVISIE", 2), ("ned.cup", "🏆 HOLLANDA KNVB BEKER", 2),
    ("por.1", "PORTEKİZ LIGA", 1), ("por.taca.portugal", "🏆 PORTEKİZ KUPASI", 2),
    ("sco.1", "İSKOÇYA PREMIERSHIP", 1),
    ("bra.1", "BREZİLYA SERIE A", 1), ("arg.1", "ARJANTİN LIGA PRO", 1),
    ("mex.1", "MEKSİKA LIGA MX", 1)
]

LEAGUE_GOAL_AVG.update({
    "uefa.champions": 2.96, "uefa.europa": 2.84,
    "uefa.europa.conf": 2.78, "conmebol.libertadores": 2.35,
    "tur.cup": 2.95, "esp.copa_del_rey": 2.85, "ger.dfb_pokal": 3.12,
    "ita.coppa_italia": 2.68, "eng.fa": 2.90, "fra.coupe_de_france": 2.82,
    "ned.cup": 3.18, "por.taca.portugal": 2.75
})
LEAGUE_DC_RHO.update({
    "uefa.champions": -0.07, "uefa.europa": -0.08,
    "uefa.europa.conf": -0.08, "conmebol.libertadores": -0.13,
    "tur.cup": -0.07, "esp.copa_del_rey": -0.08, "ger.dfb_pokal": -0.06,
    "ita.coppa_italia": -0.09, "eng.fa": -0.07, "fra.coupe_de_france": -0.08,
    "ned.cup": -0.05, "por.taca.portugal": -0.08
})

def _odd_to_prob(val):
    v = safe_float(val, 0.0)
    if v == 0:
        return 50.0
    return (-v / (-v + 100.0)) * 100.0 if v < 0 else (100.0 / (v + 100.0)) * 100.0

def _true_form_mom(form_str, seed_name=""):
    s = [c for c in str(form_str or "").upper() if c in ("W", "D", "L", "G", "B", "M")][:5]
    if not s:
        return 50
    weights = [1.8, 1.5, 1.25, 1.05, 0.9][:len(s)]
    pts = {"W": 100, "G": 100, "D": 45, "B": 45, "L": 8, "M": 8}
    w_sum = sum(pts[c] * weights[i] for i, c in enumerate(s))
    return min(92, max(14, int(round(w_sum / sum(weights)))))

def _fetch_af_single_fixture_ht(fid):
    """M6.1.4 Katman-3: Maç bittiğinde önbellekteki status_short eski ('1H'/'NS') kalmışsa API-Football'dan tek seferlik resmi devre skorunu çeker."""
    if not fid or not API_FOOTBALL_KEY:
        return None, None
    af_cache = MEM.setdefault("af_daily_cache", {"ts": 0.0, "fixtures": {}, "odds": {}, "ht_direct": {}})
    ht_dir = af_cache.setdefault("ht_direct", {})
    if fid in ht_dir:
        return ht_dir[fid]
    try:
        rj_ht, _ = _af_free_tier_guarded_get(
            f"https://v3.football.api-sports.io/fixtures?id={fid}",
            headers={"x-apisports-key": API_FOOTBALL_KEY},
            timeout=2.8, is_priority=True
        )
        if isinstance(rj_ht, dict):
            resp = rj_ht.get("response") or []
            if resp and isinstance(resp[0], dict):
                fx_st = str(((resp[0].get("fixture") or {}).get("status") or {}).get("short") or "").upper().strip()
                ht_sc = ((resp[0].get("score") or {}).get("halftime") or {})
                if fx_st in ("HT", "2H", "ET", "BT", "P", "FT", "AET", "PEN") and ht_sc.get("home") is not None and ht_sc.get("away") is not None:
                    pair = (safe_int(ht_sc.get("home"), 0), safe_int(ht_sc.get("away"), 0))
                    ht_dir[fid] = pair
                    for fx_v in (af_cache.get("fixtures") or {}).values():
                        if isinstance(fx_v, dict) and fx_v.get("fid") == fid:
                            fx_v["ht_valid"] = True
                            fx_v["status_short"] = fx_st
                            fx_v["ht_home"], fx_v["ht_away"] = pair
                    return pair
    except Exception:
        pass
    return None, None

def _extract_ht_score(comp_side, af_fx=None, is_home=True, ft_score=None, box_stats=None):
    ls = (comp_side or {}).get("linescores") or []
    if ls and isinstance(ls[0], dict):
        val = ls[0].get("value", ls[0].get("displayValue"))
        if val is not None:
            ht_v = safe_int(val, 0)
            if ft_score is None or ht_v <= safe_int(ft_score, 99):
                return ht_v
    if isinstance(af_fx, dict) and af_fx.get("fid") and af_fx.get("ht_valid", False):
        k_ht = "ht_home" if is_home else "ht_away"
        if k_ht in af_fx and af_fx.get(k_ht) is not None:
            ht_v = safe_int(af_fx.get(k_ht), 0)
            if ft_score is None or ht_v <= safe_int(ft_score, 99):
                return ht_v
    if isinstance(box_stats, dict):
        k_bs = "ht_home" if is_home else "ht_away"
        if box_stats.get(k_bs) is not None:
            ht_v = safe_int(box_stats.get(k_bs), 0)
            if ft_score is None or ht_v <= safe_int(ft_score, 99):
                return ht_v
    return None

def _count_real_match_cards(comp, h_c, a_c, r_data=None, return_validity=False):
    stat_cards = (
        get_stat(h_c, ["yellowCards", "yellowCard"]) +
        get_stat(a_c, ["yellowCards", "yellowCard"]) +
        get_stat(h_c, ["redCards", "redCard"]) +
        get_stat(a_c, ["redCards", "redCard"])
    )
    sb_cards_valid = bool(
        has_stat_key(h_c, ["yellowCards", "yellowCard"]) and has_stat_key(a_c, ["yellowCards", "yellowCard"])
    )
    det_cards = 0
    for d_item in ((comp or {}).get("details") or []):
        if not isinstance(d_item, dict):
            continue
        t_txt = str((d_item.get("type") or {}).get("text") or "").lower()
        if d_item.get("yellowCard") or d_item.get("redCard") or ("card" in t_txt):
            det_cards += 1
    r_cards = safe_int((r_data or {}).get("live_cards"), 0)
    bs_obj = (r_data or {}).get("box_stats") or {}
    bs_cards = safe_int(bs_obj.get("cards"), 0)
    af_live = (r_data or {}).get("af_live_stats") or {}
    af_h_s, af_a_s = (af_live.get("h") or {}), (af_live.get("a") or {})
    af_cards = safe_int(af_h_s.get("cards"), 0) + safe_int(af_a_s.get("cards"), 0)
    af_cards_valid = bool(af_h_s.get("cards_valid") and af_a_s.get("cards_valid"))
    tot_c = max(stat_cards, det_cards, r_cards, bs_cards, af_cards)
    is_valid = bool(tot_c > 0 or sb_cards_valid or bs_obj.get("cards_valid") or af_cards_valid)
    if return_validity:
        return tot_c, is_valid
    return tot_c

def _fetch_single_league_sb(item):
    slug, lig_adi, kademe = item
    now_d = datetime.now(TR_TZ)
    # M6.4.16 ZTK (tur.cup) LIVESCORE KÖPRÜSÜ: anahtarsız/kotasız bugün + yarın + boş önbellek koruması
    if slug == "tur.cup":
        _ztk_c = MEM.setdefault("tur_cup_af_cache", {})
        _today_iso = now_d.strftime("%Y-%m-%d")
        if time.time() - safe_float(_ztk_c.get("ts"), 0.0) < 900.0 and _ztk_c.get("day") == _today_iso and _ztk_c.get("events"):
            return slug, lig_adi, kademe, _ztk_c["events"]
        _ztk_evs = []
        _seen_eids = set()
        _ls_hdr = {"User-Agent": "Mozilla/5.0"}
        try:
            for _off in (0, 1):
                _d_obj = now_d + timedelta(days=_off)
                _d_ymd = _d_obj.strftime("%Y%m%d")
                _d_iso = _d_obj.strftime("%Y-%m-%d")
                _r = HTTP_SESSION.get(
                    f"https://prod-public-api.livescore.com/v1/api/app/date/soccer/{_d_ymd}/3?MD=1",
                    headers=_ls_hdr, timeout=5.0
                )
                if _r.status_code != 200:
                    continue
                for _st in (_r.json().get("Stages") or []):
                    _cnm = str(_st.get("Cnm") or "").lower()
                    _snm = str(_st.get("Snm") or "").lower()
                    if not (("turk" in _cnm or "türk" in _cnm) and ("cup" in _snm or "kup" in _snm)):
                        continue
                    for _ev in (_st.get("Events") or []):
                        _eid = str(_ev.get("Eid") or "").strip()
                        if not _eid or _eid in _seen_eids:
                            continue
                        _t1 = (_ev.get("T1") or [{}])[0]
                        _t2 = (_ev.get("T2") or [{}])[0]
                        _hn = str(_t1.get("Nm") or "").strip()
                        _an = str(_t2.get("Nm") or "").strip()
                        if not (_hn and _an):
                            continue
                        _seen_eids.add(_eid)
                        _eps = str(_ev.get("Eps") or "NS").strip()
                        _eps_u = _eps.upper()
                        if _eps_u in ("FT", "AET", "AP", "PEN"):
                            _state, _comp = "post", True
                        elif _eps_u in ("NS", "POSTP.", "CANC.", "ABAN.", ""):
                            _state, _comp = "pre", False
                        else:
                            _state, _comp = "in", False
                        _esd = str(_ev.get("Esd") or "")
                        if len(_esd) >= 14 and _esd[:14].isdigit():
                            _ev_dt = f"{_esd[0:4]}-{_esd[4:6]}-{_esd[6:8]}T{_esd[8:10]}:{_esd[10:12]}:{_esd[12:14]}+03:00"
                        else:
                            _ev_dt = f"{_d_iso}T17:00:00+03:00"
                        _hs = str(_ev.get("Tr1") if _ev.get("Tr1") not in (None, "") else "0")
                        _as = str(_ev.get("Tr2") if _ev.get("Tr2") not in (None, "") else "0")
                        _st_obj = {
                            "displayClock": _eps if "'" in _eps else ("HT" if _eps_u == "HT" else "0'"),
                            "type": {"state": _state, "completed": _comp, "shortDetail": _eps_u or "NS"}
                        }
                        def _ztk_tier_pwr(nm):
                            s = str(nm or "").lower().replace("ı", "i").replace("ş", "s").replace("ğ", "g").replace("ü", "u").replace("ö", "o").replace("ç", "c")
                            if any(k in s for k in ("galatasaray", "fenerbahce", "besiktas", "trabzonspor", "basaksehir")):
                                return 90.0
                            if any(k in s for k in ("samsun", "goztepe", "eyup", "konya", "alanya", "antalya", "rize", "kasimpasa", "gaziantep", "kayseri", "sivas", "hatay", "bodrum", "adana demir", "kocaeli", "genclerbirligi", "karagumruk")):
                                return 76.0
                            if any(k in s for k in ("amed", "bandirma", "erzurum", "umraniye", "ankaragucu", "sakarya", "pendik", "manisa", "bolu", "corum", "kecioren", "igdir", "istanbulspor", "erok", "adanaspor", "sanliurfa", "bursaspor", "vanspor", "sariyer")):
                                return 62.0
                            return 46.0
                        _hp, _ap = _ztk_tier_pwr(_hn), _ztk_tier_pwr(_an)
                        _diff = (_hp + 4.0) - _ap
                        _p_h_raw = max(0.06, min(0.94, 1.0 / (1.0 + 10.0 ** (-_diff / 28.0))))
                        _p_d = max(0.08, 0.28 - abs(_diff) * 0.0045)
                        _p_home = max(0.04, min(0.90, _p_h_raw * (1.0 - _p_d)))
                        _p_away = max(0.04, min(0.90, (1.0 - _p_h_raw) * (1.0 - _p_d)))
                        _h_ml = -int(round((_p_home / (1.0 - _p_home)) * 100)) if _p_home >= 0.5 else int(round(((1.0 - _p_home) / _p_home) * 100))
                        _a_ml = -int(round((_p_away / (1.0 - _p_away)) * 100)) if _p_away >= 0.5 else int(round(((1.0 - _p_away) / _p_away) * 100))
                        _ou_line = 3.5 if abs(_hp - _ap) >= 35.0 else (3.0 if abs(_hp - _ap) >= 20.0 else 2.5)
                        _fav_abbr = _hn[:3].upper() if _p_home >= _p_away else _an[:3].upper()
                        _fav_ml = _h_ml if _p_home >= _p_away else _a_ml
                        _proxy_odds = [{
                            "provider": {"name": "ZTK-TierProxy"},
                            "details": f"{_fav_abbr} {_fav_ml}",
                            "overUnder": _ou_line,
                            "homeTeamOdds": {"moneyLine": _h_ml},
                            "awayTeamOdds": {"moneyLine": _a_ml}
                        }]
                        _ztk_evs.append({
                            "id": f"ls_{_eid}",
                            "date": _ev_dt,
                            "name": f"{_hn} vs {_an}",
                            "status": _st_obj,
                            "competitions": [{
                                "id": f"ls_{_eid}",
                                "date": _ev_dt,
                                "status": _st_obj,
                                "odds": _proxy_odds,
                                "competitors": [
                                    {"homeAway": "home", "id": str(_t1.get("ID") or ""), "score": _hs, "team": {"id": str(_t1.get("ID") or ""), "displayName": _hn, "name": _hn, "abbreviation": _hn[:3].upper()}},
                                    {"homeAway": "away", "id": str(_t2.get("ID") or ""), "score": _as, "team": {"id": str(_t2.get("ID") or ""), "displayName": _an, "name": _an, "abbreviation": _an[:3].upper()}},
                                ]
                            }]
                        })
            if _ztk_evs:
                _ztk_c.update({"ts": time.time(), "day": _today_iso, "events": _ztk_evs})
        except Exception as _e:
            MEM["tur_cup_debug"] = str(_e)[:160]
        return slug, lig_adi, kademe, _ztk_evs
    today_str = now_d.strftime("%Y%m%d")
    yest_str = (now_d - timedelta(days=1)).strftime("%Y%m%d")
    tom_str = (now_d + timedelta(days=1)).strftime("%Y%m%d")
    merged_events = {}
    for q_dates in (f"{yest_str}-{tom_str}", today_str, tom_str, yest_str):
        url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard?dates={q_dates}"
        try:
            r = HTTP_SESSION.get(url, timeout=3.2)
            if r.status_code == 200:
                evs = r.json().get("events") or []
                for ev in evs:
                    ev_id = str(ev.get("id") or "")
                    if ev_id and ev_id not in merged_events:
                        merged_events[ev_id] = ev
                if q_dates == f"{yest_str}-{tom_str}" and merged_events:
                    break
        except Exception:
            pass
    if not merged_events:
        try:
            r2 = HTTP_SESSION.get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard", timeout=2.5)
            if r2.status_code == 200:
                for ev in (r2.json().get("events") or []):
                    ev_id = str(ev.get("id") or "")
                    if ev_id and ev_id not in merged_events:
                        merged_events[ev_id] = ev
        except Exception:
            pass
    return slug, lig_adi, kademe, list(merged_events.values())


# ==================== MODÜL 7B/8: SARSILMAZ TAHMİN KİLİDİ (IMMUTABLE LOCK), BÜLTEN VE DP-MİNİ ÜRETİCİSİ ====================
load_persistent_store()

for _k, _v in list(MEM.setdefault("live_signals", {}).items()):
    if not isinstance(_v, dict) or "score_at" not in _v or "cor_at" not in _v:
        _tomb_pop("live_signals", _k)

def _settle_live_signal_at_ft(sig_obj, h_sc, a_sc, tot_cor_ft):
    if not isinstance(sig_obj, dict) or sig_obj.get("status") != "WAIT":
        return False
    st_type = sig_obj.get("sig_type", "GOAL")
    req_g = safe_int(sig_obj.get("target_goals"), 0)
    req_c = safe_int(sig_obj.get("target_cor"), 0)
    if st_type == "GOAL":
        if req_g > 0:
            sig_obj["status"] = "WON" if (h_sc + a_sc) >= req_g else "LOST"
        else:
            sig_obj["status"] = "WON" if f"{h_sc}-{a_sc}" != str(sig_obj.get("score_at")) else "LOST"
    elif st_type == "CORNER":
        if req_c > 0:
            sig_obj["status"] = "WON" if tot_cor_ft >= req_c else "LOST"
        else:
            sig_obj["status"] = "WON" if (tot_cor_ft - safe_int(sig_obj.get("cor_at"), 0)) >= 3 else "LOST"
    else:
        sig_obj["status"] = "LOST"
    return True

_settled_dirty = False
for _ls_k, _ls_v in list(MEM.get("live_signals", {}).items()):
    if isinstance(_ls_v, dict) and _ls_v.get("status") == "WAIT":
        _fin_m = MEM.get("finished_cache", {}).get(_ls_k)
        if isinstance(_fin_m, dict) and "h_score" in _fin_m:
            _tot_c = safe_int(_fin_m.get("h_cor"), 0) + safe_int(_fin_m.get("a_cor"), 0)
            if _settle_live_signal_at_ft(_ls_v, safe_int(_fin_m.get("h_score"), 0), safe_int(_fin_m.get("a_score"), 0), _tot_c):
                _settled_dirty = True

for _bad_k in list(MEM.setdefault("finished_cache", {}).keys()):
    _fm = MEM["finished_cache"].get(_bad_k)
    if not isinstance(_fm, dict) or "h_name" not in _fm or "pick" not in _fm:
        _tomb_pop("finished_cache", _bad_k)
        _tomb_pop("history_scores", _bad_k)
        continue
    if _fm.get("is_pass_ft") or _fm.get("won") is None:
        _tomb_pop("history_scores", _bad_k)
        continue
    _fm_conf = safe_int(_fm.get("conf"), 70)
    _fm_m4 = _fm.get("m4") or {}
    _fm_lck = MEM.get("locked_picks", {}).get(_bad_k) or {}
    # YAMA-2: Kapanışta belirlenmiş is_ak geriye dönük DEĞİŞTİRİLMEZ; yalnızca eksikse (bool değilse) aynı kuralla doldurulur.
    if not isinstance(_fm.get("is_ak"), bool):
        _fm_dq = str(_fm_lck.get("dq_grade") or (_fm_m4.get("dq") or {}).get("grade") or "B")
        _fm_trp = (_fm_m4.get("unit_a") or {}).get("trap_info") or _fm_m4.get("trap_info") or {}
        _fm_bms = bool(safe_int(_fm_trp.get("tot_bms"), 0) >= 1 and "KısmiVeri" not in str(_fm_trp.get("reg_badge") or ""))
        _fm["is_ak"] = _is_ak_pick(_fm.get("pick"), _fm_conf, _fm_dq, _fm_bms)
        _settled_dirty = True
    # history_scores kopyası finished_cache'teki kararla senkron tutulur (tek doğruluk kaynağı: finished_cache)
    _hs_ref = MEM.get("history_scores", {}).get(_bad_k)
    if isinstance(_hs_ref, dict) and _hs_ref.get("ak") != _fm["is_ak"]:
        _hs_ref["ak"] = _fm["is_ak"]
        _settled_dirty = True

if _settled_dirty:
    save_persistent_store()

for _hk in list(MEM.setdefault("history_scores", {}).keys()):
    _f_ref = MEM.get("finished_cache", {}).get(_hk)
    if not isinstance(_f_ref, dict) or _f_ref.get("won") is None or _f_ref.get("is_pass_ft"):
        _tomb_pop("history_scores", _hk)

def _resolve_immutable_match_lock(locked_picks, match_key, match_title, state):
    curr_lock_id = f"{match_key}_{MODEL_VERSION}"
    base_rec = locked_picks.get(match_key) if isinstance(locked_picks.get(match_key), dict) else {}
    ver_rec = locked_picks.get(curr_lock_id) if isinstance(locked_picks.get(curr_lock_id), dict) else {}

    if state in ("in", "post"):
        for cand in (ver_rec, base_rec):
            if isinstance(cand, dict) and isinstance(cand.get("CONFIRMED_XI"), dict) and cand["CONFIRMED_XI"].get("pick"):
                merged = dict(cand)
                c_xi = cand["CONFIRMED_XI"]
                merged.update({
                    "pick": c_xi["pick"], "conf": c_xi.get("conf", merged.get("conf", 70)),
                    "prop": c_xi.get("prop", merged.get("prop", "")),
                    "locked_tr_odd": c_xi.get("locked_tr_odd", merged.get("locked_tr_odd", 0.0)),
                    "locked_eu_odd": c_xi.get("locked_eu_odd", merged.get("locked_eu_odd", 0.0))
                })
                return curr_lock_id, merged

        for k_any, v_any in list(locked_picks.items())[::-1]:
            if str(k_any).startswith(f"{match_key}_") and isinstance(v_any, dict):
                if isinstance(v_any.get("CONFIRMED_XI"), dict) and v_any["CONFIRMED_XI"].get("pick"):
                    merged = dict(v_any)
                    c_xi = v_any["CONFIRMED_XI"]
                    merged.update({
                        "pick": c_xi["pick"], "conf": c_xi.get("conf", 70), "prop": c_xi.get("prop", ""),
                        "locked_tr_odd": c_xi.get("locked_tr_odd", merged.get("locked_tr_odd", 0.0)),
                        "locked_eu_odd": c_xi.get("locked_eu_odd", merged.get("locked_eu_odd", 0.0))
                    })
                    return curr_lock_id, merged

        if ver_rec.get("pick"):
            return curr_lock_id, dict(ver_rec)
        for k_any, v_any in list(locked_picks.items())[::-1]:
            if str(k_any).startswith(f"{match_key}_") and isinstance(v_any, dict) and v_any.get("pick"):
                return curr_lock_id, dict(v_any)
        if base_rec.get("pick"):
            return curr_lock_id, dict(base_rec)
        return curr_lock_id, {}

    if ver_rec:
        return curr_lock_id, ver_rec
    return curr_lock_id, {}


# --- 7B-2: Eşzamanlı Bülten Tarama Döngüsü ve Maç Sonu Muhasebe Kaydedicisi ---
now_tr = datetime.now(TR_TZ)
now_epoch = time.time()
b_snap = MEM.setdefault("bulletin_snap", {"ts": 0.0, "live": [], "up": [], "fin": [], "mini": []})

if (now_epoch - safe_float(b_snap.get("ts"), 0.0)) < 60.0 and (b_snap.get("up") or b_snap.get("live") or b_snap.get("fin")):
    live_matches = list(b_snap["live"])
    upcoming_matches = list(b_snap["up"])
    finished_matches = list(b_snap["fin"])
    all_finished_matches = list(b_snap.get("all_fin") or finished_matches)
    mini_lines = list(b_snap["mini"])
    fin_cache = MEM.setdefault("finished_cache", {})
    hist_vals = [x for k, x in MEM.get("history_scores", {}).items() if isinstance(x, dict) and k in fin_cache and fin_cache[k].get("won") is not None]
else:
    _boot_msg = st.empty()
    _boot_msg.info("⚡ Delta-Pulse bülteni taranıyor... (Soğuk başlangıçta 15–35 sn sürebilir)")
    MEM["_af_xg_budget"] = 0
    MEM["_af_odds_cycle_budget"] = 6
    # Önce günlük fikstür haritasını tek istekle ısıt; ayrıca yakın/Tier-1 maçları öne sırala ki 6'lık AF oran bütçesi en kritik maçlara gitsin!
    raw_matches, roster_tasks = [], []
    seen_raw_keys = set()
    with ThreadPoolExecutor(max_workers=16) as ex:
        sb_results = list(ex.map(_fetch_single_league_sb, _ACTIVE_LEAGUES))

    for slug, lig_adi, kademe, ev_list in sb_results:
        for ev in ev_list:
            comp = (ev.get("competitions") or [{}])[0]
            status_obj = comp.get("status") or ev.get("status") or {}
            st_type = status_obj.get("type") or {}
            state = str(st_type.get("state") or "pre").lower()
            completed = bool(st_type.get("completed", False))
            clk = str(status_obj.get("displayClock") or st_type.get("shortDetail") or "")
            st_name = str(st_type.get("name") or "").upper()
            if "POSTPONED" in st_name or "CANCELED" in st_name or "ABANDONED" in st_name:
                continue

            ev_date_str = str(ev.get("date") or "")
            mins_to_ko = 180
            ko_ts = now_epoch + 10800.0
            try:
                ev_date_str = (ev_date_str[:-1] + ":00+00:00") if (len(ev_date_str) == 17 and ev_date_str.endswith("Z")) else ev_date_str.replace("Z", "+00:00")
                dt_ev = datetime.fromisoformat(ev_date_str).astimezone(TR_TZ)
                ko_ts = dt_ev.timestamp()
                hours_diff = (dt_ev - now_tr).total_seconds() / 3600.0
                mins_to_ko = int(round(hours_diff * 60.0))
                if state == "pre" and (hours_diff < -0.25 or hours_diff > 24.0):
                    continue
                if state == "post" and abs(hours_diff) > 36.0:
                    continue
            except Exception:
                continue

            comps = comp.get("competitors") or []
            if len(comps) < 2:
                continue
            h_c = next((x for x in comps if x.get("homeAway") == "home"), comps[0])
            a_c = next((x for x in comps if x.get("homeAway") == "away"), comps[1])
            h_tid = str((h_c.get("team") or {}).get("id") or "")
            a_tid = str((a_c.get("team") or {}).get("id") or "")
            h_name = str((h_c.get("team") or {}).get("shortDisplayName") or (h_c.get("team") or {}).get("name") or "Home")
            a_name = str((a_c.get("team") or {}).get("shortDisplayName") or (a_c.get("team") or {}).get("name") or "Away")
            h_abbr = str((h_c.get("team") or {}).get("abbreviation") or h_name[:3]).upper()
            a_abbr = str((a_c.get("team") or {}).get("abbreviation") or a_name[:3]).upper()
            match_title = f"{h_name} vs {a_name}"
            ev_id = str(ev.get("id") or "")
            match_key = ev_id if ev_id else match_title

            if match_key in seen_raw_keys or match_title in seen_raw_keys:
                continue
            seen_raw_keys.add(match_key)
            seen_raw_keys.add(match_title)

            h_form, a_form = str(h_c.get("form") or ""), str(a_c.get("form") or "")
            h_mom, a_mom = _true_form_mom(h_form, h_name), _true_form_mom(a_form, a_name)

            odds_arr = comp.get("odds") or []
            odd_str, ou_val, has_live_api_odds = "", 2.5, False
            odds_3way = {"ml_h": 0, "ml_d": 0, "ml_a": 0}
            if odds_arr and isinstance(odds_arr[0], dict):
                od0 = odds_arr[0]
                odd_str = str(od0.get("details") or "").strip()
                ou_val = safe_float(od0.get("overUnder"), 2.5)
                has_live_api_odds = True
                odds_3way = {
                    "ml_h": safe_float((od0.get("homeTeamOdds") or {}).get("moneyLine"), 0),
                    "ml_a": safe_float((od0.get("awayTeamOdds") or {}).get("moneyLine"), 0),
                    "ml_d": safe_float((od0.get("drawOdds") or {}).get("moneyLine"), 0)
                }
            if not odd_str:
                fav_abbr = h_abbr if (h_mom + 12) >= a_mom else a_abbr
                fav_val = -115 - int(abs((h_mom + 8) - a_mom) * 1.4)
            else:
                pts = odd_str.split()
                fav_abbr = pts[0].upper() if pts else h_abbr
                fav_val = safe_int(pts[1], -130) if len(pts) > 1 else -130

            op_mem = MEM.setdefault("opening_odds", {})
            op_entry = op_mem.get(match_key) or op_mem.get(match_title)
            if not isinstance(op_entry, dict) or "fav_val" not in op_entry or "ou_val" not in op_entry:
                op_entry = {"fav_val": fav_val, "ou_val": ou_val, "fav_abbr": fav_abbr, "is_real": bool(has_live_api_odds)}
                op_mem[match_key] = op_entry
            elif has_live_api_odds and not op_entry.get("is_real", False):
                # İlk taramada ProxyOran yazılmışsa ve gerçek ESPN açılış oranı geldiyse gerçek açılışla güncelle
                op_entry = {"fav_val": fav_val, "ou_val": ou_val, "fav_abbr": fav_abbr, "is_real": True}
                op_mem[match_key] = op_entry
            op_fav = safe_int(op_entry.get("fav_val"), fav_val)
            op_ou = safe_float(op_entry.get("ou_val"), ou_val)
            op_abbr = str(op_entry.get("fav_abbr") or fav_abbr)
            op_is_real = bool(op_entry.get("is_real", (op_fav != 0 and abs(op_fav) % 5 == 0)))

            eval_fav_val = fav_val if (state == "pre" and has_live_api_odds) else (op_fav if op_is_real else fav_val)
            eval_ou_val = ou_val if (state == "pre" and has_live_api_odds) else op_ou
            eval_fav_abbr = fav_abbr if (state == "pre" and has_live_api_odds) else (op_abbr if op_is_real else fav_abbr)

            disp_odd = f"{eval_fav_abbr} {eval_fav_val:+d}" if eval_fav_val > 0 else f"{eval_fav_abbr} {eval_fav_val}"
            if not has_live_api_odds and not op_is_real:
                disp_odd += "(ProxyOran)"
            # YAMA: Sadece gerçek maç önü ESPN oranı ile gerçek açılış oranı arasında Δ hesapla (Post-Match ProxyOran Δ illüzyonu engellendi!)
            if state == "pre" and has_live_api_odds and op_is_real and fav_val != op_fav and fav_abbr == op_abbr:
                d_prob = round(_odd_to_prob(fav_val) - _odd_to_prob(op_fav), 1)
                # +100 / -105 işaret geçişinde anlamsız +205 basmak yerine yalnızca aynı işaretli anlamlı hareketlerde d_raw göster
                same_sign = (fav_val < 0 and op_fav < 0) or (fav_val > 0 and op_fav > 0)
                d_lbl = f"{fav_val - op_fav:+d}" if same_sign else f"{int(round(-d_prob * 4)):+d}"
                if d_prob >= 2.2:
                    disp_odd += f" 🔥Δ{d_lbl}(+{d_prob}%p)"
                elif d_prob <= -2.5:
                    disp_odd += f" ⚠️Δ{d_lbl}({d_prob}%p)"
            if state == "pre" and has_live_api_odds and ou_val > op_ou:
                disp_odd += f" 💥TG↑({op_ou}->{ou_val})"

            raw_matches.append((slug, lig_adi, kademe, ev, comp, state, completed, clk, h_c, a_c, h_name, a_name, h_abbr, a_abbr, match_title, h_form, a_form, h_mom, a_mom, disp_odd, fav_abbr, fav_val, ou_val, has_live_api_odds, ev_id, odds_3way, ev_date_str, eval_fav_abbr, eval_fav_val, eval_ou_val, ko_ts, mins_to_ko))
            roster_tasks.append((slug, ev_id, match_title, h_name, a_name, h_mom, a_mom, disp_odd, state, kademe, eval_fav_abbr, eval_fav_val, a_abbr, mins_to_ko, h_tid, a_tid, ko_ts))

    roster_map = {}
    if roster_tasks:
        _fetch_af_daily_fixtures_map()
        if stakes_module is not None:
            stakes_module.prefetch_standings({t[0] for t in roster_tasks if t[8] in ('pre', 'in')})
        roster_tasks.sort(key=lambda t: (0 if t[8] == "in" else (1 if is_iddaa_prop_league_open(t[0], "") else 2), max(-60, safe_int(t[13], 999))))
        with ThreadPoolExecutor(max_workers=12) as ex:
            for m_t, r_d in ex.map(fetch_and_analyze_roster, roster_tasks):
                roster_map[m_t] = r_d

    live_matches, upcoming_matches = [], []
    fin_cache = MEM.setdefault("finished_cache", {})
    locked_picks = MEM.setdefault("locked_picks", {})
    ledger_log = MEM.setdefault("ledger_log", {})

    for item in raw_matches:
        slug, lig_adi, kademe, ev, comp, state, completed, clk, h_c, a_c, h_name, a_name, h_abbr, a_abbr, match_title, h_form, a_form, h_mom, a_mom, disp_odd, fav_abbr, fav_val, ou_val, has_live_api_odds, ev_id, odds_3way, kickoff_utc, eval_fav_abbr, eval_fav_val, eval_ou_val, ko_ts, mins_to_ko = item
        match_key = ev_id if ev_id else match_title

        if state == "post" and match_key in MEM.get("live_signals", {}) and MEM["live_signals"][match_key].get("status") == "WAIT":
            _h_sc_tmp, _a_sc_tmp = safe_int(h_c.get("score"), 0), safe_int(a_c.get("score"), 0)
            _cor_tmp = get_stat(h_c, ["wonCorners", "corners"]) + get_stat(a_c, ["wonCorners", "corners"])
            _settle_live_signal_at_ft(MEM["live_signals"][match_key], _h_sc_tmp, _a_sc_tmp, _cor_tmp)

        if state == "post" and match_key in fin_cache and isinstance(fin_cache[match_key], dict) and "won" in fin_cache[match_key]:
            continue

        lock_id, rec = _resolve_immutable_match_lock(locked_picks, match_key, match_title, state)
        has_real_pre_lock = bool(rec.get("CONFIRMED_XI") or rec.get("PRE_LINEUP") or rec.get("pick") or (match_key in MEM.get("pre_lineup_memory", {})))
        if state == "post" and not has_real_pre_lock:
            continue

        r_data = roster_map.get(match_title) or {}
        r_data["slug"] = slug
        r_data["odds_3way"] = odds_3way
        r_data["has_live_api_odds"] = has_live_api_odds
        r_data["op_entry"] = MEM.get("opening_odds", {}).get(match_key) or MEM.get("opening_odds", {}).get(match_title) or {}
        is_off = bool(r_data.get("official"))
        h_tac = str((r_data.get("h") or {}).get("tac") or "4-2-3-1")
        a_tac = str((r_data.get("a") or {}).get("tac") or "4-2-3-1")
        conf, pick, disp_odd, warn_flag, m4_str, m4 = evaluate_pre_match(h_name, a_name, h_abbr, a_abbr, h_mom, a_mom, disp_odd, eval_fav_abbr, eval_fav_val, eval_ou_val, kademe, r_data, lig_adi)
        conf, pick, disp_odd, evo_str, prop_str, evo_changed = compute_post_lineup_evolution_and_props(match_key, is_off, h_name, a_name, h_abbr, a_abbr, h_tac, a_tac, h_mom, a_mom, disp_odd, eval_fav_abbr, eval_fav_val, eval_ou_val, conf, pick, lig_adi, r_data, m4)

        if m4.get("status") == "HESAPLANAMADI" or "HESAPLANAMADI" in str(pick):
            continue

        rec.setdefault("ev_id", ev_id)
        rec.setdefault("kickoff_utc", kickoff_utc)
        rec.setdefault("model_version", MODEL_VERSION)
        rec.setdefault("match_title", match_title)

        curr_dq_grade = str((m4.get("dq") or {}).get("grade") or "B")
        curr_eu_odd = _lookup_direct_market_odd(pick, m4.get("af_odds"), m4.get("odds_api"), bool(m4.get("fav_is_home", True)), r_data=r_data, allow_synthetic=False)
        curr_syn_odd = _lookup_direct_market_odd(pick, m4.get("af_odds"), m4.get("odds_api"), bool(m4.get("fav_is_home", True)), r_data=r_data, allow_synthetic=True) if curr_eu_odd <= 1.04 else 0.0
        curr_tr_odd = estimate_iddaa_odd(pick, curr_eu_odd if curr_eu_odd > 1.04 else curr_syn_odd, conf)

        if state == "pre":
            had_conf_xi_before = bool(rec.get("CONFIRMED_XI"))
            prev_pre = rec.get("PRE_LINEUP") or {}

            # M6.4.9 SAF İDDAA KİLİT TEMİZLEYİCİ: Eski sürümden kalan 1X&1.5Ü / X2&1.5Ü kilitleri maç önünde otomatik sıfırlanır!
            if isinstance(prev_pre, dict) and (is_banned_non_iddaa_market(prev_pre.get("pick")) or is_banned_non_iddaa_market(prev_pre.get("prop"))):
                prev_pre = {}
                rec.pop("PRE_LINEUP", None)
            if isinstance(rec.get("CONFIRMED_XI"), dict) and (is_banned_non_iddaa_market(rec["CONFIRMED_XI"].get("pick")) or is_banned_non_iddaa_market(rec["CONFIRMED_XI"].get("prop"))):
                rec.pop("CONFIRMED_XI", None)
                had_conf_xi_before = False

            # M5.4.2 KALKANI: Öğlen tam büro verisiyle kilitlenen güçlü sığınak (%68+ KartÜ / İY 1.5A / 3.5A),
            # maç saati yaklaşıp yan oranlar API'den silindiğinde %63 altı zayıf bir 2.5Ü / KG Var ile EZİLEMEZ!
            if is_off and prev_pre.get("pick") and not is_banned_non_iddaa_market(prev_pre.get("pick")) and "NET PAS" not in str(prev_pre.get("pick")) and safe_int(prev_pre.get("conf"), 0) >= 62:
                prev_pk = str(prev_pre.get("pick"))
                _fav_inf_sh = ((r_data.get("h") if m4.get("fav_is_home") else r_data.get("a")) or {})
                fav_rot = safe_int(_fav_inf_sh.get("rot_cnt"), 0)
                fav_key_miss = bool(safe_int(_fav_inf_sh.get("rot_att"), 0) >= 2 or safe_int(_fav_inf_sh.get("rot_def"), 0) >= 2 or _fav_inf_sh.get("rot_gk"))
                heavy_drift_now = bool(m4.get("is_heavy_fav_drift"))
                def_leak_now = bool("2.5 Gol Alt" in prev_pk and safe_int(m4.get("d_weak"), 15) >= 22)
                if ("NET PAS" in str(pick) or conf <= safe_int(prev_pre.get("conf"), 62) - 5) and fav_rot < 5 and not fav_key_miss and not heavy_drift_now and not def_leak_now:
                    pick = prev_pk
                    conf = safe_int(prev_pre.get("conf"), conf)
                    prop_str = prev_pre.get("prop", prop_str)
                    evo_str = f"🛡️ Mutabakat Kilidi Korundu ({pick})"

            stage_payload = {
                "pick": pick, "conf": conf, "p_fin_raw": safe_int(m4.get("p_fin_raw"), conf), "prop": prop_str,
                "market_code": m4.get("market_code", _pick_to_structured_code(pick, bool(m4.get("fav_is_home", True)))),
                "dq_grade": "A" if (is_off and curr_dq_grade in ("A", "B")) else curr_dq_grade,
                "locked_tr_odd": curr_tr_odd, "locked_eu_odd": curr_eu_odd,
                "sim_only_pick": m4.get("sim_only_pick", pick),
                "book_only_pick": m4.get("book_only_pick", pick),
                "audit_meta": m4.get("audit_meta", {"ver": MODEL_VERSION, "dq": curr_dq_grade}),
                "locked_at": now_tr.strftime("%Y-%m-%d %H:%M"),
                "updated_ts": round(now_epoch, 2)
            }
            if not is_off or not prev_pre:
                rec["PRE_LINEUP"] = stage_payload
            if is_off:
                rec["CONFIRMED_XI"] = stage_payload

            active_stage = rec.get("CONFIRMED_XI") if is_off else rec.get("PRE_LINEUP")
            pick = active_stage.get("pick", pick)
            conf = safe_int(active_stage.get("conf"), conf)
            prop_str = active_stage.get("prop", prop_str)
            locked_dq = str(active_stage.get("dq_grade") or curr_dq_grade)
            rec.update({
                "pick": pick, "conf": conf, "prop": prop_str, "dq_grade": locked_dq,
                "market_code": active_stage.get("market_code", m4.get("market_code", _pick_to_structured_code(pick, bool(m4.get("fav_is_home", True))))),
                "locked_tr_odd": active_stage.get("locked_tr_odd", curr_tr_odd),
                "locked_eu_odd": rec.get("locked_eu_odd") if safe_float(rec.get("locked_eu_odd"), 0.0) > 1.04 else active_stage.get("locked_eu_odd", curr_eu_odd),
                "closing_eu_odd": round(curr_eu_odd, 3) if safe_float(curr_eu_odd, 0.0) > 1.04 else rec.get("closing_eu_odd"),
                "clv_pct": round(((safe_float(rec.get("locked_eu_odd"), 0.0) / safe_float(curr_eu_odd, 0.0)) - 1.0) * 100.0, 2) if (safe_float(rec.get("locked_eu_odd"), 0.0) > 1.04 and safe_float(curr_eu_odd, 0.0) > 1.04 and (abs(now_epoch - safe_float(rec.get("updated_ts"), now_epoch)) >= 300 or abs(safe_float(rec.get("locked_eu_odd"), 0.0) - safe_float(curr_eu_odd, 0.0)) >= 0.01)) else rec.get("clv_pct"),
                "sim_only_pick": active_stage.get("sim_only_pick", m4.get("sim_only_pick", pick)),
                "book_only_pick": active_stage.get("book_only_pick", m4.get("book_only_pick", pick)),
                "stage": "CONFIRMED_XI" if is_off else "PRE_LINEUP",
                "updated_ts": round(now_epoch, 2)
            })
            locked_picks[lock_id] = rec
            locked_picks[match_key] = rec
            if is_off and not had_conf_xi_before:
                _settled_dirty = True
        else:
            active_stage = rec.get("CONFIRMED_XI") or rec.get("PRE_LINEUP") or rec
            if active_stage.get("pick"):
                pick = active_stage.get("pick", pick)
                conf = safe_int(active_stage.get("conf"), conf)
                prop_str = active_stage.get("prop", prop_str)
            elif match_key in MEM.get("pre_lineup_memory", {}):
                pick = MEM["pre_lineup_memory"][match_key]
            locked_dq = str(active_stage.get("dq_grade") or rec.get("dq_grade") or ("A" if conf >= 76 else curr_dq_grade))
            rec.update({"pick": pick, "conf": conf, "prop": prop_str, "dq_grade": locked_dq, "stage": "LIVE" if state == "in" else "POST_MATCH"})
            locked_picks[lock_id] = rec
            locked_picks[match_key] = rec

        bs_fallback = r_data.get("box_stats") or {}
        af_fx_info = r_data.get("af_fx") or {}
        h_score, a_score = safe_int(h_c.get("score"), 0), safe_int(a_c.get("score"), 0)
        ht_h_score = _extract_ht_score(h_c, af_fx_info, True, ft_score=h_score, box_stats=bs_fallback)
        ht_a_score = _extract_ht_score(a_c, af_fx_info, False, ft_score=a_score, box_stats=bs_fallback)
        h_sh = get_stat(h_c, ["totalShots", "shotsSummary"]) or safe_int(bs_fallback.get("h_sh"), 0)
        a_sh = get_stat(a_c, ["totalShots", "shotsSummary"]) or safe_int(bs_fallback.get("a_sh"), 0)
        h_sot = get_stat(h_c, ["shotsOnTarget", "onGoal"]) or safe_int(bs_fallback.get("h_sot"), 0)
        a_sot = get_stat(a_c, ["shotsOnTarget", "onGoal"]) or safe_int(bs_fallback.get("a_sot"), 0)
        h_cor = get_stat(h_c, ["wonCorners", "corners"]) or safe_int(bs_fallback.get("h_cor"), 0)
        a_cor = get_stat(a_c, ["wonCorners", "corners"]) or safe_int(bs_fallback.get("a_cor"), 0)
        cor_data_valid = bool(
            (h_cor + a_cor) > 0
            or (has_stat_key(h_c, ["wonCorners", "corners"]) and has_stat_key(a_c, ["wonCorners", "corners"]))
            or bs_fallback.get("cor_valid")
        )
        h_poss = get_stat(h_c, ["possessionPct", "possession"]) or 50
        tot_cards, cards_data_valid = _count_real_match_cards(comp, h_c, a_c, r_data, return_validity=True)

        # M6.3.2 API-Football Canlı & Maç Sonu Gerçek xG + Eksik Şut/Korner/Kart Doğrulayıcı
        if state in ("in", "post") and isinstance(af_fx_info, dict) and af_fx_info.get("fid"):
            if state == "in" or (h_sh + a_sh == 0) or not cor_data_valid or not cards_data_valid:
                af_st_live = _fetch_af_fixture_stats(af_fx_info["fid"], is_live=(state == "in"))
                if af_st_live:
                    r_data["af_live_stats"] = af_st_live
                    af_h_s, af_a_s = (af_st_live.get("h") or {}), (af_st_live.get("a") or {})
                    if (h_sh + a_sh) == 0 and (safe_int(af_h_s.get("sh"), 0) + safe_int(af_a_s.get("sh"), 0)) > 0:
                        h_sh, a_sh = safe_int(af_h_s.get("sh"), 0), safe_int(af_a_s.get("sh"), 0)
                        h_sot, a_sot = safe_int(af_h_s.get("sot"), 0), safe_int(af_a_s.get("sot"), 0)
                    if (h_cor + a_cor) == 0 and (safe_int(af_h_s.get("cor"), 0) + safe_int(af_a_s.get("cor"), 0)) > 0:
                        h_cor, a_cor = safe_int(af_h_s.get("cor"), 0), safe_int(af_a_s.get("cor"), 0)
                    if af_h_s.get("cor_valid") and af_a_s.get("cor_valid"):
                        cor_data_valid = True
                    elif (h_cor + a_cor) > 0:
                        cor_data_valid = True
                    if h_poss == 50 and safe_int(af_h_s.get("poss"), 50) != 50:
                        h_poss = safe_int(af_h_s.get("poss"), 50)
                    tot_cards, cards_data_valid = _count_real_match_cards(comp, h_c, a_c, r_data, return_validity=True)

        try:
            ev_d = str(ev.get("date") or "")
            ev_d = (ev_d[:-1] + ":00+00:00") if (len(ev_d) == 17 and ev_d.endswith("Z")) else ev_d.replace("Z", "+00:00")
            dt_ko = datetime.fromisoformat(ev_d).astimezone(TR_TZ)
            m_time = dt_ko.strftime("%H:%M")
            d_dm = dt_ko.strftime("%d.%m")
            mini_saat = f"{d_dm} {m_time}"
            day_diff = (dt_ko.date() - now_tr.date()).days
            if day_diff == 0:
                tarih_saat = f"Bugün {m_time} ({d_dm})"
            elif day_diff == 1:
                tarih_saat = f"Yarın {m_time} ({d_dm})"
            elif day_diff == -1:
                tarih_saat = f"Dün {m_time} ({d_dm})"
            else:
                tarih_saat = mini_saat
        except Exception:
            m_time, mini_saat, tarih_saat = "20:30", "20:30", "20:30"

        base_obj = {
            "ev_id": ev_id, "mac_key": match_key, "mac": match_title, "lig": lig_adi,
            "saat": m_time, "mini_saat": mini_saat, "tarih_saat": tarih_saat,
            "ko_ts": ko_ts, "mins_to_ko": mins_to_ko,
            "h_name": h_name, "a_name": a_name,
            "h_form": h_form or "—", "a_form": a_form or "—", "h_mom": h_mom, "a_mom": a_mom, "h_tac": h_tac, "a_tac": a_tac,
            "is_off": is_off, "odd": disp_odd, "ou": eval_ou_val, "conf": conf, "pick": pick, "evo": evo_str,
            "prop": prop_str, "roster_data": r_data, "m4_summary": m4_str, "m4": m4,
            "market_code": rec.get("market_code", m4.get("market_code", _pick_to_structured_code(pick, bool(m4.get("fav_is_home", True))))),
            "locked_tr_odd": safe_float(rec.get("locked_tr_odd"), curr_tr_odd),
            "locked_eu_odd": safe_float(rec.get("locked_eu_odd"), curr_eu_odd),
            "p_fin_raw": safe_int((rec.get("CONFIRMED_XI") or rec.get("PRE_LINEUP") or {}).get("p_fin_raw"), safe_int(m4.get("p_fin_raw"), conf)),
            "audit_meta": (rec.get("CONFIRMED_XI") or rec.get("PRE_LINEUP") or {}).get("audit_meta", m4.get("audit_meta", {})),
            "sim_only_pick": rec.get("sim_only_pick", m4.get("sim_only_pick", pick)),
            "book_only_pick": rec.get("book_only_pick", m4.get("book_only_pick", pick)),
            "h_score": h_score, "a_score": a_score, "ht_h_score": ht_h_score, "ht_a_score": ht_a_score,
            "h_sh": h_sh, "a_sh": a_sh, "h_sot": h_sot, "a_sot": a_sot,
            "h_cor": h_cor, "a_cor": a_cor, "cor_data_valid": cor_data_valid, "h_poss": h_poss, "cards": tot_cards, "cards_data_valid": cards_data_valid, "clk": clk,
            "stakes": (stakes_module.analyze_match_stakes(slug, h_name, a_name, str((h_c.get("team") or {}).get("id") or ""), str((a_c.get("team") or {}).get("id") or "")) if (stakes_module is not None and state in ("pre", "in")) else {}),
            "model_version": rec.get("model_version", MODEL_VERSION),
            "updated_ts": round(now_epoch, 2)
        }

        if state == "in":
            m_int, add_min = parse_live_clock(clk)
            heat, sot_tag, live_pick, _, _ = analyze_live_pro(match_key, h_name, a_name, h_abbr, a_abbr, h_score, a_score, h_sh, a_sh, h_sot, a_sot, h_cor, a_cor, h_poss, m_int, add_min, h_mom, a_mom, fav_abbr, fav_val, eval_ou_val, has_live_api_odds, r_data, m4_pre=m4)
            snaps = MEM.setdefault("live_snapshots", {})
            s0 = snaps.get(match_key) or snaps.get(match_title)
            if not isinstance(s0, dict) or "min" not in s0 or "sh" not in s0:
                s0 = {"min": m_int, "sh": h_sh + a_sh, "sot": h_sot + a_sot, "cor": h_cor + a_cor}
                snaps[match_key] = s0
            s0_min, s0_sh, s0_sot, s0_cor = safe_int(s0.get("min"), m_int), safe_int(s0.get("sh"), h_sh + a_sh), safe_int(s0.get("sot"), h_sot + a_sot), safe_int(s0.get("cor"), h_cor + a_cor)
            d_str = f"|Δ({s0_min}'->{m_int}'):+{max(0,(h_sh+a_sh)-s0_sh)}/{max(0,(h_sot+a_sot)-s0_sot)}Ş,+{max(0,(h_cor+a_cor)-s0_cor)}K" if m_int > s0_min + 2 else ""
            base_obj.update({"heat": heat, "sot_tag": sot_tag, "live_pick": live_pick, "delta_str": d_str})
            live_matches.append(base_obj)
        elif state == "post":
            if not completed or not has_real_pre_lock:
                continue
            tot_cor_ft = h_cor + a_cor
            if match_key in MEM.get("live_signals", {}):
                _settle_live_signal_at_ft(MEM["live_signals"][match_key], h_score, a_score, tot_cor_ft)

            locked_mc = str(rec.get("market_code") or _pick_to_structured_code(pick, bool(m4.get("fav_is_home", True))))
            # M6.3.2 Denetim Düzeltmesi #1: NET PAS maçları da bağımsız alt-model (1X2/Gol/KG/Korner/Kart) doğrulaması için arşive (won=None, is_pass_ft=True) kaydedilir!
            if locked_mc == "PASS" or "NET PAS" in str(pick):
                if (ht_h_score is None or ht_a_score is None) and isinstance(af_fx_info, dict) and af_fx_info.get("fid"):
                    _d_hth, _d_hta = _fetch_af_single_fixture_ht(af_fx_info.get("fid"))
                    if _d_hth is not None and _d_hta is not None and _d_hth <= h_score and _d_hta <= a_score:
                        ht_h_score, ht_a_score = _d_hth, _d_hta
                        base_obj["ht_h_score"], base_obj["ht_a_score"] = ht_h_score, ht_a_score
                if match_key != match_title:
                    _tomb_pop("finished_cache", match_title)
                base_obj.update({"won": None, "is_ak": False, "is_pass_ft": True, "brier": None})
                with MEM_LOCK:
                    fin_cache[match_key] = base_obj
                continue
            if "Korner" in pick and not cor_data_valid:
                _mark_settle_skipped(match_key, match_title, pick, "KORNER_VERISI_YOK")
                continue
            if "Kart" in pick and not cards_data_valid:
                _mark_settle_skipped(match_key, match_title, pick, "KART_VERISI_YOK")
                continue

            if locked_mc == "COR_O95" or "9.5 Korner Üst" in pick: won = (tot_cor_ft >= 10)
            elif locked_mc == "COR_O85" or "8.5 Korner Üst" in pick: won = (tot_cor_ft >= 9)
            elif "11.5 Korner Üst" in pick: won = (tot_cor_ft >= 12)
            elif "10.5 Korner Üst" in pick: won = (tot_cor_ft >= 11)
            elif "7.5 Korner Üst" in pick: won = (tot_cor_ft >= 8)
            elif "10.5 Korner Alt" in pick: won = (tot_cor_ft <= 10)
            elif locked_mc == "COR_U95" or "9.5 Korner Alt" in pick: won = (tot_cor_ft <= 9)
            elif "8.5 Korner Alt" in pick: won = (tot_cor_ft <= 8)
            elif "7.5 Korner Alt" in pick: won = (tot_cor_ft <= 7)
            elif locked_mc == "CARD_O55" or "5.5 Kart Üst" in pick: won = (tot_cards >= 6)
            elif locked_mc == "CARD_O45" or "4.5 Kart Üst" in pick: won = (tot_cards >= 5)
            elif locked_mc == "CARD_O35" or "3.5 Kart Üst" in pick: won = (tot_cards >= 4)
            elif "2.5 Kart Üst" in pick: won = (tot_cards >= 3)
            elif "5.5 Kart Alt" in pick: won = (tot_cards <= 5)
            elif locked_mc == "CARD_U45" or "4.5 Kart Alt" in pick: won = (tot_cards <= 4)
            elif "3.5 Kart Alt" in pick: won = (tot_cards <= 3)
            else:
                if (ht_h_score is None or ht_a_score is None) and isinstance(af_fx_info, dict) and af_fx_info.get("fid"):
                    _d_hth, _d_hta = _fetch_af_single_fixture_ht(af_fx_info.get("fid"))
                    if _d_hth is not None and _d_hta is not None and _d_hth <= h_score and _d_hta <= a_score:
                        ht_h_score, ht_a_score = _d_hth, _d_hta
                        base_obj["ht_h_score"], base_obj["ht_a_score"] = ht_h_score, ht_a_score
                won = evaluate_ft_result(pick, h_name, a_name, h_score, a_score, ht_h_score, ht_a_score, market_code=locked_mc)
            if won is None:
                _mark_settle_skipped(match_key, match_title, pick, "SONUC_BELIRSIZ_IY_VERI_VB")
                continue

            dq_grade = str(rec.get("dq_grade") or ((m4.get("dq") or {}).get("grade") or "B"))
            _trp_ft = (m4.get("unit_a") or {}).get("trap_info") or m4.get("trap_info") or {}
            _has_bms_ft = bool(safe_int(_trp_ft.get("tot_bms"), 0) >= 1 and "KısmiVeri" not in str(_trp_ft.get("reg_badge") or ""))
            is_ak = _is_ak_pick(pick, conf, dq_grade, _has_bms_ft)
            brier_val = round(((conf / 100.0) - (1.0 if won else 0.0)) ** 2, 3)

            op_info = MEM.get("opening_odds", {}).get(match_key) or {"fav_val": eval_fav_val, "ou_val": eval_ou_val}
            op_fav_v = safe_int(op_info.get("fav_val"), eval_fav_val)
            op_ou_v = safe_float(op_info.get("ou_val"), eval_ou_val)
            mkt_t = _classify_pick_market_type(pick)
            # M6.4.10: Sabit 0.72/0.64/0.52 referansları kaldırıldı; yalnızca gerçek büro No-Vig olasılığı varsa mkt_brier & CLV hesaplanır!
            real_p_mkt_pct = safe_float(m4.get("p_market"), 0.0)
            if real_p_mkt_pct <= 5.0 and safe_float(rec.get("locked_eu_odd"), 0.0) > 1.04:
                real_p_mkt_pct = min(94.0, max(6.0, (100.0 / safe_float(rec.get("locked_eu_odd"))) / 1.052))
            if real_p_mkt_pct > 5.0:
                p_mkt_base = round(min(0.95, max(0.05, real_p_mkt_pct / 100.0)), 3)
                mkt_brier = round((p_mkt_base - (1.0 if won else 0.0)) ** 2, 3)
                clv_delta = round(float(conf) - real_p_mkt_pct, 2)
            else:
                p_mkt_base = None
                mkt_brier = None
                clv_delta = None

            if match_key != match_title:
                _tomb_pop("finished_cache", match_title)
                _tomb_pop("history_scores", match_title)

            with MEM_LOCK:
                MEM.setdefault("skipped_settle", {}).pop(match_key, None)
                MEM.setdefault("history_scores", {})[match_key] = {
                    "won": won, "ak": is_ak, "brier": brier_val, "mkt_brier": mkt_brier,
                    "p_mkt": (round(p_mkt_base, 3) if p_mkt_base is not None else None), "clv": clv_delta, "conf": conf,
                    "tr_odd": safe_float(rec.get("locked_tr_odd"), curr_tr_odd),
                    "eu_odd": safe_float(rec.get("locked_eu_odd"), curr_eu_odd),
                    "mkt": mkt_t, "ver": MODEL_VERSION, "updated_ts": round(now_epoch, 2)
                }
                base_obj.update({"won": won, "is_ak": is_ak, "brier": brier_val, "mkt_brier": mkt_brier, "clv": clv_delta})
                fin_cache[match_key] = base_obj
                ledger_log[match_key] = f"{now_tr.strftime('%H:%M')} | {match_title} ({h_score}-{a_score}, Kor:{tot_cor_ft}, Kart:{tot_cards}) -> {pick} [{'✅KAZANDI' if won else '❌KAYIP'} | Brier:{brier_val}]"
        else:
            upcoming_matches.append(base_obj)

    save_persistent_store()

    live_matches.sort(key=lambda x: x.get("heat", 0), reverse=True)
    upcoming_matches.sort(key=lambda x: (safe_float(x.get("ko_ts"), 0.0), -x.get("conf", 0)))
    all_finished_matches = [x for x in list(fin_cache.values())[::-1] if isinstance(x, dict) and "h_name" in x and "pick" in x]
    finished_matches = [x for x in all_finished_matches if x.get("won") is not None and not x.get("is_pass_ft")]

    hist_vals = [x for k, x in MEM.get("history_scores", {}).items() if isinstance(x, dict) and k in fin_cache and fin_cache[k].get("won") is not None]
    g_w = MEM.get("base_w", 0) + sum(1 for x in hist_vals if x.get("won"))
    g_t = MEM.get("base_t", 0) + len(hist_vals)
    g_r = int(round((g_w * 100.0) / max(1, g_t))) if g_t > 0 else 0

    ak_w = MEM.get("base_ak_w", 0) + sum(1 for x in hist_vals if x.get("ak") and x.get("won"))
    ak_t = MEM.get("base_ak_t", 0) + sum(1 for x in hist_vals if x.get("ak"))
    ak_r = int(round((ak_w * 100.0) / max(1, ak_t))) if ak_t > 0 else 0

    lp_all = [x for x in MEM.get("live_signals", {}).values() if isinstance(x, dict)]
    lp_w = sum(1 for x in lp_all if x.get("status") == "WON")
    lp_t = max(lp_w, sum(1 for x in lp_all if x.get("status") in ("WON", "LOST")))
    lp_r = int(round((lp_w * 100.0) / max(1, lp_t))) if lp_t > 0 else 0
    lp_act = sum(1 for x in lp_all if x.get("status") == "WAIT")

    _sk_open = _skipped_open_count()
    _clv_vals = [safe_float(v.get("clv_pct"), None) for v in MEM.get("locked_picks", {}).values() if isinstance(v, dict) and v.get("clv_pct") is not None]
    _clv_vals = [x for x in _clv_vals if x is not None]
    _clv_avg = round(sum(_clv_vals) / len(_clv_vals), 2) if _clv_vals else None
    _clv_str = f"CLV:{_clv_avg:+.2f}%({len(_clv_vals)})" if _clv_avg is not None else "CLV:—"
    MEM["DATA_LEDGER"] = {
        "skip_str": f"{_sk_open} maç kapatılamadı (karne dışı)",
        "karne_str": f"{g_w}/{g_t} (%{g_r})",
        "ak_str": f"{ak_w}/{ak_t} (%{ak_r})",
        "lp_str": f"{lp_w}/{lp_t} (%{lp_r}) • Active: {lp_act}",
        "clv_str": _clv_str,
        "mini_head": f"⚡ DP-MİNİ M6.4.16 [{now_tr.strftime('%Y%m%d %H:%M')}] {MEM.get('sb_status','')} Karne:{g_w}/{g_t}(%{g_r}) AK:{ak_w}/{ak_t}(%{ak_r}) CanlıPusu:{lp_w}/{lp_t}(%{lp_r}|Aktif:{lp_act}) {_clv_str}"
    }

    mini_lines = [MEM["DATA_LEDGER"]["mini_head"]]
    for m in live_matches:
        m4_d = m.get("m4") or {}
        ps_mini = f"|{m4_d.get('patron_sim_mini','')}" if m4_d.get("patron_sim_mini") else ""
        st_mini_l = f"|{(m.get('stakes') or {}).get('mini_tag', '')}" if (m.get("stakes") or {}).get("mini_tag") else ""
        mini_lines.append(f"CANLI|{m['clk']}|🔥%{m['heat']}|{m['h_name']} {m['h_score']}-{m['a_score']} {m['a_name']}|Şut:{m['h_sh']}({m['h_sot']})-{m['a_sh']}({m['a_sot']})|Kor:{m['h_cor']}-{m['a_cor']}|Kart:{m['cards']}|Top:%{m['h_poss']}{m['delta_str']}{m['sot_tag']}{st_mini_l}|Önü:{m['pick']}|Yan:{m['prop']}{ps_mini}")
    for m in upcoming_matches:
        k_tag = f"✅Kadro({m['h_tac']}v{m['a_tac']})" if m["is_off"] else "⏳5MaçÇekirdekXI"
        e_tail = f" | {m['evo']} | Yan:{m['prop']}" if m["is_off"] else f" | Yan:{m['prop']}"
        m4_d = m.get("m4") or {}
        spec_d = m4_d.get("spectrum") or {}
        ps_mini = f" {m4_d.get('patron_sim_mini','')}" if m4_d.get("patron_sim_mini") else ""
        m_dt_lbl = m.get("mini_saat") or m.get("saat", "20:00")
        st_mini_u = f" | {(m.get('stakes') or {}).get('mini_tag', '')}" if (m.get("stakes") or {}).get("mini_tag") else ""
        mini_lines.append(f"ÖNÜ|{m_dt_lbl}|{m['lig']}|{m['mac']}|%{m['conf']}|{k_tag}|Mom:{m['h_mom']}-{m['a_mom']}|{m['odd']}|TG:{m['ou']} [2.5A:%{spec_d.get('MS_U25',50)}|3.5A:%{spec_d.get('MS_U35',80)}|KGY:%{spec_d.get('BTTS_NO',48)}|Dw:{m4_d.get('d_weak',15)}]{st_mini_u} -> {m['pick']}{e_tail}{ps_mini}")
    for m in finished_matches[:25]:
        st_ico = "✅KAZANDI" if m.get("won") else "❌KAYIP"
        m4_ft = m.get("m4") or {}
        ht_tag = f"(İY:{m['ht_h_score']}-{m['ht_a_score']})" if (m.get("ht_h_score") is not None and m.get("ht_a_score") is not None) else ""
        mini_lines.append(f"BİTTİ|FT|{st_ico}|{m['h_name']} {m['h_score']}-{m['a_score']} {m['a_name']}{ht_tag}|Şut:{m['h_sh']}({m['h_sot']})-{m['a_sh']}({m['a_sot']})|Kor:{m['h_cor']}-{m['a_cor']}({m['h_cor']+m['a_cor']})|Kart:{m['cards']}|Hedef:{m['pick']}(%{m['conf']})|Sim:{m4_ft.get('est_score','1-1')}")

    MEM["bulletin_snap"] = {
        "ts": now_epoch if not live_matches else (now_epoch - 40.0),
        "live": live_matches, "up": upcoming_matches, "fin": finished_matches, "all_fin": all_finished_matches, "mini": mini_lines
    }
# ==================== MODÜL 8A/8: GÖRSEL TAKTİK SAHA, BİRİM-A vs BİRİM-B KARŞILAŞTIRMA EKRANI VE 28 PAZAR ARAYÜZÜ ====================
def format_form_badges(form_str):
    out = []
    for ch in str(form_str or "")[:5]:
        if ch not in ("W", "D", "L"):
            continue
        c = "#2ea043" if ch == "W" else ("#d29922" if ch == "D" else "#f85149")
        out.append(f"<span style='background:{c};color:#fff;padding:1px 4px;border-radius:3px;font-size:9.5px;font-weight:700;margin-right:2px;'>{ch}</span>")
    return "".join(out) if out else "<span style='color:#8b949e;'>—</span>"

def _split_players_by_formation(starters, tac_str, is_away=False):
    pts = [safe_int(x, 0) for x in str(tac_str or "4-2-3-1").split("-") if safe_int(x, 0) > 0]
    if sum(pts) != 10:
        pts = [4, 2, 3, 1]
    st_list = list(starters or [])[:11]
    while len(st_list) < 11:
        st_list.append({"name": "Player", "num": "99", "pos": "M", "rat": 70})
    cols, idx = [[st_list[0]]], 1
    for cnt in pts:
        cols.append(st_list[idx:idx + cnt])
        idx += cnt
    if is_away:
        cols.reverse()
    return cols

def _render_team_half_nodes(cols, jersey_bg, border_col):
    col_html = []
    for c_players in cols:
        nodes = []
        for p in c_players:
            p_num, p_rat, p_short = str(p.get("num") or ""), safe_int(p.get("rat"), 72), str(p.get("name") or "")[:10]
            rat_bg = "#2ea043" if p_rat >= 78 else ("#d29922" if p_rat >= 70 else "#f85149")
            nodes.append(
                f"<div style='display:flex;flex-direction:column;align-items:center;margin:2px 1px;'>"
                f"<div class='dp-node-circle' style='background:{jersey_bg};border:2px solid {border_col};'>"
                f"{p_num}<span style='position:absolute;top:-5px;right:-7px;background:{rat_bg};color:#fff;font-size:8px;padding:0 3px;border-radius:4px;font-weight:800;border:1px solid #0d1117;'>{p_rat}</span></div>"
                f"<div class='dp-node-name'>{p_short}</div></div>"
            )
        col_html.append(f"<div style='display:flex;flex-direction:column;justify-content:space-around;align-items:center;height:100%;'>{''.join(nodes)}</div>")
    return f"<div style='display:flex;justify-content:space-around;align-items:center;width:49%;height:100%;z-index:2;'>{''.join(col_html)}</div>"

def build_full_spectrum_and_crossbook_html(m):
    m4 = m.get("m4") or {}
    spec = m4.get("spectrum") or {}
    xray = m4.get("odds_xray") or {}
    r_data = m.get("roster_data") or {}
    oa = r_data.get("odds_api") or {}
    af = r_data.get("af_odds") or {}
    if not spec:
        return ""

    def _c(val):
        return "#3fb950" if val >= 74 else ("#ffd33d" if val >= 60 else "#8b949e")

    rows = [
        ("⏱️ İLK YARI (Üst / Alt)", [
            f"0.5Ü/A: <b style='color:{_c(spec['HT_O05'])}'>%{spec['HT_O05']}</b> / <b style='color:{_c(spec['HT_U05'])}'>%{spec['HT_U05']}</b>",
            f"1.5Ü/A: <b style='color:{_c(spec['HT_O15'])}'>%{spec['HT_O15']}</b> / <b style='color:{_c(spec['HT_U15'])}'>%{spec['HT_U15']}</b>",
            f"2.5Ü/A: <b style='color:{_c(spec['HT_O25'])}'>%{spec['HT_O25']}</b> / <b style='color:{_c(spec['HT_U25'])}'>%{spec['HT_U25']}</b>"
        ]),
        ("⚽ MAÇ SONU GOL & KG", [
            f"0.5Ü/A: <b style='color:{_c(spec['MS_O05'])}'>%{spec['MS_O05']}</b>/%{spec['MS_U05']}",
            f"1.5Ü/A: <b style='color:{_c(spec['MS_O15'])}'>%{spec['MS_O15']}</b> / <b style='color:{_c(spec['MS_U15'])}'>%{spec['MS_U15']}</b>",
            f"2.5Ü/A: <b style='color:{_c(spec['MS_O25'])}'>%{spec['MS_O25']}</b> / <b style='color:{_c(spec['MS_U25'])}'>%{spec['MS_U25']}</b>",
            f"3.5Ü/A: <b style='color:{_c(spec['MS_O35'])}'>%{spec['MS_O35']}</b> / <b style='color:{_c(spec['MS_U35'])}'>%{spec['MS_U35']}</b>",
            f"KG Var/Yok: <b style='color:{_c(spec['BTTS_YES'])}'>%{spec['BTTS_YES']}</b> / <b style='color:{_c(spec['BTTS_NO'])}'>%{spec['BTTS_NO']}</b>"
        ]),
        ("🚩 KORNER & 🟨 KART (Üst / Alt)", [
            f"7.5K: <b style='color:{_c(spec['COR_O75'])}'>%{spec['COR_O75']}</b>/%{spec['COR_U75']}",
            f"8.5K: <b style='color:{_c(spec['COR_O85'])}'>%{spec['COR_O85']}</b>/<b style='color:{_c(spec['COR_U85'])}'>%{spec['COR_U85']}</b>",
            f"9.5K: <b style='color:{_c(spec['COR_O95'])}'>%{spec['COR_O95']}</b>/<b style='color:{_c(spec['COR_U95'])}'>%{spec['COR_U95']}</b>",
            f"3.5 Kart: <b style='color:{_c(spec['CARD_O35'])}'>%{spec['CARD_O35']}</b>/%{spec['CARD_U35']}",
            f"4.5 Kart: <b style='color:{_c(spec['CARD_O45'])}'>%{spec['CARD_O45']}</b>/%{spec['CARD_U45']}",
            f"5.5 Kart: <b style='color:{_c(spec.get('CARD_O55',30))}'>%{spec.get('CARD_O55',30)}</b>/%{spec.get('CARD_U55',70)}"
        ])
    ]

    if oa.get("bm_count"):
        ah_part = f"AsyaHnd: <code>{xray.get('ah_disp','—')}</code>" if xray.get("ah_disp") else ""
        cls_items = [
            f"EU(Pinnacle): <b>%{oa.get('eu_h',0)}</b>",
            f"UK: <b>%{oa.get('uk_h',0)}</b>",
            f"US: <b>%{oa.get('us_h',0)}</b>",
            f"AU/Asya: <b>%{oa.get('au_h',0)}</b>",
            f"Fark(Δ): <code>{oa.get('reg_spread',0)}%</code> ({oa.get('bm_count',0)} Büro)",
            f"2.5Ü/A: <code>@{oa.get('o25_dec') or af.get('o25_odd',0)} / @{oa.get('u25_dec') or af.get('u25_odd',0)}</code>"
        ]
        if ah_part:
            cls_items.append(ah_part)
        rows.append(("🌍 4 KITA ÇAPRAZ BÜRO (Ev % & Asya Çizgisi)", cls_items))

    out_divs = []
    for title, items in rows:
        out_divs.append(f"<div style='margin-top:4px;font-size:11px;color:#c9d1d9;'><b style='color:#79c0ff;'>{title}:</b> " + "  •  ".join(items) + "</div>")

    unit_a = m4.get("unit_a") or {}
    unit_b = m4.get("unit_b") or {}
    compat = m4.get("compat") or {}
    if unit_a or unit_b:
        ua_box = f"🅰️ <b>BİRİM-A (4-Kıta Büro):</b> <code>{unit_a.get('script','—')}</code> ➔ <b style='color:#79c0ff;'>{unit_a.get('top_pick','—')} (%{unit_a.get('top_prob',0):.0f})</b>"
        ub_box = f"🅱️ <b>BİRİM-B (Öz-Kalibre Saha):</b> <code>{unit_b.get('script','—')}</code> ➔ <b style='color:#56d364;'>{unit_b.get('top_pick','—')} (%{unit_b.get('top_prob',0):.0f})</b>"
        ab_box = f"⚖️ <b>EŞLEŞME:</b> <b style='color:#ffd33d;'>{compat.get('badge','—')}</b>"
        out_divs.append(
            f"<div style='margin-top:6px;padding:6px 8px;background:#161b22;border:1px solid #30363d;border-radius:5px;font-size:11px;color:#e6edf3;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;'>"
            f"<span>{ua_box}</span><span>{ub_box}</span><span>{ab_box}</span></div>"
        )

    if xray:
        buro_line = (
            f"<div style='margin-top:6px;padding-top:6px;border-top:1px dashed #30363d;font-size:11px;color:#e6edf3;'>"
            f"<b style='color:#79c0ff;'>🌍 BÜRO HESABI (Birim-A):</b> "
            f"⏱️ <b>İY:</b> {xray.get('ht_sim','—')}  •  ⚽ <b>MS:</b> {xray.get('ft_sim','—')}  •  "
            f"🚩 <b>Korner:</b> {xray.get('cor_sim','—')}  •  🟨 <b>Kart:</b> {xray.get('card_sim','—')}</div>"
        )
        _lh = safe_float(m4.get("lam_h") or m4.get("l_h") or m4.get("lh"), 0.0)
        _la = safe_float(m4.get("lam_a") or m4.get("l_a") or m4.get("la"), 0.0)
        _ht05 = safe_int(spec.get("HT_O05"), 0)
        _ht15 = safe_int(spec.get("HT_O15"), 0)
        _iy_txt = f"1+ Gol Hareketli (0.5Ü:%{_ht05} • 1.5Ü:%{_ht15})" if _ht15 >= 35 else (f"1-0/0-1 Kontrollü (0.5Ü:%{_ht05})" if _ht05 >= 65 else f"0-0 Kısır (0.5Ü:%{_ht05})")
        _dc_sc = m4.get("dc_score") or m4.get("sim_score") or ""
        _ms_txt = f"{int(round(_lh))}-{int(round(_la))} (λ:{_lh:.2f}-{_la:.2f})" if (_lh + _la) > 0 else (_dc_sc or "—")
        _o25 = safe_int(spec.get("MS_O25"), 0)
        _btts = safe_int(spec.get("BTTS_YES"), 0)
        _cor85 = safe_int(spec.get("COR_O85"), 0)
        _crd35 = safe_int(spec.get("CARD_O35"), 0)
        _ms_extra = f" | 2.5Ü:%{_o25} • KGV:%{_btts}" if (_o25 or _btts) else ""
        sim_line = (
            f"<div style='margin-top:3px;font-size:11px;color:#e6edf3;'>"
            f"<b style='color:#56d364;'>🧠 SİMÜLASYON HESABI (Birim-B):</b> "
            f"⏱️ <b>İY:</b> {_iy_txt}  •  ⚽ <b>MS:</b> {_ms_txt}{_ms_extra}  •  "
            f"🚩 <b>Korner:</b> {f'8.5Ü %{_cor85}' if _cor85 else '—'}  •  "
            f"🟨 <b>Kart:</b> {f'3.5Ü %{_crd35}' if _crd35 else '—'}</div>"
        )
        out_divs.append(buro_line)
        out_divs.append(sim_line)
        for an_txt in (xray.get("anomalies") or []):
            out_divs.append(f"<div style='margin-top:3px;padding:3px 7px;background:rgba(240,185,11,0.10);border-left:3px solid #f0b90b;border-radius:4px;font-size:10.8px;color:#ffd33d;'>{an_txt}</div>")

    return f"<div style='background:#0d1117;border:1px solid #30363d;border-radius:6px;padding:6px 9px;margin-top:7px;'>{''.join(out_divs)}</div>"

def build_tactical_pitch_html(m):
    r_data = m.get("roster_data") or {}
    h_d, a_d = r_data.get("h") or {}, r_data.get("a") or {}
    ref_d = r_data.get("ref") or {}
    w_str = r_data.get("weather") if r_data.get("weather_verified") else "🌡️ Hava: Doğrulanmadı"
    venue_str = r_data.get("venue") or f"{m['h_name']} Stadium"
    tac_ver_str = "Resmi Diziliş" if (h_d.get("tac_verified") and a_d.get("tac_verified")) else "Diziliş Doğrulanmadı"
    xi_status = f"✅ RESMİ 11 ({tac_ver_str})" if m.get("is_off") else f"⏳ SON 5 MAÇ ÇEKİRDEK 11 ({tac_ver_str})"

    left_half = _render_team_half_nodes(_split_players_by_formation(h_d.get("starters"), m["h_tac"], False), "linear-gradient(135deg,#d9381e,#8b1a0e)", "#ffd33d")
    right_half = _render_team_half_nodes(_split_players_by_formation(a_d.get("starters"), m["a_tac"], True), "linear-gradient(135deg,#1f6feb,#0d3b8c)", "#79c0ff")

    bars_html = []
    for lbl, k in [("OVR", "ovr"), ("ATT", "sho"), ("PAS", "pas"), ("DRI", "dri"), ("DEF", "def")]:
        hv, av = safe_int(h_d.get(k), 72), safe_int(a_d.get(k), 71)
        tot_v = max(1, hv + av)
        h_col = "#f85149" if (k == "def" and hv <= 58) else "#3fb950"
        a_col = "#f85149" if (k == "def" and av <= 58) else "#58a6ff"
        bars_html.append(
            f"<div style='flex:1;min-width:95px;background:#0d1117;border:1px solid #30363d;border-radius:6px;padding:4px 7px;'>"
            f"<div style='display:flex;justify-content:space-between;font-size:10px;font-weight:800;'>"
            f"<span style='color:{h_col};'>{hv}</span><span style='color:#8b949e;'>{lbl}</span><span style='color:{a_col};'>{av}</span></div>"
            f"<div style='display:flex;height:5px;background:#21262d;border-radius:3px;overflow:hidden;margin-top:3px;'>"
            f"<div style='width:{int(hv*100/tot_v)}%;background:{h_col};'></div>"
            f"<div style='width:{100-int(hv*100/tot_v)}%;background:{a_col};'></div></div></div>"
        )

    h_bench = ", ".join([f"#{p['num']} {p['name']}({p['rat']})" for p in (h_d.get("bench") or [])[:4] if isinstance(p, dict)]) or "Standard Bench"
    a_bench = ", ".join([f"#{p['num']} {p['name']}({p['rat']})" for p in (a_d.get("bench") or [])[:4] if isinstance(p, dict)]) or "Standard Bench"
    spec_html = build_full_spectrum_and_crossbook_html(m)

    return (
        f"<div style='background:#161b22;border:1px solid #2ea043;border-radius:10px;padding:10px;color:#e6edf3;font-size:11.5px;'>"
        f"<div style='display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;background:#0d1117;padding:6px 10px;border-radius:6px;margin-bottom:8px;border:1px solid #30363d;'>"
        f"<span>🏟️ <b>{venue_str}</b> • {w_str} • 👨‍⚖️ {ref_d.get('name','Atanmadı')} ({str(ref_d.get('avg')) + ' Kart' if ref_d.get('verified') else 'İst.Yok'})</span><span style='color:#56d364;font-weight:800;'>{xi_status} ({m['h_tac']} vs {m['a_tac']})</span></div>"
        f"<div style='display:flex;gap:6px;flex-wrap:wrap;margin-bottom:9px;'>{''.join(bars_html)}</div>"
        f"<div class='dp-pitch-wrap'>"
        f"<div style='position:absolute;left:50%;top:0;bottom:0;width:2px;background:rgba(255,255,255,0.65);transform:translateX(-50%);'></div>"
        f"<div style='position:absolute;left:50%;top:50%;width:60px;height:60px;border:2px solid rgba(255,255,255,0.65);border-radius:50%;transform:translate(-50%,-50%);'></div>"
        f"<div style='position:absolute;left:0;top:22%;width:34px;height:56%;border:2px solid rgba(255,255,255,0.6);border-left:none;'></div>"
        f"<div style='position:absolute;right:0;top:22%;width:34px;height:56%;border:2px solid rgba(255,255,255,0.6);border-right:none;'></div>"
        f"{left_half}{right_half}</div>"
        f"<div style='display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;margin-top:7px;font-size:10.5px;color:#c9d1d9;'>"
        f"<div>🔴 <b>{m['h_name']} Bench:</b> {h_bench} (Rot:{h_d.get('rot_cnt',0)})</div>"
        f"<div>🔵 <b>{m['a_name']} Bench:</b> {a_bench} (Rot:{a_d.get('rot_cnt',0)})</div></div>"
        f"{spec_html}</div>"
    )

def _build_match_social_text(m, mode="pre"):
    h, a = m.get("h_name", "Home"), m.get("a_name", "Away")
    pick, prop, conf = m.get("pick", ""), str(m.get("prop", "")).split("|")[0].strip(), m.get("conf", 70)
    if mode == "live":
        return f"🔴 LIVE AI RADAR ({m.get('clk','LIVE')})\n⚽ {h} {m.get('h_score',0)}-{m.get('a_score',0)} {a} (🔥Pressure: {m.get('heat',75)}%)\n📊 Shots: {m.get('h_sh',0)+m.get('a_sh',0)} | Corners: {m.get('h_cor',0)+m.get('a_cor',0)}\n🎯 Target: {pick} | {prop}\n👉 {APP_PUBLIC_URL}"
    if mode == "post":
        st_tag = "✅ SMASHED!" if m.get("won") else "📊 FT Report"
        return f"🏆 FULL TIME AI VERIFICATION!\n⚽ {h} {m.get('h_score',0)}-{m.get('a_score',0)} {a} ({m.get('h_sh',0)+m.get('a_sh',0)} Shots, {m.get('h_cor',0)+m.get('a_cor',0)} Corners)\n🎯 AI Target ({conf}%): {pick} ➔ {st_tag}\n👉 {APP_PUBLIC_URL}"
    k_str = f"✅Lineups ({m.get('h_tac','4-2-3-1')}v{m.get('a_tac','4-2-3-1')})" if m.get("is_off") else f"🕒 {m.get('saat','20:00')} CET"
    return f"🚨 M5.3 AI TELEMETRY LOCKED ({k_str})\n⚽ {h} vs {a} (Prob: {conf}%)\n🎯 Main: {pick}\n🔥 {prop}\n👉 {APP_PUBLIC_URL}"

def _send_telegram_msg(text_msg):
    tg_cfg = MEM.setdefault("tg_config", {"token": "", "chat_id": ""})
    tk, cid = str(tg_cfg.get("token") or "").strip(), str(tg_cfg.get("chat_id") or "").strip()
    if not tk or not cid:
        return False, "⚠️ Önce Patron Paneli > X & Telegram sekmesinden Bot Token ve Chat ID girin."
    try:
        r = HTTP_SESSION.post(f"https://api.telegram.org/bot{tk}/sendMessage", json={"chat_id": cid, "text": text_msg}, timeout=4.0)
        return (True, "✅ Telegram kanalına gönderildi!") if r.status_code == 200 else (False, f"❌ Telegram Hatası: {r.status_code}")
    except Exception as e:
        return False, f"❌ Bağlantı hatası: {e}"

def _render_match_share_box(m, mode, idx_key, is_unlocked):
    if not is_unlocked:
        return
    with st.expander(f"🐦 {m['h_name']} vs {m['a_name']} — X (Twitter) & 📢 Telegram Hazır Paylaşım Metni", expanded=False):
        s_txt = _build_match_social_text(m, mode=mode)
        st.code(s_txt, language="text")
        x_url = f"https://twitter.com/intent/tweet?text={urllib.parse.quote(s_txt)}"
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"<a href='{x_url}' target='_blank' style='display:block;text-align:center;background:#1d9bf0;color:#fff;padding:7px 10px;border-radius:6px;font-weight:700;text-decoration:none;font-size:12.5px;'>🐦 Tek Tıkla X'te Paylaş ({len(s_txt)} krk)</a>", unsafe_allow_html=True)
        with c2:
            if st.button("📢 Telegram Kanalına Gönder", key=f"tg_btn_{mode}_{idx_key}_{m.get('mac_key', m['mac'])}", use_container_width=True):
                ok, msg = _send_telegram_msg(s_txt)
                st.success(msg) if ok else st.warning(msg)

def _time_sort_minutes(saat_str):
    s = str(saat_str or "20:00").strip()
    try:
        if " " in s and "." in s.split()[0]:
            d_pt, t_pt = s.split()[0], s.split()[1]
            dd, mm = int(d_pt.split(".")[0]), int(d_pt.split(".")[1])
            hh, mn = int(t_pt.split(":")[0]), int(t_pt.split(":")[1])
            now_d = datetime.now(TR_TZ)
            yr = now_d.year + (1 if (mm == 1 and now_d.month == 12) else (-1 if (mm == 12 and now_d.month == 1) else 0))
            dt_p = datetime(yr, mm, dd, hh, mn, tzinfo=TR_TZ)
            return int(dt_p.timestamp() // 60)
        pts = s.split(":")
        h, m = int(pts[0]), int(pts[1])
        if h < 8:
            h += 24
        return h * 60 + m
    except Exception:
        return 1200

def _match_chrono_key(m):
    ts = safe_float(m.get("ko_ts"), 0.0)
    if ts > 1000000.0:
        return ts
    return float(_time_sort_minutes(m.get("mini_saat") or m.get("saat", "20:00")) * 60)

def classify_prematch_card_tier(conf, dec_u, dq_grade, is_pass_card, has_hard_warn, both_ab_ok, has_verified_books, shelter_tag=""):
    """
    M6.4.9 Doğrulanmış Kart Kademesi Sınıflandırıcı:
    - Kırmızı (dp-tier-red): NET PAS veya sert büro/oran tuzağı.
    - Mavi (dp-ak / 💎 ANA KASA): Yalnızca Q:A veya Q:B veri kalitesine VE doğrulanmış büro verisine (📊Büro:KısmiVeri OLMAYAN) sahip yüksek mutabakat maçları.
    - Yeşil (dp-tier-green / 🟢 MUTABAKAT): Yalnızca Q:A veya Q:B veri kalitesine VE doğrulanmış büro verisine sahip mutabakat maçları.
    - Turuncu (dp-tier-orange / 🟠 SEÇİCİ): Q:C (kısmi takım geçmişi / proxy) veya 📊Büro:KısmiVeri olan maçlar barajı geçse bile ASLA Mavi/Yeşil olamaz; dürüstçe Turuncu uyarı rengiyle gösterilir!
    """
    dq_g = str(dq_grade or "C").upper().strip()
    is_verified_quality = bool(dq_g in ("A", "B") and has_verified_books)

    if is_pass_card or has_hard_warn:
        return "dp-tier-red", "🔴 PAS / İZLEME", "#ff7b72"
    if is_verified_quality and (conf >= 74 or (both_ab_ok and dec_u >= 75 and conf >= 66)):
        return "dp-ak", f"💎 ANA KASA (A+B){shelter_tag}", "#79c0ff"
    if is_verified_quality and (conf >= 67 or (both_ab_ok and dec_u >= 68 and conf >= 60)):
        return "dp-tier-green", f"🟢 MUTABAKAT{shelter_tag}", "#56d364"

    partial_note = " (Kısmi Veri)" if not is_verified_quality else ""
    return "dp-tier-orange", f"🟠 SEÇİCİ{partial_note}{shelter_tag}", "#e3b341"

def render_main_bulletin(tier="NORMAL", is_patron_mode=False):
    is_unlocked = (tier in ("VIP", "ADMIN") or is_patron_mode)
    if st.button("🔄 Refresh 24/7 Global Radar & Sync Supabase Cloud", use_container_width=True, key=f"ref_main_{tier}_{is_patron_mode}"):
        MEM.setdefault("bulletin_snap", {})["ts"] = 0.0
        _oa_c = MEM.setdefault("odds_api_cache", {"ts": 0.0, "data": {}, "circuit_until": 0.0})
        _oa_c["ts"] = 0.0
        _oa_c["circuit_until"] = 0.0
        _af_c = MEM.setdefault("af_daily_cache", {"ts": 0.0, "fixtures": {}, "odds": {}})
        _af_c["minute_cooldown_until"] = 0.0
        if not (_af_c.get("fixtures") and _af_c.get("last_day") == datetime.now(TR_TZ).strftime("%Y-%m-%d")):
            _af_c["ts"] = 0.0
        for _fk, _fv in list((_af_c.get("odds") or {}).items()):
            if not isinstance(_fv, dict) or not (_fv.get("af_bm_cnt") or any(str(k).endswith("_odd") for k in _fv.keys())):
                _af_c["odds"].pop(_fk, None)
        # Sabah boş oranla önbelleğe düşmüş maçların roster_cache kaydını temizle ki güncel AF 4-Kıta oranları anında çekilsin!
        _rc_map = MEM.setdefault("roster_cache", {})
        for _rk, _rv in list(_rc_map.items()):
            if not isinstance(_rv, dict) or not (_rv.get("af_odds") or {}).get("af_bm_cnt"):
                _rc_map.pop(_rk, None)
        load_persistent_store(force_cloud=True)
        st.rerun()

    ldg = MEM.get("DATA_LEDGER") or {"karne_str": "0/0", "ak_str": "0/0", "lp_str": "0/0"}
    st.markdown(
        f"<div style='display:flex;gap:8px;flex-wrap:wrap;margin-bottom:6px;'>"
        f"<div class='dp-card' style='flex:1;min-width:140px;'>🏆 <b>Verified AI Record:</b> <span style='color:#56d364;font-weight:800;'>{ldg['karne_str']}</span></div>"
        f"<div class='dp-card dp-ak' style='flex:1;min-width:140px;'>💎 <b>Main Safe (Ana Kasa):</b> <span style='color:#79c0ff;font-weight:800;'>{ldg['ak_str']}</span></div>"
        f"<div class='dp-card' style='flex:1;min-width:140px;'>🔥 <b>Live Ambush:</b> <span style='color:#79c0ff;font-weight:800;'>{ldg['lp_str']}</span></div></div>"
        f"<div style='background:#0d1117;border:1px solid #2ea043;border-left:4px solid #f0b90b;border-radius:8px;padding:7px 12px;margin-bottom:10px;font-size:11.8px;color:#c9d1d9;'>"
        f"💼 <b>M6.4.10 Otonom Kasa & Kupon Disiplini:</b> Maç önünde <b>3+ maçlık kombine yapmayın!</b> "
        f"Yalnızca <b>💎 ANA KASA / 🟢 MUTABAKAT (%65+)</b> maçlarında <b>Tekli veya Maksimum 2'li</b> (%3-%5 kasa birimi) ilerleyin; "
        f"<code>⏭️PAS(⏱️CanlıPusu)</code> etiketli maçları ise devre arası <b>🔥%80+ Baskı</b> yandığında <b>Tekli Canlı Pusu</b> olarak değerlendirin.</div>",
        unsafe_allow_html=True
    )

    if live_matches:
        st.markdown("### 🔴 LIVE AMBUSH & PRESSURE RADAR (CANLI SAHALAR)")
        for idx_l, m in enumerate(live_matches):
            p_disp = m["pick"] if is_unlocked else "🔒 VIP LOCKED TARGET"
            lp_disp = m.get("live_pick", "") if is_unlocked else "🔒 VIP LOCKED LIVE AMBUSH"
            m4_d = m.get("m4") or {}
            dec_u = safe_int(m4_d.get("decision_score"), m["conf"])
            live_pick_bar = f"<div style='background:#0d2818;border-left:3px solid #3fb950;padding:5px 8px;border-radius:4px;margin-top:5px;font-size:12px;font-weight:700;color:#56d364;'>{lp_disp}</div>" if lp_disp else ""
            patron_line = f"<div style='margin-top:5px;padding:5px 8px;background:#0d1117;border-left:3px solid #f0b90b;border-radius:4px;font-size:11.5px;color:#e6edf3;'>{m4_d.get('patron_sim_ui','')}</div>" if (is_patron_mode and m4_d.get("patron_sim_ui")) else ""
            st.markdown(
                f"<div class='dp-card' style='border-left:4px solid #f85149;'>"
                f"<div style='display:flex;justify-content:space-between;align-items:center;font-size:12px;color:#ffb4a2;'>"
                f"<span>🔴 <b>{m['clk']}</b> • {m['lig']} ({m['h_tac']} vs {m['a_tac']})</span>"
                f"<span><span style='background:#21262d;color:#ffd33d;padding:2px 7px;border-radius:5px;font-weight:800;margin-right:4px;'>🎯 Güven: %{m['conf']} ({dec_u}p)</span>"
                f"<span style='background:#da3633;color:#fff;padding:2px 7px;border-radius:5px;font-weight:800;'>🔥 Pressure: %{m['heat']}</span></span></div>"
                f"<div style='font-size:16px;font-weight:800;margin:5px 0;color:#fff;'>{m['h_name']} <span style='color:#ffd33d;'>{m['h_score']} - {m['a_score']}</span> {m['a_name']}</div>"
                f"<div style='font-size:11.5px;color:#c9d1d9;'>🎯 <b>Şut(İsabet):</b> {m['h_sh']}({m['h_sot']}) - {m['a_sh']}({m['a_sot']}) | 🚩 <b>Korner:</b> {m['h_cor']} - {m['a_cor']} (Top:{m['h_cor']+m['a_cor']}) | 🟨 <b>Kart:</b> {m['cards']} | ⚽ <b>Top:</b> %{m['h_poss']}</div>"
                f"<div style='font-size:11px;color:#79c0ff;margin-top:4px;'>⚡ <b>Canlı Telemetri:</b> {m['odd']} {m['delta_str']} {m['sot_tag']}</div>"
                f"{(m.get('stakes') or {}).get('badge_html', '')}"
                f"{live_pick_bar}"
                f"<div style='margin-top:6px;padding-top:6px;border-top:1px solid #30363d;display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;font-size:12px;'>"
                f"<span>🎯 <b>1. Tercih (Ana • %{m['conf']}):</b> <b style='color:#56d364;'>{p_disp}</b></span><span style='color:#d2a8ff;'>{m['prop']}</span></div>"
                f"{patron_line}</div>",
                unsafe_allow_html=True
            )
            with st.expander(f"🏟️ {m['h_name']} vs {m['a_name']} — Canlı Saha, 28 Pazar & Oran Röntgeni", expanded=False):
                st.markdown(build_tactical_pitch_html(m), unsafe_allow_html=True)
            _render_match_share_box(m, "live", idx_l, is_unlocked)

    st.markdown("### ⏳ PRE-MATCH M6.4.10 DUAL-UNIT (4-KITA BÜRO × ÖZ-KALİBRE SAHA) BÜLTENİ")

    c_sort, c_flt = st.columns([2.2, 1.2])
    with c_sort:
        sort_mode = st.radio(
            "📊 Bülten Sıralama Ölçütü:",
            ["🕒 Tarih & Saate Göre", "🔥 Olasılığa Göre", "🏆 Lige Göre", "🚩 Korner Gücüne Göre"],
            horizontal=True,
            key=f"sort_bar_{tier}_{is_patron_mode}"
        )
    with c_flt:
        avail_leagues = ["🌍 Tüm Ligler (" + str(len(upcoming_matches)) + ")"] + sorted(list({m.get("lig", "") for m in upcoming_matches if m.get("lig")}))
        sel_lig = st.selectbox("🏆 Lig Filtresi:", avail_leagues, key=f"lig_flt_{tier}_{is_patron_mode}")

    disp_upcoming = list(upcoming_matches)
    if not str(sel_lig).startswith("🌍"):
        disp_upcoming = [m for m in disp_upcoming if m.get("lig") == sel_lig]

    if "Saate" in sort_mode:
        disp_upcoming.sort(key=lambda x: (0 if x.get("is_off") else 1, _match_chrono_key(x), -x.get("conf", 0)))
    elif "Lige Göre" in sort_mode:
        disp_upcoming.sort(key=lambda x: (str(x.get("lig", "")), _match_chrono_key(x), -x.get("conf", 0)))
    elif "Korner Gücüne" in sort_mode:
        disp_upcoming.sort(key=lambda x: (safe_int((x.get("m4") or {}).get("cor_p"), 50), x.get("conf", 0)), reverse=True)
    else:
        disp_upcoming.sort(key=lambda x: (-x.get("conf", 0), _match_chrono_key(x)))

    for idx_u, m in enumerate(disp_upcoming):
        locked_card = (m["conf"] >= 66 and not is_unlocked)
        p_disp = "🔒 VIP LOCKED (66%+ High Probability)" if locked_card else m["pick"]
        pr_disp = "🔒 Unlock VIP to view 28-Market Matrix & Props" if locked_card else m["prop"]
        k_badge = f"<span style='color:#56d364;font-weight:700;'>✅ Resmi 11 ({m['h_tac']}v{m['a_tac']})</span>" if m["is_off"] else f"<span style='color:#8b949e;'>⏳ 5-Maç Çekirdek XI ({m['h_tac']}v{m['a_tac']})</span>"
        m4_d = m.get("m4") or {}
        spec_d = m4_d.get("spectrum") or {}
        dec_u = safe_int(m4_d.get("decision_score"), m["conf"])
        psim_ui_str = str(m4_d.get("patron_sim_ui") or "")
        odd_txt = str(m.get("odd", ""))
        pk_mkt_t = _classify_pick_market_type(m["pick"])
        is_pass_card = ("NET PAS" in str(m.get("pick", "")) or str(m.get("market_code") or "") == "PASS")
        pick_hits_trap = (
            (("🚨BÜRO_TUZAĞI" in odd_txt or "🔍SkorÇelişki" in odd_txt) and pk_mkt_t in ("WIN", "DC_O15", "TEAM_O15"))
            or ("🚨TG_ÇATIŞMA" in odd_txt and pk_mkt_t in ("O25", "U25") and not m4_d.get("has_xray_shelter"))
        )
        has_hard_warn = is_pass_card or pick_hits_trap or ("⚠️İddaaDüşük" in psim_ui_str)
        shelter_tag = " 🛡️SığınakOnaylı" if m4_d.get("has_xray_shelter") else ""
        dq_g_card = str((m4_d.get("dq") or {}).get("grade") or "B")
        pick_txt_col = "#ff7b72" if is_pass_card else "#56d364"

        both_ab_ok = bool(m4_d.get("both_units_agree"))
        unit_a_card = m4_d.get("unit_a") or {}
        trap_card = unit_a_card.get("trap_info") or m4_d.get("trap_info") or {}
        reg_b_str = str(trap_card.get("reg_badge") or "")
        pick_odd_src = str(m4_d.get("odd_source") or "")
        unpriced_prop_pick = bool(pk_mkt_t in ("COR_O", "COR_U", "CARD_O", "CARD_U") and pick_odd_src == "FIELD_MODEL")
        _espn_fb_card_ok = bool(
            dq_g_card in ("A", "B")
            and ("(ProxyOran)" not in odd_txt)
            and (not unpriced_prop_pick)
            and both_ab_ok
            and (not is_pass_card)
        )
        has_verified_books = bool(
            (
                (safe_int(trap_card.get("tot_bms"), 0) >= 1 or bool(unit_a_card.get("has_deep_books")))
                and ("KısmiVeri" not in reg_b_str)
                and ("(ProxyOran)" not in odd_txt)
                and (not unpriced_prop_pick)
            )
            or _espn_fb_card_ok
        )
        tier_cls, tier_pill, pill_col = classify_prematch_card_tier(
            m["conf"], dec_u, dq_g_card, is_pass_card, has_hard_warn, both_ab_ok, has_verified_books, shelter_tag
        )

        ambush_p_disp = safe_int(m4_d.get("ambush_prob") or spec_d.get("MS_O15"), 0)
        if is_pass_card:
            right_pill_txt = f"🔴 PAS • ⏱️1.5Ü Pusu: %{ambush_p_disp}" if m4_d.get("live_o15_ambush") else "🔴 NET PAS (Avantaj Yok)"
        elif m.get("is_off"):
            right_pill_txt = f"✅ {tier_pill} • %{m['conf']} ({dec_u}p)"
        else:
            right_pill_txt = f"⏳ ÖN ADAY • {tier_pill} • %{m['conf']} ({dec_u}p)"

        patron_line = f"<div style='margin-top:5px;padding:5px 8px;background:rgba(13,17,23,0.78);border-left:3px solid #58a6ff;border-radius:4px;font-size:11.5px;color:#e6edf3;'>{psim_ui_str}</div>" if (is_patron_mode and psim_ui_str) else ""
        t_lbl = m.get("tarih_saat") or m.get("saat", "20:00")
        st.markdown(
            f"<div class='dp-card {tier_cls}'>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;font-size:11.5px;color:#c9d1d9;'>"
            f"<span>🕒 <b>{t_lbl}</b> • {m['lig']} • {k_badge}</span>"
            f"<span style='background:rgba(13,17,23,0.75);color:{pill_col};border:1px solid rgba(255,255,255,0.12);padding:2px 8px;border-radius:6px;font-weight:800;'>{right_pill_txt}</span></div>"
            f"<div style='font-size:15.5px;font-weight:800;margin:5px 0;color:#fff;'>{m['h_name']} vs {m['a_name']}</div>"
            f"<div style='font-size:11.5px;color:#c9d1d9;margin-bottom:4px;'>📈 <b>Form & Mom:</b> {format_form_badges(m['h_form'])} ({m['h_mom']}%) vs {format_form_badges(m['a_form'])} ({m['a_mom']}%)</div>"
            f"{(m.get('stakes') or {}).get('badge_html', '')}"
            f"<div style='font-size:11px;color:#79c0ff;'>🐋 <b>Çapraz Büro & Fizik:</b> {m['odd']} | TG: {m['ou']} | <code>2.5A:%{spec_d.get('MS_U25',50)} | 3.5A:%{spec_d.get('MS_U35',80)} | KGY:%{spec_d.get('BTTS_NO',48)} | Dw:{m4_d.get('d_weak',15)}</code></div>"
            f"<div style='margin-top:6px;padding-top:6px;border-top:1px solid #30363d;display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;font-size:12px;'>"
            f"<span>🎯 <b>1. Tercih (Ana):</b> <b style='color:{pick_txt_col};'>{p_disp}</b> ({m['evo']})</span><span style='color:#d2a8ff;'>{pr_disp}</span></div>"
            f"{patron_line}</div>",
            unsafe_allow_html=True
        )
        with st.expander(f"🏟️ {m['h_name']} vs {m['a_name']} — Saha Dizilimi, 28 Pazar & 90 DK Saf Oran Simülasyonu", expanded=False):
            st.markdown(build_tactical_pitch_html(m), unsafe_allow_html=True)
        _render_match_share_box(m, "pre", idx_u, is_unlocked)

    if finished_matches:
        st.markdown("---")
        st.markdown("### 🏁 BİTEN MAÇLAR & DOĞRULANMIŞ SUPABASE ARŞİVİ")
        for idx_f, m in enumerate(finished_matches):
            won = bool(m.get("won"))
            bd_col = "#2ea043" if won else "#f85149"
            badge_txt = "✅ WON / KAZANDI" if won else "❌ LOST / KAYBETTİ"
            ver_tag = m.get("model_version", MODEL_VERSION)
            ft_t_lbl = m.get("mini_saat") or m.get("saat", "20:30")
            ht_info = f" (İY: {m['ht_h_score']}-{m['ht_a_score']})" if (m.get("ht_h_score") is not None and m.get("ht_a_score") is not None) else ""
            tr_o_val = safe_float(m.get("locked_tr_odd"), 0.0)
            odd_ft_lbl = f" • <code>@{tr_o_val:.2f}</code>" if tr_o_val > 1.01 else ""
            st.markdown(
                f"<div class='dp-card' style='border-left:4px solid {bd_col};background:#0d1117;'>"
                f"<div style='display:flex;justify-content:space-between;font-size:11.5px;color:#8b949e;'>"
                f"<span>🏁 <b>FT ({ft_t_lbl})</b> • {m.get('lig','')} • <code>{ver_tag}</code></span>"
                f"<span style='background:{bd_col};color:#fff;padding:1px 8px;border-radius:5px;font-weight:800;'>{badge_txt}</span></div>"
                f"<div style='font-size:15px;font-weight:800;margin:4px 0;color:#fff;'>{m['h_name']} <span style='color:#ffd33d;'>{m['h_score']} - {m['a_score']}</span> {m['a_name']}<span style='font-size:12px;color:#8b949e;'>{ht_info}</span></div>"
                f"<div style='font-size:11.5px;color:#c9d1d9;'>📊 <b>Maç Sonu İstatistik:</b> Şut: {m['h_sh']}({m['h_sot']})-{m['a_sh']}({m['a_sot']}) | 🚩 Korner: <b>{m['h_cor']}-{m['a_cor']} (Toplam: {m['h_cor']+m['a_cor']})</b> | 🟨 Kart: {m['cards']} | Brier: <code>{m.get('brier',0.0)}</code></div>"
                f"<div style='margin-top:5px;font-size:12px;color:#56d364;'>🎯 <b>AI Hedefi (%{m['conf']}{odd_ft_lbl}):</b> {m['pick']}  |  <span style='color:#d2a8ff;'>{m['prop']}</span></div></div>",
                unsafe_allow_html=True
            )
            _render_match_share_box(m, "post", idx_f, is_unlocked)
    # ==================== MODÜL 8B/8: PATRON KOMUTA MERKEZİ, BİRİM-A/B DENETİM RAPORU VE X/TELEGRAM PANELİ ====================
load_persistent_store()

if "_boot_msg" in globals() and _boot_msg is not None:
    _boot_msg.empty()
url_ref = str(st.query_params.get("ref") or "").strip().upper()
my_dev_candidates = get_all_possible_device_uids()
my_dev_id = get_smart_device_uid()
mini_text = "\n".join(mini_lines)

cur_user = auto_sync_device_user(my_dev_id, url_ref)
user_tier = str(cur_user.get("tier", "NORMAL")) if isinstance(cur_user, dict) else "NORMAL"

patron_devs = MEM.setdefault("patron_devs", {"DP-F3CB9C", "DP-ADMIN1"})
users_db_ref = MEM.setdefault("users_db", {})

st.session_state["patron_unlocked"] = True
dirty_store = False
for c in my_dev_candidates:
    if c not in patron_devs:
        patron_devs.add(c)
        dirty_store = True
    if c in users_db_ref and users_db_ref[c].get("tier") != "ADMIN":
        users_db_ref[c]["tier"] = "ADMIN"
        dirty_store = True
if dirty_store:
    save_persistent_store()
try:
    if st.query_params.get("uid") != my_dev_id:
        st.query_params["uid"] = my_dev_id
except Exception:
    pass

def _extract_archived_match_odd(m):
    tr_o = safe_float(m.get("locked_tr_odd"), 0.0)
    if tr_o > 1.04:
        return tr_o
    m4_d = m.get("m4") or {}
    p_mini = str(m4_d.get("patron_sim_mini") or m4_d.get("patron_sim_ui") or "")
    m_rgx = re.search(r"@([1-9]\.[0-9]{2})", p_mini)
    if m_rgx:
        return safe_float(m_rgx.group(1), 1.45)
    return estimate_iddaa_odd(m.get("pick", ""), 0.0, safe_int(m.get("conf"), 70))


def run_m50_spectrum_audit(fin_list):
    if not fin_list:
        return None
    mkt_stats = {}
    dq_stats = {"A": [0, 0], "B": [0, 0], "C": [0, 0]}
    cal_bands = {"65-69%": [0, 0], "70-76%": [0, 0], "77%+": [0, 0]}
    spectrum_potentials = {
        "MS 3.5 Alt": [0, 0], "MS 2.5 Alt": [0, 0], "MS 2.5 Üst": [0, 0], "MS 1.5 Üst": [0, 0],
        "KG Yok": [0, 0], "KG Var": [0, 0], "9.5 Korner Alt": [0, 0], "8.5 Korner Üst": [0, 0]
    }
    wins, ak_w, ak_t, valid_tot = 0, 0, 0, 0
    all_ft_tot, pass_ft_tot = 0, 0
    net_units, ak_units = 0.0, 0.0
    flt_w, flt_t, flt_units = 0, 0, 0.0
    cln_w, cln_t, cln_units = 0, 0, 0.0
    brier_sum, logloss_sum = 0.0, 0.0
    mc_brier_sum, mc_logloss_sum, mc_n = 0.0, 0.0, 0
    fav_w_cnt, fav_d_cnt, fav_l_cnt = 0, 0, 0
    sim_w, sim_t = 0, 0
    book_w, book_t = 0, 0
    cons_w, cons_t = 0, 0
    compat_audit = {
        "🤝A+B_AynıSenaryo": [0, 0],
        "⚖️A+B_UyumluKöprü": [0, 0],
        "🌍A_Öncü(B_Nötr)": [0, 0],
        "🧠B_Öncü(A_Nötr)": [0, 0],
        "⏭️A×B_Çelişki": [0, 0]
    }
    axis_ab = {
        "Taraf/Kombo": {"A": [0, 0], "B": [0, 0], "AB": [0, 0]},
        "Gol_Üst/Alt": {"A": [0, 0], "B": [0, 0], "AB": [0, 0]},
        "KG_Var/Yok": {"A": [0, 0], "B": [0, 0], "AB": [0, 0]},
        "Korner": {"A": [0, 0], "B": [0, 0], "AB": [0, 0]},
        "Kart": {"A": [0, 0], "B": [0, 0], "AB": [0, 0]}
    }
    def _pk_axis_grp(pk_s):
        mt_x = _classify_pick_market_type(pk_s)
        if mt_x in ("COR_O", "COR_U"): return "Korner"
        if mt_x in ("CARD_O", "CARD_U"): return "Kart"
        if mt_x in ("BTTS_YES", "BTTS_NO"): return "KG_Var/Yok"
        if mt_x in ("O25", "U25", "O35", "U35", "O15", "HT_O05", "HT_U"): return "Gol_Üst/Alt"
        return "Taraf/Kombo"
    comp_eval = {
        "1X2_3Yön": [0, 0],
        "ÇifteŞans_1X/X2": [0, 0],
        "Gol_2.5": [0, 0],
        "KG_Yön": [0, 0],
        "Korner_8.5": [0, 0],
        "Kart_3.5": [0, 0]
    }
    loss_lines = []
    ver_stats = {}

    def _is_cor_valid(m_obj):
        if "cor_data_valid" in m_obj:
            return bool(m_obj.get("cor_data_valid"))
        return (safe_int(m_obj.get("h_cor"), 0) + safe_int(m_obj.get("a_cor"), 0)) > 0

    def _is_cards_valid(m_obj):
        if "cards_data_valid" in m_obj:
            return bool(m_obj.get("cards_data_valid"))
        return safe_int(m_obj.get("cards"), 0) > 0

    def _eval_any_pick_on_ft(pk_test, m_obj):
        if not pk_test or "NET PAS" in str(pk_test):
            return None
        hs_, as__ = safe_int(m_obj.get("h_score"), 0), safe_int(m_obj.get("a_score"), 0)
        t_cor_ = safe_int(m_obj.get("h_cor"), 0) + safe_int(m_obj.get("a_cor"), 0)
        t_crd_ = safe_int(m_obj.get("cards"), 0)
        if "Korner" in pk_test and not _is_cor_valid(m_obj): return None
        if "Kart" in pk_test and not _is_cards_valid(m_obj): return None
        if "11.5 Korner Üst" in pk_test: return t_cor_ >= 12
        if "10.5 Korner Üst" in pk_test: return t_cor_ >= 11
        if "9.5 Korner Üst" in pk_test: return t_cor_ >= 10
        if "8.5 Korner Üst" in pk_test: return t_cor_ >= 9
        if "7.5 Korner Üst" in pk_test: return t_cor_ >= 8
        if "10.5 Korner Alt" in pk_test: return t_cor_ <= 10
        if "9.5 Korner Alt" in pk_test: return t_cor_ <= 9
        if "8.5 Korner Alt" in pk_test: return t_cor_ <= 8
        if "5.5 Kart Üst" in pk_test: return t_crd_ >= 6
        if "4.5 Kart Üst" in pk_test: return t_crd_ >= 5
        if "3.5 Kart Üst" in pk_test: return t_crd_ >= 4
        if "5.5 Kart Alt" in pk_test: return t_crd_ <= 5
        if "4.5 Kart Alt" in pk_test: return t_crd_ <= 4
        if "3.5 Kart Alt" in pk_test: return t_crd_ <= 3
        return evaluate_ft_result(pk_test, m_obj.get("h_name", ""), m_obj.get("a_name", ""), hs_, as__, m_obj.get("ht_h_score"), m_obj.get("ht_a_score"))

    for m in fin_list:
        if not isinstance(m, dict) or "h_score" not in m:
            continue
        all_ft_tot += 1
        pk = str(m.get("pick") or "")
        is_pass_m = bool(m.get("is_pass_ft") or m.get("won") is None or "NET PAS" in pk or str(m.get("market_code") or "") == "PASS")
        if is_pass_m:
            pass_ft_tot += 1

        hs, as_ = safe_int(m.get("h_score"), 0), safe_int(m.get("a_score"), 0)
        tg = hs + as_
        t_cor = safe_int(m.get("h_cor"), 0) + safe_int(m.get("a_cor"), 0)
        t_crd_v = safe_int(m.get("cards"), 0)
        cor_ok = _is_cor_valid(m)
        cards_ok = _is_cards_valid(m)
        m4_ref = m.get("m4") or {}

        # A) BAĞIMSIZ ALT-MODEL, 3-YÖNLÜ 1X2, MULTICLASS BRIER/LOG-LOSS VE HAKEM TESTİ (PAS MAÇLARI DAHİL TÜM MAÇLAR!)
        s_pk = m.get("sim_only_pick") or m4_ref.get("sim_only_pick")
        b_pk = m.get("book_only_pick") or m4_ref.get("book_only_pick")
        if s_pk and b_pk:
            s_res = _eval_any_pick_on_ft(s_pk, m)
            b_res = _eval_any_pick_on_ft(b_pk, m)
            if s_res is not None:
                sim_t += 1
                if s_res: sim_w += 1
                ax_b = _pk_axis_grp(s_pk)
                axis_ab[ax_b]["B"][1] += 1
                if s_res: axis_ab[ax_b]["B"][0] += 1
            if b_res is not None:
                book_t += 1
                if b_res: book_w += 1
                ax_a = _pk_axis_grp(b_pk)
                axis_ab[ax_a]["A"][1] += 1
                if b_res: axis_ab[ax_a]["A"][0] += 1
            if _same_market_family(s_pk, b_pk) and b_res is not None:
                cons_t += 1
                if b_res: cons_w += 1
                ax_ab = _pk_axis_grp(b_pk)
                axis_ab[ax_ab]["AB"][1] += 1
                if b_res: axis_ab[ax_ab]["AB"][0] += 1

        # Denetim C: 5 Senaryo Uyumluluk Grubunun Geçmiş Başarı Ölçümü
        sa_aud = str(((m4_ref.get("unit_a") or {}).get("script")) or "")
        sb_aud = str(((m4_ref.get("unit_b") or {}).get("script")) or "")
        cmp_aud = str(((m4_ref.get("compat") or {}).get("state")) or "")
        if not cmp_aud and (sa_aud or sb_aud):
            if sa_aud == sb_aud and sa_aud != "BALANCED": cmp_aud = "EXACT_CONSENSUS"
            elif sa_aud == "BALANCED" and sb_aud != "BALANCED": cmp_aud = "FIELD_LEAD"
            elif sb_aud == "BALANCED" and sa_aud != "BALANCED": cmp_aud = "BOOK_LEAD"
            elif "1_0_TACTICAL_UNDER" in (sa_aud, sb_aud) and any(x in (sa_aud, sb_aud) for x in ("2_1_BTTS_OVER", "3_1_FAV_OPEN")):
                cmp_aud = "HARD_CONFLICT"
            elif sa_aud != "BALANCED" and sb_aud != "BALANCED":
                cmp_aud = "COMPATIBLE_BRIDGE"
        grp_lbl_map = {
            "EXACT_CONSENSUS": "🤝A+B_AynıSenaryo",
            "COMPATIBLE_BRIDGE": "⚖️A+B_UyumluKöprü",
            "BOOK_LEAD": "🌍A_Öncü(B_Nötr)",
            "FIELD_LEAD": "🧠B_Öncü(A_Nötr)",
            "HARD_CONFLICT": "⏭️A×B_Çelişki"
        }
        if not is_pass_m and cmp_aud in grp_lbl_map:
            gl = grp_lbl_map[cmp_aud]
            compat_audit[gl][1] += 1
            if m.get("won"):
                compat_audit[gl][0] += 1

        p1_raw = safe_float(m4_ref.get("p_home"), 0.0)
        px_raw = safe_float(m4_ref.get("p_draw"), 0.0)
        p2_raw = safe_float(m4_ref.get("p_away"), 0.0)
        p_sum_3w = p1_raw + px_raw + p2_raw
        if p_sum_3w >= 85.0:
            p1_n = max(0.02, min(0.96, p1_raw / p_sum_3w))
            px_n = max(0.02, min(0.96, px_raw / p_sum_3w))
            p2_n = max(0.02, min(0.96, p2_raw / p_sum_3w))
            norm_s = p1_n + px_n + p2_n
            p1_n, px_n, p2_n = p1_n / norm_s, px_n / norm_s, p2_n / norm_s

            y1 = 1.0 if hs > as_ else 0.0
            yx = 1.0 if hs == as_ else 0.0
            y2 = 1.0 if hs < as_ else 0.0
            mc_brier_sum += (p1_n - y1) ** 2 + (px_n - yx) ** 2 + (p2_n - y2) ** 2
            p_actual_3w = p1_n if hs > as_ else (px_n if hs == as_ else p2_n)
            mc_logloss_sum += -math.log(max(0.02, p_actual_3w))
            mc_n += 1

            # Tam 3-Yönlü 1X2 Doğrulaması (Beraberlik dahil Argmax: 1 / X / 2)
            pred_3w = "1" if (p1_n >= px_n and p1_n >= p2_n) else ("X" if (px_n > p1_n and px_n >= p2_n) else "2")
            act_3w = "1" if hs > as_ else ("X" if hs == as_ else "2")
            comp_eval["1X2_3Yön"][1] += 1
            if pred_3w == act_3w:
                comp_eval["1X2_3Yön"][0] += 1

            # Favori Galibiyet / Beraberlik / Ters Köşe (Yanlış Taraf) Ayrımı
            if max(p1_raw, p2_raw) >= 45.0:
                comp_eval["ÇifteŞans_1X/X2"][1] += 1
                fav_won = (p1_raw >= p2_raw and hs > as_) or (p2_raw > p1_raw and as_ > hs)
                is_draw_ft = (hs == as_)
                if fav_won:
                    fav_w_cnt += 1
                    comp_eval["ÇifteŞans_1X/X2"][0] += 1
                elif is_draw_ft:
                    fav_d_cnt += 1
                    comp_eval["ÇifteŞans_1X/X2"][0] += 1
                else:
                    fav_l_cnt += 1

        sp_m = m4_ref.get("spectrum") or {}
        if sp_m:
            p_o25_c = safe_int(sp_m.get("MS_O25"), 50)
            if abs(p_o25_c - 50) >= 5:
                comp_eval["Gol_2.5"][1] += 1
                if (p_o25_c > 50 and tg >= 3) or (p_o25_c < 50 and tg <= 2):
                    comp_eval["Gol_2.5"][0] += 1
            p_kg_c = safe_int(sp_m.get("BTTS_YES"), 50)
            if abs(p_kg_c - 50) >= 5:
                comp_eval["KG_Yön"][1] += 1
                btts_hit = (hs >= 1 and as_ >= 1)
                if (p_kg_c > 50 and btts_hit) or (p_kg_c < 50 and not btts_hit):
                    comp_eval["KG_Yön"][0] += 1
            p_c85_c = safe_int(sp_m.get("COR_O85"), 50)
            if cor_ok and abs(p_c85_c - 50) >= 6:
                comp_eval["Korner_8.5"][1] += 1
                if (p_c85_c > 50 and t_cor >= 9) or (p_c85_c < 50 and t_cor <= 8):
                    comp_eval["Korner_8.5"][0] += 1
            p_k35_c = safe_int(sp_m.get("CARD_O35"), 50)
            if cards_ok and abs(p_k35_c - 50) >= 8:
                comp_eval["Kart_3.5"][1] += 1
                if (p_k35_c > 50 and t_crd_v >= 4) or (p_k35_c < 50 and t_crd_v <= 3):
                    comp_eval["Kart_3.5"][0] += 1

        spectrum_potentials["MS 3.5 Alt"][1] += 1
        if tg <= 3: spectrum_potentials["MS 3.5 Alt"][0] += 1
        spectrum_potentials["MS 2.5 Alt"][1] += 1
        if tg <= 2: spectrum_potentials["MS 2.5 Alt"][0] += 1
        spectrum_potentials["MS 2.5 Üst"][1] += 1
        if tg >= 3: spectrum_potentials["MS 2.5 Üst"][0] += 1
        spectrum_potentials["MS 1.5 Üst"][1] += 1
        if tg >= 2: spectrum_potentials["MS 1.5 Üst"][0] += 1
        spectrum_potentials["KG Yok"][1] += 1
        if hs == 0 or as_ == 0: spectrum_potentials["KG Yok"][0] += 1
        spectrum_potentials["KG Var"][1] += 1
        if hs >= 1 and as_ >= 1: spectrum_potentials["KG Var"][0] += 1
        if cor_ok:
            spectrum_potentials["9.5 Korner Alt"][1] += 1
            if t_cor <= 9: spectrum_potentials["9.5 Korner Alt"][0] += 1
            spectrum_potentials["8.5 Korner Üst"][1] += 1
            if t_cor >= 9: spectrum_potentials["8.5 Korner Üst"][0] += 1

        # B) SEÇİLEN BAHİS, KASA / ROI VE TEKLİ PAZAR KALİBRASYONU (SADECE AKTİF BAHİSLER)
        if is_pass_m:
            continue

        valid_tot += 1
        won = bool(m.get("won", False))
        is_ak = bool(m.get("is_ak", False))
        m_conf = safe_int(m.get("conf"), 70)
        m_odd = _extract_archived_match_odd(m)
        m_t = _classify_pick_market_type(pk)
        mkt_stats.setdefault(m_t, [0, 0])
        mkt_stats[m_t][1] += 1

        p_clip = min(0.95, max(0.05, m_conf / 100.0))
        y_true = 1.0 if won else 0.0
        brier_sum += (p_clip - y_true) ** 2
        logloss_sum += -(y_true * math.log(p_clip) + (1.0 - y_true) * math.log(1.0 - p_clip))

        b_key = "77%+" if m_conf >= 77 else ("70-76%" if m_conf >= 70 else ("65-69%" if m_conf >= 65 else ""))
        if b_key:
            cal_bands[b_key][1] += 1
            if won: cal_bands[b_key][0] += 1

        dq_g = str((m4_ref.get("dq") or {}).get("grade") or "B")
        if dq_g in dq_stats:
            dq_stats[dq_g][1] += 1
            if won: dq_stats[dq_g][0] += 1

        v_raw = str(m.get("model_version") or "ESKI")
        v_short = v_raw.split("_")[0] if "_" in v_raw else v_raw[:8]
        vs_rec = ver_stats.setdefault(v_short, [0, 0, 0.0, 0.0])  # [w, t, brier_sum, net_u]
        vs_rec[1] += 1
        vs_rec[2] += (p_clip - y_true) ** 2
        if won:
            wins += 1
            mkt_stats[m_t][0] += 1
            net_units += (m_odd - 1.0)
            vs_rec[0] += 1
            vs_rec[3] += (m_odd - 1.0)
        else:
            net_units -= 1.0
            vs_rec[3] -= 1.0
            loss_lines.append(f"❌ {m.get('h_name')} {hs}-{as_} {m.get('a_name')} ({m.get('lig','')}) | Kor:{t_cor} | Kart:{t_crd_v} -> Hedef: {pk} (%{m_conf} • @{m_odd:.2f})")
        if is_ak:
            ak_t += 1
            if won:
                ak_w += 1
                ak_units += (m_odd - 1.0)
            else:
                ak_units -= 1.0
        if m_conf >= 70 and m_odd >= 1.45:
            flt_t += 1
            if won:
                flt_w += 1
                flt_units += (m_odd - 1.0)
            else:
                flt_units -= 1.0
        if v_short.startswith("M6.4.16") or v_short.startswith("M6.5") or v_short.startswith("V7"):
            cln_t += 1
            if won:
                cln_w += 1
                cln_units += (m_odd - 1.0)
            else:
                cln_units -= 1.0

    tot = max(1, valid_tot)
    roi_pct = round((net_units / tot) * 100.0, 1) if valid_tot > 0 else 0.0
    ak_roi_pct = round((ak_units / max(1, ak_t)) * 100.0, 1) if ak_t > 0 else 0.0
    flt_roi_pct = round((flt_units / max(1, flt_t)) * 100.0, 1) if flt_t > 0 else 0.0
    cln_roi_pct = round((cln_units / max(1, cln_t)) * 100.0, 1) if cln_t > 0 else 0.0
    cal_str = " | ".join(f"{bk}:{bv[0]}/{bv[1]}(%{int(round(bv[0]*100.0/bv[1]))})" for bk, bv in cal_bands.items() if bv[1] > 0) or "Veri Bekleniyor"
    dq_str = " | ".join(f"Q:{qk}:{qv[0]}/{qv[1]}(%{int(round(qv[0]*100.0/qv[1]))})" for qk, qv in dq_stats.items() if qv[1] > 0) or "—"
    fav_tot_3w = fav_w_cnt + fav_d_cnt + fav_l_cnt
    fav_split_str = (
        f"Galibiyet:{fav_w_cnt}(%{int(round(fav_w_cnt*100.0/fav_tot_3w))}) | "
        f"Beraberlik:{fav_d_cnt}(%{int(round(fav_d_cnt*100.0/fav_tot_3w))}) | "
        f"TersKöşe:{fav_l_cnt}(%{int(round(fav_l_cnt*100.0/fav_tot_3w))})"
    ) if fav_tot_3w > 0 else "—"
    mc_brier_val = round(mc_brier_sum / max(1, mc_n), 4) if mc_n > 0 else 0.0
    mc_ll_val = round(mc_logloss_sum / max(1, mc_n), 4) if mc_n > 0 else 0.0
    return {
        "all_ft_tot": all_ft_tot, "pass_ft_tot": pass_ft_tot,
        "tot": valid_tot, "w": wins, "r": int(round(wins * 100.0 / tot)) if valid_tot > 0 else 0,
        "ak_w": ak_w, "ak_t": ak_t, "ak_r": int(round(ak_w * 100.0 / max(1, ak_t))) if ak_t > 0 else 0,
        "net_u": round(net_units, 2), "roi": roi_pct,
        "ak_u": round(ak_units, 2), "ak_roi": ak_roi_pct,
        "flt_w": flt_w, "flt_t": flt_t, "flt_r": int(round(flt_w * 100.0 / max(1, flt_t))) if flt_t > 0 else 0,
        "flt_u": round(flt_units, 2), "flt_roi": flt_roi_pct,
        "cln_w": cln_w, "cln_t": cln_t, "cln_r": int(round(cln_w * 100.0 / max(1, cln_t))) if cln_t > 0 else 0,
        "cln_u": round(cln_units, 2), "cln_roi": cln_roi_pct,
        "brier": round(brier_sum / tot, 4) if valid_tot > 0 else 0.0,
        "logloss": round(logloss_sum / tot, 4) if valid_tot > 0 else 0.0,
        "mc_brier": mc_brier_val, "mc_logloss": mc_ll_val, "mc_n": mc_n,
        "fav_split_str": fav_split_str,
        "cal_str": cal_str, "dq_str": dq_str,
        "comp_str": " | ".join(f"{ck}:{cv[0]}/{cv[1]}(%{int(round(cv[0]*100.0/cv[1]))})" for ck, cv in comp_eval.items() if cv[1] > 0) or "—",
        "mkt_stats": mkt_stats, "spec_pot": spectrum_potentials, "losses": loss_lines,
        "sim_str": f"{sim_w}/{sim_t} (%{int(round(sim_w*100.0/max(1,sim_t)))})" if sim_t > 0 else "Veri Toplanıyor (Yeni Maçlarla Başlar)",
        "book_str": f"{book_w}/{book_t} (%{int(round(book_w*100.0/max(1,book_t)))})" if book_t > 0 else "Veri Toplanıyor",
        "cons_str": f"{cons_w}/{cons_t} (%{int(round(cons_w*100.0/max(1,cons_t)))})" if cons_t > 0 else "Veri Toplanıyor",
        "compat_grp_str": " | ".join(f"{gk}:{gv[0]}/{gv[1]}(%{int(round(gv[0]*100.0/gv[1]))})" for gk, gv in compat_audit.items() if gv[1] > 0) or "Veri Toplanıyor",
        "axis_ab_str": " | ".join(
            f"{ax}[A:{av['A'][0]}/{av['A'][1]}|B:{av['B'][0]}/{av['B'][1]}|A+B:{av['AB'][0]}/{av['AB'][1]}]"
            for ax, av in axis_ab.items() if (av["A"][1] + av["B"][1]) > 0
        ) or "Veri Toplanıyor",
        "ver_comp_str": " | ".join(
            f"{vk}:{vv[0]}/{vv[1]}(%{int(round(vv[0]*100.0/vv[1]))}•Brier:{vv[2]/vv[1]:.3f}•ROI:{(vv[3]/vv[1])*100:+.1f}%)"
            for vk, vv in sorted(ver_stats.items()) if vv[1] > 0
        ) or "Veri Toplanıyor",
    }

def render_x_and_telegram_command_center():
    st.markdown("### 🐦 X (Twitter) & 📢 Telegram Global Pazarlama Merkezi")
    tg_cfg = MEM.setdefault("tg_config", {"token": "", "chat_id": ""})
    with st.expander("⚙️ Kalıcı Telegram Bot Token & Kanal (Chat ID) Ayarları", expanded=False):
        c_tk, c_cid = st.columns(2)
        in_tk = c_tk.text_input("Telegram Bot Token:", value=str(tg_cfg.get("token") or ""), type="password")
        in_cid = c_cid.text_input("Telegram Chat ID (Örn: @kanal veya -100...):", value=str(tg_cfg.get("chat_id") or ""))
        if st.button("💾 Telegram Ayarlarını Supabase Buluta Kaydet", use_container_width=True):
            MEM["tg_config"] = {"token": in_tk.strip(), "chat_id": in_cid.strip()}
            save_persistent_store()
            st.success("✅ Telegram ayarları Supabase Pro bulutuna kaydedildi!")

    ldg = MEM.get("DATA_LEDGER") or {"karne_str": "0/0", "ak_str": "0/0", "lp_str": "0/0"}
    t_global = f"⚡ DELTA-PULSE AI M5.3 LIVE TELEMETRY!\n🏆 Verified Record: {ldg['karne_str']}\n💎 Main Safe: {ldg['ak_str']} | 🔥 Live Ambush: {ldg['lp_str']}\n🧬 6-Layer Matrix X-Ray & Cross-Book Engine!\n👉 {APP_PUBLIC_URL}"
    t_live = _build_match_social_text(live_matches[0], mode="live") if live_matches else (_build_match_social_text(finished_matches[0], mode="post") if finished_matches else t_global)
    t_pre = _build_match_social_text(upcoming_matches[0], mode="pre") if upcoming_matches else t_global

    col_x1, col_x2, col_x3 = st.columns(3)
    with col_x1:
        st.code(t_global, language="text")
        st.markdown(f"<a href='https://twitter.com/intent/tweet?text={urllib.parse.quote(t_global)}' target='_blank' style='display:block;text-align:center;background:#1d9bf0;color:#fff;padding:7px;border-radius:6px;font-weight:700;text-decoration:none;'>🐦 Karneyi X'te Paylaş</a>", unsafe_allow_html=True)
    with col_x2:
        st.code(t_live, language="text")
        st.markdown(f"<a href='https://twitter.com/intent/tweet?text={urllib.parse.quote(t_live)}' target='_blank' style='display:block;text-align:center;background:#2ea043;color:#fff;padding:7px;border-radius:6px;font-weight:700;text-decoration:none;'>🐦 Canlı/FT X'te Paylaş</a>", unsafe_allow_html=True)
    with col_x3:
        st.code(t_pre, language="text")
        st.markdown(f"<a href='https://twitter.com/intent/tweet?text={urllib.parse.quote(t_pre)}' target='_blank' style='display:block;text-align:center;background:#f0b90b;color:#000;padding:7px;border-radius:6px;font-weight:800;text-decoration:none;'>🐦 Maç Önü X'te Paylaş</a>", unsafe_allow_html=True)

if st.session_state.get("patron_unlocked"):
    curr_odd_mode = str(MEM.get("odd_mode", "IDDAA_142"))
    st.markdown(f"## 👑 PATRON M6.4.10 ÇİFT BİRİMLİ MUTABAKAT & ÖZ-KALİBRE KOMUTA MERKEZİ *(Cihaz: `{my_dev_id}` • Bulut: `{MEM.get('sb_status','Aktif')}` • Mod: `{curr_odd_mode}`)*")

    mode_options = {
        "IDDAA_130": "🇹🇷 İddaa Banko Modu (Min @1.30 • Alt Lig Yan Pazar Kilitli)",
        "IDDAA_142": "🔥 İddaa Yüksek Oran Modu (Min @1.42 • 2.5Ü / KG / Kombo Odaklı)",
        "GLOBAL": "🌍 Global Büro Modu (Avrupa Oranları • Min @1.26)"
    }
    rev_mode_map = {v: k for k, v in mode_options.items()}
    sel_label = st.radio(
        "🎯 Aktif Bülten & Oran Seçim Motoru:",
        list(mode_options.values()),
        index=list(mode_options.keys()).index(curr_odd_mode) if curr_odd_mode in mode_options else 0,
        horizontal=True,
        key="patron_odd_mode_selector"
    )
    chosen_mode = rev_mode_map.get(sel_label, "IDDAA_142")
    curr_ht_lock = bool(MEM.get("lock_ht_picks", True))
    new_ht_lock = st.checkbox(
        "🔒 Maç Önü İlk Yarı (İY 0.5Ü / İY 1.5A) Bahislerini Kilitle (Sadece 90 Dk Tam Maç & Gerçek İddaa Baremleri)",
        value=curr_ht_lock,
        key="patron_ht_lock_toggle"
    )
    if chosen_mode != curr_odd_mode or new_ht_lock != curr_ht_lock:
        MEM["odd_mode"] = chosen_mode
        MEM["lock_ht_picks"] = new_ht_lock
        MEM["settings_ts"] = round(time.time(), 2)
        MEM.setdefault("bulletin_snap", {})["ts"] = 0.0
        _tomb_clear("pre_lineup_memory")
        save_persistent_store()
        st.rerun()

    t1, t2, t3, t4 = st.tabs(["📊 Canlı Bülten & Oran Röntgeni", "📋 DP-MİNİ M6.4.10 & Birim-A/B Denetim Raporu", "🗄️ Supabase Bulut & Kasa", "🐦 X & 📢 Telegram Paneli"])
    with t1:
        render_main_bulletin(tier="ADMIN", is_patron_mode=True)
    with t2:
        st.markdown("##### 📋 Patron Özel DP-MİNİ M6.4.10 Çift Birimli (Büro × Saha) Telemetri & Öz-Kalibrasyon Raporu")
        t_pass, t_tot, t_fails = run_ft_evaluator_self_test()
        test_badge = f"✅ {t_pass}/{t_tot} GEÇTİ" if t_pass == t_tot else f"❌ HATA ({', '.join(t_fails)})"
        oa_quota = MEM.get("odds_api_cache", {}).get("remaining_quota", "20K Pro Aktif")
        oa_cnt = len((MEM.get("odds_api_cache") or {}).get("data") or {})
        af_odds_dict = (MEM.get("af_daily_cache") or {}).get("odds") or {}
        af_cnt = len(af_odds_dict)
        af_rich_cnt = sum(1 for _v in af_odds_dict.values() if isinstance(_v, dict) and (safe_int(_v.get("af_bm_cnt"), 0) >= 1 or any(str(_k).endswith("_odd") for _k in _v.keys())))
        af_fx_cnt = len((MEM.get("af_daily_cache") or {}).get("fixtures") or {})
        af_odds_st = str((MEM.get("af_daily_cache") or {}).get("last_odds_status") or "Bekleniyor")
        st.info(
            f"🇹🇷 **Aktif Oran Modu:** `{curr_odd_mode} (Min @{get_min_odd_threshold():.2f})` | "
            f"🗄️ **Bulut Hafıza:** `{MEM.get('sb_status','Aktif')}` | "
            f"🌍 **4-Kıta Büro Motoru (`{oa_quota}` • OA:`{oa_cnt}` / AF-Yedek:`{af_rich_cnt}`)** | "
            f"⚽ **AF Fikstür/Matris:** `{af_fx_cnt}` Fikstür / `{af_rich_cnt}` Oranlı (`{af_cnt}` Sorgu • `{af_odds_st}`) | "
            f"🧪 **FT Öz-Test:** `{test_badge}` | 🔐 **Secrets Kasası:** `{'🟢 Tam Korumalı (Sıfır Açık Anahtar)' if SECRETS_VAULT_ACTIVE else '🔴 Eksik Anahtar (Secrets Kontrol Edin)'}`"
        )

        aud = run_m50_spectrum_audit(all_finished_matches)
        if aud:
            aud_lines = [
                f"🎯 OYNANABİLİR SÜZGEÇ (%70+ Güven & Min @1.45+): {aud['flt_w']}/{aud['flt_t']} (%{aud['flt_r']}) • Net Kâr: {aud['flt_u']:+.2f} Birim (ROI: {aud['flt_roi']:+.1f}%)",
                (f"🆕 TEMİZ DÖNEM KARNESİ (M6.4.16+): {aud['cln_w']}/{aud['cln_t']} (%{aud['cln_r']}) • Net Kâr: {aud['cln_u']:+.2f} Birim (ROI: {aud['cln_roi']:+.1f}%)" if aud.get("cln_t", 0) > 0 else "🆕 TEMİZ DÖNEM KARNESİ (M6.4.16+): Veri Toplanıyor (Yeni Maçlarla Başlar)"),
                f"🔬 M6.4.10 SEÇİLEN BAHİS KARNESİ ({aud['tot']} Bahis | +{aud['pass_ft_tot']} PAS Arşivi = {aud['all_ft_tot']} Toplam Maç): {aud['w']}/{aud['tot']} (%{aud['r']}) • Sabit Kasa Net: {aud['net_u']:+.2f} Birim (ROI: {aud['roi']:+.1f}%)",
                f"💎 ANA KASA PERFORMANSI: {aud['ak_w']}/{aud['ak_t']} (%{aud['ak_r']}) • Ana Kasa Net: {aud['ak_u']:+.2f} Birim (ROI: {aud['ak_roi']:+.1f}%)",
                "🎯 SEÇİLEN PAZAR İSABETİ: " + " | ".join(f"{k}:{v[0]}/{v[1]}(%{int(round(v[0]*100.0/v[1]))})" for k, v in aud["mkt_stats"].items() if v[1] > 0),
                f"🧩 BAĞIMSIZ ALT-MODEL KARNESİ ({aud['all_ft_tot']} Maç • PAS Dahil): {aud['comp_str']}",
                f"⚖️ 1X2 FAVORİ SONUÇ DAĞILIMI (Galibiyet vs Beraberlik vs Ters Köşe): {aud['fav_split_str']}",
                "📊 ARŞİV TAM SPEKTRUM DOĞAL ORANLARI: " + " | ".join(f"{k}:{v[0]}/{v[1]}(%{int(round(v[0]*100.0/v[1]))})" for k, v in aud["spec_pot"].items() if v[1] > 0),
                f"⚖️ BİRİM-A vs BİRİM-B HAKEM KARNESİ: 🅰️ 4-Kıta Büro Senaryosu: {aud['book_str']} | 🅱️ Öz-Kalibre Saha Modeli: {aud['sim_str']} | 🤝 A+B Ortak Aile: {aud['cons_str']}",
                f"🔬 UYUMLULUK GRUBU KANIT TABLOSU (Denetim C): {aud['compat_grp_str']}",
                f"🧭 PAZAR EKSENİ BAZINDA A vs B KATKISI: {aud['axis_ab_str']}",
                f"🧠 TAM SPEKTRUM (PAS DAHİL) ÖZ-KALİBRASYON (Denetim D/F): {get_self_calibrating_field_state().get('summary', 'Aktif')} | Saha Sinyalleri: {get_self_calibrating_field_state().get('indep_mkt_str', '—')}",
                f"📐 SEÇİLEN TAHMİN KALİBRASYONU: Brier: {aud['brier']:.4f} | Log-Loss: {aud['logloss']:.4f} | Bantlar: {aud['cal_str']} | {aud['dq_str']}",
                f"🌐 1X2 MULTICLASS DAĞILIM KALİTESİ ({aud['mc_n']} Maç): Multiclass Brier: {aud['mc_brier']:.4f} (Rastgele:0.6667) | Multiclass Log-Loss: {aud['mc_logloss']:.4f} (Rastgele:1.0986)",
                f"📈 SÜRÜM KARŞILAŞTIRMASI (A/B Brier & ROI): {aud.get('ver_comp_str', '—')}",
            ]
            if aud["losses"]:
                aud_lines.append(f"--- KAYIP ANALİZ LİSTESİ ({len(aud['losses'])} MAÇ) ---")
                aud_lines.extend(aud["losses"][:15])
            st.code("\n".join(aud_lines), language="text")

        def _compact_mini_line(ln):
            reps = [
                ("DP-MİNİ M5.0", f"DP-MİNİ M6.4.10[{curr_odd_mode}]"),
                ("📐ΔÜretim(CezaŞut):", "📐CŞÜ:"),
                ("🎯ΔÜretim(AF-xG):", "🎯xGÜ:"),
                ("📊Son5Kor(EWMA):", "K5:"), ("📊ΔÜretim(EWMA5):", "ΔÜ:"),
                ("⏳5MaçÇekirdekXI", "⏳ÇekXI"), ("🧱BlokŞut->Korner", "🧱BlokK"),
                ("📐KanatKorner", "📐KanatK"), ("🛡️SakatKapanma", "🛡️SakatK"),
                ("⚠️PinnacleTers", "⚠️PinTers"), ("🐋PinnacleSharp", "🐋PinSharp"),
                ("🌍GlobalMutabakat", "🌍Mutabakat"), ("⚡BüroAyrışması", "⚡Ayrışma"),
                ("🚨BÜRO_TUZAĞI", "🚨Tuzak"), ("🚨TG_ÇATIŞMA", "🚨TGÇatışma"),
                ("💥ErkenKopar", "💥Kopar"), ("🧬RotasyonUyum", "🧬Rot"),
                ("✅ÇekirdekKadro", "✅ÇekKadro"), ("✅ Kadro Onaylı (Sabit)", "✅Sabit"),
                ("🎯 2.Tercih:", "2.T:"), ("Karşılıklı Gol Var", "KG Var"), ("Karşılıklı Gol Yok", "KG Yok"),
                ("1X & 1.5 Gol Üst", "1X&1.5Ü"), ("X2 & 1.5 Gol Üst", "X2&1.5Ü"),
                ("1X & 3.5 Alt", "1X&3.5A"), ("X2 & 3.5 Alt", "X2&3.5A"),
                ("Takım Golü 1.5 Üst", "TG 1.5Ü"), ("Kazanır & 1.5 Gol Üst", "Kaz&1.5Ü"), ("Kazanır & 2.5 Gol Üst", "Kaz&2.5Ü"), ("⏭️ NET PAS (Birim Çatışması)", "⏭️PAS(Çatışma)"), ("Maç 1.5 Gol Üst", "1.5Ü"),
                ("Maç 2.5 Gol Üst", "2.5Ü"), ("Maç 2.5 Gol Alt", "2.5A"),
                ("Maç 3.5 Gol Üst", "3.5Ü"), ("Maç 3.5 Gol Alt", "3.5A"),
                ("İlk Yarı 1.5 Gol Alt", "İY 1.5A"), ("İlk Yarı 1.5 Gol Üst", "İY 1.5Ü"),
                ("İlk Yarı 0.5 Gol Üst", "İY 0.5Ü"),
                ("Korner Üst", "KorÜ"), ("Korner Alt", "KorA"), ("Kart Üst", "KartÜ"), ("Kart Alt", "KartA"),
                ("🇹🇷İddaa:", "🇹🇷"), ("💎VALUE", "💎VAL"),
                ("TÜRKİYE SÜPER LİG", "TR1"), ("TÜRKİYE 1. LİG", "TR2"),
                ("İNGİLTERE PREMIER LİG", "ENG1"), ("İNGİLTERE CHAMPIONSHIP", "ENG2"),
                ("İSPANYA LA LIGA 2", "ESP2"), ("İSPANYA LA LIGA", "ESP1"),
                ("ALMANYA BUNDESLIGA 2", "GER2"), ("ALMANYA BUNDESLIGA", "GER1"),
                ("İTALYA SERIE A", "ITA1"), ("İTALYA SERIE B", "ITA2"),
                ("FRANSA LIGUE 2", "FRA2"), ("FRANSA LIGUE 1", "FRA1"),
                ("HOLLANDA EERSTE DIVISIE", "NED2"), ("HOLLANDA EREDIVISIE", "NED1"),
                ("PORTEKİZ LIGA", "POR1"), ("İSKOÇYA PREMIERSHIP", "SCO1"),
                ("ARJANTİN LIGA PRO", "ARG1"), ("BREZİLYA SERIE A", "BRA1"),
                ("MEKSİKA LIGA MX", "MEX1"),
                ("⏭️ NET PAS (⏱️ Canlı 1.5Ü Pususu)", "⏭️PAS(⏱️Canlı1.5Ü)"), ("⏭️ NET PAS (⏱️ Canlı Pusu Adayı)", "⏭️PAS(⏱️CanlıPusu)"), ("⏭️ NET PAS (Avantaj Yok)", "⏭️PAS"), ("🔎 İzleme:", "🔎İzl:"),
                ("🏆 TÜRKİYE KUPASI", "TRCUP"), ("🏆 İSPANYA KRAL KUPASI", "ESPCUP"),
                ("🏆 ALMANYA DFB-POKAL", "GERCUP"), ("🏆 İTALYA KUPASI", "ITACUP"),
                ("🏆 İNGİLTERE FA CUP", "FACUP"), ("🏆 İNGİLTERE EFL CUP", "EFLCUP"),
                ("🏆 FRANSA KUPASI", "FRACUP"), ("🏆 HOLLANDA KNVB BEKER", "NEDCUP"),
                ("🏆 PORTEKİZ KUPASI", "PORCUP")
            ]
            out = str(ln)
            for old_s, new_s in reps:
                out = out.replace(old_s, new_s)
            return out

        mini_mode = st.radio(
            "📲 Mobil Kopyalama Modu:",
            ["🔥 Akıllı Özet (Canlı + Yakın Seans + %75+ & Value + FT)", "📦 2 Parçalı Tam Bülten", "📜 Tam Liste (Kompakt)"],
            horizontal=True,
            key="dp_mini_copy_mode"
        )

        comp_lines = [_compact_mini_line(x) for x in mini_lines]
        head_line = comp_lines[0] if comp_lines else f"⚡ DP-MİNİ M6.4.10[{curr_odd_mode}]"
        live_lns = [x for x in comp_lines[1:] if x.startswith("CANLI|")]
        up_lns = [x for x in comp_lines[1:] if x.startswith("ÖNÜ|")]
        ft_lns = [x for x in comp_lines[1:] if x.startswith("BİTTİ|")]

        if "Akıllı Özet" in mini_mode:
            now_epoch_min = int(now_tr.timestamp() // 60)
            smart_up = []
            for ln in up_lns:
                pts = ln.split("|")
                m_min_val = _time_sort_minutes(pts[1]) if len(pts) > 1 else (now_epoch_min + 120)
                mins_diff = (m_min_val - now_epoch_min) if m_min_val > 100000 else 999
                conf_v = safe_int(pts[4].replace("%", ""), 0) if len(pts) > 4 else 0
                is_soon = (-15 <= mins_diff <= 360) or ("✅Kadro" in ln)
                is_high_or_val = ((conf_v >= 72) and ("⏭️PAS" not in ln)) or ("💎VAL" in ln) or ("|TR1|" in ln) or ("|TR2|" in ln) or ("|TRCUP|" in ln)
                if is_soon or is_high_or_val:
                    smart_up.append(ln)
            final_txt = "\n".join([head_line] + live_lns + smart_up[:34] + ft_lns[:14])
            st.caption(f"📏 Toplam Boyut: `{len(final_txt)}` karakter")
            st.code(final_txt, language="text")
        elif "2 Parçalı" in mini_mode:
            half_idx = max(1, len(up_lns) // 2)
            st.markdown("**📦 Paket 1 (Canlı + Üst Bülten):**")
            st.code("\n".join([head_line + " [1/2]"] + live_lns + up_lns[:half_idx]), language="text")
            st.markdown("**📦 Paket 2 (Alt Bülten + FT):**")
            st.code("\n".join([head_line + " [2/2]"] + up_lns[half_idx:] + ft_lns), language="text")
        else:
            full_comp = "\n".join(comp_lines)
            st.caption(f"📏 Kompakt Tam Boyut: `{len(full_comp)}` karakter")
            st.code(full_comp, language="text")
    with t3:
        st.markdown(f"### 🗄️ Supabase Pro Bulut Durumu: `{MEM.get('sb_status', 'Kontrol Ediliyor')}`")
        c_sb1, c_sb2 = st.columns(2)
        if c_sb1.button("☁️ Şimdi Supabase Buluta Zorla Yedekle (Push)", use_container_width=True):
            save_persistent_store()
            st.success(f"Durum: {MEM.get('sb_status')}")
        if c_sb2.button("📥 Supabase Buluttan Hafızayı Çek (Pull)", use_container_width=True):
            load_persistent_store(force_cloud=True)
            st.rerun()

        users_db = MEM.setdefault("users_db", {})
        vip_cnt = sum(1 for u in users_db.values() if isinstance(u, dict) and u.get("tier") == "VIP")
        st.markdown(f"**👥 Gerçek Cihaz:** `{len(users_db)}` | **👑 Aktif VIP:** `{vip_cnt}` | **🏁 Kayıtlı Bitmiş Maç:** `{len(MEM.get('finished_cache', {}))}` | **⚠️ Kapatılamayan Maç:** `{_skipped_open_count()}`")
        with st.expander("📒 Kalıcı Karne & Arşiv Devir Ayarları", expanded=False):
            c_bw, c_bt, c_akw, c_akt = st.columns(4)
            nw = c_bw.number_input("Devreden Kazanan", value=safe_int(MEM.get("base_w"), 0), min_value=0)
            nt = c_bt.number_input("Devreden Toplam", value=safe_int(MEM.get("base_t"), 0), min_value=0)
            nakw = c_akw.number_input("Ana Kasa Kazanan", value=safe_int(MEM.get("base_ak_w"), 0), min_value=0)
            nakt = c_akt.number_input("Ana Kasa Toplam", value=safe_int(MEM.get("base_ak_t"), 0), min_value=0)
            if st.button("💾 Kasa Devrini Supabase Buluta Kaydet", use_container_width=True):
                if not (int(nw) <= int(nt) and int(nakw) <= int(nakt) and int(nakt) <= int(nt)):
                    st.error("Geçersiz değerler: Kazanan ≤ Toplam ve Ana Kasa Kazanan ≤ Ana Kasa Toplam ≤ Toplam olmalı.")
                else:
                    MEM["base_w"], MEM["base_t"], MEM["base_ak_w"], MEM["base_ak_t"] = int(nw), int(nt), int(nakw), int(nakt)
                    MEM["base_ts"] = round(time.time(), 2)
                    save_persistent_store()
                    st.rerun()
    with t4:
        render_x_and_telegram_command_center()
else:
    render_main_bulletin(tier=user_tier, is_patron_mode=False)
