#!/usr/bin/env python3
"""StockTier Global — 한국어 업종·섹터 표기 사전 (Yahoo Finance 영문 라벨 → 한국어).

데이터에는 sector_ja/zh/id 만 있고 sector_ko/industry_ko 가 없어 한국어 페이지에 영문 라벨
('Technology', 'Semiconductors' 등)이 그대로 남던 문제를 표시 단계에서 정리한다.
"""
from __future__ import annotations

SECTOR_KO = {
    "Technology": "기술",
    "Communication Services": "커뮤니케이션 서비스",
    "Consumer Cyclical": "경기소비재",
    "Consumer Defensive": "필수소비재",
    "Financial Services": "금융",
    "Healthcare": "헬스케어",
    "Industrials": "산업재",
    "Energy": "에너지",
    "Basic Materials": "소재",
    "Real Estate": "부동산",
    "Utilities": "유틸리티",
    "Leveraged ETF": "레버리지 ETF",
    "Inverse ETF": "인버스 ETF",
    "Index / Dividend / Sector ETF": "지수·배당·섹터 ETF",
    "US Stock": "미국 주식",
    "US equity": "미국 주식",
}

INDUSTRY_KO = {
    "Advertising Agencies": "광고대행",
    "Aerospace & Defense": "항공우주·방산",
    "Agricultural Inputs": "농업 투입재",
    "Air Freight & Logistics": "항공화물·물류",
    "Airlines": "항공사",
    "Airports & Air Services": "공항·항공 서비스",
    "Aluminum": "알루미늄",
    "Apparel Retail": "의류 소매",
    "Asset Management": "자산운용",
    "Auto & Truck Dealerships": "자동차·트럭 딜러",
    "Auto Manufacturers": "자동차 제조",
    "Auto Parts": "자동차 부품",
    "Automobiles": "자동차",
    "Banks": "은행",
    "Banks - Diversified": "종합 은행",
    "Banks - Regional": "지방 은행",
    "Beverages - Brewers": "주류(맥주)",
    "Beverages - Non-Alcoholic": "무알코올 음료",
    "Biotechnology": "바이오테크",
    "Broadcasting": "방송",
    "Building Materials": "건축자재",
    "Building Products & Equipment": "건축 제품·설비",
    "Capital Markets": "자본시장",
    "Chemicals": "화학",
    "Coking Coal": "원료탄",
    "Commercial Services & Supplies": "상업 서비스·소모품",
    "Communication Equipment": "통신 장비",
    "Communications Equipment": "통신 장비",
    "Computer Hardware": "컴퓨터 하드웨어",
    "Conglomerates": "복합기업",
    "Construction & Engineering": "건설·엔지니어링",
    "Consumer Electronics": "소비자 전자제품",
    "Cosmetics": "화장품",
    "Credit Services": "신용 서비스",
    "Department Stores": "백화점",
    "Diagnostics & Research": "진단·연구",
    "Discount Stores": "할인점",
    "Diversified Telecommunication Services": "종합 통신 서비스",
    "Drug Manufacturers - General": "제약 (종합)",
    "Drug Manufacturers - Specialty & Generic": "제약 (전문·제네릭)",
    "Electrical Equipment": "전기 장비",
    "Electrical Equipment & Parts": "전기 장비·부품",
    "Electrical Products": "전기 제품",
    "Electronic Components": "전자 부품",
    "Electronic Equipment & Instruments": "전자 장비·계측기",
    "Electronic Gaming & Multimedia": "전자 게임·멀티미디어",
    "Electronics & Computer Distribution": "전자·컴퓨터 유통",
    "Engineering & Construction": "엔지니어링·건설",
    "Entertainment": "엔터테인먼트",
    "Farm & Heavy Construction Machinery": "농기계·중장비",
    "Farm Products": "농산물",
    "Financial Conglomerates": "금융 복합기업",
    "Financial Data & Stock Exchanges": "금융 데이터·거래소",
    "Food Products": "식품",
    "Footwear & Accessories": "신발·액세서리",
    "Furnishings, Fixtures & Appliances": "가구·비품·가전",
    "Gambling": "카지노·도박",
    "Gold": "금",
    "Grocery Stores": "식료품점",
    "Health Care Technology": "헬스케어 기술",
    "Health Information Services": "의료 정보 서비스",
    "Healthcare Plans": "건강보험",
    "Home Improvement Retail": "홈인테리어 소매",
    "Household & Personal Products": "생활용품·개인용품",
    "IT Services": "IT 서비스",
    "Industrial Distribution": "산업재 유통",
    "Industrials Conglomerates": "산업재 복합기업",
    "Information Technology Services": "정보기술 서비스",
    "Infrastructure Operations": "인프라 운영",
    "Insurance - Diversified": "종합 보험",
    "Insurance - Life": "생명보험",
    "Insurance - Property & Casualty": "손해보험",
    "Insurance - Reinsurance": "재보험",
    "Interactive Media & Services": "인터랙티브 미디어·서비스",
    "Internet Content & Information": "인터넷 콘텐츠·정보",
    "Internet Retail": "인터넷 소매",
    "Leisure": "레저",
    "Life Insurance": "생명보험",
    "Life Sciences Tools & Services": "생명과학 도구·서비스",
    "Luxury Goods": "명품",
    "Machinery": "기계",
    "Marine Shipping": "해운",
    "Medical Care Facilities": "의료기관",
    "Medical Devices": "의료기기",
    "Medical Instruments & Supplies": "의료 기기·용품",
    "Nonferrous Metals": "비철금속",
    "Oil & Gas E&P": "석유·가스 탐사·생산",
    "Oil & Gas Integrated": "석유·가스 통합",
    "Oil & Gas Midstream": "석유·가스 미드스트림",
    "Oil & Gas Refining & Marketing": "석유·가스 정제·판매",
    "Oil, Gas & Consumable Fuels": "석유·가스·연료",
    "Other Industrial Metals & Mining": "기타 산업용 금속·광업",
    "Other Precious Metals & Mining": "기타 귀금속·광업",
    "Packaged Foods": "포장식품",
    "Pharmaceutical Retailers": "제약 소매",
    "Pharmaceuticals": "제약",
    "Property & Casualty Insurance": "손해보험",
    "REIT - Diversified": "REIT (복합)",
    "REIT - Retail": "REIT (리테일)",
    "Railroads": "철도",
    "Real Estate - Development": "부동산 개발",
    "Real Estate - Diversified": "부동산 (복합)",
    "Real Estate Services": "부동산 서비스",
    "Restaurants": "레스토랑",
    "Scientific & Technical Instruments": "과학·기술 계측기",
    "Semiconductor Equipment & Materials": "반도체 장비·소재",
    "Semiconductors": "반도체",
    "Semiconductors & Semiconductor Equipment": "반도체·반도체 장비",
    "Shipbuilding": "조선",
    "Software": "소프트웨어",
    "Software - Application": "소프트웨어 (애플리케이션)",
    "Software - Infrastructure": "소프트웨어 (인프라)",
    "Specialty Business Services": "전문 비즈니스 서비스",
    "Specialty Chemicals": "특수 화학",
    "Specialty Industrial Machinery": "특수 산업기계",
    "Specialty Retail": "전문 소매",
    "Steel": "철강",
    "Telecom Services": "통신 서비스",
    "Thermal Coal": "발전용 유연탄",
    "Tobacco": "담배",
    "Travel Services": "여행 서비스",
    "Uranium": "우라늄",
    "Utilities - Diversified": "종합 유틸리티",
    "Utilities - Independent Power Producers": "민자 발전",
    "Utilities - Regulated Electric": "규제 전력",
    "Utilities - Renewable": "재생에너지",
    "Venture Capital": "벤처캐피털",
    "Waste Management": "폐기물 관리",
    "Wireless Telecommunication Services": "무선 통신 서비스",
}


def _has_hangul(s):
    return any("\uac00" <= ch <= "\ud7a3" for ch in str(s or ""))


def ko_sector(raw, fallback=""):
    """한국어 원문이 이미 있으면 그대로, 영문이면 사전 변환."""
    t = str(raw or "").strip()
    if not t:
        return fallback
    if _has_hangul(t):
        return t
    return SECTOR_KO.get(t, fallback or t)


def ko_industry(raw, fallback=""):
    t = str(raw or "").strip()
    if not t:
        return fallback
    if _has_hangul(t):
        return t
    return INDUSTRY_KO.get(t, SECTOR_KO.get(t, fallback or t))
