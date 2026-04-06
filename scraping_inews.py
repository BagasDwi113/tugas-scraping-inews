import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import os

def jalan_scraping():
    url = "https://www.inews.id/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    }

    print(f"--- Memulai Scraping iNews: {url} ---")

    try:
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        list_berita = []

        # Mencari elemen judul berita
        items = soup.select('.title-news, .title-content, h2, h3')

        for item in items:
            judul = item.get_text(strip=True)
            link_tag = item.find('a') if item.name != 'a' else item
            if not link_tag:
                link_tag = item.find_parent('a')

            if len(judul) > 15 and link_tag:
                href = link_tag.get('href')
                if not href: continue
                
                full_link = href if href.startswith('http') else "https://www.inews.id" + href
                
                # Filter kategori berita
                if any(x in full_link for x in ['/news/', '/daerah/', '/ekbis/', '/sport/']):
                    if not any(d['Judul'] == judul for d in list_berita):
                        list_berita.append({
                            'Judul': judul,
                            'Link': full_link
                        })

        return list_berita

    except Exception as e:
        print(f"❌ Terjadi kesalahan: {e}")
        return []

if __name__ == "__main__":
    data_berita = jalan_scraping()
    
    if data_berita:
        print(f"✅ Berhasil mengambil {len(data_berita)} berita.")

        # 1. Simpan ke JSON
        with open('data_berita.json', 'w', encoding='utf-8') as f:
            json.dump(data_berita, f, ensure_ascii=False, indent=4)
        print("📁 File JSON berhasil disimpan: data_berita.json")

        # 2. Simpan ke CSV (Menggunakan Pandas)
        df = pd.DataFrame(data_berita)
        df.to_csv('data_berita.csv', index=False, encoding='utf-8')
        print("📁 File CSV berhasil disimpan: data_berita.csv")
        
    else:
        print("❌ Tidak ada data untuk disimpan.")