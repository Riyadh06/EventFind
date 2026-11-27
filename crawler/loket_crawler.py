"""
Loket.com Crawler untuk EVENTFIND
Mengumpulkan data agenda event seni, musik, budaya, dan hiburan dari Loket.com
menggunakan perpaduan API discovery/search publik dan ekstraksi metadata Schema.org JSON-LD.
Kelompok 10 - Penelusuran Informasi
"""

import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Set

from crawler.base_crawler import BaseCrawler


class LoketCrawler(BaseCrawler):
    """Crawler khusus sumber Loket.com."""

    def __init__(self):
        super().__init__(source_name="Loket.com", base_url="https://www.loket.com")
        self.api_base = "https://rest.loket.com/fusio/api/v1/public"

    def _clean_text(self, text: Optional[str]) -> str:
        """Membersihkan whitespace dan tag sisa dari teks."""
        if not text:
            return ""
        return " ".join(text.split()).strip()

    def fetch_event_urls_from_discover(self, max_pages: int = 6) -> List[Dict[str, Any]]:
        """Mengambil daftar ringkas event dari API discover Loket."""
        events_found = []
        for page in range(1, max_pages + 1):
            self.logger.info("Mengambil Loket discover halaman %d...", page)
            url = f"{self.api_base}/discover"
            resp = self.fetch_url(url, params={"p": page, "ps": 50})
            if not resp:
                break
            try:
                data = resp.json()
                items = data.get("result", {}).get("data", [])
                if not items:
                    break
                for item in items:
                    link = item.get("link")
                    if link:
                        events_found.append({
                            "url": link,
                            "title": item.get("event_name", ""),
                            "initial_loc": item.get("location", {}).get("name", "") if isinstance(item.get("location"), dict) else "",
                            "organizer": item.get("organization_name", ""),
                        })
            except Exception as e:
                self.logger.error("Error parsing JSON discover page %d: %s", page, e)
                break
            self.polite_delay(0.5)

        return events_found

    def fetch_event_urls_from_search(self) -> List[Dict[str, Any]]:
        """Mengambil event bertema seni, budaya, festival, dan hiburan melalui API pencarian."""
        keywords = [
            "festival", "konser", "musik", "budaya", "seni", "teater",
            "pameran", "tari", "bazaar", "workshop", "komedi", "standup",
            "wayang", "orkestra", "jazz", "rock", "indie", "pop", "dangdut",
            "kuliner", "hiburan", "jakarta", "bandung", "jogja", "bali",
            "surabaya", "semarang", "medan", "makassar", "solo"
        ]
        events_found = []
        url = f"{self.api_base}/search"

        for kw in keywords:
            resp = self.fetch_url(url, method="POST", json={"query": kw})
            if resp:
                try:
                    data = resp.json()
                    items = data.get("result", {}).get("event", [])
                    for item in items:
                        link = item.get("url")
                        if link:
                            loc_info = item.get("location", {})
                            loc_str = ""
                            if isinstance(loc_info, dict):
                                loc_parts = [loc_info.get("name", ""), loc_info.get("district", ""), loc_info.get("province", "")]
                                loc_str = ", ".join([p for p in loc_parts if p])

                            events_found.append({
                                "url": link,
                                "title": item.get("name", ""),
                                "initial_loc": loc_str,
                                "organizer": "",
                            })
                except Exception as e:
                    self.logger.error("Error parsing search keyword '%s': %s", kw, e)
            self.polite_delay(0.3)

        return events_found

    def fetch_event_detail(self, event_info: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Mengambil halaman detail event Loket untuk mengekstrak deskripsi dan data lengkap."""
        url = event_info["url"]
        resp = self.fetch_url(url)
        if not resp:
            return None

        soup = self.parse_html(resp.text)

        title = event_info.get("title", "")
        content = ""
        event_date = ""
        event_location = event_info.get("initial_loc", "")
        category = "Seni & Hiburan"
        performers = event_info.get("organizer", "")

        # Ekstraksi dari JSON-LD jika tersedia (format Schema.org)
        for s in soup.find_all("script", type="application/ld+json"):
            try:
                ld = json.loads(s.string)
                if isinstance(ld, dict) and ld.get("@type") == "Event":
                    if not title and ld.get("name"):
                        title = ld["name"]
                    if ld.get("description"):
                        content = ld["description"]
                    if ld.get("startDate"):
                        event_date = ld["startDate"]
                    if isinstance(ld.get("location"), list) and ld["location"]:
                        loc = ld["location"][0]
                        loc_name = loc.get("name", "")
                        addr = loc.get("address", {})
                        street = addr.get("streetAddress", "") if isinstance(addr, dict) else ""
                        event_location = f"{loc_name}, {street}".strip(", ")
                    elif isinstance(ld.get("location"), dict):
                        event_location = ld["location"].get("name", event_location)
                    if ld.get("organizer", {}).get("name"):
                        performers = ld["organizer"]["name"]
                elif isinstance(ld, dict) and ld.get("@type") == "ItemList":
                    for item in ld.get("itemListElement", []):
                        if isinstance(item, dict) and item.get("name"):
                            category = item["name"]
                            break
            except Exception:
                continue

        # Fallback ekstraksi dari meta tags & HTML jika JSON-LD belum lengkap
        if not title:
            h1 = soup.find("h1")
            title = h1.text.strip() if h1 else soup.title.text.strip() if soup.title else "Event Loket"
            title = title.replace("Tiket ", "").replace(" | Beli Online di Loket.com", "").strip()

        if not content:
            meta_desc = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", attrs={"property": "og:description"})
            if meta_desc and meta_desc.get("content"):
                content = meta_desc["content"]

        # Gabungkan teks konten tambahan dari body halaman
        desc_div = soup.find("div", class_="event-description") or soup.find("section", class_="description")
        if desc_div:
            extra_text = desc_div.get_text(" ", strip=True)
            if extra_text and len(extra_text) > len(content):
                content = extra_text

        # Bersihkan data
        title = self._clean_text(title)
        content = self._clean_text(content)
        if not content:
            content = f"{title} diselenggarakan di {event_location} pada {event_date}."

        return {
            "title": title,
            "content": content,
            "event_date": event_date or "Lihat tautan event",
            "event_location": event_location or "Indonesia",
            "category": category,
            "performers": performers or "Penyelenggara / Pengisi Acara",
            "source_name": self.source_name,
            "source_url": url,
            "crawled_at": datetime.now().isoformat(),
        }

    def crawl(self, max_documents: Optional[int] = 250) -> List[Dict[str, Any]]:
        """Menjalankan proses crawling menyeluruh untuk Loket.com."""
        self.logger.info("Memulai crawling Loket.com...")
        all_candidates: Dict[str, Dict[str, Any]] = {}

        # 1. Ambil dari discover API
        for item in self.fetch_event_urls_from_discover(max_pages=6):
            all_candidates[item["url"]] = item

        # 2. Ambil dari search API
        for item in self.fetch_event_urls_from_search():
            if item["url"] not in all_candidates:
                all_candidates[item["url"]] = item

        self.logger.info("Total kandidat URL unik Loket.com: %d", len(all_candidates))

        documents = []
        for url, item in all_candidates.items():
            if max_documents and len(documents) >= max_documents:
                break

            doc = self.fetch_event_detail(item)
            if doc and doc.get("title") and doc.get("content"):
                documents.append(doc)
                self.crawled_count += 1
                if len(documents) % 25 == 0:
                    self.logger.info("Loket.com berhasil mengumpulkan %d dokumen...", len(documents))

            self.polite_delay(0.2)

        self.logger.info("Selesai crawling Loket.com. Total dikumpulkan: %d dokumen", len(documents))
        return documents
