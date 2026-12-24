"""Gün sonu raporu: satış, tahsilat ve en çok satan ürünler.

Rapor siparişleri değiştirmez, yalnızca okur. Kombo menüler içindeki ürünlere
açılarak sayılır; böylece Öğrenci Menüsü ile satılan bir lahmacun da
lahmacun satışına eklenir.
"""

from __future__ import annotations

from collections import Counter
from typing import Iterable

from restoran.siparis import Siparis


class GunSonuRaporu:
    def __init__(self, siparisler: Iterable[Siparis]) -> None:
        self._siparisler = list(siparisler)

    @property
    def siparis_sayisi(self) -> int:
        return len(self._siparisler)

    def durum_adetleri(self) -> dict[str, int]:
        return dict(Counter(s.durum_adi for s in self._siparisler))

    def tur_adetleri(self) -> dict[str, int]:
        return dict(Counter(s.tur_adi for s in self._gecerli_siparisler()))

    def cok_satanlar(self, en_fazla: int = 5) -> list[tuple[str, int]]:
        """En çok satan ürünler; iptal edilen siparişler sayılmaz."""
        adetler = Counter(urun.ad for s in self._gecerli_siparisler() for urun in s.icerik())
        return adetler.most_common(en_fazla)

    def tahsilatlar(self) -> dict[str, float]:
        """Ödeme yöntemine göre kasaya giren para (iade edilecekler dahil)."""
        toplamlar: dict[str, float] = {}
        for s in self._siparisler:
            if s.odenen_tutar is not None:
                yontem = s.odeme_yontemi or "Diğer"
                toplamlar[yontem] = round(toplamlar.get(yontem, 0.0) + s.odenen_tutar, 2)
        return toplamlar

    def toplam_tahsilat(self) -> float:
        return round(sum(self.tahsilatlar().values()), 2)

    def iade_edilecek(self) -> float:
        """Ödemesi alındıktan sonra iptal edilen siparişlerin tutarı."""
        return round(sum(s.odenen_tutar or 0.0 for s in self._siparisler if s.iptal_edildi), 2)

    def odenmeyen_siparisler(self) -> list[int]:
        return [s.no for s in self._gecerli_siparisler() if s.urunler and not s.odendi]

    def satirlar(self) -> list[str]:
        if not self._siparisler:
            return ["Bugün sipariş alınmadı."]
        satirlar = [f"Toplam sipariş: {self.siparis_sayisi}"]
        satirlar += self._bolum("Durumlar", self.durum_adetleri().items())
        satirlar += self._bolum("Sipariş türleri", self.tur_adetleri().items())
        satirlar += self._bolum("Çok satanlar", self.cok_satanlar())
        satirlar += self._bolum(
            "Tahsilat", ((yontem, f"{tutar:.2f} TL") for yontem, tutar in self.tahsilatlar().items())
        )
        satirlar.append(f"Toplam tahsilat: {self.toplam_tahsilat():.2f} TL")
        if self.iade_edilecek():
            satirlar.append(f"İade edilecek: {self.iade_edilecek():.2f} TL")
        if self.odenmeyen_siparisler():
            numaralar = ", ".join(f"#{no}" for no in self.odenmeyen_siparisler())
            satirlar.append(f"Ödemesi alınmayan siparişler: {numaralar}")
        return satirlar

    def _gecerli_siparisler(self) -> list[Siparis]:
        return [s for s in self._siparisler if not s.iptal_edildi]

    @staticmethod
    def _bolum(baslik: str, kalemler: Iterable[tuple[str, object]]) -> list[str]:
        satirlar = [f"  {ad:<18}{deger}" for ad, deger in kalemler]
        return [f"{baslik}:", *satirlar] if satirlar else []
