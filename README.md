# Restoran Sipariş ve Teslimat Yönetim Sistemi

Tasarım Kalıpları dersi dönem projesi – Hasan Celal Aydın (20232013038)

Orta ölçekli bir restoranın masa, gel-al ve paket servis siparişlerini yöneten Python konsol uygulaması. Sipariş alınır, hazırlanır, kuryeye verilir ve teslim edilir; her adımda müşteri, mutfak ve kurye bilgilendirilir. Ödeme farklı dış servislerle yapılır ve fiyata kampanyalar uygulanır.

Proje önerisi: [docs/proje_onerisi.pdf](docs/proje_onerisi.pdf)

## Kurulum

Gereksinim: Python 3.10 veya üstü. Harici kütüphane kullanılmaz.

```bash
git clone https://github.com/hasancelalaydin/tasarim-kaliplari-restoran-siparis.git
cd tasarim-kaliplari-restoran-siparis
```

## Çalıştırma

Etkileşimli menü (garson terminali):

```bash
python menu.py
```

Menüden sipariş açılır (masa, gel-al, paket servis), restoran menüsünden ürün ya da kombo menü eklenir veya çıkarılır, sipariş fişi görüntülenir, indirim seçilir, sipariş mutfağa gönderilir, ödeme kartla ya da nakit alınır ve sipariş kuryeye verilip teslim edilir. Son işlemler "Son işlemi geri al" ile geri alınabilir; açık siparişler, işlem geçmişi ve gün sonu raporu menüden görülür. Çıkışta da gün sonu raporu yazılır.

Hazır örnek senaryo:

```bash
python main.py
```

Örnek senaryo birkaç sipariş oluşturur (paket servis, gel-al, masa) ve kalıpların birlikte çalışmasını ekrana yazar: sipariş durumları, bildirimler, indirimli tutarlar, ödeme sonuçları, garson terminalinde geri alma, kombo menü siparişinin fişi, sipariş işlemlerinin tek sınıf üzerinden yapılması ve gün sonu raporu (çok satanlar, ödeme yöntemine göre tahsilat).

## Testler

```bash
python -m unittest discover -s tests -v
```

Ayrıntılar: [docs/TEST.md](docs/TEST.md)

## Proje Değişiklikleri

| Değişiklik | Eklenen kalıplar | Eklenen özellikler | Açıklama | Git etiketi |
| --- | --- | --- | --- | --- |
| Değişiklik 1 | Singleton, Command | Tek sipariş defteri ve gün sonu özeti; garson terminalinde işlem geçmişi ve geri alma; konsol menüsü (`python menu.py`) | [docs/degisiklik1_aciklama.pdf](docs/degisiklik1_aciklama.pdf) | `degisiklik-1` |
| Değişiklik 2 | Composite, Facade | Kombo menüler; sipariş fişi; gün sonu raporu; konsol menüsünün tek sınıf (`RestoranSistemi`) üzerinden çalışması | [docs/degisiklik2_aciklama.pdf](docs/degisiklik2_aciklama.pdf) | `degisiklik-2` |

## Kullanılan Tasarım Kalıpları

| Kalıp (Grup) | Sistemdeki yeri | Roller → sınıflar | Dosya |
| --- | --- | --- | --- |
| Factory Method (Yaratımsal) | Sipariş türüne göre sipariş oluşturma | Creator: `SiparisOlusturucu` · ConcreteCreator: `PaketServisOlusturucu`, `GelAlOlusturucu`, `MasaOlusturucu` · Product: `Siparis` · ConcreteProduct: `PaketServisSiparisi`, `GelAlSiparisi`, `MasaSiparisi` | `restoran/fabrika.py`, `restoran/siparis.py` |
| Adapter (Yapısal) | Ödeme servisleri | Target: `OdemeIslemcisi` · Adapter: `KartOdemeAdaptoru`, `KapidaOdemeAdaptoru` · Adaptee: `KartServisiApi`, `KapidaOdemeSistemi` | `restoran/odeme.py` |
| State (Davranışsal) | Sipariş durumu | Context: `Siparis` · State: `SiparisDurumu` · ConcreteState: `AlindiDurumu`, `HazirlaniyorDurumu`, `YoldaDurumu`, `TeslimEdildiDurumu`, `IptalDurumu` | `restoran/durum.py`, `restoran/siparis.py` |
| Strategy (Davranışsal) | İndirim ve kampanya hesabı | Context: `FiyatHesaplayici` · Strategy: `IndirimStratejisi` · ConcreteStrategy: `IndirimYok`, `OgrenciIndirimi`, `KuponIndirimi`, `SaatlikKampanya` | `restoran/indirim.py` |
| Observer (Davranışsal) | Durum bildirimleri | Subject: `SiparisYayincisi` · ConcreteSubject: `Siparis` · Observer: `SiparisGozlemcisi` · ConcreteObserver: `MusteriBildirimi`, `MutfakEkrani`, `KuryeBildirimi` | `restoran/bildirim.py`, `restoran/siparis.py` |
| Singleton (Yaratımsal) – Değişiklik 1 | Restoranın tek sipariş defteri ve sipariş numaraları | Singleton: `SiparisDefteri` | `restoran/defter.py` |
| Command (Davranışsal) – Değişiklik 1 | Garson terminali: işlem geçmişi ve son işlemi geri alma | Command: `SiparisKomutu` · ConcreteCommand: `UrunEkleKomutu`, `UrunCikarKomutu`, `IndirimUygulaKomutu`, `MutfagaGonderKomutu`, `KuryeyeVerKomutu`, `TeslimEtKomutu`, `OdemeAlKomutu`, `SiparisIptalKomutu` · Invoker: `GarsonTerminali` · Receiver: `Siparis`, `FiyatHesaplayici`, `OdemeIslemcisi` | `restoran/komut.py` |
| Composite (Yapısal) – Değişiklik 2 | Kombo menüler: tek ürünler ve iç içe kombolar aynı şekilde fiyatlanır ve listelenir | Component: `MenuOgesi` · Leaf: `Urun` · Composite: `KomboMenu` · Client: `Siparis`, `GunSonuRaporu`, fiş, konsol menüsü | `restoran/menu_ogeleri.py`, `restoran/katalog.py` |
| Facade (Yapısal) – Değişiklik 2 | Sipariş, menü, indirim, ödeme ve rapor işlerinin tek sınıftan yapılması | Facade: `RestoranSistemi` · Subsystem: `SiparisOlusturucu` sınıfları, `GarsonTerminali` ve komutlar, `FiyatHesaplayici`, ödeme adaptörleri, `SiparisDefteri`, katalog, `GunSonuRaporu` · Client: `KonsolMenusu`, `main.py` | `restoran/sistem.py`, `restoran/konsol.py` |

Tüm arayüzler `abc.ABC` ile soyut sınıf olarak yazılmıştır. Koddaki her rol sınıfının üstünde kalıp adını ve rolü belirten bir yorum bulunur, örneğin `# [State] ConcreteState`.

## Proje Yapısı

```
restoran/
  siparis.py   Sipariş sınıfları (Product, Context, ConcreteSubject)
  fabrika.py   Factory Method
  odeme.py     Adapter
  durum.py     State
  indirim.py   Strategy
  bildirim.py  Observer
  defter.py    Singleton
  komut.py     Command
  menu_ogeleri.py  Composite (ürün ve kombo menü)
  katalog.py   Restoranın ürünleri ve kombo menüleri
  fis.py       Sipariş fişi
  rapor.py     Gün sonu raporu
  sistem.py    Facade (sistemin tek giriş kapısı)
  hatalar.py   Ortak hata sınıfı
  konsol.py    Konsol menüsü (yalnızca Facade ile konuşur)
tests/         Birim testleri (unittest)
docs/          Proje önerisi, değişiklik açıklamaları ve test dokümanı
menu.py        Etkileşimli menü
main.py        Örnek senaryo
```
