"""점점 소개 페이지를 만든다: 언어별 index.html, 한 해 그림(img/canvas-*.svg · year-*.svg), 글자만 뽑은 글꼴(fonts/).
문구를 고칠 때는 아래 TEXT만 고치고 다시 돌린다. 만들어진 index.html은 손으로 고치지 않는다.

    pip install fonttools brotli
    python3 dotbydot/_landing.py

앱 저장소가 이 저장소 옆(../dot-by-dot)에 있고 pnpm install이 되어 있어야 한다(글꼴). 사업자 정보는 이용약관(terms/)에서 읽는다.
"""
import json
import math
import calendar
import random
import re
import shutil
from pathlib import Path

from fontTools import subset

here = Path(__file__).parent
google = here.parent.parent / "dot-by-dot" / "node_modules" / "@expo-google-fonts"
SITE = "https://millionaireuncle.github.io/dotbydot/"
MAIL = "millionaireuncle720@gmail.com"

# 앱 기본 테마의 8색(design/themes/doto/theme.json). 순서도 같다
COLORS = ["#F290A3", "#D09563", "#F39468", "#F4CB5D", "#AABE64", "#68BCAB", "#88B6EA", "#AD93D8"]
PINK, ACORN, PERSIMMON, GINKGO, MOSS, STREAM, SKY, GRAPE = range(8)
# 장면(2 ~ 8번째 화면)의 바탕색 = 위쪽 진행 점: 분홍 · 하늘 · 주황 · 남 · 노랑 · 보라 · 연두. 맺음은 흰 바탕이고 점이 없다. 남색만 테마에 없는 색
SCENES = [COLORS[i] for i in (PINK, SKY, PERSIMMON)] + ["#4659B8"] + [COLORS[i] for i in (GINKGO, GRAPE, MOSS)]
# 스토어 버튼: 아이콘과 이름만 적는다(4개 언어 같음). 앱이 나오기 전에는 두 주소 모두 열리지 않는다
STORES = """<p class="stores">
      <a href="https://play.google.com/store/apps/details?id=io.dotbydot.app"><svg viewBox="51 32 324 324" aria-hidden="true"><path fill="#4285f4" d="M70 62 205 195 70 327q-2-5-2-11V73q0-6 2-11z" /><path fill="#34a853" d="M70 62a37 37 0 0 1 54-24l150 88-69 69z" /><path fill="#fbbc04" d="m274 126 66 37a37 37 0 0 1 0 64l-66 37-69-69z" /><path fill="#ea4335" d="M274 264 124 351a37 37 0 0 1-54-24l135-132z" /></svg>Google Play</a>
      <a href="https://apps.apple.com/app/id6851195920"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701" /></svg>App Store</a>
    </p>"""
# 기분의 다섯 아이템(최고 … 최악)의 색. 표정 그림 face-1 … 5와 짝
MOOD = [GINKGO, MOSS, SKY, GRAPE, ACORN]
# 2026년 12월(화요일 시작) 1 ~ 28일의 기분. 스토어 사진 · 위젯 그림과 같다
DECEMBER = [1, 1, 4, 4, 2, 4, 1, 4, 5, 3, 5, 3, 3, 3, 1, 1, 1, 1, 4, 4, 4, 2, 2, 1, 1, 2, 2, 1]
# 온보딩 하트(앱 src/screens/onboarding-heart.ts)와 줄 색
HEART = ["011000110", "111101111", "111111111", "111111111", "011111110", "001111100", "000111000", "000010000"]
# 캔버스 카드: 템플릿 id(문구의 topics와 같은 순서) → 이모지, 색과 비중
TOPICS = [
    ("😊", {GINKGO: 5, MOSS: 4, SKY: 4, GRAPE: 2, ACORN: 1}),
    ("🌅", {PERSIMMON: 5, GINKGO: 4, PINK: 3, STREAM: 1}),
    ("📚", {STREAM: 5, SKY: 4, MOSS: 3, GRAPE: 1}),
    ("🧹", {GINKGO: 3, SKY: 3, STREAM: 3, PINK: 2, ACORN: 1}),
    ("🎬", {GRAPE: 5, PINK: 4, SKY: 2, PERSIMMON: 1}),
    ("🐶", {ACORN: 5, PERSIMMON: 3, GINKGO: 3, MOSS: 1}),
    ("✏️", {SKY: 6, STREAM: 4, GRAPE: 2, GINKGO: 1}),
    ("🧺", {MOSS: 6, GINKGO: 3, STREAM: 2, PERSIMMON: 1}),
    ("💌", {PINK: 6, PERSIMMON: 3, GRAPE: 2, GINKGO: 1}),
    ("☀️", {GINKGO: 5, SKY: 5, STREAM: 2, GRAPE: 1}),
]

TEXT = {
    "ko": {
        "name": "점점", "title": "점점: 하루 한 칸 감정일기·습관 기록", "language": "한국어",
        "search": "감정일기, 기분 기록, 습관 트래커를 하나로. 하루 한 칸 색으로 채우면 한 해가 그림이 되는 픽셀 다이어리 앱이에요. 통계와 위젯으로 매일 이어 가요.",  # 검색 결과 · 공유 미리보기에만 쓰는 소개(화면에는 없음)
        "alts": (["투 더 문 도토 테마", "산타 도토 테마", "남극 펭귄 도토 테마"], ["오늘 기록 위젯", "연간 캔버스 위젯", "월간 달력 위젯"]),
        "h1": "오늘 하루는<br />어떤 색상인가요?", "lead": "기분도 습관도, 하루 한 칸 <br />색으로 남기는 다이어리",
        "promise": ["하루 한 칸", "점점 일상을", "물들여요"], "spot": "점점",
        "topics": ("무엇이든 담는<br />인생 캔버스", "기분부터 취미까지, 원하는 주제로 만들어요"),
        "names": ["기분", "미라클 모닝", "독서 시간", "집안일", "문화생활", "반려동물", "공부 시간", "나들이", "마음 표현", "날씨"],
        "record": ("하루 한 칸,<br />쉬운 기록", "아이템을 고르고, 한 줄 일기를 더해요"),
        "day": "12월 28일 (월)", "today": "오늘", "moods": ["최고", "좋음", "보통", "별로", "최악"],
        "note": "마음 편히 쉼. 산책하다 본 노을이 예뻤다.", "save": "저장",
        "year": ("한눈에 보는<br />한 달, 한 해", "완성된 캔버스는 이미지로 저장하고 공유해요"),
        "month": "12월", "week": "일월화수목금토",
        "stats": ("통계로 살펴보는<br />하루의 흐름", "캔버스별 통계를 확인하고, 나를 돌아봐요"), "spread": "전체 분포", "weekly": "주별 비율",
        "period": "2026년 12월", "spans": ["주", "월", "연"],
        "tiles": ["기록", "평균", "최장 연속"], "days": "일",
        "themes": ("다양한 테마로 꾸며봐요", "상점에서 더 다양한 테마를 만나 보세요"),
        "looks": ["달로 떠난 도토에게 운명의 상대가!?", "울어도 괜찮아. 모두에게 선물을!", "펭귄 무리에서 도토를 찾아봐요!"],
        "widgets": ("위젯으로<br />간편하게 기록해요", "오늘 기록, 연간 캔버스, 월간 달력을 홈 화면에"),
        "cta": "오늘부터 함께<br />물들이러 가봐요",
        "help": "고객센터", "phone": "전화", "mail": "이메일", "check": "사업자정보확인",
        "links": ["이용약관", "개인정보 처리방침", "계정 삭제", "오픈소스 라이선스", "자주 묻는 질문"], "langs": "언어",
    },
    "en": {
        "name": "Dot by Dot", "title": "Dot by Dot: Year in Pixels", "language": "English",
        "search": "Year in pixels mood tracker, habit tracker and diary. Color one dot a day and see your month and year at a glance, with stats and widgets.",  # 검색 결과 · 공유 미리보기에만 쓰는 소개(화면에는 없음)
        "alts": (["To the Moon Doto theme", "Santa Doto theme", "Antarctic Penguin Doto theme"], ["Today’s record widget", "Year canvas widget", "Month calendar widget"]),
        "h1": "What color is<br />your day today?", "lead": "A year in pixels diary <br />for your moods and habits",
        "promise": ["One dot a day", "slowly color", "your days"], "spot": "slowly",
        "topics": ("A life canvas<br />for anything", "From moods to hobbies, pick any topic"),
        "names": ["Mood", "Miracle Morning", "Reading time", "Chores", "Culture", "Pet care", "Study time", "Outings", "Kindness", "Weather"],
        "record": ("One dot a day,<br />easy to keep", "Pick an item and add a one-line diary"),
        "day": "Mon, Dec 28", "today": "Today", "moods": ["Great", "Good", "Okay", "Meh", "Awful"],
        "note": "Took it easy. Lovely sunset on my walk.", "save": "Save",
        "year": ("Your month and year<br />at a glance", "Save and share your canvas as an image"),
        "month": "Dec", "week": "SMTWTFS",
        "stats": ("See your days<br />in stats", "Check the stats for each canvas and reflect on yourself"), "spread": "Overall", "weekly": "By week",
        "period": "Dec 2026", "spans": ["Week", "Month", "Year"],
        "tiles": ["Recorded", "Average", "Longest streak"], "days": " days",
        "themes": ("Decorate with cute themes", "Find more themes in the shop"),
        "looks": ["Doto’s soulmate, on the moon!?", "It’s okay to cry. Gifts for all!", "Find Doto among the penguins!"],
        "widgets": ("Record quickly<br />with widgets", "Today’s record, your year and the month, on your home screen"),
        "cta": "Let’s start coloring<br />together today",
        "help": "Contact", "phone": "Phone", "mail": "Email", "check": "Verify business (Korean)",
        "links": ["Terms of Use", "Privacy Policy", "Delete account", "Open source licenses", "Help and FAQ"], "langs": "Language",
    },
    "ja": {
        "name": "てんてん", "title": "てんてん：1日1マスの気分日記・習慣記録", "language": "日本語",
        "search": "気分日記も、習慣トラッカーも、ひとこと日記も。1日1マス、色で埋めると1年が絵になる日記アプリです。統計とウィジェットで毎日続けられます。",  # 검색 결과 · 공유 미리보기에만 쓰는 소개(화면에는 없음)
        "alts": (["トゥ・ザ・ムーン ドトのテーマ", "サンタ ドトのテーマ", "南極ペンギン ドトのテーマ"], ["今日の記録ウィジェット", "年間キャンバスのウィジェット", "月間カレンダーのウィジェット"]),
        "h1": "今日はどんな色の<br />一日ですか?", "lead": "気分も習慣も、1日1マス<br />色で残す日記アプリ",
        "promise": ["1日1マス", "少しずつ", "毎日を彩る"], "spot": "少しずつ",
        "topics": ("なんでも残せる<br />人生キャンバス", "気分から趣味まで、好きなことで作れます"),
        "names": ["気分", "朝活", "読書時間", "家事", "カルチャー", "ペット", "勉強時間", "おでかけ", "気持ちを伝える", "天気"],
        "record": ("1日1マス、<br />かんたん記録", "アイテムを選んで、ひとこと日記を添えます"),
        "day": "12月28日(月)", "today": "今日", "moods": ["最高", "いい", "ふつう", "いまいち", "最悪"],
        "note": "のんびり休んだ。散歩中の夕焼けがきれい。", "save": "保存",
        "year": ("ひと月も1年も<br />ひと目で", "完成したキャンバスは、画像で保存して共有できます"),
        "month": "12月", "week": "日月火水木金土",
        "stats": ("統計で見る<br />毎日の流れ", "キャンバスごとの統計を見て、自分を振り返れます"), "spread": "全体の分布", "weekly": "週ごとの割合",
        "period": "2026年12月", "spans": ["週", "月", "年"],
        "tiles": ["記録", "平均", "最長連続"], "days": "日",
        "themes": ("かわいいテーマで飾ろう", "ショップでもっといろんなテーマに出会えます"),
        "looks": ["月へ行ったドトに運命の相手が!?", "泣いても大丈夫。みんなに贈り物!", "ペンギンの中からドトを探そう!"],
        "widgets": ("ウィジェットで<br />すぐに記録", "今日の記録、年間キャンバス、月間カレンダーをホーム画面に"),
        "cta": "今日から一緒に<br />彩りに行きましょう",
        "help": "お問い合わせ", "phone": "電話", "mail": "メール", "check": "事業者情報の確認（韓国語）",
        "links": ["利用規約", "プライバシーポリシー", "アカウント削除", "オープンソースライセンス", "よくある質問"], "langs": "言語",
    },
    "zh-Hant": {
        "name": "點點", "title": "點點：一天一格心情日記・習慣打卡", "language": "繁體中文",
        "search": "心情日記、習慣打卡、情緒紀錄都在這裡。一天塗一格，一整年變成一幅畫的日記 App，還有統計和小工具陪你每天持續。",  # 검색 결과 · 공유 미리보기에만 쓰는 소개(화면에는 없음)
        "alts": (["To the Moon 多多主題", "聖誕老人多多主題", "南極企鵝多多主題"], ["今日紀錄小工具", "年度畫布小工具", "月曆小工具"]),
        "h1": "今天是什麼顏色的<br />一天呢?", "lead": "心情和習慣，一天一格<br />用顏色記錄的日記 App",
        "promise": ["一天一格", "點點為日常", "上色"], "spot": "點點",
        "topics": ("什麼都能記錄的<br />人生畫布", "從心情到興趣，想記錄什麼都可以"),
        "names": ["心情", "奇蹟早晨", "閱讀時間", "家事", "藝文生活", "毛小孩", "學習時間", "出遊", "表達心意", "天氣"],
        "record": ("一天一格，<br />輕鬆記錄", "選好項目，再加上一句話日記"),
        "day": "12月28日週一", "today": "今天", "moods": ["超棒", "不錯", "普通", "不太好", "很糟"],
        "note": "放鬆地休息。散步時看到的晚霞好美。", "save": "儲存",
        "year": ("一個月、一整年，<br />一目瞭然", "完成的畫布可以儲存成圖片並分享"),
        "month": "12月", "week": "日一二三四五六",
        "stats": ("用統計看見<br />每天的變化", "查看每張畫布的統計，回顧自己"), "spread": "整體分布", "weekly": "每週比例",
        "period": "2026年12月", "spans": ["週", "月", "年"],
        "tiles": ["紀錄", "平均", "最長連續"], "days": " 天",
        "themes": ("用可愛的主題來裝飾", "到商店看看更多主題"),
        "looks": ["飛向月球的多多，遇見命定的對象!?", "哭了也沒關係，禮物人人有份!", "在企鵝群裡找出多多吧!"],
        "widgets": ("用小工具<br />快速記錄", "今日紀錄、年度畫布、月曆，都放在主畫面"),
        "cta": "就從今天開始<br />一起去上色吧",
        "help": "聯絡我們", "phone": "電話", "mail": "電子郵件", "check": "查詢業者資訊（韓文）",
        "links": ["使用條款", "隱私權政策", "刪除帳號", "開放原始碼授權", "常見問題"], "langs": "語言",
    },
}
# 고르는 칸의 아래 화살표(앱 ChevronDownIcon)
DOWN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6" /></svg>'
DOCS = ["terms", "privacy", "delete-account", "licenses", "support"]
LOOKS = ["moon", "xmas", "antarctic"]


def mix(a, b, t):
    ca, cb = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(ca, cb))


def app_data(lang, t):
    """검색 엔진이 읽는 앱 정보(schema.org). 화면에는 보이지 않는다"""
    data = {
        "@context": "https://schema.org", "@type": "MobileApplication",
        "name": t["title"], "alternateName": t["name"], "description": t["search"], "inLanguage": lang,
        "url": f"{SITE}{lang}/", "image": f"{SITE}img/icon.png",
        "applicationCategory": "LifestyleApplication", "operatingSystem": "Android, iOS",
        "downloadUrl": re.findall(r'href="(https://[^"]+)"', STORES),
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
        "author": {"@type": "Organization", "name": "millionaireuncle", "url": SITE.replace("dotbydot/", "")},
    }
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def heart():
    stops = [COLORS[i] for i in (PINK, GINKGO, MOSS, SKY, GRAPE)]
    # 앱 온보딩(0-1)과 같은 차례: 하트의 무게중심에서 먼 칸일수록 늦게, 1.2초 안에 다 물든다(칸 하나 0.4초)
    on = [(c, r) for r, row in enumerate(HEART) for c, x in enumerate(row) if x == "1"]
    cx, cy = sum(c for c, _ in on) / len(on), sum(r for _, r in on) / len(on)
    far = max(math.hypot(c - cx, r - cy) for c, r in on)
    out = []
    for r, row in enumerate(HEART):
        p = r / 7 * 4
        k = min(3, int(p))
        color = mix(stops[k], stops[k + 1], p - k)
        # 뾰족한 끝 두 줄은 물드는 중
        alpha = {6: "99", 7: "59"}.get(r, "")
        out += [f'<i style="--x: {c + 2}; --y: {r + 2}; --c: {color}{alpha}; --t: {math.hypot(c - cx, r - cy) / far * 0.8:.2f}s"></i>' for c, x in enumerate(row) if x == "1"]
    return "".join(out)


def dots_svg(path, w, h, r, groups):
    """점 그림. 점은 길이 0인 선의 둥근 끝으로 그려 파일을 작게 한다"""
    paths = "".join(f'<path{style} d="{"".join(f"M{x} {y}h0" for x, y in pts)}"/>' for style, pts in groups if pts)
    empty = "<style>.e{stroke:#e6e2db}</style>"
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke-width="{r}" stroke-linecap="round">{empty}{paths}</svg>\n')


def year_days(weights, seed, blank):
    """2026년의 날마다 색 번호. 같은 색이 며칠씩 이어지고, 군데군데 비어 있다"""
    rnd = random.Random(seed)
    keys, w = list(weights), list(weights.values())
    days, last = {}, keys[0]
    for m in range(1, 13):
        for d in range(1, calendar.monthrange(2026, m)[1] + 1):
            if rnd.random() > 0.3:
                last = rnd.choices(keys, w)[0]
            days[m, d] = None if rnd.random() < blank else last
    return days


def pictures():
    for i, (_, weights) in enumerate(TOPICS, 1):
        days = year_days(weights, i, 0.05)
        # 홈 카드처럼 한 줄에 한 달
        at = lambda k: (k[1] * 10 - 5, k[0] * 10 - 5)
        groups = [(' class="e"', [at(k) for k, c in days.items() if c is None])]
        groups += [(f' stroke="{COLORS[c]}"', [at(k) for k, v in days.items() if v == c]) for c in weights]
        dots_svg(here / f"img/canvas-{i}.svg", 310, 120, 8.4, groups)
    days = year_days(TOPICS[0][1], 1, 0.03)
    days.update({(12, d): MOOD[f - 1] for d, f in enumerate(DECEMBER, 1)})
    days.update({(12, d): None for d in (29, 30, 31)})
    # 연간 화면처럼 한 칸이 한 달
    at = lambda k: (k[0] * 25 - 12.5, k[1] * 12 - 6)
    dots_svg(here / "img/year-empty.svg", 300, 372, 9.6, [(' class="e"', [at(k) for k in days])])
    dots_svg(here / "img/year.svg", 300, 372, 9.6, [(f' stroke="{COLORS[c]}"', [at(k) for k, v in days.items() if v == c]) for c in MOOD])


def business(lang):
    """이용약관의 '사업자 정보' 목록"""
    page = (here / f"terms/{lang}/index.html").read_text(encoding="utf-8")
    block = next(b for b in re.findall(r"<ul>(.*?)</ul>", page, re.S) if "303-23-63562" in b)
    return re.findall(r"<li>(.*?)</li>", block, re.S)


def text(parts):
    h, sub = parts
    return f'<div class="t">\n        <h2>{h}</h2>\n        <p class="sub">{sub}</p>\n      </div>'


def promise(lines, spot):
    """다짐: 낱말마다 또렷해지는 차례(--s). spot은 원이 커지기 시작하는 낱말"""
    words = [line.split(" ") for line in lines]
    n, i, rows = sum(map(len, words)), 0, []
    for line in words:
        out = []
        for word in line:
            s = f'style="--s: {i / n * 0.46:.2f}"'
            # 띄어 쓰지 않는 언어는 낱말 뒤가 붙어 있다
            rest = word[len(spot):] if word.startswith(spot) else word
            first = f'<span class="spot" {s}>{spot}</span>' if word.startswith(spot) else ""
            out.append(first + (f"<span {s}>{rest}</span>" if rest else ""))
            i += 1
        rows.append(" ".join(out))
    return "<br />".join(rows)


def page(lang):
    t = TEXT[lang]
    alternates = "\n".join(f'  <link rel="alternate" hreflang="{x}" href="{SITE}{x}/" />' for x in TEXT)
    langs = "\n".join(
        f'      <li><a href="../{x}/" lang="{x}"{" aria-current=" + chr(34) + "page" + chr(34) if x == lang else ""}>{TEXT[x]["language"]}</a></li>' for x in TEXT
    )
    lines = promise(t["promise"], t["spot"])
    # 상호는 한국어 페이지에서만 한글로(사업자 등록 표기)
    company = "밀리어네어 엉클" if lang == "ko" else "millionaireuncle"
    cards = [f'<div class="card mini"><p>{e} {name}</p><img src="../img/canvas-{i}.svg" width="310" height="120" alt="" /></div>' for i, ((e, _), name) in enumerate(zip(TOPICS, t["names"]), 1)]
    rows = "\n        ".join(f'<div class="row">{"".join(r)}</div>' for r in (cards[:5] + cards[:2], cards[5:] + cards[5:7]))
    faces = "".join(f'<li class="f{i}"><img src="../img/face-{i}.svg" width="640" height="600" alt="" />{m}</li>' for i, m in enumerate(t["moods"], 1))
    cal = "".join(f"<li>{w}</li>" for w in t["week"]) + "<li></li><li></li>"
    for d in range(1, 32):
        img = f'<img src="../img/face-{DECEMBER[d - 1]}.svg" width="640" height="600" alt="" />' if d <= 28 else ""
        cal += f'<li>{d}<div class="in" style="--i: {d}">{img}</div></li>'
    share = "".join(f'<i style="--v: {DECEMBER.count(k) / 28 * 100:.2f}%; --c: {COLORS[MOOD[k - 1]]}"></i>' for k in range(1, 6))
    # 통계 타일(앱 src/domain/stats.ts와 같은 계산): 기록한 날 / 지난 날, 평균에 가장 가까운 아이템(반은 좋은 쪽), 최장 연속(28일을 모두 기록)
    n, unit = len(DECEMBER), f'<small>{{}}{t["days"]}</small>'
    average = t["moods"][5 - math.floor(sum(6 - k for k in DECEMBER) / n + 0.5)]
    values = (f'{n}{unit.format(f" / {n}")}', average, f'{n}{unit.format("")}')
    tiles = "".join(f'<li class="card" style="--i: {i}">{name}<b>{v}</b></li>' for i, (name, v) in enumerate(zip(t["tiles"], values)))
    # 기간 이름 · 주월연(월을 고른 모습) · 캔버스 선택: 앱 통계 화면의 위쪽 두 줄(src/screens/stats-picker-row.tsx)
    spans = "".join(f'<li{" class=" + chr(34) + "on" + chr(34) if i == 1 else ""}>{x}</li>' for i, x in enumerate(t["spans"]))
    weeks = ""
    for i, (a, b) in enumerate([(1, 5), (6, 12), (13, 19), (20, 26), (27, 31)]):
        part = DECEMBER[a - 1:b]
        # 가장 좋은 기분이 아래
        fill = "".join(f'<i style="--v: {part.count(k) / len(part) * 100:.2f}%; --c: {COLORS[MOOD[k - 1]]}"></i>' for k in range(5, 0, -1) if k in part)
        weeks += f'<div><div class="bar" style="--i: {i}"><div>{fill}</div></div>{a}–{b}</div>'
    looks = ""
    for i, (k, line, alt) in enumerate(zip(LOOKS, t["looks"], t["alts"][0])):
        who = "".join(f'<img src="../img/{k}-{f}.webp" width="240" height="240" alt="" loading="lazy" style="--i: {f}" />' for f in range(1, 6))
        looks += f"""
      <div class="look l{i}">
        <picture>
          <source srcset="../img/{k}-tall.webp" media="(max-aspect-ratio: 1)" />
          <img src="../img/{k}-wide.webp" width="1200" height="660" alt="{alt}" loading="lazy" />
        </picture>
        <div class="who"><p class="t-font">{line}</p><div>{who}</div></div>
      </div>"""
    _, owner, address, _, number, report, _ = business(lang)
    report = report.replace("2024-서울마포-3096", "<b>2024-서울마포-3096</b>")
    if lang == "ko":
        # 바닥글에서는 짧은 이름으로
        number, owner = number.replace("사업자등록번호", "사업자 등록번호"), owner.replace("대표자", "대표")
    links = "\n        ".join(f'<a href="../{d}/{lang}/">{label}</a>' for d, label in zip(DOCS, t["links"]))
    dots = "".join(f'<i style="--c: {c}"></i>' for c in SCENES)
    tel = "010-6216-2352" if lang == "ko" else "+82-10-6216-2352"
    c = [f"--c: {x}" for x in SCENES]
    return f"""<!doctype html>
<html lang="{lang}">
<!-- dotbydot/_landing.py가 만든 파일이다. 여기서 고치지 않는다 -->
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{t["title"]}</title>
  <meta name="description" content="{t["search"]}" />
  <meta name="theme-color" content="#ffffff" />
  <link rel="canonical" href="{SITE}{lang}/" />
{alternates}
  <link rel="alternate" hreflang="x-default" href="{SITE}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{t["title"]}" />
  <meta property="og:description" content="{t["search"]}" />
  <meta property="og:url" content="{SITE}{lang}/" />
  <meta property="og:image" content="{SITE}img/{lang}/og.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <script type="application/ld+json">{app_data(lang, t)}</script>
  <link rel="icon" href="../img/icon.png" />
  <link rel="apple-touch-icon" href="../img/icon.png" />
  <link rel="stylesheet" href="../landing.css" />
  <script src="../landing.js" defer></script>
</head>
<body>
<nav class="nav">
  <a class="brand" href="./"><img src="../img/logo.svg" width="966" height="463" alt="" />{t["name"]}</a>
  <div class="dots" aria-hidden="true">{dots}</div>
  <details class="lang">
    <summary aria-label="{t["langs"]}: {t["language"]}">{t["language"]}</summary>
    <ul>
{langs}
    </ul>
  </details>
</nav>

<header class="scene hero" style="--len: 2.5">
  <div class="pin">
    <div class="panel"></div>
    <div class="heart" aria-hidden="true">{heart()}</div>
    <div class="words">
      <h1>{t["h1"]}</h1>
      <p class="lead">{t["lead"]}</p>
      {STORES}
    </div>
  </div>
</header>

<main>
  <section class="scene cells" style="--len: 3; {c[0]}">
    <div class="pin"><h2>{lines}</h2></div>
  </section>

  <section class="scene topics" style="--len: 2.2; {c[1]}">
    <div class="pin">
      {text(t["topics"])}
      <div class="v" aria-hidden="true">
        {rows}
      </div>
    </div>
  </section>

  <section class="scene record" style="--len: 3; {c[2]}" data-steps="7">
    <div class="pin">
      {text(t["record"])}
      <div class="v" aria-hidden="true">
        <div class="card sheet">
          <p class="day">{t["day"]}<span>{t["today"]}</span></p>
          <ul class="faces">{faces}</ul>
          <p class="note"><span>{t["note"]}</span></p>
          <span class="save">{t["save"]}</span>
        </div>
      </div>
    </div>
  </section>

  <section class="scene year" style="--len: 3; {c[3]}">
    <div class="pin">
      {text(t["year"])}
      <div class="v" aria-hidden="true">
        <div class="duo">
          <div class="card cal"><header>😊 {t["names"][0]}<span>{t["month"]}</span></header><ol>{cal}</ol></div>
          <div class="card months"><header>😊 {t["names"][0]}<span>2026</span></header><div class="fill"><img src="../img/year-empty.svg" width="300" height="372" alt="" /><img src="../img/year.svg" width="300" height="372" alt="" /></div></div>
        </div>
      </div>
    </div>
  </section>

  <section class="scene stats" style="--len: 2; {c[4]}">
    <div class="pin">
      {text(t["stats"])}
      <div class="v" aria-hidden="true">
        <div class="pick"><p>{t["period"]}{DOWN}</p><ul>{spans}</ul></div>
        <p class="card which">😊 {t["names"][0]}{DOWN}</p>
        <ul class="tiles">{tiles}</ul>
        <div class="card chart">
          <p>{t["spread"]}</p>
          <div class="part">{share}</div>
        </div>
        <div class="card chart">
          <p>{t["weekly"]}</p>
          <div class="weeks">{weeks}</div>
        </div>
      </div>
    </div>
  </section>

  <section class="scene themes" style="--len: 3.4; {c[5]}" data-steps="3">
    <div class="pin">{looks}
      {text(t["themes"])}
    </div>
  </section>

  <section class="scene widgets" style="{c[6]}">
    <div class="pin">
      {text(t["widgets"])}
      <div class="v">
        <div class="wid">
          <img src="../img/{lang}/widget-today.webp" width="976" height="462" alt="{t["alts"][1][0]}" loading="lazy" />
          <img src="../img/{lang}/widget-year.webp" width="976" height="462" alt="{t["alts"][1][1]}" loading="lazy" />
          <img class="big" src="../img/{lang}/widget-month.webp" width="976" height="1023" alt="{t["alts"][1][2]}" loading="lazy" />
        </div>
      </div>
    </div>
  </section>

  <section class="scene cta" style="--c: #fff; --tint: 100%">
    <img class="doto" src="../img/doto.svg" width="800" height="800" alt="" />
    <h2>{t["cta"]}</h2>
    {STORES}
  </section>
</main>

<footer class="foot">
  <div>
    <h3>{t["help"]}</h3>
    <p>{t["phone"]}: <a href="tel:+821062162352">{tel}</a><br />{t["mail"]}: <a href="mailto:{MAIL}">{MAIL}</a></p>
  </div>
  <div>
    <h3>{company}</h3>
    <div class="biz">
      <p><span>{number}</span><span>{owner}</span></p>
      <p><span>{report} <a href="https://www.ftc.go.kr/bizCommPop.do?wrkr_no=3032363562" rel="noopener">{t["check"]}</a></span></p>
      <p><span>{re.split("[:：]", address, maxsplit=1)[1].strip()}</span></p>
    </div>
    <nav class="links">
        {links}
    </nav>
    <p class="copy">© {company}. All rights reserved.</p>
  </div>
</footer>
</body>
</html>
"""


def fonts(pages):
    out = here / "fonts"
    out.mkdir(exist_ok=True)
    strip = lambda s: set(re.sub(r"<[^>]+>", "", re.sub(r"<head>.*?</head>", "", s, flags=re.S)))
    files = {
        "title-kr": ("jua/400Regular/Jua_400Regular.ttf", ("ko", "en")),
        "title-jp": ("m-plus-rounded-1c/800ExtraBold/MPLUSRounded1c_800ExtraBold.ttf", ("ja",)),
        "title-tc": ("huninn/400Regular/Huninn_400Regular.ttf", ("zh-Hant",)),
        "body-kr": ("noto-sans-kr/400Regular/NotoSansKR_400Regular.ttf", ("ko", "en")),
        "body-jp": ("noto-sans-jp/400Regular/NotoSansJP_400Regular.ttf", ("ja",)),
        "body-tc": ("noto-sans-tc/400Regular/NotoSansTC_400Regular.ttf", ("zh-Hant",)),
    }
    for name, (src, langs) in files.items():
        chars = set().union(*(strip(pages[x]) for x in langs)) - {"\n"}
        subset.main([str(google / src), f"--text={''.join(sorted(chars))}", "--flavor=woff2", "--layout-features=*", f"--output-file={out / name}.woff2"])
        print(f"{name}.woff2 {(out / f'{name}.woff2').stat().st_size // 1024}KB")
        family = src.split("/")[0]
        shutil.copy(google / family / "LICENSE_FONT", out / f"OFL-{family}.txt")


pictures()
pages = {x: page(x) for x in TEXT}
for x, html in pages.items():
    (here / x).mkdir(exist_ok=True)
    (here / x / "index.html").write_text(html, encoding="utf-8")
fonts(pages)
