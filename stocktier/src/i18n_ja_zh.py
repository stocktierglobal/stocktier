#!/usr/bin/env python3
"""StockTier Global — 일본어(ja) · 중국어 간체(zh) 텍스트 변환 모듈.

스코어링 엔진(scoring.py)이 만드는 판정·게이트·안내 문구(영어 원문 기준)와
섹터·업종·참고가격 산출 근거 라벨을 일본어·중국어 간체로 변환한다.
한국어(ko)·영어(en)는 기존 필드 그대로 사용한다.
"""
from __future__ import annotations

import re

# ---------------------------------------------------------------------------
# 섹터 (Yahoo Finance sector)
# ---------------------------------------------------------------------------
SECTOR_JA = {
    "Technology": "テクノロジー",
    "Communication Services": "コミュニケーションサービス",
    "Consumer Cyclical": "景気敏感消費財",
    "Consumer Defensive": "生活必需品",
    "Financial Services": "金融",
    "Healthcare": "ヘルスケア",
    "Industrials": "資本財・産業",
    "Energy": "エネルギー",
    "Basic Materials": "素材",
    "Real Estate": "不動産",
    "Utilities": "公益事業",
    "Leveraged ETF": "レバレッジETF",
    "Inverse ETF": "インバースETF",
    "Index / Dividend / Sector ETF": "指数・配当・セクターETF",
    "US Stock": "米国株",
    "US equity": "米国株",
}
SECTOR_ZH = {
    "Technology": "科技",
    "Communication Services": "通信服务",
    "Consumer Cyclical": "可选消费",
    "Consumer Defensive": "必需消费",
    "Financial Services": "金融",
    "Healthcare": "医疗健康",
    "Industrials": "工业",
    "Energy": "能源",
    "Basic Materials": "基础材料",
    "Real Estate": "房地产",
    "Utilities": "公用事业",
    "Leveraged ETF": "杠杆ETF",
    "Inverse ETF": "反向ETF",
    "Index / Dividend / Sector ETF": "指数/红利/板块ETF",
    "US Stock": "美股",
    "US equity": "美股",
}

# ---------------------------------------------------------------------------
# 업종 (Yahoo Finance industry — 영어/한국어 키)
# ---------------------------------------------------------------------------
INDUSTRY_JA = {
    "Advertising Agencies": "広告代理店",
    "Aerospace & Defense": "航空宇宙・防衛",
    "Airlines": "航空会社",
    "Airports & Air Services": "空港・航空サービス",
    "Apparel Retail": "アパレル小売",
    "Asset Management": "資産運用",
    "Auto Manufacturers": "自動車メーカー",
    "Auto Parts": "自動車部品",
    "Banks - Diversified": "大手銀行（多角化）",
    "Banks - Regional": "地方銀行",
    "Beverages - Brewers": "ビール・醸造",
    "Beverages - Non-Alcoholic": "清涼飲料",
    "Biotechnology": "バイオテクノロジー",
    "Building Products & Equipment": "建築製品・設備",
    "Capital Markets": "資本市場（証券・運用）",
    "Chemicals": "化学",
    "Communication Equipment": "通信機器",
    "Computer Hardware": "コンピュータハードウェア",
    "Conglomerates": "コングロマリット（複合企業）",
    "Consumer Electronics": "家電・コンシューマーエレクトロニクス",
    "Credit Services": "クレジットサービス",
    "Daily -3x inverse ETF": "毎日 -3倍インバースETF",
    "Daily 3x leveraged ETF": "毎日 3倍レバレッジETF",
    "Department Stores": "百貨店",
    "Diagnostics & Research": "診断・研究サービス",
    "Discount Stores": "ディスカウントストア",
    "Drug Manufacturers - General": "大手総合製薬",
    "Drug Manufacturers - Specialty & Generic": "専門・ジェネリック製薬",
    "ETF — index, dividend, sector basket": "ETF — 指数・配当・セクター・バスケット",
    "Electrical Equipment & Parts": "電気機器・部品",
    "Electronic Components": "電子部品",
    "Electronic Gaming & Multimedia": "ゲーム・マルチメディア",
    "Entertainment": "エンターテインメント",
    "Engineering & Construction": "建設・エンジニアリング",
    "Financial Conglomerates": "金融コングロマリット",
    "Financial Data & Stock Exchanges": "金融データ・取引所",
    "Footwear & Accessories": "靴・アクセサリー",
    "Furnishings, Fixtures & Appliances": "家具・内装・家電",
    "Gold": "金（ゴールド）",
    "Grocery Stores": "食品スーパー",
    "Health Information Services": "医療情報サービス",
    "Healthcare Plans": "医療保険プラン",
    "Home Improvement Retail": "ホームセンター",
    "Household & Personal Products": "家庭用品・パーソナルケア",
    "Industrial Distribution": "産業用流通",
    "Information Technology Services": "ITサービス",
    "Insurance - Diversified": "総合保険",
    "Insurance - Life": "生命保険",
    "Insurance - Property & Casualty": "損害保険",
    "Internet Content & Information": "インターネットコンテンツ・情報",
    "Internet Retail": "ネット通販",
    "Leisure": "レジャー",
    "Marine Shipping": "海運",
    "Medical Devices": "医療機器",
    "Medical Distribution": "医薬品流通",
    "Medical Instruments & Supplies": "医療器具・用品",
    "Oil & Gas E&P": "石油・ガス探査・開発",
    "Oil & Gas Integrated": "石油・ガス大手（一貫）",
    "Other Industrial Metals & Mining": "非鉄金属・鉱業",
    "Packaged Foods": "加工食品",
    "REIT - Retail": "リテールREIT",
    "Railroads": "鉄道",
    "Real Estate - Development": "不動産開発",
    "Real Estate - Diversified": "総合不動産",
    "Real Estate Services": "不動産サービス",
    "Residential Construction": "住宅建設",
    "Resorts & Casinos": "リゾート・カジノ",
    "Restaurants": "レストラン",
    "Scientific & Technical Instruments": "科学・技術計測機器",
    "Semiconductor Equipment & Materials": "半導体製造装置・材料",
    "Semiconductors": "半導体",
    "Software - Application": "アプリケーションソフト",
    "Software - Infrastructure": "インフラソフト",
    "Solar": "太陽光",
    "Specialty Industrial Machinery": "産業機械（専門）",
    "Specialty Retail": "専門小売",
    "Steel": "鉄鋼",
    "Telecom Services": "通信サービス",
    "Thermal Coal": "一般炭（石炭）",
    "Tobacco": "たばこ",
    "Travel Services": "旅行サービス",
    "Uranium": "ウラン",
    "Utilities - Independent Power Producers": "独立系発電事業",
    "Utilities - Regulated Electric": "電力（規制）",
    "Utilities - Regulated Gas": "ガス（規制）",
    "Leveraged ETF": "レバレッジETF",
    "Inverse ETF": "インバースETF",
    "Index / Dividend / Sector ETF": "指数・配当・セクターETF",
    "US Stock": "米国株",
    "US equity": "米国株",
    "ETF — index, dividend, sector basket": "ETF — 指数・配当・セクター・バスケット",
}
INDUSTRY_ZH = {
    "Advertising Agencies": "广告代理",
    "Aerospace & Defense": "航空航天与国防",
    "Airlines": "航空公司",
    "Airports & Air Services": "机场与航空服务",
    "Apparel Retail": "服装零售",
    "Asset Management": "资产管理",
    "Auto Manufacturers": "汽车制造",
    "Auto Parts": "汽车零部件",
    "Banks - Diversified": "综合性银行",
    "Banks - Regional": "区域性银行",
    "Beverages - Brewers": "啤酒酿造",
    "Beverages - Non-Alcoholic": "非酒精饮料",
    "Biotechnology": "生物科技",
    "Building Products & Equipment": "建筑产品与设备",
    "Capital Markets": "资本市场",
    "Chemicals": "化工",
    "Communication Equipment": "通信设备",
    "Computer Hardware": "计算机硬件",
    "Conglomerates": "综合企业",
    "Consumer Electronics": "消费电子",
    "Credit Services": "信贷服务",
    "Daily -3x inverse ETF": "每日-3倍反向ETF",
    "Daily 3x leveraged ETF": "每日3倍杠杆ETF",
    "Department Stores": "百货商店",
    "Diagnostics & Research": "诊断与研究服务",
    "Discount Stores": "折扣店",
    "Drug Manufacturers - General": "综合制药",
    "Drug Manufacturers - Specialty & Generic": "专科与仿制药",
    "ETF — index, dividend, sector basket": "ETF — 指数·红利·板块篮子",
    "Electrical Equipment & Parts": "电气设备与零部件",
    "Electronic Components": "电子元件",
    "Electronic Gaming & Multimedia": "电子游戏与多媒体",
    "Entertainment": "娱乐",
    "Engineering & Construction": "工程与建筑",
    "Financial Conglomerates": "金融综合企业",
    "Financial Data & Stock Exchanges": "金融数据与交易所",
    "Footwear & Accessories": "鞋类与配饰",
    "Furnishings, Fixtures & Appliances": "家具·家装·家电",
    "Gold": "黄金",
    "Grocery Stores": "食品零售",
    "Health Information Services": "医疗信息服务",
    "Healthcare Plans": "医疗健康计划",
    "Home Improvement Retail": "家居建材零售",
    "Household & Personal Products": "家庭与个人用品",
    "Industrial Distribution": "工业分销",
    "Information Technology Services": "IT服务",
    "Insurance - Diversified": "综合性保险",
    "Insurance - Life": "人寿保险",
    "Insurance - Property & Casualty": "财产与意外保险",
    "Internet Content & Information": "互联网内容与信息",
    "Internet Retail": "互联网零售",
    "Leisure": "休闲娱乐",
    "Marine Shipping": "海运",
    "Medical Devices": "医疗器械",
    "Medical Distribution": "医药流通",
    "Medical Instruments & Supplies": "医疗仪器与用品",
    "Oil & Gas E&P": "石油天然气勘探与生产",
    "Oil & Gas Integrated": "综合石油天然气",
    "Other Industrial Metals & Mining": "其他工业金属与采矿",
    "Packaged Foods": "包装食品",
    "REIT - Retail": "零售REIT",
    "Railroads": "铁路",
    "Real Estate - Development": "房地产开发",
    "Real Estate - Diversified": "多元化房地产",
    "Real Estate Services": "房地产服务",
    "Residential Construction": "住宅建造",
    "Resorts & Casinos": "度假村与赌场",
    "Restaurants": "餐饮",
    "Scientific & Technical Instruments": "科学与技术仪器",
    "Semiconductor Equipment & Materials": "半导体设备与材料",
    "Semiconductors": "半导体",
    "Software - Application": "应用软件",
    "Software - Infrastructure": "基础软件",
    "Solar": "光伏",
    "Specialty Industrial Machinery": "专用工业机械",
    "Specialty Retail": "专业零售",
    "Steel": "钢铁",
    "Telecom Services": "电信服务",
    "Thermal Coal": "动力煤",
    "Tobacco": "烟草",
    "Travel Services": "旅游服务",
    "Uranium": "铀",
    "Utilities - Independent Power Producers": "独立发电",
    "Utilities - Regulated Electric": "电力（受监管）",
    "Utilities - Regulated Gas": "燃气（受监管）",
    "Leveraged ETF": "杠杆ETF",
    "Inverse ETF": "反向ETF",
    "Index / Dividend / Sector ETF": "指数/红利/板块ETF",
    "US Stock": "美股",
    "US equity": "美股",
}

KR_INDUSTRY_JA = {
    "IT서비스": "ITサービス", "건강관리기술": "ヘルスケアテクノロジー", "건설": "建設", "건축자재": "建築資材",
    "기계": "機械", "무선통신서비스": "無線通信サービス", "반도체와반도체장비": "半導体・半導体装置",
    "복합기업": "複合企業", "비철금속": "非鉄金属", "상업서비스와공급품": "商業サービス・用品",
    "생명과학도구및서비스": "ライフサイエンス機器・サービス", "생명보험": "生命保険", "생물공학": "バイオテクノロジー",
    "석유와가스": "石油・ガス", "소프트웨어": "ソフトウェア", "손해보험": "損害保険", "식품": "食品",
    "양방향미디어와서비스": "インタラクティブメディア・サービス", "우주항공과국방": "航空宇宙・防衛", "은행": "銀行",
    "자동차": "自動車", "자동차부품": "自動車部品", "전기장비": "電気機器", "전기제품": "電機製品",
    "전자장비와기기": "電子装置・機器", "전자제품": "電子製品", "제약": "製薬", "증권": "証券",
    "창업투자": "ベンチャー投資", "철강": "鉄鋼", "통신장비": "通信機器", "항공사": "航空会社",
    "항공화물운송과물류": "航空貨物・物流", "화장품": "化粧品", "화학": "化学",
    "다각화된통신서비스": "多角化通信サービス", "조선": "造船",
}
KR_INDUSTRY_ZH = {
    "IT서비스": "IT服务", "건강관리기술": "医疗健康科技", "건설": "建筑", "건축자재": "建筑材料",
    "기계": "机械", "무선통신서비스": "无线通信服务", "반도체와반도체장비": "半导体与半导体设备",
    "복합기업": "综合企业", "비철금속": "有色金属", "상업서비스와공급품": "商业服务与用品",
    "생명과학도구및서비스": "生命科学工具与服务", "생명보험": "人寿保险", "생물공학": "生物科技",
    "석유와가스": "石油与天然气", "소프트웨어": "软件", "손해보험": "财产保险", "식품": "食品",
    "양방향미디어와서비스": "互动媒体与服务", "우주항공과국방": "航空航天与国防", "은행": "银行",
    "자동차": "汽车", "자동차부품": "汽车零部件", "전기장비": "电气设备", "전기제품": "电气产品",
    "전자장비와기기": "电子设备与仪器", "전자제품": "电子产品", "제약": "制药", "증권": "证券",
    "창업투자": "创业投资", "철강": "钢铁", "통신장비": "通信设备", "항공사": "航空公司",
    "항공화물운송과물류": "航空货运与物流", "화장품": "化妆品", "화학": "化学",
    "다각화된통신서비스": "多元化电信服务", "조선": "造船",
}


def sector_tr(en):
    if not en:
        return "", ""
    return SECTOR_JA.get(en, en), SECTOR_ZH.get(en, en)


def industry_tr(en, ko=None):
    ja = INDUSTRY_JA.get(en or "")
    zh = INDUSTRY_ZH.get(en or "")
    if (not ja or not zh) and ko:
        ja = ja or KR_INDUSTRY_JA.get(ko)
        zh = zh or KR_INDUSTRY_ZH.get(ko)
    return ja or (en or ko or ""), zh or (en or ko or "")


# ---------------------------------------------------------------------------
# 판정·게이트·안내 문구 (영어 원문 → ja / zh)
# ---------------------------------------------------------------------------
RULES = [
    # --- 추세: 이평선 구조 ---
    (r"^New listing — no 60/120-day MA; converted from rising 20-day MA support$",
     "新規上場 — 60・120日線未算出、上昇中の20日線サポートで換算", "新上市 — 未计算60/120日均线，按上行的20日均线支撑折算"),
    (r"^New listing — no 60/120-day MA; converted from price above 20-day MA$",
     "新規上場 — 60・120日線未算出、株価が20日線上で換算", "新上市 — 未计算60/120日均线，按股价位于20日均线上方折算"),
    (r"^New listing — no 60/120-day MA; below 20-day MA$",
     "新規上場 — 60・120日線未算出、20日線割れ", "新上市 — 未计算60/120日均线，股价低于20日均线"),
    (r"^Aligned 20>60>120-day MAs with 60-day MA rising$",
     "20・60・120日線の順配列＋60日線上向き", "20/60/120日均线多头排列＋60日均线上行"),
    (r"^Aligned 20>60>120-day MAs \(60-day MA flat\)$",
     "20・60・120日線の順配列（60日線は横ばい）", "20/60/120日均线多头排列（60日均线走平）"),
    (r"^Mid-term uptrend with 20-day MA support$",
     "中期上昇トレンド＋20日線サポート", "中期上行趋势＋20日均线支撑"),
    (r"^Aligned MAs but 60-day MA not rising$",
     "順配列だが60日線は上向きに非ず", "均线多头排列，但60日均线未上行"),
    (r"^Above 20-day MA \(mixed slope\)$",
     "20日線上方（傾きは混在）", "位于20日均线上方（均线斜率不一）"),
    (r"^Bearish alignment \(price<20-day<60-day<120-day\)$",
     "逆配列（株価<20日線<60日線<120日線）", "空头排列（股价<20日<60日<120日均线）"),
    (r"^Bearish alignment \(price<20-day<60-day\)$",
     "逆配列（株価<20日線<60日線）", "空头排列（股价<20日<60日均线）"),
    (r"^Mixed moving-average structure$", "移動平均線の構成は混在", "均线结构不一"),
    (r"^Mixed / bearish MA structure$", "移動平均線は混在・逆配列", "均线结构不一/空头排列"),
    # --- 볼린저 ---
    (r"^Not available \(insufficient data\) → neutral$",
     "バンド未算出（データ不足）→ 中立", "无法计算布林带（数据不足）→ 中性"),
    (r"^Above midline, upper band expanding$", "中心線の上＋上バンド拡大", "位于中轨上方＋上轨扩张"),
    (r"^Lower-band bounce with bullish candle and volume$",
     "下バンド反発＋陽線・出来高伴う", "下轨支撑后收阳线且放量"),
    (r"^Above midline \(no expansion\)$", "中心線の上（拡大なし）", "位于中轨上方（未扩张）"),
    (r"^Below lower band, bearish candle continues$", "下バンド割れ、陰線継続", "跌破下轨后阴线延续"),
    (r"^Below midline, above lower band$", "中心線の下・下バンドの上", "中轨下方、下轨上方"),
    # --- 상대강도 ---
    (r"^Insufficient history for 10/20-day excess return → neutral \(50%\)$",
     "上場初期のため10・20日相対リターン未算出 → 中立(50%)", "上市初期无法计算10/20日相对收益 → 中性(50%)"),
    (r"^Benchmark index data missing → RS neutral \(50%\)$",
     "ベンチマーク指数の日足欠損 → 相対強度は中立(50%)", "基准指数日线缺失 → 相对强度中性(50%)"),
    (r"^Underlying index falling, inverse product rising \(direction match\)$",
     "基礎指数下落中にインバース上昇（方向一致）", "基础指数下跌时反向ETF上涨（方向一致）"),
    (r"^Outperforming the inverted benchmark by \+3%p or more$",
     "基礎指数の逆方向比 +3%p以上のアウトパフォーム", "较反向基准超额 +3%p 以上"),
    (r"^Underperforming the inverted benchmark$", "基礎指数の逆方向比で劣後", "相对反向基准走弱"),
    (r"^In line with the inverted benchmark \(±2%p\)$",
     "基礎指数の逆方向と±2%p同調", "与反向基准同步（±2%p以内）"),
    (r"^Rising while the index falls$", "指数下落中に株価上昇", "指数下跌时个股上涨"),
    (r"^Outperforming the index by \+3%p or more$", "+3%p以上のアウトパフォーム", "超额收益 +3%p 以上"),
    (r"^Falling more than the index$", "指数より下げが大きい", "跌幅大于指数"),
    (r"^In line with the index \(±2%p\)$", "±2%p同調", "与指数同步（±2%p以内）"),
    (r"^Surged \+([\d.]+)% today without prior-day confirmation → RS capped at (\d+)$",
     "本日 +{1}%急騰（前日比のアウトパフォーム未確認）→ 相対強度 {2}点が上限",
     "当日大涨 +{1}%（未确认昨日超额表现）→ 相对强度上限 {2} 分"),
    # --- 수급·거래대금 ---
    (r"^Turnover surge, bullish candle$", "売買代金急増＋陽線", "成交额激增且收阳线"),
    (r"^Turnover surge, bearish candle \(distribution\)$",
     "売買代金急増＋陰線（売り圧力）", "成交额激增且收阴线（抛压涌出）"),
    (r"^Turnover above average$", "売買代金は平均超", "成交额高于均值"),
    (r"^Normal turnover$", "売買代金は平常", "成交额一般"),
    (r"^Turnover drying up \(low interest\)$", "売買代金急減（関心低下）", "成交额骤降（关注度降低）"),
    (r"^Turnover trend unavailable \(new listing\) → neutral$",
     "売買代金トレンド未算出（上場初期）→ 中立", "成交额趋势无法计算（新上市）→ 中性"),
    (r"^5-day turnover ([\d.]+)% of 20-day average — inflow$",
     "5日売買代金は20日平均比 {1}% — 資金流入", "5日成交额为20日均值的 {1}% — 资金流入"),
    (r"^5-day turnover ([\d.]+)% of 20-day average — mild inflow$",
     "5日売買代金は20日平均比 {1}% — 緩やかな流入", "5日成交额为20日均值的 {1}% — 温和流入"),
    (r"^5-day turnover ([\d.]+)% of 20-day average — neutral$",
     "5日売買代金は20日平均比 {1}% — 中立", "5日成交额为20日均值的 {1}% — 中性"),
    (r"^5-day turnover ([\d.]+)% of 20-day average — outflow$",
     "5日売買代金は20日平均比 {1}% — 資金流出", "5日成交额为20日均值的 {1}% — 资金流出"),
    (r"^Institutional & foreign net buying on (\d+) of 5 days$",
     "外国人・機関の同時純買い {1}日", "外资与机构同步净买入 {1} 日"),
    (r"^Net buying on (\d+) of 5 days \(both (\d+)\)$",
     "純買い {1}日（同時 {2}日）", "净买入 {1} 日（同步 {2} 日）"),
    (r"^Net selling dominates$", "純売り優勢", "净卖出占优"),
    (r"^Volume surge, bullish candle$", "出来高急増＋陽線", "成交量激增且收阳线"),
    (r"^Volume surge, bearish candle \(selling\)$", "出来高急増＋陰線（投げ売り）", "成交量激增且收阴线（抛售）"),
    (r"^Normal volume$", "平常の出来高", "成交量一般"),
    (r"^Volume drying up$", "出来高急減", "成交量骤降"),
    # --- 모멘텀 ---
    (r"^RSI unavailable \(insufficient data\) → neutral$",
     "RSI未算出（データ不足）→ 中立", "RSI无法计算（数据不足）→ 中性"),
    (r"^RSI 50–68 healthy zone$", "RSI 50〜68 健全ゾーン", "RSI 50–68 健康区间"),
    (r"^RSI 75\+ overheated$", "RSI 75以上 過熱", "RSI 75以上 超买"),
    (r"^RSI 69–74$", "RSI 69〜74", "RSI 69–74"),
    (r"^RSI 35–49$", "RSI 35〜49", "RSI 35–49"),
    (r"^Rebound off RSI ≤30$", "RSI 30以下の反発", "RSI 30以下企稳反弹"),
    (r"^RSI 30–35 weak$", "RSI 30〜35 弱含み", "RSI 30–35 偏弱"),
    (r"^RSI ≤30 oversold persists$", "RSI 30以下の売られ過ぎ継続", "RSI 30以下超卖持续"),
    (r"^Surged \+([\d.]+)% today → momentum capped at (\d+)$",
     "本日+{1}%急騰 → モメンタム上限 {2}", "当日大涨 +{1}% → 动量上限 {2}"),
    (r"^ATR\(14\) ([\d.]+)% high volatility → momentum capped at (\d+)$",
     "ATR(14) {1}% 高ボラティリティ → モメンタム上限 {2}", "ATR(14) {1}% 高波动 → 动量上限 {2}"),
    # --- 가치 ---
    (r"^Neutral \(loss-making / not available\)$", "赤字・未算出のため中立", "亏损/未计算 中性"),
    (r"^Neutral \(loss-making / P/E n/a\)$", "赤字・PER未算出のため中立", "亏损/PER不适用 中性"),
    (r"^Neutral \(no comparison data\)$", "比較データなしのため中立", "无对比数据 中性"),
    (r"^Undervalued$", "割安", "低估"),
    (r"^Overvalued$", "割高", "高估"),
    (r"^Fair$", "妥当", "合理"),
    (r"^ETF — index/basket indicators, not company earnings$",
     "ETF — 個別企業の業績ではなく指数・バスケット指標基準", "ETF — 以指数/篮子指标为准，非个股业绩"),
    # --- 게이트(notes) ---
    (r"^S gate not met \(score 88\+, RS 20\+, trend 20\+, bullish alignment\) → capped at A$",
     "Sゲート未達（総合88+・相対強度20+・トレンド20+・順配列）→ 上限A",
     "未满足S级门槛（总分88+、相对强度20+、趋势20+、多头排列）→ 最高A"),
    (r"^S gate not met \(score 88\+, RS 24\+, trend 24\+, bullish alignment\) → capped at A$",
     "Sゲート未達（総合88+・相対強度24+・トレンド24+・順配列）→ 上限A",
     "未满足S级门槛（总分88+、相对强度24+、趋势24+、多头排列）→ 最高A"),
    (r"^Relative strength 0 → capped at B$", "相対強度0点 → 上限B", "相对强度0分 → 最高B"),
    (r"^Relative strength ≤(\d+) → capped at A$", "相対強度{1}点以下 → 上限A", "相对强度≤{1}分 → 最高A"),
    (r"^Bearish alignment with falling 60/120-day MAs → capped at A$",
     "60・120日線下落の逆配列 → 上限A", "60/120日均线下跌空头排列 → 最高A"),
    (r"^Touched lower Bollinger band without bullish reversal → capped at B$",
     "ボリンジャー下バンドタッチ後も陽線転換なし → 上限B", "触及布林带下轨后未收阳线 → 最高B"),
    (r"^Leveraged/inverse ETF → capped at grade B$",
     "レバレッジ・インバースETF → 上限B評価", "杠杆/反向ETF → 最高B级"),
    (r"^Bullish alignment not met → capped at B$",
     "順配列未達 → 上限B", "未满足多头排列 → 最高B"),
    (r"^Surged \+([\d.]+)% today → capped at ([SABC])$",
     "本日+{1}%急騰 → 上限{2}", "当日大涨 +{1}% → 最高{2}"),
    (r"^Initial risk/reward ([\d.]+) < ([\d.]+) → downgraded one step \(([SABC])→([SABC])\)$",
     "一次リスクリワード {1} < {2} → 1段階格下げ（{3}→{4}）", "初次盈亏比 {1} < {2} → 下调一档（{3}→{4}）"),
    (r"^New listing: missing long-term indicators converted from available short-term data or treated as neutral \(50%\)$",
     "新規上場：欠損した長期指標は利用可能な短期指標で換算、または中立（50%水準）として処理",
     "新上市：缺失的长期指标按可用短期指标折算，或按中性（50%水平）处理"),
    # --- 안내(notices) ---
    (r"^Daily-reset product: volatility decay \(daily compounding\) risk — may be unsuitable for long-term holding$",
     "毎日リセット型商品：ボラティリティ減衰（複利・日割り）リスクがあり、長期保有に不向きな場合あり",
     "每日重置型产品：存在波动损耗（复利/按日）风险，可能不适合长期持有"),
    (r"^Downside reference cap applied: downside reference line limited to ([\d.]+)% below the support average$",
     "下値参考の上限を適用：下値参考ラインはサポート平均比 {1}%を超えないよう制限",
     "已适用下行参考上限：下行参考线限制在支撑均值下方 {1}% 以内"),
    (r"^Reference lines based on index/basket indicators, not individual company earnings$",
     "個別企業の業績ではなく指数・バスケット指標に基づく参考ライン", "参考线基于指数/篮子指标，而非个股业绩"),
    (r"^Limited history: (\d+) trading days since listing — 60/120-day MAs unavailable$",
     "上場初期データのため一部長期指標の算出に制限（上場後 {1}取引日 — 60・120日線未算出）",
     "上市初期数据，部分长期指标受限（上市后 {1} 个交易日 — 未计算60/120日均线）"),
    (r"^Limited history: (\d+) trading days since listing — 120-day MA unavailable$",
     "上場初期データのため一部長期指標の算出に制限（上場後 {1}取引日 — 120日線未算出）",
     "上市初期数据，部分长期指标受限（上市后 {1} 个交易日 — 未计算120日均线）"),
    # --- 참고 가격대 산출 근거 ---
    (r"^Near 20-day MA / Bollinger midline$", "20日線・ボリンジャー中心線付近", "20日均线/布林中轨附近"),
    (r"^Near 20-day low / lower Bollinger band$", "直近20日安値・下バンド付近", "20日低点/布林下轨附近"),
    (r"^([\d.]+)R upper reference$", "{1}R上値参考", "{1}R上方参考"),
    (r"^60-day high$", "60日高値基準", "60日高点基准"),
    (r"^Upper Bollinger band$", "ボリンジャー上バンド基準", "布林上轨基准"),
    (r"^Bollinger midline$", "ボリンジャー中心線基準", "布林中轨基准"),
    (r"^60-day MA$", "60日線基準", "60日均线基准"),
    (r"^Min \+([\d.]+)% upper reference$", "最低+{1}%上値参考", "最低+{1}%上方参考"),
    # --- 가치 비교 라벨 ---
    (r"^P/E / P/B not applied \(ETF\)$", "個別株PER/PBR非適用（ETF）", "个股PER/PBR不适用（ETF）"),
    (r"^Initial risk/reward ([\d.]+) < ([\d.]+) — grade capped at B, so B is kept \(no cascade downgrade\)$",
     "一次リスクリワード {1} < {2} — 評価上限（B）適用銘柄のためB維持（連鎖格下げなし）",
     "初次盈亏比 {1} < {2} — 已适用等级上限(B)的标的，维持B（不连锁降档）"),
    # --- v8 TrendFlow ---
    (r"^Below 200-day MA and 30–60% position in the 250-day range → −8 penalty$",
     "200日線の下＋250日レンジ内30〜60%の位置 → −8ペナルティ", "200日均线下方且250日区间内位置30~60% → −8分罚分"),
    (r"^New listing: missing long-term features are treated as neutral \(0\)$",
     "新規上場：欠損した長期ファクターは中立（0）として処理", "新上市：缺失的长期因子按中性（0）处理"),
    (r"^Above 200-day MA$", "200日線の上", "200日均线上方"),
    (r"^Below 200-day MA$", "200日線の下", "200日均线下方"),
    (r"^50-day MA > 200-day MA$", "50日線 > 200日線", "50日均线 > 200日均线"),
    (r"^50-day MA < 200-day MA$", "50日線 < 200日線", "50日均线 < 200日均线"),
    (r"^Position in 250-day range ([\d.]+)%$", "250日高安レンジ内の位置 {1}%", "250日高低区间内位置 {1}%"),
    (r"^250-day range unavailable \(short history\)$", "250日レンジ未算出（上場初期）", "250日区间无法计算（上市初期）"),
    (r"^\+10% upper reference from close$", "終値比 +10% 上値参考", "较收盘价 +10% 上方参考"),
]

_COMPILED = [(re.compile(p), ja, zh) for p, ja, zh in RULES]


def _fill(tpl, groups):
    out = tpl
    for i, g in enumerate(groups, 1):
        out = out.replace("{%d}" % i, g)
    return out


def tr(text):
    """영어 원문 1개를 (ja, zh) 로 변환. 매칭 규칙이 없으면 (None, None)."""
    if not text:
        return "", ""
    s = str(text).strip()
    SURGE_SUF = " (first-day surge — needs 2-day confirmation)"
    if s.endswith(SURGE_SUF):
        base = s[:-len(SURGE_SUF)]
        bja, bzh = tr(base)
        if bja is None:
            bja, bzh = base, base
        return bja + "（急騰1日目 — 2日継続の確認が必要）", bzh + "（首日大涨 — 需确认2日延续）"
    # " · " 로 연결된 복합 문구는 조각별로 변환해 다시 잇는다.
    if " · " in s:
        parts = s.split(" · ")
        jas, zhs, matched = [], [], 0
        for p in parts:
            ja, zh = tr(p)
            if ja is not None:
                matched += 1
                jas.append(ja)
                zhs.append(zh)
            else:
                jas.append(p)
                zhs.append(p)
        if matched:
            return " · ".join(jas), " · ".join(zhs)
        return None, None
    for rx, ja, zh in _COMPILED:
        m = rx.match(s)
        if m:
            g = m.groups()
            return _fill(ja, g), _fill(zh, g)
    return None, None


def tr_fallback(text):
    """규칙에 없으면 원문(영어)을 그대로 돌려준다(누락 방지)."""
    ja, zh = tr(text)
    if ja is None:
        return text, text
    return ja, zh


def tr_list(items):
    ja, zh = [], []
    for it in items or []:
        a, b = tr_fallback(it)
        ja.append(a)
        zh.append(b)
    return ja, zh


REGION_LABEL = {
    "US": ("米国", "美国"),
    "JP": ("日本", "日本"),
    "HK": ("香港・中国", "香港/中国"),
    "KR": ("韓国", "韩国"),
}


def peer_label_tr(en_label, ko_label, region):
    """가치 축 비교 기준 라벨(영/한) → (ja, zh)."""
    if not en_label and not ko_label:
        return "", ""
    rj, rz = REGION_LABEL.get(region, ("", ""))
    en = en_label or ""
    m = re.match(r"^(.+) sector average \((\d+) stocks\)$", en)
    if m:
        sec = m.group(1)
        return f"{SECTOR_JA.get(sec, sec)}セクター（{m.group(2)}銘柄）平均", f"{SECTOR_ZH.get(sec, sec)}板块（{m.group(2)}只）平均"
    m = re.match(r"^(.+) universe average \(single-stock sector\)$", en)
    if m:
        return f"{rj}銘柄全体の平均（セクター構成1銘柄）", f"{rz}股票全体平均（板块仅1只）"
    m = re.match(r"^(.+) universe average$", en)
    if m:
        return f"{rj}銘柄全体の平均", f"{rz}股票全体平均"
    m = re.match(r"^(.+) 업종 평균\(시총 상위 15종목\)$", ko_label or "")
    if m:
        ind = m.group(1)
        return f"{KR_INDUSTRY_JA.get(ind, ind)}業種平均（時価総額上位15銘柄）", f"{KR_INDUSTRY_ZH.get(ind, ind)}行业平均（市值前15只）"
    if en == "P/E / P/B not applied (ETF)":
        return "個別株PER/PBR非適用（ETF）", "个股PER/PBR不适用（ETF）"
    ja, zh = tr(en)
    if ja is not None:
        return ja, zh
    return (en or ko_label or ""), (en or ko_label or "")


def translate_scored(scored):
    """scored(scoring.score_market 결과)에서 ja/zh 대응 문구를 뽑아 dict 로 반환."""
    det = scored["details"]
    out = {}
    out["structure_state_ja"], out["structure_state_zh"] = tr_fallback(det["trend"].get("structure_state_en"))
    out["bollinger_state_ja"], out["bollinger_state_zh"] = tr_fallback(det["trend"].get("bollinger_state_en"))
    out["rs_state_ja"], out["rs_state_zh"] = tr_fallback(det["rs"].get("state_en"))
    out["rs_note_ja"], out["rs_note_zh"] = tr_fallback(det["rs"].get("note_en")) if det["rs"].get("note_en") else ("", "")
    fl = det["flow"]
    out["supply_state_ja"], out["supply_state_zh"] = (tr_fallback(fl.get("supply_state_en")) if fl.get("supply_state_en") else ("", ""))
    out["volume_state_ja"], out["volume_state_zh"] = tr_fallback(fl.get("volume_state_en"))
    out["tv_state_ja"], out["tv_state_zh"] = (tr_fallback(fl.get("tv_state_en")) if fl.get("tv_state_en") else ("", ""))
    mo = det["momentum"]
    out["momentum_state_ja"], out["momentum_state_zh"] = tr_fallback(mo.get("state_en"))
    out["momentum_note_ja"], out["momentum_note_zh"] = tr_fallback(mo.get("note_en")) if mo.get("note_en") else ("", "")
    va = det["value"]
    out["value_state_ja"], out["value_state_zh"] = tr_fallback(va.get("state_en"))
    out["notes_ja"], out["notes_zh"] = tr_list(scored.get("notes_en"))
    out["notices_ja"], out["notices_zh"] = tr_list(scored.get("notices_en"))
    lv = scored["levels"]
    out["support_basis_ja"], out["support_basis_zh"] = tr_fallback(lv.get("support_basis_en"))
    out["resistance_basis_ja"], out["resistance_basis_zh"] = tr_fallback(lv.get("resistance_basis_en"))
    return out
