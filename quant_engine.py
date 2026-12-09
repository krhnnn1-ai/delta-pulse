"""
Delta Pulse V7 Quant Engine — Saf Matematik, Olasılık, CLV & 1/4 Kelly Motoru (quant_engine.py)
- Sıfır I/O, sıfır Streamlit, sıfır veritabanı bağımlılığı (100% saf fonksiyonlar)
- 4-Kıta No-Vig temizleme, Dixon-Coles 13x13 ortak skor matrisi, Birim-A × Birim-B senaryo uyumluluğu
- Gerçek Kapanış Oranı CLV = ((closing_eu_odd / pick_eu_odd) - 1) * 100
- 1/4 Kelly kasa yönetimi önerisi ve FT hakem sonuçlandırıcısı
"""
import math
import re

MODEL_VERSION = "V7.0_QUANT_ENGINE"

LEAGUE_GOAL_AVG = {
    "uefa.champions": 2.96, "uefa.europa": 2.84, "uefa.europa.conf": 2.78,
    "ned.2": 3.10, "ger.1": 3.05, "ned.1": 3.00, "ger.2": 2.92,
    "eng.league_cup": 2.82, "eng.1": 2.78, "sco.1": 2.75,
    "tur.1": 2.58, "mex.1": 2.58, "ita.1": 2.55, "fra.1": 2.55,
    "tur.2": 2.52, "por.1": 2.50, "esp.1": 2.46, "eng.2": 2.45,
    "bra.1": 2.38, "fra.2": 2.32, "ita.2": 2.30, "esp.2": 2.18, "arg.1": 2.12,
}

LEAGUE_DC_RHO = {
    "arg.1": -0.15, "esp.2": -0.14, "ita.2": -0.14, "fra.2": -0.13,
    "bra.1": -0.12, "esp.1": -0.11, "por.1": -0.10, "tur.2": -0.10,
    "fra.1": -0.09, "ita.1": -0.09, "tur.1": -0.09, "eng.2": -0.09,
    "eng.1": -0.08, "sco.1": -0.08, "ger.2": -0.07, "ger.1": -0.06,
    "ned.1": -0.06, "ned.2": -0.05, "uefa.champions": -0.07,
}


def safe_int(val, default=0) -> int:
    try:
        return int(float(str(val).strip()))
    except Exception:
        return default


def safe_float(val, default=0.0) -> float:
    try:
        return float(str(val).strip())
    except Exception:
        return default


def norm_team_key(name: str) -> str:
    s = str(name or "").lower()
    tr_map = str.maketrans(
        "çğıöşüáéíóúñàèìòùâêîôûäëïöüãõßćčšžđøå",
        "cgiosuaeiounaeiouaeiouaeiouaosccszdoa",
    )
    s = s.translate(tr_map)
    s = re.sub(r"[-./]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    alias_pairs = [
        ("istanbul bb", "basaksehir"), ("ibfk", "basaksehir"),
        ("paris saint germain", "psg"), ("paris sg", "psg"),
        ("manchester united", "manutd"), ("man united", "manutd"), ("man utd", "manutd"),
        ("manchester city", "mancity"), ("man city", "mancity"),
        ("queens park rangers", "qpr"),
        ("west bromwich albion", "westbrom"), ("west bromwich", "westbrom"), ("west brom", "westbrom"),
        ("wolverhampton wanderers", "wolves"), ("wolverhampton", "wolves"),
        ("middlesbrough", "boro"),
        ("sheffield united", "sheffutd"), ("sheff united", "sheffutd"), ("sheffield utd", "sheffutd"),
        ("nottingham forest", "nottmforest"), ("nottm forest", "nottmforest"),
        ("slavia praha", "slaviaprague"), ("slavia prague", "slaviaprague"),
        ("bayern munich", "bayern"), ("bayern munchen", "bayern"),
        ("borussia dortmund", "dortmund"), ("rb leipzig", "leipzig"),
        ("sporting cp", "sportinglisbon"), ("sporting lisbon", "sportinglisbon"),
        ("inter milan", "inter"), ("internazionale", "inter"),
        ("vvv venlo", "venlo"), ("rkc waalwijk", "waalwijk"),
        ("top oss", "oss"), ("stade de reims", "reims"),
        ("rayo vallecano", "rayo"), ("athletic bilbao", "athletic"), ("athletic club", "athletic"),
        ("crystal palace", "cpalace"), ("c palace", "cpalace"),
        ("red star belgrade", "redstar"), ("crvena zvezda", "redstar"),
        ("sparta prague", "sparta"), ("sparta praha", "sparta"),
        ("red bull salzburg", "rbsalzburg"), ("fc salzburg", "rbsalzburg"),
        ("fc copenhagen", "kobenhavn"), ("copenhagen", "kobenhavn"),
        ("bayer leverkusen", "leverkusen"), ("eintracht frankfurt", "frankfurt"),
        ("borussia monchengladbach", "gladbach"), ("vfb stuttgart", "stuttgart"),
        ("vfl wolfsburg", "wolfsburg"), ("tsg hoffenheim", "hoffenheim"),
        ("olympique marseille", "marseille"), ("olympique lyon", "lyon"), ("olympique lyonnais", "lyon"),
        ("stade rennais", "rennes"), ("fortuna sittard", "fortuna"),
        ("dundee united", "dundeeutd"), ("dundee utd", "dundeeutd"),
        ("brighton and hove albion", "brighton"), ("brighton hove albion", "brighton"),
        ("tottenham hotspur", "tottenham"), ("west ham united", "westham"),
        ("newcastle united", "newcastle"), ("leeds united", "leeds"),
        ("union saint gilloise", "unionsg"), ("royale union sg", "unionsg"),
        ("hapoel beer sheva", "hapoelbeer"), ("lincoln red imps", "redimps"),
        ("sporting braga", "braga"), ("academico viseu", "academico"),
    ]
    for old_a, new_a in alias_pairs:
        if s == old_a or f" {old_a} " in f" {s} ":
            s = re.sub(r"\b" + re.escape(old_a) + r"\b", new_a, s)
    for w in ("fc", "fk", "sk", "cf", "sc", "ac", "as", "cd", "ud", "rcd", "real", "club", "deportivo", "atletico", "united", "city", "town", "rovers", "wanderers", "albion", "calcio", "stade", "1907", "1910", "1899", "04", "05"):
        s = re.sub(r"\b" + w + r"\b", "", s)
    return re.sub(r"[^a-z0-9]", "", s).strip()


def harm_odd_avg(odds_list: list) -> float:
    valid = [x for x in odds_list if x and x > 1.02]
    return round(len(valid) / sum(1.0 / x for x in valid), 3) if valid else 0.0


def poisson_pmf(k: int, lam: float) -> float:
    if lam <= 0:
        return 1.0 if k == 0 else 0.0
    return math.exp(k * math.log(lam) - lam - math.lgamma(k + 1))


def dixon_coles_tau(gh: int, ga: int, lam_h: float, lam_a: float, rho: float = -0.09) -> float:
    if gh == 0 and ga == 0:
        return max(0.60, 1.0 - lam_h * lam_a * rho)
    if gh == 0 and ga == 1:
        return max(0.60, 1.0 + lam_h * rho)
    if gh == 1 and ga == 0:
        return max(0.60, 1.0 + lam_a * rho)
    if gh == 1 and ga == 1:
        return max(0.60, 1.0 - rho)
    return 1.0


def compute_clv_pct(pick_eu_odd: float, closing_eu_odd: float):
    """Gerçek Kapanış Oranı CLV: ((closing_odd / pick_odd) - 1) * 100. Pozitif ise piyasayı yendin!"""
    if not pick_eu_odd or not closing_eu_odd or pick_eu_odd <= 1.01 or closing_eu_odd <= 1.01:
        return None
    # Not: Bahis alındıktan sonra oran düşerse (örn: 1.65 -> 1.50), senin aldığın oran kapanıştan iyidir -> pozitif CLV!
    return round(((pick_eu_odd / closing_eu_odd) - 1.0) * 100.0, 2)


def compute_quarter_kelly_pct(prob_pct: float, dec_odd: float, cap_pct: float = 5.0) -> float:
    """1/4 Kelly kasa yüzdesi önerisi (maksimum %5 kasa tavanı)."""
    if not dec_odd or dec_odd <= 1.05 or not prob_pct:
        return 0.0
    p = min(0.95, max(0.05, prob_pct / 100.0))
    q = 1.0 - p
    b = dec_odd - 1.0
    full_kelly = (p * b - q) / b
    if full_kelly <= 0.0:
        return 0.0
    return round(min(cap_pct, (full_kelly * 0.25) * 100.0), 2)


def estimate_iddaa_odd(eu_odd: float, is_prop: bool = False) -> float:
    if not eu_odd or eu_odd <= 1.03:
        return 0.0
    payout = 0.855 if is_prop else 0.875
    p_true = min(0.95, max(0.06, (1.0 / eu_odd) / 1.052))
    return round(max(1.05, payout / p_true), 2)


def true_form_momentum(form_str: str) -> int:
    s = [c for c in str(form_str or "").upper() if c in ("W", "D", "L", "G", "B", "M")][:5]
    if not s:
        return 50
    weights = [1.8, 1.5, 1.25, 1.05, 0.9][: len(s)]
    pts = {"W": 100, "G": 100, "D": 45, "B": 45, "L": 8, "M": 8}
    return min(92, max(14, int(round(sum(pts[c] * weights[i] for i, c in enumerate(s)) / sum(weights)))))


def evaluate_match_v7(match_ctx: dict, odds_snap: dict, odd_mode: str = "IDDAA_130") -> dict:
    """
    V7.5 Saf Quant Değerlendirme (M6.4.10 Bağımsız Birim-B x 4-Kıta Birim-A Onay Motoru):
    - Birim-B (Saha Fiziği): Büro oranlarından %100 BAĞIMSIZ Dixon-Coles 13x13 matrisi üretir.
    - Birim-A (4-Kıta Büro): Sharp piyasa senaryosu + kıta makası tuzak kalkanı.
    - Karar: Doğal taban farkı (Edge-over-Base) + A×B mutabakatı + gerçek büro oranı (CLV uyumlu).
    """
    slug = str(match_ctx.get("league_slug") or "eng.1")
    h_name = str(match_ctx.get("home_team") or "Home")
    a_name = str(match_ctx.get("away_team") or "Away")
    h_mom = safe_int(match_ctx.get("h_mom"), 50)
    a_mom = safe_int(match_ctx.get("a_mom"), 50)
    is_off = bool(match_ctx.get("lineup_official", False))

    oa = odds_snap or {}
    bm_cnt = safe_int(oa.get("bm_count"), 0)
    reg_spread = safe_float(oa.get("reg_spread"), 0.0)
    nv_h = safe_float(oa.get("nv_home"), 0.0)
    nv_a = safe_float(oa.get("nv_away"), 0.0)
    nv_o25 = safe_float(oa.get("nv_o25"), 0.0)
    nv_btts = safe_float(oa.get("nv_btts"), 0.0)

    # 1) BİRİM-B: %100 BAĞIMSIZ SAHA FİZİĞİ (Büro oranı / nv_o25 KESİNLİKLE girmez)
    lig_avg = LEAGUE_GOAL_AVG.get(slug, 2.55)
    rho = LEAGUE_DC_RHO.get(slug, -0.09)
    base_half = lig_avg / 2.0
    mom_diff = (h_mom - a_mom) / 100.0
    # Her iki takım da yüksek formdaysa hücum temposu doğal olarak yükselir
    form_tempo = 1.0 + max(-0.10, min(0.10, ((h_mom + a_mom) - 100.0) * 0.0022))

    # Opsiyonel EWMA saha verileri gelirse doğrudan kullan, yoksa saf lig+form fiziği
    h_xg_in = safe_float(match_ctx.get("h_xg"), 0.0)
    a_xg_in = safe_float(match_ctx.get("a_xg"), 0.0)
    if h_xg_in > 0.25 and a_xg_in > 0.25:
        lam_h = max(0.38, min(2.85, (base_half * 0.45 + h_xg_in * 0.55) * math.exp(0.07 + mom_diff * 0.18)))
        lam_a = max(0.28, min(2.55, (base_half * 0.45 + a_xg_in * 0.55) * math.exp(-0.07 - mom_diff * 0.18)))
    else:
        lam_h = max(0.38, min(2.85, base_half * math.exp(0.08 + mom_diff * 0.30) * form_tempo))
        lam_a = max(0.28, min(2.55, base_half * math.exp(-0.08 - mom_diff * 0.30) * form_tempo))

    # İki takımın ortak form temposu (iki formda takım -> yüksek tempo, formsuz -> düşük tempo)
    avg_mom = (h_mom + a_mom) / 2.0
    form_tempo = math.exp(max(-0.10, min(0.12, ((avg_mom - 50.0) / 100.0) * 0.25)))
    lam_h = max(0.45, min(2.85, lam_h * form_tempo))
    lam_a = max(0.35, min(2.55, lam_a * form_tempo))

    tot_w, p_h, p_d, p_a, p_o25, p_btts, p_h_o15, p_a_o15 = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    for gh in range(13):
        ph_g = poisson_pmf(gh, lam_h)
        for ga in range(13):
            w = ph_g * poisson_pmf(ga, lam_a) * dixon_coles_tau(gh, ga, lam_h, lam_a, rho=rho)
            tot_w += w
            if gh > ga: p_h += w
            elif gh == ga: p_d += w
            else: p_a += w
            if gh + ga >= 3: p_o25 += w
            if gh >= 1 and ga >= 1: p_btts += w
            if gh >= 2: p_h_o15 += w
            if ga >= 2: p_a_o15 += w

    norm = max(1e-9, tot_w)
    p_h_pct = round((p_h / norm) * 100.0, 1)
    p_a_pct = round((p_a / norm) * 100.0, 1)
    p_o25_pct = round((p_o25 / norm) * 100.0, 1)
    p_u25_pct = round(100.0 - p_o25_pct, 1)
    p_btts_pct = round((p_btts / norm) * 100.0, 1)
    p_btts_no_pct = round(100.0 - p_btts_pct, 1)

    # 2) BİRİM-A (4-Kıta Büro Senaryosu) vs BİRİM-B (Bağımsız Saha Senaryosu)
    side_trap = bool(bm_cnt >= 4 and reg_spread >= 5.5)
    fav_is_h_a = (nv_h >= nv_a) if (nv_h > 0 and nv_a > 0) else (p_h_pct >= p_a_pct)
    fav_is_h_b = (p_h_pct >= p_a_pct)
    fav_nv = nv_h if fav_is_h_a else nv_a

    if not side_trap and fav_nv >= 58.0 and nv_o25 >= 56.0:
        unit_a = "3_1_FAV_OPEN"
    elif not side_trap and fav_nv >= 55.5:
        unit_a = "2_0_FAV_DOM"
    elif nv_o25 >= 53.5 or nv_btts >= 56.0:
        unit_a = "2_1_BTTS_OVER"
    elif 0.0 < nv_o25 <= 45.5:
        unit_a = "1_0_TACTICAL_UNDER"
    else:
        unit_a = "BALANCED"

    fav_lam_b = lam_h if fav_is_h_b else lam_a
    dog_lam_b = lam_a if fav_is_h_b else lam_h
    tot_lam_b = lam_h + lam_a
    p_fav_b = p_h_pct if fav_is_h_b else p_a_pct

    if fav_lam_b >= 1.80 and tot_lam_b >= 2.95 and p_o25_pct >= 56.0:
        unit_b = "3_1_FAV_OPEN"
    elif fav_lam_b >= 1.60 and (fav_lam_b - dog_lam_b) >= 0.48 and p_fav_b >= 51.0:
        unit_b = "2_0_FAV_DOM"
    elif (dog_lam_b >= 1.10 and fav_lam_b >= 1.25 and p_btts_pct >= 55.0) or (tot_lam_b >= 2.82 and p_o25_pct >= 55.0):
        unit_b = "2_1_BTTS_OVER"
    elif tot_lam_b <= 2.38 and p_u25_pct >= 54.0:
        unit_b = "1_0_TACTICAL_UNDER"
    else:
        unit_b = "BALANCED"

    # Birim-A ile Birim-B favori yönü ters düşerse taraf çatışması
    side_disagree = bool((nv_h > 0 and nv_a > 0) and (fav_is_h_a != fav_is_h_b) and abs(p_h_pct - p_a_pct) >= 8.0 and abs(nv_h - nv_a) >= 8.0)

    if side_trap:
        compat = "HARD_CONFLICT"
    elif unit_a == unit_b and unit_a != "BALANCED":
        compat = "EXACT_CONSENSUS"
    elif {unit_a, unit_b} in ({"2_1_BTTS_OVER", "3_1_FAV_OPEN"}, {"2_0_FAV_DOM", "3_1_FAV_OPEN"}, {"2_0_FAV_DOM", "2_1_BTTS_OVER"}, {"2_0_FAV_DOM", "1_0_TACTICAL_UNDER"}):
        compat = "COMPATIBLE_BRIDGE"
    elif "1_0_TACTICAL_UNDER" in (unit_a, unit_b) and any(x in (unit_a, unit_b) for x in ("2_1_BTTS_OVER", "3_1_FAV_OPEN")):
        compat = "HARD_CONFLICT"
    elif unit_a == "BALANCED" and unit_b == "BALANCED":
        compat = "NEUTRAL_IDLE"
    else:
        compat = "FIELD_LEAD" if unit_b != "BALANCED" else "BOOK_LEAD"

    dq_grade = "A" if (is_off and bm_cnt >= 4) else ("B" if bm_cnt >= 3 else "C")
    min_tr = 1.42 if odd_mode == "IDDAA_142" else (1.26 if odd_mode == "GLOBAL" else 1.30)

    # 3) M6.4.10 DOĞAL TABAN FARKI (Edge-over-Base) + GERÇEK BÜRO ONAYI
    BASELINES = {"HOME_WIN": 50.0, "AWAY_WIN": 50.0, "FT_O25": 52.0, "FT_U25": 48.0, "BTTS_YES": 52.0, "BTTS_NO": 48.0, "DC_1X": 62.0, "DC_X2": 62.0}
    cands = []
    if compat != "HARD_CONFLICT":
        dec_btts_y = safe_float(oa.get("dec_btts_yes"), 0.0)
        dec_btts_n = safe_float(oa.get("dec_btts_no"), 0.0)
        dec_o25 = safe_float(oa.get("dec_o25"), 0.0)
        dec_u25 = safe_float(oa.get("dec_u25"), 0.0)
        dec_fav = safe_float(oa.get("dec_home" if fav_is_h_b else "dec_away"), 0.0)
        fav_nv_b = nv_h if fav_is_h_b else nv_a
        fav_team_b = h_name if fav_is_h_b else a_name
        is_blowout = bool(fav_nv >= 68.0 or (fav_lam_b - dog_lam_b) >= 0.95)

        if dec_btts_y > 1.05 and nv_btts >= 55.0 and p_btts_pct >= 56.0 and not is_blowout:
            cands.append(("BTTS_YES", "Karşılıklı Gol Var", p_btts_pct, nv_btts, dec_btts_y, False))
        if True and dec_btts_n > 1.05 and 0.0 < nv_btts <= 45.0 and p_btts_no_pct >= 55.0:
            cands.append(("BTTS_NO", "Karşılıklı Gol Yok", p_btts_no_pct, round(100.0 - nv_btts, 1), dec_btts_n, False))
        if dec_o25 > 1.05 and nv_o25 >= 53.5 and p_o25_pct >= 55.0:
            cands.append(("FT_O25", "Maç 2.5 Gol Üst", p_o25_pct, nv_o25, dec_o25, False))
        if dec_u25 > 1.05 and 0.0 < nv_o25 <= 45.5 and p_u25_pct >= 56.0:
            cands.append(("FT_U25", "Maç 2.5 Gol Alt", p_u25_pct, round(100.0 - nv_o25, 1), dec_u25, False))
        if not side_trap and not side_disagree and dec_fav > 1.05 and fav_nv_b >= 54.0 and p_fav_b >= 53.0:
            mc_w = "HOME_WIN" if fav_is_h_b else "AWAY_WIN"
            cands.append((mc_w, f"{fav_team_b} Kazanır", p_fav_b, fav_nv_b, dec_fav, False))

        dec_h_dc = safe_float(oa.get("dec_home"), 0.0)
        dec_d_dc = safe_float(oa.get("dec_draw"), 0.0)
        dec_a_dc = safe_float(oa.get("dec_away"), 0.0)
        nv_d_dc = safe_float(oa.get("nv_draw"), max(0.0, round(100.0 - nv_h - nv_a, 1)) if (nv_h > 0 and nv_a > 0) else 0.0)
        nv_1x = round(nv_h + nv_d_dc, 1) if (nv_h > 0 and nv_d_dc > 0) else 0.0
        nv_x2 = round(nv_a + nv_d_dc, 1) if (nv_a > 0 and nv_d_dc > 0) else 0.0
        dec_1x = round(1.0 / ((1.0 / dec_h_dc) + (1.0 / dec_d_dc)), 2) if (dec_h_dc > 1.05 and dec_d_dc > 1.05) else 0.0
        dec_x2 = round(1.0 / ((1.0 / dec_a_dc) + (1.0 / dec_d_dc)), 2) if (dec_a_dc > 1.05 and dec_d_dc > 1.05) else 0.0
        p_1x_pct = round(((p_h + p_d) / tot_w) * 100.0, 1) if tot_w > 0 else 0.0
        p_x2_pct = round(((p_a + p_d) / tot_w) * 100.0, 1) if tot_w > 0 else 0.0

        if not side_trap and dec_1x > 1.05 and nv_1x >= 63.0 and p_1x_pct >= 62.0:
            cands.append(("DC_1X", f"1X Çifte Şans ({h_name})", p_1x_pct, nv_1x, dec_1x, False))
        if not side_trap and dec_x2 > 1.05 and nv_x2 >= 63.0 and p_x2_pct >= 62.0:
            cands.append(("DC_X2", f"X2 Çifte Şans ({a_name})", p_x2_pct, nv_x2, dec_x2, False))

    best = None
    for mc, lbl, p_mod, p_mkt, eu_o, is_prop in cands:
        # Saha ile Büro arasında >18 puan uçurum varsa kör mutabakat yapma
        if abs(p_mod - p_mkt) > 18.0:
            continue
        tr_o = estimate_iddaa_odd(eu_o, is_prop=is_prop)
        chk_o = eu_o if odd_mode == "GLOBAL" else tr_o
        if chk_o < min_tr or chk_o > 2.45:
            continue
        # Saha öncelikli harman: Mutabakat veya Saha Öncü ise %52 Saha + %48 Büro
        w_saha = 0.52 if compat in ("EXACT_CONSENSUS", "COMPATIBLE_BRIDGE", "FIELD_LEAD") else 0.46
        p_fin = round(p_mod * w_saha + p_mkt * (1.0 - w_saha), 1)
        if p_fin < 59.0:
            continue
        edge_over_base = p_fin - BASELINES.get(mc, 50.0)
        ev_bonus = max(-3.0, min(5.0, ((p_fin / 100.0) * eu_o - 1.0) * 40.0))
        compat_bonus = 3.5 if compat == "EXACT_CONSENSUS" else (2.0 if compat == "COMPATIBLE_BRIDGE" else (1.0 if compat == "FIELD_LEAD" else 0.0))
        score = edge_over_base * 1.15 + compat_bonus + ev_bonus
        if best is None or score > best[0]:
            best = (score, mc, lbl, p_mod, p_mkt, p_fin, eu_o, tr_o)

    stage = "CONFIRMED_XI" if is_off else "PRE_LINEUP"
    if best is None:
        return {
            "model_version": MODEL_VERSION,
            "stage": stage,
            "market_code": "PASS",
            "selection_label": "⏭️ NET PAS (Avantaj Yok)",
            "dq_grade": dq_grade,
            "is_ana_kasa": False,
            "p_model": p_o25_pct,
            "p_market": nv_o25 or None,
            "p_final": 50.0,
            "pick_eu_odd": None,
            "pick_tr_odd": None,
            "kelly_stake_pct": 0.0,
            "unit_a_script": unit_a,
            "unit_b_script": unit_b,
            "compat_state": compat,
            "result": "PASS",
        }

    _, mc, lbl, p_mod, p_mkt, p_fin, eu_o, tr_o = best
    is_ak = bool(p_fin >= 67.0 and dq_grade in ("A", "B") and bm_cnt >= 4 and compat in ("EXACT_CONSENSUS", "COMPATIBLE_BRIDGE"))
    kelly_pct = compute_quarter_kelly_pct(p_fin, eu_o)

    return {
        "model_version": MODEL_VERSION,
        "stage": stage,
        "market_code": mc,
        "selection_label": lbl,
        "dq_grade": dq_grade,
        "is_ana_kasa": is_ak,
        "p_model": p_mod,
        "p_market": p_mkt,
        "p_final": p_fin,
        "pick_eu_odd": round(eu_o, 3),
        "pick_tr_odd": round(tr_o, 3),
        "kelly_stake_pct": kelly_pct,
        "unit_a_script": unit_a,
        "unit_b_script": unit_b,
        "compat_state": compat,
        "result": "PENDING",
    }



def evaluate_ft_outcome(market_code: str, ft_home: int, ft_away: int, tot_cor: int = 0, tot_cards: int = 0, cor_valid: bool = False, cards_valid: bool = False):
    """Maç bittiğinde market_code için WON / LOST / PASS / VOID_NO_DATA döndürür."""
    mc = str(market_code or "").upper().strip()
    if mc == "PASS":
        return "PASS"
    tg = safe_int(ft_home) + safe_int(ft_away)
    if mc == "FT_O15": return "WON" if tg >= 2 else "LOST"
    if mc == "FT_O25": return "WON" if tg >= 3 else "LOST"
    if mc == "FT_U25": return "WON" if tg <= 2 else "LOST"
    if mc == "FT_O35": return "WON" if tg >= 4 else "LOST"
    if mc == "FT_U35": return "WON" if tg <= 3 else "LOST"
    if mc == "BTTS_YES": return "WON" if (ft_home >= 1 and ft_away >= 1) else "LOST"
    if mc == "BTTS_NO": return "WON" if (ft_home == 0 or ft_away == 0) else "LOST"
    if mc == "HOME_WIN": return "WON" if ft_home > ft_away else "LOST"
    if mc == "AWAY_WIN": return "WON" if ft_away > ft_home else "LOST"
    if mc == "DC_1X": return "WON" if ft_home >= ft_away else "LOST"
    if mc == "DC_X2": return "WON" if ft_away >= ft_home else "LOST"
    if mc == "HOME_TG_O15": return "WON" if ft_home >= 2 else "LOST"
    if mc == "AWAY_TG_O15": return "WON" if ft_away >= 2 else "LOST"
    if mc == "COR_O85": return ("WON" if tot_cor >= 9 else "LOST") if cor_valid else "VOID_NO_DATA"
    if mc == "COR_O95": return ("WON" if tot_cor >= 10 else "LOST") if cor_valid else "VOID_NO_DATA"
    if mc == "CARD_O35": return ("WON" if tot_cards >= 4 else "LOST") if cards_valid else "VOID_NO_DATA"
    if mc == "CARD_O45": return ("WON" if tot_cards >= 5 else "LOST") if cards_valid else "VOID_NO_DATA"
    return "VOID_NO_DATA"


def match_in_odds_map(h_name: str, a_name: str, oa_map: dict) -> dict:
    if not oa_map:
        return {}
    hk, ak = norm_team_key(h_name), norm_team_key(a_name)
    exact = oa_map.get(f"{hk}_{ak}")
    if exact:
        return exact
    for k, v in oa_map.items():
        pts = k.split("_")
        if len(pts) == 2 and len(hk) >= 3 and len(ak) >= 3:
            h_ok = (hk == pts[0]) or (min(len(hk), len(pts[0])) >= 4 and (hk in pts[0] or pts[0] in hk))
            a_ok = (ak == pts[1]) or (min(len(ak), len(pts[1])) >= 4 and (ak in pts[1] or pts[1] in ak))
            if h_ok and a_ok:
                return v
    return {}
