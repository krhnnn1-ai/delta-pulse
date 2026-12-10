"""
Delta Pulse — Harici Puan Durumu, Motivasyon & Kart Tansiyonu Modülü (stakes_module.py v2.1)
- Hem M6.4.10 (app.py) hem de V7.5 (app_v7.py / pipeline.py) ile %100 uyumlu bağımsız modüldür.
- Lig bazlı gerçek ŞL / Avrupa / Düşme kontenjanlarını ve kalan maksimum puan (kalan_maç × 3)
  matematiksel garantileme / elenme kilidini uygular.
"""
import re
import time
import threading
import requests
from concurrent.futures import ThreadPoolExecutor

_CACHE_LOCK = threading.RLock()
_STANDINGS_CACHE = {}  # slug -> {"ts": float, "teams": [...], "by_id": {...}, "by_key": {...}}
_CACHE_TTL = 21600.0   # 6 saat

_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})

UEFA_LEAGUE_PHASE_SLUGS = {"uefa.champions", "uefa.europa", "uefa.europa.conf"}
KNOCKOUT_CUP_SLUGS = {
    "tur.cup", "esp.copa_del_rey", "ger.dfb_pokal", "ita.coppa_italia",
    "eng.fa", "eng.league_cup", "fra.coupe_de_france", "ned.cup",
    "por.taca.portugal", "conmebol.libertadores"
}
SECOND_TIER_SLUGS = {"tur.2", "esp.2", "ger.2", "eng.2", "ita.2", "fra.2", "ned.2"}

# Lig bazlı gerçek kontenjanlar: cl (ŞL / Direkt Terfi), eur (Avrupa / Playoff), rel (Düşme sayısı)
LEAGUE_QUOTAS = {
    "eng.1": {"cl": 4, "eur": 6, "rel": 3},
    "esp.1": {"cl": 4, "eur": 6, "rel": 3},
    "ita.1": {"cl": 4, "eur": 6, "rel": 3},
    "ger.1": {"cl": 4, "eur": 6, "rel": 3},
    "fra.1": {"cl": 3, "eur": 6, "rel": 3},
    "tur.1": {"cl": 2, "eur": 4, "rel": 3},
    "ned.1": {"cl": 2, "eur": 5, "rel": 3},
    "por.1": {"cl": 2, "eur": 4, "rel": 3},
    "sco.1": {"cl": 2, "eur": 4, "rel": 2},
    "bra.1": {"cl": 4, "eur": 6, "rel": 4},
    "arg.1": {"cl": 3, "eur": 6, "rel": 2},
    "mex.1": {"cl": 4, "eur": 8, "rel": 0},
}


def _safe_int(val, default=0):
    try:
        return int(float(str(val).strip()))
    except Exception:
        return default


def _norm_key(name):
    s = str(name or "").lower()
    tr_map = str.maketrans(
        "çğıöşüáéíóúñàèìòùâêîôûäëïöüãõßćčšžđøå",
        "cgiosuaeiounaeiouaeiouaeiouaosccszdoa",
    )
    s = s.translate(tr_map)
    s = re.sub(r"[-./]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    aliases = [
        ("manchester united", "manutd"), ("man utd", "manutd"), ("man united", "manutd"),
        ("manchester city", "mancity"), ("man city", "mancity"),
        ("paris saint germain", "psg"), ("paris sg", "psg"),
        ("inter milan", "inter"), ("internazionale", "inter"),
        ("borussia dortmund", "dortmund"), ("bayern munich", "bayern"), ("bayern munchen", "bayern"),
        ("tottenham hotspur", "tottenham"), ("spurs", "tottenham"),
        ("wolverhampton wanderers", "wolves"), ("wolverhampton", "wolves"),
        ("west bromwich albion", "westbrom"), ("west brom", "westbrom"),
        ("nottingham forest", "nottmforest"), ("nottm forest", "nottmforest"),
        ("sheffield united", "sheffutd"), ("sheffield wednesday", "sheffwed"),
        ("slavia praha", "slaviaprague"), ("slavia prague", "slaviaprague"),
        ("sparta praha", "spartaprague"), ("sparta prague", "spartaprague"),
        ("istanbul bb", "basaksehir"), ("ibfk", "basaksehir"),
        ("sporting cp", "sportinglisbon"), ("sporting lisbon", "sportinglisbon"),
    ]
    for old_a, new_a in aliases:
        if s == old_a or f" {old_a} " in f" {s} ":
            s = re.sub(r"\b" + re.escape(old_a) + r"\b", new_a, s)
    for w in (
        "fc", "fk", "sk", "cf", "sc", "ac", "as", "cd", "ud", "rcd", "real",
        "club", "deportivo", "sporting", "atletico", "united", "city", "town",
        "rovers", "wanderers", "albion", "calcio", "stade", "kv", "cp",
        "1907", "1910", "1899", "04", "05"
    ):
        s = re.sub(r"\b" + w + r"\b", "", s)
    return re.sub(r"[^a-z0-9]", "", s).strip()


def _parse_espn_standings_json(data):
    """ESPN standings JSON'undan (grup/lig ayrımı yapmadan) tüm takımların sıra/puan/maç sayısını çıkarır."""
    teams = []
    if not isinstance(data, dict):
        return teams

    def _collect_entries(node):
        if not isinstance(node, dict):
            return
        st_block = node.get("standings")
        if isinstance(st_block, dict) and isinstance(st_block.get("entries"), list):
            for idx, ent in enumerate(st_block["entries"], 1):
                tm = ent.get("team") or {}
                tid = str(tm.get("id") or "")
                tname = str(tm.get("shortDisplayName") or tm.get("displayName") or tm.get("name") or "")
                full_name = str(tm.get("displayName") or tm.get("name") or tname)
                stats = {str(s.get("name") or "").lower(): s.get("value") for s in (ent.get("stats") or []) if isinstance(s, dict)}
                rank = _safe_int(stats.get("rank"), idx)
                pts = _safe_int(stats.get("points"), 0)
                gp = _safe_int(stats.get("gamesplayed"), 0)
                gd = _safe_int(stats.get("pointdifferential"), 0)
                if tname:
                    teams.append({
                        "id": tid,
                        "name": tname,
                        "full_name": full_name,
                        "key": _norm_key(tname),
                        "full_key": _norm_key(full_name),
                        "rank": rank if rank > 0 else idx,
                        "pts": pts,
                        "gp": gp,
                        "gd": gd,
                    })
        for ch in (node.get("children") or []):
            _collect_entries(ch)

    _collect_entries(data)
    dedup = {}
    for t in teams:
        k = t["id"] or t["key"]
        if k and k not in dedup:
            dedup[k] = t
    out = sorted(dedup.values(), key=lambda x: (x["rank"], -x["pts"], -x["gd"]))
    for i, t in enumerate(out, 1):
        if t["rank"] <= 0 or t["rank"] > len(out):
            t["rank"] = i
    return out


def fetch_league_standings(slug):
    """Tek bir ligin puan durumunu 6 saatlik önbellekle çeker. Hata durumunda boş tablo döner."""
    s = str(slug or "").lower().strip()
    if not s or s in KNOCKOUT_CUP_SLUGS:
        return {"teams": [], "by_id": {}, "by_key": {}}

    now_ts = time.time()
    with _CACHE_LOCK:
        cached = _STANDINGS_CACHE.get(s)
        if isinstance(cached, dict) and (now_ts - cached.get("ts", 0.0)) < _CACHE_TTL:
            return cached

    teams = []
    try:
        url = f"https://site.api.espn.com/apis/v2/sports/soccer/{s}/standings"
        r = _SESSION.get(url, timeout=2.6)
        if r.status_code == 200:
            teams = _parse_espn_standings_json(r.json())
    except Exception:
        teams = []

    by_id = {t["id"]: t for t in teams if t.get("id")}
    by_key = {}
    for t in teams:
        if t.get("key"):
            by_key[t["key"]] = t
        if t.get("full_key") and t["full_key"] not in by_key:
            by_key[t["full_key"]] = t

    entry = {"ts": now_ts, "teams": teams, "by_id": by_id, "by_key": by_key}
    with _CACHE_LOCK:
        _STANDINGS_CACHE[s] = entry
    return entry


def prefetch_standings(slugs, max_workers=8):
    """Aktif liglerin puan durumlarını paralel olarak tek seferde önbelleğe ısıtır."""
    unique = []
    seen = set()
    now_ts = time.time()
    for sl in (slugs or []):
        s = str(sl or "").lower().strip()
        if not s or s in seen or s in KNOCKOUT_CUP_SLUGS:
            continue
        seen.add(s)
        with _CACHE_LOCK:
            c = _STANDINGS_CACHE.get(s)
            if isinstance(c, dict) and (now_ts - c.get("ts", 0.0)) < _CACHE_TTL:
                continue
        unique.append(s)
    if not unique:
        return
    try:
        with ThreadPoolExecutor(max_workers=min(max_workers, len(unique))) as ex:
            list(ex.map(fetch_league_standings, unique))
    except Exception:
        pass


def _find_team_in_table(table, team_name, team_id=""):
    tid = str(team_id or "").strip()
    if tid and tid in table.get("by_id", {}):
        return table["by_id"][tid]
    k = _norm_key(team_name)
    if not k:
        return None
    by_key = table.get("by_key") or {}
    if k in by_key:
        return by_key[k]
    if len(k) >= 4:
        for tk, tv in by_key.items():
            if len(tk) >= 4 and (k in tk or tk in k):
                return tv
    return None


def _get_total_rounds(slug, n_teams):
    if slug == "uefa.europa.conf":
        return 6
    if slug in UEFA_LEAGUE_PHASE_SLUGS:
        return 8
    if slug == "mex.1":
        return 17
    if slug == "sco.1":
        return 38
    return max(18, (n_teams - 1) * 2)


def _classify_team_zone(slug, team, teams):
    """
    Takımın puan tablosundaki konumuna ve kalan maksimum puana (kalan_maç × 3) göre
    (zone_code, zone_label, urgency_score 0..50) döndürür.
    """
    n = len(teams)
    if n < 6:
        return "UNKNOWN", "⚖️ Standart", 20

    rank = team["rank"]
    pts = team["pts"]
    gp = max(0, team.get("gp", 0))
    tot_rounds = _get_total_rounds(slug, n)
    rem_games = max(0, tot_rounds - gp)
    max_rem_pts = rem_games * 3
    pts_by_rank = {t["rank"]: t["pts"] for t in teams}

    if rem_games == 0:
        return "SEASON_END", f"🧊 Sezon Tamam ({rank}.)", 10

    # A) UEFA Lig Aşaması (36 takım — İlk 8 direkt Son 16, İlk 24 eleme hattı)
    if slug in UEFA_LEAGUE_PHASE_SLUGS:
        p_8 = pts_by_rank.get(8, pts)
        p_9 = pts_by_rank.get(9, pts)
        p_24 = pts_by_rank.get(24, pts)
        p_25 = pts_by_rank.get(25, p_24)

        # Matematiksel garantileme / elenme kontrolleri
        if rank <= 8 and (pts - p_9) > max_rem_pts:
            return "TOP8_CLINCHED", f"🧊 İlk 8 Garantiledi ({rank}.)", 10
        if rank > 24 and (p_24 - pts) > max_rem_pts:
            return "ELIMINATED", f"🧊 Matematiksel Elendi ({rank}.)", 8

        if rank <= 8:
            if (pts - p_9) <= min(3, max_rem_pts):
                return "TOP8", f"🏆 İlk 8 Savunması ({rank}.)", 44
            return "TOP8_SAFE", f"🏆 İlk 8 Avantajlı ({rank}.)", 24
        if rank <= 16 and (p_8 - pts) <= min(4, max_rem_pts):
            return "TOP8_CHASE", f"🏆 İlk 8 Yarışı ({rank}.)", 45
        if rank <= 24:
            if (pts - p_25) <= min(3, max_rem_pts):
                return "KO_CUTOFF", f"🚨 İlk 24 Sınırı ({rank}.)", 48
            if (pts - p_25) > max_rem_pts and (p_8 - pts) > max_rem_pts:
                return "PLAYOFF_LOCKED", f"⚖️ Eleme Garantiledi ({rank}.)", 16
            return "PLAYOFF", f"⚔️ Eleme Potası ({rank}.)", 36
        if (p_24 - pts) <= min(4, max_rem_pts):
            return "KO_CHASE", f"🚨 Tur/Eleme Mücadelesi ({rank}.)", 46
        if (p_24 - pts) <= max_rem_pts:
            return "LAST_CHANCE", f"⚠️ Son Şans ({rank}.)", 30
        return "ELIMINATED", f"🧊 Matematiksel Elendi ({rank}.)", 8

    # B) Yerel Ligler (Lig bazlı gerçek kontenjan + kalan maksimum puan kilidi)
    is_tier2 = slug in SECOND_TIER_SLUGS
    if is_tier2:
        q = {"cl": 2, "eur": 6, "rel": 3 if n >= 16 else 2}
    else:
        q = LEAGUE_QUOTAS.get(slug, {"cl": 4 if n >= 18 else 2, "eur": 6 if n >= 18 else 4, "rel": 3 if n >= 18 else 2})

    top_cut = min(q["cl"], n - 1)
    eur_cut = min(q["eur"], n - 1)
    rel_cnt = q["rel"]
    rel_start = (n - rel_cnt + 1) if rel_cnt > 0 else (n + 1)

    p_1 = pts_by_rank.get(1, pts)
    p_2 = pts_by_rank.get(2, pts)
    p_top = pts_by_rank.get(top_cut, pts)
    p_eur = pts_by_rank.get(eur_cut, pts)
    p_rel_safe = pts_by_rank.get(rel_start - 1, pts) if rel_cnt > 0 else -999
    p_rel = pts_by_rank.get(rel_start, pts) if rel_cnt > 0 else -999

    # 1. Matematiksel Şampiyonluk / Matematiksel Küme Düşme
    if rank == 1 and (pts - p_2) > max_rem_pts:
        return "TITLE_CLINCHED", "🧊 Şampiyonluğu Garantiledi (1.)", 10
    if rel_cnt > 0 and rank >= rel_start and (p_rel_safe - pts) > max_rem_pts:
        return "RELEGATED", f"🧊 Düşmesi Kesinleşti ({rank}.)", 10

    # 2. Şampiyonluk / Liderlik Yarışı
    if rank == 1 or (p_1 - pts) <= min(5, max_rem_pts):
        lbl = f"👑 Şampiyonluk ({rank}.)" if not is_tier2 else f"👑 Terfi/Liderlik ({rank}.)"
        return "TITLE", lbl, 46 if (p_1 - pts) <= 3 else 40

    # 3. Düşme / Ateş Hattı
    if rel_cnt > 0:
        if rank >= rel_start:
            return "RELEGATION", f"🚨 Düşme Hattı ({rank}.)", 48
        if (pts - p_rel) <= min(4, max_rem_pts):
            return "RELEGATION", f"🚨 Düşme Sınırı ({rank}.)", 43

    # 4. ŞL / Direkt Terfi Potası (örn. 5. sıranın 4. sırayı kovalaması)
    if rank <= top_cut or (p_top - pts) <= min(4, max_rem_pts):
        lbl = f"🏆 ŞL Potası ({rank}.)" if not is_tier2 else f"🏆 Direkt Terfi ({rank}.)"
        return "EUROPE_TOP", lbl, 42

    # 5. Avrupa / Playoff Potası
    if rank <= eur_cut or (p_eur - pts) <= min(4, max_rem_pts):
        lbl = f"🏆 Avrupa Potası ({rank}.)" if not is_tier2 else f"⚔️ Playoff Potası ({rank}.)"
        return "EUROPE", lbl, 38

    # 6. Hedefsiz / Orta Sıra (Matematiksel olarak üstten ve alttan kopmuşsa)
    cant_reach_eur = (p_eur - pts) > max_rem_pts or (p_eur - pts) >= 7
    safe_from_rel = (rel_cnt == 0) or ((pts - p_rel) > max_rem_pts) or ((pts - p_rel_safe) >= 7)
    if cant_reach_eur and safe_from_rel:
        return "MID_SAFE", f"🧊 Hedefsiz Orta ({rank}.)", 12
    return "MID_ACTIVE", f"⚖️ Orta Hat ({rank}.)", 24


def _build_badge_html(tension, card_pressure, card_emoji, h_zone, a_zone, stage_lbl, is_six_ptr):
    if tension >= 74:
        bg, border, txt_col = "rgba(248,81,73,0.13)", "#f85149", "#ff7b72"
    elif tension >= 52:
        bg, border, txt_col = "rgba(210,153,34,0.13)", "#d29922", "#e3b341"
    else:
        bg, border, txt_col = "rgba(63,185,80,0.10)", "#30363d", "#8b949e"
    six_tag = " • <b style='color:#ffd33d;'>⚡6 Puanlık Maç!</b>" if is_six_ptr else ""
    return (
        f"<div style='margin-top:4px;padding:4px 8px;background:{bg};border-left:3px solid {border};"
        f"border-radius:5px;font-size:11px;color:#e6edf3;'>"
        f"🔥 <b>Motivasyon & Kart Tansiyonu:</b> <span style='color:{txt_col};font-weight:800;'>{tension}/100</span> "
        f"• {card_emoji} <b>Kart Baskısı: {card_pressure}</b> "
        f"• <span>{h_zone} vs {a_zone}</span> "
        f"<span style='color:#8b949e;'>({stage_lbl})</span>{six_tag}</div>"
    )


def analyze_match_stakes(slug, h_name, a_name, h_tid="", a_tid="", table_override=None):
    """
    Ana giriş noktası: İki takımın lig/kupa durumundan Tansiyon (0-100) ve Kart Baskısı üretir.
    Asla exception fırlatmaz; veri yoksa available=False döner.
    """
    empty = {
        "available": False, "tension": 0, "card_pressure": "—", "card_emoji": "⚖️",
        "home_rank": None, "away_rank": None, "home_pts": None, "away_pts": None,
        "home_zone": "", "away_zone": "", "is_six_pointer": False,
        "season_stage": "", "badge_html": "", "mini_tag": "", "summary": ""
    }
    try:
        s = str(slug or "").lower().strip()
        if not s:
            return empty

        if s in KNOCKOUT_CUP_SLUGS:
            tension = 72
            h_z, a_z, stage = "⚔️ Eleme Kupası", "⚔️ Eleme Kupası", "Eleme Turu"
            return {
                "available": True, "tension": tension, "card_pressure": "YÜKSEK", "card_emoji": "🟨",
                "home_rank": None, "away_rank": None, "home_pts": None, "away_pts": None,
                "home_zone": h_z, "away_zone": a_z, "is_six_pointer": False,
                "season_stage": stage,
                "badge_html": _build_badge_html(tension, "YÜKSEK", "🟨", h_z, a_z, stage, False),
                "mini_tag": f"🔥Tans:{tension}(🟨Kart:YÜKSEK|⚔️Eleme)",
                "summary": f"Eleme Kupası • Tansiyon {tension}/100 • Kart Baskısı: YÜKSEK"
            }

        table = table_override if isinstance(table_override, dict) else fetch_league_standings(s)
        teams = table.get("teams") or []
        if len(teams) < 6:
            return empty

        h_tm = _find_team_in_table(table, h_name, h_tid)
        a_tm = _find_team_in_table(table, a_name, a_tid)
        if not h_tm or not a_tm:
            return empty

        hz_code, hz_lbl, h_urg = _classify_team_zone(s, h_tm, teams)
        az_code, az_lbl, a_urg = _classify_team_zone(s, a_tm, teams)

        tot_rounds = _get_total_rounds(s, len(teams))
        avg_gp = (h_tm.get("gp", 0) + a_tm.get("gp", 0)) / 2.0
        rem_avg = max(0, int(round(tot_rounds - avg_gp)))
        progress = min(1.0, avg_gp / max(1.0, float(tot_rounds)))

        if progress >= 0.72:
            stage_mult, stage_lbl = 1.18, f"Son {rem_avg} Maç Virajı"
        elif progress >= 0.50:
            stage_mult, stage_lbl = 1.07, f"Kritik Dönem • Kalan {rem_avg}"
        else:
            stage_mult, stage_lbl = 0.96, "Lig Aşaması"

        crit_groups = {
            "TITLE": "TOP", "EUROPE_TOP": "TOP", "EUROPE": "TOP", "TOP8": "TOP", "TOP8_CHASE": "TOP",
            "RELEGATION": "BOT", "KO_CUTOFF": "BOT", "KO_CHASE": "BOT", "PLAYOFF": "BOT"
        }
        pts_diff = abs(h_tm["pts"] - a_tm["pts"])
        is_six_ptr = bool(
            hz_code in crit_groups and az_code in crit_groups
            and crit_groups[hz_code] == crit_groups[az_code]
            and pts_diff <= 4
        )
        six_bonus = 10.0 if is_six_ptr else 0.0
        uefa_bonus = 6.0 if (s in UEFA_LEAGUE_PHASE_SLUGS and hz_code != "ELIMINATED" and az_code != "ELIMINATED") else 0.0

        raw_tension = (h_urg + a_urg) * stage_mult + six_bonus + uefa_bonus
        tension = int(round(max(10.0, min(98.0, raw_tension))))

        if tension >= 74:
            card_p, card_e = "YÜKSEK", "🟥"
        elif tension >= 52:
            card_p, card_e = "ORTA", "🟨"
        else:
            card_p, card_e = "DÜŞÜK", "🟩"

        hz_short = hz_lbl.split("(")[0].strip()
        az_short = az_lbl.split("(")[0].strip()
        six_mini = "|⚡6P" if is_six_ptr else ""
        mini_tag = f"🔥Tans:{tension}({card_e}Kart:{card_p}|{hz_short} v {az_short}{six_mini})"

        return {
            "available": True,
            "tension": tension,
            "card_pressure": card_p,
            "card_emoji": card_e,
            "home_rank": h_tm["rank"],
            "away_rank": a_tm["rank"],
            "home_pts": h_tm["pts"],
            "away_pts": a_tm["pts"],
            "home_zone": hz_lbl,
            "away_zone": az_lbl,
            "is_six_pointer": is_six_ptr,
            "season_stage": stage_lbl,
            "badge_html": _build_badge_html(tension, card_p, card_e, hz_lbl, az_lbl, stage_lbl, is_six_ptr),
            "mini_tag": mini_tag,
            "summary": f"Tansiyon {tension}/100 • Kart Baskısı: {card_p} • {hz_lbl} vs {az_lbl}"
        }
    except Exception:
        return empty
