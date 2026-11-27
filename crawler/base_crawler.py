"""
Base Crawler untuk EVENTFIND
Menyediakan fungsionalitas dasar HTTP request, User-Agent, delay kesopanan,
dan parsing HTML untuk semua crawler sumber event.
Kelompok 10 - Penelusuran Informasi
"""

import logging
import time
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from config.settings import REQUEST_DELAY, REQUEST_TIMEOUT, USER_AGENT

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")


class BaseCrawler(ABC):
    """Kelas abstrak dasar untuk semua modul crawler sumber event."""

    def __init__(self, source_name: str, base_url: str):
        self.source_name = source_name
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "id,en-US;q=0.9,en;q=0.8",
        })
        self.logger = logging.getLogger(self.__class__.__name__)
        self.crawled_count = 0
        self.error_count = 0

    def polite_delay(self, delay_seconds: Optional[float] = None) -> None:
        """Memberikan jeda waktu antar-request agar mematuhi etika crawling."""
        sleep_time = delay_seconds if delay_seconds is not None else REQUEST_DELAY
        time.sleep(sleep_time)

    def fetch_url(self, url: str, method: str = "GET", **kwargs) -> Optional[requests.Response]:
        """Melakukan request HTTP aman dengan timeout dan penanganan error."""
        try:
            timeout = kwargs.pop("timeout", REQUEST_TIMEOUT)
            if method.upper() == "POST":
                response = self.session.post(url, timeout=timeout, **kwargs)
            else:
                response = self.session.get(url, timeout=timeout, **kwargs)

            if response.status_code == 200:
                return response
            else:
                self.logger.warning("Request ke %s menghasilkan status %d", url, response.status_code)
                return None
        except requests.RequestException as e:
            self.logger.error("Gagal melakukan request ke %s: %s", url, e)
            self.error_count += 1
            return None

    def parse_html(self, html_content: str) -> BeautifulSoup:
        """Helper untuk membuat objek BeautifulSoup dari string HTML."""
        return BeautifulSoup(html_content, "html.parser")

    @abstractmethod
    def crawl(self, max_documents: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Metode utama crawling yang harus diimplementasikan oleh setiap subclass.
        Mengembalikan daftar dokumen event dalam format dictionary standar:
        - title: str
        - content: str
        - event_date: str
        - event_location: str
        - category: str
        - performers: str
        - source_name: str
        - source_url: str
        - crawled_at: str
        """
        pass
