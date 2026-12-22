import unittest

from restoran.bildirim import KuryeBildirimi, MusteriBildirimi, MutfakEkrani
from restoran.defter import SiparisDefteri
from restoran.konsol import KonsolMenusu

# Menüdeki ürün numaraları (restoran/katalog.py sırası)
ADANA, PIDE, LAHMACUN, AYRAN, AILE_MENUSU = "3", "6", "5", "10", "16"


def saat_15() -> int:
    return 15


class KonsolMenusuTestleri(unittest.TestCase):
    def setUp(self):
        SiparisDefteri.sifirla()

    def calistir(self, girdiler):
        """Menüyü klavye yerine verilen girdilerle çalıştırır, ekran çıktısını döner."""
        kalan = iter(girdiler)
        cikti: list[str] = []

        def giris(_soru):
            try:
                return next(kalan)
            except StopIteration:
                raise EOFError from None

        gozlemciler = [MusteriBildirimi(sessiz=True), MutfakEkrani(sessiz=True), KuryeBildirimi(sessiz=True)]
        KonsolMenusu(giris, cikti.append, gozlemciler, saat=saat_15).calistir()
        return cikti

    def test_masa_siparisi_menuden_acilir_ve_odenir(self):
        cikti = self.calistir([
            "1", "1", "5",          # masa 5 siparişi
            "3", ADANA, "3", AYRAN,  # iki ürün
            "11",                    # ayranı geri al
            "7",                     # mutfağa gönder
            "8", "2",                # nakit ödeme
            "0",
        ])
        siparis = SiparisDefteri.ornek().bul(1)
        self.assertEqual([u.ad for u in siparis.urunler], ["Adana Kebap"])
        self.assertEqual(siparis.durum_adi, "Hazırlanıyor")
        self.assertEqual(siparis.odenen_tutar, 260.0)
        self.assertIn("Toplam 1 sipariş, tahsilat: 260 TL", cikti)

    def test_paket_servis_kuryeye_verilip_teslim_edilir(self):
        self.calistir([
            "1", "3", "Ayşe", "Kampüs Cad. 5",
            "3", LAHMACUN, "3", AYRAN,
            "5", "2",   # öğrenci indirimi
            "8", "1",   # kartla ödeme
            "7", "9", "9",
            "0",
        ])
        siparis = SiparisDefteri.ornek().bul(1)
        self.assertEqual(siparis.durum_adi, "Teslim Edildi")
        self.assertEqual(siparis.odenen_tutar, 127.75)

    def test_saatlik_kampanya_menudeki_saate_gore_uygulanir(self):
        cikti = self.calistir(["1", "2", "Mehmet", "3", PIDE, "5", "4", "6", "0"])
        odenecek = [satir.split() for satir in cikti if satir.startswith("Ödenecek")]
        self.assertEqual(odenecek, [["Ödenecek", "120.00", "TL"]])

    def test_kombo_menuden_secilir_ve_geri_alinir(self):
        self.calistir(["1", "1", "4", "3", AILE_MENUSU, "3", PIDE, "11", "0"])
        siparis = SiparisDefteri.ornek().bul(1)
        self.assertEqual([oge.ad for oge in siparis.urunler], ["Aile Menüsü"])
        self.assertEqual(siparis.ara_toplam(), 624.15)

    def test_odemeden_sonra_urun_ve_indirim_degismez(self):
        cikti = self.calistir(["1", "1", "4", "3", PIDE, "8", "2", "3", AYRAN, "5", "0"])
        self.assertIn("Hata: Ödemesi alınan siparişin ürünleri değiştirilemez.", cikti)
        self.assertIn("Ödemesi alınan siparişin indirimi değiştirilemez.", cikti)
        self.assertEqual(SiparisDefteri.ornek().bul(1).ara_toplam(), 150)

    def test_gecersiz_secim_programi_durdurmaz(self):
        cikti = self.calistir(["99", "abc", "0"])
        self.assertEqual(cikti.count("Geçersiz seçim."), 2)

    def test_siparis_secmeden_urun_eklenemez(self):
        cikti = self.calistir(["3", "0"])
        self.assertIn("Önce bir sipariş açın veya seçin.", cikti)

    def test_bos_siparis_mutfaga_gonderilemez(self):
        cikti = self.calistir(["1", "2", "Mehmet", "7", "0"])
        self.assertIn("Hata: Boş sipariş hazırlığa alınamaz.", cikti)
        self.assertEqual(SiparisDefteri.ornek().bul(1).durum_adi, "Alındı")

    def test_acik_siparisler_arasindan_secim_yapilir(self):
        self.calistir([
            "1", "1", "3",
            "1", "1", "8",
            "2", "1",           # ilk siparişe dön
            "3", PIDE,
            "0",
        ])
        defter = SiparisDefteri.ornek()
        self.assertEqual([u.ad for u in defter.bul(1).urunler], ["Pide"])
        self.assertEqual(defter.bul(2).urunler, [])

    def test_iptal_onay_ister(self):
        cikti = self.calistir(["1", "2", "Ali", "10", "h", "10", "e", "0"])
        self.assertIn("İptal vazgeçildi.", cikti)
        self.assertEqual(SiparisDefteri.ornek().bul(1).durum_adi, "İptal Edildi")

    def test_giris_kapaninca_menu_gun_sonuyla_kapanir(self):
        cikti = self.calistir([])
        self.assertIn("=== Gün sonu ===", cikti)
        self.assertIn("Bugün sipariş alınmadı.", cikti)


if __name__ == "__main__":
    unittest.main()
