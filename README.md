# Otel Rezervasyon ve Konaklama Yönetim Sistemi

Veritabanı dersi 2026-2027 dönem projesi. Bir otelin oda, rezervasyon, konaklama (check-in / check-out), ek hizmet, ödeme ve temizlik süreçlerini yöneten, REST API ve web arayüzü olan bir sistem.

- **Proje türü:** Bireysel
- **Geliştirici:** Muhammed Safa Karaaslan
- **Teknolojiler:** MySQL 8.0, Python 3, Flask (REST API), düz HTML/CSS/JavaScript (arayüz)

## İçindekiler

1. [Özellikler](#özellikler)
2. [Kurulum ve çalıştırma](#kurulum-ve-çalıştırma)
3. [Kimlik doğrulama ve yetkilendirme (JWT)](#kimlik-doğrulama-ve-yetkilendirme-jwt)
4. [Katmanlı mimari](#katmanlı-mimari)
5. [Veritabanı](#veritabanı)
6. [API uç noktaları](#api-uç-noktaları)
7. [E-posta bildirimi ve doğrulama kodu](#e-posta-bildirimi-ve-doğrulama-kodu)
8. [Test (Postman)](#test-postman)
9. [Proje yapısı](#proje-yapısı)

## Özellikler

| Rol | Yapabildikleri |
|---|---|
| **Misafir** | E-posta doğrulamalı kayıt, e-posta veya telefonla giriş, boş oda arama ve rezervasyon, rezervasyon iptali, ek hizmet alma, konaklama hesabını (oda, hizmet, ödeme dökümü) görme |
| **Resepsiyon** | Rezervasyon onaylama, misafir adına rezervasyon, check-in, ek hizmet ve ödeme ekleme, check-out, temizlik takibi, oda panosu, bugünün giriş/çıkışları |
| **Yönetici** | Resepsiyonun her şeyi, ayrıca oda / oda tipi / sezon fiyatı / ek hizmet / personel yönetimi, personel hesabı açma, aylık doluluk ve gelir raporu (grafikli), işlem logları |

Bonus özellikler: rezervasyon onay e-postası, kayıtta e-posta doğrulama kodu, aylık rapor grafikleri.

## Kurulum ve çalıştırma

Gereksinimler: MySQL 8.0.16 veya üstü, Python 3.

**1. Veritabanını kur.** `database/schema.sql` tabloları, indeksleri, fonksiyon ve prosedürleri, trigger'ları ve view'ları oluşturur. **Dikkat:** her çalıştırmada `otel_db`'yi silip sıfırdan kurar.

```
mysql -u root -p < database/schema.sql
```

(MySQL Workbench ile: File > Open SQL Script > yıldırım simgesi.)

**2. Örnek veriyi yükle.** 3 oda tipi, 24 oda, 8 personel, 6 ek hizmet, 50 misafir, 200 rezervasyon (çakışmasız), geçmiş ve güncel konaklamalar, ödemeler, temizlik kayıtları ve giriş hesapları üretir.

```
python database/seed_data.py --reset
```

**3. Bağımlılıkları kur.**

```
pip install -r backend/requirements.txt
```

**4. `.env` dosyasını oluştur** (proje ana klasöründe; `.gitignore` içinde olduğu için GitHub'a gitmez):

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=<mysql sifreniz>
DB_NAME=otel_db
JWT_SECRET_KEY=<uzun rastgele bir metin>

# E-posta (isteğe bağlı, bkz. E-posta bölümü)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=<gmail adresiniz>
SMTP_PASSWORD=<gmail uygulama sifresi>
SMTP_GONDEREN_ADI=Otel Rezervasyon Sistemi
```

`JWT_SECRET_KEY` boş bırakılırsa sunucu her başlatmada rastgele bir anahtar üretir ve uyarı yazar; bu durumda sunucu yeniden başlayınca açık oturumlar geçersiz olur.

**5. Sunucuyu çalıştır.** Flask hem API'yi hem arayüzü sunar.

```
python backend/app.py
```

Tarayıcıda http://127.0.0.1:5000 adresini aç.

**Demo hesaplar** (`seed_data.py` üretir):

| Rol | Kullanıcı adı | Parola |
|---|---|---|
| Yönetici | admin@otel.com | Admin123! |
| Resepsiyon | resepsiyon@otel.com | Resepsiyon123! |
| Misafir | seed'deki herhangi bir misafir e-postası | Misafir123! |

## Kimlik doğrulama ve yetkilendirme (JWT)

Oturum yönetimi **JWT (JSON Web Token)** ile yapılır; sunucuda oturum/çerez tutulmaz. Kütüphane: `flask-jwt-extended`.

**Akış**

1. `POST /api/auth/login` gövdesinde `kullanici_adi` (e-posta ya da telefon) ve `parola` gönderilir.
2. `services/auth_service.py` kullanıcıyı bulur, parolayı `check_password_hash` ile doğrular ve `create_access_token` ile token üretir.
3. Token; kullanıcı kimliği (`sub`) ile `rol`, `misafir_id`, `personel_id` taleplerini (claims) taşır. İmza algoritması HS256, geçerlilik süresi 8 saattir (`config.py`). İmza anahtarı `.env` içindeki `JWT_SECRET_KEY`'dir.
4. İstemci her korumalı istekte `Authorization: Bearer <token>` başlığı gönderir (arayüzde `frontend/js/api.js` bunu otomatik yapar).
5. Korumalı her uç nokta `@rol_gerekli(...)` dekoratörüyle işaretlidir (`backend/utils/yetki.py`). Dekoratör `verify_jwt_in_request()` ile token'ı doğrular, sonra `rol` talebini izin verilen rollerle karşılaştırır.

**Hata cevapları** (`backend/app.py`, JWT yükleyicileri): token yok / geçersiz / süresi dolmuş → **401**; token geçerli ama rol yetersiz → **403**.

**Rol bazlı yetki:** üç rol vardır: `misafir`, `resepsiyon`, `yonetici`. Hangi uç noktayı hangi rolün kullanabileceği [API uç noktaları](#api-uç-noktaları) tablosundadır.

**Kayıt düzeyinde yetki:** rol kontrolü tek başına yetmez, bir misafir yalnızca kendi kayıtlarını görebilir ve değiştirebilir. Örneğin başkasının rezervasyonunu okuma/iptal etme `403`, başkasının konaklamasına hizmet ekleme `404` döner. Bu kontrol servis katmanında, token'daki `misafir_id` ile kaydın sahibi karşılaştırılarak yapılır.

**Parolalar** hiçbir zaman düz metin saklanmaz: `werkzeug` ile `pbkdf2:sha256` özetlenip `Kullanici.sifre_hash` sütununa yazılır. Veritabanında ayrıca `ck_kull_rol` CHECK kısıtı, misafir rolünü bir misafire, personel rollerini bir personele bağlı olmaya zorlar.

## Katmanlı mimari

Backend dört katmana ayrılmıştır. Her katman yalnızca bir altındakini çağırır, bağımlılıklar yukarıdan aşağıya doğrudur.

```
HTTP isteği
   │
   ▼
Controller   (backend/controllers/)   Flask Blueprint. Yalnızca HTTP: JSON'u okur, @rol_gerekli ile yetkiyi
   │                                  kontrol eder, servisi çağırır, cevabı ve durum kodunu döndürür. SQL ve iş kuralı yok.
   ▼
Service      (backend/services/)      İş kuralları: doğrulama, durum geçişleri, yetki sahipliği, birden çok
   │                                  repository'nin koordinasyonu, e-posta tetikleme. HTTP ve SQL bilmez.
   ▼
Repository   (backend/repositories/)  Veritabanı erişimi. Tüm SQL burada; sorgular parametreli (%s), SQL injection yok.
   │                                  Prosedür çağrıları (callproc) ve çok adımlı transaction'lar burada.
   ▼
Entity       (backend/models/)        Tablo satırını temsil eden sınıflar (dataclass): satirdan(), sozluk().
   ▼
MySQL        trigger, prosedür, view, indeks
```

Ortak yardımcılar `backend/utils/` altındadır: `yetki.py` (JWT/rol), `dogrulama.py` (girdi doğrulama), `hatalar.py` (400/401/403/404/409 hata sınıfları), `eposta.py` (SMTP). `backend/repositories/base_repository.py` tüm repository'lerin ortak tabanıdır (`_tum`, `_bir`, `_calistir`, `_islem`, `_prosedur`). Bağlantı havuzu `backend/database.py`, uygulama fabrikası ve hata yönetimi `backend/app.py` içindedir.

**Örnek akış: `POST /api/rezervasyonlar/{id}/onayla`**

| Katman | Dosya | Ne yapar |
|---|---|---|
| Controller | `controllers/rezervasyon_controller.py` | `@rol_gerekli("resepsiyon","yonetici")` ile yetkiyi doğrular, `RezervasyonService.onayla(id)` çağırır |
| Service | `services/rezervasyon_service.py` | Rezervasyon var mı, durumu `beklemede` mi, giriş tarihi geçmemiş mi kontrol eder; onaylatır; misafire onay e-postasını tetikler |
| Repository | `repositories/rezervasyon_repository.py` | `UPDATE Rezervasyon SET durum='onayli' WHERE rezervasyon_id=%s AND durum='beklemede'` |
| Entity | `models/rezervasyon.py` | Satırı `Rezervasyon` nesnesine çevirir, `sozluk()` ile JSON'a hazırlar |

Servisler bağımlılıklarını yapıcıdan alır (`RezervasyonService(rezervasyon_repo=..., oda_repo=...)`). Bu sayede servis mantığı gerçek veritabanı olmadan, sahte (fake) repository'lerle test edilebilir.

**Veritabanı kuralları veritabanında kalır:** çakışan rezervasyonu engelleme, oda durumunun check-in/out ile değişmesi ve işlem logları trigger'larla; boş oda arama, tutar hesabı, check-in, check-out ve aylık rapor prosedürlerle yapılır. Python tarafı bunları `callproc` ile çağırır.

## Veritabanı

![ER diyagramı](er_diyagrami.png)

ER diyagramı MySQL Workbench ile veritabanından üretilmiştir (`er_diyagrami.png`, düzenlenebilir model: `er_modeli.mwb`).

**Tablolar (3NF):** `OdaTipi`, `Oda`, `SezonFiyati`, `Misafir`, `Personel`, `Kullanici`, `Rezervasyon`, `Konaklama`, `EkHizmet`, `KonaklamaHizmeti`, `Odeme`, `TemizlikKaydi`, `IslemLog` (13 tablo, `schema.sql`) ve e-posta doğrulama kodları için `EpostaDogrulama` (uygulama ilk kullanımda oluşturur).
`KonaklamaHizmeti.birim_fiyat` satış anındaki fiyatı bilerek saklar: hizmetin fiyatı sonradan değişse bile geçmiş hesaplar bozulmaz (tarihsel kayıt, türetilmiş veri değildir).

**Trigger'lar (11)**

| Trigger | Ne yapar |
|---|---|
| `trg_rez_cakisma_ins`, `trg_rez_cakisma_upd` | Çakışan tarihli rezervasyonu ve kapasite aşımını engeller (`sp_rezervasyon_kontrol`, oda satırını kilitler) |
| `trg_konaklama_checkin` | Check-in'de odayı `dolu` yapar |
| `trg_konaklama_checkout` | Check-out'ta odayı `temizlikte`, rezervasyonu `tamamlandi` yapar, temizlik kaydı açar |
| `trg_temizlik_tamamlandi` | Temizlik bitince odayı `bos` yapar |
| `trg_rez_log_ins/upd/del`, `trg_odeme_log_ins/upd/del` | Rezervasyon ve ödeme değişikliklerini eski/yeni değerleriyle `IslemLog`'a (JSON) yazar |

**Prosedürler ve fonksiyonlar**

| Ad | Görev |
|---|---|
| `sp_bos_odalar` | Tarih aralığı, oda tipi ve kişi sayısına göre boş odalar ve toplam tutar |
| `sp_konaklama_tutari` | Konaklamanın oda + hizmet tutarı, ödenen ve kalan |
| `sp_aylik_rapor` | Aylık doluluk oranı ve gelir |
| `sp_checkin` | Onaylı rezervasyonla check-in (transaction) |
| `sp_checkout` | **Check-out (transaction):** konaklamayı kapatır, tutarı hesaplar, ödemeyi yazar. Hata olursa `ROLLBACK`. `test_hata=1` ile sonda bilerek hata üretilip geri alma gösterilebilir |
| `sp_rezervasyon_kontrol` | Trigger'ların kullandığı rezervasyon denetimi |
| `fn_oda_tutari`, `fn_konaklama_oda_tutari`, `fn_konaklama_hizmet_tutari` | Sezon fiyatlı gece toplamı ve hizmet toplamı |

**View'lar:** `vw_bugun_giris_cikis` (bugün giriş/çıkış yapacaklar), `vw_oda_durum` (oda bazında durum ve son temizlik).

**İndeksler:** `idx_rez_oda_tarih`, `idx_rez_tarih`, `idx_rez_durum`, `idx_sezon_tip_tarih`, `idx_odeme_tarih` (kapsayan: `tarih, tutar`), `idx_log_tablo_kayit`; ayrıca `UNIQUE` kısıtlardan gelen indeksler (`Misafir.eposta`, `Oda.oda_no` vb.).
İndeksli / indekssiz süre karşılaştırması `database/indeks_olcum.py` ile yapılır (geçici veritabanında 500 bin satır; gerçek veriye dokunmaz) ve sonuçlar `database/indeks_sonuclari.md` dosyasındadır. Örneğin e-posta ile giriş sorgusu 424,6 ms → 0,10 ms, oda çakışma sorgusu 332,4 ms → 0,42 ms'ye düşer. Aylık gelir sorgusu tek sütunlu indekste yeterince hızlanmadığı için `(tarih, tutar)` kapsayan indeksine çevrilmiş ve ek deneyle (S5b) doğrulanmıştır.

## API uç noktaları

Tümü JSON döner. Korumalı uç noktalar `Authorization: Bearer <token>` ister. İş kuralı ihlali `400`, kimlik yok `401`, yetki yok `403`, kayıt yok `404`, çakışma `409` döner.

**Kimlik doğrulama**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| POST | `/api/auth/kayit` | Herkese açık |
| POST | `/api/auth/kayit-kodu` | Herkese açık |
| POST | `/api/auth/login` | Herkese açık |
| GET | `/api/auth/me` | Giriş yapmış herkes |

**Odalar**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/odalar` | Resepsiyon, Yönetici |
| POST | `/api/odalar` | Yönetici |
| GET | `/api/odalar/bos` | Giriş yapmış herkes |
| GET | `/api/odalar/{oda_id}` | Resepsiyon, Yönetici |
| PUT | `/api/odalar/{oda_id}` | Yönetici |
| DELETE | `/api/odalar/{oda_id}` | Yönetici |

**Oda tipleri**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/oda-tipleri` | Giriş yapmış herkes |
| POST | `/api/oda-tipleri` | Yönetici |
| GET | `/api/oda-tipleri/{tip_id}` | Giriş yapmış herkes |
| PUT | `/api/oda-tipleri/{tip_id}` | Yönetici |
| DELETE | `/api/oda-tipleri/{tip_id}` | Yönetici |

**Sezon fiyatları**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/sezon-fiyatlari` | Resepsiyon, Yönetici |
| POST | `/api/sezon-fiyatlari` | Yönetici |
| GET | `/api/sezon-fiyatlari/{sezon_id}` | Resepsiyon, Yönetici |
| PUT | `/api/sezon-fiyatlari/{sezon_id}` | Yönetici |
| DELETE | `/api/sezon-fiyatlari/{sezon_id}` | Yönetici |

**Ek hizmetler**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/ek-hizmetler` | Giriş yapmış herkes |
| POST | `/api/ek-hizmetler` | Yönetici |
| PUT | `/api/ek-hizmetler/{hizmet_id}` | Yönetici |
| DELETE | `/api/ek-hizmetler/{hizmet_id}` | Yönetici |

**Rezervasyonlar**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/rezervasyonlar` | Resepsiyon, Yönetici |
| POST | `/api/rezervasyonlar` | Giriş yapmış herkes |
| GET | `/api/rezervasyonlar/benim` | Misafir |
| GET | `/api/rezervasyonlar/{rezervasyon_id}` | Giriş yapmış herkes |
| POST | `/api/rezervasyonlar/{rezervasyon_id}/iptal` | Giriş yapmış herkes |
| POST | `/api/rezervasyonlar/{rezervasyon_id}/onayla` | Resepsiyon, Yönetici |

**Konaklama, check-in/out, hesap**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/konaklamalar` | Resepsiyon, Yönetici |
| GET | `/api/konaklamalar/benim` | Misafir |
| POST | `/api/konaklamalar/checkin` | Resepsiyon, Yönetici |
| GET | `/api/konaklamalar/{konaklama_id}` | Resepsiyon, Yönetici |
| POST | `/api/konaklamalar/{konaklama_id}/checkout` | Resepsiyon, Yönetici |
| GET | `/api/konaklamalar/{konaklama_id}/hesap` | Resepsiyon, Yönetici |
| GET | `/api/konaklamalar/{konaklama_id}/hizmetler` | Resepsiyon, Yönetici |
| POST | `/api/konaklamalar/{konaklama_id}/hizmetler` | Resepsiyon, Yönetici |
| GET | `/api/konaklamalar/{konaklama_id}/odemeler` | Resepsiyon, Yönetici |
| POST | `/api/konaklamalar/{konaklama_id}/odemeler` | Resepsiyon, Yönetici |
| GET | `/api/konaklamalar/benim/{konaklama_id}` | Misafir |
| POST | `/api/konaklamalar/benim/{konaklama_id}/hizmetler` | Misafir |

**Misafirler**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/misafirler` | Resepsiyon, Yönetici |
| POST | `/api/misafirler` | Resepsiyon, Yönetici |
| GET | `/api/misafirler/{misafir_id}` | Resepsiyon, Yönetici |

**Temizlik**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/temizlik` | Resepsiyon, Yönetici |
| GET | `/api/temizlik/gorevliler` | Resepsiyon, Yönetici |
| POST | `/api/temizlik/{temizlik_id}/tamamla` | Resepsiyon, Yönetici |

**Personel**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/personel` | Yönetici |
| POST | `/api/personel` | Yönetici |
| GET | `/api/personel/{personel_id}` | Yönetici |
| PUT | `/api/personel/{personel_id}` | Yönetici |
| DELETE | `/api/personel/{personel_id}` | Yönetici |
| POST | `/api/personel/{personel_id}/hesap` | Yönetici |

**Raporlar (prosedür ve view)**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/raporlar/aylik` | Yönetici |
| GET | `/api/raporlar/bugun-giris-cikis` | Resepsiyon, Yönetici |
| GET | `/api/raporlar/oda-durum` | Resepsiyon, Yönetici |

**İşlem logları (trigger kayıtları)**

| Yöntem | Adres | Kimler kullanabilir |
|---|---|---|
| GET | `/api/islem-loglari` | Yönetici |

## E-posta bildirimi ve doğrulama kodu

SMTP ile gerçek e-posta gönderilir (`backend/utils/eposta.py`).

- **Kayıtta doğrulama kodu:** "Misafir kaydı" formunda bilgiler girilince e-postaya 6 haneli kod gelir (`POST /api/auth/kayit-kodu`). Kod girilince hesap oluşur (`POST /api/auth/kayit`). Kod 10 dakika geçerli ve tek kullanımlıktır; 5 yanlış denemeden sonra kilitlenir; tekrar istemek için 60 saniye beklenir. Veritabanında kodun kendisi değil özeti (SHA-256) saklanır. Kod doğrulanmadan hesap oluşmaz.
- **Rezervasyon onay e-postası:** resepsiyon/yönetici bir rezervasyonu onaylayınca (ya da misafir adına doğrudan onaylı rezervasyon açınca) misafire oda, tarih, gece sayısı ve toplam tutarı içeren e-posta gider. E-posta gönderilemese bile onay işlemi bozulmaz; hata yalnızca sunucu terminaline yazılır.

**Gmail ile kurulum:** Google hesabında 2 adımlı doğrulamayı aç, https://myaccount.google.com/apppasswords adresinden bir uygulama şifresi üret ve `.env` dosyasındaki `SMTP_USER` / `SMTP_PASSWORD` alanlarına yaz.

**Simülasyon modu:** `SMTP_USER` veya `SMTP_PASSWORD` boşsa e-posta gönderilmez, içeriği sunucu terminaline yazılır (doğrulama kodu da orada görünür). Böylece ayar yapmadan geliştirme ve test yapılabilir.

## Test (Postman)

`postman/otel_api.postman_collection.json` dosyasını Postman'e içe aktar (Import) ve **Run collection** ile sırayla çalıştır. Her istek kendi test betiğini (`pm.test`) içerir; token'lar ve kayıt kimlikleri koleksiyon değişkenlerinde otomatik saklanır. Koleksiyon 6 klasördür: kimlik, katalog, rezervasyon, konaklama, yönetici CRUD, raporlar. Yetki testleri (401 / 403 / 404) ve iş kuralı testleri (çakışma 409, tekrar check-in 409 vb.) dahildir.

**Not:** kayıt adımı e-posta doğrulama kodu gerektirdiğinden, koleksiyonu çalıştırırken `.env` dosyasına geçici olarak `DOGRULAMA_KODU_ZORUNLU=0` ekle ve sunucuyu yeniden başlat; bitince satırı sil. (Kodlu akışı tarayıcıdan gerçek e-postayla dene.)

**Başarısız check-out'ta ROLLBACK testi:** yönetici `test_hata=1` ile check-out çağırır, `sp_checkout` sonunda bilerek hata üretir ve transaction geri alınır (istek 4xx/5xx döner). Ardından beş ayrı istek, işlemin hiçbir yan etkisinin kalmadığını otomatik doğrular: konaklama hâlâ açık (`gercek_cikis` boş), oda hâlâ `dolu` (trigger etkisi geri alındı), rezervasyon hâlâ `onayli`, ödeme sayısı değişmedi, temizlik kaydı oluşmadı. Ardından normal check-out `COMMIT` ile tamamlanır ve tekrar check-out `409` döner.

## Proje yapısı

```
backend/
  app.py                 Uygulama fabrikası, JWT ve hata yönetimi, giriş noktası
  config.py              .env ayarları
  database.py            MySQL bağlantı havuzu
  controllers/           Flask Blueprint'ler (HTTP katmanı)
  services/              İş kuralları
  repositories/          SQL ve prosedür çağrıları
  models/                Entity sınıfları
  utils/                 yetki, doğrulama, hatalar, e-posta
  requirements.txt
database/
  schema.sql             Tablolar, indeksler, fonksiyon/prosedür, trigger, view
  seed_data.py           Örnek veri üretici
  indeks_olcum.py        İndeks performans ölçümü
  indeks_sonuclari.md    Ölçüm sonuçları
  misafirleri_temizle.py Misafir verisini temizleme aracı
frontend/                Misafir, resepsiyon, yönetici ekranları (HTML/CSS/JS)
postman/                 Postman koleksiyonu
er_diyagrami.png         ER diyagramı
er_modeli.mwb            MySQL Workbench modeli
```
