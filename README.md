# 📚 What Should I Read? — Telegram Novel Recommendation Bot

A smart Telegram bot that helps users discover Persian novels based on their favorite genres.  
It scrapes live data from Persian book platforms like **Ketabnak.com**, offering detailed book info and an interactive chat experience.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Telegram](https://img.shields.io/badge/Telegram-Bot-0088cc.svg)
![SQLite](https://img.shields.io/badge/Database-SQLite-green.svg)
![BeautifulSoup](https://img.shields.io/badge/Scraping-BeautifulSoup4-orange.svg)

---

## ✨ Features

- 🔍 **Smart Book Discovery** – Get book recommendations based on your selected genres  
- 📖 **Rich Book Details** – View title, author, summary, rating, and direct source links  
- 🇮🇷 **Persian Book Database** – Powered by real-time scraping from **Ketabnak.com**  
- 🤖 **Interactive Navigation** – Browse through results with inline Telegram buttons  
- 💾 **Local Storage** – Uses **SQLite** for efficient and lightweight data management  
- ⚡ **Real-Time Updates** – Always fetches the latest book data from online sources  

---

## 🚀 Quick Start

### 🧩 Prerequisites
- **Python 3.8+**
- **Telegram Bot Token** (from [@BotFather](https://t.me/BotFather))

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Telegram Bot Token

### 📋 Requirements
- aiogram==3.22.0
- requests==2.32.3
- beautifulsoup4==4.14.2
- lxml==5.3.0
- sqlite3

## 📁 Project Structure
```bash
WhatShouldIRead/
├── bot.py
├── scraper.py 
├── test.py
├── requirements.txt
└── data/
    ├── WhatShouldIRead.db
    ├── genres.json
    └── books.json
