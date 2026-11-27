"""
Text Preprocessing Module untuk EVENTFIND
Melakukan pemrosesan teks Bahasa Indonesia:
1. Case Folding
2. Cleaning (Pembersihan URL, HTML, tanda baca, simbol, angka)
3. Tokenization
4. Stopword Removal
5. Stemming (Sastrawi dengan Stemming Cache/Memoization untuk akselerasi performa)
Kelompok 10 - Penelusuran Informasi
"""

import re
from typing import Dict, List, Optional, Set, Union

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory


class TextPreprocessor:
    """Modul prapemrosesan teks Bahasa Indonesia konsisten untuk dokumen dan query."""

    def __init__(self):
        # Inisialisasi Sastrawi Stemmer
        stemmer_factory = StemmerFactory()
        self.stemmer = stemmer_factory.create_stemmer()

        # Inisialisasi Sastrawi Stopword Remover & Himpunan Stopwords
        stopword_factory = StopWordRemoverFactory()
        default_stopwords = set(stopword_factory.get_stop_words())

        # Tambahan stopwords khusus bahasa Indonesia dan domain web
        custom_stopwords = {
            "dan", "atau", "yang", "untuk", "pada", "ke", "di", "dari", "ini", "itu",
            "dengan", "adalah", "sebagai", "dalam", "bisa", "dapat", "akan", "telah",
            "sudah", "juga", "oleh", "secara", "karena", "agar", "supaya", "namun",
            "tetapi", "serta", "yaitu", "yakni", "bagi", "tentang", "maupun", "lalu",
            "kemudian", "hingga", "sampai", "antara", "saat", "waktu", "ketika", "siap",
            "bakal", "yuk", "nih", "loh", "dong", "saja", "hanya", "banget", "klik",
            "link", "tautan", "buka", "lihat", "cek", "info", "informasi", "event",
            "acara", "tiket", "online", "jadwal", "daftar", "harga", "mulai", "selesai",
            "hari", "tanggal", "tempat", "lokasi", "wib", "wita", "wit", "kategori"
        }
        self.stopwords: Set[str] = default_stopwords.union(custom_stopwords)

        # Cache kamus kata dasar untuk percepatan stemming berulang
        self.stem_cache: Dict[str, str] = {}

    def case_folding(self, text: str) -> str:
        """Mengubah seluruh huruf menjadi huruf kecil (lowercase)."""
        if not text:
            return ""
        return text.lower()

    def clean_text(self, text: str) -> str:
        """
        Membersihkan teks dari URL, tag HTML, tanda baca, simbol non-alfabet,
        angka, dan whitespace berlebih.
        """
        if not text:
            return ""

        # Hapus URL (http, https, www)
        text = re.sub(r"https?://\S+|www\.\S+", " ", text)

        # Hapus tag HTML
        text = re.sub(r"<.*?>", " ", text)

        # Hapus karakter non-huruf (pertahankan hanya huruf a-z dan spasi)
        text = re.sub(r"[^a-zA-Z\s]", " ", text)

        # Normalkan whitespace (spasi ganda, newline, tab) menjadi satu spasi
        text = re.sub(r"\s+", " ", text).strip()

        return text

    def tokenize(self, text: str) -> List[str]:
        """Memecah teks menjadi daftar kata (token)."""
        if not text:
            return []
        return [word for word in text.split() if len(word) > 1]

    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """Menghapus stopword dari daftar token."""
        if not tokens:
            return []
        filtered = [t for t in tokens if t not in self.stopwords]
        return filtered

    def stem_token(self, token: str) -> str:
        """Melakukan stemming pada satu kata dengan dukungan memory caching."""
        if not token:
            return ""
        if token in self.stem_cache:
            return self.stem_cache[token]

        stemmed = self.stemmer.stem(token)
        # Jika hasil stemming kosong karena anomali, gunakan token asli
        res = stemmed if stemmed else token
        self.stem_cache[token] = res
        return res

    def stem_tokens(self, tokens: List[str]) -> List[str]:
        """Melakukan stemming pada kumpulan token."""
        return [self.stem_token(t) for t in tokens if t]

    def preprocess_text(
        self, text: Optional[str], return_tokens: bool = False
    ) -> Union[str, List[str]]:
        """
        Pipeline lengkap preprocessing teks Bahasa Indonesia:
        1. Case Folding
        2. Cleaning
        3. Tokenization
        4. Stopword Removal
        5. Stemming (Sastrawi)
        """
        if text is None:
            return [] if return_tokens else ""

        text_str = str(text).strip()
        if not text_str:
            return [] if return_tokens else ""

        # 1. Case Folding
        folded = self.case_folding(text_str)

        # 2. Cleaning
        cleaned = self.clean_text(folded)
        if not cleaned:
            return [] if return_tokens else ""

        # 3. Tokenization
        tokens = self.tokenize(cleaned)
        if not tokens:
            return [] if return_tokens else ""

        # 4. Stopword Removal
        filtered_tokens = self.remove_stopwords(tokens)

        # Penanganan khusus jika query HANYA terdiri dari stopword (e.g. "dan atau ke")
        # Dalam kondisi ini, jangan buang seluruh token agar query tetap bisa dievaluasi
        if not filtered_tokens and tokens:
            filtered_tokens = tokens

        # 5. Stemming
        stemmed_tokens = self.stem_tokens(filtered_tokens)

        if return_tokens:
            return stemmed_tokens
        return " ".join(stemmed_tokens)

    def preprocess_document(
        self,
        title: str,
        content: str,
        category: str = "",
        location: str = "",
        performers: str = "",
    ) -> str:
        """
        Menggabungkan representasi dokumen (title, category, performers, content, location)
        dengan pembobotan alami judul & kategori sebelum diproses.
        """
        # Judul dan kategori diulang 2x agar term penting memiliki bobot term frequency yang baik
        full_text = f"{title} {title} {category} {category} {performers} {location} {content}"
        return str(self.preprocess_text(full_text, return_tokens=False))


# Singleton default instance untuk kemudahan impor
default_preprocessor = TextPreprocessor()


def preprocess_text(text: Optional[str], return_tokens: bool = False) -> Union[str, List[str]]:
    """Fungsi pembungkus global untuk kemudahan pengujian dan penggunaan langsung."""
    return default_preprocessor.preprocess_text(text, return_tokens=return_tokens)
