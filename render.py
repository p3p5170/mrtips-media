"""Mr-Tips Instagram graphic templates -> PNG (rendered with headless Chrome via Playwright)."""
import base64, sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
LOGO = "data:image/png;base64," + base64.b64encode((ROOT / "assets/logo.png").read_bytes()).decode()

BRAND = {
    "green_dark": "#0E3B2A",
    "green_deep": "#082619",
    "green_logo": "#489948",
    "gold": "#D4A21F",
    "gold_dark": "#A87C0E",
    "cream": "#EEE9E4",
}

BASE_CSS = f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:'Montserrat','Inter',sans-serif; color:{BRAND['cream']};
  background: radial-gradient(120% 80% at 50% 0%, {BRAND['green_dark']} 0%, {BRAND['green_deep']} 70%); }}
.frame {{ position:relative; width:100%; height:100%; padding:72px 72px 64px; display:flex; flex-direction:column; }}
.frame::before {{ content:''; position:absolute; inset:0; pointer-events:none;
  background: repeating-linear-gradient(135deg, rgba(255,255,255,.018) 0 2px, transparent 2px 22px); }}
.top {{ display:flex; align-items:center; justify-content:space-between; }}
.logo {{ width:150px; height:150px; border-radius:50%; background:{BRAND['cream']};
  display:flex; align-items:center; justify-content:center; overflow:hidden; box-shadow:0 0 0 6px {BRAND['gold']}; }}
.logo img {{ width:88%; margin-top:4%; }}
.tag {{ font-weight:800; letter-spacing:.18em; font-size:24px; color:{BRAND['gold']}; text-transform:uppercase;
  border:3px solid {BRAND['gold']}; padding:12px 22px; border-radius:999px; }}
.kicker {{ font-weight:700; letter-spacing:.2em; text-transform:uppercase; color:{BRAND['gold']}; font-size:28px; }}
h1 {{ font-weight:900; text-transform:uppercase; line-height:.95; letter-spacing:-.01em; }}
h1 .en {{ display:block; color:{BRAND['green_logo']}; }}
.gold {{ color:{BRAND['gold']}; }}
.card {{ background:rgba(238,233,228,.06); border:2px solid rgba(212,162,31,.35); border-radius:28px; padding:30px 34px; }}
.row {{ display:flex; align-items:center; justify-content:space-between; gap:24px; }}
.league {{ font-size:22px; letter-spacing:.12em; text-transform:uppercase; color:rgba(238,233,228,.65); font-weight:600; }}
.match {{ font-size:38px; font-weight:800; margin-top:6px; }}
.blur {{ filter:blur(11px); user-select:none; }}
.odds {{ background:{BRAND['gold']}; color:{BRAND['green_deep']}; font-weight:900; font-size:40px; padding:14px 22px; border-radius:18px; min-width:150px; text-align:center; }}
.odds small {{ display:block; font-size:16px; letter-spacing:.15em; font-weight:800; }}
.lock {{ font-size:44px; }}
.cta {{ margin-top:auto; display:flex; align-items:center; justify-content:space-between; }}
.btn {{ background:{BRAND['green_logo']}; color:#fff; font-weight:900; font-size:34px; text-transform:uppercase;
  padding:24px 36px; border-radius:20px; letter-spacing:.04em; }}
.btn .sub {{ display:block; font-size:20px; letter-spacing:.14em; opacity:.9; font-weight:700; }}
.legal {{ font-size:18px; color:rgba(238,233,228,.55); text-align:right; line-height:1.4; }}
.badge18 {{ display:inline-block; border:2px solid rgba(238,233,228,.55); border-radius:50%; width:44px; height:44px;
  line-height:40px; text-align:center; font-weight:800; font-size:18px; margin-bottom:6px; }}
.demo {{ position:absolute; top:24px; left:50%; transform:translateX(-50%); background:#c0392b; color:#fff;
  font-weight:800; font-size:20px; letter-spacing:.2em; padding:6px 18px; border-radius:8px; z-index:5; }}
"""

def page(w, h, inner, demo=True):
    d = '<div class="demo">DEMO</div>' if demo else ''
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
html,body{{width:{w}px;height:{h}px;}}</style></head><body><div class="frame">{d}{inner}</div></body></html>"""

def legal_block():
    return """<div class="legal"><span class="badge18">18+</span><br>Залагайте отговорно<br>Bet responsibly</div>"""

# ---------- Template 1: Premium teaser (feed 1080x1350) ----------
def premium_teaser(d):
    rows = "".join(f"""
    <div class="card row">
      <div><div class="league">{t['league']} · {t['time']} ({d.get('tz','UTC+2')})</div>
        <div class="match blur">{t['match']}</div></div>
      <div style="display:flex;align-items:center;gap:18px"><span class="lock">🔒</span>
        <div class="odds"><small>КОЕФ. / ODDS</small>{t['odds']}</div></div>
    </div>""" for t in d["tips"])
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">{d['date']}</div></div>
    <div style="margin-top:40px" class="kicker">Платени прогнози · Premium tips</div>
    <h1 style="font-size:88px;margin-top:12px">Днешният<br><span class="gold">премиум</span> пакет<span class="en" style="font-size:46px;margin-top:12px">Today's premium pack</span></h1>
    <div style="display:flex;flex-direction:column;gap:18px;margin-top:34px;margin-bottom:30px">{rows}</div>
    <div class="cta"><div class="btn">👉 Линк в био<span class="sub">Unlock · link in bio</span></div>{legal_block()}</div>"""
    return page(1080, 1350, inner, d.get("demo", True))

# ---------- Template 2: Results story (1080x1920) ----------
def results_story(d):
    rows = "".join(f"""
    <div class="card row" style="padding:26px 30px">
      <div><div class="league">{r['league']}</div><div class="match" style="font-size:34px">{r['match']}</div>
        <div style="font-size:24px;margin-top:6px;color:rgba(238,233,228,.75)">{r['tip']} · {r['odds']}</div></div>
      <div style="font-size:64px">{'✅' if r['won'] else '❌'}</div>
    </div>""" for r in d["results"])
    won = sum(r["won"] for r in d["results"]); tot = len(d["results"])
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">{d['date']}</div></div>
    <div style="margin-top:90px" class="kicker">Резултати · Results</div>
    <h1 style="font-size:150px;margin-top:10px"><span class="gold">{won}/{tot}</span><span class="en" style="font-size:64px;margin-top:10px">познати / won</span></h1>
    <div style="display:flex;flex-direction:column;gap:22px;margin-top:64px">{rows}</div>
    <div class="cta" style="flex-direction:column;align-items:stretch;gap:36px">
      <div class="btn" style="text-align:center;font-size:40px">Утрешните прогнози →<span class="sub">Tomorrow's tips · link in bio</span></div>
      {legal_block()}</div>"""
    return page(1080, 1920, inner, d.get("demo", True))

# ---------- Template 3: Free top pick (feed 1080x1350) ----------
def free_pick(d):
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">Безплатно · Free</div></div>
    <h1 style="margin-top:48px;font-size:58px"><span class="gold">Безплатна</span> прогноза<span class="en" style="font-size:32px;margin-top:8px">Free tip of the day</span></h1>
    <div class="league" style="margin-top:34px;font-size:28px">{d['league']} · {d['time']} ({d.get('tz','UTC+2')})</div>
    <div class="matchbig" style="font-size:88px;font-weight:900;text-transform:uppercase;line-height:1.02;margin-top:10px">{d['home']} <span class="gold">vs</span><br>{d['away']}</div>
    <div class="row" style="margin-top:56px;gap:22px">
      <div class="card" style="flex:1"><div class="league">Прогноза · Tip</div><div class="match" style="font-size:46px">{d['tip']}</div></div>
      <div class="odds" style="font-size:56px;padding:24px 30px"><small>КОЕФ. / ODDS</small>{d['odds']}</div>
    </div>
    <div class="card" style="margin-top:22px"><div class="league">Статистика · Stat</div>
      <div style="height:22px;background:rgba(238,233,228,.12);border-radius:99px;margin-top:14px;overflow:hidden">
        <div style="width:{d['stat']}%;height:100%;background:{BRAND['green_logo']}"></div></div>
      <div style="font-weight:800;font-size:30px;margin-top:10px">{d['stat']}%</div></div>
    <div class="cta"><div class="btn">Още прогнози<span class="sub">More tips · link in bio</span></div>{legal_block()}</div>"""
    return page(1080, 1350, inner, d.get("demo", True))

TEMPLATES = {"premium_teaser": (premium_teaser, 1080, 1350),
             "results_story": (results_story, 1080, 1920),
             "free_pick": (free_pick, 1080, 1350)}

# ---------- Template 4: High Value (feed 1080x1350 or story 1080x1920) ----------
def high_value(d, story=False):
    last = d.get("last_chance", False)
    matches = "".join(f"""<div class="card row" style="padding:18px 26px"><div class="league">Мач {i+1} · Match {i+1}</div>
      <div class="match blur" style="margin:0;font-size:30px">Team A – Team B</div><span class="lock" style="font-size:34px">🔒</span></div>"""
      for i in range(d["matches"]))
    head = ("Последен шанс" if last else "Дневна прогноза") + " · " + ("Last chance" if last else "Daily tip")
    big = "180px" if story else "150px"
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">{d['date']}</div></div>
    <div style="margin-top:{'80' if story else '34'}px" class="kicker">{head}</div>
    <h1 style="font-size:{'96' if story else '82'}px;margin-top:8px">High <span class="gold">Value</span></h1>
    <div class="row" style="margin-top:{'30' if story else '14'}px;align-items:flex-end">
      <div><div class="league">Общ коефициент · Total odds</div>
        <div style="font-weight:900;font-size:{big};line-height:1;color:{BRAND['gold']}">{d['odds']}</div></div>
      <div style="text-align:right;font-weight:800;font-size:34px">⚽ {d['matches']} мача<br><span style="font-size:24px;opacity:.7">{d['matches']} matches</span></div>
    </div>
    <div style="display:flex;flex-direction:column;gap:12px;margin-top:{'40' if story else '20'}px">{matches}</div>
    <div class="card row" style="margin-top:{'34' if story else '18'}px;border-color:{BRAND['gold']};border-width:3px;padding:24px 34px">
      <div><div style="font-size:30px;font-weight:800">💳 Само / Only</div>
        <div style="font-size:20px;opacity:.75;margin-top:6px">ПРОМО цена · promo price</div></div>
      <div style="font-weight:900;font-size:{'96' if story else '84'}px;line-height:1;color:{BRAND['gold']}">{d['price']}€</div>
    </div>
    <div style="margin-top:{'34' if story else '18'}px;font-weight:800;font-size:{'40' if story else '32'}px">⏰ Записване до <span class="gold">{d['deadline']}</span> <span style="font-size:0.7em">({d.get('tz','UTC+2')})</span>
      <div style="font-size:22px;opacity:.7;font-weight:600;margin-top:4px">Sign-up deadline</div></div>
    <div class="cta" style="{'flex-direction:column;align-items:stretch;gap:30px' if story else ''}"><div class="btn" style="{'text-align:center' if story else ''}">{'👆 Натисни линка' if story else '👉 Плати от сторито ни'}<span class="sub">{'Tap the link' if story else 'Pay via our story'}</span></div>{legal_block()}</div>"""
    return page(1080, 1920 if story else 1350, inner, d.get("demo", True))

TEMPLATES["high_value"] = (lambda d: high_value(d, False), 1080, 1350)
TEMPLATES["high_value_story"] = (lambda d: high_value(d, True), 1080, 1920)

# ---------- Template 5: Plan promo story (1080x1920) ----------
def plan_story(d):
    feats = "".join(f'<div class="card" style="padding:22px 30px;font-size:32px;font-weight:700">{f}</div>' for f in d["features"])
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">{d.get('badge','Абонамент · Plan')}</div></div>
    <div style="margin-top:110px" class="kicker">Абонаментен план · Subscription plan</div>
    <h1 style="font-size:150px;margin-top:10px"><span class="gold">{d['name']}</span></h1>
    <div style="display:flex;align-items:baseline;gap:20px;margin-top:20px">
      <div style="font-weight:900;font-size:130px;line-height:1">{d['price']}€</div>
      <div style="font-size:32px;opacity:.75;font-weight:700">/ {d['period']}</div></div>
    <div style="display:flex;flex-direction:column;gap:18px;margin-top:60px">{feats}</div>
    <div class="cta" style="flex-direction:column;align-items:stretch;gap:30px">
      <div class="btn" style="text-align:center;font-size:40px">Повече на сайта →<span class="sub">More info · link in bio</span></div>{legal_block()}</div>"""
    return page(1080, 1920, inner, d.get("demo", True))

# ---------- Template 6: Free tip won (feed 1080x1350) ----------
def free_won(d):
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">{d['date']}</div></div>
    <div style="margin-top:50px" class="kicker">Вчерашната безплатна · Yesterday's free tip</div>
    <h1 style="font-size:120px;margin-top:10px">Печалба! <span style="font-size:110px">✅</span><span class="en" style="font-size:60px;margin-top:8px">Winner!</span></h1>
    <div class="card" style="margin-top:50px;padding:36px 40px">
      <div class="league" style="font-size:24px">{d['league']}</div>
      <div class="row" style="margin-top:14px">
        <div style="font-size:46px;font-weight:800;line-height:1.15">{d['home']}<br>{d['away']}</div>
        <div style="font-size:96px;font-weight:900;color:{BRAND['gold']};white-space:nowrap">{d['score']}</div></div>
    </div>
    <div class="row" style="gap:22px;margin-top:22px">
      <div class="card" style="flex:1"><div class="league">Прогноза · Tip</div><div class="match" style="font-size:42px">{d['tip']} ✅</div></div>
      <div class="odds" style="font-size:56px;padding:24px 30px"><small>КОЕФ. / ODDS</small>{d['odds']}</div></div>
    <div class="cta" style="{'justify-content:flex-end' if d.get('no_story') else ''}">{'' if d.get('no_story') else '<div class="btn">Днешната е в сторито<span class="sub">Today&#39;s tip · in our story</span></div>'}{legal_block()}</div>"""
    return page(1080, 1350, inner, d.get("demo", True))

# ---------- Template 7: High Value won (story 1080x1920) ----------
def hv_won_story(d):
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">{d['date']}</div></div>
    <div style="margin-top:150px;text-align:center">
      <div style="font-size:200px;line-height:1">✅</div>
      <div class="kicker" style="margin-top:30px">High Value</div>
      <h1 style="font-size:150px;margin-top:6px">Печеливш!<span class="en" style="font-size:72px;margin-top:8px">Winner!</span></h1>
      <div class="league" style="margin-top:60px;font-size:28px">Общ коефициент · Total odds</div>
      <div style="font-weight:900;font-size:240px;line-height:1;color:{BRAND['gold']}">{d['odds']}</div>
      <div style="font-size:40px;font-weight:800;margin-top:20px">⚽ {d['matches']}/{d['matches']} мача · matches</div>
    </div>
    <div class="cta" style="flex-direction:column;align-items:stretch;gap:30px">
      <div class="btn" style="text-align:center;font-size:40px">Утре – нов High Value<span class="sub">New High Value tomorrow · follow us</span></div>{legal_block()}</div>"""
    return page(1080, 1920, inner, d.get("demo", True))

# ---------- Template 8: Plan result (feed 1080x1350) ----------
def plan_result(d):
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">{d['period']}</div></div>
    <div style="margin-top:70px" class="kicker">Резултати от абонамента · Plan results</div>
    <h1 style="font-size:130px;margin-top:10px"><span class="gold">{d['plan']}</span></h1>
    <div style="font-weight:900;font-size:260px;line-height:1;margin-top:20px">{d['won']}/{d['total']} <span style="font-size:120px">✅</span></div>
    <div style="font-size:40px;font-weight:700;opacity:.85;margin-top:10px">{d['note_bg']}<br><span style="color:{BRAND['green_logo']}">{d['note_en']}</span></div>
    <div class="cta"><div class="btn">Абонирай се<span class="sub">Subscribe · link in bio</span></div>{legal_block()}</div>"""
    return page(1080, 1350, inner, d.get("demo", True))

# ---------- Template 9: Engagement – who wins? (feed 1080x1350) ----------
def who_wins(d):
    opt = lambda k, lbl, sub: f'<div class="card" style="flex:1;text-align:center;padding:30px 10px"><div style="font-size:90px;font-weight:900;color:{BRAND["gold"]}">{k}</div><div style="font-size:24px;font-weight:700">{lbl}</div><div style="font-size:18px;opacity:.65">{sub}</div></div>'
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">{d['date']}</div></div>
    <div style="margin-top:56px" class="kicker">Твоята прогноза? · Your prediction?</div>
    <h1 style="font-size:96px;margin-top:10px">Кой ще<br><span class="gold">спечели?</span><span class="en" style="font-size:50px;margin-top:10px">Who wins?</span></h1>
    <div class="league" style="margin-top:40px;font-size:26px">{d['league']} · {d['time']} ({d.get('tz','UTC+2')})</div>
    <div style="font-size:60px;font-weight:900;margin-top:10px;text-transform:uppercase">{d['home']} <span class="gold">vs</span> {d['away']}</div>
    <div class="row" style="gap:18px;margin-top:36px">{opt('1', d['home'], 'домакин · home')}{opt('X', 'Равен', 'draw')}{opt('2', d['away'], 'гост · away')}</div>
    <div class="cta"><div class="btn">💬 Пиши в коментарите<span class="sub">Comment 1, X or 2</span></div>{legal_block()}</div>"""
    return page(1080, 1350, inner, d.get("demo", True))

# ---------- Template 10: Engagement – stat top list (feed 1080x1350) ----------
def stat_list(d):
    rows = "".join(f"""<div class="card row" style="padding:20px 30px"><div style="display:flex;align-items:center;gap:24px">
        <div style="font-size:44px;font-weight:900;color:{BRAND['gold']};width:50px">{i+1}</div>
        <div><div style="font-size:34px;font-weight:800">{r['team']}</div><div class="league" style="font-size:18px">{r['league']}</div></div></div>
        <div style="font-size:44px;font-weight:900">{r['value']}</div></div>""" for i, r in enumerate(d['rows']))
    inner = f"""
    <div class="top"><div class="logo"><img src="{LOGO}"></div><div class="tag">Статистика · Stats</div></div>
    <div style="margin-top:44px" class="kicker">{d['kicker']}</div>
    <h1 style="font-size:72px;margin-top:10px">{d['title_bg']}<span class="en" style="font-size:40px;margin-top:10px">{d['title_en']}</span></h1>
    <div style="display:flex;flex-direction:column;gap:14px;margin-top:34px">{rows}</div>
    <div class="cta"><div class="btn">Още статистики<span class="sub">More stats · link in bio</span></div>{legal_block()}</div>"""
    return page(1080, 1350, inner, d.get("demo", True))

TEMPLATES.update({
  "plan_story": (plan_story, 1080, 1920), "free_won": (free_won, 1080, 1350),
  "hv_won_story": (hv_won_story, 1080, 1920), "plan_result": (plan_result, 1080, 1350),
  "who_wins": (who_wins, 1080, 1350), "stat_list": (stat_list, 1080, 1350)})

def free_pick_story(d):
    html = free_pick(d)
    html = html.replace("height:1350px", "height:1920px")
    html = html.replace('<h1 style="margin-top:48px;font-size:58px">', '<h1 style="margin-top:220px;font-size:66px">').replace('class="matchbig" style="font-size:88px', 'class="matchbig" style="font-size:104px')
    return html
TEMPLATES["free_pick_story"] = (free_pick_story, 1080, 1920)

def render(name, data, out):
    fn, w, h = TEMPLATES[name]
    html = fn(data)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.set_content(html, wait_until="networkidle")
        pg.wait_for_timeout(300)
        pg.screenshot(path=out, type="jpeg", quality=92)
        b.close()

if __name__ == "__main__":
    render(sys.argv[1], json.loads(Path(sys.argv[2]).read_text()), sys.argv[3])
