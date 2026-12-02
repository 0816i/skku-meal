import os
import re
import json
import time
import html
import urllib.request
import urllib.parse
from datetime import datetime

# 7개 주요 학생/교직원 식당 (THE S Lounge 고정메뉴 제외)
RESTAURANTS = [
    # 인문사회과학캠퍼스 (명륜)
    {
        "id": "faculty",
        "campus": "인사캠",
        "campus_full": "인문사회과학캠퍼스 (명륜)",
        "name": "패컬티식당",
        "location": "600주년기념관 6층",
        "hours": "평일 중식 11:30~13:30 (주말·공휴일 휴무)",
        "campus_code": "welfare_11",
        "conspaceCd": "10201030",
        "srResId": "1",
    },
    {
        "id": "eunhaenggol",
        "campus": "인사캠",
        "campus_full": "인문사회과학캠퍼스 (명륜)",
        "name": "은행골식당",
        "location": "600주년기념관 B1층",
        "hours": "평일 08:00~18:30 (주말·공휴일 휴무)",
        "campus_code": "welfare_11",
        "conspaceCd": "10201031",
        "srResId": "2",
    },
    {
        "id": "beopgoeul",
        "campus": "인사캠",
        "campus_full": "인문사회과학캠퍼스 (명륜)",
        "name": "법고을식당",
        "location": "법학관 B2층",
        "hours": "평일 중식 11:00~13:00 (주말·공휴일 휴무)",
        "campus_code": "welfare_11",
        "conspaceCd": "10201034",
        "srResId": "4",
    },
    {
        "id": "geumjandi",
        "campus": "인사캠",
        "campus_full": "인문사회과학캠퍼스 (명륜)",
        "name": "금잔디식당",
        "location": "경영관 B2층",
        "hours": "평일 중식 11:00~14:00 (토 11:00~13:00) · 석식 17:00~18:30 (일·공휴일 휴무)",
        "campus_code": "welfare_11",
        "conspaceCd": "10201033",
        "srResId": "6",
    },
    # 자연과학캠퍼스 (율전)
    {
        "id": "haengdangol",
        "campus": "자과캠",
        "campus_full": "자연과학캠퍼스 (율전)",
        "name": "행단골식당",
        "location": "학생회관 1층",
        "hours": "조식 08:00~09:00 · 중식 11:00~13:30 (방학 11:30~) · 카페 10:30~16:00 (주말·공휴일 휴무)",
        "campus_code": "welfare_11_1",
        "conspaceCd": "20201104",
        "srResId": "3",
    },
    {
        "id": "gusijae",
        "campus": "자과캠",
        "campus_full": "자연과학캠퍼스 (율전)",
        "name": "구시재식당",
        "location": "복지회관 3층",
        "hours": "평일 중식 11:30~13:30 · 석식 17:00~18:30 (주말·공휴일 휴무)",
        "campus_code": "welfare_11_1",
        "conspaceCd": "20201040",
        "srResId": "11",
    },
    {
        "id": "haeoreum",
        "campus": "자과캠",
        "campus_full": "자연과학캠퍼스 (율전)",
        "name": "해오름식당",
        "location": "제2공학관 26동 B1층",
        "hours": "평일 중식 11:00~13:30 · 석식 17:00~18:20 (주말·공휴일 휴무)",
        "campus_code": "welfare_11_1",
        "conspaceCd": "20201251",
        "srResId": "12",
    },
]

MEAL_TYPES = [
    ("B", "조식"),
    ("L", "중식"),
    ("D", "석식"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
}

def clean_text(text: str) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    # Zero-width spaces and irregular unicode spaces
    text = text.replace('\u200b', '').replace('\xa0', ' ')
    # Strip HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    # Strip each line and remove empty lines
    lines = [line.strip() for line in text.splitlines()]
    lines = [l for l in lines if l]
    return "\n".join(lines)

def format_price(raw_price: str) -> str:
    if not raw_price:
        return ""
    raw_price = re.sub(r'^가격\s*:\s*', '', raw_price).strip()
    # Digits only e.g. "6000" -> "6,000원"
    digits = re.sub(r'[^0-9]', '', raw_price)
    if digits and (raw_price == digits or raw_price == f"{digits}원"):
        return f"{int(digits):,}원"
    return raw_price

def format_calories(raw_cal: str) -> str:
    if not raw_cal:
        return ""
    raw_cal = re.sub(r'^칼로리\s*:\s*', '', raw_cal).strip()
    digits = re.sub(r'[^0-9]', '', raw_cal)
    if digits and raw_cal == digits:
        return f"{digits} kcal"
    return raw_cal

def fetch_menu_html(restaurant: dict, category_code: str) -> str:
    url = f"https://www.skku.edu/skku/campus/support/{restaurant['campus_code']}.do"
    params = {
        "mode": "info",
        "conspaceCd": restaurant["conspaceCd"],
        "srResId": restaurant["srResId"],
        "srShowTime": "W",  # 모든 식당에 대해 주간(Weekly) 조회 지원
        "srCategory": category_code,
    }
    full_url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(full_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            return res.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  [경고] {restaurant['name']} ({category_code}) 요청 실패: {e}")
        return ""

def extract_div_blocks(html_text: str, class_name: str) -> list[str]:
    """Extract inner HTML of all <div> elements matching class_name by tracking tag depth."""
    blocks = []
    start_pattern = re.compile(
        rf'<div\b[^>]*\bclass=["\'][^"\']*\b{re.escape(class_name)}\b[^"\']*["\'][^>]*>'
    )
    tag_pattern = re.compile(r'<(/?)div\b[^>]*>')

    for start_m in start_pattern.finditer(html_text):
        content_start = start_m.end()
        depth = 1
        for tag_m in tag_pattern.finditer(html_text, content_start):
            if tag_m.group(1) == '/':
                depth -= 1
                if depth == 0:
                    blocks.append(html_text[content_start:tag_m.start()])
                    break
            else:
                depth += 1

    return blocks

def parse_weekly_html(html_text: str) -> dict:
    if not html_text:
        return {}

    year = datetime.now().year
    range_match = re.search(r'(\d{4})\.\d{2}\.\d{2}\s*~', html_text)
    if range_match:
        year = int(range_match.group(1))

    days_data = {}
    wraps = extract_div_blocks(html_text, "weeListWrap")

    for wrap in wraps:
        tit_m = re.search(r'<div class="weeListTit">(.*?)</div>', wrap, re.DOTALL)
        if not tit_m:
            continue
        tit_raw = tit_m.group(1)
        day_match = re.search(r'([월화수목금토일])\s*\(([0-9]{1,2})\.([0-9]{1,2})\)', tit_raw)
        if day_match:
            day_name = day_match.group(1)
            month = int(day_match.group(2))
            day = int(day_match.group(3))
            date_str = f"{year}-{month:02d}-{day:02d}"
        else:
            date_str = clean_text(tit_raw)
            day_name = ""

        corners = []
        conts = extract_div_blocks(wrap, "weeListCont")

        for cont in conts:
            # 코너명
            h6_m = re.search(r'<h6>(.*?)</h6>', cont, re.DOTALL)
            if not h6_m:
                continue
            corner_name = re.sub(r'<span>.*?</span>', '', h6_m.group(1), flags=re.DOTALL)
            corner_name = clean_text(corner_name)

            # 메뉴 텍스트 (li[0] 내부의 pre)
            pre_m = re.search(r'<pre>(.*?)</pre>', cont, re.DOTALL)
            menu_text = clean_text(pre_m.group(1)) if pre_m else ""

            # 학교 복지포털 주간 식단표 구조:
            # li[0]: 메뉴 (<pre>)
            # li[1]: 가격 (예: 6000, 7500, 5000 또는 공란)
            # li[2]: 칼로리 (예: 850 또는 공란)
            lis = re.findall(r'<li>(.*?)</li>', cont, re.DOTALL)
            
            raw_price = clean_text(lis[1]) if len(lis) > 1 else ""
            price = format_price(raw_price)

            raw_cal = clean_text(lis[2]) if len(lis) > 2 else ""
            calories = format_calories(raw_cal)

            # 만약 li[1]이 비어있지만 메뉴 텍스트에 전체 단일 가격 패턴이 있는 경우 추출 시도
            if not price and menu_text:
                # 예: "천원의아침밥" -> 1,000원
                if "천원의아침밥" in corner_name or "천원의아침밥" in menu_text:
                    price = "1,000원"

            # 의미 있는 내용이 있을 때만 추가
            if menu_text or price:
                corners.append({
                    "corner": corner_name,
                    "menu": menu_text,
                    "price": price,
                    "calories": calories,
                })

        if corners:
            days_data[date_str] = {
                "day_of_week": day_name,
                "corners": corners,
            }

    return days_data

def crawl():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 학식 데이터 크롤링을 시작합니다...")
    result = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "campuses": ["인사캠", "자과캠"],
        "restaurants": []
    }

    for rest in RESTAURANTS:
        print(f"-> {rest['campus_full']} - {rest['name']} 수집 중...")
        rest_entry = {
            "id": rest["id"],
            "campus": rest["campus"],
            "campus_full": rest["campus_full"],
            "name": rest["name"],
            "location": rest["location"],
            "hours": rest["hours"],
            "meals": {}
        }

        for cat_code, cat_name in MEAL_TYPES:
            html_text = fetch_menu_html(rest, cat_code)
            weekly_data = parse_weekly_html(html_text)

            for date_str, day_info in weekly_data.items():
                if date_str not in rest_entry["meals"]:
                    rest_entry["meals"][date_str] = {
                        "date": date_str,
                        "day_of_week": day_info["day_of_week"],
                        "meal_types": {}
                    }
                rest_entry["meals"][date_str]["meal_types"][cat_code] = {
                    "code": cat_code,
                    "name": cat_name,
                    "corners": day_info["corners"]
                }

            time.sleep(0.2)

        result["restaurants"].append(rest_entry)

    os.makedirs("data", exist_ok=True)
    out_path = os.path.join("data", "meals.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 크롤링 완료! 저장 경로: {out_path}")

if __name__ == "__main__":
    crawl()
