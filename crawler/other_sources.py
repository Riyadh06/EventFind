"""
Other Sources Crawler untuk EVENTFIND
Mengumpulkan data agenda event seni, musik, pensi (pentas seni), dan pameran/expo
dari sumber publik tambahan seperti EventKampus.com.
Kelompok 10 - Penelusuran Informasi
"""

import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Set

from crawler.base_crawler import BaseCrawler


class OtherSourcesCrawler(BaseCrawler):
    """Crawler untuk sumber event publik tambahan (EventKampus seni & musik)."""

    def __init__(self):
        super().__init__(source_name="EventKampus", base_url="https://eventkampus.com")

    def _clean_text(self, text: Optional[str]) -> str:
        if not text:
            return ""
        return " ".join(text.split()).strip()

    def fetch_category_event_urls(self, category_slug: str, max_pages: int = 3) -> Set[str]:
        """Mengambil link detail event dari halaman kategori tertentu."""
        collected_urls = set()
        for page in range(1, max_pages + 1):
            url = f"{self.base_url}/event/kategori/{category_slug}?page={page}"
            resp = self.fetch_url(url)
            if not resp:
                break

            soup = self.parse_html(resp.text)
            links = soup.find_all("a", href=re.compile(r"/event/detail/\d+/"))
            for a in links:
                href = a.get("href", "")
                if href:
                    if href.startswith("/"):
                        href = f"{self.base_url}{href}"
                    collected_urls.add(href)

            self.polite_delay(0.4)

        return collected_urls

    def fetch_event_detail(self, url: str, default_category: str = "Musik & Seni") -> Optional[Dict[str, Any]]:
        """Mengekstrak informasi detail event dari halaman detail EventKampus."""
        resp = self.fetch_url(url)
        if not resp:
            return None

        soup = self.parse_html(resp.text)

        # Judul Event
        title = ""
        if soup.title and soup.title.string:
            title = soup.title.string.split("|")[0].split("-")[0].strip()

        if not title:
            h1 = soup.find("h1") or soup.find("h2")
            if h1:
                title = h1.get_text(strip=True)

        if not title:
            return None

        # Deskripsi & Konten
        content = ""
        meta_desc = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", property="og:description")
        if meta_desc and meta_desc.get("content"):
            content = meta_desc["content"].strip()

        # Ambil seluruh paragraf dan teks isi event
        body_text_blocks = []
        for p in soup.find_all(["p", "li"]):
            t = p.get_text(strip=True)
            if len(t) > 25 and not any(bad in t.lower() for bad in ["javascript", "copyright", "hak cipta", "cookie"]):
                body_text_blocks.append(t)

        if body_text_blocks:
            merged_body = " ".join(body_text_blocks)
            if len(merged_body) > len(content):
                content = merged_body

        # Ekstraksi lokasi dan tanggal dari metadata atau URL
        event_location = "Indonesia"
        event_date = "Lihat detail event"
        category = default_category
        performers = "Pengisi Acara Kampus / Komunitas"

        # Cek kota atau tempat
        for tag in soup.find_all(["span", "div", "td", "li"]):
            txt = tag.get_text(strip=True)
            if "Kota" in txt and len(txt) < 50:
                event_location = txt.replace("Kota", "").strip(" :")
            elif "Tanggal" in txt and len(txt) < 60:
                event_date = txt.replace("Tanggal", "").strip(" :")
            elif "Kategori" in txt and len(txt) < 50:
                category = txt.replace("Kategori", "").strip(" :")

        title = self._clean_text(title)
        content = self._clean_text(content)
        if not content:
            content = f"{title} merupakan agenda {category} yang diselenggarakan di {event_location}."

        return {
            "title": title,
            "content": content,
            "event_date": event_date,
            "event_location": event_location,
            "category": category,
            "performers": performers,
            "source_name": self.source_name,
            "source_url": url,
            "crawled_at": datetime.now().isoformat(),
        }

    def crawl(self, max_documents: Optional[int] = 100) -> List[Dict[str, Any]]:
        """Menjalankan proses crawling event seni dan budaya dari EventKampus."""
        self.logger.info("Memulai crawling EventKampus...")
        categories = [
            ("musik", "Musik & Konser"),
            ("pensi", "Pentas Seni & Budaya"),
            ("expo", "Pameran & Expo"),
        ]

        all_urls: Dict[str, str] = {}
        for cat_slug, cat_label in categories:
            urls = self.fetch_category_event_urls(cat_slug, max_pages=3)
            for u in urls:
                if u not in all_urls:
                    all_urls[u] = cat_label

        self.logger.info("Ditemukan %d URL event unik dari EventKampus", len(all_urls))

        documents = []
        for url, cat_label in all_urls.items():
            if max_documents and len(documents) >= max_documents:
                break

            doc = self.fetch_event_detail(url, default_category=cat_label)
            if doc:
                documents.append(doc)
                self.crawled_count += 1

            self.polite_delay(0.3)

        self.logger.info("Selesai crawling EventKampus. Total dikumpulkan: %d dokumen", len(documents))
        return documents
