import unittest

from restoran.bildirim import MutfakEkrani
from restoran.defter import SiparisDefteri
from restoran.hatalar import RestoranHatasi
from restoran.sistem import RestoranSistemi

OGRENCI = "Öğrenci indirimi (%15)"
KAMPANYA = "Saatlik kampanya (%20, 14:00-17:00)"


class FacadeTestleri(unittest.TestCase):
    def setUp(self):
        SiparisDefteri.sifirla()
        self.mutfak = MutfakEkrani(sessiz=True)
        self.sistem = RestoranSistemi(gozlemciler=[self.mutfak], saat=lambda: 15)

    def test_paket_siparisi_bastan_sona(self):
        no = self.sistem.paket_siparisi_ac("Ayşe", "Kampüs Cad. 5")
        self.sistem.urun_ekle(no, "Lahmacun")
        self.sistem.urun_ekle(no, "Ayran")
        self.sistem.indirim_uygula(no, OGRENCI)
        self.sistem.mutfaga_gonder(no)
        self.assertEqual(self.sistem.kartla_ode(no), "#1: ödeme alındı (127.75 TL)")
        self.sistem.kuryeye_ver(no)
        self.sistem.teslim_et(no)
        bilgi = self.sistem.siparis_bilgisi(no)
        self.assertEqual((bilgi.tur, bilgi.durum, bilgi.odendi), ("Paket Servis", "Teslim Edildi", True))
        self.assertEqual(self.sistem.acik_siparisler(), [])

    def test_siparisler_ortak_deftere_yazilir(self):
        no = self.sistem.masa_siparisi_ac(7)
        self.assertEqual(SiparisDefteri.ornek().bul(no).musteri, "Masa 7")
        self.assertEqual([b.no for b in RestoranSistemi([]).acik_siparisler()], [no])

    def test_kombo_ve_tek_urun_adiyla_eklenir(self):
        no = self.sistem.masa_siparisi_ac(3)
        self.sistem.urun_ekle(no, "Aile Menüsü")
        self.sistem.urun_ekle(no, "Çay")
        self.assertEqual(
            self.sistem.siparis_bilgisi(no).ogeler, (("Aile Menüsü", 624.15), ("Çay", 15))
        )

    def test_son_islem_geri_alinir(self):
        no = self.sistem.masa_siparisi_ac(3)
        self.sistem.urun_ekle(no, "Pide")
        self.sistem.urun_cikar(no, "Pide")
        self.sistem.geri_al()
        self.assertEqual(self.sistem.siparis_bilgisi(no).ogeler, (("Pide", 150),))
        self.assertEqual(len(self.sistem.islem_gecmisi()), 3)

    def test_ilerlet_siradaki_adimi_secer(self):
        paket = self.sistem.paket_siparisi_ac("Ayşe", "Kampüs Cad. 5")
        gel_al = self.sistem.gel_al_siparisi_ac("Ali")
        for no in (paket, gel_al):
            self.sistem.urun_ekle(no, "Pide")
            self.sistem.mutfaga_gonder(no)
        self.assertEqual(self.sistem.ilerlet(paket), "#1: kuryeye verildi")
        self.assertEqual(self.sistem.ilerlet(paket), "#1: teslim edildi")
        self.assertEqual(self.sistem.ilerlet(gel_al), "#2: teslim edildi")

    def test_teslim_edilen_siparis_listede_kalir_acik_sayilmaz(self):
        birinci, ikinci = self.sistem.gel_al_siparisi_ac("Ali"), self.sistem.masa_siparisi_ac(2)
        self.sistem.iptal_et(birinci)
        self.assertEqual([b.no for b in self.sistem.siparisler()], [birinci, ikinci])
        self.assertEqual([b.no for b in self.sistem.acik_siparisler()], [ikinci])

    def test_her_siparisin_indirimi_ayridir(self):
        birinci, ikinci = self.sistem.masa_siparisi_ac(1), self.sistem.masa_siparisi_ac(2)
        for no in (birinci, ikinci):
            self.sistem.urun_ekle(no, "Pide")
        self.sistem.indirim_uygula(birinci, KAMPANYA)
        self.assertIn("120 TL", self.sistem.nakit_ode(birinci))
        self.assertIn("150 TL", self.sistem.nakit_ode(ikinci))

    def test_indirim_listesindeki_her_ad_secilebilir(self):
        no = self.sistem.masa_siparisi_ac(1)
        for ad in self.sistem.indirimler():
            with self.subTest(indirim=ad):
                self.assertIn(ad, self.sistem.indirim_uygula(no, ad))

    def test_odemeden_sonra_indirim_degismez(self):
        no = self.sistem.masa_siparisi_ac(1)
        self.sistem.urun_ekle(no, "Pide")
        self.sistem.nakit_ode(no)
        with self.assertRaises(RestoranHatasi):
            self.sistem.indirim_uygula(no, OGRENCI)

    def test_butun_hatalar_ortak_turdendir(self):
        no = self.sistem.gel_al_siparisi_ac("Ali")
        hatali_islemler = {
            "olmayan sipariş": lambda: self.sistem.fis(99),
            "menüde olmayan ürün": lambda: self.sistem.urun_ekle(no, "Hamburger"),
            "olmayan indirim": lambda: self.sistem.indirim_uygula(no, "Bayram indirimi"),
            "boş siparişi hazırlama": lambda: self.sistem.mutfaga_gonder(no),
            "boş siparişi ödeme": lambda: self.sistem.kartla_ode(no),
            "geri alınacak işlem yok": self.sistem.geri_al,
        }
        for ad, islem in hatali_islemler.items():
            with self.subTest(islem=ad), self.assertRaises(RestoranHatasi):
                islem()

    def test_mutfak_bildirimi_facade_uzerinden_de_gider(self):
        no = self.sistem.masa_siparisi_ac(4)
        self.sistem.urun_ekle(no, "Öğrenci Menüsü")
        self.sistem.mutfaga_gonder(no)
        self.assertEqual(self.mutfak.mesajlar, ["#1 (Masa) -> Hazırlanıyor | Lahmacun, Ayran"])


if __name__ == "__main__":
    unittest.main()
