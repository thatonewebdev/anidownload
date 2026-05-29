#!/usr/bin/env python3
"""
AniDownload - Anime torrent browser (Flask edition)
Usage: pip install flask
       python anidownload_flask.py
Then open http://localhost:5000 in your browser
"""

import re
import urllib.request
import urllib.parse
from xml.etree import ElementTree as ET
from flask import Flask, request, Response

app = Flask(__name__)

NYAA_NS = "https://nyaa.si/xmlns/nyaa"

FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23e63757'/%3E%3Ctext x='16' y='23' font-family='Georgia,serif' font-size='20' font-weight='bold' fill='white' text-anchor='middle'%3EA%3C/text%3E%3C/svg%3E"

# ── Genre recommendations ─────────────────────────────────────────────────────
GENRES = {
    "Action": [
        ("Demon Slayer",           "Demon Slayer Kimetsu no Yaiba"),
        ("Jujutsu Kaisen",         "Jujutsu Kaisen"),
        ("Attack on Titan",        "Attack on Titan"),
        ("One-Punch Man",          "One-Punch Man"),
        ("Chainsaw Man",           "Chainsaw Man"),
        ("Bleach TYBW",            "Bleach Thousand-Year Blood War"),
        ("Vinland Saga",           "Vinland Saga"),
        ("Black Clover",           "Black Clover"),
        ("Tokyo Revengers",        "Tokyo Revengers"),
        ("Hunter x Hunter",        "Hunter x Hunter 2011"),
    ],
    "Romance": [
        ("Horimiya",               "Horimiya"),
        ("Your Lie in April",      "Your Lie in April"),
        ("Toradora",               "Toradora"),
        ("Clannad",                "Clannad"),
        ("Oregairu",               "My Teen Romantic Comedy SNAFU"),
        ("Fruits Basket",          "Fruits Basket"),
        ("Kaguya-sama",            "Kaguya-sama Love Is War"),
        ("Rent-a-Girlfriend",      "Rent-a-Girlfriend"),
        ("Ao Haru Ride",           "Ao Haru Ride"),
        ("5-toubun no Hanayome",   "5-toubun no Hanayome"),
    ],
    "Fantasy": [
        ("Frieren",                "Frieren Beyond Journey's End"),
        ("Mushoku Tensei",         "Mushoku Tensei"),
        ("Sword Art Online",       "Sword Art Online"),
        ("Re:Zero",                "Re Zero"),
        ("Overlord",               "Overlord"),
        ("That Time I Got Reincarnated", "That Time I Got Reincarnated as a Slime"),
        ("KonoSuba",               "KonoSuba"),
        ("Made in Abyss",          "Made in Abyss"),
        ("The Rising of Shield Hero", "Rising of the Shield Hero"),
        ("Tensura Nikki",          "Tensura Nikki"),
    ],
    "Comedy": [
        ("Spy x Family",           "Spy x Family"),
        ("KonoSuba",               "KonoSuba"),
        ("Gintama",                "Gintama"),
        ("Grand Blue",             "Grand Blue Dreaming"),
        ("Gekkan Shoujo Nozaki-kun","Gekkan Shoujo Nozaki-kun"),
        ("Nichijou",               "Nichijou"),
        ("Ouran High School",      "Ouran High School Host Club"),
        ("Asobi Asobase",          "Asobi Asobase"),
        ("Komi Can't Communicate", "Komi Can't Communicate"),
        ("Bokutachi wa Benkyou",   "Bokutachi wa Benkyou ga Dekinai"),
    ],
    "Mystery": [
        ("Moriarty the Patriot",   "Moriarty the Patriot"),
        ("Death Note",             "Death Note"),
        ("Erased",                 "Erased"),
        ("The Promised Neverland", "The Promised Neverland"),
        ("Monster",                "Monster"),
        ("ID Invaded",             "ID Invaded"),
        ("Gosick",                 "Gosick"),
        ("UN-GO",                  "UN-GO"),
        ("Danganronpa",            "Danganronpa The Animation"),
        ("91 Days",                "91 Days"),
    ],
    "Drama": [
        ("Your Lie in April",      "Your Lie in April"),
        ("Clannad After Story",    "Clannad After Story"),
        ("Anohana",                "Anohana"),
        ("Violet Evergarden",      "Violet Evergarden"),
        ("A Silent Voice",         "A Silent Voice"),
        ("March Comes in Like a Lion","March Comes in Like a Lion"),
        ("Banana Fish",            "Banana Fish"),
        ("91 Days",                "91 Days"),
        ("Nana",                   "Nana"),
        ("Given",                  "Given"),
    ],
    "Sports": [
        ("Blue Lock",              "Blue Lock"),
        ("Haikyuu",                "Haikyuu"),
        ("Kuroko's Basketball",    "Kuroko no Basket"),
        ("Yuri on Ice",            "Yuri on Ice"),
        ("Ping Pong the Animation","Ping Pong the Animation"),
        ("Hajime no Ippo",         "Hajime no Ippo"),
        ("Free",                   "Free Iwatobi Swim Club"),
        ("Slam Dunk",              "Slam Dunk"),
        ("Sk8 the Infinity",       "Sk8 the Infinity"),
        ("Ahiru no Sora",          "Ahiru no Sora"),
    ],
    "Sci-Fi": [
        ("Steins;Gate",            "Steins Gate"),
        ("Neon Genesis Evangelion","Neon Genesis Evangelion"),
        ("Psycho-Pass",            "Psycho-Pass"),
        ("Darling in the FranXX",  "Darling in the FranXX"),
        ("Trigun",                 "Trigun"),
        ("Gurren Lagann",          "Gurren Lagann"),
        ("Aldnoah.Zero",           "Aldnoah Zero"),
        ("Vivy Fluorite Eye's Song","Vivy Fluorite"),
        ("86",                     "86 Eighty Six"),
        ("Parallel World Pharmacy","Parallel World Pharmacy"),
    ],
    "Historical": [
        ("Vinland Saga",           "Vinland Saga"),
        ("Moriarty the Patriot",   "Moriarty the Patriot"),
        ("Golden Kamuy",           "Golden Kamuy"),
        ("Rurouni Kenshin",        "Rurouni Kenshin"),
        ("Dororo",                 "Dororo"),
        ("Samurai Champloo",       "Samurai Champloo"),
        ("Shoukoku no Altair",     "Shoukoku no Altair"),
        ("The Rose of Versailles",  "Rose of Versailles"),
        ("Hakuouki",               "Hakuouki"),
        ("Angolmois",              "Angolmois"),
    ],
    "Slice of Life": [
        ("Horimiya",               "Horimiya"),
        ("Nichijou",               "Nichijou"),
        ("K-On",                   "K-On"),
        ("Barakamon",              "Barakamon"),
        ("Non Non Biyori",         "Non Non Biyori"),
        ("Yotsuba",                "Yotsubato"),
        ("Laid-Back Camp",         "Laid-Back Camp"),
        ("A Place Further Than the Universe","A Place Further Than the Universe"),
        ("Hyouka",                 "Hyouka"),
        ("Hanasaku Iroha",         "Hanasaku Iroha"),
    ],
}

FEATURED = [
    {"title": "Demon Slayer",           "query": "Demon Slayer Kimetsu no Yaiba", "tag": "Action"},
    {"title": "Jujutsu Kaisen",         "query": "Jujutsu Kaisen",               "tag": "Action"},
    {"title": "One-Punch Man",          "query": "One-Punch Man",                "tag": "Action"},
    {"title": "Horimiya",               "query": "Horimiya",                     "tag": "Romance"},
    {"title": "Vinland Saga",           "query": "Vinland Saga",                 "tag": "Historical"},
    {"title": "Spy x Family",           "query": "Spy x Family",                 "tag": "Comedy"},
    {"title": "Moriarty the Patriot",   "query": "Moriarty the Patriot",         "tag": "Mystery"},
    {"title": "Mushoku Tensei",         "query": "Mushoku Tensei",               "tag": "Fantasy"},
    {"title": "Attack on Titan",        "query": "Attack on Titan",              "tag": "Action"},
    {"title": "Your Lie in April",      "query": "Your Lie in April",            "tag": "Drama"},
    {"title": "Frieren",                "query": "Frieren Beyond Journey's End", "tag": "Fantasy"},
    {"title": "Blue Lock",              "query": "Blue Lock",                    "tag": "Sports"},
]

# ── CSS ───────────────────────────────────────────────────────────────────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Playfair+Display:wght@700&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg:       #0d0d12;
  --surface:  #16161f;
  --surface2: #1e1e2a;
  --border:   #2a2a3a;
  --accent:   #e63757;
  --accent2:  #ff6b81;
  --text:     #f0f0f5;
  --muted:    #888899;
  --trusted:  #2dd4a0;
  --radius:   12px;
  --font:     'Outfit', sans-serif;
}

html { scroll-behavior: smooth; }
body { font-family: var(--font); background: var(--bg); color: var(--text); min-height: 100vh; line-height: 1.5; }

/* ── Header ── */
header {
  position: sticky; top: 0; z-index: 200;
  background: rgba(13,13,18,0.9);
  backdrop-filter: blur(18px);
  border-bottom: 1px solid var(--border);
  padding: 0 1.5rem;
  height: 60px;
  display: flex; align-items: center; gap: 1.25rem;
}

.logo {
  font-family: 'Playfair Display', serif;
  font-size: 1.35rem;
  color: var(--text);
  text-decoration: none;
  white-space: nowrap;
  letter-spacing: -0.5px;
}
.logo span { color: var(--accent); }

.header-right {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  max-width: 700px;
}

/* Genre button */
.btn-genre {
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 8px;
  color: var(--text);
  font-family: var(--font);
  font-size: 13px;
  font-weight: 500;
  padding: 8px 14px;
  cursor: pointer;
  white-space: nowrap;
  display: flex; align-items: center; gap: 6px;
  transition: border-color 0.2s, background 0.2s;
  position: relative;
}
.btn-genre:hover { border-color: var(--accent); background: var(--surface); }
.btn-genre svg { width: 14px; height: 14px; transition: transform 0.2s; }
.btn-genre.open svg { transform: rotate(180deg); }
.btn-genre.open { border-color: var(--accent); }

/* Genre dropdown */
.genre-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 8px;
  display: none;
  grid-template-columns: repeat(2, 1fr);
  gap: 4px;
  min-width: 280px;
  box-shadow: 0 16px 48px rgba(0,0,0,0.5);
  z-index: 300;
}
.genre-dropdown.open { display: grid; }

.genre-option {
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  color: var(--muted);
  transition: background 0.15s, color 0.15s;
  white-space: nowrap;
}
.genre-option:hover { background: var(--surface2); color: var(--text); }
.genre-option.active { background: rgba(230,55,87,0.12); color: var(--accent); }

/* Search */
.search-form {
  flex: 1;
  display: flex;
  gap: 8px;
}
.search-form input {
  flex: 1;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 8px;
  color: var(--text);
  font-family: var(--font);
  font-size: 14px;
  padding: 8px 14px;
  outline: none;
  transition: border-color 0.2s;
}
.search-form input::placeholder { color: var(--muted); }
.search-form input:focus { border-color: var(--accent); }

.btn-search {
  background: var(--accent);
  color: white;
  border: none;
  border-radius: 8px;
  font-family: var(--font);
  font-size: 14px;
  font-weight: 600;
  padding: 8px 20px;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.15s, transform 0.1s;
}
.btn-search:hover { background: var(--accent2); transform: translateY(-1px); }
.btn-search:active { transform: translateY(0); }

/* ── Main ── */
main { max-width: 980px; margin: 0 auto; padding: 2rem 1.25rem 4rem; }

/* ── Homepage hero ── */
.home-hero { text-align: center; padding: 3.5rem 0 2.5rem; }
.home-hero h2 {
  font-family: 'Playfair Display', serif;
  font-size: clamp(2rem, 5vw, 3rem);
  letter-spacing: -1px;
  margin-bottom: 0.5rem;
}
.home-hero h2 span { color: var(--accent); }
.home-hero p { color: var(--muted); font-size: 15px; }

.section-label {
  font-size: 11px; font-weight: 700; letter-spacing: 2px;
  text-transform: uppercase; color: var(--muted); margin-bottom: 1rem;
}

.featured-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(145px, 1fr));
  gap: 12px;
}

.featured-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1rem;
  cursor: pointer;
  transition: border-color 0.2s, transform 0.2s, box-shadow 0.2s;
  position: relative; overflow: hidden;
}
.featured-card::before {
  content: ''; position: absolute; inset: 0;
  background: linear-gradient(135deg, var(--accent) 0%, transparent 60%);
  opacity: 0; transition: opacity 0.25s;
}
.featured-card:hover { border-color: var(--accent); transform: translateY(-3px); box-shadow: 0 8px 24px rgba(230,55,87,0.15); }
.featured-card:hover::before { opacity: 0.06; }
.card-tag { display: inline-block; font-size: 10px; font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase; color: var(--accent); margin-bottom: 6px; }
.card-title { font-size: 14px; font-weight: 600; color: var(--text); line-height: 1.3; }

/* ── Genre page ── */
.genre-page-header {
  display: flex; align-items: center; gap: 12px;
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border);
}
.genre-page-header h2 {
  font-family: 'Playfair Display', serif;
  font-size: 1.8rem;
  letter-spacing: -0.5px;
}
.genre-page-header h2 span { color: var(--accent); }
.genre-back {
  font-size: 13px; color: var(--muted); text-decoration: none;
  display: flex; align-items: center; gap: 4px;
  transition: color 0.15s;
}
.genre-back:hover { color: var(--text); }

.genre-tabs {
  display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 1.5rem;
}
.genre-tab {
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 13px; font-weight: 500;
  cursor: pointer; border: 1px solid var(--border);
  background: var(--surface); color: var(--muted);
  text-decoration: none;
  transition: all 0.15s;
}
.genre-tab:hover { border-color: var(--accent); color: var(--text); }
.genre-tab.active { background: var(--accent); border-color: var(--accent); color: white; }

.recs-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(175px, 1fr));
  gap: 12px;
}

.rec-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.1rem 1rem;
  cursor: pointer;
  transition: border-color 0.2s, transform 0.2s, box-shadow 0.2s;
  position: relative; overflow: hidden;
  display: flex; flex-direction: column; gap: 6px;
}
.rec-card::after {
  content: ''; position: absolute;
  left: 0; top: 0; bottom: 0; width: 3px;
  background: var(--accent); opacity: 0;
  transition: opacity 0.2s;
}
.rec-card:hover { border-color: rgba(230,55,87,0.4); transform: translateY(-2px); box-shadow: 0 6px 20px rgba(230,55,87,0.1); }
.rec-card:hover::after { opacity: 1; }
.rec-num { font-size: 11px; font-weight: 700; color: var(--accent); opacity: 0.6; }
.rec-title { font-size: 14px; font-weight: 600; line-height: 1.3; }
.rec-search-hint { font-size: 11px; color: var(--muted); margin-top: 2px; }

/* ── Filters bar ── */
.filters-bar {
  display: flex; gap: 10px; align-items: center; flex-wrap: wrap;
  margin-bottom: 1.25rem; padding: 12px 16px;
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
}
.filters-bar label { font-size: 13px; color: var(--muted); display: flex; align-items: center; gap: 6px; }
.filters-bar select {
  background: var(--surface2); border: 1px solid var(--border); border-radius: 6px;
  color: var(--text); font-family: var(--font); font-size: 12px; padding: 4px 8px; outline: none; cursor: pointer;
}
.filters-bar input[type=checkbox] { accent-color: var(--accent); cursor: pointer; }
.result-count { margin-left: auto; font-size: 12px; color: var(--muted); }

/* ── Summary bar ── */
.summary-bar {
  background: linear-gradient(90deg, rgba(230,55,87,0.08), rgba(230,55,87,0.03));
  border: 1px solid rgba(230,55,87,0.2);
  border-radius: var(--radius); padding: 10px 16px; font-size: 13px;
  color: var(--muted); margin-bottom: 1.25rem;
  display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
}
.summary-bar strong { color: var(--text); }

/* ── Episode rows ── */
.ep-group { margin-bottom: 1.75rem; }
.ep-header {
  font-size: 13px; font-weight: 600; color: var(--muted);
  letter-spacing: 0.5px; text-transform: uppercase;
  margin-bottom: 8px; padding-bottom: 6px; border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 8px;
}
.ep-header-num { color: var(--text); font-size: 15px; }
.ep-count { font-size: 11px; font-weight: 400; color: var(--muted); margin-left: auto; }

.ep-row {
  background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
  padding: 11px 14px; margin-bottom: 6px;
  display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
  transition: border-color 0.15s, background 0.15s;
}
.ep-row:hover { border-color: rgba(230,55,87,0.3); background: var(--surface2); }
.ep-title { flex: 1; font-size: 13px; line-height: 1.4; min-width: 180px; }
.ep-title a { color: var(--text); text-decoration: none; }
.ep-title a:hover { color: var(--accent2); }

.badge { font-size: 11px; padding: 2px 8px; border-radius: 5px; white-space: nowrap; font-weight: 500; }
.badge-trusted { background: rgba(45,212,160,0.1); color: var(--trusted); border: 1px solid rgba(45,212,160,0.2); }
.badge-size    { background: var(--surface2); color: var(--muted); border: 1px solid var(--border); }
.badge-seeds   { background: rgba(45,212,160,0.07); color: var(--trusted); border: 1px solid rgba(45,212,160,0.12); min-width: 52px; text-align: center; }

.btn { padding: 5px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; font-family: var(--font); text-decoration: none; white-space: nowrap; display: inline-block; transition: opacity 0.15s, transform 0.1s; }
.btn:hover { opacity: 0.85; transform: translateY(-1px); }
.btn-torrent { background: var(--accent); color: white; }
.btn-magnet  { background: var(--surface2); color: var(--muted); border: 1px solid var(--border); }

/* ── Skeleton ── */
@keyframes shimmer { 0% { background-position: -600px 0; } 100% { background-position: 600px 0; } }
.skeleton {
  background: linear-gradient(90deg, var(--surface) 25%, var(--surface2) 50%, var(--surface) 75%);
  background-size: 600px 100%; animation: shimmer 1.4s infinite linear; border-radius: 6px;
}
.skel-group { margin-bottom: 1.75rem; }
.skel-header { height: 18px; width: 140px; margin-bottom: 10px; }
.skel-row { height: 52px; border-radius: 10px; margin-bottom: 6px; border: 1px solid var(--border); }

/* ── VPN disclaimer ── */
.vpn-disclaimer {
  display: flex; align-items: flex-start; gap: 12px;
  background: rgba(255,200,50,0.06);
  border: 1px solid rgba(255,200,50,0.2);
  border-radius: var(--radius);
  padding: 12px 16px;
  margin-bottom: 2rem;
  font-size: 13px;
  color: #c8a84b;
  line-height: 1.5;
}
.vpn-disclaimer svg { flex-shrink: 0; margin-top: 1px; opacity: 0.85; }
.vpn-disclaimer strong { color: #f0c040; }

.info  { text-align: center; color: var(--muted); padding: 3rem 1rem; font-size: 15px; }
.error { background: rgba(230,55,87,0.08); border: 1px solid rgba(230,55,87,0.25); color: #f88; padding: 1rem 1.25rem; border-radius: var(--radius); }
"""

SKELETON_HTML = """
<div class="skel-group"><div class="skeleton skel-header"></div>
<div class="skeleton skel-row"></div><div class="skeleton skel-row"></div><div class="skeleton skel-row"></div></div>
<div class="skel-group"><div class="skeleton skel-header"></div>
<div class="skeleton skel-row"></div><div class="skeleton skel-row"></div></div>
<div class="skel-group"><div class="skeleton skel-header"></div>
<div class="skeleton skel-row"></div><div class="skeleton skel-row"></div><div class="skeleton skel-row"></div></div>
"""

JS = """
<script>
(function(){
  // Genre dropdown toggle
  var genreBtn = document.getElementById('genreBtn');
  var genreMenu = document.getElementById('genreMenu');
  if(genreBtn && genreMenu){
    genreBtn.addEventListener('click', function(e){
      e.stopPropagation();
      var open = genreMenu.classList.toggle('open');
      genreBtn.classList.toggle('open', open);
    });
    document.addEventListener('click', function(){
      genreMenu.classList.remove('open');
      genreBtn.classList.remove('open');
    });
    genreMenu.addEventListener('click', function(e){ e.stopPropagation(); });
  }

  // Show skeleton on search submit
  var searchForm = document.getElementById('searchForm');
  if(searchForm){
    searchForm.addEventListener('submit', function(){
      var sk = document.getElementById('skeleton');
      var res = document.getElementById('results');
      if(sk) sk.style.display = 'block';
      if(res) res.style.display = 'none';
    });
  }

  // Featured / rec card click -> search
  document.querySelectorAll('[data-query]').forEach(function(el){
    el.addEventListener('click', function(){
      var q = el.dataset.query;
      var inp = document.getElementById('searchInput');
      if(inp) inp.value = q;
      var sk = document.getElementById('skeleton');
      if(sk) sk.style.display = 'block';
      var res = document.getElementById('results');
      if(res) res.style.display = 'none';
      var form = document.getElementById('searchForm');
      if(form) form.submit();
    });
  });
})();
</script>
"""

# ── Helpers ───────────────────────────────────────────────────────────────────
def extract_ep(title):
    patterns = [
        (r'\bEP(\d{1,4})\b',               "EP prefix"),
        (r'\b[Ee]pisode\s*(\d{1,4})\b',    "Episode word"),
        (r'\bS\d{1,2}E(\d{1,4})\b',        "SxxEyy"),
        (r'\b[Ee](\d{2,4})\b',             "E/e prefix"),
        (r'(?<!\d)[-\s](\d{1,4})[\s\[\(]', "dash before bracket"),
        (r'(?<!\d)[-\s](\d{1,4})(?!\d)$',  "dash at end"),
        (r'\[(\d{1,4})\](?!p\b)',           "bracketed"),
        (r'(?<!\d)(\d{2,4})(?!\d)',         "bare fallback"),
    ]
    for pat, _ in patterns:
        m = re.search(pat, title)
        if m:
            n = int(m.group(1))
            if n in (480, 720, 1080, 2160, 4320): continue
            if 1980 <= n <= 2100: continue
            if 1 <= n <= 9999: return n
    return 0

def genre_options_html(active=""):
    html = ""
    for g in GENRES:
        cls = "genre-option active" if g == active else "genre-option"
        html += f'<div class="{cls}" onclick="window.location=\'/?genre={urllib.parse.quote(g)}\'">{g}</div>'
    return html

def page_shell(body, query="", searching=False, active_genre=""):
    qesc = query.replace('"', '&quot;')
    sk_display = 'block' if searching else 'none'
    gopts = genre_options_html(active_genre)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AniDownload</title>
<link rel="icon" href="{FAVICON}" type="image/svg+xml">
<style>{CSS}</style>
</head>
<body>
<header>
  <a class="logo" href="/">Ani<span>Download</span></a>
  <div class="header-right">
    <div style="position:relative;">
      <button class="btn-genre" id="genreBtn">
        Genre
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"/></svg>
      </button>
      <div class="genre-dropdown" id="genreMenu">{gopts}</div>
    </div>
    <form class="search-form" id="searchForm" method="get" action="/">
      <input id="searchInput" name="q" value="{qesc}" placeholder="Search anime..." autocomplete="off" />
      <button class="btn-search" type="submit">Search</button>
    </form>
  </div>
</header>
<main>
  <div id="skeleton" style="display:{sk_display}">{SKELETON_HTML}</div>
  <div id="results">{body}</div>
</main>
{JS}
</body>
</html>"""

def get_nyaa(query, cat="1_2", quality="", source="", trusted_only=False):
    seen_pids = set()
    items = []
    for sort in ("seeders", "id"):
        q = urllib.parse.quote(query)
        url = f"https://nyaa.si/?page=rss&q={q}&c={cat}&f=0&s={sort}&o=desc"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                data = r.read()
        except Exception:
            continue
        root = ET.fromstring(data)
        for item in root.findall(".//item"):
            def g(tag, _item=item):
                el = _item.find(f"{{{NYAA_NS}}}{tag}")
                return el.text.strip() if el is not None and el.text else ""
            title  = (item.findtext("title") or "").strip()
            guid   = (item.findtext("guid")  or "").strip()
            link   = (item.findtext("link")  or "").strip()
            pid_m  = re.search(r"/(\d+)$", guid)
            pid    = pid_m.group(1) if pid_m else ""
            if pid and pid in seen_pids: continue
            if pid: seen_pids.add(pid)
            torrent   = f"https://nyaa.si/download/{pid}.torrent" if pid else link
            info_hash = g("infoHash")
            magnet    = (
                f"magnet:?xt=urn:btih:{info_hash}&dn={urllib.parse.quote(title)}"
                "&tr=http://nyaa.tracker.wf:7777/announce"
                "&tr=udp://open.stealth.si:80/announce"
            ) if info_hash else ""
            trusted = g("trusted") == "Yes"
            seeders = int(g("seeders") or 0)
            size    = g("size")
            if quality and quality not in title: continue
            if source  and source  not in title: continue
            if trusted_only and not trusted:     continue
            items.append({
                "title": title, "torrent": torrent, "magnet": magnet,
                "page":  f"https://nyaa.si/view/{pid}" if pid else "",
                "trusted": trusted, "seeders": seeders,
                "size": size, "ep_num": extract_ep(title),
            })
    return items

def render_homepage():
    cards = ""
    for anime in FEATURED:
        cards += (
            f'<div class="featured-card" data-query="{anime["query"]}">'
            f'<span class="card-tag">{anime["tag"]}</span>'
            f'<div class="card-title">{anime["title"]}</div>'
            f'</div>'
        )
    disclaimer = (
        f'<div class="vpn-disclaimer">'
        f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#f0c040" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
        f'</svg>'
        f'<span><strong>VPN recommended:</strong> Torrent traffic is monitored in many countries. '
        f'Use a trusted VPN before downloading any torrents to protect your privacy and IP address.</span>'
        f'</div>'
    )
    return (
        f'<div class="home-content">'
        f'<div class="home-hero">'
        f'<h2>Find any anime, <span>instantly.</span></h2>'
        f'<p>Search by title or browse by genre &mdash; every torrent, sorted by episode.</p>'
        f'</div>'
        f'{disclaimer}'
        f'<div class="section-label">Popular Anime</div>'
        f'<div class="featured-grid">{cards}</div>'
        f'</div>'
    )

def render_genre_page(genre_name):
    animes = GENRES.get(genre_name, [])

    # Genre tabs at top
    tabs = ""
    for g in GENRES:
        cls = "genre-tab active" if g == genre_name else "genre-tab"
        tabs += f'<a class="{cls}" href="/?genre={urllib.parse.quote(g)}">{g}</a>'

    # Rec cards
    cards = ""
    for i, (title, query) in enumerate(animes, 1):
        cards += (
            f'<div class="rec-card" data-query="{query}">'
            f'<div class="rec-num">#{i:02d}</div>'
            f'<div class="rec-title">{title}</div>'
            f'<div class="rec-search-hint">Click to search torrents</div>'
            f'</div>'
        )

    return (
        f'<div class="genre-page-header">'
        f'<a class="genre-back" href="/">&#8592; Home</a>'
        f'<h2><span>{genre_name}</span> Anime</h2>'
        f'</div>'
        f'<div class="genre-tabs">{tabs}</div>'
        f'<div class="recs-grid">{cards}</div>'
    )

def render_filters(query, cat, quality, source, trusted_only, total):
    def sel(v, cur): return "selected" if v == cur else ""
    checked = "checked" if trusted_only else ""
    return (
        f'<form class="filters-bar" method="get" action="/">'
        f'<input type="hidden" name="q" value="{query}">'
        f'<input type="hidden" name="cat" value="{cat}">'
        f'<label>Quality <select name="quality" onchange="this.form.submit()">'
        f'<option value="" {sel("",quality)}>Any</option>'
        f'<option value="2160p" {sel("2160p",quality)}>2160p</option>'
        f'<option value="1080p" {sel("1080p",quality)}>1080p</option>'
        f'<option value="720p"  {sel("720p", quality)}>720p</option>'
        f'<option value="480p"  {sel("480p", quality)}>480p</option>'
        f'</select></label>'
        f'<label>Source <select name="source" onchange="this.form.submit()">'
        f'<option value="" {sel("",source)}>Any</option>'
        f'<option value="CR"   {sel("CR",  source)}>Crunchyroll</option>'
        f'<option value="BILI" {sel("BILI",source)}>Bilibili</option>'
        f'<option value="NF"   {sel("NF",  source)}>Netflix</option>'
        f'<option value="iQ"   {sel("iQ",  source)}>iQIYI</option>'
        f'</select></label>'
        f'<label><input type="checkbox" name="trusted" value="1" {checked} onchange="this.form.submit()"> Trusted only</label>'
        f'<span class="result-count">{total} torrent(s)</span>'
        f'</form>'
    )

def render_items(items):
    if not items:
        return '<div class="info">No results found. Try loosening your filters.</div>'
    groups = {}
    for it in items:
        groups.setdefault(it["ep_num"], []).append(it)
    ep_keys    = sorted([k for k in groups if k > 0], reverse=True)
    other_keys = [k for k in groups if k == 0]
    total_eps  = len(ep_keys)
    ep_range   = (
        f"Episodes {ep_keys[-1]}&ndash;{ep_keys[0]}" if total_eps > 1
        else (f"Episode {ep_keys[0]}" if total_eps == 1 else "")
    )
    html = ""
    if ep_range:
        html += (
            f'<div class="summary-bar">'
            f'<strong>{total_eps}</strong> episode group(s) &nbsp;&middot;&nbsp;'
            f'<strong>{ep_range}</strong> &nbsp;&middot;&nbsp;'
            f'{len(items)} torrent(s) total'
            f'</div>'
        )
    for ep_num in ep_keys + other_keys:
        group = sorted(groups[ep_num], key=lambda x: x["seeders"], reverse=True)
        label = f'<span class="ep-header-num">Episode {ep_num}</span>' if ep_num else 'Batches / Other'
        rows  = ""
        for it in group:
            trusted_badge = '<span class="badge badge-trusted">Trusted</span>' if it["trusted"] else ""
            magnet_btn    = f'<a class="btn btn-magnet" href="{it["magnet"]}">Magnet</a>' if it["magnet"] else ""
            page_attr     = f'href="{it["page"]}" target="_blank"' if it["page"] else ""
            rows += (
                f'<div class="ep-row">'
                f'<div class="ep-title"><a {page_attr}>{it["title"]}</a></div>'
                f'{trusted_badge}'
                f'<span class="badge badge-size">{it["size"]}</span>'
                f'<span class="badge badge-seeds">{it["seeders"]} seeds</span>'
                f'<a class="btn btn-torrent" href="{it["torrent"]}">Torrent</a>'
                f'{magnet_btn}'
                f'</div>'
            )
        html += (
            f'<div class="ep-group">'
            f'<div class="ep-header">{label}'
            f'<span class="ep-count">{len(group)} result(s)</span>'
            f'</div>{rows}</div>'
        )
    return html

# ── Flask route ───────────────────────────────────────────────────────────────
@app.route("/")
def index():
    query        = request.args.get("q",       "")
    cat          = request.args.get("cat",     "1_2")
    quality      = request.args.get("quality", "")
    source       = request.args.get("source",  "")
    genre        = request.args.get("genre",   "")
    trusted_only = bool(request.args.get("trusted", ""))

    if genre and genre in GENRES:
        body = render_genre_page(genre)
        html = page_shell(body, query="", active_genre=genre)
    elif query:
        try:
            items   = get_nyaa(query, cat, quality, source, trusted_only)
            filters = render_filters(query, cat, quality, source, trusted_only, len(items))
            body    = filters + render_items(items)
            html    = page_shell(body, query=query)
        except Exception as e:
            body = f'<div class="error">Error fetching from Nyaa: {e}</div>'
            html = page_shell(body, query=query)
    else:
        body = render_homepage()
        html = page_shell(body)

    return Response(html, mimetype="text/html; charset=utf-8")

if __name__ == "__main__":
    print("AniDownload running at http://localhost:5000")
    print("Press Ctrl+C to stop.")
    app.run(host="0.0.0.0", port=5000, debug=False)