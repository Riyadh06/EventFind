"""
EventBanget Crawler untuk EVENTFIND
Mengumpulkan data agenda event budaya, seni, musik, dan bazaar di Indonesia dari EventBanget.com.
Kelompok 10 - Penelusuran Informasi
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
import xml.etree.ElementTree as ET

from crawler.base_crawler import BaseCrawler


class EventBangetCrawler(BaseCrawler):
    """Crawler khusus sumber EventBanget.com."""

    def __init__(self):
        super().__init__(source_name="EventBanget", base_url="https://eventbanget.com")

    def _clean_text(self, text: Optional[str]) -> str:
        if not text:
            return ""
        return " ".join(text.split()).strip()

    def fetch_event_urls_from_sitemap(self) -> List[str]:
        """Mengambil seluruh URL event dari sitemap.xml."""
        sitemap_url = f"{self.base_url}/sitemap.xml"
        resp = self.fetch_url(sitemap_url)
        if not resp:
            return []

        try:
            root = ET.fromstring(resp.content)
            urls = []
            for elem in root.iter():
                if elem.tag.endswith("loc") and elem.text:
                    url = elem.text.strip()
                    if "/events/" in url:
                        urls.append(url)
            self.logger.info("Ditemukan %d URL event di sitemap EventBanget", len(urls))
            return urls
        except Exception as e:
            self.logger.error("Gagal mem-parsing sitemap XML EventBanget: %s", e)
            return []

    def fetch_event_detail(self, url: str) -> Optional[Dict[str, Any]]:
        """Mengekstrak informasi detail dari halaman event EventBanget."""
        resp = self.fetch_url(url)
        if not resp:
            return None

        soup = self.parse_html(resp.text)

        # Judul Event
        h1 = soup.find("h1")
        title = h1.get_text(strip=True) if h1 else ""
        if not title:
            meta_title = soup.find("meta", property="og:title")
            title = meta_title["content"].split("|")[0].strip() if meta_title and meta_title.get("content") else ""

        if not title:
            return None

        # Deskripsi / Konten
        content = ""
        meta_desc = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", property="og:description")
        if meta_desc and meta_desc.get("content"):
            content = meta_desc["content"].strip()

        # Ekstraksi informasi atribut (tanggal, lokasi, kategori) dari elemen teks
        event_date = ""
        event_location = ""
        category = "Budaya & Hiburan"
        performers = ""

        # Cari teks lokasi dan tanggal
        all_text_elements = soup.find_all(["div", "p", "span"])
        for el in all_text_elements:
            txt = el.get_text(strip=True)
            if "Lokasi" in txt and not event_location:
                # Ambil teks setelah kata lokasi
                cleaned_loc = txt.replace("Lokasi", "").replace("Buka di Google Maps ↗", "").strip()
                if cleaned_loc and len(cleaned_loc) < 150:
                    event_location = cleaned_loc
            if any(day in txt for day in ["Sen,", "Sel,", "Rab,", "Kam,", "Jum,", "Sab,", "Min,"]) and not event_date:
                if len(txt) < 80:
                    event_date = txt
            if any(cat in txt for cat in ["Bazaar", "Kuliner", "Musik", "Seni", "Budaya", "Workshop", "Pameran", "Festival"]):
                if len(txt) < 50:
                    category = txt

        # Ambil paragraf artikel/deskripsi lengkap
        paragraphs = soup.find_all("p")
        full_paras = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 20]
        if full_paras:
            content_from_paras = " ".join(full_paras)
            if len(content_from_paras) > len(content):
                content = content_from_paras

        title = self._clean_text(title)
        content = self._clean_text(content)
        if not content:
            content = f"{title} merupakan event {category} di {event_location or 'Indonesia'} pada {event_date}."

        return {
            "title": title,
            "content": content,
            "event_date": event_date or "Lihat jadwal event",
            "event_location": event_location or "Indonesia",
            "category": category,
            "performers": performers or "Pengisi Acara Tertera di Event",
            "source_name": self.source_name,
            "source_url": url,
            "crawled_at": datetime.now().isoformat(),
        }

    def crawl(self, max_documents: Optional[int] = None) -> List[Dict[str, Any]]:
        """Menjalankan proses crawling untuk EventBanget.com."""
        self.logger.info("Memulai crawling EventBanget.com...")
        urls = self.fetch_event_urls_from_sitemap()
        documents = []

        for url in urls:
            if max_documents and len(documents) >= max_documents:
                break

            doc = self.fetch_event_detail(url)
            if doc:
                documents.append(doc)
                self.crawled_count += 1

            self.polite_delay(0.4)

        self.logger.info("Selesai crawling EventBanget. Total dikumpulkan: %d dokumen", len(documents))
        return documents
