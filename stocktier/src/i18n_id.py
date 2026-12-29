#!/usr/bin/env python3
"""StockTier Global — 인도네시아어(id) 텍스트 변환 모듈.

i18n_ja_zh.RULES 의 영어 원문 패턴 순서를 그대로 따라 인도네시아어 템플릿을 둔다.
한국어(ko)·영어(en)는 기존 필드, 일본어(ja)·중국어(zh)는 i18n_ja_zh, 인도네시아어(id)는 이 모듈.
"""
from __future__ import annotations

import re

from i18n_ja_zh import RULES

SECTOR_ID = {
    "Technology": "Teknologi",
    "Communication Services": "Layanan Komunikasi",
    "Consumer Cyclical": "Konsumen Siklikal",
    "Consumer Defensive": "Konsumen Primer",
    "Financial Services": "Jasa Keuangan",
    "Healthcare": "Kesehatan",
    "Industrials": "Industri",
    "Energy": "Energi",
    "Basic Materials": "Material Dasar",
    "Real Estate": "Properti",
    "Utilities": "Utilitas",
    "Leveraged ETF": "ETF Leveraged",
    "Inverse ETF": "ETF Inverse",
    "Index / Dividend / Sector ETF": "ETF Indeks / Dividen / Sektor",
    "US Stock": "Saham AS",
    "US equity": "Saham AS",
}

INDUSTRY_ID = {
    "Advertising Agencies": "Agen Periklanan",
    "Aerospace & Defense": "Dirgantara & Pertahanan",
    "Airlines": "Maskapai Penerbangan",
    "Airports & Air Services": "Bandara & Layanan Udara",
    "Apparel Retail": "Ritel Pakaian",
    "Asset Management": "Manajemen Aset",
    "Auto Manufacturers": "Produsen Otomotif",
    "Auto Parts": "Suku Cadang Otomotif",
    "Banks - Diversified": "Bank Diversifikasi",
    "Banks - Regional": "Bank Daerah",
    "Beverages - Brewers": "Bir & Minuman Beralkohol",
    "Beverages - Non-Alcoholic": "Minuman Ringan",
    "Biotechnology": "Bioteknologi",
    "Building Products & Equipment": "Produk & Peralatan Bangunan",
    "Capital Markets": "Pasar Modal",
    "Chemicals": "Kimia",
    "Communication Equipment": "Peralatan Komunikasi",
    "Computer Hardware": "Perangkat Keras Komputer",
    "Conglomerates": "Konglomerat",
    "Consumer Electronics": "Elektronik Konsumen",
    "Credit Services": "Layanan Kredit",
    "Daily -3x inverse ETF": "ETF Inverse -3x Harian",
    "Daily 3x leveraged ETF": "ETF Leveraged 3x Harian",
    "Department Stores": "Toserba",
    "Diagnostics & Research": "Diagnostik & Riset",
    "Discount Stores": "Toko Diskon",
    "Drug Manufacturers - General": "Produsen Obat Umum",
    "Drug Manufacturers - Specialty & Generic": "Produsen Obat Spesialis & Generik",
    "ETF — index, dividend, sector basket": "ETF — keranjang indeks, dividen, sektor",
    "Electrical Equipment & Parts": "Peralatan & Komponen Listrik",
    "Electronic Components": "Komponen Elektronik",
    "Electronic Gaming & Multimedia": "Gim & Multimedia Elektronik",
    "Entertainment": "Hiburan",
    "Engineering & Construction": "Rekayasa & Konstruksi",
    "Financial Conglomerates": "Konglomerat Keuangan",
    "Financial Data & Stock Exchanges": "Data Keuangan & Bursa Efek",
    "Footwear & Accessories": "Alas Kaki & Aksesori",
    "Furnishings, Fixtures & Appliances": "Perabot & Peralatan Rumah",
    "Gold": "Emas",
    "Grocery Stores": "Toko Kelontong",
    "Health Information Services": "Layanan Informasi Kesehatan",
    "Healthcare Plans": "Asuransi Kesehatan",
    "Home Improvement Retail": "Ritel Peralatan Rumah",
    "Household & Personal Products": "Produk Rumah Tangga & Pribadi",
    "Industrial Distribution": "Distribusi Industri",
    "Information Technology Services": "Layanan Teknologi Informasi",
    "Insurance - Diversified": "Asuransi Diversifikasi",
    "Insurance - Life": "Asuransi Jiwa",
    "Insurance - Property & Casualty": "Asuransi Umum",
    "Internet Content & Information": "Konten & Informasi Internet",
    "Internet Retail": "Ritel Daring",
    "Leisure": "Rekreasi",
    "Marine Shipping": "Pelayaran Laut",
    "Medical Devices": "Perangkat Medis",
    "Medical Distribution": "Distribusi Medis",
    "Medical Instruments & Supplies": "Instrumen & Perlengkapan Medis",
    "Oil & Gas E&P": "Eksplorasi & Produksi Minyak-Gas",
    "Oil & Gas Integrated": "Minyak & Gas Terintegrasi",
    "Other Industrial Metals & Mining": "Logam Industri & Pertambangan",
    "Packaged Foods": "Makanan Kemasan",
    "REIT - Retail": "REIT Ritel",
    "Railroads": "Perkeretaapian",
    "Real Estate - Development": "Pengembangan Properti",
    "Real Estate - Diversified": "Properti Diversifikasi",
    "Real Estate Services": "Jasa Properti",
    "Residential Construction": "Konstruksi Perumahan",
    "Resorts & Casinos": "Resor & Kasino",
    "Restaurants": "Restoran",
    "Scientific & Technical Instruments": "Instrumen Ilmiah & Teknis",
    "Semiconductor Equipment & Materials": "Peralatan & Material Semikonduktor",
    "Semiconductors": "Semikonduktor",
    "Software - Application": "Perangkat Lunak Aplikasi",
    "Software - Infrastructure": "Perangkat Lunak Infrastruktur",
    "Solar": "Tenaga Surya",
    "Specialty Industrial Machinery": "Mesin Industri Khusus",
    "Specialty Retail": "Ritel Khusus",
    "Steel": "Baja",
    "Telecom Services": "Layanan Telekomunikasi",
    "Thermal Coal": "Batu Bara Termal",
    "Tobacco": "Tembakau",
    "Travel Services": "Layanan Perjalanan",
    "Uranium": "Uranium",
    "Utilities - Independent Power Producers": "Produsen Listrik Independen",
    "Utilities - Regulated Electric": "Listrik (Teregulasi)",
    "Utilities - Regulated Gas": "Gas (Teregulasi)",
    "Leveraged ETF": "ETF Leveraged",
    "Inverse ETF": "ETF Inverse",
    "Index / Dividend / Sector ETF": "ETF Indeks / Dividen / Sektor",
    "US Stock": "Saham AS",
    "US equity": "Saham AS",
}

# i18n_ja_zh.RULES 와 같은 순서 — 인도네시아어 템플릿
ID_TEMPLATES = [
    "IPO baru — MA 60/120 hari belum tersedia; dikonversi dari dukungan MA 20 hari yang menanjak",
    "IPO baru — MA 60/120 hari belum tersedia; dikonversi dari harga di atas MA 20 hari",
    "IPO baru — MA 60/120 hari belum tersedia; di bawah MA 20 hari",
    "MA 20>60>120 hari tersusun naik dengan MA 60 hari menanjak",
    "MA 20>60>120 hari tersusun naik (MA 60 hari datar)",
    "Tren naik jangka menengah dengan dukungan MA 20 hari",
    "MA tersusun naik tetapi MA 60 hari belum menanjak",
    "Di atas MA 20 hari (kemiringan campuran)",
    "Susunan bearish (harga<MA20<MA60<MA120)",
    "Susunan bearish (harga<MA20<MA60)",
    "Struktur moving average campuran",
    "Struktur MA campuran / bearish",
    "Tidak tersedia (data kurang) → netral",
    "Di atas garis tengah, pita atas melebar",
    "Pantulan pita bawah dengan candle bullish dan volume",
    "Di atas garis tengah (tidak melebar)",
    "Di bawah pita bawah, candle bearish berlanjut",
    "Di bawah garis tengah, di atas pita bawah",
    "Riwayat belum cukup untuk imbal hasil relatif 10/20 hari → netral (50%)",
    "Data indeks acuan tidak tersedia → RS netral (50%)",
    "Indeks acuan turun, produk inverse naik (arah sesuai)",
    "Unggul ≥+3%p dibanding acuan terbalik",
    "Tertinggal dari acuan terbalik",
    "Seirama dengan acuan terbalik (±2%p)",
    "Naik saat indeks turun",
    "Unggul ≥+3%p dibanding indeks",
    "Turun lebih dalam dari indeks",
    "Seirama dengan indeks (±2%p)",
    "Melonjak +{1}% hari ini tanpa konfirmasi hari sebelumnya → RS dibatasi {2}",
    "melonjak, candle bullish",
    "melonjak, candle bearish (distribusi)",
    "di atas rata-rata",
    "normal",
    "mengering (minat rendah)",
    "Tren nilai transaksi tidak tersedia (IPO baru) → netral",
    "Nilai transaksi 5 hari {1}% dari rata-rata 20 hari — arus masuk",
    "Nilai transaksi 5 hari {1}% dari rata-rata 20 hari — arus masuk ringan",
    "Nilai transaksi 5 hari {1}% dari rata-rata 20 hari — netral",
    "Nilai transaksi 5 hari {1}% dari rata-rata 20 hari — arus keluar",
    "Beli bersih gabungan asing & institusi {1} dari 5 hari",
    "Beli bersih {1} dari 5 hari (gabungan {2})",
    "Jual bersih mendominasi",
    "Volume melonjak, candle bullish",
    "Volume melonjak, candle bearish (jual)",
    "Volume normal",
    "Volume mengering",
    "RSI tidak tersedia (data kurang) → netral",
    "RSI 50–68 zona sehat",
    "RSI 75+ overbought",
    "RSI 69–74",
    "RSI 35–49",
    "Rebound dari RSI ≤30",
    "RSI 30–35 lemah",
    "RSI ≤30 oversold berlanjut",
    "Melonjak +{1}% hari ini → momentum dibatasi {2}",
    "ATR(14) {1}% volatilitas tinggi → momentum dibatasi {2}",
    "Netral (merugi / data tidak tersedia)",
    "Netral (merugi / PER tidak berlaku)",
    "Netral (tanpa data pembanding)",
    "Undervalued",
    "Overvalued",
    "Wajar",
    "ETF — indikator indeks/keranjang, bukan laba perusahaan",
    "Gerbang S tidak terpenuhi (skor 88+, RS 20+, tren 20+, susunan naik) → maksimal A",
    "Gerbang S tidak terpenuhi (skor 88+, RS 24+, tren 24+, susunan naik) → maksimal A",
    "Kekuatan relatif 0 → maksimal B",
    "Kekuatan relatif ≤{1} → maksimal A",
    "Susunan bearish dengan MA 60/120 hari menurun → maksimal A",
    "Menyentuh pita bawah Bollinger tanpa pembalikan bullish → maksimal B",
    "ETF leveraged/inverse → maksimal peringkat B",
    "Susunan naik tidak terpenuhi → maksimal B",
    "Melonjak +{1}% hari ini → maksimal {2}",
    "Risk/reward awal {1} < {2} → diturunkan satu tingkat ({3}→{4})",
    "IPO baru: indikator jangka panjang yang hilang dikonversi dari data jangka pendek yang tersedia atau diperlakukan netral (50%)",
    "Produk reset harian: risiko peluruhan volatilitas (bunga majemuk harian) — mungkin kurang cocok untuk jangka panjang",
    "Batas referensi bawah diterapkan: garis referensi bawah dibatasi {1}% di bawah rata-rata support",
    "Garis referensi berdasarkan indikator indeks/keranjang, bukan laba perusahaan",
    "Riwayat terbatas: {1} hari perdagangan sejak IPO — MA 60/120 hari belum tersedia",
    "Riwayat terbatas: {1} hari perdagangan sejak IPO — MA 120 hari belum tersedia",
    "Dekat MA 20 hari / garis tengah Bollinger",
    "Dekat titik terendah 20 hari / pita bawah Bollinger",
    "Referensi atas {1}R",
    "Basis titik tertinggi 60 hari",
    "Basis pita atas Bollinger",
    "Basis garis tengah Bollinger",
    "Basis MA 60 hari",
    "Referensi atas minimal +{1}%",
    "PER/PBR tidak berlaku (ETF)",
    "Risk/reward awal {1} < {2} — peringkat dibatasi B, tetap B (tanpa penurunan berantai)",
    "Di bawah MA 200 hari dan posisi 30–60% dalam rentang 250 hari → penalti −8",
    "IPO baru: fitur jangka panjang yang hilang diperlakukan netral (0)",
    "Di atas MA 200 hari",
    "Di bawah MA 200 hari",
    "MA 50 > MA 200 hari",
    "MA 50 < MA 200 hari",
    "Posisi dalam rentang 250 hari {1}%",
    "Rentang 250 hari tidak tersedia (riwayat singkat)",
    "Referensi atas +10% dari harga penutupan",
]

assert len(ID_TEMPLATES) == len(RULES), (len(ID_TEMPLATES), len(RULES))
_COMPILED_ID = [(re.compile(p), tpl) for (p, _ja, _zh), tpl in zip(RULES, ID_TEMPLATES)]


def _fill(tpl, groups):
    out = tpl
    for i, g in enumerate(groups, 1):
        out = out.replace("{%d}" % i, g)
    return out


def tr_id(text):
    """영어 원문 1개 → 인도네시아어. 매칭 규칙이 없으면 None."""
    if not text:
        return ""
    s = str(text).strip()
    SURGE_SUF = " (first-day surge — needs 2-day confirmation)"
    if s.endswith(SURGE_SUF):
        base = s[:-len(SURGE_SUF)]
        b = tr_id(base)
        if b is None:
            b = base
        return b + " (lonjakan hari pertama — perlu konfirmasi 2 hari)"
    if " · " in s:
        parts = s.split(" · ")
        ids, matched = [], 0
        for p in parts:
            x = tr_id(p)
            if x is not None:
                matched += 1
                ids.append(x)
            else:
                ids.append(p)
        if matched:
            return " · ".join(ids)
        return None
    for rx, tpl in _COMPILED_ID:
        m = rx.match(s)
        if m:
            return _fill(tpl, m.groups())
    return None


def tr_id_fallback(text):
    v = tr_id(text)
    if v is None:
        return text
    return v


def tr_list_id(items):
    return [tr_id_fallback(it) for it in (items or [])]


def sector_tr_id(en):
    if not en:
        return ""
    return SECTOR_ID.get(en, en)


def industry_tr_id(en, ko=None):
    v = INDUSTRY_ID.get(en or "")
    return v or (en or ko or "")


REGION_LABEL_ID = {
    "US": "AS",
    "JP": "Jepang",
    "HK": "Hong Kong/Tiongkok",
    "KR": "Korea",
    "TW": "Taiwan",
    "IN": "India",
    "CA": "Kanada",
    "AU": "Australia",
    "EU": "Eropa",
    "ID": "Indonesia",
}


def peer_label_tr_id(en_label, ko_label, region):
    rl = REGION_LABEL_ID.get(region, "")
    en = en_label or ""
    m = re.match(r"^(.+) sector average \((\d+) stocks\)$", en)
    if m:
        sec = m.group(1)
        return f"rata-rata sektor {SECTOR_ID.get(sec, sec)} ({m.group(2)} saham)"
    m = re.match(r"^(.+) universe average \(single-stock sector\)$", en)
    if m:
        return f"rata-rata seluruh pasar {rl} (sektor 1 saham)"
    m = re.match(r"^(.+) universe average$", en)
    if m:
        return f"rata-rata seluruh pasar {rl}"
    if en == "P/E / P/B not applied (ETF)":
        return "PER/PBR tidak berlaku (ETF)"
    v = tr_id(en)
    if v is not None:
        return v
    return en or ko_label or ""


def translate_scored_id(scored):
    """scored(scoring.score_market 결과)에서 id 대응 문구 dict."""
    det = scored["details"]
    out = {}
    out["structure_state_id"] = tr_id_fallback(det["trend"].get("structure_state_en"))
    out["bollinger_state_id"] = tr_id_fallback(det["trend"].get("bollinger_state_en"))
    out["rs_state_id"] = tr_id_fallback(det["rs"].get("state_en"))
    out["rs_note_id"] = tr_id_fallback(det["rs"].get("note_en")) if det["rs"].get("note_en") else ""
    fl = det["flow"]
    out["supply_state_id"] = tr_id_fallback(fl.get("supply_state_en")) if fl.get("supply_state_en") else ""
    out["volume_state_id"] = tr_id_fallback(fl.get("volume_state_en"))
    out["tv_state_id"] = tr_id_fallback(fl.get("tv_state_en")) if fl.get("tv_state_en") else ""
    mo = det["momentum"]
    out["momentum_state_id"] = tr_id_fallback(mo.get("state_en"))
    out["momentum_note_id"] = tr_id_fallback(mo.get("note_en")) if mo.get("note_en") else ""
    va = det["value"]
    out["value_state_id"] = tr_id_fallback(va.get("state_en"))
    out["notes_id"] = tr_list_id(scored.get("notes_en"))
    out["notices_id"] = tr_list_id(scored.get("notices_en"))
    lv = scored["levels"]
    out["support_basis_id"] = tr_id_fallback(lv.get("support_basis_en"))
    out["resistance_basis_id"] = tr_id_fallback(lv.get("resistance_basis_en"))
    return out
