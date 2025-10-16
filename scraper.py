import requests
from bs4 import BeautifulSoup
import json
import sqlite3
import time

# connect to database
conn = sqlite3.connect("data/WhatShouldiRead.db")
cursor = conn.cursor()

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/114.0.0.0 Safari/537.36"
}

url = "https://ketabnak.com/cat/10/%D8%B1%D9%85%D8%A7%D9%86-%D9%88-%D8%AF%D8%A7%D8%B3%D8%AA%D8%A7%D9%86"
response = requests.get(url, headers=headers)

if response.status_code != 200:
    print("❌ Scaper ran into a problem, HTTP Status:", response.status_code)
    exit()

soup = BeautifulSoup(response.content, "html.parser")

genres = []
for genre_div in soup.find_all("div", class_="title"):
    # genre's name
    name_tag = genre_div.find("span")
    name = name_tag.text.strip() if name_tag else "Unknown Name"

    # genre's books count
    count_tag = genre_div.find("div", class_="float-re-flow desc has-digit")
    count = count_tag.text.strip() if count_tag else "Unknown Number"

    # genre's description
    desc_tag = genre_div.find("div", class_="details")
    description = desc_tag.text.strip() if desc_tag else "No Description"

    # genre's link
    parent_a = genre_div.find_previous("a")
    if parent_a and parent_a.has_attr("href"):
        href = parent_a["href"]
        link = href if href.startswith("http") else "https://ketabnak.com" + href
    else:
        link = None

    genres.append({
        "name": name,
        "count": count,
        "description": description,
        "link": link
    })

    cursor.execute("""
    INSERT OR IGNORE INTO genres (name, count, description, link)
    VALUES (?, ?, ?, ?)
    """, (name, count, description, link))
    
print("✅ Found genres:", len(genres))

with open("data/genres.json", "w", encoding="utf-8") as file:
    json.dump(genres, file, ensure_ascii=False, indent=2)

all_books = {}

for genre in genres:
    url = genre["link"]
    name = genre["name"]

    print(f"📚 Scraping books for genre: {name}")

    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print("❌ Problem with:", genre["name"])
        continue
    
    soup = BeautifulSoup(response.content, "html.parser")

    books = []
    for item in soup.select(".book-item"):
        try:
            # book title
            title_tag = item.select_one(".title")
            title = title_tag.text.strip() if title_tag else "Unknown"

            # book author
            author_tag = item.select_one(".author")
            author = author_tag.text.strip() if author_tag else "Unknown"

            # book link
            link_tag = item.select_one("a")
            if not link_tag:
                continue
            link = link_tag["href"]

            response = requests.get(link, headers=headers)
            if response.status_code != 200:
                print("❌ Problem with:", title)

            book_soup = BeautifulSoup(response.content, "html.parser")

            # book summary
            summary_tag = book_soup.select_one("div.editable-long[itemprop='description']")
            summary = summary_tag.get_text(strip=True, separator="\n") if summary_tag else "Unknown"

            # book rating
            rating_tag = book_soup.select_one("span.rating-dark")
            rating = rating_tag.text.strip() if rating_tag else "Unknown"

            books.append({"title": title, "author": author, "summary": summary, "rating": rating, "link": link})

            cursor.execute("SELECT id FROM genres WHERE name=?", (name,))
            genre_row = cursor.fetchone()
            genre_id = genre_row[0] if genre_row else None

            if genre_id is None:
                cursor.execute("INSERT INTO genres (name) VALUES (?)", (name,))
                genre_id = cursor.lastrowid

            cursor.execute("""
            INSERT OR IGNORE INTO books (title, author, summary, rating, link, genre_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (title, author, summary, rating, link, genre_id))

        except Exception as e:
            print(f"⚠️ Error scraping book: {e}")
            continue
    
    all_books[name] = books
    print(f"✅ Found {len(books)} books in '{name}'")


with open("data/books.json", "w", encoding="utf-8") as file:
    json.dump(all_books, file, ensure_ascii=False, indent=2)

print("✅ All genres scraped successfully!")

conn.commit()
conn.close()