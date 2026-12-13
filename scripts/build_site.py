#!/usr/bin/env python3
"""Build the Guangzhou Xueersi English Audio static site (22 standalone pages + catalog index)."""

import html
import json
import shutil
from pathlib import Path

BASE_URL = "https://xesguangzhou.github.io/english-audio"
SITE_DIR = Path(__file__).resolve().parent.parent
SOURCE_AUDIO_DIR = SITE_DIR.parent
AUDIO_OUT_DIR = SITE_DIR / "audio"
PAGES_OUT_DIR = SITE_DIR / "p"

PALETTES = {
    "coral": {"accent": "#F26B60", "deep": "#D94E43", "soft": "#FFF0ED", "border": "#FBCBC4"},
    "sky": {"accent": "#3B9AE1", "deep": "#2274B5", "soft": "#ECF6FE", "border": "#BFE0F8"},
    "mint": {"accent": "#34B37E", "deep": "#21885D", "soft": "#EBF9F2", "border": "#B8E8D1"},
    "amber": {"accent": "#F2994A", "deep": "#D4751E", "soft": "#FFF5E9", "border": "#FAD5AD"},
    "violet": {"accent": "#8B6CE8", "deep": "#6B4CC7", "soft": "#F4F0FE", "border": "#D7C9FA"},
    "berry": {"accent": "#EC6B99", "deep": "#CC4577", "soft": "#FFF0F6", "border": "#F9C5D9"},
}


def lesson_svg(num: int, accent: str, deep: str) -> str:
    return f'''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="{accent}" fill-opacity="0.14"/>
  <path d="M22 50C22 35.64 33.64 24 48 24C62.36 24 74 35.64 74 50" stroke="{deep}" stroke-width="5.5" stroke-linecap="round"/>
  <rect x="16" y="46" width="13" height="22" rx="6.5" fill="{accent}"/>
  <rect x="67" y="46" width="13" height="22" rx="6.5" fill="{accent}"/>
  <circle cx="48" cy="54" r="19" fill="#FFFFFF" stroke="{accent}" stroke-width="3.5"/>
  <text x="48" y="61" text-anchor="middle" font-family="Fredoka, Arial Rounded MT Bold, sans-serif" font-size="22" font-weight="700" fill="{deep}">{num}</text>
  <circle cx="75" cy="24" r="4" fill="#F9C74F"/>
  <circle cx="23" cy="27" r="3" fill="{accent}" fill-opacity="0.6"/>
</svg>'''


TOPIC_SVGS = {
    "actions": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#F26B60" fill-opacity="0.13"/>
  <circle cx="52" cy="24" r="8" fill="#F26B60"/>
  <path d="M36 42L48 36L59 44L70 38" stroke="#D94E43" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M48 36L44 55L32 70" stroke="#D94E43" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M44 55L59 60L66 74" stroke="#F26B60" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M22 48H30M20 56H28" stroke="#F9B24F" stroke-width="4" stroke-linecap="round"/>
</svg>''',
    "animals-1": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#F2994A" fill-opacity="0.14"/>
  <ellipse cx="32" cy="34" rx="8" ry="12" transform="rotate(-18 32 34)" fill="#F2994A"/>
  <ellipse cx="64" cy="34" rx="8" ry="12" transform="rotate(18 64 34)" fill="#F2994A"/>
  <circle cx="48" cy="52" r="22" fill="#FFF7EB" stroke="#D4751E" stroke-width="4"/>
  <circle cx="40" cy="49" r="3.2" fill="#253041"/>
  <circle cx="56" cy="49" r="3.2" fill="#253041"/>
  <ellipse cx="48" cy="56" rx="5" ry="3.5" fill="#D4751E"/>
  <path d="M43 62C45 65 51 65 53 62" stroke="#D4751E" stroke-width="3" stroke-linecap="round"/>
</svg>''',
    "animals-2": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#34B37E" fill-opacity="0.14"/>
  <path d="M31 28L38 42H26L31 28Z" fill="#34B37E"/>
  <path d="M65 28L70 42H58L65 28Z" fill="#34B37E"/>
  <circle cx="48" cy="53" r="21" fill="#FFFFFF" stroke="#21885D" stroke-width="4"/>
  <circle cx="40" cy="50" r="3.2" fill="#253041"/>
  <circle cx="56" cy="50" r="3.2" fill="#253041"/>
  <path d="M45 57L48 60L51 57" stroke="#21885D" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M23 54H31M65 54H73M24 60H31M65 60H72" stroke="#34B37E" stroke-width="2.6" stroke-linecap="round"/>
</svg>''',
    "appearance": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#8B6CE8" fill-opacity="0.14"/>
  <rect x="24" y="24" width="18" height="48" rx="6" fill="#FFFFFF" stroke="#6B4CC7" stroke-width="3.5"/>
  <path d="M24 34H32M24 44H30M24 54H32M24 64H30" stroke="#8B6CE8" stroke-width="3" stroke-linecap="round"/>
  <circle cx="62" cy="36" r="10" fill="#8B6CE8"/>
  <circle cx="62" cy="60" r="15" fill="#D7C9FA" stroke="#6B4CC7" stroke-width="3.5"/>
</svg>''',
    "body": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#EC6B99" fill-opacity="0.14"/>
  <circle cx="48" cy="48" r="24" fill="#FFF7F9" stroke="#CC4577" stroke-width="4"/>
  <circle cx="39" cy="44" r="3.5" fill="#253041"/>
  <circle cx="57" cy="44" r="3.5" fill="#253041"/>
  <circle cx="33" cy="52" r="4" fill="#F9B5CE"/>
  <circle cx="63" cy="52" r="4" fill="#F9B5CE"/>
  <path d="M40 56C43 61 53 61 56 56" stroke="#CC4577" stroke-width="3.5" stroke-linecap="round"/>
</svg>''',
    "colors": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#3B9AE1" fill-opacity="0.12"/>
  <path d="M48 22C33.6 22 22 33.2 22 47C22 60.8 33.6 72 48 72C53 72 56 69 56 65.5C56 63.8 55.3 62.3 54.3 61.2C53.3 60.1 52.8 58.9 52.8 57.5C52.8 54.8 55 52.6 57.7 52.6H63C69.1 52.6 74 47.7 74 41.6C74 30.8 62.4 22 48 22Z" fill="#FFFFFF" stroke="#2274B5" stroke-width="3.8"/>
  <circle cx="36" cy="42" r="5" fill="#F26B60"/>
  <circle cx="48" cy="34" r="5" fill="#F9C74F"/>
  <circle cx="60" cy="40" r="5" fill="#34B37E"/>
  <circle cx="36" cy="56" r="5" fill="#3B9AE1"/>
</svg>''',
    "daily": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#F2994A" fill-opacity="0.14"/>
  <circle cx="48" cy="50" r="23" fill="#FFFFFF" stroke="#D4751E" stroke-width="4"/>
  <path d="M48 37V50L57 55" stroke="#F2994A" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M28 28L35 23M68 28L61 23" stroke="#D4751E" stroke-width="4" stroke-linecap="round"/>
  <circle cx="48" cy="50" r="3" fill="#D4751E"/>
</svg>''',
    "family": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#EC6B99" fill-opacity="0.13"/>
  <circle cx="35" cy="39" r="8" fill="#3B9AE1"/>
  <circle cx="61" cy="39" r="8" fill="#EC6B99"/>
  <circle cx="48" cy="48" r="6.5" fill="#F2994A"/>
  <path d="M23 66C23 57 28 52 35 52C38 52 41 53 43 55" stroke="#2274B5" stroke-width="4.5" stroke-linecap="round"/>
  <path d="M73 66C73 57 68 52 61 52C58 52 55 53 53 55" stroke="#CC4577" stroke-width="4.5" stroke-linecap="round"/>
  <path d="M38 69C38 62 42 58 48 58C54 58 58 62 58 69" stroke="#D4751E" stroke-width="4.5" stroke-linecap="round"/>
</svg>''',
    "fruit": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#34B37E" fill-opacity="0.14"/>
  <path d="M48 34C38 30 27 38 27 51C27 64 36 74 44 74C46.5 74 47.5 73 48 73C48.5 73 49.5 74 52 74C60 74 69 64 69 51C69 38 58 30 48 34Z" fill="#F26B60" stroke="#D94E43" stroke-width="3.5"/>
  <path d="M48 34C48 27 52 22 57 21" stroke="#7A5230" stroke-width="3.8" stroke-linecap="round"/>
  <ellipse cx="41" cy="26" rx="7" ry="4" transform="rotate(24 41 26)" fill="#34B37E"/>
  <path d="M36 45C36 42 38 40 41 40" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>
</svg>''',
    "furniture": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#3B9AE1" fill-opacity="0.14"/>
  <path d="M22 47L48 26L74 47" stroke="#2274B5" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M28 45V71H68V45" fill="#FFFFFF" stroke="#2274B5" stroke-width="4" stroke-linejoin="round"/>
  <rect x="41" y="53" width="14" height="18" rx="3" fill="#3B9AE1"/>
  <circle cx="51" cy="62" r="1.8" fill="#FFFFFF"/>
</svg>''',
    "school": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#8B6CE8" fill-opacity="0.14"/>
  <path d="M24 34C32 30 42 31 48 36C54 31 64 30 72 34V66C64 62 54 63 48 68C42 63 32 62 24 66V34Z" fill="#FFFFFF" stroke="#6B4CC7" stroke-width="3.8" stroke-linejoin="round"/>
  <path d="M48 36V68" stroke="#8B6CE8" stroke-width="3.2"/>
  <path d="M31 44H41M31 52H41M55 44H65M55 52H65" stroke="#8B6CE8" stroke-width="3" stroke-linecap="round"/>
</svg>''',
    "toys": '''<svg class="artwork-svg" viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="48" cy="48" r="40" fill="#F26B60" fill-opacity="0.14"/>
  <rect x="24" y="49" width="22" height="22" rx="5" fill="#3B9AE1" stroke="#2274B5" stroke-width="3"/>
  <rect x="50" y="49" width="22" height="22" rx="5" fill="#34B37E" stroke="#21885D" stroke-width="3"/>
  <rect x="37" y="25" width="22" height="22" rx="5" fill="#F9C74F" stroke="#D4751E" stroke-width="3"/>
  <text x="48" y="41" text-anchor="middle" font-family="Fredoka, sans-serif" font-size="14" font-weight="700" fill="#7A4412">A</text>
  <text x="35" y="65" text-anchor="middle" font-family="Fredoka, sans-serif" font-size="14" font-weight="700" fill="#FFFFFF">B</text>
  <text x="61" y="65" text-anchor="middle" font-family="Fredoka, sans-serif" font-size="14" font-weight="700" fill="#FFFFFF">C</text>
</svg>''',
}

PALETTE_CYCLE = ["coral", "sky", "mint", "amber", "violet", "berry"]

TRACKS = [
    {"source": "1.mp3", "slug": "1", "audio": "lesson-01.mp3", "title": "Lesson 1", "cn": "英语启蒙 · 第 1 课", "category": "lesson", "palette": PALETTE_CYCLE[0]},
    {"source": "2.mp3", "slug": "2", "audio": "lesson-02.mp3", "title": "Lesson 2", "cn": "英语启蒙 · 第 2 课", "category": "lesson", "palette": PALETTE_CYCLE[1]},
    {"source": "3.mp3", "slug": "3", "audio": "lesson-03.mp3", "title": "Lesson 3", "cn": "英语启蒙 · 第 3 课", "category": "lesson", "palette": PALETTE_CYCLE[2]},
    {"source": "4.mp3", "slug": "4", "audio": "lesson-04.mp3", "title": "Lesson 4", "cn": "英语启蒙 · 第 4 课", "category": "lesson", "palette": PALETTE_CYCLE[3]},
    {"source": "5.mp3", "slug": "5", "audio": "lesson-05.mp3", "title": "Lesson 5", "cn": "英语启蒙 · 第 5 课", "category": "lesson", "palette": PALETTE_CYCLE[4]},
    {"source": "6.mp3", "slug": "6", "audio": "lesson-06.mp3", "title": "Lesson 6", "cn": "英语启蒙 · 第 6 课", "category": "lesson", "palette": PALETTE_CYCLE[5]},
    {"source": "7.mp3", "slug": "7", "audio": "lesson-07.mp3", "title": "Lesson 7", "cn": "英语启蒙 · 第 7 课", "category": "lesson", "palette": PALETTE_CYCLE[0]},
    {"source": "8.mp3", "slug": "8", "audio": "lesson-08.mp3", "title": "Lesson 8", "cn": "英语启蒙 · 第 8 课", "category": "lesson", "palette": PALETTE_CYCLE[1]},
    {"source": "9.mp3", "slug": "9", "audio": "lesson-09.mp3", "title": "Lesson 9", "cn": "英语启蒙 · 第 9 课", "category": "lesson", "palette": PALETTE_CYCLE[2]},
    {"source": "10.mp3", "slug": "10", "audio": "lesson-10.mp3", "title": "Lesson 10", "cn": "英语启蒙 · 第 10 课", "category": "lesson", "palette": PALETTE_CYCLE[3]},
    {"source": "Actions and movement.mp3", "slug": "actions", "audio": "actions-and-movement.mp3", "title": "Actions and Movement", "cn": "动作与运动", "category": "topic", "palette": "coral"},
    {"source": "Animals and pets part 1.mp3", "slug": "animals-1", "audio": "animals-and-pets-part-1.mp3", "title": "Animals and Pets · Part 1", "cn": "动物与宠物（上）", "category": "topic", "palette": "amber"},
    {"source": "Animals and pets part 2.mp3", "slug": "animals-2", "audio": "animals-and-pets-part-2.mp3", "title": "Animals and Pets · Part 2", "cn": "动物与宠物（下）", "category": "topic", "palette": "mint"},
    {"source": "Appearance and size.mp3", "slug": "appearance", "audio": "appearance-and-size.mp3", "title": "Appearance and Size", "cn": "外貌与大小", "category": "topic", "palette": "violet"},
    {"source": "Body and face.mp3", "slug": "body", "audio": "body-and-face.mp3", "title": "Body and Face", "cn": "身体与五官", "category": "topic", "palette": "berry"},
    {"source": "colors.mp3", "slug": "colors", "audio": "colors.mp3", "title": "Colors", "cn": "缤纷色彩", "category": "topic", "palette": "sky"},
    {"source": "Daily routines.mp3", "slug": "daily", "audio": "daily-routines.mp3", "title": "Daily Routines", "cn": "日常生活", "category": "topic", "palette": "amber"},
    {"source": "Family and people.mp3", "slug": "family", "audio": "family-and-people.mp3", "title": "Family and People", "cn": "家人与人物", "category": "topic", "palette": "berry"},
    {"source": "Fruit and vegetables.mp3", "slug": "fruit", "audio": "fruit-and-vegetables.mp3", "title": "Fruit and Vegetables", "cn": "水果与蔬菜", "category": "topic", "palette": "mint"},
    {"source": "Furniture and household objects.mp3", "slug": "furniture", "audio": "furniture-and-household-objects.mp3", "title": "Furniture and Household Objects", "cn": "家具与生活用品", "category": "topic", "palette": "sky"},
    {"source": "school and learning.mp3", "slug": "school", "audio": "school-and-learning.mp3", "title": "School and Learning", "cn": "校园与学习", "category": "topic", "palette": "violet"},
    {"source": "Toys and games.mp3", "slug": "toys", "audio": "toys-and-games.mp3", "title": "Toys and Games", "cn": "玩具与游戏", "category": "topic", "palette": "coral"},
]


def get_svg(track: dict) -> str:
    pal = PALETTES[track["palette"]]
    if track["category"] == "lesson":
        return lesson_svg(int(track["slug"]), pal["accent"], pal["deep"])
    return TOPIC_SVGS[track["slug"]]


def render_player_page(idx: int, track: dict, prev_track: dict, next_track: dict) -> str:
    pal = PALETTES[track["palette"]]
    badge_text = "核心课程" if track["category"] == "lesson" else "主题词汇"
    svg_art = get_svg(track)
    title_esc = html.escape(track["title"])
    cn_esc = html.escape(track["cn"])
    prev_title = html.escape(prev_track["title"])
    next_title = html.escape(next_track["title"])

    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#FFF9F0">
  <title>{title_esc} · {cn_esc} | 广州学而思 · 英语启蒙</title>
  <link rel="icon" type="image/png" href="../assets/xes-qmark.png">
  <link rel="preconnect" href="https://fonts.loli.net" crossorigin>
  <link rel="stylesheet" href="https://fonts.loli.net/css2?family=Fredoka:wght@600;700&family=ZCOOL+KuaiLe&display=swap">
  <link rel="stylesheet" href="../style.css">
  <style>
    :root {{
      --accent: {pal["accent"]};
      --accent-deep: {pal["deep"]};
      --accent-soft: {pal["soft"]};
      --accent-border: {pal["border"]};
    }}
  </style>
</head>
<body>
  <div class="app-shell">
    <header class="top-brand-bar">
      <a class="brand-ribbon" href="../index.html" aria-label="返回全部音频目录">
        <img class="brand-logo" src="../assets/xes-logo.png" alt="学而思">
        <span class="brand-sep" aria-hidden="true">|</span>
        <span class="brand-sub">广州学而思 · 英语启蒙</span>
      </a>
    </header>

    <main id="player-card" class="player-card">
      <div class="player-header">
        <span class="category-pill">{badge_text} · 快乐听</span>
        <span class="track-index">{idx + 1:02d} / {len(TRACKS):02d}</span>
      </div>

      <div class="artwork-stage">
        <div class="artwork-ring" aria-hidden="true"></div>
        {svg_art}
      </div>

      <div class="track-meta">
        <h1 class="track-title" lang="en">{title_esc}</h1>
        <p class="track-cn">{cn_esc}</p>
        <p class="track-tip">戴上小耳朵，跟着音频大声读一读吧！</p>
      </div>

      <div class="waveform" aria-hidden="true">
        <span></span><span></span><span></span><span></span><span></span>
        <span></span><span></span><span></span><span></span>
      </div>

      <audio id="audio-el" preload="metadata" playsinline src="../audio/{track["audio"]}"></audio>

      <div class="progress-block">
        <div id="progress-track" class="progress-track" role="slider" aria-label="播放进度">
          <div id="progress-fill" class="progress-fill"></div>
          <div id="progress-thumb" class="progress-thumb"></div>
        </div>
        <div class="time-row">
          <span id="time-current">00:00</span>
          <span id="time-duration">00:00</span>
        </div>
      </div>

      <div class="controls-main">
        <button id="btn-back" class="btn-skip" type="button" aria-label="后退 5 秒">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>
          <span>-5s</span>
        </button>

        <button id="btn-play" class="btn-play" type="button" aria-label="播放音频">
          <svg class="icon-play" viewBox="0 0 24 24"><path d="M7 5.2v13.6c0 1 .9 1.6 1.8 1.1l11.1-6.8c.8-.5.8-1.7 0-2.2L8.8 4.1C7.9 3.6 7 4.2 7 5.2z"/></svg>
          <svg class="icon-pause" viewBox="0 0 24 24"><rect x="6" y="5" width="4.5" height="14" rx="1.8"/><rect x="13.5" y="5" width="4.5" height="14" rx="1.8"/></svg>
        </button>

        <button id="btn-forward" class="btn-skip" type="button" aria-label="前进 5 秒">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><path d="M21 3v5h-5"/></svg>
          <span>+5s</span>
        </button>
      </div>

      <div class="controls-extra">
        <button id="btn-speed" class="chip-btn" type="button">语速 1x</button>
        <button id="btn-loop" class="chip-btn" type="button" aria-pressed="false">单曲循环</button>
      </div>

      <div id="status-text" class="status-text" aria-live="polite">准备就绪，点击播放开始学习吧</div>
    </main>

    <nav class="nav-bar" aria-label="切换上下节音频">
      <a class="nav-card prev" href="./{prev_track["slug"]}.html">
        <span class="nav-label">← 上一个</span>
        <span class="nav-title">{prev_title}</span>
      </a>
      <a class="nav-card next" href="./{next_track["slug"]}.html">
        <span class="nav-label">下一个 →</span>
        <span class="nav-title">{next_title}</span>
      </a>
    </nav>

    <div class="all-link-wrap">
      <a class="all-link-btn" href="../index.html">
        <span>查看全部 {len(TRACKS)} 个音频目录</span>
      </a>
    </div>

    <footer class="site-footer">
      <p class="footer-cheer">每天进步一点点，快乐英语伴成长！</p>
      <div class="footer-brand">
        <img class="footer-logo" src="../assets/xes-logo.png" alt="学而思">
        <span class="footer-brand-sub">广州学而思 · 少儿英语启蒙伴学</span>
      </div>
    </footer>
  </div>

  <script src="../player.js" defer></script>
</body>
</html>
'''


def render_tile(track: dict) -> str:
    pal = PALETTES[track["palette"]]
    svg_art = get_svg(track)
    title_esc = html.escape(track["title"])
    cn_esc = html.escape(track["cn"])
    return f'''      <a class="audio-tile" href="./p/{track["slug"]}.html" style="--tile-accent:{pal["accent"]};--tile-deep:{pal["deep"]};--tile-soft:{pal["soft"]};--tile-border:{pal["border"]};">
        <div class="tile-top">
          <div class="tile-icon">{svg_art}</div>
          <span class="tile-play-badge" aria-hidden="true">
            <svg viewBox="0 0 24 24"><path d="M7 5.2v13.6c0 1 .9 1.6 1.8 1.1l11.1-6.8c.8-.5.8-1.7 0-2.2L8.8 4.1C7.9 3.6 7 4.2 7 5.2z"/></svg>
          </span>
        </div>
        <div class="tile-en" lang="en">{title_esc}</div>
        <div class="tile-cn">{cn_esc}</div>
      </a>'''


def render_index_page() -> str:
    lessons = [t for t in TRACKS if t["category"] == "lesson"]
    topics = [t for t in TRACKS if t["category"] == "topic"]
    lesson_tiles = "\n".join(render_tile(t) for t in lessons)
    topic_tiles = "\n".join(render_tile(t) for t in topics)

    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#FFF9F0">
  <title>英语启蒙 · 快乐听 | 广州学而思</title>
  <link rel="icon" type="image/png" href="./assets/xes-qmark.png">
  <link rel="preconnect" href="https://fonts.loli.net" crossorigin>
  <link rel="stylesheet" href="https://fonts.loli.net/css2?family=Fredoka:wght@600;700&family=ZCOOL+KuaiLe&display=swap">
  <link rel="stylesheet" href="./style.css">
</head>
<body>
  <div class="app-shell">
    <header class="hero-home">
      <div class="brand-ribbon">
        <img class="brand-logo" src="./assets/xes-logo.png" alt="学而思">
        <span class="brand-sep" aria-hidden="true">|</span>
        <span class="brand-sub">广州学而思 · 英语启蒙</span>
      </div>
      <h1 class="hero-title">
        <span class="title-primary">英语启蒙</span><span class="title-dot">·</span><span class="title-accent">快乐听</span>
      </h1>
      <p class="hero-subtitle" lang="en">Listen, Speak &amp; Grow!</p>
      <p class="hero-guide">点击任意卡片，进入专属音频播放页</p>
    </header>

    <div class="filter-tabs" role="tablist" aria-label="音频分类筛选">
      <button class="filter-tab is-active" type="button" data-filter="all">全部 ({len(TRACKS)})</button>
      <button class="filter-tab" type="button" data-filter="lesson">核心课程 ({len(lessons)})</button>
      <button class="filter-tab" type="button" data-filter="topic">主题词汇 ({len(topics)})</button>
    </div>

    <main>
      <section data-group="lesson">
        <div class="section-heading">
          <h2>核心课程 · Lessons</h2>
          <span class="section-count">共 {len(lessons)} 节</span>
        </div>
        <div class="audio-grid">
{lesson_tiles}
        </div>
      </section>

      <section data-group="topic">
        <div class="section-heading">
          <h2>主题词汇 · Topics</h2>
          <span class="section-count">共 {len(topics)} 个主题</span>
        </div>
        <div class="audio-grid">
{topic_tiles}
        </div>
      </section>
    </main>

    <footer class="site-footer">
      <p class="footer-cheer">每天进步一点点，快乐英语伴成长！</p>
      <div class="footer-brand">
        <img class="footer-logo" src="./assets/xes-logo.png" alt="学而思">
        <span class="footer-brand-sub">广州学而思 · 少儿英语启蒙伴学</span>
      </div>
    </footer>
  </div>

  <script>
    (() => {{
      const tabs = document.querySelectorAll('.filter-tab');
      const groups = document.querySelectorAll('section[data-group]');
      tabs.forEach((tab) => {{
        tab.addEventListener('click', () => {{
          const filter = tab.dataset.filter;
          tabs.forEach((t) => t.classList.toggle('is-active', t === tab));
          groups.forEach((g) => {{
            g.style.display = (filter === 'all' || g.dataset.group === filter) ? '' : 'none';
          }});
        }});
      }});
    }})();
  </script>
</body>
</html>
'''


def main() -> None:
    AUDIO_OUT_DIR.mkdir(parents=True, exist_ok=True)
    PAGES_OUT_DIR.mkdir(parents=True, exist_ok=True)

    catalog = []
    for idx, track in enumerate(TRACKS):
        src_file = SOURCE_AUDIO_DIR / track["source"]
        if not src_file.exists():
            raise FileNotFoundError(f"Missing source audio: {src_file}")
        dst_file = AUDIO_OUT_DIR / track["audio"]
        shutil.copy2(src_file, dst_file)

        prev_track = TRACKS[(idx - 1) % len(TRACKS)]
        next_track = TRACKS[(idx + 1) % len(TRACKS)]
        page_html = render_player_page(idx, track, prev_track, next_track)
        (PAGES_OUT_DIR / f"{track['slug']}.html").write_text(page_html, encoding="utf-8")

        catalog.append({
            "index": idx + 1,
            "source_name": Path(track["source"]).stem,
            "source_file": track["source"],
            "slug": track["slug"],
            "audio_file": f"audio/{track['audio']}",
            "page_path": f"p/{track['slug']}.html",
            "url": f"{BASE_URL}/p/{track['slug']}.html",
            "title": track["title"],
            "cn_title": track["cn"],
            "category": track["category"],
        })

    (SITE_DIR / "index.html").write_text(render_index_page(), encoding="utf-8")
    (SITE_DIR / "catalog.json").write_text(
        json.dumps({"base_url": BASE_URL, "count": len(catalog), "tracks": catalog}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Built {len(catalog)} audio pages + index.html + catalog.json successfully.")


if __name__ == "__main__":
    main()
