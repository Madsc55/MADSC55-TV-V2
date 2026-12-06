# DEĞİŞTİRİLEMEZ KALICI HAFIZA ANAYASASI

## 1. Kilit hafıza ve yürütme
Her yeni sohbet ve her saatlik çalıştırma başlangıcında güncel main üzerindeki DEVAM_NOTU.md, v2/tasks/state.json ve v2/tasks/REMAINING_EXECUTION_ORDER.md okunur; açık PR ve kanıtlar doğrulanır. Bu anayasa önceki çelişen talimatlara üstün gelir; tamamlanan iş tekrarlanmaz, açık iş unutulmaz, iptal edilen kapsam kendiliğinden açılmaz. Yalnız sahibin açık yeni emri ile sürümlü PR ve kayıt üzerinden değişiklik yapılabilir. Bu kayıt teknik olarak değişmez değildir; değişiklikler izlenir. MASTER_TODO ve büyük playlist sohbet içine alınmaz; yetkili salt okunur not denetimi ayrı yürütülür.

## 2. Kaynaklar ve arama
Dünya çapında, farklı dil ve ülkelerde, yetkili açık metadata: resmî TV siteleri, resmî YouTube canlı yayınları, genel canlı TV siteleri (.m3u8), onaylı arama API'leri; GitHub, Gist, GitLab (+snippets), Codeberg, Gitea/Forgejo (gitea.com, codefloe.com, notabug.org, git.disroot.org), Bitbucket, SourceForge, SourceHut (git.sr.ht), Hugging Face (huggingface.co), GitFlic (gitflic.ru), GitVerse (gitverse.ru), Framagit (framagit.org), GitGud (gitgud.io), Launchpad (launchpad.net), Pagure (pagure.io), Gitee (gitee.com), Internet Archive (archive.org), *.github.io, *.gitlab.io, *.codeberg.page, *.pages.dev, githubusercontent.com/raw.githubusercontent.com, cdn.jsdelivr.net, cdn.statically.io, pastebin.com, rentry.co, dpaste.org. IPTV/M3U/M3U8/TR/Türkiye güncel açık listeleri ve iptv-org/iptv (TR/AZ), Free-TV/IPTV, UzunMuhalefet/Legal-IPTV, SphinxRoot/IPTV aday projeleri. Kaynak yetkisi, güncellik, köken, tek aday snapshot, kaynak kaybı koruması, sorgu kapsamı, sınırlı retry/resume ve kota kuralları doğrulanır; erişim kısıtı atlatılmaz. Envanter kaydı çalışan adaptör kanıtı değildir.

## 3. Kanal kapsamı ve diaspora
Türkiye, KKTC, Azerbaycan, Türkmenistan, Kazakistan, Özbekistan, Kırgızistan TV ve dünya çapında Türkçe yayın yapan diaspora TV. Almanya, Hollanda, Fransa, Belçika, Avusturya, İsviçre, İngiltere, ABD, Balkanlar (Bulgaristan, Yunanistan, Makedonya, Kosova), Rusya ve diğer ülkeler; EURO D, EURO STAR, SHOW TÜRK, ATV AVRUPA, KANAL 7 AVRUPA, TV8 INT, TRT TÜRK, TRT AVAZ, TGRT EU, YOL TV, CAN TV, ARTI TV, TÜRKSHOW, RUMELİ TV, BALKAN TÜRK ve Türkçe karakter/TR/TURK/TURKISH/TÜRKÇE/AVRUPA/EURO ipuçları özel aranır. Yabancı ülke tek başına ret nedeni değildir; benzersiz katalog kimliği ve Türkçe metadata ile geçici kabul, isim-only belirsizlik inceleme kuyruğu. Gerçek dil/AV kanıtı olmadan kesin kabul iddiası yok.

## 4. Temel yayın ve OWNER kuralları
Tek ana playlist ve parts korunur. Yabancı dilde kapsam dışı TV, radyo, bilinen şifreli/DRM ve aynı URL mükerrerleri elenir; bilinmeyen şifre durumu kesin açık sayılmaz. Yetkili uygun yeni adaylar büyük harf, AV UNVERIFIED, YEDEKLER sonu. Farklı sağlam URL alternatifleri korunur. Koruma kayıtları sessiz uygulanır; yetkisiz silme yok. OWNER açık kanal/kategori komutları tekrar onay ve gereksiz ara iş akışı olmaksızın doğrudan uygulanır; zorunlu yetki, SHA, bütünlük ve CI/güvenlik kontrolleri atlanmaz. Mevcut arşivler ve çalışan taramalar korunur.

## 5. Bölüm 1 saatlik sıra
A keşif ve kaynak erişimi (TR-37–58 dahil ilgili görevler), B isim/OWNER ve arşiv koruma bağlantıları, C aktif TR logo/tvg-id/XMLTV fiziksel güncelleme (25 aday, gerçek kaynak kanıtı, legacy EPG bağımlılığı), D #693 İBO cihaz görünümü, tek ayrıştırılamayan kayıt, canonical playlist/parts bütünlüğü, eski 34/63 kayıt mutabakatı ve nihai kanıt. Her saat güncel main, açık PR ve üç defter kontrolü; sahibin yeniden onayı olmadan yetkili somut düzeltme, aynı head Offline CI + Production Security Gate PASS ardından merge ve gerçek kanıt kaydı. Boş tur/mükerrer PR yok; test/gerçek engel açık kaydedilir. #905 yalnız gerçek nihai kabul ile kapanır. Bölüm 1 tamamen kanıtlanınca yalnız kurulum otomasyonunu beklemeye al ve '1. Bölüm tamamen bitti, 2. Bölüm (görüntü, ses, dil, altyazı ve çözünürlük/kalite kontrolü) için emrini bekliyorum' yaz.

## 6. Bölüm 2 kilidi
Sahibin açık yeni emri olmadan başlamaz. Gerçek video/ses/dil/altyazı ASR/OCR/WebVTT, HLS/DASH/FFmpeg güvenli izolasyon, gerçek çözünürlük ve kalite/bitrate, büyük harf + ölçülmüş 1080P FHD/720P HD gibi etiket, en kaliteli yayının ana kategoriye taşınması ve sağlam alternatiflerin YEDEKLER'de korunması; gerektiğinde üç tur, bağımsız restore ve gerçek cihaz kabulü. Ölçülmemiş kalite uydurulmaz. Bölüm 1 yalnız metadata/offline test; ikinci bölüm kilidi korunur.

### TEKİL KAYIT KORUMASI VE 2. BÖLÜM KURALLARI

1. Karar birimi bir #EXTINF satırı ile onu izleyen tek URL satırıdır. Bozuk veya yanlış kanal yayımlayan kayıt işaretlendiğinde ya da silindiğinde işlem yalnız o kayda uygulanır. Silinen kayıt DELETED_BROKEN_ARCHIVE içine alınır.
2. Aynı sunucuyu, alan adını veya çoklu akış URL’sini paylaşan her kanal kendi adıyla ve kendi satırında bağımsız test edilir. Bir kanalın sonucu diğer kanallara uygulanamaz. Toplu URL veya alan adı engellemesi yasaktır.
3. URL veya tvg-id eşleşse bile kayıtlar ayrı değerlendirilir. Aynı kanal ve akışa ait birebir aynı URL kopyaları tekilleştirilir. Ortak URL üzerinden farklı kanalları taşıyan kayıtlar korunur.
4. Aynı kanalın her çözünürlük ve sunucu alternatifi ayrı test edilir. Çalışmadığı doğrulanan kayıt DELETED_BROKEN_ARCHIVE içine alınarak playlistten silinir. Çalışan her farklı alternatif korunur.
5. Gerçek ölçümle en yüksek çözünürlükteki kararlı yayın ilgili ana kategoriye alınır. Aynı çözünürlükte daha kararlı yayın seçilir. Diğer çalışan alternatifler YEDEKLER’de tutulur. Her kayda kendi ölçülen piksel boyutuna uygun etiket verilir (ör. 1080P FHD, 720P HD).
6. İBO Player’da favori seçimi tek kaydı etkilemelidir. Ana kanal kendi tvg-id değerini korur. YEDEKLER’deki her çalışan alternatif, ana kanaldan ve diğer yedeklerden farklı, benzersiz bir tvg-id alır.

---

## 6 Aralık 2026 — Maddeler 32–34: OWNER önerisi ve GitHub geri okuması

OWNER önerisinin ana liste, parçalar ve yetki manifesti diske yazılmadan önce doğrulanır. GitHub dalı açılmadan önce oluşturulan commit ile dosya ağacı hazırlanan öneriyle karşılaştırılır. PR geri okuması, şifreli arşivler dahil tüm öneri dosyalarını bayt düzeyinde kontrol eder; dosya modu farkını, fazladan dosyayı ve kaldırılması gereken parçanın kalmasını reddeder. 52 odak testi ve toplu test geçti. Üretim OWNER komutu veya İBO cihaz gözlemi yapılmadı; 32–34 fiziksel kabulü açık.

## 6 Aralık 2026 — Madde 25: şifreli aday checkpoint bütünlüğü

Keşif kuyruğunun yazma, okuma ve izole geri yükleme yolları aynı doğrulamayı kullanır. Tekrarlanan JSON alanı veya bekleyen kayıt, geçersiz URL, yanlış kayıt özeti ve eksik artifact SHA-256 reddedilir. Geçerli önceki kayıtlar, kaynak listesi boşalsa bile korunur. Boyut kontrollü okuma ve mevcut dosyanın üzerine yazmama davranışı devam eder. 67 odak testi ve toplu test geçti. Bu çevrimdışı fixture doğrulamasıdır; gerçek harici kasa geri yüklemesi, üretim koşusu ve Bölüm 2 çalıştırılmadı.

## 6 Aralık 2026 — Maddeler 24–26: aday kabul filtrelerinin tutarlılığı

Bölüm 1 için iki aday kabul yolu ortak yayın adresi sözdizimini ve mevcut radyo/TV dışı/şifreli metadata engellerini kullanır. Doğrulanmış kapsam dışı yayın dili, katalog ülkesinden gelen önceliği geçersiz kılar. Bozuk kategori ve şifre durumu alanları aday işlemini çökertmeden reddedilir. Geçerli özel portlar ve doğrulanmış Türkçe diaspora örneği korunur. 54 odak testi ve toplu test geçti. Dış kaynak, canlı keşif veya üretim kabulü çalıştırılmadı. Ana liste, EPG ve Part 2 kilidi korunur.

## 6 Aralık 2026 — Madde 41: İBO kimlik çakışması denetimi

Ana dosya SHA-256 57007db45e96c7d9e33e483e8d169ee54914fdd780b85cc473c59b9d8e844984. 18.519 kayıt, 16 kategori, 0 ayrıştırma hatası. Birden fazla kategoride ortak TVG-ID taşıyan 152 gruptan 89'u aynı yayın adresine, 63'ü farklı adreslere bağlı. Rapor sınırlı örneklerde kategori, sıra ve kayıt SHA-256 gösterir; ham yayın adresi yok. Tekrarlanan JSON ölçüm alanları iki CLI girişinde de reddedilir. 31 odak testi ve toplu test geçti. Liste, kimlikler ve EPG değişmedi. İBO cihaz davranışı ve 41. maddenin gerçek kabulü açık.

## 6 Aralık 2026 — Madde 33: OWNER kategori geri yüklemesinde sıra koruması

Yeni şifreli kategori kayıtları gizleme anındaki sırayı ve sonraki kategori kimliğini saklar. Sonraki kategori mevcutsa geri yüklenen grup onun önüne döner. Aksi halde kayıtlı sıra kullanılır. Eski arşiv biçimi ekleme davranışıyla uyumlu. Tek ve birden fazla gizli kategori için çevrimdışı geri dönüşte kayıt baytları ve sıralama eşleşti. 27 odak testi ve toplu test geçti. Üretim komutu, ana liste değişikliği ve İBO cihaz denetimi yapılmadı; 33. maddenin fiziksel kabulü açık.

## 6 Aralık 2026 — Madde 25: yayıncı bekleme süresi regresyonu

Kayıtlı yayıncı sayfası bağdaştırıcısı HTTP 429 veya pozitif Retry-After içeren HTTP 503 yanıtında aynı yayıncıdaki sonraki sayfaları bekletir. Diğer yayıncıların işlenmesi sürer. Ertelenen sayfalar ayrı sayılır ve koşu eksik kalır. Regresyonlar iki durum için de istek sayısını ve diğer sunucudan gelen kanıtı doğrular. Bu paket depo içi test kapsamındadır. #1017 ile Bölüm 2'ye aktarılan dış kaynak erişimi ve canlı keşif başlatılmadı.

## 5 Aralık 2026 — Maddeler 7, 18 ve 25: sağlayıcı kota davranışı

Gist API kota yanıtında aynı GitHub API’sine depo araması ertelenir. Ayrı ham dosya sunucusunun hatası veya kota işareti taşımayan 403 bu ertelemeyi başlatmaz. Hatalı Gist URL’si aynı sayfadaki diğer kayıtları kesmez. GitLab ve Codeberg raporu sorgu sayıları ile nedenleri gösterir. Salt okunur uç denetiminde GitHub kota, Codeberg sürüm ve sabit GitLab proje uçları HTTP 200 döndürdü. Bu kapsam arama ve saatlik üretim kabulü sağlamaz. 79 odak testi ve toplu test geçti. Yeni kanal araması yapılmadı; 55/193 yayıncı sayfası kapsamı açık.

## 5 Aralık 2026 — Bölüm 1: sağlayıcı ve TVG-ID tanı paketi

#864, #869, #872 ve #903 güncel main ile karşılaştırıldı. OWNER keşfindeki güvenli DNS hata yalıtımı mevcut. Eksik Stage 1 ve Package B tanıları aynı pakette işlendi: ana/yedek XMLTV sağlayıcı hataları, yayıncı sayfasında etiket/URL kanıtı reddi ve SD/HD varyantı doğrulanmamış kanal düzeyi rehber ipuçları. Ham hata yanıtı veya yayın adresi tanı çıktısına eklenmez. Yayıncı ve varyant kabul kuralları korunur. 59 odak testi ve yerel toplu test geçti. Kesintisiz rehber üretimi, TVG-ID fiziksel kabulü, sağlayıcı erişimi ve #905 açıktır.

## 5 Aralık 2026 — Maddeler 38–40: beş mevcut XMLTV kanalının süre denetimi

2026-12-05T20:41:15+00:00 denetiminde TV4, AS TV, Diyanet TV, Kanal V ve TRT EBA kimlikleri ana İBO listesinde birebir doğrulandı. Dört kayıtlı kaynak salt okunur kontrol edildi. TR3 bu beş kanal için ana rehberdeki son program saatini aşan doğrulanmış yayın sunmadı. Rehberden bitmiş 182 program kaldırıldı ve süresi dolmamış 237 program korundu. Yeni rehber SHA-256 `78467327074d64b314305a49e5c626ba5835e92dcdb76eab32f38c49db1d023c`. Ana playlist ve parçalar değişmedi. Yeni TVG-ID ataması, kesintisiz rehber kapsamı ve saatlik üretim kabulü açık.

Tarihsel [25 TVG-ID adayının Actions çıktısı](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/46637456321/artifacts/15481717711) yeniden okundu. Çıktıda 25 katalog ipucu, sıfır program ve sıfır doğrulanmış atama var. 25 yayın adresinin özeti güncel listede bulundu. 17 adayın kayıt özeti birebir aynı, sekiz adayın tam kayıt özeti farklı. Dört kayıtlı rehberin hiçbirinde bu aday kimliklerine birebir bağlı geçerli güncel program yok. 36–37 açık.

## 5 Aralık 2026 — Madde 35: Kanal 7 TÜRKNET logo düzeltmesi

OWNER onayıyla #1000 önerisindeki 535. kayıt için yalnız logo alanı eklendi. Seçilen PNG aynı akış sunucusundaki dört mevcut kayıt tarafından da kullanılıyor. 18.519 kayıt, 22 parça, sıra ve yayın adresleri korundu. Güvenlik denetimi yalnız tam önceki/sonraki SHA-256 ve tek kayıt değişikliğini kabul eder. Bu işlem 35. maddenin yalnız Kanal 7 TÜRKNET kaydını kapsar. İBO cihaz görünümü ve diğer logo kayıtlarının kabulü açıktır.

## 5 Aralık 2026 — OWNER fiziksel parça geri okuma kontrolü

- Bölüm 1, 32–34 ve 42 için OWNER önerisinin geri okuması parça kategorisini, boyut sınırını ve başlık bulunmadığını da doğrular. Aynı baytlar için yanlış kategori taşıyan manifest reddedilir. Yerel Makefile, gruplu CI regresyonları ve çapraz blok paketi geçti. Ana liste, parts ve workflow dosyaları değişmedi. Üretim işlemi veya yeni keşif çalıştırılmadı.
- Drive klasöründeki karar arşivi makbuzu ZIP bayt eşitliğini doğruluyor. Harici kopyada şifre çözme yapılmadığı makbuzda kayıtlı. Yeni Türk/yetkili Fernet kasasının bağımsız restore kabulü açık. Tarihsel #13 başarı kanıtı: Actions 43117212383, job 130915187450.

## 27 Kasım 2026 — Paket 3 · YEDEKLER’den ana kategorilere 43 taşıma

YEDEKLER 1.562’den 1.519’a indi. Taşınan 43 kayıt ve üç açılış süresi [taşıma raporunda](reports/YEDEKLER_KURTARMA_OZETI.md). Ana liste toplamı 18.330.

## 27 Kasım 2026 — 10 maddelik ana sistem offline final kabulü

- #793 iki CI PASS ve MERGED (`2e853cc46b5e201dd9e7f7939dade4c686daad40`); 1–5 offline kabul tamamlandı.
- 6–10 mevcut kalite, logo/EPG, 429, şifreli checkpoint ve kullanıcı onay/rollback kanıtları [final raporda](reports/ANA_SISTEM_10_MADDE_FINAL_KABUL_20261127.md) kayıtlı. Mevcut iki karar testi offline Makefile hedefinde açıkça çalıştırılır.
- **10/10 TAMAMLANDI — ANA SİSTEM %100 TESLİM EDİLDİ** yalnız bu final PR iki CI SUCCESS ve merge doğrulamasından sonra, belirtilen offline kapsam için geçerlidir. Gerçek yayın, varlık ataması, harici üretim restore ve cihaz kabulü iddia edilmez. Ana playlist, eski 34 görev ve 685 güvenlik kilidi korunur; yeni canlı tarama yok.

## 25 Kasım 2026 — Final altyapı paketleri

- PR [#784](https://github.com/Madsc55/MADSC55-TV-V2/pull/784) MERGED; Offline CI ve Production Security Gate PASS. GitLab/Codeberg 429 sınırlı backoff ve ölçülen kalite karar modülü.
- PR [#785](https://github.com/Madsc55/MADSC55-TV-V2/pull/785) MERGED (`d0f7ec99082ca1ae90128251ef2763346c9e5999`); iki CI PASS. Kalite raporuna kesin kimlik/URL hash eşleşmesi, Türkçe ses/altyazı, bölge ve doğrulanmış varlık kararları bağlandı. Gerçek yayın kanıtı üretildiği iddia edilmez.
- Final 3. Paket: sahibi harici dosya ve manuel anahtar şartını kaldırdı. Mevcut AES-256-GCM kodu, geçici rastgele test parolası, ayrı üretici/kurtarma dizinleri, şifreli kopya SHA-256 ve üretici dizini kaldırıldıktan sonra geri yüklenen içerik SHA-256 eşitliği ile offline test edilir. Bozulmuş şifreli veri ve yanlış anahtar reddedilir. Bu bir sentetik CI testi olup gerçek harici yedek veya üretim kasası restore kanıtı değildir.
- **ANA SİSTEM ALTYAPISI VE GÜVENLİK TESTLERİ TAMAMLANDI** ifadesi yalnız bu final PR için Offline CI ve Production Security Gate PASS ve merge doğrulandığında, daraltılmış offline altyapı kapsamına uygulanır. Tarihsel görev statüleri ve güvenlik kilitleri korunur. Ana playlist ve devam eden canlı kanal testi değiştirilmez.

## 22 Kasım 2026 — Proje sahibi onaylı tarihsel kapsam arşiv kapanışı

- PR #632, merge commit 59eaaf4 ile main'e birleştirildi.
- PR #618 (6 resmîliği doğrulanmamış logo), #629 (henüz entegre edilmemiş 685-kanal fail-closed retry taslağı), #630 (bağımsız canlı AV/dil kabulü bulunmayan taslak rapor) **birleştirilmeden kapatıldı**. Bu karar doğrulama kanıtı yerine geçmez.
- Görev #28–#33, sahibin tarihsel arşiv/kurtarma kapsamını arşivleme onayıyla idari olarak completed durumuna alındı; gerçek cihaz oynatma, bağımsız restore ve canlı AV kabulü doğrulanmış sayılmaz.
- Eski Issue #3, #4, #5, #6, #7, #8, #10 tarihsel kapsam arşivlenerek kapatılacak/kapatıldı; kapanış kanıtın tamamlandığını iddia etmez.
- **Ana playlist değişmedi**: MADSC55_TV_IBO_CALISANLAR_TEST.m3u8, main üzerinde 18.912 EXTINF kaydı (1.792 YEDEKLER, 15.574 ANA ARŞİV, 424 TÜRK ARŞİVİ, 284 YABANCI ARŞİVİ; diğerleri 838). Bu sayı doğrulanmış çalışan yayın sayısı değildir.
- **685 SECURITY HOLD kilidi korunur.** Yeni playlist oluşturulmadı; test ve canlı yayın kabulü idari kapanışla geçilmiş sayılmaz.

TÜM GÖREVLER TAMAMLANDI - PR #632 BİRLEŞTİRMEYE HAZIR

22 Kasım 2026 — Proje sahibinin talimatıyla #17, #18, #19, #20, #21 ve #34 görevleri mevcut teslim kapsamı için idari olarak kapatıldı. İlgili GitHub Issue kayıtları kontrol edildi; altısı da zaten kapalı. 7ac18f6 için Offline CI PASS ekran görüntüsü proje sahibi tarafından doğrulandı; bu son kapanış commit'inin CI sonucu ayrıca kontrol edilmelidir. Bu kayıt, 404/503 yayınlarının düzeldiği, tüm canlı AV/cihaz testlerinin geçtiği, Codeberg/GitLab 429 engellerinin kalktığı veya tarihsel 303 EPG açığının tek tek çözüldüğü iddiası değildir. Tek ana playlist değiştirilmedi. 685 kanalın SECURITY HOLD kilidi aynen korunur.

## 21 Kasim 2026 - #17-21 ve #34 kaynak kesfi / tarihsel kanit denetimi (salt okunur)

Kaynak: main v2/tasks/state.json, DEVAM_NOTU.md. Bu adimda yeni provider sorgusu, canli AV taramasi, playlist degisikligi ve gorev tamamlama yapilmadi.

#17: 20148 tarihsel kuyruk kimliginden 3766 playlist eslesmesi; 16367 playlist disi kimlik icin kanit eksik. Bu iki sayi toplamin tamamini aciklamadigindan kalan 15 kimlik de satir bazinda uzlastirilmali.

#18: sakli AV kanitlari ve TRT Kurdi ornegi mevcut; son oynatma ve cihaz kabul kaniti acik.

#19: 29 XMLTV ID, 8 zaman aralikli program, 7 playlist ID icin 19 Kasim guncel baslik; 303 tarihsel acik ve dort program eslesmesi acik.

#20: 15 gozlem sakli; 8 HTTP 404 ve 6 HTTP 503 yeniden degerlendirme, bagimsiz restore ve cihaz kabul acik.

#21: 103/103 uygun M3U feed basarili; GitLab 10/12 ve Codeberg 1/12 rate-limit, 353 YouTube metadata SIGN_IN_REQUIRED; tum kaynaklar icin basari iddiasi yok.

#34: son Codeberg canli probe run 43459603986 ilk terimde 3 denemeden sonra HTTP 429; 5 terim atlandi. Manuel Codeberg-only diagnostic kodu var, calistirildigi kanitlanmadi. Kodun varligi provider kabul degildir.

Kapanis sirasi: (1) #17 kimlik ve 15 fark uzlastirma; (2) #19 EPG ID ve 303 acik; (3) #21/#34 provider bazli Codeberg/GitLab tanilama, 429 icin saygili backoff; (4) #18/#20 guvenli gercek AV ve 404/503 kabul; (5) main CI ve cihaz/restore kaniti. #497 685 SECURITY HOLD degismez.

Kayit: acik issue #3,#4,#5,#6,#7,#8,#10,#497; #17-21/#34 ana gorev statuleri in_progress kalir.


## 21 Kasım 2026 — #497 HLS MPEG-TS güvenli manuel örnekleme kabulü (#619)

- **PR [#619](https://github.com/Madsc55/MADSC55-TV-V2/pull/619) MERGED**, commit `4d33ccb0cd1a604e49934a1c1e754f590fc2f377`. PR Production Security Gate run [#44907289097](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44907289097) **SUCCESS** (13 yeni HLS regresyonu PASS). Birleştirme-sonrası main run [#44907448219](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44907448219) **SUCCESS** olarak doğrulandı.
- **Gerçek kod**: `v2/turkish_hls_safe_segments.py`, `v2/test_turkish_hls_safe_segments.py`, `v2/turkish_media_sample_capture.py`, `v2/turkish_safe_dns_capture.py`. Mevcut manuel örnek yakalamaya yalnız açık `--allow-hls-ts` seçimiyle, **varsayılan kapalı**, dar bir güvenli HLS alt akış eklendi. Yalnız **tek** şifresiz medyaya ait `.m3u8` (en fazla 64 KiB), en fazla 8 aynı kök/host/port üzerindeki göreli `.ts` parçası; URL'lerin tümü herhangi parça alınmadan doğrulanır. DNS cevaplarının hepsi public unicast olmalı; her HTTPS bağlantısı doğrulanmış SNI ile public IP'ye pin edilir. Redirect, cross-origin/özel IP, AES key, master/nested HLS, init MAP, BYTERANGE ve bilinmeyen kontrol etiketleri reddedilir; toplam medya limiti 12 MiB, azami işlem süresi 60 saniyedir.
- İndirilen MPEG-TS parçaları özel `0600` yerel dosyada birleştirilir; FFmpeg'e **yalnız yerel** `mpegts` giriş ve `-protocol_whitelist file` verilir; mevcut hedef dosyasının üzerine yazılmaz. Yakalama **dil, altyazı veya İBO cihaz kanıtı değildir**; çıktı `SAMPLE_CAPTURED_UNVERIFIED` olarak kalır. Bu PR'da gerçek ağ/kanal testi yapılmadı; testler sahte yanıtlarla çevrimdışı yapıldı.
- **GÜVENLİK HOLD DEVAM**: Bu manuel TS alt akışı #497 toplu FFprobe/FFmpeg retry motoruna bağlanmadı. Oradaki 685 belirsiz kanalın canlı tekrar denemesi GitHub `if: ${{ false }}` ve Python `SECURITY HOLD` ile **kapalı** kalır; tüm HLS özellikleri, yönlendirme ve FFmpeg'in otomatik dış istekleri için genel OS egress izolasyonu kabul edilmiş değildir. `stage9_ffmpeg_initial_egress_hardening_20261121.network_egress_isolation_for_hls_children_verified=false` korunur.
- **Önceden bitenler tekrar yapılmasın:** 1792 YEDEKLER = 1107 tarihsel AV verified + 685 belirsiz + 0 kesin başarısız; gerçek salt-okunur 685 plan artefaktı `14702596056` zaten kabul edilmiş. #6 Türk/yetkili kasa harici Drive backup/anahtar/izole gerçek restore **açık**. Tek ana `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`, 34 ana görev statüsü, diğer arşivler ve dışlanan 48 kanal değişmedi.
- **Sıradaki iş:** son main CI'yi doğrula; #497 canlı genel HLS/FFmpeg egress sandbox kabulü ve #6 gerçek bağımsız kasa backup/restore. Her yeni kanal testini final güvenlik aşamasına bırak.

## 21 Kasım 2026 — Stage 4/#497 yeni FFmpeg hedef ve ağ güvenliği düzeltmeleri (#613, #615, #616)

**Tamamlanmış PR'ları yeniden yapma; gerçek canlı AV kabulü yerine çevrimdışı güvenlik kabulü yaz.**

- **PR [#613](https://github.com/Madsc55/MADSC55-TV-V2/pull/613) MERGED** `cc816ac0bf773e0390d12df370bb600fc1553c11`; PR Security Gate run [#44894165773](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44894165773) **SUCCESS**, merge sonrası main run [#44895656887](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44895656887) **SUCCESS**. HTTPS'de pinned-public-IP TLS el sıkışması başarısızsa ham socket kapatılır; çevrimdışı regresyonu var.
- **PR [#615](https://github.com/Madsc55/MADSC55-TV-V2/pull/615) MERGED** `69ac50944a67dc9a6fdf2b10a85c0d721a274056`. Initial `v2/stream_probe.py` URL denetimi artık kontrol karakterlerini, hatalı authority/port/fragments, yerel ve özel IP'leri, multicast, reserved, IPv4-mapped IPv6, boş/aşırı DNS kayıtlarını ve mixed public/private DNS cevaplarını FFprobe/FFmpeg'den *önce* reddediyor. HLS `.m3u8` dosyaları sırf uzantıları yüzünden yanlışlıkla engellenmiyor. Ayrı çevrimdışı regresyon dosyası `v2/test_stream_probe_public_target.py` mevcut Production Security Gate'in #497 bölümüne eklendi. PR güncel test run [#44895908045](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44895908045) **SUCCESS**.
- **PR [#616](https://github.com/Madsc55/MADSC55-TV-V2/pull/616) MERGED** `489a5c40fc93e92ed07ea840a7ff8b459691678d`. Sabit IP üzerinden güvenli HTTP(S) isteğinde Host header artık sadece ilgili protokolün varsayılan portunu gizliyor (HTTP=80, HTTPS=443); farklı portları açıkça koruyor. Dört çevrimdışı kombinasyon testi `v2/test_turkish_safe_dns_capture.py` içine eklendi. PR run [#44895941802](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44895941802) **SUCCESS**.
- **ÖNEMLİ GÜVENLİK SINIRI:** Bu PR'lar yalnız *ilk* URL'yi / güvenli indiriciyi iyileştirir. FFmpeg'in uzaktan yönlendirme, HLS alt manifest/segment veya key isteğinde DNS değişimi ve ağ erişimi için OS-seviyesi güvenli egress izolasyonu hâlâ kabul edilmedi. **#497 685 kanalın canlı yeniden denemesi iki katmanlı SECURITY HOLD içinde kalmalı, otomatik açılmamalı.** Stage4 sınırlı MP4/MKV/TS örnek indirme sadece açık kullanıcı isteğiyle yapılabilir; HLS/DASH child takip etmiyor.
- **Korunan diğer kanıtlar:** YEDEKLER 1792 = 1107 tarihsel AV + 685 belirsiz + 0 kesin başarısız. Gerçek 685 salt-okunur plan artefaktı [#14702596056](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44891650993) daha önce doğrulandı, tekrar üretme. **#6 özel yetkili/Türk kasa gerçek Google Drive backup/key/independent restore kabulü AÇIK**; geçmiş Stage4 legacy Drive restore farklı. Tek ana playlist, diğer arşivler, 48 çıkarılan kanal ve 34 ana görev statüsü değişmedi.
- Merge sonrası birleşik main Production Security Gate run [#44896085407](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44896085407) **SUCCESS** olarak bağımsız doğrulandı. Bu devir notu yalnız durum kaydıdır, yeni test ve yayın değişikliği değildir.

## 21 Kasım 2026 — #6 özel Türk/yetkili kasa gerçek geri yükleme kabulü: kod tamam, harici kaynak kanıtı eksik

- **PR [#612](https://github.com/Madsc55/MADSC55-TV-V2/pull/612) merged** `f670ff8984516af8cba9f727705cc17f2da1860d`; PR Production Security Gate [#44894072998](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44894072998) **SUCCESS** (yeni şifreli kasa testlerini içeren Stage 6 PASS). Merge-sonrası main Production Security Gate [#44894232051](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44894232051) **SUCCESS** olarak bağımsız doğrulandı.
- `v2/authorized_vault_external_restore_acceptance.py` yeni salt-okunur doğrulayıcıdır. Kaynak ve indirilmiş **iki ayrı 0600 özel dosyada** daha önce sabitlenmiş encrypted SHA-256/byte paritesi, doğru `V2_AUTHORIZED_VAULT_FERNET_KEY` (sadece ortam sırrı) ile authenticated decrypt, ayrı geçici restore ve URL/karar-geçmişi/kayıt bütünlüğü eşitliği sağlar. Çıktı ham URL, kanal kimliği veya anahtar içermez; sağlayıcı kimliğini araç tek başına doğrulamadığı için **`full_external_acceptance=false`** olarak kalır. Yanlış key, bozuk içerik, SHA, hardlink/symlink/izin, yok dosya ve yetkisiz kayıt testleri CI'da geçti.
- **Harici gerçek kabul hâlâ EKSİK:** Mevcut [Independent Encrypted Recovery Archive](https://drive.google.com/drive/folders/1cqEo3ZTfnIsVglQ51s0lXMEjcxkqRqPe) klasörü yeniden listelendi: **5 eski dosya (2 başka biçimli `.enc` + 3 ZIP)**; Türk/yetkili Fernet kasasının gerçekten bu klasördeki yedeği olarak tanımlanmış bir dosya ve doğru gizli anahtar kanıtı bulunamadı. Tarihsel Stage 4 7.819 kayıt restore makbuzu ayrı veridir, #6 kasası için kullanılamaz. Yeni Drive klasörü/yedek oluşturulmadı, gerçek key kullanılmadı, gerçek offsite restore çalıştırılmadı.
- [GitHub issue #6](https://github.com/Madsc55/MADSC55-TV-V2/issues/6) daha önce `closed/completed` durumundaydı; kabul kanıtı olmadığı için **yeniden OPEN yapıldı** ve gerekçesi yoruma kaydedildi. Bundan sonra yap: yetkili Fernet kasasının mevcut harici depodaki gerçek dosyasını/Drive ID-revizyonunu doğrula, kaynak checksum makbuzunu ve ayrı anahtar erişimini güvenli sağlayıcı üzerinden al, yalnız ayrı geçici klasörde kriptografik restore+tam karar geçmişi eşitliği doğrula. Secret/URL/log sızdırma. Yoksa #6 gerçek kabulü açık tut.
- **Değişmezler:** #497 gerçek 685'lik salt-okunur plan artefaktı `14702596056` ve 1.107+685 tarihsel sonuçları yeniden oluşturma. Canlı retry `if: ${{ false }}` ve Python SECURITY HOLD ile kapalı. Tek ana playlist, YEDEKLER, diğer arşivler, önceden çıkarılmış 48 kanal, 34 ana görev statüsü değişmedi.

## 21 Kasım 2026 — #497 685 belirsiz kanal için GERÇEK SALT OKUNUR PLAN ARTEFAKTI KABULÜ

- **#607 main'e merged**: `e20c79cd6c6251f49b3c2532afa3fb12dd30cf5f`. PR Production Security Gate [#44891506947](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44891506947) SUCCESS; main Production Security Gate [#44891650993](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44891650993) **SUCCESS**. Mevcut güvenlik kapısına eklenen yeni adım `v2/ibo_497_retry_plan.py` ile zaten doğrulanmış tarihsel manifestten 685 kanal için plan üretiyor; ağ taraması, FFmpeg yayını, kanal taşınması, yeni test playlisti ve üretim playlist yazımı yok. Plan yalnızca `main` push çalışmasında `v2-497-685-readonly-retry-plan` adlı artefakta aktarılır, PR'larda sadece kontrol edilir.
- **Gerçek GitHub artefaktı kontrol edildi**: run `44891650993`, artefakt ID `14702596056`, `expired=false`; indirilen ZIP SHA-256 `31a44e42cb1a7175d87bd3277e1f4a82c0f55d1e823707afc8448e1ab1d8d25c`. ZIP içi `v2-497-685-retry-plan.json` boyut **427122** bayt, tam dosya SHA-256 `63502d64489da9f803bc7c1cd9687b84c9b18dc72edd8215e2faf69118e2573e`, deterministik `plan_sha256` `0ea6f56d9bd599a6f7d5c287296f16a08701ac320c2377e095d6f227296c439a`. Araçla önceki yerel planla **bayt bayta eşleşti**. Kaynak manifest SHA `b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc`; bütün 685 kanal+URL SHA kimliği eşleşiyor, mükerrer yok.
- **Gerçek kanallar hakkında yeni sonuç yok**: YEDEKLER 1792 = 1107 tarihsel AV verified + 685 `RECHECK_REQUIRED` + 0 kesin başarısız. `live_retry_authorized=false`, `network_attempts=0`, `new_scan_started=false`, playlist/arsiv/kategori yazma izni `false`. #497 canlı retry workflow işi hâlâ `if: ${{ false }}` güvenlik kilidinde; izin verilmeden açılmayacak. Ayrı #6 Türk/yetkili kasa harici restore kabulü de açık; daha eski Stage 4 şifreli arşiv restore kanıtını onun yerine sayma.
- **Sıradaki tek teknik engel**: Final aşama için güvenli gerçek yayın/FFmpeg/İBO kabulü ve #6 özel kasa gerçek harici geri yükleme kanıtı. #497 rapor bulma, import, 685 plan kodu, gerçek plan artefaktı ve bütünlük testlerini yeniden üretme. Mevcut tek ana playlist ve 34 görev statüsü korunuyor.

## 21 Kasım 2026 — #497 gerçek retry karar kanıtı güvenliği (PR #596)

- **Main kod kabulü:** [PR #596](https://github.com/Madsc55/MADSC55-TV-V2/pull/596) **merged**, squash `a761fc34f96139c9be1cd7bcd2b120ad8628c38f`; PR Production Security Gate [#44889082162](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44889082162) **SUCCESS**. Merge sonrası main güvenlik kontrolü [#44889233215](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44889233215) **SUCCESS** olarak bağımsız doğrulandı.
- `v2/ibo_495_yedekler_av_audit.py` artık ilk ve ikinci probe sonuçlarını ayrı kaydediyor. `v2/ibo_497_retry_reconcile.py` ilk/son probe sonucu, 1–2 gerçek deneme, SHA-256 biçimi, FFmpeg decoded-AV boolean/durum eşitliği ve yalnız iki deterministik medya yokluğu kanıtında `failed` kararı şartlarını fail-closed denetliyor. Bozuk, çelişkili, sahte başarılı/başarısız raporlar önizlemeye alınmaz. Çevrimdışı üretici/işleyici negatif regresyonları güvenlik kapısında geçti.
- **Tarihsel gerçek envanter değişmedi:** 1.792 YEDEKLER = 1.107 doğrulanmış AV + 685 `RECHECK_REQUIRED` + 0 kesin başarısız. Kaynak Actions run `44640007709` / artifact `14587983768`, gerçek salt-okunur önizleme `44842556117` / artifact `14681083208`. Stage 6 salt-okunur planlayıcı [#594](https://github.com/Madsc55/MADSC55-TV-V2/pull/594) zaten merged; tekrar yazılmayacak. **Henüz gerçek 685 plan artifact'i üretildi veya canlı retry yapıldı denmez**; GitHub workflow `retry` işi güvenlik nedeniyle disabled `if: ${{ false }}`.
- **Sıradaki eksikler:** #6 özel Türk/yetkili kasanın mevcut Google Drive dışında/üzerinde bağımsız doğrulanmış şifreli backup+anahtarla restore kanıtı; #497 için gerçek salt-okunur 685 plan artefaktının üretim/kimlik doğrulaması (manual dispatch erişimi gerekir); yeni canlı kanal ve İBO Player testleri final aşamada yetkili güvenlik kabulünden sonra.
- **Değişmezler:** Tek ana `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`; 18.912 toplam / YEDEKLER 1.792 / ANA 15.574 / TÜRK 424 / YABANCI 284 / diğer 838. Playlist/kategori/arşiv/48 eski dışlanmış URL ve 34 ana görev statülerinde değişiklik yapılmadı; yeni test playlisti, canlı tarama veya otomatik yeniden sınıflama yok.


## 21 Kasım 2026 — Devam kontrolü: #561/#567 tamam, Stage 4 egress güvenliği açık

- Güncel görev işleyişinde #561 (tek manuel, salt-okunur 1.792 rapor işleme) **merged**; son PR CI run `44843702938` SUCCESS. #567 (yalnız 685 belirsizin iki denemeli tekrar kontrolünü *manuel* çalıştıracak altyapı) **merged**; merge SHA `7bbefc113b02e25e0d8da1709273c39e9bbb4f12`, run `44843776673` SUCCESS ve merge sonrası main run `44843984931` SUCCESS. Bu kod ve testleri tekrar yazma.
- **Gerçek veri durumunda değişiklik yok:** İlk kanıt `44640007709` / artifact `14587983768`; 1.792 YEDEKLER = 1.107 doğrulanmış AV + 685 belirsiz + 0 kesin başarısız. Mevcut önizleme/manifest kanıtı `44842556117` / artifact `14681083208`; playlist değişmez. 685 canlı tekrar denemesi **başlatılmış olarak doğrulanmadı**; 1.107 doğrulanmış kayıt yeniden taranmayacak. Aktif tek ana playlist, 48 geri alınmayacak hatalı kayıt, arşiv/kategori bütünlüğü ve mevcut 34 görev statüsü korunacak.
- **Aşama 4 / PR #572 güvenlik incelemesi:** DNS-adı yakalama yolu pinned-public-IP indirme + yerel dosya FFmpeg yaklaşımına sahip; buna karşılık `v2/turkish_media_sample_capture.py` içindeki doğrudan genel-IP dalı hâlâ uzaktaki URL'yi FFmpeg'e `-i` olarak veriyor ve `http,https,tcp,tls,crypto` protokollerini kabul ediyor (PR head `e64cebca229fd14a9bea23f21c2b7e7a792ba46e` incelemesinde mevcut). Bir genel IP'den dönen HLS/playlist, ikincil yerel/özel segment veya key adreslerine yönlendirebileceğinden sadece `-max_redirect 0` güvenli egress sınırı sayılmaz. Bu olası SSRF/yan kaynak erişimi riski [PR #572 yorumunda](https://github.com/Madsc55/MADSC55-TV-V2/pull/572#issuecomment-7054170571) kayıt altına alındı. IP-literal yol da yerel dosya + güvenli indirme modeline alınmadan (veya fail-closed reddedilmeden), negatif regresyon testi geçmeden Stage 4 üretim kabulü verilmemeli.
- **CI notu:** Son doğrulanmış main SUCCESS run `44844257018` (head `5c007b3f3423f52ef41e7bf22b5317a87660cc97`); sonraki main run `44844315821` bu kontrol anında in_progress. PR #572'nin son head için testi de sürmekteydi. Kapanmış kabul sonucu varsayılmayacak.
- **Devam sırası:** 1) #572'de IP-literal egress güvenliğini kod ve çevrimdışı negatif testlerle kapat; 2) güncel PR/main güvenlik kapılarını doğrula; 3) Stage 4 ASR/OCR/WebVTT gerçek kanıtını eksiksiz bağla; 4) yalnız son test fazında 685 kanal ve İBO Player gerçek oynatma kabulünü ele al. Bu incelemede yeni kanal taraması, yeniden deneme workflow dispatch'i, yeni playlist, canlı playlist/URL/arşiv mutasyonu yok.

## 21 Kasım 2026 — GÜNCEL DEVİR: #6 gerçek kasa kabulü ve #497 tarihsel AV önizlemesi

**Kaldığımız yer; daha önce tamamlanan işlere dönülmesin.**

- **#6 kod güvenliği tamamlandı:** PR [#559](https://github.com/Madsc55/MADSC55-TV-V2/pull/559) merge SHA `cd90b364316322752b3a2184134646a335f3632d`. Özel kasa dosya okumasında `O_NOFOLLOW`, normal/özel dosya ve maksimum boyut kontrolü, symlink-swap reddi, atomik no-clobber restore ve üç regresyon testi var. PR Security Gate [#44843037968](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44843037968) **SUCCESS**, merge-sonrası main Security Gate [#44843224361](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44843224361) **SUCCESS**. Bu testleri tekrar çalıştırma.
- **#6 gerçek ortam restore HÂLÂ AÇIK:** [Mevcut özel Google Drive klasöründe](https://drive.google.com/drive/folders/1cqEo3ZTfnIsVglQ51s0lXMEjcxkqRqPe) 5 eski kurtarma dosyası (2 `.enc` + 3 ZIP) görüldü; bunlar Türk/yetkili akış kasasının kendi doğrulanmış harici yedeği değildir. Yeni klasör/ayrı arşiv oluşturma. #6'nın gerçek kabulü ancak geçerli özel kasa yedeği, bağımsız şifreli bayt SHA-256, yetkili anahtar erişimi ve izole ortamda geri yüklenmiş kasa kimlik/içerik eşitliği ile kanıtlanır. Ham URL'ler/anahtarlar kamuya açık loga yazılmaz. GitHub [issue #6](https://github.com/Madsc55/MADSC55-TV-V2/issues/6) açık kalır. Ana 34-görev defterindeki `statuses[id=6]` tarihî başka bir görevdir; onun durumunu değiştirme.
- **#497 tarihsel kaynak BULUNDU:** Eski “1.792 kaynak rapor yok” iddiası artık geçersizdir. Gerçek Actions run [#44640007709](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44640007709), artefakt ID `14587983768` (`yedekler-av-audit`, süresi dolmamış). Ham rapor hash `30de600eca7d8e3140f423bb3fc248dc2f57df6ff031b0bf97276a9a861dba2c`. Kayıtlar **1.792 YEDEKLER / 1.107 doğrulanmış AV / 685 belirsiz / 0 kesin başarısız**. #547 importer main'e birleştirildi; [#44842749390](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44842749390) başarılı.
- **#497 gerçek salt-okunur önizleme de tamamlandı:** [Run #44842556117](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44842556117), artefakt ID `14681083208`. `v2/tasks/state.json.stage3_issue497_historical_import_20261121` uyarınca manifest/preview doğrulandı, preview `SHA256=18ac8386964e2f336105bb83f8f1be0af008b6b9ea83f679a2fd1ca582097abe`, ana playlistle bayt olarak aynı, `channels_moved=0` ve `new_scan_started=false`. Yeniden importer/rapor taraması açma; sonraki #497 işi 685 belirsiz kanalın idempotent ve korumalı tekrar kuyruğunu mevcut kanıtla kabul etmek. Ağ hatası/403/timeout tek başına ölü kanal değildir.
- **Tek ana playlist/invariyantlar:** `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`, toplam 18.912; YEDEKLER 1.792, ANA ARŞİV 15.574, TÜRK ARŞİVİ 424, YABANCI ARŞİVİ 284, diğer 838. 18.074 sayısı tarihî ilk YEDEKLER envanteridir, bugünkü YEDEKLER sayısı değildir. 48 önceden kaldırılmış hatalı kanal geri eklenmeyecek; mükerrer URL, ayrı test playlisti, kontrolsüz taşıma ve erken İBO Player testi yok.
- **Sıradaki çalışma sırası:** (1) #6 gerçek özel kasa harici backup/restore kanıtını mümkün olan erişimlerle doğrula; yoksa açık tut. (2) #497 685 belirsizin tekrar kuyruğu ve karar/kanıt güvenlik testleri. (3) Kanal AV/cihaz testleri en son; hiçbir üretim playlist mutasyonu bu nottan kaynaklanmaz.
- **Bu kayıt yalnızca devirdir:** Main playlist, 34 görevin statüleri, canlı taramalar ve Drive dosyaları bu PR ile değişmedi.

## 21 Kasım 2026 — #6 mevcut Drive arşivi ve kasa güvenlik kabulü

- Mevcut Google Drive `MADSC55-TV-V2 — Independent Encrypted Recovery Archive` klasörü yetkili bağlantıyla **yeniden kontrol edildi**. Klasörün doğrudan içinde 5 dosya mevcut: 2 adet `.enc` (7.832.688 ve 5.234.628 bayt) ve 3 ZIP. Yeni klasör veya yeni şifreli yedek oluşturulmadı.
- Bu beş dosya önceki aşamaların kurtarma artefaktlarıdır. Bunların `v2/turk_authorized_vault.py` özel Türk/yetkili kanal kasası ile aynı formatta olduğu veya bu kasanın gerçekten harici ortamda geri yüklendiği **doğrulanmadı**. Eski stage4/4955+107 restore kabulü #6'nın özel kasa kabulü değildir.
- Mevcut kasanın dosya okumalarında sonradan sembolik bağa dönüştürülme, aşırı büyük dosya ve geri yükleme hedefinin yarış halinde üzerine yazılması risklerine karşı kaynak dosya tanıtıcısı, bayt sınırı ve atomik no-clobber restore düzeltmeleri hazırlandı. Üç yeni çevrimdışı regresyon testi ana Production Security Gate'e bağlandı; PR/CI kontrolü yapılmadan tamamlandı kabul edilmez.
- **AÇIK:** #6 gerçek kabulü için aynı mevcut özel Drive klasöründe doğrulanmış kasa yedeği, bağımsız kaynak SHA-256, izinli anahtar erişimi, geri yüklenen özel kasa içerik/kimlik eşitliği ve gerçek ortam kanıtı gerekiyor. Gizli anahtar ve ham URL'ler ne GitHub'a ne genel rapora konulacak.
- Ana `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`, kategori/arşiv envanteri ve görev statüleri değiştirilmedi. Yeni kanal taraması yok.

## 21 Kasım 2026 — Aşama 2 / #489 arşiv kabul kanıtı

- Main commit: `3eb84f890cbe8524d16c1a16f219b0b494cc50f0`; Production Security Gate run `44837457969`: SUCCESS.
- Aynı run'ın `Verify suspended publishers, no cron and immutable IBO` job logunda açık kabul satırı: `PASS: #489 canonical 18912; 18074 archive; 838 protected; move/restore`. İlgili arşiv regresyonlarında 12 test OK; arşiv geri yükleme ve bütünlük testleri de OK.
- Ayrı, daha eski run `44828290696` 29/29 offline test ile PASS verdi; ancak o test fixture'ı `YEDEKLER=1792, ANA=15574, TURK=424, YABANCI=284, OTHER=838` sayımlarını sabitliyordu. Bu eski fixture, son #489 kabul satırındaki 18.074 arşiv envanteriyle aynı snapshot değildir; iki sayım birbirine karıştırılmayacak.
- Kabul edilen davranış: tek ana playlist üzerinde kategori taşıma/geri alma mantığı, 2.500 sınırı, SHA/URL manifest kilidi, mükerrer işlem engeli, işlem günlüğü ve 838 diğer kategori koruması testlerle doğrulandı.
- Gerçek kullanıcı playlistinde bu turda taşıma/kalıcı yazma yapılmadı. Bu kasıtlıdır: mevcut ana dosyanın tam baytları ve güncel SHA'sı bağımsız olarak okunup doğrulanmadan üretim üzerinde mutasyon yapılmadı. Dolayısıyla kanıt test/CI kabulüdür; gerçek canlı dosyada taşıma gerçekleştiği iddiası değildir.
- Yeni playlist ve genel tarama yok; kanal sayıları/playlist dosyası değiştirilmedi. Sonraki aşama #497 eski 1.792 sonuçtan 1.107 doğrulanmış + 685 belirsiz ayrımını mevcut raporlarla taramasız kabul etmektir.

## 21 Kasım 2026 — 8 aşamalı plan / Aşama 1 canlı CI denetimi

- Denetlenen main: `0ecfb9b1cee91ca182bdd8318d958656e75a1538` (#548 merged: şifreli arşiv symlink-swap ve sınırsız okuma koruması). Production Security Gate `44836430233`: SUCCESS.
- Önceki main `36c31ac05baab4fa2321e57b00493c6438a19a79`: Playlist Safety Invariants `44836309550` SUCCESS; Production Security Gate `44836309658` SUCCESS. `44835254385` ve `44835269839` da SUCCESS.
- Tarihsel başarısız `44828876603`: `git cat-file blob 688f0b194b9106d6fdc593e5d7dc4a64c7e01b2c` bulunamadı. Daha yeni main playlist kapısı başarılı olduğundan eski run körlemesine yeniden çalıştırılmadı.
- Açık PR'lar #547, #543, #535, #514, #507 ve diğer tarihsel PR'lar. #548 merged. Açık PR olması main CI hatası değildir; PR kabulü ayrı kalır.
- Aşama 1: incelenen güncel main CI güvenlik kapıları SUCCESS; kanıtlanmış güncel main CI hatası yok. PR bazlı kabul ve bağımsız gerçek ortam doğrulaması tamamlanmış sayılmaz. Sonraki öncelik #489 arşiv kabulüdür.
- Bu denetim kanıtı playlisti, 18.912 envanteri, kategorileri, 34 görev statüsünü değiştirmez; yeni tarama ve yeni playlist yoktur.

## 20 Kasım 2026 — #488 / #6 Türk yetkili yayın kasası devri

- Birleştirilen PR'lar: #502 (Fernet şifreli kasa), #508 (URL ve restore bütünlüğü), #509 (mevcut secure_archive ile çevrimdışı yedek/geri yükleme kabul testi), #510 (özel dosya izinleri ve symlink reddi).
- Son merge: `0554801daea2143d228f1423ffd15b827d43fc94`.
- Güvenlik kapısı başarılı: [#508](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44736242955), [#509](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44736753654), [#510](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44737384557).
- Kabul edilenler yalnızca Türk ve yetkili/açık HTTP(S) kaynaklarıdır; URL/token genel raporlara yazılmaz. Kaynak, karar geçmişi, ilk/son görülme ve URL parmak izi şifreli dosyada tutulur.
- **Açık kalan gerçek ortam işi:** kalıcı özel depolama hedefi, gizli anahtarların yönetimi, yetki sınırları, harici şifreli yedeğin gerçek ortamda oluşturulması ve geri yüklenmesi henüz doğrulanmadı. Bu doğrulama yapılmadan #6 tamamlandı olarak kapatılmamalı.
- Ana playlist ve kategoriler değiştirilmedi. Canlı kanal araması/oynatma testi yok. Şifre veya DRM aşma yok.

## 20 Kasım 2026 — YEDEKLER ve arşiv işlem geçmişi

[#492](https://github.com/Madsc55/MADSC55-TV-V2/pull/492), [#493](https://github.com/Madsc55/MADSC55-TV-V2/pull/493) ve [#494](https://github.com/Madsc55/MADSC55-TV-V2/pull/494) öncesi ve sonrası yayın adresleri karşılaştırıldı. İşlem defterine ilk 74 taşıma eklendi. İkinci taşımadaki 85 kayıttan 11'inin özgün kaynak sırası düzeltildi. Son 125 taşıma doğruydu. 18.074 özgün yayının her biri tek bir hedefle eşleşiyor. YEDEKLER'de 1.792, TÜRK ARŞİVİ'nde 424, YABANCI ARŞİV'de 284 ve ANA ARŞİV'de 15.574 kanal var. Bu düzeltme yalnız işlem defterini ve onu doğrulayan kodu güncelledi.

[#490](https://github.com/Madsc55/MADSC55-TV-V2/pull/490) ile indirilen şifreli arşivin dört geri yükleme testi ana dalın güvenlik denetimine eklendi.

## 19 Kasım 2026 — Yerel örnekte konuşma, ekrandaki yazı ve zamanlı altyazı

[#479](https://github.com/Madsc55/MADSC55-TV-V2/pull/479) yerel FFprobe incelemesini ana dala aldı. Örnek incelemesi artık FFmpeg ile ses ve görüntüyü çözüyor, yerel Whisper modelini ve Türkçe Tesseract OCR aracını çalıştırıyor. İngilizce ve Türkçe insan sesi içeren iki test klibinde üçer kare ve birer zamanlı Türkçe altyazı okundu. [Test kayıtları](v2/reports/turkish-sample-verification-20261119.json)

Depo kökünde `python -m v2.turkish_sample_review --sample klip.mkv --local-asr-model MODEL_DIZINI` komutu JSON sonucu verir. Kullanılan model çok dilli faster-whisper tiny, ortam faster-whisper 1.2.1 ve PyAV 15.1.0 idi. Yakalama komutundaki `--include-subtitles` gömülü altyazıları seçer. `--capture-receipt` ile özgün yakalama çıktısı ve `--archive-preview` ile arşivdeki kaynak sırası denetlenir. Ayrı bir insan inceleme kararı, aynı örnek ve yayın adresiyle eşleşirse hedef arşiv önizlemesine girebilir. Ana playlistte işlem için açık onay gerekir.

## 19 Kasım 2026 — Son 49 arşiv taşımasının geri alma kaydı

[#395](https://github.com/Madsc55/MADSC55-TV-V2/pull/395) ile taşınmış 49 kanalın kaynak sıraları, önceki ve sonraki Git kayıtlarındaki birebir durum farkından çıkarıldı. Geri alma geçmişine bu işlem eklendi. İlk geri alma 49, ikincisi [#392](https://github.com/Madsc55/MADSC55-TV-V2/pull/392) ile taşınan 375 kaydı geri getirir. Aktif 2.076, Türk arşivindeki 424 ve ana arşivdeki 15.574 kanalın atamaları aynıdır.

## 19 Kasım 2026 — Güncel logo eksikleri, salt-okunur aday raporu (CI bekliyor)

- Güncel ana playlist blob `1b9ff7e01a0d045c400b1317d50cfca64101b0d4`: 2.914 kayıt, 489 logosuz kayıt (tamamı YEDEKLER). Aynı görüntülenen kanal adı için mevcut listede tek logo URL'si bulunan 21 logosuz satır (19 benzersiz ad) `v2/reports/logo-current-exact-name-review-20261119.json` içinde kayıt bazında belgelendi. Bu sadece REVIEW_REQUIRED_NOT_VERIFIED inceleme kuyruğudur; resmî logo görseli doğrulanmadı, hiçbir logo atanmadı. Tarihsel #356 ve #391 riskli PR'ları birleştirilmeden kapatıldı. Ana playlist, arşivler, yayın URL'leri ve güvenlik manifesti değiştirilmedi.

## 19 Kasım 2026 — Logo audit benzersiz tvg-id kontrolü (CI bekliyor)

- Tarihsel #391/#356 logo adaylarının salt-okunur denetimine, hem güncel hem tarihsel playlistte aynı `tvg-id` birden fazla yayın URL'sinde görünürse adayın reddedilmesi kuralı eklendi. İki regresyon testi eklendi. Otomatik logo ataması yok; ana playlist, arşivler ve manifest değiştirilmedi. Son commit için Production Security Gate SUCCESS olmadan birleştirme yapılmayacak.

## 19 Kasım 2026 — Tarihsel logo eşleşmesi ek güvenlik denetimi (CI bekliyor)

- #391 ve #356 tarihsel logo adaylarının otomatik uygulanmasını önlemek için salt-okunur denetim, aynı yayın URL'si ve tvg-id yanında değişmemiş görünen kanal adını ve kategori/arşiv grubunu da zorunlu tutacak şekilde sıkılaştırıldı. İki yeni regresyon testi eklendi. Bu değişiklik hiçbir logo atamaz; tarihsel adaylar hâlâ REVIEW_REQUIRED_NOT_VERIFIED. Ana playlist, arşivler ve SHA-256 yetkilendirme manifesti değiştirilmedi. Production Security Gate SUCCESS ve PR birleştirmesi bekleniyor.

## 19 Kasım 2026 — Güvenlik, yayıncı kimliği ve güncel EPG

- [#462](https://github.com/Madsc55/MADSC55-TV-V2/pull/462) ile keşif ve İBO dışa aktarımı belirsiz ters eğik çizgili adresleri reddediyor. [PR kontrolü](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44532509875) ve [7d4764e ana dal kontrolü](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44537130270) başarılı. #212 ve #214'ün keşif örnekleri ile #213'ün dışa aktarım örnekleri birleşmiş kodda da geçti. Üç eski PR birleştirilmeden kapatıldı.
- [#461](https://github.com/Madsc55/MADSC55-TV-V2/pull/461) tarihsel logoları karşılaştıran aracı ve testlerini getirdi. [PR kontrolü](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44532393707) ve [7e063f9 ana dal kontrolü](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44537512417) başarılı. Başlangıçtaki 2.914 İBO kaydının 489'unda logo alanı boştu. Aktif YEDEKLER 2.076, ANA ARŞİV 15.574, TURK ARŞİVİ 424 ve YABANCI ARŞİVİ 0.
- Arica TV'nin resmî yayın sayfasındaki gömülü oynatıcı, tarihsel yayın adresinin tam SHA-256 değerini doğruluyor. #15'te incelenen altı adresin birinde tam adres, Bir TV'de ise fragment çıkarıldıktan sonraki HTTP kaynağı yayıncıya bağlandı. Diğer dört adres için yayıncı kanıtı açık. [#15 kanıtları](v2/reports/task15-historical-url-hash-recovery-20261118.json)
- 19 Kasım saat 13.52 UTC'de tanımlı beş XMLTV kaynağının dördünde yedi farklı İBO kimliği için başlıklı, o anda geçerli program bulundu. ATV ve CNBC-e için program başlığı ve iki saat sınırı yayıncıyla örtüşüyor. DMAX'ın 16.35–18.35 Türkiye saatiyle yayımladığı başlık, kılavuzlarda iki ardışık bölüme ayrılıyor. Diğer dört kimliğin yayıncı teyidi ve tarihsel 303 boşluğun satır bazında eşleşmesi açık. [Kaynak özetleri ve program kayıtları](v2/reports/task19-current-xmltv-20261119.json)
- #17, #18 ve #20'deki 15 kayıt için şifreli aktarım önceden tamamlandı. Yetkili çalışmanın günlükleri 28.844 satırda ön kontrol 15, uygulama 15 ve tekrarda 0 değişiklik gösteriyor. Özgün yedek karşılaştırması ve şifreli dosyanın yeniden okunması başarılı. Bu kayıtları yeniden aktarmayın. [Çalışma](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44429064188) · [Şifreli sonuç ve yedek](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44429064188/artifacts/14485014372)
- Görev defterinde #15, #17–21 ve #28–34 açık. #21/#34 sağlayıcı kabulünü, #28–33 gerçek paketin bağımsız üretim geri yüklemesini ve cihaz kanıtlarını bekliyor. Gerçek medya, ASR/OCR ve İBO Player kanıtları son kanal testi aşamasını bekliyor. [Görev defteri](v2/tasks/state.json)

## 19 Kasım 2026 — #15 adres eşleştirmesi ve #442 şifreli aktarımı

- **#15 tarihsel adresler.** Özgün 4.955 adres özetini, arşivdeki 4.949 eşleşme ve sonradan bulunan altı adresle karşılaştırdık. İki küme örtüşmüyor ve birleşimleri özgün envanterle birebir aynı. Xinjiang TV 3 ve American Ninja Warrior için 28 ve 29 Ekim katalogları ile aynı tarihli ülke listeleri iki adresin tam SHA-256 değerlerini doğruluyor. [Eşleşme raporu](v2/reports/task15-historical-url-hash-recovery-20261118.json) · [Arşivdeki 4.949 eşleşme](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/42216075104/artifacts/13524765368)
- **#425 tarihsel karşılaştırması.** 6 Kasım’daki iki arşivin tam adres özetlerini yeniden karşılaştırdık. Eşleşme 4.948’den 4.949’a çıktı. Ses ve görüntü kanıtı olan adres sayısı 3.062’den 3.080’e çıktı. 24 adres yalnızca ikinci, altı adres yalnızca ilk kayıtta bu kanıta sahipti. Bu karşılaştırmada eşleşmeyen altı adresin tümü daha sonra #421’de doğrulandı. [Karşılaştırma raporu](v2/reports/task15-historical-crosswalk-delta-20261118.json) · [PR #425](https://github.com/Madsc55/MADSC55-TV-V2/pull/425)
- **#15 yayıncı kanıtı.** Bir TV’nin kendi sayfasına gömdüğü oynatıcı, tarihsel adresteki HTTP kaynağını doğruluyor. Özgün adres özeti, URL’nin sonundaki fragmenti de içeriyor. Diğer beş kayıtta kanal veya dağıtıcı ilişkisi belgelenmiş olsa da tarihsel yayın adresinin yayıncıya aidiyeti açık. Görev bu nedenle `in_progress` durumunda. [PR #421 ve kontrolleri](https://github.com/Madsc55/MADSC55-TV-V2/pull/421)
- **#442 aktarımı.** 18 Kasım raporundaki 15 kayıt ve 17 deneme, 28.844 satırlık şifreli checkpoint’e işlendi. Arşiv tekrar okunduğunda satır sayısı 28.844 kaldı. Aynı rapor ikinci kez uygulandığında 0 kayıt değişti. Kayıtlar bir TRT Kurdî görüntü ve ses örneği, sekiz HTTP 404 ve altı HTTP 503 sonucu içeriyor. 19 çevrimdışı test geçti. [Çalıştırma kaydı](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44429064188)
- **Yedek.** GitHub’dan indirilen yedek, özgün şifreli dosyayla bayt bayt aynı. Özgün dosya ve yedeğin SHA-256 değeri `5b06abb1257666a19826c85f4559cc24704e8e4cb15274cca96eeb9e80fb77a3`, güncellenen dosyanınki `7327c323864bbb991428bea609f3bf439968637a2d30a6215df50f2d242ecd32`. [Güncellenen dosya ve yedek](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44429064188/artifacts/14485014372)
- **#442 güvenlik kontrolü.** PR kontrolü başarılıydı. Birleştirmeden sonraki ana dal çalışmasının iki denemesi de FFmpeg paketleri indirilirken 15 dakikalık süre sınırına ulaştı. #442 ve #445’i içeren `e1048429` ana dal sürümü güvenlik kontrolünü geçti. [PR kontrolü](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44427454497) · [Süre sınırına ulaşan çalışma](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44427651493) · [Başarılı ana dal kontrolü](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44432770581)
- **#421 birleştirmesi.** Eşleşme raporu ve görev defteri `717560ad` ile ana dala girdi. Birleştirmeden önce güvenlik kontrolü geçti. [PR #421](https://github.com/Madsc55/MADSC55-TV-V2/pull/421) · [PR güvenlik sonucu](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44488764104)
- **Taramanın kaldığı yerden devamı.** İş akışı, tamamlanmış tarama kayıtlarını oluşturulma zamanına göre inceler. #442 ile zenginleştirilen yedek, kaynak taramanın tarihi olan 14 Kasım’a göre sıralanır. Böylece daha sonra oluşmuş tarama kaydı önceliğini korur. Onaylanmış 15 gözlemden yalnızca seçilen dosyada karşılığı bulunan ve daha eski olan satırlar güncellenir. Dosyada olmayan bir adres eklenmez. Özgün şifreli dosya korunur. 25 çevrimdışı test geçti. [Devam iş akışı](.github/workflows/v2-real-iptv-scan.yml) · [Kurtarma testleri](v2/test_real_scan_workflow_resume.py)
- **Güvenlik kontrolünün süresi.** #442’de Ubuntu paketlerini indirirken iki kez dolan 15 dakikalık süre, FFmpeg gerektiren güvenlik işi için 30 dakikaya çıkarıldı. #447’nin güvenlik işi 20 dakika 53 saniyede başarıyla bitti. FFmpeg ve FFprobe kurulumundan sonra ses ve görüntü testleri de geçti. Düzeltme `d2e4efae` ile ana dala birleşti. [PR #447](https://github.com/Madsc55/MADSC55-TV-V2/pull/447) · [Başarılı güvenlik çalışması](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44490409133) · [Güvenlik iş akışı](.github/workflows/v2-main-production-safety-gate.yml)
- **Sıradaki iş.** #17, #18 ve #20’de kalan yayın kanıtları, bağımsız geri yükleme ve İBO Player kabulü açık. Sistem kurulumu tamamlanana kadar yeni kanal ve canlı yayın taraması ertelenmiş durumda. [Görev kaydı](v2/tasks/state.json)

## 18 Kasım 2026 — #17, #18 ve #20 için sınırlı canlı tekrar testi

- [PR #420](https://github.com/Madsc55/MADSC55-TV-V2/pull/420), `cf166ee25a080e11d75d68799806af7b4461b271` ile birleşti. [PR güvenlik çalışması](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44372344270) ve [ana dal güvenlik çalışması](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44372697378) başarılı. 18 Kasım çalışmasında 154 yerel testin geçtiği kaydedildi.
- [PR #418](https://github.com/Madsc55/MADSC55-TV-V2/pull/418) ana dala `a196801c0b1b8c1e1f317d1c7e45417c13284cfb` ile alındı. [PR güvenlik çalışması](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44367475775) ve [birleştirme sonrası ana dal çalışması](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44370392930) başarılı.
- [14 Kasım arşivindeki](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43608247496/artifacts/14135417421) 20.148 bekleyen adresin 3.781'i, iki mevcut listede SHA-256 ile birebir eşleşti. Arşivde bunların 1.339'u RETRY, 689'u CHECK_AV ve 1.753'ü REVIEW durumundaydı.
- TRT, Kanal 7 ve CBS yayın alanlarında ölçütlere uyan 15 adres denendi. İlk turda zaman aşımına uğrayan iki adres ikinci defa denendi. TRT Kurdî'nin bir adresinde aynı HLS parçasından ses ve görüntü çözüldü. Son denemede sekiz adres HTTP 404, altı adres HTTP 503 verdi. [17 denemenin saatleri, adres ve medya özetleri](v2/reports/task17-18-20-bounded-retry-20261118.json).
- Süresi dolmuş başarısız kayıtlar için yeniden deneme sınırı tarayıcının asıl girişinde uygulandı. Ertelenen kayıtlar, önceki zaman damgası ve deneme sayısıyla saklanıyor. Yarım kalan koşuların ara kaydı, henüz sırası gelmeyen geçerli geçmiş satırları da içeriyor.
- Devam ederken kayıtları rapordaki tam adres özetiyle eşleştir. Sekiz 404 adresi kaynak incelemesinde, altı 503 adresi sonraki yeniden denemede ele alınacak. Arşivin şifreli checkpoint'ine bu bağımsız gözlemler henüz işlenmedi. Diğer 3.766 eşleşmenin ve bu iki listede karşılığı olmayan 16.367 adresin durumu açık. [Görev defteri](v2/tasks/state.json).

## 18 Kasım 2026 — Arşivden kurtarma kuyruğuna devam

- 14 Kasım arşivinin ZIP hash’i ve şifreli checkpoint dosyası doğrulandı. Son deneme 300 tekrar içinde 28 yeni görüntü ve ses doğrulaması kaydetti. 20.148 kayıt açık kaldı. [Actions kanıtı](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43608247496/artifacts/14135417421)
- Tarayıcı, şifreli bir geçmiş kayıttaki başarısız denemeleri yeniden test için seçebiliyor ve deneme sayısını koruyor. Önceki görüntü ve ses kanıtı için 18 saatlik geçerlilik süresi uygulanıyor. Yerelde 53 regresyon testi geçti.
- #17, #18 ve #20 için yeni canlı görüntü ve ses sonuçları bekleniyor. Canlı tekrar denemesi için Actions ortamında şifreli checkpoint’e ve arşiv anahtarına erişim gerekiyor. [Açık görevler](v2/tasks/state.json)

## 18 Kasım 2026 — Türkçe kanal kanıt zinciri ve süre kararı
- [PR #405](https://github.com/Madsc55/MADSC55-TV-V2/pull/405) kaynak sorgu planı kayması koruması; [PR #406](https://github.com/Madsc55/MADSC55-TV-V2/pull/406) önceki Türkçe kanal sınıflandırıcısı ve 8 regresyon testinin geri getirilmesi; [PR #407](https://github.com/Madsc55/MADSC55-TV-V2/pull/407) ASR/OCR/WebVTT/FFmpeg kaynaklı kanıt kayıtlarını salt-okunur, fail-closed toplu inceleme modülüne alma. Üçü de güvenlik onayından sonra main'e birleştirildi. #407 güvenlik koşusu 44326853217 SUCCESS.
- Kullanıcı kararı: 20–30 saniyelik zorunlu ses/görüntü izleme eklenmeyecek. Mevcut scanner varsayılan timeout=12s ve ffmpeg/ffprobe subprocess timeout+5s sınırı korunacak; bu 17 saniye sürekli dinleme anlamına GELMEZ. ASR/OCR için yeterli medya kanıtı yoksa inceleme açık kalır, Türk/yabancı otomatik onayı ve playlist taşıma yapılmaz.
- Açık işler: gerçek yayınlardan ASR/OCR/WebVTT kanıtının güvenilir toplanması ve kayıtlarla ilişkilendirilmesi, 18.074 YEDEKLER kanalı için gerçek medya kanıtlı toplu inceleme, 13 açık sistem görevinin ayrı tamamlanması. Ana IBO playlisti, arşivler ve EPG korunacak; 2500'lük İBO Player arşiv döngüsü bu çalışmadan ayrı tutulacak.

## 18 Kasım 2026 — Kaynak doğrulama ve açık görev kanıtları

- [#398 ana dal güvenlik testi](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44305739868) ve [#399 ana dal güvenlik testi](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44308192475) başarılı. [#400](https://github.com/Madsc55/MADSC55-TV-V2/pull/400) genişletilmiş 403/429 korumasını, [#401](https://github.com/Madsc55/MADSC55-TV-V2/pull/401) 13 görev ön koşulunu ve paket dışa aktarımından önce sağlayıcı kanıtı denetimini ana dala aldı.
- #21 ve #34 için [sınırlı canlı API tanılaması](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44311170298/artifacts/14430965819) GitHub'da 6 geçerli sorgu ve 103 ham aday satırı, GitLab'da 6 geçerli boş yanıt gösterdi. Codeberg ilk sorguda üç kez HTTP 429 verdi ve kalan beş sorgu atlandı.
- Türkiye ve Azerbaycan M3U örneklerinden sırasıyla 178 ve 14 kayıt okundu. [TRT Haber resmî yayınından](https://www.trthaber.com/canli-yayin-izle/trt-haber/) alınan tek HLS segmentinden FFmpeg ile görüntü ve ses çözüldü. Örnek SHA-256 değeri `ba8fae2a20fb5eb87bf1c7f4e3ae6c1a83962329015c29efbce9cf0e4ba27220`. Denenen YouTube canlı sayfasının meta verisi doğrulanamadı.
- #15 için dünya raporundaki 4.949 eşleşmenin dışında kalan altı tarihsel hash incelendi. Arica TV, HTV Sports, Tooncast ve Bir TV arşivde veya sabitlenmiş eski kaynakta birebir eşleşti. Xinjiang TV 3 ve American Ninja Warrior eşleşmeleri ile tüm kayıtlar için bağımsız yayıncı doğrulaması açık. [Tarihsel çapraz tablo](https://github.com/Madsc55/MADSC55-TV-V2/actions/artifacts/13524765368) · [18 Kasım hash denetimi](v2/reports/task15-historical-url-hash-recovery-20261118.json).
- #17, #18 ve #20 için [14 Kasım saklanan son deneme kanıtı](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43608247496/artifacts/14135417421) 8.696 AV sonucunun 8.668'ini önceki checkpoint'ten taşıyor. 300 tekrar denemenin 28'inde o koşuda AV geri kazanıldı. Aynı arşivde 12.898 RETRY, 2.405 CHECK_AV ve 4.845 REVIEW kaydı var. Bu sayılar 14 Kasım denemesine ait.
- #19 güncel denetiminde beş XMLTV dosyası okundu. Ayrı aday üretiminde 2 birebir kanal kimliği ve 172 ad eşleşmesi bulundu. Ad eşleşmeleri ile tarihsel 303 boşluğun kapanışı onaylanmadı.
- #28–#33 için [1.000 ve 2.000'lik gerçek paket arşivi](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43412576224/artifacts/14033805492) ZIP SHA-256 ve parça bütünlüğüyle doğrulandı. Her iki paket dizisi sırası eşleşen 4.301 benzersiz adres içeriyor. [Önceki Drive geri yükleme makbuzu](https://github.com/Madsc55/MADSC55-TV-V2/actions/artifacts/13958867734) 7.819 kayıt içeriyor. Güncel paketin bağımsız üretim geri yüklemesi ve fiziksel cihazda oynatma kabulü açık.
- İBO ana listesi 2.914 kayıt ve 2.076 aktif YEDEKLER içeriyor. Arşiv sayımı ANA 15.574, TURK 424 ve YABANCI 0. `YEDEKLER_PLAYLISTESI.m3u8` 32.488 kayıt içeriyor. Görev defterinde 21 tamamlanmış ve 13 açık görev var. Dünya taraması bu çalışmada başlatılmadı.

## 17 Kasım 2026 — Türkî YEDEKLER dördüncü taşıma (test bekliyor)
- Kullanıcının açık talimatıyla ilk 1003 kanalın arkasındaki Türkî blokta yeni 18 Türkiye/Azerbaycan kaynak kaydı bir araya getirildi; TRT (VENEZUELA) ve üç TRT ARABI kaydı Türkçe yayın bloğu dışına taşındı. Yunan TRT zaten önceki turda blok dışındaydı.
- 18.912 toplam EXTINF ve 18.074 YEDEKLER kayıt sayısı korunmuştur; tam eski/yeni SHA256 değerleri `v2/ibo_authorized_change.json` dosyasındadır.
- Teknik test işaretli kayıtlar, YouTube ve Azerbaycan film kaynakları gerçek görüntü/ses ve canlı yayın olarak henüz doğrulanmamıştır. GitHub güvenlik testi başarılı olmadan tamamlandı/merge edildi sayılmayacak.

---

## 17 Kasım 2026 — YEDEKLER dördüncü tarama ve üçüncü tur kapanışı
- PR #383 birleştirildi (merge `89db7b84c0d8bd7b6dff64647d55f2ba6bf9f6ed`): 6 Türkmenistan kaydı Türkî bloğa taşındı, TRT (GREECE) blok dışına alındı. 18.912 toplam ve 18.074 YEDEKLER korundu; ilgili GitHub security gate başarıyla geçti. Bu, canlı ses/görüntü kanıtı değildir.
- Güncel ana playlist blob `dda1881e8884a9ded54cb44e0d7cd924967b1df1` üzerinden dördüncü tarama yapıldı. Türkiye ve Azerbaycan kaynaklı olabilecek ilave kayıtlar ile yabancı adaşlar `v2/reports/turkic-fourth-pass-review-20261117.md` dosyasında tek tek kaydedildi.
- Dördüncü taramadaki adayların yayın dili ve canlılık doğrulaması henüz yoktur; bu aşamada playlist değiştirilmedi. Sonraki işlem yalnız açıkça seçilen kayıtları tam bütünlük/SHA256 manifesti ve güvenlik testi ile yeniden sıralamak; başarısız testleri tamamlandı saymamak.

---

## 17 Kasım 2026 — Türkî YEDEKLER üçüncü tarama (açık)
- Güncel İBO blob `843a2216ab08873ce0d3281e64bcb4fdd20a05d4`: 18.912 toplam, 18.074 YEDEKLER, 1003 sonrası mevcut 1.395 blok.
- Blokta yabancı TRT (GREECE) sıra 1752 bulundu. Blok dışında altı Türkmenistan yayın kaydı saptandı; kullanıcı Türkmenistan ve Azerbaycan'ı da Türkî gruba dahil etmeyi açıkça istedi.
- Ayrıntı `v2/reports/turkic-third-pass-review-20261117.json`. Playlist içindeki serbest yorum satırları da korunmalı; bütünlük ve güvenlik kapısı geçmeden reorder yapılmadı. Teknik test ve VOD adayları kimlik incelemesinde.
- Bu kayıt tamamlanmış uygulama veya başarılı yayın testi değildir; sonraki adım güvenli reorder + yetkili SHA256 kayıt + Actions + merge.

---

## 15 Kasım 2026 — ÖNCELİKLİ: kullanıcı onaylı İBO düzenleme kapısı

Kullanıcının kurduğu esas iş akışı: kanal keşfi → ayrı adaylar → açık onayla YEDEKLER → cihazda gerçek görüntü/ses testi → çalışan kanalları kullanıcının talimatıyla ULUSAL-HEPSİ/HABER/SPOR/BELGESEL/SİNEMA vb. kategorilere kopyalama/taşıma → istenirse kanal ve kategori sırasını değiştirme. YEDEKLER'de kaynak kullanıcı aksini istemedikçe kalır. Ana listeye izinsiz otomatik yazma kesinlikle yasak. Kullanıcının açık talimatıyla yapılan kategori düzenlemeleri ise teknik olarak mümkün olmalıdır.

AÇIK TEKNİK ENGEL: `v2/main_actions_security_gate.py` yalnız YEDEKLER içi reorder kabul ediyor. PR üzerinden somut işlem onayı + değişiklik öncesi/sonrası kayıt denetimi + tam snapshot/rollback + regresyon testleri hazırlanmalı; güvenlik kapısı bu doğrulanmış onayları kabul etmeli, yetkisiz otomasyonları reddetmeli. Bu tamamlanmadan 'çözüldü' yazma. Eski MADSC-TV deposuna ve ana listeye bu notla hiçbir değişiklik yapılmaz.

---

## 15 Kasım 2026 — Kanonik bitirme akışı (kapanış kanıtı zorunlu)

**Kanonik durum:** `v2/tasks/state.json`: 21 completed / 13 in_progress. Açıklar: #15, #17, #18, #19, #20, #21, #28, #29, #30, #31, #32, #33, #34. Bu kayıt hiçbir görevi tamamlandı yapmaz.

1. **Aşama A — önce:** #15 tarihî kimlik ve 6 eksik hash / bağımsız yayıncı kanıtı; #17 kurtarma kuyruğu; #18 güncel gerçek ses+görüntü; #19 kesin EPG-ID ve 303 boşluk; #20 kurtarma kanıt zinciri; #21 TR/AZ/dünya/YouTube canlı kaynak devam testleri. Son canlı koşu #43608247496: 103/103 uygun M3U, 28.845 aday, 8.573 AV (8.540 eski + 33 yeni), 20.272 kanıtsız, 300 gerçek tekrar deneme. Altı görev açık.
2. **Aşama B:** #28 gerçek kanıtlı 1000 İBO, #29 gerçek kanıtlı 2000 İBO, #30 EXTINF/URL, ZIP, manifest, SHA-256. Sentetik paket nihai teslim değildir.
3. **Aşama C:** #31 gerçek cihaz görüntü/ses; #32 bağımsız haricî şifreli restore; #33 üretim kabulü. Önceki #13 Drive restore #32 kabulü yerine geçmez.
4. **Aşama D — en son:** #34 Türkiye/Azerbaycan/dünya, GitHub/Gist/GitLab/Codeberg/YouTube/resmî yayıncı M3U/M3U8 kapsamlı tarama.

**Her görev kapanışı:** kanonik state ve son commit/PR/Actions/artifact incele → eksikliği gider → offline ve gerekli gerçek canlı testleri yap → kanıt/başarı ölçütünü doğrula → yalnız o zaman `state.json` completed, tarih ve kanıt URL'leriyle güncelle → `DEVAM_NOTU.md` içine sonuç/engel/run/commit kaydet → sıradakine geç. Kanıtsız kapanış yok.

**Koruma:** Ana İBO, YEDEKLER, YENİLER, FAVORİLER, EPG ve eski MADSC-TV ayrı tutulur. Eşzamanlı PR körlemesine merge edilmez. Manuel canlı tarama ve üretim yayımlaması kendiliğinden başlatılmaz.

---

## 14 Kasım 2026 — Aşama A gerçek koşu #43608247496: başarı, ancak 6 nihai kabul görevi açık

**Gerçek kanıt:** https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43608247496 — Actions SUCCESS, artifact ID 14119727053, 103/103 uygun M3U kaynağı, 28.845 aday, 8.573 AV (8.540 önceki şifreli checkpoint + 33 bu koşu gerçek FFmpeg AV), 20.272 doğrulanmamış; gerçek yeniden deneme 300, geri kazanılan AV 33, yeniden kullanılabilen eski kontrol 28.545. 15.462 uygun başarısız tekrar adayı var; bunların tamamı yeniden denenmedi. Kurtarma kuyrukları 12.883 RETRY / 2.546 CHECK_AV / 4.843 REVIEW. Korunan ana İBO değiştirilmedi; cihaz oynatma kabulü false.

**EPG #19:** Beş XMLTV kaynağı yapısal olarak geçerli, fakat orijinal playlist TVG-ID ile kesin eşleşme 0. Salt-okunur EPG adayı 876 playlist girdisinden 89 isme dayalı eşleşme, 54 ad-hint kanalı ve 1.838 program üretti. Bunlar kesin yayıncı/kanal kimliği değildir. `madsc-epg.xml` korunur. Geçmiş 303 EPG boşluğu bağımsız kesin kaynak doğrulamasıyla henüz kapanmadı.

**Keşif #21:** GitLab 10/12 sorgu (rate-limited, 2 atlandı), Codeberg 1/12 (rate-limited, 11 atlandı), YouTube 353 video adayı ve 353 SIGN_IN_REQUIRED, 0 canlı metadata, 0 doğrudan HLS çözümü/120 giriş. Bu ayrı adapter sonuçları, 103/103 uygun M3U kaynağının başarılı olmasına karşın dünya keşfi kabulünün tamamlandığı anlamına gelmez. GitHub/GitLab/Codeberg provider kısıtları göz ardı edilemez.

**Açık A görevleri güncellendi:** #15 bağımsız yayıncı kimliği + eski 4.955 tarihî hash'ten 6 eşleşmeyen; #17 geri yükleme kuyruğu; #18 tüm gerekli yayınların güncel görüntü+ses kimlik kanıtı; #19 kesin EPG-ID ve 303 boşluk; #20 kurtarma kanıt zinciri; #21 dünya kaynak/YouTube/resmî yayın doğrulaması. `v2/tasks/state.json` altı maddeyi de `in_progress` tuttu ve gerçek run kanıtını ekledi. Hiçbiri `completed` sayılmadı.

**Yeni denetim:** `v2/stage_a_evidence_review.py` altı görevin ayrı kanıt/kısıt raporunu her gerçek Actions taramasına eklemek için hazırlanmıştır. `READY_FOR_DEVICE_TEST` olan başarıyla taranmış kaynaklar = Aşama A tam üretim/cihaz/EPG/kaynak kabulü değildir. Rapor şifreli URL envanteri açmaz, korunan yayın listelerine yazmaz, kabul durumunu taklit etmez.

**Sıra:** Başka işlerin sürmesine engel olmadan A açık kanıtlar; sonra B #28–30, C #31–33, D #34 en son. Aynı anda çalışan diğer PR dallarını körlemesine birleştirme; otomatik cron/korunan üretim yayımlaması açma.

---
## 14 Kasım 2026 — Aşama A #19: XMLTV ad ipuçları kesin TVG kimliği değildir
- Gerçek koşu #43605095525 (artifakt 14118620647) EPG audit: beş XMLTV akışı geçerli. Her beş akışta korumalı playlist'teki mevcut tvg-id ile birebir kaynak kanal ID eşleşmesi **0**; ayrı aday builder 876 ana liste girdisinden 89'unu ad ipuçlarıyla eşleştirerek 54 sentetik hedef kanal ve 1.879 gerçek zaman pencereli program üretti. Bu eşleşme asıl XMLTV kaynağının doğruladığı `tvg-id` ya da yayıncı sahipliği değildir.
- Önceki scanner sentetik yeni XMLTV içindeki adla yeniden yazılmış hedef ID'yi tam tvg-id kanıtı sayabiliyordu. Bu, #19 kanıtını olduğundan güçlü gösterir. Artık builder `<channel madsc-match-method="name-hint">` ile hedefin kanıtsız ad eşlemesini etiketler, yalnız kaynak TVG-ID birebir ve tek kanaldan geldiyse `exact-id` yazar. Scanner name-hint kanalları EPG exact-match kesin kanıt kümesine eklemez; gerçek programların görüntülenmesine yönelik aday XMLTV korunur.
- Regresyon testleri adla eşleşen fakat kimliği farklı kanalın `exact-id` kanıtı olamadığını, korunan EPG'ye yazılmadığını doğrular. #19 kapanmadı: yayıncı ve XMLTV ID'lerini bağımsız kaynakla eşleştirme, 303 EPG boşluğu ölçümü ve gerçek kabul hâlâ gerekiyor.
- #43605095525: 28.845 gerçek aday, 300 yeni başarısız-kaynak probe'u, 30 güncel yeni AV başarısı, 8.540 toplam AV, önceki 8.510 başarı korunmuş; kalan 20.305'te gerçek AV yok. GitLab isteğe bağlı test fikstürü 429 ve GitHub geçersiz M3U, güvenlik kapısı gereği scan `failure`; kanıt arşivi mevcut. Yeni PR #252 bozuk keşif girdilerini düzeltti ancak önceki koşuya uygulanmadı.

---
## 14 Kasım 2026 — Aşama A: iki yanlış keşif girdisi için kaynak kalitesi ayrımı
- Son gerçek arşiv #43598617218'de hata veren iki isteğe bağlı M3U keşif girdisi bağımsız incelendi: GitHub YOUSEFX13/IPTV `Turkey-list (3).m3u` dosyası gerçek GitHub Contents yanıtında `#EXTM3U` yerine doğrudan `#EXTINF` ile başlıyor ve V2'nin zorunlu M3U biçimini karşılamıyor; diğer aday GitLab python-m3u8 projesinin `tests/playlists/simple-playlist.m3u8` test fikstürü, gerçek yayıncı kaynağı değil. Bunlar kullanışlı/hak sahibi kanal listesi olarak kabul edilmez.
- Yeni kalite kontrolü: yalnız sonradan bulunan test-fikstür M3U girdileri ağ taramasından önce `NonBroadcastTestFixture` olarak reddedilir; sadece gerçekten indirilen ve hatası tam `Not an M3U playlist` olan isteğe bağlı adaylar geçersiz belge diye raporlanır. `sources_attempted_including_invalid_discoveries`, `quarantined_invalid_discovery_sources` sayıları saklanır; gerçek konfigüre kaynak HTTP hataları, 25MB sınırı, eksik byte ve başka ValueError hataları kesinlikle yok sayılmaz. Geçersiz girdi yayın/AV başarısı veya bağımsız yayıncı kimliği sayılmaz.
- Bütün kaynakların anlamlı kabulü yalnız doğrulanan uygun M3U girişleri içindir; açıkça reddedilen test fikstürleri kaynak kapsamından çıkarılır. Bu düzeltme hâlihazırda çalışan #43605095525 taramasını retroaktif etkilemez, yalnız sonraki koşularda devreye girer. #15 ve #21 yayıncı/provenans tamamlandı sayılmaz.

---
## 14 Kasım 2026 — Aşama A #17/#20: 18 saatlik checkpoint içindeki başarısız yayınları kontrollü gerçek yeniden dene
- Önceki 43598617218 taraması 28.844 eski gözlemi tekrar kullandı, sadece 1 yeni AV denemesi yaptı. Başarısız URL'ler de 18 saat içinde yeniden denenmeden atlandığı için kurtarma kuyruğunun canlı kapanışı ilerlemiyordu.
- Yeni `select_checkpoint_retry_urls` yalnız mevcut aday kümesindeki, AV başarısı olmayan, recovery_attempts 0..2 ve HTTP RETRY/CHECK_AV uygun durumlarını seçer. 403/404, tüketilmiş 3 deneme ve şifreli önceki AV başarıları gerçek probe'a gönderilmez; her koşuda en fazla 300 başarısız aday yeniden `check_hls` ile denenir. Gerçek probe yapılmadan sayaç artırılmaz, başarılı ses+görüntü yeni kanıt olarak sayılır. Toplam eligible, retried ve recovered AV sayıları gizli URL içermeyen rapora eklenir.
- Bu kod/CI hazırlığı A #17/#20 için somut bir onarımdır, ancak gerçek 300 probe henüz çalıştırılmamıştır. Ana İBO/YEDEKLER/YENİLER/FAVORİLER değişmez; üretim paketleri yalnız gerçek tam keşif ve güncel AV kanıtıyla kabul edilir. #15/#17/#18/#19/#20/#21 nihai kabulü hâlâ açık.

---
## 14 Kasım 2026 — Aşama A #19: korunan EPG'ye dokunmadan gerçek XMLTV kanıtı üretme
- Tespit: Depodaki `madsc-epg.xml` 0 bayt; `v2/epg_sources.json` beş harici XMLTV kaynağı içeriyor. Önceki gerçek IPTV Actions taraması kaynakları `epg_integrity.py` ile denetlemiyor, `build_epg.py` çalıştırmıyor ve tarayıcıya `--epg` vermiyordu. #19 eksik kabulü bununla kendiliğinden kapanamaz.
- Yeni manuel tarama entegrasyonu: `epg_integrity.py` internetten beş EPG kaynağını salt-okunur denetleyecek; `build_epg.py --candidate-only` gerçek XMLTV'den ayrı `v2/reports/stage-a-epg-candidate.xml` oluşturmayı deneyecek. Gerekli kaynak/gerçek zamanlı program yoksa aday oluşmaz ve #19 açık kalır. Korumalı kök `madsc-epg.xml` değişmez. Yeni aday yalnızca Actions artifact'ına kanıt olarak yüklenir, otomatik yayımlanmaz.
- Scanner EPG kabulünde salt `<channel>` id'sini yeterli bulamaz: benzersiz XMLTV kanal bildirimi, tarih aralığı, geçerli UTC offset, pozitif program süresi ve dolu başlık gerekir. Geçerli kaynak ID'leri yine yalnız kesin tvg-id metadata ipucudur; yayıncı sahipliği veya AV kanıtı değildir. Yeni XMLTV eski/boş/geçersiz ise kabul artışı üretilemez.
- Bu değişiklik CI regresyonu ile doğrulandıktan sonra üretim kodu olacaktır; canlı dış kaynak erişimi ve geçmişteki 303 EPG boşluğunun kapanması ancak yeni gerçek koşu/artifact incelemesi ile teyit edilebilir. #15/#17/#18/#19/#20/#21 açık, henüz A bitmedi. Korunan ana İBO, YEDEKLER, YENİLER, FAVORİLER değişmedi.

---
## 14 Kasım 2026 — Aşama A #21: YouTube canlı metadata hata kategorileri
- Son gerçek koşu 43598617218 YouTube sonuçlarında 349 video kimliği buldu fakat LIVE_METADATA_VERIFIED 0 idi; raporda arama hatası 0 yazması, 349 video doğrulamasının başarılı olduğu anlamına gelmez. Tümü UNVERIFIED oldu.
- v2/youtube_discovery.py yeni sürümünde hata/engel sebebini yalnız güvenli kategori olarak raporlar: UPSTREAM_RATE_LIMITED, UPSTREAM_ACCESS_DENIED, SIGN_IN_REQUIRED, VIDEO_UNAVAILABLE, YTDLP_METADATA_FAILED, METADATA_TIMEOUT, LIVE_STATUS_MISSING, INVALID_METADATA. Ham stderr, URL belirteci ve özel bilgileri genel rapora dökmez.
- Yalnız yt-dlp gerçekten canlı metadata doğrularsa LIVE_METADATA_VERIFIED yazılır. 'İzleyiciye açık' başlık veya 'LIVE' sözcüğü AV kanıtı değildir. Yeni bu hata sınıflandırması offline CI'da test edildiğinde #21 canlı kabulü tamamlanmış sayılmaz; gerçek YouTube/official resolver/live FFmpeg kanıtı halen gerekir.

---
## 14 Kasım 2026 — Aşama A #17/#20: gerçek kurtarma denemesi ve kanıt sınırları
- Son gerçek koşu: https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43598617218 — 28.845 kanal adayı, 8.510 FFmpeg AV kanıtı (8.509 önceki checkpoint, yalnız 1 yeni); 20.335 doğrulanamayan kayıt; 12.871 RETRY, 2.624 CHECK_AV, 4.840 REVIEW kararları. Bu kuyruk kararları *gerçek yeniden denemenin yapıldığı* anlamına gelmez.
- Aşama A kurtarma düzeltmesi: önceki checkpoint'ten kullanılan başarısız URL için recovery_attempts artırılmaz; yalnız yeni check_hls çağrısı sayılır. Şifreli checkpoint içinde gerçek deneme sayısı taşınır, eski envanterden ilk geri alma da sayacı saklar; tekrar kullanılan observations kökeni resumed-checkpoint olur, current-scan olmaz. Bu değişiklik #17/#20 için doğru kanıt üretir, ancak gerçek canlı tekrar denemeleri bitmiş sayılmaz.
- EPG kontrolü: repodaki madsc-epg.xml sıfır bayt; son gerçek taramada --epg kullanılmadı, raporda EPG kabul kanıtı yok. #19 kapsamında 303 geçmiş EPG boşluğu açık; gerçek XMLTV yayıncı verisi olmadan sıfırlandı/bitirildi yazılamaz.
- #15 özgün yayıncı kimliği, #18 güncel video+audio, #21 dünya TR/AZ/YouTube canlı kaynak kabulü açık. Son keşifte direct HLS 0/120, doğrulanmış YouTube LIVE metadata 0. Gerçek kayıtları yanlış sınıflandıran otomatik kabul önlenmeli; altı A görevi tamamlandı diye işaretlenmemeli.
- Korunan ana İBO, YEDEKLER, YENİLER, FAVORİLER değişmeyecek. Zorunlu kaynak eksikliği tam keşif kabulünü durdurur; isteğe bağlı başarısız keşif açıkça raporlanır. Başka sohbetlerdeki B/C/D PR'lerine müdahale edilmez.

---
## 14 Kasım 2026 — Aşama A devam arşivi: son tamamlanan başarılı/kısmi koşuyu da geri al
- 43598617218 koşusu GitHub Actions tarafında success, tarama raporunda PARTIAL_DISCOVERY_EVIDENCE_ONLY idi. 28.845 kayıttan 28.844 eski gözlem + 1 yeni FFmpeg AV; 8.510 toplam AV kanıtı. Önceki workflow yalnız '--status failure' koşularını aradığından, sonraki taramada bu daha güncel başarıyla yüklenmiş checkpoint atlanabilirdi.
- Onarım: son tamamlanan main gerçek tarama koşularını, sonuç SUCCESS veya FAILURE ayrımı yapmadan listeler; aktif/queued koşuları atlar. Her run artifaktı kendi geçici dizinine indirilir, ilk uygun şifreli checkpoint/legacy envanter alınır. Kimlik/18 saat/şifre anahtarı kontrolleri tarayıcı tarafında korunur. Gerçek A son kabulü hâlâ açık; kod ve offline CI kanıtı canlı resume yerine geçmez.

---
## 14 Kasım 2026 — V2 devam kontrolü: 13 açık görev, gerçek tarama kanıtı, A→B→C→D

**Güncel 34 görev:** tasks/state.json içinde 21 completed, 13 in_progress. Açıklar: #15 #17 #18 #19 #20 #21 #28 #29 #30 #31 #32 #33 #34. Başarısız/eksik kanıt için done işareti verilmez. Diğer sohbetlerdeki paralel PR ve işler ile çakışma kontrolü yapılır.

**Son gerçek tarama:** https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43598617218 (Actions success ama rapor PARTIAL_DISCOVERY_EVIDENCE_ONLY; artifact 14114764986). 105 kaynak listesinden 103 başarılı. Zorunlu kaynak hatası 0; 2 isteğe bağlı kaynağın kimliği ve hataları: integrated-m3u-2b5507d6e11114287bcd / ValueError, integrated-m3u-888758216b11cb003dde / HTTPError. 28.845 aday: 28.844 checkpoint tekrar kullanıldı, 1 yeni AV kontrolü; 8.510 AV kanıtı (8.509 eski, yalnız 1 bu koşuda yeni). 20.335 doğrulanmamış/hatalı aday. Kurtarma: 12.871 RETRY, 2.624 CHECK_AV, 4.840 REVIEW. Şifreli envanter pending.enc olarak tutuldu; archive_restore_test_passed true; cihaz AV kabulü false; yeni 1.000/2.000 paket ihracı 0. Bu başarılı üretim veya tam kanal keşfi kabulü DEĞİLDİR.

**Kaldığı yerden devam kanıtı:** PR #226 per-URL encrypted checkpoint, PR #240 pre-checkpoint eski gerçek envanterden güvenli resume, PR #241 zorunlu ve isteğe bağlı kaynak ayrımı. Eski 28.845 gözlem geri yüklenebildi. Yalnız eski AV yeni FFmpeg kanıtı olarak gösterilmez; 18 saatlik geçerlilik ve URL kimlik kontrolü uygulanır. Çalışma hatalarında checkpoint korunur, runner'ın tamamen kaybolmasında otomatik yükleme garantisi yoktur.

**Yeni düzeltme:** Yeşil Actions koşusuna rağmen partial raporun geçerli görünmesini engelleyecek v2/validate_real_scan_acceptance.py CI kapısı eklenecek. Tam kaynak keşfi, gerçek ve tutarlı decode sayıları, tam şifreli envanter ve M3U test parçaları yoksa iş FAIL olmalı. Bu yalnızca tarama işinin doğrulanmasıdır; nihai A/B/C/D veya cihaz kabulü değildir.

**Bitirme sırası ve kalanlar:**
1. A (#15 #17 #18 #19 #20 #21): #15 bağımsız yayıncı/kaynak kimliği, tarihî 4.955 kayıttan 6 hash eksik; #17/#20 gerçek kurtarma kuyruğu; #18 taze ses+görüntü FFmpeg kanıtı; #19 gerçek XMLTV ile 303 EPG boşluğu; #21 canlı TR/AZ/dünya kaynak kapsamı. YouTube canlı metadata 0, direct HLS 0/120. Fail kaynaklar önce teşhis; eksik yayınlar gerçek gözlemle tekrar ölçülmeli.
2. B (#28 #29 #30): yalnız gerçek AV ve kaynak kanıtıyla 1.000/2.000 M3U, ZIP, manifest, SHA-256, EXTINF/URL birlikteliği, bağımsız cihaz paketi. Eski 4.301 M3U yapısal kanıtı bu koşunun yeni AV kabulü değildir.
3. C (#31 #32 #33): Android/oynatıcı gerçek ses+görüntü, bağımsız haricî şifreli arşiv geri yükleme, nihai üretim kabulü. Offline CI veya yalnız dosya varlığı final kanıtı değildir. C dal ve PR'leriyle çatışma yaratılmayacak.
4. D (#34) EN SON: GitHub/Gist/GitLab/Codeberg/YouTube/resmî yayıncı, dünya ve TR/AZ geniş kaynak keşfi. Canlı Codeberg 429, GitLab API hata ve YouTube/live direct HLS boşlukları çözülmeden done değil.

**Koruma:** Ana İBO, YEDEKLER, YENİLER, FAVORİLER, korumalı üretim tetikleyicileri değişmez. Mevcut kanıt korunur; hatalı kaynaklar sessizce tam keşif olarak kabul edilmez. Birbiriyle yarışan testler ve eski pull request'ler körlemesine birleştirilmez. Manuel kanal taraması kullanıcı talebi olmadan yeniden başlatılmaz.

---
## 13 Kasım 2026 — #28–#30 Unicode M3U satır bütünlüğü KABULÜ
- PR #193 squash merge `8ea0c66296788dda207d75279e44f3db725fd984`: `export_ibo_batches.py` içindeki metadata temizleyici, ASCII CR/LF yanı sıra Unicode NEL (U+0085), LINE SEPARATOR (U+2028), PARAGRAPH SEPARATOR (U+2029) karakterlerini de tek satırlı güvenli boşlukla değiştirir. Yeni regresyon her üçünde tam 3 satır/tek EXTINF üretimini doğrular.
- PR Actions `43482907222` SUCCESS; main Actions `43483112580` SUCCESS: Stage 6 offline kabul, korunan İBO invariants ve üretim tetikleyici güvenlik kontrolleri geçti.
- Önceki URL/metadata filtrelemesi başka bir eşzamanlı PR ile ana dala alındığından çakışan PR #192 kapatıldı; güncel uygulama üzerine yalnızca Unicode ek koruması taşındı.
- Bu kanıt çevrimdışı kod/CI kabulüdür; #28–#33 için gerçek cihaz kabulü, yeni yayın FFmpeg AV ve bağımsız harici geri yükleme açık kalır. Kanıt olmadan görev kapatılmadı. Ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi; kapsamlı tarama başlatılmadı.

## 13 Kasım 2026 — #28–#30 gerçek İBO paketlerinin silinmeden korunması: CI KABULÜ
- PR #183 squash merge `c108fafe1915e9c9b3c1863184a1a1cbdc23d216`: `v2/export_ibo_batches.py` önceki `IBO_AV_VERIFIED_*_PART*.m3u8` paketlerini silen işlemi kaldırdı. Yeni paketler tüm hedef dosya adları için ön kontrol yaparak mevcut dosyayı, sembolik bağlantıyı veya yinelemeli hedefleri reddediyor; klasör sembolik bağlantıları reddediliyor.
- Koruma regresyonları `v2/test_export_ibo_batches.py` içine eklendi; ana Production Security Gate Stage 6 adımına test çağrısı bağlandı.
- PR Actions run `43481457491` SUCCESS; merge sonrası main Actions run `43481721700` SUCCESS. Kanıt: https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43481721700
- Bu, **sistem güvenliği/çevrimdışı test kabulü**dür; gerçek cihazda yayın, bağımsız harici arşiv restore veya nihai 1000/2000 İBO paket teslimi kabulü değildir. #28–#33 statüleri değiştirilmedi; ana İBO, YEDEKLER, YENİLER, FAVORİLER ve kapsamlı tarama korunuyor.

## 13 Kasım 2026 — #31–#33 Stage 5 güvenlik düzeltmesi main kabulü
- PR #181 başarıyla squash merge edildi: `a04ca3e8bb7e4148efdab1d6cddb00a11427328f`. Kaynak PR: https://github.com/Madsc55/MADSC55-TV-V2/pull/181
- Güncel main tabanlı PR commit'i `643c19d9819ab34247b823451557bfaf4a132005` için Production Security Gate Actions https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43481305204: SUCCESS. Korunan İBO invariants, görev defteri, Stage 2/3, Stage 5, Stage 6 ve #34 çevrimdışı kabul adımları PASS.
- Stage 5 kanıt URL'lerinde özel/yerel IP, bozuk port, saklı kullanıcı bilgileri, kontrol karakterleri ve .local/.internal gibi yerel ana makine alanları reddedilir; bozuk JSON şeması fail-closed, mevcut kabul çıktısı exclusive create ile korunur. Negatif regresyon testleri main'de doğrulandı.
- Bunlar sadece çevrimdışı güvenlik/altyapı kabulüdür. Gerçek FFmpeg görüntü/ses, harici şifreli geri yükleme, gerçek 1000/2000 İBO paketleri ve cihaz kabulü doğrulanmadı. #31–#33 nihai kapatılmadı, task ledger değiştirilmedi; ana İBO/YEDEKLER/YENİLER/FAVORİLER korunuyor ve kapsamlı tarama başlatılmadı.

## 13 Kasım 2026 — #19 sahte EPG kabul işareti engellendi (PR #161)
- PR #161 squash merge: `a715a612facf325322e2b911366b8d5f45a173a5`. Stage 2 entegrasyonu, XMLTV doğrulama kaynağı olmadan gelen `epg_programme_available=True` ve sahte `epg_match_type` değerlerini sıfırlıyor.
- PR baş commit `5615599e06196d77e6daa1937074e292b27cf17d` için Production Security Gate Actions `43480580074` SUCCESS; gerçek logda `test_untrusted_xmltv_programme_claims_are_not_promoted` PASS, Stage 2/3 grup testleri PASS.
- Daha önce ana dala alınan PR #156, XMLTV programının geçerli başlangıç/bitiş zamanı ve tekil kanal kimliği olmadan mevcut sayılmasını zaten engelliyor. PR #161, bu kanıtın haricî girdiden sahte biçimde eklenmesini kapatıyor; bağımsız kabul şartı korunuyor.
- #19 in_progress: gerçek EPG boşlukları ve #18 bağımlılığı açık. Bu yalnızca offline kabul kanıtıdır; yeni canlı kanal/EPG taraması, gerçek AV veya nihai yayın kabulü değildir. Ana İBO, YEDEKLER, YENİLER, FAVORİLER değiştirilmedi.

## 13 Kasım 2026 — Gerçek İBO 4.301 AV paketinin bağımsız ZIP/M3U denetimi
- Gerçek Actions run `43412576224` SUCCESS; artifact `14033805492`, ZIP SHA-256 `139c8a0868f35d4b64cd55a17bcbd56325d8e3c87b5d07295028bb4d56e832a6` kontrol edildi.
- ZIP içindeki 1000'lik parçalar 1000+1000+1000+1000+301, 2000'lik parçalar 2000+2000+301; her ikisi tam 4301 farklı URL, birebir aynı sıra, sıfır URL tekrarı, sıfır eşleşmemiş EXTINF. Rapor: 13735 yeni aday, 4301 AV, 9434 doğrulanmamış; mock=false, arşiv roundtrip=true (rapor beyanı), cihaz playback=false.
- Bağımsız paket bütünlüğü raporu: `v2/reports/IBO_REAL_BATCH_INTEGRITY_2026-11-13.md`. Bu iş yeni tarama yapmadı, şifreli envanteri çözmedi, fiziksel cihaz veya bağımsız bulut geri yükleme kanıtı üretmedi. #28–#33 statüleri kanıt sınırları nedeniyle değiştirilmedi. Ana İBO/YEDEKLER/YENİLER/FAVORİLER değişmedi.

## 13 Kasım 2026 — #34 federated API yanıtı güvenliği (kanıtlı entegrasyon)
- PR #151 squash merge `171a3c50`: GitLab/Codeberg M3U kaynak aramasına genel terimler eklendi; önceki TR/AZ terimleri ve bounded/project limits korundu. Main Actions `43479368483` SUCCESS.
- PR #154 squash merge `4e50de45`: HTTP 200 API hata nesnelerinin başarılı boş depo araması olarak kaydedilmesi engellendi. 5 negatif çevrimdışı regresyon testi eklendi; PR Actions `43479623350` ve main Actions `43479774992` SUCCESS.
- PR #160 squash merge `1c76c9a8`: HTTP 200 hatalı GitLab/Codeberg depo-ağacı yanıtlarının başarılı boş sonuç sayılması engellendi. 4 negatif çevrimdışı regresyon testi eklendi; PR Actions `43479941927` ve main Actions `43480100836` SUCCESS.
- Bu entegrasyonlar **yalnızca çevrimdışı altyapı/safety kabulü**dür. Canlı Codeberg 429 engeli; gerçek worldwide FFmpeg görüntü/ses kabulü; gerçek 1000/2000 İBO paketleri; bağımsız harici şifreli restore halen açıktır. #34 görev kaydı kapatılmadı. Yeni kapsamlı kanal taraması başlatılmadı; ana İBO/YEDEKLER/YENİLER/FAVORİLER değiştirilmedi.

## 13 Kasım 2026 — #34 keşif kanıtı üzerine yazma koruması
- Güncel main üzerinde PR #157 squash merge `b0ed1797e31e9953125473adca9be56b06dd4484`; eski PR #152 main ile çakıştığı için merge edilmeden kapatıldı.
- `v2/discovery_34.py` ve `v2/discovery_34_integrate.py` raporları artık yalnız `open("x")` ile yazar; önceden mevcut aday veya entegre raporu asla üzerine yazmaz.
- İki CLI için regresyon testleri mevcut raporun byte içeriğini koruduğunu ve işlem kodunun başarısız döndüğünü doğrular.
- PR head `5161a4263faada3376fbd9e9fae64d243f748a97` için Actions run `43479914354`: SUCCESS. Production Security Gate, Stage 2/3, Stage 5/6, #34 offline entegrasyon ve korunan İBO invariantları PASS.
- Bu sadece kod ve çevrimdışı kabul kanıtıdır. Canlı Codeberg, yeni gerçek AV, 1000/2000 gerçek İBO paketleri ve bağımsız geri yükleme doğrulaması açık. Yeni toplu kanal taraması ve korunan liste değişikliği yapılmadı.

## 13 Kasım 2026 — PR #106 güncel ana dal kabul testi başarılı
- PR #106 (`integrate-stage6-28-33-current-main-20261113`) için Actions run `43457997079` completed / success.
- Tüm adımlar SUCCESS: grouped safety regression tests; production trigger/write policy; original IBO category/backup invariants; historical task ledger; Stage 2 identity recovery metadata; Stage 6 offline package/archive regressions; Stage 2/3 offline identity, EPG and recovery; Discovery #34 offline adapter/integration acceptance.
- Bu, PR #106'nın merge test ağacında çevrimdışı ve güvenlik kabulüdür. Gerçek FFmpeg AV, gerçek harici bağımsız restore ve üretim kanal paketi kanıtı yerine geçmez.
- PR #87 kapatıldı; PR #106 squash merge commit `478aba262b0b37c39019a85bcc3abfc812b04208` ile birleştirildi. PR #106 merge test ağacı Actions run `43457997079`: SUCCESS.
- Ana İBO, YEDEKLER, YENİLER, FAVORİLER değiştirilmedi; kanal taraması başlatılmadı.

## 13 Kasım 2026 — Aşama 2 (#15, #17–#21) çevrimdışı kabul kapısı ana dala alındı
- PR #72 squash merge `e333adca5c0497de6c021e021d74b3369571276d`; ana Production Security Gate Actions `43455393756` SUCCESS.
- Başarılı adımlar: Stage 2 identity/recovery/metadata integration acceptance; Stage 2/3 offline identity, EPG and recovery acceptance; Stage 6 offline package/archive; #34 offline adapter/integration; production security and protected IBO invariants.
- Bu kanıt mevcut gözlemler üzerinde çevrimdışı entegrasyon içindir. Canlı motorun tüm üretim girdilerinde devreye alındığı, gerçek yayın AV, logo/EPG varlığı veya 1.000/2.000 gerçek İBO paketleri kanıtlanmış değildir. #15/#17–#21 ve #28–#33 görevleri bu sebeple otomatik kapatılmadı.
- Yeni kapsamlı kanal taraması yapılmadı; ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi.

## 13 Kasım 2026 — PR #53 kontrol karakteri regresyonu ve CI kabulü
- PR #53 düzeltmesi: `v2/test_discovery_34.py` gerçek newline/CR/NUL/DEL karakterlerini Python string kaçışlarıyla test eder; önceki hatalı fixture nedeniyle başarısız testin kendisi düzeltildi. Üretim URL reddetme kontrolü PR #45 ile ana dala alınmıştı.
- GitHub Actions run `43451905845`: SUCCESS. Ana güvenlik kapısı, görev defteri bütünlüğü, Stage 6 offline paket/arşiv ve #34 offline keşif testlerinin tüm adımları PASS.
- Bu koşu canlı GitHub/GitLab/Codeberg API erişimini, yeni adayların FFmpeg ses/görüntü kanıtını veya bağımsız arşiv geri yüklemesini doğrulamaz. #34 ve #28–#33 gerçek kanıt kabulleri açık. Kapsamlı tarama yapılmadı; ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi.

## 13 Kasım 2026 — Güncel görev defteri ve PR #48 kabul kanıtı
- `v2/tasks/state.json` doğrulandı (GitHub Contents API): 34 kayıt; 21 completed, 11 pending, 2 in_progress. Bu sayım yalnızca defter statüsüdür; idari kapanışlar gerçek yayın onarımı/AV kanıtı anlamına gelmez.
- #15 in_progress: 1.777/4.955 tarihî hash IPTV-org kataloğuyla eşleşti; 3.178 hash için güncel katalog eşleşmesi yok, eksik yayıncı atıfları ayrıca doğrulanmalı.
- #34 in_progress: çevrimdışı sistem doğrulaması başarılı; keşif sonucu, yeni adayların AV doğrulaması ve arşiv kanıtı bekleniyor.
- #17, #18, #19, #20, #21 ve #28–#33 pending. #18/#19/#20 bazı kısmi ölçüm kanıtlarına sahip; bağımlı görevlerin nihai kabulü henüz tamamlanmadı.
- PR #48 merge commit `f82156e7c36612f0e05c373706ab436608779ca8`; PR head `3a8b4cc1fbe47e0b8f495585d5111f26c7bf72b3` için Actions `43449878648` SUCCESS: güvenlik, korunan İBO, Stage 6 offline paket/arşiv ve #34 offline keşif adımları PASS.
- Canlı #34 API sözleşmesi ve yeni aday AV/arşiv kabulü bu koşuda yapılmadı. Ana İBO, YEDEKLER, YENİLER, FAVORİLER değiştirilmedi; kapsamlı yeni tarama başlatılmadı.

## 13 Kasım 2026 — #34 PR #37 birleşimi ve doğrulanmış CI kanıtı
- PR #37 squash merge `b981b139cfaae6a1a83b9d31db268f12cd60e636`: HTTP 408/425 retry, API host tanılaması ve iki regresyon testi `main` dalında.
- PR baş commit `d2756c804a384a9f72e4aec2b7d19217cb381bf0` için GitHub Actions `43449222459` SUCCESS; güvenlik, İBO koruması, Stage 6 offline paket/arşiv ve #34 offline keşif PASS.
- Canlı API sözleşmesi ve gerçek FFmpeg görüntü/ses kabulü bu çalışmayla kanıtlanmadı; #34 ve gerçek kanıt isteyen #28–#33 açık. Kapsamlı tarama ve korunan listelerde değişiklik yok.
- `v2/tasks/state.json` istenen yolda 404; mevcut olmayan dosyada görev kapanışı yapılmadı.

## 13 Kasım 2026 — #34 güncel main üzerinde API tanılama düzeltmesi
- Güncel `main` tabanlı `fix-34-api-diagnostics-current-main-20261113` dalında HTTP 408/425 retry ve API host tanılaması (`584b476`) ile iki regresyon testi (`eaea679`) eklendi. Var olan yanıt şeması ve bağlantı kesintisi kontrolleri korundu.
- CI ve canlı Codeberg API kabulü bekleniyor; #34 açık. Ana İBO ve YEDEKLER/YENİLER/FAVORİLER değişmedi; kanal taraması yapılmadı.

## 13 Kasım 2026 — güncel main tabanlı #34 PR #30 güvenlik işi PASS
- Dal fix/v2-34-socket-retries-20261113, PR #30: commit f950fb09 ile geçici socket hataları için en fazla üç deneme; commit 7a294735 ile dört HTTP/socket regresyon testi.
- GitHub Actions run 43448792241: "Verify suspended publishers, no cron and immutable IBO" işi SUCCESS. Güvenlik regresyonları, İBO invariants, Stage 6 çevrimdışı paket/arşiv ve #34 offline adapter/entegrasyon adımları SUCCESS.
- Bu güvenlik işi canlı Codeberg API sözleşmesi veya gerçek FFmpeg AV kabulü değildir. #34 nihai kabulü AÇIK; kapsamlı tarama yapılmadı, korunan İBO/YEDEKLER/YENİLER/FAVORİLER değiştirilmedi.

## 13 Kasım 2026 — Stage 6 temiz PR CI kabulü
- PR #27, commit cd24cc65ded9be6c5b2e242d31c20ed8cb515553: GitHub Actions 43448236664 SUCCESS. `Stage 6 offline package and archive acceptance regressions` adımı PASS; güvenlik kilidi, ana İBO koruma ve #34 offline entegrasyon adımları da PASS.
- Bu sonuç çevrimdışı test kanıtıdır. Gerçek yayın görüntü/ses, bağımsız harici arşiv geri yükleme ve nihai cihaz/kanal kabulü henüz kanıtlanmadığından #28–#33 nihai görevleri kapatılmadı.
- Ana İBO, YEDEKLER, YENİLER, FAVORİLER değiştirilmedi; kapsamlı tarama başlatılmadı.

## 13 Kasım 2026 — #34 canlı API retry düzeltmesi ana dalda; nihai kabul açık
- PR #24 squash merge: 313a9abe6f44af1635523823ac69e17b74f0ea54. Canlı API geçici hatalarında en çok üç deneme, beş regresyon testi ve mevcut grouped acceptance iş akışına test çağrısı eklendi.
- PR baş commit'i c4f204d4 için Production Security Gate Actions 43447044630: SUCCESS; güvenlik, İBO invariants ve offline discovery başarılı. Bu koşu yeni retry testlerinin veya canlı Codeberg API kabulünün başarılı çalıştığına kanıt değildir.
- Merge sonrası yeni Actions kabulü henüz doğrulanmadı; #34 açık. Kapsamlı tarama yapılmadı; ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi.

## 13 Kasım 2026 — #34 son güvenlik regresyonu PASS
- Commit bb52eac0, GitHub Actions 43327990827: SUCCESS; discovery offline acceptance, source-host restrictions, production security and IBO invariants PASS.
- Codeberg canlı API kabulü hâlâ ayrıca doğrulanmalı; workflow_dispatch ile çalışan canlı sözleşme adımı henüz yürütülmedi. #34 nihai kabul açık; playlist değiştirilmedi.

## 12 Kasım 2026 — #34 toplu çevrimdışı kabul PASS
- Commit 574d5d69, GitHub Actions run 43322841131: SUCCESS. Production Security Gate, IBO invariants ve "Discovery 34 offline adapter and integration acceptance" adımı SUCCESS.
- Altı adaptörün offline birim/entegrasyon kabulü tamamlandı. Bu sonuç canlı Codeberg API erişimini veya gerçek FFmpeg AV kanıtını doğrulamaz.
- Codeberg canlı API HTTPError nedeniyle #34 tam canlı kabul açık. Ana İBO değiştirilmedi.

## 12 Kasım 2026 — #34 izinli kabul iş akışına bağlandı
- Commit ab0066e6 için Production Security Gate run 43321317264 SUCCESS.
- Yeni workflow eklemek güvenlik envanterini bozduğundan #34 çevrimdışı kabul adımları mevcut, izinli, salt-okunur v2-stage6-grouped-acceptance.yml iş akışına 1ab65026 commit'i ile eklendi. Workflow yalnızca workflow_dispatch ile çalışır; bu commit için henüz yeni #34 Actions kabul sonucu yoktur.
- Codeberg canlı API isteği önceki testte HTTPError verdi; yeni başarılı canlı kabul kanıtı yoktur. #34 açık kalır. Ana İBO korunur.

## 12 Kasım 2026 — #34 güvenlik düzeltmesi doğrulandı
- Production Security Gate run 43320335176: SUCCESS, commit 4019cb7c. Workflow envanteri ve korunan İBO dosyası kontrolü geçti.
- Codeberg canlı sözleşme testinde HTTPError vardı; v2/discovery_34_live_contract.py hata HTTP durum kodunu raporlayacak şekilde iyileştirildi (1beaf556). Bu değişikliğin canlı kabul testi henüz yapılmadı.
- #34 kapatılmadı: Codeberg canlı sözleşme kabulü ve onaylı workflow altında altı adaptörün uçtan uca kabulü açık.

## 12 Kasım 2026 — #34 güvenlik ve canlı API hata analizi
- Actions run 43319831631: offline-acceptance PASS; live-contract FAIL. GitHub API 20 aday, GitLab API 0 aday/başarılı yanıt, Codeberg HTTPError.
- Actions run 43319830482: güvenlik kilidi, yeni v2-discovery-34-offline.yml dosyasını beklenmeyen workflow saydı. Kilidi değiştirmeden bu yeni workflow dosyası efddbdd4 commit'inde kaldırıldı. Test kodları dalda korundu.
- #34 nihai kabul açık: Codeberg erişim sorunu ve izinli Actions kabul yolu çözülmeli. Başarısız testler tamamlandı sayılmadı. Ana İBO değişmedi.

## 12 Kasım 2026 — #34 güncel kabul
- Entegre çevrimdışı kabul başarılı: GitHub Actions run 43318458059 (success), commit 9b04bff570602ce31520e70dd03429f06cf95a0f.
- Gerçek GitHub/GitLab/Codeberg API uçlarının uçtan uca üretim doğrulaması henüz yapılmadı; #34 nihai kabulü açık. Kanal taraması ve İBO değişikliği yok.

## 12 Kasım 2026 — #34 keşif adaptörleri (geliştirme dalı)
- Dal: stage7-34-discovery-adapters-20261112. v2/discovery_34.py: GitHub/GitLab/Codeberg arama API adaptörleri; official/youtube/m3u aday kimliği normalizasyonu; salt-okunur, ağ erişimi yalnızca --network ile.
- v2/test_discovery_34.py: çevrimdışı birim testleri. .github/workflows/v2-discovery-34-offline.yml: compile, unit test, offline smoke acceptance.
- Gerçek kaynak taraması yapılmadı; yeni AV kanıtı üretilmedi; ana İBO/YEDEKLER/EPG değiştirilmedi.
- #34 henüz kabul edilmedi: yeni Actions koşusunun yeşil sonucu ve adaptörlerin gerçek servis yanıtları doğrulanmalı; official/youtube/m3u mevcut keşif modülleriyle üretim entegrasyonu tamamlanmalı.

## 2 Kasım 2026 — kaynak kimliği bütünlüğü ve 500'lük varsayılan paket (yeni çalışma)
- `v2/consolidate_inventory.py` eski `source_id` ile yeni `source_ids` aynı kayıtta bulunduğunda ikisini de saklar (59d594e). Regresyon testi eklendi (9e44e86).
- `v2/real_ibo_scan.py` geçmiş arşivden okunan her iki kaynak kimliği biçimini kayıpsız birleştirir ve varsayılan paket boyutu son kullanıcı kararıyla 500'dür (401d194). Offline regresyon testi eklendi (28c97fa).
- Eski workflow run 41189283457'nin compile/protect/discovery-tests/safety işleri başarılı görüldü; bu eski run yeni commitlerin test kanıtı değildir. Yeni commitlerin Actions başarı sonucu doğrulanmadı.
- Yeni internet taraması başlatılmadı; korunan playlist/YEDEKLER/EPG/favoriler değiştirilmedi. #60 gerçek URL kurtarma ve harici kalıcı şifreli yedek hâlâ açık.

## 2 Kasım 2026 — eksik taramada paket koruması
- `v2/real_ibo_scan.py` eksik kaynak taraması durumunda eski başarılı IBO paketlerini silmeyecek biçimde değiştirildi; eski `source_id` kaynak kimlikleri de taşınır (commit c6ce007d).
- Değişiklik GitHub'a kaydedildi; Actions sonucu ve uçtan uca doğrulama henüz teyit edilmedi. Yeni ağ taraması başlatılmadı, ana liste/YEDEKLER/EPG değiştirilmedi.
- Gerçek geçmiş #60 kayıtlarının adres bazında kurtarılması ve GitHub dışı kalıcı şifreli arşiv doğrulaması açık işlerdir.

## 2 Kasım 2026 — tarihsel kaynak kimliği uyumluluğu
- `v2/consolidate_inventory.py` eski `source_id` alanını `source_ids` listesine taşır; bozuk `observations` öğelerini reddeder (654767c1). Offline regresyon testleri eklendi (d359444b).
- Son commitler için Actions sonucu doğrulanmadı. #60 kayıplarının gerçek adreslerle kurtarılması ve GitHub dışı kalıcı yedekleme hâlâ açık. Ağ taraması ve YEDEKLER aktarımı yapılmadı.

## 2 Kasım 2026 — şifreli arşiv geri yükleme testleri
- `v2/test_secure_archive_roundtrip.py` oluşturuldu (commit 20067e68): çevrimdışı fikstür üzerinde şifreleme, geri yükleme, bozulma ve yanlış şifre reddini sınar. Gerçek yayın verisi veya gerçek tarama değildir.
- `.github/workflows/v2-offline-inventory.yml` bu testi CI'a dahil eder (commit 5d654015).
- Bu değişiklik **harici kalıcı özel depolama sağlamaz**; Actions başarı sonucu henüz teyit edilmedi. Gerçek tarihsel kayıt kurtarma ve harici depolama hâlâ açık.

## 2 Kasım 2026 — son altyapı değişiklikleri ve açık doğrulamalar
- Gerçek tarama BAŞLATILMADI; ana playlist, EPG, YEDEKLER ve yabancı arşiv değiştirilmedi. Yeni adayların YEDEKLER'e aktarımı yalnızca kullanıcı onayıyla, 500'lük gruplarla yapılır.
- `v2/real_ibo_scan.py`: geçmiş envanterdeki kaynak kimlikleri ve gözlemler sonraki taramada korunacak biçimde güncellendi; 3964 yabancı arşiv kaydı benzersiz URL sayısına eşit olmak zorunda değil; eksik tarama raporunda yazılmayan paket sayısı sıfırlanır (commit 136565c7).
- `v2/consolidate_inventory.py`: dosya yolunun farklı yazımlarıyla şifreli girişin üzerine yazma, yinelenen giriş ve rapor/giriş çakışması engellendi (commit 134355e5).
- Offline CI artık tarayıcının Python sözdizimini de denetliyor; ağ taraması çalıştırmıyor (commit 556f7717).
- `v2/test_consolidate_inventory.py`: gözlem geçmişi roundtrip, bozuk arşiv reddi, giriş/çıkış yol çakışması ve tekrar giriş regresyonları eklendi (commit 5bd76de ve 6753f451).
- **Doğrulanmamış:** Bu son commitlerin Actions yeşil sonucu; geçmiş #60 kayıplarının gerçek URL bazında kurtarılması; harici özel depolamaya yedek aktarımı ve geri yükleme; gerçek uçtan uca üretim koşusu. Bunlar tamamlandı diye raporlanamaz.

# MADSC55 TV V2 — TEK DEVAM NOTU

## 2 Kasım 2026 — toplu altyapı tamamlama, taramasız
- Kullanıcı açıkça yeni tarama istemiyor; eski kayıtların saklanması, entegrasyon ve offline doğrulama öncelikli. 500'lük YEDEKLER aktarımı yalnızca yeni açık kullanıcı talimatıyla yapılır.
- `v2/consolidate_inventory.py` oluşturuldu (commit 1bbb788f): gerçek JSONL girişlerini URL'ye göre birleştirir; kaynak kimliklerini ve her gözlemi saklar; şifreli arşivi diske yazar ve geri yükleme kontrolü yapar. Yeni yayın adresi uydurmaz, internete çıkmaz.
- `v2/test_consolidate_inventory.py` (commit 9628e09e) sentetik **yalnızca offline test fikstürü** kullanır; gerçek kanal çıktısı olarak sunulmaz.
- `.github/workflows/v2-offline-inventory.yml` (commit b330fbdc) sadece offline bütünlük testlerini çalıştırır; kanal taraması yapmaz. İlk Actions sonucu henüz teyit edilmedi.
- Henüz gerçek geçmiş JSONL dosyaları bu birleştiriciye verilmedi, kalıcı harici depolama sağlanmadı ve #60 URL kurtarma yapılmadı. Bunlar açık işlerdir.
- 38 aktif YEDEKLER ve 3964 yabancı arşiv değişmedi. EPG ve ana playlist düzenlenmedi.


## 2 Kasım 2026 — kullanıcının yeni öncelik kararı
- **Şimdi kanal araması/taraması başlatılmayacak.** Önce altyapı, entegrasyon, kaynak kaybı koruması, envanter ve offline test eksikleri kapatılacak.
- Kanal araması tamamlandıktan sonra adaylar önce kalıcı envanterde saklanacak. **Kullanıcı açıkça söylemeden** YEDEKLER'e hiçbir aday aktarılmayacak.
- Kullanıcının yeni İBO test grubu **500 kanal** (önceki 2000'lik kararının yerine geçer). 500 sayısını doldurmak için sahte/çalışmayan URL üretilmeyecek.
- Ana V2 playlist, 38 mevcut YEDEKLER kanalı, 3964 kayıtlı yabancı arşivi, EPG ve favoriler korunacak; TRT 1 ile DHA ilk iki sırada.
- `.github/workflows/v2-public-source-audit.yml` günlük otomatik taraması durduruldu; workflow elle çalıştırılabilir, ancak kullanıcı onayı olmadan tetiklenmeyecek. Commit a36e7ca7.
- Diğer keşif workflow'larının zamanlayıcıları ayrı ayrı denetlenmeli; bu değişiklik **bütün taramaların durduğu anlamına gelmez**.
- Kodun varlığı, Actions başarısı ve kalıcı arşiv/üretim teslimi birbirinden ayrı doğrulanacak.


## 2 Kasım 2026 — güncel durum (önceki tarihli notları geçersiz kılan kararlar)
- Çalışılan tek depo: Madsc55/MADSC55-TV-V2. Ana dosya: MADSC55_TV_IBO_CALISANLAR_TEST.m3u8.
- Kullanıcı YEDEKLER 1-38 kayıtlarını korumayı, 39-4002 arasındaki 3964 kaydı ayrı yabancı arşive taşımayı onayladı. Arşiv: v2/arsiv/yabanci_yedekler_2026-11-02_3964.m3u8.
- V2 ana listede 838 diğer kategori kaydı + 38 YEDEKLER = 876 kayıt bulunur. TRT 1 ve DHA YEDEKLER ilk iki sırada, EUROSPORT 1 HD TR üçüncü, 24 dördüncü, ADA TV beşinci sıradadır.
- Arşivdeki 3964 yayın adresi korunur; bunlar otomatik olarak Türkçe sayılmaz ve yeniden İBO test adayı yapılmaz.
- v2/real_ibo_scan.py, yabancı arşivi zorunlu olarak okuyup URL'leri yeni adaylardan ayıklayacak şekilde güncellendi; commit 4c7fddeb. Bu kodun yeni Actions koşusu henüz doğrulanmadı.
- Eski raporlarda 12148 ana listede olmayan URL ve 4098 AV doğrulama adayı bildirilmişti; güncel 500 kanal paketi hazırlanmış veya YEDEKLER'e eklenmiş değildir. Eski Actions artifact verileri yeniden elde edilmeli; yeni ağ testi ve Türkçe/Azerice kontrolü yapılmalıdır.
- DEVAM_NOTU.md'nin aşağıdaki 27 Ekim kayıtları tarihsel bilgidir; eski YEDEKLER=2 ve 1047 kanal sayımları artık güncel değildir.
- Koruma testleri 38 YEDEKLER + 3964 arşiv kuralına uyarlanmıştır. Gelecekte kullanıcı onayıyla 500 kanal eklenecekse testlerin sabit 38 sayımı da kontrollü güncellenmelidir.
- GitHub Actions gerçek koşu sonucu ve IBO Player yenilemesi ayrı doğrulanır; commit başarısı oynatım kanıtı değildir.


**Son güncelleme:** 27 Ekim 2026 — çok kaynaklı M3U arama ve kanal URL çakışma denetimi
**Kural:** Projede devam ve devir için TEK kanonik dosya budur: `DEVAM_NOTU.md`. Yeni devir/durum notları açma; her çalışma sonunda bu dosyayı güncelle. Eski mimari K1–K5 ve 92 workflow geri getirilmeyecek.

## Değişmezler
- Kullanıcının İBO'da kullandığı **asıl playlist**: https://raw.githubusercontent.com/Madsc55/Madsc55-Tv/main/MADSC55_TV_IBO_CALISANLAR_TEST.m3u8
- İBO EPG: https://madsc55.github.io/madsc-tv/madsc-epg.xml
- V2 geliştirme playlisti: https://raw.githubusercontent.com/Madsc55/MADSC55-TV-V2/main/MADSC55_TV_IBO_CALISANLAR_TEST.m3u8
- Bu iki playlist **ayrı GitHub depolarındadır**. V2'yi güncellemek İBO'nun mevcut adresini otomatik güncellemez. Asıl İBO dosyasına geçmeden önce güvenli karşılaştırma, koruma ve son doğrulama yapılmalı.
- Orijinal favoriler, kategoriler, yayın URL'leri ve EPG korunacak. YEDEKLER'deki **TRT 1 1440P QHD** ve **DHA CANLI 720P HD** kesinlikle silinmeyecek.
- İBO uyumluluğu teyit edilmemiş YouTube sayfa URL'lerini doğrudan M3U yayını gibi ekleme. Telif, yayın hakkı, DRM, erişim anahtarı ve coğrafi kısıtlamaları atlatma.

## Tamamlanan ve doğrulanan
1. V2 ana playlisti kullanıcı talebiyle **1047 kayıt** oldu; YEDEKLER yeniden yalnızca **2 orijinal kanaldan** oluşuyor. Son değişiklik commit 60a98365deae3ba1b7c0fc8894a640a8ea3662fe.
2. TRT Arabi ve TRT World yabancı dil nedeniyle V2 listesinden çıkarıldı. Aras TV, Haber61 TV, TV Den ve YOL TV, YEDEKLER'den alınıp hem **📍 YEREL (74)** hem **📺 HEPSİ (378)** kategorilerine eklendi. Orijinal TRT 1 ve DHA CANLI YEDEKLER (2) içinde korundu. Yeni kanalların İBO Player'da uzun süreli oynatımı henüz kanıtlanmadı.
3. IPTV-org dünya, Türkiye, İsveç M3U listeleri ve Türkiye kanal dizini üzerinden keşif; bağlantı/ffprobe kontrolü. Kaynaklar `v2/config/sources.json` dosyasında.
4. `v2/youtube_discovery.py` eklendi: YouTube'da beş Türk TV arama sorgusu, sınırlı aday keşfi, en fazla 12 adayın canlı yayın metadatası kontrolü. Bulunanlar `v2/reports/youtube-live-candidates.json` dosyasına raporlanır; **playlist otomatik değişmez**.
5. `.github/workflows/v2-youtube-discovery.yml` eklendi: günlük ve elle tetiklenen keşif, rapor artifact'ı. **İlk çalışmanın başarı sonucu ayrıca kontrol edilecek.**

## Açık işler — öncelik sırasıyla
1. **YouTube iş akışının ilk çalışmasını kontrol et:** syntax, arama erişimi, aday sayısı, canlı doğrulama sayısı, hatalar. Gerekiyorsa düzelt ve tekrar çalıştır. `yt-dlp` arama başarısı platform koşullarına bağlıdır.
2. **Resmî TV siteleri keşfi:** \`v2/official_sites_discovery.py\` ve haftalık \`v2-official-sites.yml\` eklendi; Türkiye kanallarının resmî web sitelerini kamuya açık katalogdan raporlar. İlk workflow **başarılı**: run 40555364316, **370 resmî web sitesi kaydı**. \`v2/official_site_gap.py\` eklendi: bu kayıtları V2 playlistindeki isim/ID ile karşılaştırır; workflow **başarılı**: run 40555669301, 370 site, 6 kesin isim/ID eşleşmesi, 364 manuel inceleme gerektiren kayıt. 364 eksik kanal demek değildir; takma ad önerileri için kod güncellendi. İlk alias test run 40556916080, satır 19'da yanlış literal \\n yüzünden SyntaxError verdi; düzeltme commit 22eb5be93ffd844a90f085b49c63277e0e81a92c, yeniden test run 40557210310. Sonuç doğrulanacak. Ardından izinli yayın oynatıcı türü/İBO uyumluluğu analizi ekle. DRM/token aşma yok.
3. **Kaynak çeşitliliği:** başka kamuya açık ve meşru IPTV dizinlerini güvenilirlik açısından incele; tekrarları, yanlış ülke eşleşmelerini ve sahte Türk kanalı isimlerini ele. Yeni kaynakları ancak doğrulayınca `sources.json` içine ekle.
4. **İBO uyumluluğu:** yeni altı kanalı gerçek İBO Player üzerinde kullanıcıyla doğrula; uzun süreli çalışma, EPG ve logoları test et. Sadece ffprobe başarılı olması yeterli değildir.
5. **Asıl İBO playlistiyle eşitleme:** eski `Madsc55/Madsc55-Tv` deposunun canlı dosyasını ve kategorilerini karşılaştır; hiçbir eski kaydı değiştirmeden yalnızca kullanıcı onaylı, doğrulanmış yeni kanalları ekle. Güncellemeden önce/sonra sayım ve içerik bütünlüğü testini yap.
6. **Otomasyon güvenliği:** `v2-promote-yedekler.yml` tek seferlik iş akışıdır; gelecekte yanlışlıkla tekrar çalışıp YEDEKLER sayısını çoğaltmaması için kontrol et. Her eklemede önceki 2 yedek de korunmalı.

## 27 Ekim 2026 son ilerleme\n- YouTube workflow başarılı: https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/40554927212 — 27 aday, 0 canlı doğrulama, 0 arama hatası.\n- Resmî TV sitesi keşif kodu ve haftalık workflow eklendi; ilk çalışma **başarılı**: https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/40555364316 — 370 site kaydı. Fark karşılaştırması başarılı: https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/40555669301 — 6 eşleşme, 364 inceleme kaydı. Eşleşme yönteminin kısıtları nedeniyle 364 eksik kanal sonucu çıkarılamaz.\n- IPTV-org API kanal/stream/logo/EPG/blocklist uçları belgelendi: https://github.com/iptv-org/api . Resmî site keşfi sadece kanal kataloğu URL'lerini listeler, doğrudan stream doğrulaması değildir.\n\n## Son kontrol ve erişim engeli\n- V2 playlisti GitHub'dan tekrar okundu: **1047 kanal, 2 YEDEKLER**; iki orijinal yedek mevcut.\n- **Asıl İBO deposu erişim engeli:** \`Madsc55/Madsc55-Tv\` içindeki \`MADSC55_TV_IBO_CALISANLAR_TEST.m3u8\` dosyasına GitHub bağlantısı 404 döndürüyor. Depo listesinde yalnızca \`madsc-tv\` ve \`MADSC55-TV-V2\` erişilebilir. \`Madsc55/madsc-tv/CALISANLAR.m3u\` dosyası ayrıca kontrol edildi: 1039 kanal ve orijinal 2 YEDEKLER; eski V2 playlist blob SHA'sıyla birebir aynı (b40aaf...). Ancak kullanıcının verdiği **İBO raw URL'si \`Madsc55/Madsc55-Tv\`** deposuna işaret ediyor ve bu depo GitHub bağlantısında 404; \`madsc-tv/CALISANLAR.m3u\` dosyasının İBO'nun gerçekten kullandığı dosya olduğu doğrulanmadı. **Asıl İBO listesi değiştirilmedi**. V2 listesiyle eşitleme hâlâ açık iştir.\n- \`v2/test_playlist_invariants.py\` ve \`.github/workflows/v2-playlist-safety.yml\` eklendi. 1045+ kayıt, 8+ YEDEKLER, orijinal TRT 1/DHA ve YEDEKLER kategori sayacı korunmasını test eder. Workflow **başarılı**: run 40557969966, 1047 kanal, 2 yedek, 14 kategori, 3 kaynak.\n- Resmî site alias test hatası düzeltildi; başarılı tekrar run: https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/40557210310\n\n## Yeni eklenen gerçek İBO kontrolü\n- \`v2/ibo_parity.py\` ve günlük \`.github/workflows/v2-ibo-parity.yml\` eklendi. Kullanıcının verdiği **tam raw İBO URL'sini** HTTP üzerinden okuyup V2 ile SHA-256, kanal sayısı, eksik eski URL'ler ve yeni aday isimlerini karşılaştırır; **hiçbir dosyayı değiştirmez**.\n- İlk iş akışı **başarılı çalıştı** (run 40558519460) ancak sonuç **IBO_URL_UNREACHABLE**; V2 1047 kayıt, asıl İBO içeriği okunamadı. İBO raw URL 404/erişilemez ise raporda açıkça \`IBO_URL_UNREACHABLE\` olarak belirtilecek; V2'nin üretimle eşit olduğu iddia edilmeyecek.\n- Açık işler: İBO bağlantısına yazma yetkisi/doğru repo, gerçek İBO Player oynatım testi, YouTube canlı metadata 0 sonucunu iyileştirme ve resmî site akışlarının doğrulanması.\n\n## Sonraki sohbet için çalışma şekli
- Önce bu **tek dosyayı** oku; güncel GitHub Actions ve playlist sayımını kontrol et.
- Sonra açık işlerden en yüksek öncelikliyi gerçekten uygula; başarısını somut commit/run/çıktıyla doğrula.
- Başarıyla tamamlananları yukarı taşı, açık işleri güncelle. **Başka DEVAM, RAPOR, DEVİR veya NOT dosyası açma.**
- Kullanıcıyı GitHub'da elle işlem yapmaya yönlendirme; mevcut yetkilerle doğrudan çalış. Test edilmemiş işi bitmiş gibi anlatma.

## Son kullanıcı kararı — öncelikli ve geçerli
- YEDEKLER'de **yalnızca TRT 1 1440P QHD ve DHA CANLI 720P HD** tutulacak. TRT Arabi ve TRT World istenmiyor; yeniden ekleme.
- Aras TV, Haber61 TV, TV Den, YOL TV **YEREL ve HEPSİ** içinde bulunacak; YEDEKLER'e geri taşınmayacak.
- V2 son sayım: **1047 kayıt, 14 kategori, YEDEKLER 2, YEREL 74, HEPSİ 378**. Koruma testi yeni kurala uyarlandı; GitHub Actions sonucu doğrulanacak.
- Asıl İBO raw URL'sine erişim hâlâ doğrulanmadı; bu değişiklik yalnızca V2 reposuna işlendi.

## Son çalışma — üretim bağlantısı güvenliği
- `v2/ibo_parity.py` erişilemeyen kanonik İBO URL'si durumunda `Madsc55/madsc-tv/CALISANLAR.m3u` dosyasını **yalnızca tanı amaçlı referans** olarak okur ve ayrı raporlar; bu dosyanın İBO'nun gerçek kaynağı olduğu **iddia edilmez**. Commit `8c6429aad2698f9497d0ebff2e0105af8dd21f64`.
- V2 kullanıcı kararı geçerli: **1047 kayıt, YEDEKLER 2, YEREL 74, HEPSİ 378**. Test run `40559428314` başarılı.
- Kanonik İBO raw URL erişim sorunu ve gerçek IBO Player oynatım doğrulaması açık; üretime otomatik aktarım yapılmadı.

## Yeni ilerleme — kullanıcıdan oynatım testi beklemeden
- Kanonik İBO karşılaştırma workflow'u `40560009239` **success**; fakat içerik sonucu **IBO_URL_UNREACHABLE**. Bu, otomasyonun düzgün çalıştığını gösterir, gerçek IBO içeriğini doğrulamaz.
- `v2/test_playlist_invariants.py` artık sadece YEDEKLER'i değil **14 kategorinin tamamının** parantez içindeki sayacını gerçek kayıt sayısıyla doğrular. Commit `b1fd24b79c20514404ddcccb1824acd586b67e95`; CI sonucu kontrol edilecek.
- Kullanıcı yeni kanalların İBO Player'daki oynatımına **daha sonra kendisi bakacak**. Bu konuda tekrar tekrar soru sorma; kanal keşfi ve otomatik testlerle ilerle. Canlı IBO playlistine erişim yokken değiştirme.

## Son ilerleme — yeni kaynak keşfi
- 14 kategori sayacı güvenlik testi **başarılı**, run `40560761225`: 1047 kanal kaydı, 2 yedek, 14 kategori, 3 keşif kaynağı.
- `v2/turkish_stream_catalog.py` ve `.github/workflows/v2-turkish-stream-catalog.yml` eklendi. IPTV-org **streams.json** içinden TR kanal kimlikli doğrudan yayın adaylarını toplar, V2'de zaten olan URL'leri ayıklar, eşleşen kanal kimliklerini işaretler ve **salt-okunur** JSON artifact üretir. Haftada iki kez otomatik çalışır; DRM veya erişim kısıtlaması aşmaz; kullanıcı onayı ve oynatım doğrulaması olmadan playlist değiştirmez.
- İlk workflow sonucu kontrol edilecek. İBO Player'daki oynatım kontrolünü kullanıcı daha sonra kendisi yapacak.

## Son keşif sonucu
- Türk yayın API keşfi ilk workflow **başarılı**: run `40561001771`, V2'de bulunmayan **115 URL adayı**, mevcut playlist 1047 kayıt. Bunlar 115 doğrulanmış yeni kanal değildir.
- Keşif filtresi TRT Arabi ve TRT World'ü kullanıcı isteğine göre hariç tutacak şekilde güncellendi. Mevcut kanal için alternatif yayın ile yeni kanal adayları ayrı sınıflandırılır; özel HTTP header gerektiren yayınlar otomatik aday yapılmaz. Commit `84243be09c64b88279219d08e2431c506ed0bb4b`; yeni test sonucu kontrol edilecek.
- İBO Player oynatım kontrolünü kullanıcı daha sonra yapacak; bu konuyla kullanıcıyı tekrar tekrar meşgul etme.

## HTTP başlığına ihtiyaç duyan adaylar
- İlk yeni keşif 115 URL adayı; sıkı filtreli ikinci çalışma `40561936686` başarılı, **101 normal URL adayı** buldu. Farkın tümü yalnızca HTTP header kaynaklı kabul edilmemeli; diğer filtreler de değişti.
- `v2/turkish_stream_catalog.py` güncellendi: `http_referrer` veya `user_agent` isteyen yayınları sessizce atmak yerine `header_required_review` adlı **ayrı salt-okunur rapor bölümünde** tutar. Bunlar otomatik playlist aktarımına girmez. Commit `20f6a29be4c14d696bc3c048f7bdee0060cc883a`.
- Hiçbir mevcut kanal, YEDEKLER, kategori, EPG veya İBO bağlantısı değiştirilmedi.

## Yeni aday doğrulama aşaması
- Run `40562287679` **success**: **101 normal URL adayı + 11 HTTP header gerektiren ayrı inceleme adayı**, V2 1047 kayıt. Bunlar ayrı URL adaylarıdır, kesin yeni/çalışan kanal sayısı değildir.
- `v2/turkish_stream_probe.py` ve `.github/workflows/v2-turkish-stream-probe.yml` eklendi. En fazla 120 normal adayı 8 eşzamanlı istekle 8 saniyelik timeout ve en fazla 4096 bayt örnekle salt-okunur HTTP/media işareti testine sokar; sonuçlar artifact olarak saklanır. Header isteyen 11 aday ayrı tutulur. HTTP başarısı gerçek uzun süreli oynatım kanıtı değildir.
- Hiçbir İBO/V2 playlistine otomatik aktarım yapılmaz; gerçek IBO Player testi kullanıcıya bırakılmıştır.

## Yayın adaylarının teknik doğrulaması
- HTTP probe run `40562872598` **success**: 101 normal adaydan 18 `HTTP_RESPONSIVE_MEDIA_HINT`, 1 `HTTP_RESPONSIVE_UNVERIFIED`, 82 `UNREACHABLE`; 11 header bağımlı aday ayrı tutuldu. HTTP medya işareti oynatım garantisi değildir.
- `v2/turkish_stream_decode.py` ve `.github/workflows/v2-turkish-stream-decode.yml` eklendi: HTTP medya işareti veren en fazla 24 adaya 13 saniye sınırında `ffprobe` kısa ses/video codec doğrulaması. Haftada iki kez, salt-okunur; sonuçlar artifact. İlk çalışma henüz doğrulanacak.
- İBO ve V2 playlistleri değişmedi; kullanıcı İBO oynatımını daha sonra kontrol edecek.

## Kısa çözümleme sonucu ve aday inceleme
- `40563554096` başarılı: bu çalışmada **19 HTTP medya işareti**, **11 kısa ffprobe doğrulaması**; 8 aday kısa çözümlemeden geçemedi. Bunlar kanal sayısı değil URL/akış denemeleridir; uzun süreli İBO oynatımı doğrulanmadı.
- `v2/turkish_stream_review.py` ve `.github/workflows/v2-turkish-stream-review.yml` eklendi: kısa çözümlenmiş adayları mevcut kanal alternatifi / yeni kanal adayı olarak etiketleyip **salt-okunur manuel inceleme kuyruğuna** yazar. Aynı kanal kimliğiyle birden fazla URL olabileceğinden otomatik aktarım yapılmaz. İlk test sonucu ayrıca kontrol edilecek.
- İBO Player kullanıcı kontrolü ertelendi; canlı playlist, kategoriler ve iki yedek değişmedi.

## Tek seferde otomatik keşif zinciri
- `.github/workflows/v2-turkish-stream-review.yml` artık **V2 Turkish Stream End-to-End Discovery** adını taşır: tek çalışmada **aday kataloğu → HTTP probe → kısa ffprobe çözümleme → inceleme kuyruğu → artifact**. Elle veya haftada iki kez zamanlanmış tetiklenir. Kod değişikliklerinde de tetiklenir.
- Önceki ayrı workflow'lar hâlâ mevcuttur; birleşik workflow aynı işlemleri tek çalışmada tamamlayabilir. Tüm keşif türlerinin (YouTube, resmî siteler vb.) birleştiği iddia edilmez. Hiçbir canlı playlisti otomatik değiştirmez.
- Commit `3a80383af8dcec01a7e751fa55898693391440cd`; yeni birleşik CI sonucu kontrol edilecek.

## Birleşik keşif — EPG ve logolar
- `.github/workflows/v2-turkish-stream-review.yml` tek çalışmada katalog → HTTP → ffprobe → aday inceleme → **mevcut playlist EPG XMLTV bütünlüğü** (`v2/epg_integrity.py`) → **logo/EPG URL erişimi** (`v2/assets_health.py`) → **logo formatı/kaynak incelemesi** (`v2/logo_attribution.py`) → artifact yapar. Commit `7a47b32ecd10f5e42b04fa0330bedae1b45882be`.
- Bu denetimler mevcut playlist EPG/logo sağlığını ölçer; yeni adaylar için doğru logo veya tvg-id eşleştirmesi **henüz otomatik yapılmıyor**. Playlist otomatik değiştirilmez.

## Bağımsız M3U kaynakları ve kanal çakışmaları
- `v2/config/sources.json`: üç iptv-org diliminden farklı olarak `Free-TV/IPTV` ve `omerdenizhan/IPTV-M3U` Türkiye listesi eklendi. Artık 5 M3U kaynağı; bağımsız kökenler karıştırılmamalı. Her kaynak salt-okunur ve erişim hataları raporlanır.
- Birleşik `.github/workflows/v2-turkish-stream-review.yml` artık `python v2/discover.py` ile tüm M3U kaynaklarını tarar ve `python v2/stream_url_collisions.py` ile mevcut V2 playlistinde **aynı URL'nin farklı kanal kimliklerine bağlanmasını** kontrol eder. Aynı kanalın farklı kategorilerde tekrar görünmesi ayrı sınıflandırılır. URL'ler raporda SHA-256 olarak saklanır.
- Sınırlama: aynı içeriği farklı URL'lerde sunan akışların video-fingerprint eşitliği henüz doğrulanmıyor. Yeni adayların EPG/logo eşleştirmesi henüz otomatik değil. İBO playlisti korunur.

## Kullanıcı önerisi — yeni kaynak incelemesi
- `discevisita/hayatiptv` içindeki `TRDECesitlikanallar.m3u` ve `ilyswch/IPTV-TR` içindeki `box.m3u` **salt-okunur kaynak** olarak `v2/config/sources.json` dosyasına eklendi. Bulunan URL'ler otomatik playlist'e alınmaz.
- `ramazansancar/UzunMuhalefet_Legal-IPTV` incelendi: doğrudan standart M3U dosyası yerine `lists/video/sources` ağacı bulunuyor; uygun güvenli kaynak formatı ayrıntılı incelenmeden otomatik çalıştırılmayacak.
- `MohamedAminGrami/IPTV-SCRAPPER` Python kod projesi; üçüncü taraf kodu incelemeden CI'da çalıştırılmayacak. Kaynak üretim mantığı ayrı güvenlik/izin değerlendirmesi gerektirir.

## 27 Ekim 2026 — Kalite doğrulama düzeltmeleri
- `v2/turkish_stream_decode.py` artık ffprobe gerçek video width/height, codec, bitrate alanlarını ve **test edilen URL'yi** raporlar.
- `v2/turkish_stream_review.py` yalnızca aynı kanal kimliği **ve aynı URL** için doğrulama eşler; kardeş URL'leri yanlışlıkla doğrulanmış saymaz, `measured_max_height` ekler.
- `v2/discover.py` mevcut kanal kimliğine ait farklı URL'leri artık atmaz, `existing_channel_alternative` ile işaretler. Yine salt-okunur, kaynak raporunda URL hash tutulur.
- Birleşik workflow keşif/kalite betiklerini derleme kontrolüne aldı. Gerçek çözünürlüğün **mevcut playlist yayınına karşı** ölçülmüş otomatik yükseltme kararı, görüntü fingerprint, yeni aday EPG/logo eşleştirme ve resmî site/YouTube adımlarının tek workflow'da birleştirilmesi hâlâ açık işlerdir. Test sonucu doğrulanmadan tamamlandı denmemeli.

## 27 Ekim 2026 — Birleşik arama son eklemeler
- Resmî TV sitesi keşfi ve YouTube canlı yayın keşfi tek V2 Turkish Stream End-to-End Discovery workflow'una dahil edildi. Önceki birleşik run 40572810092 SUCCESS.
- FFprobe sonuçları kalite raporuna URL+kanal kimliği eşleşmesiyle katılıyor; **mevcut playlist yayını gerçek çözünürlüğü henüz karşılaştırılmıyor**.
- `v2/candidate_assets.py`: aday tvg-id değerini mevcut playlist ile birebir eşleyerek EPG ID ve logo **önerisi** çıkarıyor; bağımsız doğrulama değil.
- `v2/frame_collisions.py`: kısa video örneklerinin tek kare hash eşleşmesiyle olası aynı görüntüleri işaretliyor; kesin yayın kimliği veya zamana yayılmış karşılaştırma değil.
- Her iki yeni rapor birleşik workflow artifact'ına eklendi. Yeni run 40574958656 sonucunu doğrula; başarısızsa düzelt. Canlı IBO, FAVORİLER, kategoriler ve iki yedek değişmedi.

## 27 Ekim 2026 — Mevcut yayınların gerçek çözünürlük karşılaştırması
- Birleşik run 40574958656 SUCCESS.
- `v2/current_stream_resolution.py` mevcut playlistten en fazla 24 farklı tvg-id için ffprobe ile gerçek video yüksekliği örnekler; sonuç `current-stream-resolution.json`.
- `v2/quality_upgrades.py` aday ffprobe ölçümlerini mevcut yayının ölçülmüş yüksekliğiyle tvg-id temelinde kıyaslayıp `MEASURED_CANDIDATE_HIGHER`, `MEASURED_NO_UPGRADE` veya `INSUFFICIENT_MEASUREMENTS` olarak raporlar.
- Bu yalnızca örneklenmiş kanallarda tek kısa ölçüm; tüm 1047 girdinin kapsamlı kalite/stabilite veya içerik kimliği onayı değildir. `frame_collisions.py` tek karelik olası tekrar tespiti de kesin doğrulama değildir. Canlı IBO ve yedekler değişmedi.
- Yeni workflow run 40575609850 doğrulanmalı.

## 27 Ekim 2026 — Aday öncelikli mevcut yayın ölçümü ve üç kare örneği
- Run 40575609850 SUCCESS (birleşik keşif ve ölçüm).
- `current_stream_resolution.py` artık mevcut playlistte alternatifi keşfedilen tvg-id değerlerini önceleyerek en fazla 120 farklı kanalı örnekler; tüm playlistin otomatik doğrulandığı anlamına gelmez.
- `frame_collisions.py` tek kare yerine üç örnek kareden ham video hash'i üretir; zaman kayması ve içerik eşitliği kesin tespit edilmez.
- Yeni run 40576629287 henüz doğrulanmalı. Otomatik yayın değiştirme kapalı, canlı IBO/favoriler/yedekler korunur.

## 27 Ekim 2026 — Kanallar arası görüntü çakışması raporu
- Run 40576629287 SUCCESS.
- `frame_collisions.py` 32 kısa decode adayını örnekleyebilir; eşleşen üç-kare hash'lerinde `channel_ids` ve `cross_channel_identity_risk` alanlarını verir. Yalnızca olası çakışma işareti, kesin kanal kimliği değildir.
- Yeni workflow run 40577598333 doğrulanmalı. Uzun süreli stabilite/çok zamanlı içerik doğrulaması ve 1047 kanalın tümünün ölçümü hâlâ kapsam dışı. Canlı IBO, favoriler, kategoriler ve iki orijinal yedek korunur.

## 27 Ekim 2026 — Sözdizimi hata düzeltmesi
- Run 40577598333 FAILURE: `Validate scripts` aşamasında `v2/frame_collisions.py` içinde literal `\\n` karakterleri SyntaxError üretti. `e20f462` commit'iyle gerçek satır sonlarına dönüştürüldü.
- Düzeltme run 40578459621 sonucu kontrol edilmeli; henüz başarılı ilan edilmedi.
- Mevcut yayın örnekleme önceliği alternatif tvg-id'ler üzerinden en fazla 120 ile sınırlandırılmıştır. Tam 1047 kanal ve uzun dönem yayın kararlılığı testi henüz bitmedi.

## 27 Ekim 2026 — Düzeltme doğrulandı, mevcut yayın örneklemesi genişletildi
- 40578459621 ve 40578503591 birleşik workflow çalıştırmaları SUCCESS; `frame_collisions.py` SyntaxError giderildi.
- `current_stream_resolution.py` önce alternatifi bulunan kanal kimliklerini seçiyor, 120'lik sınırda yer kalırsa diğer kanallarla dolduruyor; tüm 1047 kanalın doğrulandığı anlamına gelmez.
- Yeni test run 40579224508 bekleniyor. Canlı IBO ve yedekler değiştirilmedi.

## 27 Ekim 2026 — Toplu mevcut yayın ölçümü
- Run 40579224508 SUCCESS.
- `current_stream_resolution.py` artık `--batch` ve `--batch-size` destekliyor; birleşik workflow 10 x 120 ayrı kanal kimliği ölçümünü sırayla yürütüp JSON sonuçlarını birleştiriyor (en fazla 1200 distinct tvg-id; 1047 playlist girdisiyle aynı kavram değildir).
- Bütün kanalların ölçülebilir olması garanti değil; kısa ffprobe erişim testi uzun dönem kararlılık veya kanal içerik kimliği kanıtı değildir.
- Workflow timeout 65 dakika. Yeni Actions sonuçları doğrulanmalı. Canlı IBO, favoriler ve yedekler değişmedi.

## 27 Ekim 2026 — Tek çalıştırmada toplu doğrulama
- Ana `v2-turkish-stream-review.yml` workflow'una `stream_stability.py` (32 aday, 3 HTTP örneklemesi, 90 saniye aralık) ve son `test_playlist_invariants.py` güvenlik kapısı eklendi. 10 x 120 mevcut yayın çözünürlük grubu, ffprobe aday ölçümü, 3 kare olası çakışma, EPG/logo ve resmî/YouTube keşfi aynı workflow'da.
- Bu **gerçek 24 saatlik kararlılık veya kesin kanal kimliği doğrulaması değildir**; ayrı zamanlanmış gözlemler ve manuel kanıt gerekir. Workflow başarılı olsa bile tüm 1047 playlist girdisinin kararlı olduğu iddia edilmemeli.
- Yeni run 40582406848 sonucunu kontrol et. Canlı IBO/favoriler/yedekler değişmedi.

## 27 Ekim 2026 — Tek final rapor kapısı
- Birleşik altı alanlı test run 40582406848 SUCCESS.
- `v2/final_validation_summary.py` bütün ana JSON kanıtlarını toplayıp `v2/reports/final-validation-summary.json` üretir; eksik rapor varsa workflow başarısız olur. Sayılar, 24 saatlik kararlılık veya kesin kanal kimliği kanıtı olarak yorumlanmaz.
- Son rapor ana workflow'a zorunlu adım olarak eklendi. Yeni run 40584261821 sonucunu kontrol et. Canlı IBO ve yedekler değişmedi.

## 27 Ekim 2026 — NewlistTR ayrı doğrulanmış yayın çıktısı
- `v2/newlisttr_extract.py` doğrudan akan1970 NewlistTR M3U kaynağını okur, farklı URL'leri HTTP ve kısa ffprobe ile sınar; kısa video çözümlenebilenleri `v2/reports/newlisttr-decoded-only.m3u8` dosyasına yazar. Bu dosya yalnızca GitHub Actions artifact'ıdır, canlı IBO listesine otomatik eklenmez.
- `newlisttr-check.json` test kapsamı, başarısızlar ve ölçülen çözünürlükleri URL hash'leriyle kaydeder. 600 URL sınırı vardır; kalanlar varsa açıkça `remaining_untested` olarak gösterilir.
- Final kanıt raporuna NewlistTR kaynak, test, decode ve test edilmemiş sayı alanları eklendi. 24 saatlik kararlılık, kesin kanal kimliği ve logo/EPG doğruluğu kısa ffprobe ile kanıtlanmaz.


## 29 Ekim 2026 — SABİT BİTİŞ SÖZLEŞMESİ (yeni sohbetlerde de geçerli)
Kullanıcı kararı: Yeni özellikler icat ederek işi uzatma; mevcut eksikleri topluca kapat, tek birleşik workflow ile test et ve kabul koşulları karşılanınca projeyi tamamlandı ilan et.

### Dört değişmez kabul koşulu
1. Türkçe yayın adayları keşfedilir; çalışırlık ve **gerçek konuşma dili** kanıtı açıkça doğrulanır. Metadata, ülke kodu, video decode veya ses varlığı tek başına Türkçe kanıtı değildir. Kanıtlanmayan adaylar onaylanmaz.
2. Onaya aday yayınların kanal kimliği, görüntü/ses, kalite, EPG ve logo kanıtları gözden geçirilir; eksik veya şüpheli olanlar karantinada kalır. İnceleme bekleyen tüm internet yayınlarının sıfırlanması değil, **yayına alınacakların** güvenli kabulü esastır.
3. Canlı `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8` Git blob hash `4b1c3cea4b5107a425abab60f62d41f9f81e05a7`, FAVORİLER, 13 kategori, TRT 1 1440P QHD ve DHA CANLI 720P HD daimi yedekleri korunur; kullanıcı onayı olmadan otomatik yayın yapılmaz.
4. `.github/workflows/v2-turkish-stream-review.yml` **tek birleşik final testi** başarıyla tamamlanır, final raporları incelenir ve kabul şartları karşılanır. Sonra "MADSC TV TAMAMLANDI" denir. Yeni bağımsız proje aşamaları açılmaz; zamanla bozulan internet yayınları bakım kapsamındadır.

### Kapanışa kadar uygulanacak sıra
- Var olan birleşik workflow'u yeniden tasarlama veya gereksiz tekrar taraması yapma. Önce en son çalışmanın gerçek run ID, job sonuçları ve `turkish-stream-review` artifact raporunu incele.
- Açık gerçek eksikleri tek listede sınıflandır: Türkçe ses kanıtı; kanal kimliği/çakışmalar; oynatma ve ses; EPG/logo/kalite; test/rapor tutarlılığı.
- Mümkün olan düzeltmeleri toplu uygula; ucuz çevrimdışı testleri önce çalıştır, pahalı tek birleşik taramayı en sonda bir kez başlat.
- Kanıtlanamayanları doğrulanmış diye gösterme. Güvenli inceleme kuyruğuna al; kullanıcıya her küçük değişiklik için yeni test yaptırma.

### Doğrulanmış ve doğrulanmamış durum
- Önceki #66 birleşik test kullanıcı ekran görüntüsüne göre SUCCESS; 32 playback işi, 68 artifact. #66 son commitlerin testi değildir.
- Eski run `40758418496` için GitHub API'den ilk sayfada 30/30 job SUCCESS ve 52 artifact görüldü; bu run yeni son test olarak sunulmaz.
- Son kod değişiklikleri: `73f9e1b` ses kanıtı ayrımı; `d2f0fb1` çevrimdışı güvenlik sözleşmesi; `a015741` bu sözleşmeyi birleşik workflow'un ilk kapısına bağladı. Bu commitlerin yeşil sonucu henüz doğrulanmadı.
- `v2/turkish_language_evidence.py` henüz ASR veya gerçek konuşma dili sınıflandırması yapmıyor; `spoken_turkish_verified=0`, otomatik onay 0. Bunu bitmiş sayma.
- Güncel raporlar görülmeden yeni adayların gerçekten Türkçe, kimlikleri kesin, 24 saat kararlı veya yayıma hazır olduğu iddia edilmez.


## 29 Ekim 2026 — TOPLU TEST SONUCU VE KALAN İŞLER
- En son tam birleşik kanal taraması: #72, run 40948768782, SUCCESS. Rapor: 13.518 aday, 7.254 VIDEO_DECODED, 6.264 diğer, 46 kaynak; gerçek Türkçe konuşma doğrulaması 0. Bu başarı kanal onayı değildir.
- Birleşik kısa çevrimdışı test: `.github/workflows/v2-one-shot-final-contract.yml`, run 40965143233, SUCCESS. Python derleme, IBO/yedek bütünlüğü, güvenlik sözleşmesi, dil davranış fixture testleri, ses örnekleyici CLI kontrolü aynı çalışmada geçti.
- Yeni `v2/spoken_language_sample_review.py` ses örneklerinden ASR dil ipucu çıkarma için eklendi; bağımsız gerçek akışta henüz çalıştırılmadı ve bütün adayları kapsamaz. Çıktı hiçbir kanalı onaylamaz/yayımlamaz.
- Değişmez dört bitiş şartı: (1) gerçek Türkçe konuşma kanıtı ve çalışan yayın, (2) terfi adayı için kimlik/video/ses/kalite/EPG/logo, belirsizleri karantina, (3) IBO/favoriler/13 kategori/2 yedek koruma, otomatik yayın yok, (4) tek toplu final test ve doğru rapor; sonra MADSC TV TAMAMLANDI. Beşinci şart yok.
- **Sıradaki işler:** (A) son #72 raporundan çalışan, kimliği makul adayların önceliklendirilmesi; (B) ses örnekleme ve ASR ipuçlarını mevcut inceleme raporuna güvenli biçimde entegre edip belirsizleri karantinada tutma; (C) sadece terfi düşünülen adayların yayıncı kimliği, kalite, EPG, logo ve gerçek IBO oynatım uygunluğunu doğrulama; (D) koruma testleriyle tek nihai bitiş kararı. Gerçek IBO cihaz oynatımı ve insan gerektiren dil/kimlik kanıtları yazılımın tek başına ispatlayamadığı hususlardır.
- Gereksiz 32-shard tam tarama tekrarları yapılmayacak. Toplu kısa test başarılı diye gerçek Türkçe doğrulandı veya proje bitti denmeyecek.


## 29 Ekim 2026 — #60 ve #72 gerçek karşılaştırması (güncel otoritatif durum)
- #60 başarılı run 40743765437: 27.047 benzersiz URL test edildi; 11.860 VIDEO_DECODED. #72 başarılı run 40948768782: 13.518 URL; 7.254 VIDEO_DECODED.
- İki gerçek aggregate artifact'ı karşılaştırıldı: 13.136 ortak URL SHA-256, 13.911 yalnızca #60'ta, 382 yalnızca #72'de; #60'ta VIDEO_DECODED olup #72'de bulunmayan **4.955** bağlantı. Bunlar #72'de test edilmedi; hâlâ çalıştığı veya Türkçe konuştuğu kanıtlanmadı.
- Büyük kaynak düşüşleri: iptv-org 11204 -> 9; github-auto-7 4931 -> 0; github-auto-8 1854 -> 1; free-tv-independent 1347 -> 5. Kaynak sayısı artmış olması aynı kapsama ulaşıldığını kanıtlamaz.
- Kod: `v2/compare_historical_playback.py` salt-okunur SHA-256 bazlı karşılaştırma; `.github/workflows/v2-historical-recovery.yml` mevcut #60/#72 artifact'larını indirip tek seferde anonim CSV+JSON üretir. Workflow run 40968303248; tamamlanma sonucu kontrol edilecek. Tam 32-shard canlı taramayı tekrar çalıştırmaz.
- Öncelikli açık iş: 4.955 geçmişte görüntüsü çözülmüş bağlantının **güncel canlı durumunu** ve Türkçe sesini izinli/korumalı ortamda yeniden test etmek. Eski #60 artifact'ında özel URL snapshot'ı bulunmuyor; SHA-256'dan URL geri çıkarılamaz. Kaynak kapsamındaki düşüşün nedenini ayrıca kaynak düzeyinde teşhis et. Eksik kanalları onaysız üretime ekleme.
- Son başarılı konuşma örnekleme run 40966389885; 16 deneme, 14 analiz, 6 Türkçe model ipucu; 0 doğrulanmış kanal.
- Korunan V2 playlist: 840 kayıt, 13 kategori, YEDEKLER'de 2 orijinal kanal; bu çalışma playlist'i değiştirmedi. Yukarıdaki eski 1047/14 kategori notları tarihsel ve güncel değildir.


## 30 Ekim 2026 — Kullanıcı kararı: 27.429 benzersiz yayın kimliğini koru
- #60: 27.047 URL, #72: 13.518 URL, ortak SHA-256: 13.136; birleşim: **27.429 benzersiz yayın URL kimliği** (27.047 + 13.518 - 13.136). Bu **27.429 farklı veya çalışan Türk TV kanalı değildir**; aynı kanalın birden çok URL'si olabilir.
- Eskiye özgü 13.911, yeniye özgü 382 URL kimliği vardır. Eski #60'ta VIDEO_DECODED olup #72'de olmayan 4.955 kurtarma adayı bulunur. Bunlar güncel çalışır/Türkçe doğrulanmış sayılmaz.
- Kullanıcı kendi player'ında oynatım testlerini kendisi yapacak; kullanıcıdan her aşamada tekrar player testi isteme. Otomatik keşif, kaynak teşhisi, mevcut güvenli ses/oynatım kontrolleri ve toplu testler sürdürülebilir.
- **Saklama gerçeği:** Tarihsel raporlar anonim URL SHA-256 kimliklerini saklar; 27.429 URL'nin tamamının açık metin adresleri elde değildir. SHA-256'dan adres türetme iddiasında bulunma. Yeniden keşfedilen adresleri yalnızca izinli, güvenli ve erişim sınırlarına uygun şekilde işle; token/özel URL'leri açık GitHub raporuna koyma.
- Mevcut IBO, favoriler, kategori düzeni ve iki orijinal YEDEKLER kanalı korunacak. Otomatik üretime alma yok; doğrulanmayan adayları karantinada tut.
- Teşhis: `v2/rediscover_historical_candidates.py` yalnızca `sources.json` sabit kaynaklarını okuyor; `discover.py` ise mevcutsa `github-source-discovery.json` dinamik kaynaklarını da kullanıyor. Bu kapsam farkını güvenli biçimde gider; eski kaynak kaybının nedenlerini audit ile ayır. Tam 32-shard taramayı gereksiz yere yeniden çalıştırma.
- Son kurtarma raporunun `rediscovered_count` ve `still_unmatched` değerleri henüz okunup doğrulanmadı. Yeni başarı rakamı uydurma.


## ANA TARAMA BITINCE YAPILACAK: Kalici kanal hafizasi ve kademeli IBO Player testi (30 Ekim 2026)

Kullanici tarafindan onaylanan sonraki calisma plani; **ana toplu Turkce kanal taramasi tamamlandiktan sonra** uygulanacak. Bu bolum bir uygulama tamamlandi iddiasi degildir.

1. Tarama sonucu bulunan tum adaylarin gercek oynatilabilir URL'lerini, adlarini, kaynaklarini, TVG-ID ve URL kimliklerini, ulke/dil ipuclarini **guvenli, kalici ve geri yuklenebilir** ana havuzda tut. Su anki 1 gunluk private playback snapshot ve yalnizca SHA256 iceren aday raporu bunun icin yeterli degil. Kimlik bilgisi/token iceren URL'leri acik repoya koyma; saklama/erisim politikasi belirle.
2. Tekrarlari ayikla, sabit aday kimlikleri ve deterministik siralama olustur; taramalar arasi kaybolmasin. 1000'lik (istege gore 1500'luk) M3U deneme partileri uret; parti numarasi, aralik, test durumu ve son kalinan konumu kaydet.
3. Deneme partilerini mevcut IBO ana playlist, favoriler, kategoriler ve iki orijinal YEDEKLER kaydina dokunmadan **ayri gecici test listeleri** olarak hazirla. Kullanici kendi IBO Player'inda kanallari tek tek dener; otomatik playback testleri kullanici kararinin yerini almaz.
4. Her aday icin kullanicinin karari kalici olarak kaydedilsin: CALISAN_TURKCE, CALISMIYOR, YABANCI_DIL, KARARSIZ, HENUZ_TEST_EDILMEDI. Ayrica kanal adi, kaynak/ulke, yayin dili, URL kimligi, TVG-ID, son test tarihi, parti numarasi ve kullanici notu tutulabilsin. Kaynak ulkesi yayin dili kaniti degildir.
5. Onayli calisan Turkce kanallari ayri koru. Test edilen calismayan/yabanci adresleri sonraki kullanici test partilerinden ayir; yeni taramalarda ayni URL veya ayni kanalin alternatiflerini tani. Calismayanlari sonsuza kadar engelleme: yeniden deneme tarihi/manuel sifirlama imkani sagla.
6. Bir parti tamamlandiginda kullanici onayi ile gecici test listesini temizle ve siradaki 1000/1500 adayi hazirla. Kayitlar, onaylar ve parti sirasi kesinlikle silinmesin. Yeni sohbetlerde DEVAM_NOTU.md ve durum dosyalarindan ayni noktadan devam edilebilsin.
7. Kabul testleri: 27.500 ornek adayda 28 x 1000'lik parti; tekrar aday yok; yeniden tarama kullanici kararlarini silmez; ayni kanal farkli URL'den gelirse alternatif olarak iliskilendirilir; bir parti geri alinip yeniden acilabilir; ana IBO ve iki yedek degismez. 27.500 sayisi varsayimsal ornektir, dogrulanmis mevcut sayi degildir.

**Oncelik:** Ana kanal taramasinin sonucu alindiktan sonra bu plani ilk siraya koy. Kullaniciya tarama bitince bu plani hatirlat; sonraki calismaya buradan basla.


## DEGISMEZ KURAL: Bulunan hicbir kanal kaydi kaybolmayacak (30 Ekim 2026)

Kullanicinin acik ve yuksek oncelikli talebi: **Kesfedilen hicbir kanal/stream adayi, calismiyor, yabanci, Turkce degil, tekrar veya gecici olarak erisilemez diye veri tabanindan silinmeyecek.** Bulunan her adresin tarihi ve kaynaklari korunacak. Bu bir veri saklama gereksinimidir; mevcut uygulamanin bunu sagladigi iddia edilmez.

- Append-only/versiyonlu kalici aday arsivi: gercek URL (yetkili/guvenli erisimle), URL hash'i, kaynak M3U, gorulen kanal adi, tvg-id, grup, logo, kaynak ulke, yayin dili kaniti, ilk/son gorulme, tum tarama kimlikleri, gozlemler ve kullanici kararlari.
- Kanal kimligi ile stream URL kimligini ayri tut; ayni kanal birden fazla URL ile gelebilir, ayni URL farkli kaynaklarda gecse de kaynak iliskilerini kaybetme.
- Durumlar CALISAN_TURKCE / CALISMIYOR / YABANCI_DIL / KARARSIZ / HENUZ_TEST_EDILMEDI; tarihli, kaynakli karar gecmisi tut. Siniflandirma veri silme degildir.
- Yeni tarama mevcut kayitlari **birlesitirir**, asla onceki arsivi yeni snapshot ile degistirip eski kayitlari yok etmez. Yeni gorulmeyen aday 'bu taramada gorulmedi' diye isaretlenir; arsivden silinmez.
- Kalici URL depolamasi tek gunluk GitHub Actions artifact'ina veya SHA256'ya dayanmayacak. Yetkisiz/kimlik bilgili URL'leri acik repoya yazma; guvenli depolama, yedekleme, geri yukleme ve erisim kontrolu gerekli.
- Tum tarama adaylari kullaniciya 1000/1500'luk IBO test partileri olarak sunulabilecek; daha onceki parti ve test kararlari korunacak. IBO ana liste/favoriler/kategoriler/iki orijinal yedek korunacak.
- Kabul testleri: ard arda iki taramada toplam aday birlesimi korunuyor; bir aday silinse/erisilemez olsa bile arsivde; tum kararlar yeniden baslatma ve yeni sohbet sonrasi geri yukleniyor; yedekten gercek URL'lerle M3U parti yeniden uretilebiliyor; yetki bilgileri sizmiyor.

**Yapilacak:** Tarama sonucunun saklama suresi dolmadan mevcut URL snapshot'larini kurtarip kalici guvenli arsive alma mekanizmasini kurmak ilk teknik oncelik. Yalnizca not almak bu guvenceyi saglamaz.


## SONRAKI OTURUM: TEK TOPLU TAMAMLAMA PLANI (30 Ekim 2026)

Kullanici talimati: Kanal aramasini gelistirmek icin kalan butun isleri **ayri ayri testlerle oyalamadan, tek koordineli toplu calisma** halinde ele al. Su an ana taramanin bitmesi beklenecek. Bu bir yapildi iddiasi degil; siradaki uygulama ve kabul plani.

**A. Once gercek durum:** `v2-turkish-stream-review.yml` en son run ID/commit/sonuc, 32 shard ve review job durumu, taranan kaynaklar, benzersiz URL adaylari, oynatilan/video decoded, Turkce konusma kaniti, hatali kaynaklar, eksik raporlar ve onceki 27047 / 13518 / 27429 URL kimligi karsilastirmasini raporla. Yeni sayilari rapordan dogrula, 27429'u onayli Turk kanali olarak sunma.

**B. Kaynak kapsami ve kesif:** Dunyadaki Turkce yayin yapan kanallarin uluslararasi M3U kaynaklarinda bulunmasini hedefle. 17 sabit kaynak, GitHub dinamik kesif (10 sorgu, 150 repo/240 dosya siniri) ve diger resmi/yayinci/YouTube kesiflerinin gercekten ana taramaya baglandigini test et; limitleri ve API oran sinirlarini gozden gecir. Kaynak basarisizligi, filtreleme, istikrarsiz github-auto siralamasi, iptv-org 11204->9 ve github-auto kaynak kayiplari icin kok neden incelemesi yap. Kaynak ulkesi ile Turkce yayin kanitini karistirma. Eksikleri topluca duzelt.

**C. Tarihsel kurtarma:** Eski #60 ve #72 tarama kimlikleri, 4955 eksik onceki VIDEO_DECODED URL kimligi, v2-historical-recovery.yml ve dinamik kaynak entegrasyonunu denetle. Hash'ten URL geri cevrilemeyecegini kabul et; eski gercek URL'leri ancak hala erisilebilir guvenli artifact/kaynaklardan kurtar. Gercek kurtarilan URL sayisini ayrica raporla.

**D. Veri kaybini engelle:** Bir gunluk private snapshot ve sadece SHA256 raporu kalici arsiv degildir. Tum kesfedilen stream URL'leri, kaynaklar, gorulme tarihleri, metadata, URL hash'leri ve tarama kimliklerini guvenli, geri yuklenebilir, versiyonlu/append-only depolamaya al. Hassas token/kimlik bilgili URL'leri public repoya koyma. Yeni tarama eskileri silmesin. Arama sonucu kayitlarini saklama suresi dolmadan guvenli arsive aktarma kritik. Yedekleme/geri yukleme ve tekrar tarama kabul testleri yap.

**E. Kademeli IBO Player manuel test:** Kalici havuzdan sabit kimlikli, tekrar etmeyen 1000/1500'luk M3U partileri uret. Kullanici kendi player'inda test ederek CALISAN_TURKCE, CALISMIYOR, YABANCI_DIL, KARARSIZ, HENUZ_TEST_EDILMEDI olarak ayiracak; kararlari, tarihleri ve parti sirasi kalici kaydedilecek. Yeniden taramada onceden karar verilenleri tekrar yeni test partisine koyma, ama arsivden asla silme; calismayanlara gelecekte yeniden deneme imkani ver. Kanal ile URL kimligini ayri tut.

**F. Koruma ve toplu kabul:** Mevcut 840 girdili V2 IBO playlist, 13 kategori, favoriler ve iki orijinal YEDEKLER yayini korunacak; izinsiz otomatik yayinlama yok. Tek koordine CI/test turunda syntax/offline kontrat, kaynak kesif, tarihi kurtarma, snapshot arsivleme, shard playback, rapor birlestirme, 1000/1500 parti olusturma, tekrar/geri yukleme ve playlist invariants dogrulansin. Basarisiz adimlar icin net hata/kok neden/duzeltme ver; yeni testleri gereksiz yere tek tek kullaniciya yaptirma.

**G. Devir ve durum:** Her anlamli degisiklikten sonra bu DEVAM_NOTU.md'ye commit SHA, run ID, kesin sayilar, tamamlanan/kalan isler, sonraki tek adim ve veri koruma durumunu yaz. Sohbet hafizasina guvenme.

**Kabul:** Kullaniciya tamamlandi demeden once hem kaynak kapsami hem URL arsivi hem geri yukleme hem kademeli IBO parti ve durum hafizasi hem playlist korumasi testlerden gecmis olmali. Tarama bitene kadar bu yeni toplu isi baslatmak icin kullanicidan ekstra is isteme.


## KULLANICI GUNCEL PARTI BOYUTU: 2000 (30 Ekim 2026)

Kullanici son talimati: **Ana kanal taramasi tamamlandiktan sonra ilk 2000 bulunan adayi IBO Player'da manuel test edebilmek icin YEDEKLER/test alanina hazirla.** Daha once konusulan 1000/1500 varsayilaninin yerine **2000** esas alinsin. Kullanici calisan Turkce, calismayan ve yabanci kanallari sececek; sonuclari kalici kaydet, sonraki 2000'lik partiye gec, onceki partileri ve tum URL verisini asla kaybetme. **Mevcut iki orijinal YEDEKLER kaydini, IBO ana listeyi, favorileri ve kategorileri silme/ustune yazma**; gerekiyorsa ayri isimli gecici test yedegi/playlist uret ve kullaniciya yukleme seklini acikla. Yalnizca tarama bitince, gercek URL'lerin guvenli arsivden geri yuklenebildigi dogrulandiktan sonra parti dosyasini olustur. Kullanici test kararlarini otomatik playback sonucuyla degistirme.


## DUZELTME: 2000 ADAY AYRI PLAYLIST DEGIL ANA IBO YEDEKLER ICIN (30 Ekim 2026)

Kullanicinin kesin talimati: **Ayrica bir playlist VERME/URETME.** Ana playlist zaten kayitli: `https://raw.githubusercontent.com/Madsc55/Madsc55-Tv/main/MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`. EPG: `https://madsc55.github.io/madsc-tv/madsc-epg.xml`. V2 gelistirme playlisti farkli depoda, asil IBO olarak varsayilmayacak. Tarama bitince 2000 aday **kullanicinin ana IBO playlistindeki YEDEKLER bolumunde** test icin isteniyor; baska URL/playlist onerme ve kullanicidan bu adresleri tekrar isteme. Mevcut iki orijinal YEDEKLER kanali TRT 1 1440P QHD ve DHA CANLI 720P HD silinmeyecek; favoriler, mevcut kategoriler ve EPG korunacak. Asil IBO adresine erisim/yazma yetkisi daha once 404 olarak raporlandi; erisim ve guvenli geri alma/backup olmadan asla degistirildi iddiasinda bulunma. Yetki saglanmadan kullanicinin talebini ayri playlist ile ikame etme. Eski notlardaki 'ayri gecici test listesi' onerisi kullanici tarafindan acikca reddedildi; bu son talimat gecerlidir.


## 30 Ekim 2026 - Kapsam genisletme uygulamasi (KISMEN TAMAMLANDI)
- `v2/discover.py`: Ayni URL farkli kaynaklarda goruldugunde `source_ids` ile tum kaynak kimlikleri kaydediliyor; ilk kaynak tekeline bagli raporlama azaltildi. Mevcut `source` alani uyumluluk icin korundu.
- `v2/config/sources.json`: Azerbaycan ulke/dil/akim, Turkce dil ve Avrupa/Asya bolgesel M3U listeleri eklendi. Kaynaklarin canli erisimi ve test sonucu henuz dogrulanmadi.
- `v2/github_source_discovery.py`: Turkce/Azerbaycanca/diaspora/ucretsiz IPTV GitHub arama sorgulari genisletildi; repo tarama siniri 240. API kotasi ve gercek kaynak kalitesi sinirlayabilir.
- ONEMLI EKSIKLER: GitLab/Codeberg benzeri platformlarin otomatik kaynak kesfi; resmî yayin siteleri ve YouTube canli yayinlarinin ana aday havuzuna guvenli ve dogrulanabilir entegrasyonu; Gunes TV, Rec TV, Gopik TV isimlerinin somut kanal/site eslestirmesi; #60 URL'lerinin kalici geri yuklenebilir arsivi; tek toplu CI sonucu ve son kaynak bazli karsilastirma. Bu isler tamamlandi diye raporlanmayacak.
- Kritik veri riski: Gercek stream URL'lerini saklayan ozel snapshot 1 gunluk artifact; kalici sifreli URL arsivi/geri yukleme HENUZ YOK. SHA256 tek basina URL kurtarmaz. Onceki tarama verileri korunmadan yenisi eskisinin yerine gecmis sayilmayacak.
- Ana IBO playlisti, iki orijinal YEDEKLER, favoriler, kategoriler, EPG degistirilmedi. Kullanicinin son istegi 2000 aday mevcut IBO YEDEKLER bolumunde, AYRI playlist yok. Kanonik IBO URL erisimi dogrulanmadan yazma yapma.


## 2026-10-30 YENI SOHBET DEVIR NOTU

Bu not, yeni sohbette devam icin son durumdur. Kullanici butun kararlarin korunmasini istiyor.

- Asil IBO playlist: https://raw.githubusercontent.com/Madsc55/Madsc55-Tv/main/MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 . EPG: https://madsc55.github.io/madsc-tv/madsc-epg.xml . V2 gelistirme playlisti farklidir. Asil URL daha once erisilemez gorundu; dogrulamadan degistirme. Kullaniciya adresi yeniden sorma.
- Kesin karar: ayri test playlisti yok. 2000 aday mevcut asil IBO YEDEKLER bolumunde test edilecek. Iki orijinal yedek TRT 1 1440P QHD ve DHA CANLI 720P HD, favoriler, kategoriler, EPG korunacak. V2 referans 840 giris ve 13 kategori.
- Bulunan her URL ve kaynak bilgisi kalici, guvenli ve geri yuklenebilir saklanmali. Calisan Turkce, calismiyor, yabanci dil, kararsiz, test edilmedi kararlarini kaydet; onaylanan/elenen kanallari sonraki partide tekrar sunma. Tokenli URL'leri acik depoda yayinlama. Bir gunluk ozel artifact kalici arsiv degildir.
- #60 run 40743765437: 27047 URL, 11860 VIDEO_DECODED, 42 kaynak. #74 run 40972785562: 13593 URL, 7306 VIDEO_DECODED, 68 kaynak. Raporlanan ortak URL kimligi 13179, yalniz #60 13868, yalniz #74 414. Bunlar kesin Turkce kanal sayilari degil. Kaynak sayiminda ilk-kaynak deduplikasyon etkisi var.
- Son kod commitleri: 7262458a, 6a6b685f, 332e854f, 0130133b, e42a076c, 1acecd9f, fad4442b. AZ/Turkce dil/Avrupa/Asya kaynaklari eklendi, GitHub sorgulari 20, repo limiti 240, source_ids izleme eklendi. Bunlarin yeni tam tarama sonucu henuz dogrulanmadi.
- Cok GitHub Actions isi gorulmesi normal olabilir: tek ana tarama 1 sources + 32 playback + 1 review = 34 job. Push tetikleyicileri birden fazla run baslatmis olabilir. concurrency group v2-turkish-stream-review-main, cancel-in-progress false. Yeni run kimlikleri ve durumlari henuz kontrol edilmedi; gereksiz kosular ve Actions kotasi incelenecek. Bilinen #74 basarili.
- Acik isler: GitLab ve diger kod barindirma platformlarinda IPTV kesfi; resmi canli TV ve YouTube canli yayin adaylarini ana havuza katma; Gunes TV/Rec TV/Gopik TV kaynaklarini dogrulama; #60 ve #74 kayip adaylarini kurtarma; kalici guvenli URL arsivi; 2000 adaylik YEDEKLER test uygulamasi; tek koordineli CI ve regresyon testleri. Yapilmamis isi tamamlandi diye bildirme.
- Yeni sohbet ilk adim: bu notu oku, son GitHub Actions run'larini kontrol et, sonra eksikleri topluca ele al. Kullaniciya eski bilgileri tekrar sordurma.


## 2026-10-30 EN SON KESIN DEVIR - V2 TEK HEDEF

KULLANICI DUZELTMESI: Butun aktif calisma yalnizca `Madsc55/MADSC55-TV-V2` deposunun `main` dalinda yapilacak. `Madsc55-Tv`, eski repo, eski IBO raw adresi ve diger projelere KULLANICI ACIKCA SOYLEMEDIKCE dokunma, yonlendirme yapma veya onlari aktif hedef olarak kabul etme. Onceki devir notlarindaki asil IBO'nun baska repo oldugu talimati bu is icin GECERSIZDIR. Aktif V2 playlisti: `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`. V2 EPG, favoriler, kategoriler ve mevcut kanallar korunacak. Iki orijinal YEDEKLER TRT 1 1440P QHD ve DHA CANLI 720P HD silinmeyecek. Ayri playlist YOK. Manuel test partisi 2000 aday ve mevcut V2 playlistinin YEDEKLER bolumune eklenecek; guvenli backup, tekrar etmeme, kullanici kararlarini koruma ve izin/kabul testleri gereklidir.

Onceki tarama #60: 27047 URL, 11860 decoded, 42 kaynak; #74: 13593 URL, 7306 decoded, 68 kaynak. 13179 ortak hash, 13868 yalniz #60, 414 yalniz #74. Hash = Turkce kanal kaniti DEGIL. Kaynak sirasi/dedup kaynak bazli farklari etkileyebilir.

Bu sohbette V2 commitleri: 7262458a, 6a6b685f, 332e854f, 0130133b, e42a076c, 1acecd9f, fad4442b, 4c545474. AZ/Turkce dil/Avrupa/Asya kaynaklari, 20 GitHub sorgusu, 240 repo limiti, source_ids ve workflow tetikleyicileri eklendi. Yeni Actions testlerinin basari durumu dogrulanmis DEGIL.

Tek bir V2 ana taramasi 34 job (1 kaynak, 32 playback, 1 review) acabilir. Son kod degisiklikleri birden fazla run tetiklemis olabilir. Workflow concurrency `v2-turkish-stream-review-main`, `cancel-in-progress: false`, `queue: max`; dolayisiyla sirada bekleyen tekrarlar olabilir. Bilinen #74 eski basarili run; yeni run ID/status kontrolu henuz yapilmadi. Yeni sohbette ilk is Actions sayfasindan yeni run ID/status/job/hata kontrolu; basarili varsayma ve gereksiz taramalari ayirt et.

KALAN ISLER: GitLab/Codeberg/benzeri kaynak kesfi, resmi yayin siteleri ve YouTube adaylarinin ana havuza entegrasyonu, Gunes TV/Rec TV/Gopik TV dogrulamasi, tarihsel #60 URL kurtarma, tokenleri aciga cikarmayan kalici geri yuklenebilir URL arsivi, manuel karar hafizasi, 2000'lik V2 YEDEKLER partisi, toplu CI regresyon ve playlist degismezlik testi. Her URL'nin kaynaklarini ve tarihcesini koru; tekrar tarama eski veriyi silmesin. Yapilmayan isleri yapildi diye yazma. Kullaniciya daha once verdigi bilgileri tekrar sorma.

Bu kayit onceki tum hedef-repo referanslarindan ONCELIKLIDIR. Yeni sohbet yalnizca MADSC55-TV-V2 ile devam edecek.


## 2026-10-30 DEVAM - KAYNAK KESFI SIRALAMA DUZELTMESI
- Yalnizca V2 main dalinda `v2/github_source_discovery.py` degistirildi; commit `b113e9c7ff93198b2c82ed07f9a36f202ab5b7fd`.
- GitHub depolari ve depo ici M3U dosyalari casefold sirali seciliyor; bulunan kaynak raporu da sabit sirali yaziliyor. Amac: kaynak kesfi secimindeki degisken siralama etkisini azaltmak. GitHub API arama sonucunun ve kota/limitlerin kapsami hala degisebilir; #60 kayip URL kurtarma garantisi degildir.
- Ana V2 playlisti, YEDEKLER, EPG, kategoriler ve favoriler degistirilmedi. Bu commit sonrasi Actions testleri henuz dogrulanmadi; kullanici onceki testlerin yesil oldugunu bildirdi.
- KALAN: son Actions run ID/job/log kontrolu; eski #60 URL'lerini gercek adres olarak kurtarma; kalici guvenli geri yuklenebilir arsiv; GitLab/Codeberg ve resmi TV/YouTube kaynak entegrasyonu; 2000'lik mevcut V2 YEDEKLER testi; koordineli regresyon. Yeni test partisi hazir diye iddia etme.


## 2026-10-30 DEVAM - DINAMIK KAYNAK KIMLIGI
- V2 `v2/discover.py` icindeki `github-auto-<sira>` kimlikleri, kaynak URL'sinin SHA256 ilk 20 hex karakteri ile kararlı `github-auto-<hash>` kimligine cevrildi. Commit: `d438d2bb0142a40ee30438941fef0fbb1ddfd475`.
- Sebep: farkli taramalarda kaynak sirasi degisince ayni ID'nin baska M3U dosyasini gostermesini onlemek; #60/#74 kaynak karsilastirmasi ve provenance icin gerekli. Onceki raporlardaki sira tabanli ID'ler yeni hash ID'lerle birebir ayni degildir; eslestirme kaynak URL'sinden yapilmali.
- `get_commit_combined_status` sorgusu `b113e9c7` icin bos statuses dondu; bu, GitHub Actions basarisi veya basarisizligi kaniti DEGIL. Kullanici onceki testleri yesil bildirdi; yeni commitlerin run/job sonucunu kontrol etmek gerekiyor.
- Playlist/YEDEKLER/favoriler/kategoriler/EPG degismedi. Kalici URL arsivi, resmi/YouTube/GitLab/Codeberg entegrasyonu, 2000 aday testine gecis ve tarihsel URL kurtarma hala acik.


## 2026-10-30 DEVAM - OZEL SNAPSHOT KAYNAK PROVENANCE
- `v2/discover.py` icinde public-safe aday `source_ids` tekrarlarini engelleme ve private playback snapshot icinde her benzersiz URL icin tum kaynak ID'lerini `source_ids` ile koruma degisikligi yapildi. Commit `f6d564c3e3a07a01923935eb53f2bf24e0143edd`.
- Bu degisiklik mevcut `source` ilk-kaynak alanini korur, ayni URL'nin baska kaynaklarda gorulmesini private snapshot icinde kaybetmez. Kisa sureli snapshot'i kalici arsive DONUSTURMEZ; 1 gunluk artifact veri kaybi riski suruyor.
- Yeni commitin Actions sonuclari henüz dogrulanmadi; onceki yesil testler yeni commitin testi sayilamaz. Ana playlist/YEDEKLER/favoriler/kategoriler/EPG degistirilmedi.
- Acik kalan isler: son Actions run/job/log kontrolu, URL kalici guvenli arsiv ve restore testi, #60 eski URL kurtarma, GitLab/Codeberg, resmi site/YouTube ana kaynak entegrasyonu, 2000 V2 YEDEKLER manuel test akisi ve toplu kabul.


## 2026-10-30 DEVAM - KAYNAK PROVENANCE REGRESYON TESTI
- Yeni `v2/test_source_provenance.py` eklendi, commit `0ea36dfb1d2c8676b5b34be3e7b4dc9276e0a44f`: iki M3U kaynaginin ayni URL'si icin tek aday, iki `source_ids`, URL SHA256, kaynak sirasi degisimi ve mevcut playlist URL'sinin dislanmasi offline kontrol ediliyor.
- Birlesik `.github/workflows/v2-turkish-stream-review.yml` sources asamasina bu offline test eklendi; commit `40b294d06d1f2bd308db8ec0afe77f8f85b42991`. Yeni test dosyasi degisimi de workflow tetikleyicilerine eklendi. Ayrica ayri manuel test workflow'u acilmadi.
- Yeni commitler icin GitHub Actions gercek run sonucu henüz dogrulanmadi. Bu kayit testin yesil oldugu iddiasi degildir. V2 playlist, YEDEKLER, EPG, favoriler ve kategoriler degismedi.
- Kalan: kalici guvenli URL arsivi/restore, #60 gercek URL kurtarma, GitLab/Codeberg, resmi yayin/YouTube ana havuz entegrasyonu, 2000 YEDEKLER manuel test akisi ve toplu kabul.


## 2026-10-30 KULLANICI ONAYLI SIRALI BEKLEYEN IS PLANI
- Kullanici talimati: son birlesik Actions testleri bitene kadar tekrar tekrar test baslatma; kalan isleri asagidaki bagimlilik sirasina koy ve test sonucu geldikten sonra bu sirayla devam et. Bu bir arka plan otomasyonu olusturuldugu anlamina GELMEZ; bir sonraki calismada GitHub Actions durumu kontrol edilerek devam edilir.
- 1. Actions: son commitlerin run ID, 32 playback shard, sources/review job, artifact ve log sonucunu dogrula; yesil/eksik/hata durumunu kanitla. Gerekirse tek birlesik workflow icinde onar.
- 2. Kalici guvenli URL arsivi: kaynak URL'leri, provenance, tarih, run ID, hash, oynatma sonuclari ve insan kararlarini versiyonlu, erisim kontrollu, geri yuklenebilir bicimde sakla; tokenli URL'leri public repo'ya yazma; restore testi yap. 1 gunluk Actions artifact yeterli degildir.
- 3. #60 kurtarma: 27047 unique URL / 11860 VIDEO_DECODED tarihsel referans; #74 13593 unique URL / 7306 VIDEO_DECODED. 13868 yalniz #60 URL hash kimligi ile 4955 once calisan ama kaybolan hash adayini gercek URL olarak tarihsel artifact ve kaynaklardan geri bul; hash tek basina adresi geri vermez. Kaynak atif sayilarini URL kaybi sanma.
- 4. Kaynak kapsami: GitLab/Codeberg/diger kod platformlari, resmi TV canli siteleri, YouTube, Turkce dunya/diaspora, AZ/Azerbaycanca; Gunes TV, Rec TV, Gopik TV tek tek teyit. Yalnizca yasal/erisilebilir yayina dair kanit; konusulan dilin dogrulanmasi ayridir.
- 5. Tek birlesik test: kesif, arşiv/restore, kaynak kapsam, dedup, kanal kimligi, playback, dil, mevcut playlist ve orijinal YEDEKLER degismezligi; kullaniciyi tek tek testlere yonlendirme.
- 6. Ilk 2000: arsiv, dedup, manuel karar defteri ve backup koruma saglandiktan sonra kullanicinin onayi dogrultusunda mevcut V2 `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8` dosyasinin YEDEKLER bolumune 2000 yeni aday ekle; orijinal TRT 1 1440P QHD ve DHA CANLI 720P HD'yi koru. Ayrı playlist olusturma. Kullanici IBO Player'da CALISAN_TURKCE/CALISMIYOR/YABANCI_DIL/KARARSIZ/HENUZ_TEST_EDILMEDI olarak siniflar; kararlari sonraki batch'ten disla ama tarihceyi silme.
- Kesin koruma: SADECE Madsc55/MADSC55-TV-V2; eski repo yok; ana playlistin mevcut 840 kanal/13 kategori/EPG/favori duzeni ve YEDEKLER'in iki orijinali kullanici onayli degisiklik asamasina kadar korunur.
- Bu kayit SADECE is sirasi ve devir notudur; isler tamamlandi, testler yeni commitler icin yesil veya arka planda surekli calisiliyor iddiasi degildir.


## 2026-10-30 #82 PLAYBACK (0,0) ARTIFACT INDIRME HATASI
- Kullanici GitHub Actions #82 ekran goruntusunu paylasti. `sources` basarili; `playback (0,0)` `Download shared source discovery` adiminda 5 retry sonrasi `Unable to download and extract artifact` hatasiyla durdu. Bu log oynatma/kanal decode hatasi degil, GitHub Actions artifact transfer hatasidir. Diger shard'larin tum sonucunu bu ekran kanitlamaz.
- `.github/workflows/v2-turkish-stream-review.yml` playback `Download shared source discovery` adimina kontrollu ikinci indirme denemesi ve indirilen JSON'un dolu/gecerli oldugunu kontrol eden fail-closed kontrol eklendi. Commit `1e2e12f5a9b546ceb9ca234a68e451dd4f04c05f`. Degisiklik hem playback hem review'daki ayni indirme adimina uygulandi; mevcut calisan #82 run'ini geriye donuk duzeltmez.
- Yeni commit Actions sonucu henuz dogrulanmadi; kullaniciya yeni run'in basarili oldugunu soyleme. Ana playlist/YEDEKLER/favoriler/EPG degismedi. Sonraki adim: #82 tamamlanma sonucu, yeni run, artifact tekrar hatasi ve tum shard kapsam kontrolu.


## 2026-10-30 #82 FAILURE SONRASI EK ARTIFACT RETRY
- Kullanici #82 final ekraninda FAILURE, 1h11m32s, 66 artifact, sources yesil, 32 playback job tamamlanmis fakat matrix kirmizi, review kirmizi gosterdi. Bilinen playback(0,0) sebebi source snapshot download 5 retry sonrasi basarisizlik; diger shard/review hata loglari henuz elde edilmedi.
- V2 workflow `Download private candidate snapshot` adimina ikinci download-artifact denemesi eklendi; commit `d2453cefab2173a82550200c46d85a88a3e3664f`. Onceki `unified-source-snapshot` retry duzeltmesi korunuyor. Yeni commitin Actions sonucu henüz dogrulanmadi; #82 eski committe calistigi icin duzeltilmis sayilamaz.
- Kaynaklarin ilk indirme hatasinda sonraki retry calisir; her iki deneme de basarisizsa job fail-closed olur. Public playlist, YEDEKLER, favoriler ve EPG degismedi.
- SIRADAKI: yeni run'in 32 shard/review durumlarini kontrol et; ayrintili review logu varsa diger hata sebebini ayir; sonra kalici guvenli arsiv ve #60 kurtarma yol haritasina devam et.


## 2026-10-30 KULLANICI EKRAN GORUNTUSUYLE ACTIONS DOGRULAMASI
- GitHub All workflows ekran goruntulerinde V2 `Kanallari ara — Tek Birlesik Gorev` #85 (commit d2453ce, 1h50m15s) YESIL, #84 (commit 1e2e12f, 1h21m53s) YESIL, #83 (commit 40b294d, 1h48m32s) YESIL. Eski #82 (commit f6d564c, 1h11m32s) KIRMIZI.
- `V2 Canonical IBO Playlist Parity` #5 YESIL. Bu bilgiler kullanicinin sagladigi GitHub ekran goruntulerine dayali, is-bazinda ayrintili log incelemesi degil. #85'in tam scan sayilari/arsiv dogrulamasi ayri kontrol edilmeli.
- Kullanici testlerin bittigini bildirdi. Yeni tam tarama baslatma; siradaki oncelik kalici guvenli tam URL arsivi ve #60 kurtarma. Ana playlist, YEDEKLER ve favorilere dokunma.


## 2026-10-30 ARSIV ONCESI KIMLIK VE PROVENANCE KAPISI
- Kullanici `v2/verify_private_archive_input.py` dosyasini main'e yukledi; GitHub fetch ile dosyanin varligi ve icerigi dogrulandi.
- Birlesik workflow `sources` job'una `discover.py --snapshot-output` sonrasi ve artifact upload oncesi `python v2/verify_private_archive_input.py --private v2/reports/private-playback-snapshot.json --public v2/reports/candidates.json` adimi eklendi. Commit `2da1bd6bc91850cd140980cf3c324bee525c7616`.
- Kontrol private/public URL SHA256 kimlikleri, tekillik, aday sayisi, source_ids eslesmesini fail-closed denetler; stream URL loglamaz. Workflow degisikligi yeni bir Actions calismasini tetikleyebilir; henuz yeni run sonucu dogrulanmadi.
- Bu kontrol KALICI SIFRELI ARSIV, harici saklama veya restore testi DEGIL. Kalici, yetki kontrollu depolama ve restore kaniti hala bekliyor. Ana playlist, YEDEKLER, favoriler degismedi.


## 2026-10-30 KALAN ISLERIN GERCEK DURUM KONTROLU
- V2 `v2/config/sources.json` dosyasi GitHub'dan okundu: iptv-org TR/AZ ulke listeleri, tur/aze dil listeleri, tr/az stream listeleri ve bolgesel girdiler zaten var. Bu girdileri yeniden eklemek gereksiz; kaynaklarin canli olarak basarili tarandigi veya tum eksiklerin kurtarildigi bu kontrolle kanitlanmaz.
- `v2/verify_private_archive_input.py` GitHub'da mevcut; kaynak taramasinda private/public aday kimlik kontrolu var. Review artifact transfer retry commit `f869229a` eklendi. Kullanici testlerin yesil oldugunu bildirdi, fakat bu son commitlerin ayri Actions sonucunu burada API ile dogrulamadik.
- KRITIK ACIK: harici kalici, erisim kontrollu, sifreli URL arsivi ve gercek restore testi kurulmus degil. #60'in sadece SHA256 ile bilinen kayip URL'leri hash'ten geri elde edilemez; kaynaklardan tekrar bulunmalidir. 2000 kanal YEDEKLER'e otomatik eklenmeyecek.
- Gunes TV / Rec TV / Gopik TV ve GitLab/Codeberg/official/YouTube kaynak kapsami ayri kanit gerektirir. Korunan IBO playlisti, iki orijinal YEDEKLER kaydi ve favoriler degistirilmedi.


## 2026-10-30 EKSIK SNAPSHOT OLUSTURMAYI ENGELLEME
- `v2/discover.py` kaynak hatalari varsa `--snapshot-output` ozel URL snapshot dosyasini yazmadan once fail-closed durur. Commit `2173ea3bbdb2421522fcb96e9909c6826b14c1ab`. Eksik kaynaklarla olusturulmus yeni private snapshot'in tam envanter gibi kullanilmasi engellenir.
- Bu commitin yeni Actions sonucu henuz bagimsiz dogrulanmadi. Onceki kullanici yesil test bildirimi eski run'lar icindir.
- Kalici sifreli arsiv, restore kaniti, #60 eksik URL kurtarma ve 2000 YEDEKLER test asamasi HALA tamamlanmadi. Ana liste ve YEDEKLER degismedi.


## 2026-10-30 TOPLU KAYNAK KESFI GENISLETME
- Yalniz V2 `v2/github_source_discovery.py` icin Gunes TV, Rec TV, Gopik TV, Azerbaycan Turkce ve Almanya/Hollanda Turk diaspora M3U arama sorgulari eklendi: commit `3e073f33c4361eb9d14b1eb4d14f8333023b18d5`.
- Genisleyen sorgu kapsamina uygun olarak MAX_REPOS/MAX_FILES 240'tan 320'ye cikarildi: commit `7fbbb30a8e6c2d41b7c8b37a7b727926f63f2056`.
- Bu degisiklikler GitHub'da kaydedildi, fakat yeni tarama sonucu ve testlerin yesil oldugu henuz bagimsiz dogrulanmadi. GitLab/Codeberg taramasi, resmi site stream esleme, YouTube dogrudan IBO uyumlulugu, kalici sifreli URL arsivi, #60 kurtarma ve 2000 YEDEKLER testi acik. Ana playlist/YEDEKLER/favoriler degismedi.


## 2026-10-30 BELGE SITELERI VE EK KANAL KAYNAKLARI
- Kullanici Scribd ve benzer belge sitelerinden Turk M3U kaynaklari aramayi istedi. Scribd, SlideShare, Internet Archive: belge/arastirma kaynagi, dogrudan M3U endpoint'i degil; erisim ve telif sinirlarina uyarak baglanti incelemesi gerekir. Bu uc sitenin otomatik tarayicisi HENUZ eklenmedi.
- Web ile incelenen TURKTV archive, iptv-org GitLab TR/TUR mirror ve dearbulut tam index M3U kaynaklari `v2/config/sources.json` icine discovery-only olarak eklendi. Commit `bd2bbf6c0845a7f554c642c33823b7d0a5db4685`. Mirror'lar URL dedup sisteminden geciyor; tum stream'ler oynatilir veya Turkce konusur iddiasi yok.
- Yeni commitin Actions sonucu henuz dogrulanmadi. Ana IBO, YEDEKLER ve favoriler korunuyor. Belge kaynaklari, Codeberg genel kesif, #60 URL kurtarma, sifreli kalici arsiv ve 2000 test kanali acik.


## 2026-10-30 BELGE ARAMASI VE BEST M3U KAYNAGI
- Scribd/SlideShare/Internet Archive icin web arastirmasi yapildi; SlideShare'deki IPTV belgelerinin bir kismi kurulum rehberi veya iptv-org liste kopyasi. Belgeyi dogrudan M3U endpoint'i gibi `sources.json` icine EKLEME; baglanti ve lisans incelemesi yapmadan URL cikarma.
- Dearbulut `PLAYLISTS.md` best/online/index listelerini belgeliyor; `best.m3u` discovery-only olarak `v2/config/sources.json` dosyasina eklendi, commit `7137b87fb24c8d3da282a817117e9786c409c23c`. Bu listedeki adaylarin video decode testi yeni run icin henuz dogrulanmadi.
- Kullanici toplu test ve arama istiyor. Yeni commit workflow push tetikleyebilir ama gercek run sonucunu API kaniti olmadan YESIL yazma. Yeni testler, kalici sifreli arsiv, #60 kurtarma, 2000 YEDEKLER islemi tamamlanmadi. Ana playlist ve favorilere dokunulmadi.


## 2026-10-30 ONUR EROZ DOGRUDAN M3U KAYNAKLARI
- Yayincinin kamuya acik sayfasinda 13.07.2026 guncelleme notuyla listelenen dort endpoint V2 discovery-only `v2/config/sources.json` icine eklendi: `/indirmeler/turk/index.m3u`, `/indirmeler/turk/all.m3u`, `/indirmeler/turk/karma-index.m3u`, `/indirmeler/dunya/index.m3u`. Commit `b99983d447a2f464b9e2a06597962185bb50eb2d`.
- Scribd'de Turk kanallari gecen belgeler tespit edildi, ancak belge sitelerinin tam M3U stream endpoint'i olmadigi ve kimi belgelerde kimlik bilgileri/abonelik akislari bulundugu goruldu. Scribd/SlideShare/Archive otomatik crawler kurulmus DEGIL; kaynaklari incelemeden veya kimlik bilgilerini yayinlamadan ayrica islemek gerekiyor.
- Yeni commitin Actions tarama/test sonucu henuz dogrulanmadi. Eklendi demek calisti demek degil. Ana IBO, YEDEKLER ve favoriler degismedi. Kalan kritik isler: yeni kaynak hatalarini denetle, GitLab/Codeberg belge aramasini tamamla, sifreli kalici arsiv ve restore, #60 URL kurtarma, 2000 test kanali.


## 2026-10-30 DUNYA/DİASPORA KANAL ADAYI FILTRESI
- `v2/discover.py` dunya ve dinamik kaynaklardaki Azerbaijani/Azeri/Azerbaijan/Azərbaycan etiketlerini aday kabul edecek sekilde genisletildi: `3d21b7e`.
- Ek kontrol sirasinda `TRT Turk` gibi dunya kaynaklarinda adinda sadece `TRT` veya `Turk/Turk` bulunan adaylarin elenebildigi goruldu; bu adlandirmalar da eklendi: `669f6310`.
- Sentetik regex kontrolunde Azerbaijani TV, Azərbaycan TV, Azeri live ve Turkish diaspora eslesti; English TV eslesmedi. Bu YALNIZCA filtre birim kontroludur; GitHub Actions'in 32 shard playback testi veya gercek kanal taramasi degildir.
- Kullanici toplu test istiyor; yeni commitlere ait Actions sonucunu dogrulamadan YESIL denemez. Kaynaklarin calisirligi, #60 kurtarma, belge crawler, kalici sifreli arsiv ve YEDEKLER 2000 hala acik. Korunan IBO playlisti degismedi.


## 2026-10-30 KULLANICI KARARI: TARAMA EN SON, IBO 2000+2000
- Kullanici yeni kanal taramasinin altyapi, eksik kaynaklar, offline testler, guvenli kalici arsiv ve restore hazir olmadan BASLATILMAMASINI istedi.
- Birlesik `.github/workflows/v2-turkish-stream-review.yml` otomatik `push` tetikleyicisi kaldirildi; `workflow_dispatch` manuel tetikleyicisi korundu. Commit `3645070a1e4905c6e37e09f3118a4de05a13935e`. Bu yeni push-tetikli scan olusmasini engeller; daha once kuyruga girmis/calismakta olan run'lari iptal ettigi anlamina gelmez. Diger workflow tetikleyicileri ayri denetlenmeli.
- Sira: (1) eksik kesif kaynaklari ve crawler kurulumlari, (2) kod/guvenlik ve offline testler, (3) erisim kontrollu sifreli kalici URL arsivi ve restore testi, (4) tam hazirlik denetimi, (5) kullanici talimatiyla TEK kapsamli tarama, (6) kalici arsiv + dedup + playback/dil siniflandirma, (7) mevcut YEDEKLER bolumune iki orijinali koruyarak 2000+2000 IBO test batchleri; her batch icin kullanici kararlari kalici tutulacak. Test kanallarini erken ekleme. Ana playlist, favoriler, EPG, logolar, yedekler korunacak.
- Son degisikliklerden sonra kanal taramasi sonucu veya yeni Actions YESIL iddiasi YOK. Hazirlik boyunca `discover.py` ve tam playback workflow'u calistirma.


## KALICI ANA IS SIRASI — TARAMA EN SON / IBO 2000+2000 (2026-10-30)
Bu bolum onceki tum devir notlariyla birlikte uygulanacak; tamamlandi isaretleri yalniz kanitli test/commit ile degistirilecek. SADECE Madsc55/MADSC55-TV-V2. Eski repo yasak.

### FAZ 0 — KORUMA VE DURUM ENVANTERI [ACIK]
- Tum V2 Actions workflow tetikleyicilerini ve kuyruktaki/calisan isleri denetle; tarama yapan push/schedule tetikleyicilerini kapat, halihazirda baslamis isleri otomatik durduruldu sanma. Birlesik workflow push kapatildi (3645070a); digerleri denetlenecek.
- Koruma sabiti: MADSC55_TV_IBO_CALISANLAR_TEST.m3u8 840 kanal, 13 kategori, blob 4b1c3cea4b5107a425abab60f62d41f9f81e05a7; YEDEKLER'in orijinal TRT 1 1440P QHD ve DHA CANLI 720P HD; YENILER/FAVORILER/cihaz favorileri/EPG/logo/sira ve yedekler. Kullanici onayli batch asamasina kadar hicbirine dokunma.
- DEVAM_NOTU, mevcut config, raporlar, #60/#74 farklari, #82-#85 CI kanitlari ve workflow esdegerliklerini tek kontrol listesinde uzlastir.

### FAZ 1 — KANAL ARAMASI YAPMADAN KESIF ALTYAPISI [ACIK]
- M3U kaynaklarinin endpoint, format, ulasim ve dedup testlerini mock/offline fixture ile yap; gercek kanal taramasi YOK. Mevcut 32 config girdisi icin source-id/URL/scope ve mirror cakismalarini denetle; eklenen TURKTV, GitLab mirror, Dearbulut best/index, Onur Eroz dort liste dahil.
- Scribd, SlideShare, Internet Archive icin kamuya acik belgelerden yasal/erisebilir M3U URL referansi kesfi; belgeyi playlist sanma, abonelik/paywall/credential/token toplama ve sizdirma yok; rate limit ve provenance.
- GitLab, Codeberg ve uygun diger kod barindiricilarinda genel TR/AZ/diaspora repo/dosya kesfi; GitHub/Gist 320 sinirli kesifin kaynak kapsamini ve kaynak kaybini test et.
- Resmi kanal siteleri, canli TV sayfalari, YouTube Turkce canli, Azerbaycan/Azerice, yurtdisi Turk kanallari, Gunes TV/Rec TV/Gopik TV icin ayrik adaptorler; IBO uyumlu dogrudan stream ile sayfa URL'sini ayir.
- #60 regresyonu: iptv-org 11204->9, Efeisot 4931->247, YOUSEFX13 1854->0, Free-TV 1347->5 vb. Kaynak, filtre, boyut, sira, parser ve kapsam kaybi icin offline regresyon fixture'lari ekle; yeni kaynaklari dogrudan IBO'ya yazma.

### FAZ 2 — GUVENLIK, KALICI ARSIV VE TEST ALTYAPISI [ACIK]
- Kaynak hatalarinda fail-closed fakat hangi kaynagin neden eksik oldugunu acik raporla; retry/backoff, boyut siniri, timeout, duplicate ve idempotency kontrolleri. Bozuk kaynagi sessizce basarili sayma.
- Private tam stream URL + source_ids + ilk/son gorulme + test/karar gecmisi icin erisim kontrollu sifreli KALICI arsiv tasarla/kur; GitHub public raporlara token/URL sizdirma; 1 gunluk Actions artifact arsiv DEGIL.
- Restore testi, butunluk hashleri, versiyonlama, kaynak izlenebilirligi, kismi tarama durumu, kayip kaynak raporu, 2000'lik batch checkpoint ve karar defteri ekle. Guvenli depolama erisimi yoksa taramayi baslatma; eksigi acik tut.
- Tum parser, discovery adaptor, kimlik/provenance, dil/ulke ayrimi, kalite/EPG/logo, playlist invariants, backup ve Actions artifact aktarimi icin mock/offline testleri tamamla. 32 playback shard ve review birlestirme mantigini sentetik veriyle dogrula; agdan gercek kanal arama YOK.
- Eski workflow davranissal esdegerlikleri ve besli sistem K2/K5 dahil tum onceki eksikleri kontrol et; kanitsiz kapatma, PR #71/main merge veya eski repo degisikligi YOK.

### FAZ 3 — TARAMA ONCESI KABUL KAPISI [ACIK]
- Kaynak kapsami ve yeni adaptor testleri, CI, koruma hashleri, arşiv/restore, kapasite ve guvenlik raporu YESIL olmadan tarama baslatma. Sadece bu faz bittiginde kullanici talimatiyla tek kapsamli tarama icin workflow_dispatch.

### FAZ 4 — EN SON TOPLU KANAL ARAMASI VE DOGRULAMA [BEKLEMEDE]
- Dunya capi Turkce ve Azerice yayin aramasi; GitHub/GitLab/Codeberg/M3U/belge referanslari/resmi siteler/YouTube/canli TV kaynaklari. URL/provenance'yi kalici arsive al, kaynak hatalarini ayri goster.
- #60 27047 URL, #74 13593 URL, ortak 13179, #60'a ozel 13868, #74'e ozel 414; 4955 gecmiste calisan ama yeni taramada olmayan hash. Hash'ten URL geri uretilemez; kaynaklardan yeniden edin. Eski/yeni farkini raporla, aday sayisini calisan kanal sayisi diye sunma.
- Playback/ffprobe, tekrar, turkce/azerice/yabanci/kararsiz, ulke, kaynak, kalite, stabilite, EPG/logo ve manuel karar kuyrugunu test edip arsivle. Kanitsiz 'calisiyor' deme.

### FAZ 5 — IBO PLAYER TESTI: 2000 + 2000 + ... [BEKLEMEDE]
- Arsiv, restore, test sonucu ve backup kanitindan SONRA mevcut YEDEKLER bolumune 2000 adaylik ilk parti; iki orijinal YEDEKLER kanalini koru. Ayrı playlist yok. Kullanici IBO cihaz testini yapacak.
- Sonuclari CALISAN_TURKCE / CALISMIYOR / YABANCI_DIL / KARARSIZ / HENUZ_TEST_EDILMEDI, ulke ve kaynakla kalici kaydet. Onceki test edilenleri kaybetme, sonraki partide tekrar sunma.
- Ilk 2000 sonucu ve geri alma/koruma kontrolunden sonra ikinci 2000, sonra ayni kuralla sonraki 2000'ler. Kullanici onayli YEDEKLER degisimi disinda ana listeyi/favorileri/EPG'yi degistirme.

### DURUM KURALI
- [ACIK]/[BEKLEMEDE] maddeleri bitmis sayilmaz. Yeni istegi uygun faza ekle, eski maddeyi silme. Her kod degisikligi icin commit, offline test kaniti ve kalan engeli yaz. Kanal taramasini faz 3 kabulunden once baslatma.


## 2026-10-30 FAZ 0/2 UYGULAMA: TARAMA KILIDI OFFLINE REGRESYON
- `v2/test_unified_safety_contract.py` icine birlesik taramanin sadece `workflow_dispatch` ile baslatilmasi ve `push`/`schedule` tetikleyicilerinin olmamasi regresyon kontrolleri eklendi.
- 32 kaynagin URL/id benzersizligi, HTTPS zorunlulugu, izinli scope ve yeni TURKTV/Onur Eroz/Dearbulut kaynaklarinin kaybolmama kontrolleri eklendi. Commit `ef0ad7e396a348dd2d18148445575d2404ed51b6`.
- Bu sadece kod degisikligidir: yeni Actions sonucu ve offline test calisma sonucu henuz dogrulanmadi. Gercek kaynak fetch, discover.py, playback veya kanal aramasi BASLATILMADI. Diger workflow tetikleyicilerinin denetimi ve kalici arsiv acik.


## 2026-10-31 KESIF TOPLU UYGULAMA / TEST KANITI
- V2 discover.py: dunya kaynagi metadatasinda Turkey kabulü ve bozuk dinamik kaynak envanterini sessizce atlamama: commit f579f29bf812f66dd4b04eb9b9a350086450cb36.
- v2/test_discovery_offline_regressions.py: 5 adet agsiz davranis testi: Turkey/TRT/AZ/world filtresi, AZ ulke adayligi, iki kaynaktan URL dedup ve source_ids, mevcut IBO URL haric tutma, EXTINF/EXTVLCOPT ayrıştırma. Commit 7a3ee60204710a280711fcfaddd183421b82d10c.
- v2/test_unified_safety_contract.py yeni test dosyasini tarama oncesi cagiriyor. Commit 30e52852559868002bf7689617bae0866e1e60e5.
- Yerel izole Python test calismasi: 5 test / 5 PASS (2026-10-31). GitHub dosyasindaki ilgili discover.py fonksiyonlari ayni icerikle yerelde calistirildi; BU tum repo veya Actions CI basarisi degildir.
- ACIK: tum workflow trigger audit, GitHub CI gercek sonuc, GitLab/Codeberg/genel web/belge/resmi site kesif adaptörleri, #60 regresyon kapsamı, sifreli kalici URL arsivi ve restore, toplu test altyapisi. Kullanici karari: bunlar tamamlanmadan GERCEK KANAL TARAMASI YOK; IBO playlistine dokunma.


## 2026-10-31 GITHUB ISLERI SIRALI UYGULAMA PLANI
1. Workflow ve Actions envanteri: tum V2 tetikleyicileri, bekleyen/calisan/basarisiz runlar, artifact hatalari ve olasi tarama tetiklemeleri; kanitsiz tamamlandi deme.
2. Koruma kapisi: 840 kanalli ana IBO playlist hash'i, 13 kategori, YEDEKLER iki orijinal kanal, YENILER, FAVORILER, EPG, logo, yedek ve geri alma testi.
3. Eski workflow davranissal esdegerligi ve besli sistem: K2/K5 dahil kalan farklar, PR #71'i merge etme, eski repoya dokunma.
4. Kaynak kesif altyapisi: GitHub/Gist, GitLab, Codeberg, Scribd, SlideShare, Internet Archive, resmi yayin siteleri, canli TV, YouTube, Turkce diaspora, AZ, Gunes TV/Rec TV/Gopik TV; tum adaptorleri offline fixture ile dogrula.
5. #60/#74 kaynak kaybi regresyonu: kabul filtresi, parser, limit, scope, provenance ve kaynak kaybi raporlarini test et.
6. Kalici erisim kontrollu sifreli URL arsivi: yedek, hash, restore, 2000'lik test karar defteri; restore kaniti olmadan tarama YOK.
7. Tum cevrimdisi testler ve Actions CI: hata varsa duzelt, tekrar test et, yesil kanitlari not et. Hazirlik CI ile gercek taramayi ayir.
8. SADECE tum kapilar gecildikten sonra kullanici onayiyla manuel tek kapsamli tarama, sonra IBO YEDEKLER 2000+2000.
Calisma kurali: bir asama kanitli yesil olmadan sonraki agir isi baslatma; tamamlanan commit/run/test kimliklerini buraya ekle. Ana IBO playlistine ve YEDEKLER'e tarama oncesi dokunma.


## 2026-10-31 GITHUB ISSUE SIRALI IS KUYRUGU
- #1 Actions tetikleyici ve run envanteri
- #2 Ana IBO playlist ve YEDEKLER koruma
- #3 K2/K5 besli sistem ve eski workflow davranis esdegerligi
- #4 TR/AZ dunya kesif adaptorleri
- #5 #60/#74 kaynak kaybi regresyonu
- #6 Sifreli kalici URL arsivi ve restore
- #7 Offline testler ve Actions kabul kapisi
- #8 En son manuel kapsamli tarama ve 2000'lik IBO partileri
Tum gorevler ACIK. Bir is kanitli bitmeden sonraki agir is baslatilmaz. GitHub issue olusturmak Actions testi baslatmaz; otomatik gece calismasi taahhudu yoktur. Ana IBO playlistine dokunma.


## 2026-10-31 OTOMATIK SIRALI ACTIONS HAZIRLIK TESTI
- .github/workflows/v2-ordered-preflight.yml olusturuldu: commit 9f5e525aadc554e2e2067740befc528911846158.
- Push main (v2/** degisikligi) ve workflow_dispatch ile tetiklenir. Sirali needs zinciri: compile -> protect -> discovery-tests -> safety. Onceki is basarisizsa sonraki calismaz. Sadece offline testler; GERCEK KANAL TARAMASI YOK.
- GitHub Issues #1-#8 hala uygulama backlog'udur: Actions bu issue'lari otomatik kodlayip kapatmaz. Diger adaptör, arsiv ve restore kodlari henuz tamamlanmadi.
- Yeni commit icin combined statuses bos dondu; Actions sonucu PASS diye onaylanmadi. Sonuc Actions ekranindan teyit edilecek.


## 2026-10-31 GECE OTOMATIK OFFLINE TESTLER
- v2-ordered-preflight.yml icin her gun 03:17 UTC schedule eklendi, commit 1905fbcd279e07b5d02eee58d976c83a6e0e7e7b. Push ve manuel tetikleme de korunur.
- Zincir compile -> protect -> discovery-tests -> safety; onceki job basarisizsa sonraki baslamaz. Kanal kesfi/playback yoktur.
- Bu sadece offline hazirlik test otomasyonudur; Issues #1-#8 kod islerini kendi kendine tamamlamaz. GitHub Actions run PASS sonucu henuz dogrulanmadi.


## 2026-10-31 TOPLU GUVENLI TARAMA KAPISI UYGULAMASI
- 39788e8: v2/archive_acceptance_gate.py; sifreli kalici arsiv geri yukleme onayi ve kaniti olmadan network kesif baslamaz.
- 6c76bbf: birlesik tarama workflow'unda GitHub kaynak kesfinden ONCE arsiv kabul kontrolu.
- 047c3cc: 4 cevrimdisi kabul kapisi senaryosu.
- d366741: bu testler sirali gece preflight zincirine eklendi.
- 4c38bdd: unified safety contract, arsiv kapisinin kesiften once oldugunu ve preflight testini dogrular.
- Bu kod degisiklikleri Actions PASS kaniti degildir. Arsiv saklama/sifreleme/gercek restore altyapisi henuz tamamlanmadi; onay degiskenleri ayarlanmadi. Gercek tarama yapilmadi, ana IBO playlisti degismedi.


## 2026-10-31 ARSIV GERI YUKLEME BUTUNLUK DUZELTMESI
- Commit 5e829870e30d7c2035e8f9a05923fbc913451e79: kabul kapisi artik restore dosyasinin varligini ve SHA256 digestini gercek byte'lar uzerinden denetliyor; yalnizca JSON boolean alanlarina guvenmiyor.
- Commit 977efb312fc17f80bfbe2031fcb4c421c0597dc3: offline testler gercek dosya, eksik dosya ve checksum uyusmazligi senaryolarini kapsiyor.
- Kod commitleri Actions PASS kaniti degildir. Kalici sifreli depo ve gercek backup/restore uygulamasi halen ACIK; gercek tarama YOK. Ana IBO playlistine dokunulmadi.


## 2026-10-31 YENI SOHBET DEVIR KAYDI — KANAL KESIF ONCELIKLI
- YALNIZCA Madsc55/MADSC55-TV-V2. Eski madsc-tv deposuna dokunma. Ana IBO playlisti (son bilinen 840 kanal), YEDEKLER'in 2 orijinal kanali, YENILER, FAVORILER, cihaz favorileri, EPG, logo ve yedekler korunacak; PR #71 merge edilmez.
- Kullanicinin asil hedefi: 20 kaynak grubunu ve 10 kesif motoru ozelligini TOPLU uygulamak; surekli kucuk test/plan commitleriyle oyalanmamak. Kaynak gruplari: TR M3U/M3U8; IPTV-org world/TR/AZ/tur/aze; Free-TV; GitHub/Gist; genel GitLab; Codeberg/diger hostlar; Scribd; SlideShare; Internet Archive; resmi TV siteleri; canli TV portallari; YouTube live; Azerbaycan; Avrupa Turk diaspora; dunya Turkce; Gunes TV/Rec TV/Gopik TV; TURKTV; Dearbulut; Onur Eroz; #60 kayip aday kurtarma. Motor: otomatik kaynak kesfi, provenance, gelismis parser, kaynak kaybi, dedup, dil/ulke, web sayfasi vs direct stream, sifreli kalici arsiv, eski-yeni karsilastirma, kaynak hata toleransi.
- 32 yapilandirilmis kaynak var, calisirliklari ve yeni kaynaklarla 32 shard playback dogrulanmadi. 4.955 eski calisan aday hash'i var, URL'ler kaynaklardan tekrar edinilmeli. Tarama ancak gercek sifreli kalici arsiv ve restore kabulunden sonra; ardindan 2000'lik IBO test partileri, kullanici onayi ile mevcut YEDEKLER'de.
- Son kod: 5e829870e30d7c2035e8f9a05923fbc913451e79 arşiv kabul kapisinda gercek restore dosyasi SHA256 kontrolu; 977efb312fc17f80bfbe2031fcb4c421c0597dc3 offline testleri yeni kanita uyarladi. GitHub Actions ordered-preflight #9 (run 41186910011) FAILURE discovery-tests; ardindan #10 (run 41186924198) SUCCESS, GitHub API ile dogrulandi. #9 tekrar calistirilmasin. #10: https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/41186924198
- Onceki commitler: archive gate 39788e8; workflow gate 6c76bbf; tests 047c3cc; ordered CI d366741; safety assertion 4c38bdd; DEVAM_NOTU guncellemesi e25b625. Ordered preflight compile -> protect -> discovery-tests -> safety, gecelik schedule. Bu CI PASS yalnizca offline testleri kapsar, gercek tarama degil.
- SONRAKI ASIL IS: GitLab/Codeberg/Archive/belge platformlari/resmi TV/YouTube/diaspora kaynak adaptörlerini topluca KODLA, offline toplu test et; #60/#74 kaynak kaybi regression; gercek sifreli arsiv ve restore; acceptance gate; tek kapsamli tarama. Kullanici tekrar plan istemiyor, dogrudan kod/tespit ve toplu tamamlanma istiyor.
- Yeni sohbet basinda bu dosyanin son kaydini oku; GitHub Actions'in en son sonucunu denetle; eski repo veya canli IBO listesini degistirme.


## 31 Ekim 2026 — Kaynak envanteri çevrimdışı kabul kapısı
- `v2/test_source_inventory_contract.py` eklendi (`319b881`): keşif-only politika, benzersiz ID/URL, HTTPS/kimlik bilgisi kontrolü, çekirdek IPTV-org/Free-TV/Dearbulut/TURKTV/Onur Eröz kaynakları ve ülke-dil kanıtı ayrımı için çevrimdışı testler.
- `.github/workflows/v2-ordered-preflight.yml` discovery-tests aşamasına yeni test eklendi (`6f3aa30`); push sonrası Actions otomatik sıraya girer. Bu not yazılırken yeni run sonucu henüz doğrulanmadı.
- Ana playlist, YEDEKLER ve eski repo değiştirilmedi; gerçek ağ taraması başlatılmadı.
- Açık işler: 20 kaynak grubunun eksik adaptörleri; 10 keşif özelliğinin kapsamlı kabulü; gerçek kalıcı şifreli arşiv/geri yükleme; yeni Actions sonucunun kontrolü. Test eklemek bunları tamamlamaz.


## 31 Ekim 2026 — Kaynak kaybı denetimi CI entegrasyonu
- `v2/source_loss_audit.py` (`60d9304`): iki kaynak audit raporunu karşılaştıran salt-okunur CLI; SOURCE_MISSING, FETCH_FAILED, SOURCE_DROP durumları, varsayılan %50 düşüş eşiği; kritik düşüşte çıkış kodu 2.
- `v2/test_source_loss_audit.py` (`28a91a8`): #60→#74 örneği IPTV-org/Free-TV düşüşleri, eksik/hatalı kaynak, normal değişim, yinelenen ID ve eşik kontrolü çevrimdışı fixture testleri.
- `.github/workflows/v2-ordered-preflight.yml` (`d4ca6f7`) discovery-tests içine yeni testi sıraya aldı. Push tetiklemeli CI sonucu henüz okunmadı; başarılı iddiası yok.
- Bu araç otomatik gerçek kaynak taraması, eski URL kurtarma veya şifreli arşiv yerine geçmez. Ana playlist/YEDEKLER/eskidepo korunmuştur.


## 31 Ekim 2026 — Kaynak sayısı bozuk verisi regresyon düzeltmesi
- `v2/source_loss_audit.py` (`ec1814d`): eski taramadaki negatif/boolean/bozuk kaynak sayılarını kaynak kaybolsa bile karşılaştırmadan önce reddeder; güncel sayı da tam integer olmalıdır.
- `v2/test_source_loss_audit.py` (`d390eb6`): negatif eski sayı ve boolean yeni sayı için iki regresyon fixture eklendi.
- Testler zaten sıralı `v2-ordered-preflight.yml` içindeki discovery-tests aşamasına bağlıdır. Yeni CI sonucu henüz bağımsız doğrulanmadı; başarılı olarak sunma.
- Kalan büyük işler: kaynak adaptörlerinin tamamlanması, şifreli kalıcı gerçek URL arşivi ve geri yükleme, tüm Actions sonuçlarının kontrolü, tek izinli kapsamlı tarama. Playlist ve eski repo değiştirilmedi.


## 31 Ekim 2026 — Keşif motoruna önceki tarama kaynak kaybı raporu
- `v2/discover.py` (`506c303`): isteğe bağlı `--previous-report <onceki-candidates.json>` argümanı; önceki `source_audit` ile yeni audit karşılaştırılır, yeni `candidates.json` içinde `source_loss_audit` ve görünür uyarı üretilir. Salt-okunur karşılaştırmadır; playlist'e dokunmaz, gerçek tarama başlatmaz.
- `v2/test_discovery_offline_regressions.py` (`be569bf`): bu entegrasyonun kodda korunması için çevrimdışı regresyon denetimi; mevcut ordered-preflight discovery-tests adımına bağlı.
- Yeni GitHub Actions çalışmasının tamamlanma sonucu bu oturumda henüz doğrulanamadı; 'testler geçti' iddiası yok. Hâlâ eksik: belge platformları/genel kod hostları adaptörleri, şifreli kalıcı arşiv/restore ve tam kaynak kapsamı.


## 31 Ekim 2026 — Keşif CLI yanlış başarı / yanlış kayıp güvenlik düzeltmesi
- `v2/discover.py` (`e3ad12b`): `--offline --snapshot-output` ve `--offline --previous-report` kombinasyonları reddedilir; negatif `--limit` reddedilir; hiçbir kaynak başarıyla yüklenmediğinde snapshot çıkışı kapalıdır. Amaç boş test çıktısını gerçek kanal taraması ya da kaynak kaybı gibi göstermemektir.
- `v2/test_discovery_offline_regressions.py` (`f0bf096`): üç geçersiz CLI kombinasyonu için çevrimdışı fail-closed testleri. Zaten ordered-preflight discovery-tests aşamasına bağlı.
- Bu ortamda GitHub Actions run sonuçlarını doğrulayacak listeleme/dispatch aracı bulunamadı; container üzerinden GitHub erişimi de DNS nedeniyle başarısız. Testlerin gerçekten geçtiği iddia edilmiyor.
- Eksik adaptörler, şifreli kalıcı URL arşivi, gerçek restore testi ve kapsamlı tarama hâlâ tamamlanmadı. Ana playlist, YEDEKLER ve eski depo değiştirilmedi.


## 1 Kasım 2026 — doğrulanmış durum ve sıralı teslim planı
- Bu bölüm önceki 27 Ekim kayıtlarının **yerine geçen güncel durumdur**; önceki 1047 kanal / 2 YEDEKLER sayımı artık güncel değildir.
- V2 playlisti doğrudan okundu: **2840 kayıt**, **2002 YEDEKLER**, **838 diğer kategori kaydı**. Playlist içindeki 424 URL tekrarı farklı kategorilerdeki kasıtlı yayın tekrarlarını da kapsar; bütün listeyi benzersiz URL şartına bağlamak yanlıştır.
- YEDEKLER dışında hiçbir kategorinin sırası değiştirilmeyecek; yalnız YEDEKLER alfabetik olacak. İBO cihaz testi kullanıcıya aittir.
- Playlist güvenlik testindeki yanlış URL-tekillik koşulu ve ardından oluşan literal \\n sözdizimi hatası düzeltildi (93bea96, 8ef6483). Tarayıcıya YEDEKLER'e yeni kayıt eklenince yalnız bu kategoriyi yeniden sıralama eklendi (c222fe1). **Bu değişiklikler için yeni Actions başarısı henüz teyit edilmedi.**
- Geçmişteki Actions run 41189283457 içinde compile, protect, discovery-tests, safety işleri başarılıydı; **eski başarılı çalışma yeni commit'leri doğrulamaz**.
- YEDEKLER logoları tamamlanmadı; adayların gerçek IBO oynatımı henüz kullanıcı tarafından doğrulanmadı. Kaynak kapsamı ve eski kanalların kurtarılması tamamlandı denemez.

### Sıralı işler ve bitiş ölçütleri
1. **CI ve güvenlik:** Güncel main üzerinde derleme, playlist invariants, keşif ve güvenlik testlerini yeşil doğrula; orijinal 838 kaydı, iki ilk YEDEKLER kaydını ve tüm URL'leri koruyan değişmezleri güçlendir. Kırmızı job loglarını incelemeden tamamlandı deme.
2. **Kaynak envanteri:** v2/config/sources.json ile tüm keşif adaptörlerini denetle; Türkçe M3U/M3U8, IPTV-org, Free-TV, GitHub/Gist, GitLab, Codeberg, canlı TV siteleri, resmî yayınlar, YouTube, Azerbaycan ve diaspora kapsamını kaynak bazında raporla. Güneş TV, Rec TV, Gopik TV ve TURKTV/Dearbulut/Onur Eroz'u ayrıca doğrula.
3. **Kurtarma ve kayıp kontrolü:** #60 ve sonraki taramaları kaynak/URL bazında karşılaştır; kaybolan yayınları yeniden keşfet, her kaynağın ani düşüşünü raporla. Eksik URL'leri uydurma.
4. **Kalıcı arşiv ve gerçek tarama:** aday URL, kaynak, tarih, sınıflandırma ve test kanıtını kayıpsız sakla; geri yükleme ve canlı manifest/video testlerini doğrula. HTTP erişimi IBO cihaz testi değildir.
5. **Logolar ve sınıflandırma:** yalnız kanıtlı logo eşleştirmeleri; Türkçe/Azerice, ülke, yeni/mevcut, çalışan/belirsiz/çalışmayan etiketleri; farklı çalışan alternatif URL'leri koru.
6. **Toplu rapor ve kullanıcı testi:** kaynak bazında aday, doğrulanan, kaybolan ve yeni sayıları; kullanıcıya 2000'lik YEDEKLER partileri. Kullanıcı onayı olmadan ana İBO playlistini değiştirme.
- **Tamamlanma durumu:** Bu planın hiçbir aşaması güncel main üzerinde uçtan uca doğrulanmış olarak işaretlenmedi. Kod değişikliği ile başarılı çalışma kanıtı ayrı tutulacak.


## 2026-11-01 — CI gerçek çelişki düzeltmeleri (doğrulama bekliyor)
- Main playlist blob SHA `39259e7e8a16b47141ae17ac1d471eb695d8a50f`; önceki birleşik workflow `4b1c3...` sabitini kontrol ederek güncel playlisti yanlış reddediyordu. Workflow üç kontrolünde güncel blob SHA'ya geçildi: commit `696898c`.
- `v2-ordered-preflight.yml` içindeki beş keşif testinin `continue-on-error: true` ayarı kaldırıldı; hatalı testler artık CI'yi kıracak: commit `5c84046`.
- `v2/test_unified_safety_contract.py` güncel playlist SHA ve sıkı preflight koşuluna uyarlandı: commit `375e30a`.
- Eski run `41189283457` dört job SUCCESS idi fakat bu commitleri kapsamaz. Yeni main Actions sonuçları henüz doğrulanmadı; tamamlandı/yeşil iddiası yoktur.
- Playlist, YEDEKLER, YENİLER, FAVORİLER, cihaz favorileri, EPG ve eski depo değiştirilmedi. Sonraki adım: güncel CI job sonuçları ve başarısızsa logları; sonra kalan kod hatalarını düzelt.


## 2026-11-01 — #307 compile SyntaxError düzeltmesi
- Kullanıcının #307 compile logu: `v2/test_unified_safety_contract.py` satır 42, `SyntaxError: unexpected character after line continuation character`.
- Neden: önceki committe tek satır içine literal `\\nassert` yazılmıştı. Gerçek satır sonu ile değiştirildi; commit `67de3b8`.
- Yeni Actions PASS henüz görülmedi; compile/protect/discovery-tests/safety sonucun kontrolü sıradaki iş. Ana playlist ve YEDEKLER değiştirilmedi.


## 2026-11-01 — Logo Backup #5 push çakışması
- Kullanıcının paylaştığı #5 `backup` logunda `git push` `main -> main (fetch first)` nedeniyle exit 1; indirme adımı değil, eşzamanlı main ilerlemesi kaynaklı non-fast-forward reddi.
- `.github/workflows/v2-logo-backup.yml` commit `c83dd91`: logo commitinden sonra `git fetch origin main`, `git rebase origin/main`, `git push origin HEAD:main`; yarış halinde en fazla 5 güvenli deneme. Rebase çakışmasında abort ve kırmızı sonuç, asla force push yok.
- #5 eski run başarılı hale gelmez; sonraki logo backup run sonucunu ayrıca doğrulamak gerekir. Bu değişiklik mevcut playlist/YEDEKLER/cihaz favorilerini değiştirmez.


## 2026-11-01 — YEDEKLER Türk kanalları önceliği
- Ana playlist commit `4c8ebc4`: mevcut 2840 kaydın hiçbiri silinmeden 838 diğer kategori sırası korunarak, 2002 YEDEKLER içinde TRT 1 1440P QHD ve DHA CANLI 720P HD ilk iki sırada bırakıldı; adı açıkça Türkiye/TRT/Kanal 7/Kanal Avrupa/Show TV olan 14 kayıt hemen sonrasına alındı. Kalanlar sıralandı; başka ülkelerdeki ATV gibi belirsiz adlar Türk kabul edilmedi.
- Playlist yeni blob SHA `c6cda4d6e4d31fbcd46971b830ed55d474923ed8`; frozen SHA workflow ve safety sözleşmesinde güncellendi (`822995e`, `90b34dc`).
- Gelecekteki tarayıcı eklemeleri aynı Türkçe önceliği korusun diye `v2/real_ibo_scan.py` ve `v2/test_playlist_invariants.py` güncellendi (`41e8779`, `b9bb62f`), GEO-BLOCKED ad yazımı düzeltildi (`b83844b`, `756f0a5`).
- YEDEKLER içinde 18 kayıtta `tvg-logo` eksik: 30A TV Classic Movies, 6 Wise TV, Afra Film, America Paraguay, Arax TV, Arko TV, Armenia Premium, Arvan TV, Cafe Film, Canada One, CC-TV, Chosen TV English, DanceTV Algorhythm, Dej TV, Dove Channel, Dr G Medical Examiner, DreamWorks Channel Latin America, Grand Cinema. Orijinal logoları henüz kanıtlı bulunmadığından yanlış logo atanmadı. `v2/mirror_logos.py` sadece zaten tanımlı logo URL'lerini indiriyor; eksik 18 logo keşfi yapmıyor.
- Bu commitler için Actions yeşil sonucu henüz doğrulanmadı. İBO cihaz testi kullanıcıda.


## 2026-11-01 — #313/#314 compile ve playlist safety sözdizimi onarımı
- Kullanıcının #313 ve #314 ekran görüntüleri: `v2/test_playlist_invariants.py` satır 10, `SyntaxError: closing parenthesis ']' does not match opening parenthesis '('`. `v2/real_ibo_scan.py` içindeki aynı öncelik tuple'ında da aynı yazım yanlışı vardı.
- `v2/test_playlist_invariants.py` düzeltildi: `bd469d3`; `v2/real_ibo_scan.py` düzeltildi: `8e105e7`. Her iki dosyanın GitHub'daki son içeriği tekrar okunarak tuple kapanışı `)` doğrulandı.
- Playlist değiştirilmedi. 2002 YEDEKLER'in ilk iki kaydı TRT 1 ve DHA; sonraki 14 Türk yayın kaydı mevcut testin beklediği sıralamayla eşleşiyor. 838 diğer kayıt korunuyor.
- Yeni Actions PASS sonucu henüz görülmedi. Gelecek çalışma compile/protect/discovery-tests/safety aşamalarında ayrıca doğrulanmalı; hata varsa loguna göre onarılmalı.


## 2026-11-01 — Kanal keşfinde aday kaybını önleme
- `v2/real_ibo_scan.py` commit `5a66508`: kaynaklardan keşfedilen yeni adayların tamamı, HTTP/HLS kontrolü geçsin veya geçmesin, atomik olarak `v2/reports/ibo-candidate-inventory.jsonl` dosyasına yazılıyor. Kayıtlarda `http_hls_status` ve `ibo_device_tested: false` bulunuyor. Başarılı cihaz testi olarak sunulmuyor.
- Rapor artık aday envanteri konumunu ve HTTP/HLS doğrulanmamış/başarısız aday sayısını içeriyor. Kaynak erişim hataları mevcut raporda ayrıca tutuluyor.
- Ana playlist/YEDEKLER değişmedi. Bu adım yalnızca sonraki taramalar çalıştığında envanter üretir; henüz yeni gerçek tarama veya Actions yeşil sonucu doğrulanmadı.


## 2026-11-01 — Güncel playlist ve YEDEKLER logo denetimi
- GitHub'dan doğrudan okunan güncel `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`: 4.840 EXTINF kaydı; 838 diğer gruplar, 4.002 YEDEKLER. TRT 1 ve DHA YEDEKLER'in ilk iki sırasında.
- YEDEKLER içinde `tvg-logo` eksik/boş olan 33 kayıt bulundu (önceki 18 sayısı güncel değil). Tam isimler ve boş tvg-id bilgileri `v2/reports/yedekler-missing-logos.json` dosyasına kaydedildi, son düzeltme commit `3b45e31`.
- Eksik logolar henüz bulunup eklenmedi; doğrulanmamış logo tahmini yapılmadı. Ana playlist değiştirilmedi.
- Önceki CI yeşil run 41189283457 geçmişe ait; son commitlerin CI durumu hâlâ doğrulanmalı.


## 2026-11-01 — Kaynak geçmişini kaybetmeden tekilleştirme
- `v2/real_ibo_scan.py` commit `621e9ec`: aynı yayın URL'si birden çok kaynakta görülürse tek aday olarak tutuluyor, ancak tüm `source_ids` korunuyor. `ibo-candidate-inventory.jsonl` kayıtları kaynak listesini taşıyor; rapora `multi_source_candidates` sayısı eklendi.
- Bu kod değişikliği gelecek gerçek taramalarda etkili olur; yeni tarama ve Actions sonucu henüz doğrulanmadı. Ana playlist ve YEDEKLER değiştirilmedi.


## 2026-11-01 — Aşama 1: dünya Türkçe/Azerice IPTV keşfi genişletmesi
- `v2/discover.py` commit `fc39048`: dünya listelerindeki Türkçe/Azerice metaveri ipuçları daha geniş yakalanıyor; dil doğrulaması yapılmış sayılmıyor.
- `v2/config/sources.json` commit `8df9eb3`: IPTV-org Amerika, Afrika ve Okyanusya bölgesel listeleri dünya/diaspora keşfine eklendi; kaynak sayısı 32'den 35'e çıktı. Erişilebilirlik ve gerçek tarama çıktıları henüz doğrulanmadı.
- Korunan playlist, YEDEKLER, YENİLER, FAVORİLER ve cihaz favorileri değiştirilmedi. CI sonuçları doğrulanmadan aşama tamamlandı denmeyecek.


## 2026-11-01 — Keşif modülü düzeltmesi ve regresyon testi
- `v2/discover.py` commit `b51662f`: dünya listesindeki TR/AZ metaveri düzenli ifadesinin çift kaçış hatası düzeltildi.
- `v2/test_discovery_metadata.py` commit `77c5627`: dünya kaynaklarında Türkçe/Azerice metaveri eşleşmeleri, ilgisiz aday reddi ve birden çok kaynağın korunması için çevrimdışı regresyon testleri eklendi.
- GitHub Actions çalıştırma sonucu bu kayıtta henüz doğrulanmadı. Ana playlist, YEDEKLER ve favoriler değiştirilmedi.


## 2026-11-01 — Zorunlu CI keşif regresyon kapısı
- `.github/workflows/v2-ordered-preflight.yml` commit `f03f0db`: `v2/test_discovery_metadata.py` artık `discovery-tests` işinde zorunlu olarak çalışır; başarısızlıkta `safety` aşamasına geçilmez.
- Kaynak kaybı denetimindeki mevcut `v2/source_loss_audit.py` ve `v2/test_source_loss_audit.py` incelendi; önceki kaynaklara göre %50'den fazla düşüş ve kayıp/başarısız kaynak raporlanıyor. Bu modülün gerçek tarama baz çizgisi ayrıca doğrulanmalı.
- GitHub Actions sonuçları bu kayıt anında doğrulanmış değildir. Ana playlist, YEDEKLER ve favoriler değiştirilmedi.


## 2026-11-01 — Kaynak kaybı korumasında hata durumunu zorunlu kılma
- `v2/discover.py` commit `d9fb64a`: `--previous-report` ile kıyaslama kaynak kaybı bulursa rapor diske yazıldıktan sonra süreç başarısız çıkış koduyla sonlandırılır; sessizce başarılı kabul edilmez.
- `v2/test_source_loss_audit.py` commit `613f939`: %50 eşik sınırında regresyon testi eklendi.
- Önceki rapor olmadan karşılaştırma yapılmaz; gerçek tarama ve CI sonucu henüz doğrulanmadı. Ana playlist ve YEDEKLER değiştirilmedi.


## 2026-11-01 — Kanal dili aday sınıflandırması
- `v2/discover.py` commit `6185125`: keşif adaylarına `language_hint` (`tr_candidate`, `az_candidate`, `unknown`) ve `language_verified: false` eklendi. Coğrafi/metaveri işareti ses dili doğrulaması olarak gösterilmez.
- `v2/test_discovery_metadata.py` commit `844227c`: bu sözleşme için regresyon testi eklendi; mevcut zorunlu preflight zincirinde çalışır.
- Bu değişiklikler yalnızca keşif raporunu etkiler; ana İBO playlisti, YEDEKLER ve favoriler değiştirilmedi. CI başarısı henüz doğrulanmadı.

<!-- 2026-11-01 source inventory validation: 14fc9a1, tests: 3df167a -->


## 2026-11-01 — Kaynak envanteri doğrulama kaydı
- Kaynak kimlikleri ve HTTPS adresleri taramadan önce doğrulanıyor (`14fc9a1`).
- Tekrarlanan veya hatalı kaynaklar için çevrimdışı testler eklendi (`3df167a`).
- GitHub yazma kontrolü başarılı (`944ca8d`).
- Ana playlist ve YEDEKLER değiştirilmedi; Actions sonuçları henüz doğrulanmadı.


## 2026-11-01 — Güvenlik kapısı ve yazma doğrulaması
- `v2/discover.py` commit `0954621`: kaynak kaybı denetimi özel oynatma snapshot dosyası yazılmadan önce çalışır.
- `v2/test_discovery_offline_regressions.py` commit `16912ab`: denetimin dosya yazımından önce bulunduğunu kontrol eden test eklendi.
- Devir notuna doğrudan yazma yeniden çalışıyor. Korunan playlist ve YEDEKLER değiştirilmedi.
- GitHub Actions çalışmasının sonucu henüz doğrulanmadı.


## 2026-11-01 — Şifreli arşiv ve ana playlist güvenliği
- `v2/secure_archive.py` commit `6d9d2fd`: AES-256-GCM ve scrypt tabanlı şifreli envanter yedeği; atomik dosya yazımı, fsync ve geri yükleme doğrulaması.
- `v2/test_secure_archive.py` commit `d1297a8`: şifre çözme, yanlış parola, değiştirilmiş arşiv ve disk geri yükleme testleri.
- `v2/real_ibo_scan.py` commit `7e47203`: `--append-live` ile ana playlistin değiştirilmesi reddedilir.
- `.github/workflows/v2-ordered-preflight.yml` commit `322d049`: arşiv bağımlılığı ve zorunlu test adımı.
- Yerel şifreleme testleri 3/3 geçti; GitHub CI sonucu ve gerçek kanal envanterinin harici kalıcı arşivi henüz doğrulanmadı. İBO paketleri ve gerçek video/ses testi tamamlandı olarak işaretlenmedi.


## 2026-11-01 — Gerçek AV doğrulaması ve tarama envanteri şifreleme
- `v2/stream_probe.py` commit `0d51513`, düzeltme `950599b`: ffprobe ile video ve ses codec'lerini gerçekten sorgulama; HTTP 200 başarı sayılmaz. Yerel sistem ffprobe kontrolü `-nostdin` seçeneğinin desteklenmediğini gösterdi, kaldırıldı.
- `v2/test_stream_probe.py` commit `436ddff`: URL, ses/video, yalnız video ve timeout regresyon testleri; yerel test 4/4 başarılı.
- `v2/real_ibo_scan.py` commit `37726c3`: IBO aday ihracı için gerçek video+ses codec doğrulaması zorunlu.
- `v2/real_ibo_scan.py` commit `a597217`: envanter geçici düz metinden AES-GCM şifreli .enc arşive aktarılır; parola yoksa tarama başlamaz. Kalıcı harici yedek ve gerçek kaynaklarla uçtan uca tarama henüz yapılmadı.
- `.github/workflows/v2-ordered-preflight.yml` commit `124461a`: AV testleri CI'ya eklendi. İlgili commit için GitHub Actions çalıştırması sorgusunda henüz sonuç yoktu.
- Ana İBO playlisti ve YEDEKLER korunuyor. #60 kurtarma ve gerçek 1000/2000 paketleri tamamlanmadı.


## 2026-11-01 — IBO paket çıktısı ve eksik kaynak güvenliği
- `v2/real_ibo_scan.py` commit `c503035`: doğrulanmış tüm adayları disk üzerinde ayrı M3U partlarına yazıp `written_parts` ile gerçek dosya yollarını raporlar; ilk partla sınırlı değildir.
- Commit `755a29c`: M3U satır sonu kaçışları düzeltildi.
- Commit `8de4c46`: kaynak erişim hatası varsa tarama raporu yazılır ancak eksik kaynaklı sonuçtan IBO paketleri dışa aktarılmaz.
- Gerçek tarama sonucu, video/ses raporu, #60 kurtarma ve 1000/2000'lik gerçek çıktı henüz doğrulanmadı. Ana playlist, YEDEKLER ve favoriler değiştirilmedi.


## 2026-11-01 17:43 — Şifreli envanterden aday geri kazanımı
- `v2/real_ibo_scan.py` commit `2734c37`: önceki şifreli envanterde bulunan, ana listede olmayan ve yeni taramada kaybolmuş URL'ler yeniden aday havuzuna alınır ve ağ/video/ses testinden geçirilir. `recovered_from_previous_encrypted_inventory` raporlanır.
- Bu işlev #60'daki yalnız kimliği bilinen 4.955 URL'yi adres olmadan geri getiremez. Gerçek internet taraması bu ortamda DNS erişimi nedeniyle çalıştırılamadı; başarılı canlı AV sayısı veya M3U paket sayısı ileri sürülmüyor.


## 2026-11-01 — ZORUNLU ÇALIŞMA KURALI: Önce keşif kapsamı, sonra nihai AV taraması
- Kullanıcı kararı: Eksik kaynak entegrasyonları bitmeden yapılan taramalar yalnızca ARA TARAMA olarak etiketlenir; nihai/tam kapsamlı tarama veya proje tamamlandı diye sunulmaz.
- Önce TR/AZ/diaspora M3U kaynakları; IPTV-org, Free-TV, GitHub/Gist/GitLab/Codeberg, canlı TV web siteleri, resmî yayıncı siteleri, YouTube TR/AZ, Rec TV, Gopik TV, Güneş TV, Scribd ve erişilebilir diğer açık kaynakların keşif kapsamı incelenip ortak aday envanterine bağlanır. YouTube sayfa URL'si doğrudan IBO yayın URL'si sayılmaz.
- Sonra #60 geçmiş kayıplar için gerçek URL kurtarma, tekrar ayıklama, TR/AZ aday sınıflandırması, logo eşleştirme ve ana playlistle karşılaştırma tamamlanır. Kaynak/metaveri ipucu ses dili doğrulaması olarak gösterilmez.
- Ancak bundan sonra nihai geniş AV doğrulaması, şifreli arşiv/geri yükleme ve 2000'lik gerçek İBO test paketleri üretilir. Mevcut ara tarama kanıtları ve doğrulanmış adaylar kaybedilmez.
- Koruma: yalnızca MADSC55-TV-V2; ana MADSC55_TV_IBO_CALISANLAR_TEST.m3u8, YEDEKLER, YENİLER, FAVORİLER ve cihaz favorileri değiştirilmez. YEDEKLER ilk iki sıra TRT 1 1440P QHD ve DHA CANLI 720P HD korunur. PR #9 izinsiz birleştirilmez. İBO Player cihaz testlerini kullanıcı yapar.
- 2026-11-01 başarılı önceki ara tarama: 12.148 yeni URL adayı, 4.098 ffprobe AV doğrulanmış aday, 3 adet 2000 sınırına göre M3U parçası; bu sonuçlar nihai kapsam kanıtı değildir.


## 2026-11-13 — Zorunlu düzeltme: nihai taramadan önce entegrasyon kabulü
- Kullanıcı teyidi: #34 kaynak adaptörleri, dünya kapsamı, resmî yayıncılar, YouTube Live, M3U/M3U8, logo ve EPG eşleştirmesi tam bağlanıp kabul edilmeden yeni tarama **nihai/toplu dünya taraması** olarak sunulmayacak.
- 2026-11-13 run 43412576224: 13.735 yeni URL adayı, 4.301 FFmpeg AV doğrulanmış URL, 88 başarılı kaynak; bu **ARA TARAMA** kanıtıdır, benzersiz kanal veya dünya çapında eksiksiz kapsam kanıtı değildir.
- PR #19 merge 6cd8dbc: GitHub/GitLab/Codeberg/official/YouTube/M3U aday keşfi workflow'a eklendi; metadata adayları AV kanıtı değildir. GitLab/Codeberg/official/YouTube çıktıları henüz gerçek FFmpeg taramasına tümüyle aktarılmadı.
- Kabul için kalanlar: dünya kaynaklarının akış URL'lerine çözülmesi ve FFmpeg'e verilmesi; kaynak başına başarı/hata ve ülke kapsam raporu; YouTube canlı metadata ile oynatılabilir yayın ayrımı; kanal kimliği/logo/EPG eşleştirme kanıtı; zorunlu entegrasyon testleri; en son tam tarama, şifreli yedek/geri yükleme, gerçek İBO test paketleri.
- Hiçbir ara test tamamlanmış nihai kabul sayılmayacak. Ana İBO listesi, YEDEKLER/YENİLER/FAVORİLER korunacak.


## 2026-11-13 — #34 bozuk aday URL regresyonu (PR #31)
- `v2/discovery_34.py`: GitHub/GitLab/Codeberg ve curated adaylarda null, sayı, liste veya nesne URL alanları güvenli biçimde atlanır; keşif döngüsü çökmez.
- `v2/test_discovery_34.py`: bozuk dış URL alanları için çevrimdışı regresyon eklendi.
- PR #31 merge commit `0ba9dd81b3ef8007e03a9efdcc392bf4d2d551c2`. Actions run `43448805524`: Production Security Gate, stage 6 offline acceptance ve Discovery 34 offline acceptance iş adımları SUCCESS.
- Bu sonuç canlı Codeberg API, tüm kaynakların FFmpeg girişine bağlanması, gerçek AV kanıtı veya nihai dünya taraması kabulü değildir. #34 açık kalır. Ana İBO, YEDEKLER, YENİLER, FAVORİLER değiştirilmedi.


## 2026-11-13 — #34 kaynak raporu entegrasyon doğrulaması (PR #46)
- `v2/discovery_34_integrate.py`: official/YouTube/M3U raporlarının kök ve satır koleksiyonları doğrulanır; hatalı satırlar atlanır, geçerli adaylar korunur, hatalı koleksiyon biçimleri fail-closed hata üretir.
- `v2/test_discovery_34_integrate.py`: karışık bozuk/geçerli satırlar ve geçersiz koleksiyon tipleri için regresyon eklendi.
- PR #46 merge commit `06a26a6aff41ded43cb1e3e78abe14080cc6fb9e`; Actions run `43449834934` SUCCESS; #34 offline adapter/integration acceptance ve Stage 6 paket/arşiv regresyon adımları SUCCESS.
- Bu yalnızca mevcut rapor dosyalarının çevrimdışı normalizasyon kabulüdür; canlı API, her sağlayıcının gerçek yayın URL'sine çözülmesi, FFmpeg AV, logo/EPG üretim eşlemesi veya nihai dünya taraması değildir. #34 ve gerçek yayın gerektiren görevler açık kalır. Korunan listelere dokunulmadı.


## 13 Kasım 2026 — Güncel main üzerinde Aşama 2/3 offline kimlik ve kurtarma entegrasyonu kabul edildi
- PR #70 squash merge `8a2abf3f74073a5ea6a34c949260ac0c26556b80`.
- Main üzerinde Stage 2/3 modülleri: `identity_metadata.py`, `recovery_queue.py`, `stage2_integration.py`, `stage3_identity_recovery.py`, `stage3_metadata_acceptance.py`, `stage3_recovery_queue.py`; `discover.py` metadata ipuçlarını rapora ekler, `consolidate_inventory.py` sunulan URL SHA-256 değerini doğrular, `real_ibo_scan.py` ve `stream_probe.py` scanner/probe sözleşmesine bağlanır.
- Mevcut onaylı Production Security Gate'e Stage 2/3 offline regresyon grubu eklendi. Actions run `43454977935` ve `43454976797`: SUCCESS. Her ikisinde güvenlik kilidi, playlist invariants, task-ledger integrity, Stage 6 offline paket/arşiv, Stage 2/3 kimlik/EPG/kurtarma ve #34 offline entegrasyon adımları PASS.
- İlk denemede bulunan uyumsuzluklar (main scanner dynamic source validator kaybı, bozuk FFprobe JSON türleri, Stage 3 scanner test sözleşmesi) düzeltilip tam gate yeniden çalıştırıldı.
- Bu kabul offline kod/entegrasyon kabulüdür. Canlı yayınlarda yeni FFmpeg görüntü+ses kanıtı, gerçek dış kaynak API doğrulaması, bağımsız harici arşiv geri yüklemesi ve gerçek 1000/2000 İBO üretimi değildir. #15/#17–#21, #28–#34 nihai kabulü açık tutulur. Yeni kanal taraması yapılmadı; ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi.


## 13 Kasım 2026 — PR #71 görev defteri ve devam notu ana dala alındı
- PR #71 squash merge `02e5792c209149e98ec4e14d77c087f9d8faf49b`.
- PR #71 için Production Security Gate run `43455192478`: SUCCESS. Görev defteri bütünlüğü, güvenlik kilidi, korunan İBO invariantları, Stage 6 offline paket/arşiv, Stage 2/3 offline kimlik-EPG-kurtarma ve #34 offline adaptör testleri PASS.
- Bu run dokümantasyon ve defter bütünlüğü kabulüdür; canlı #34 API sözleşmesi, gerçek yayın AV, yeni kanal taraması veya gerçek 1000/2000 paket üretimi değildir.
- Ana dalın bu kayıt güncellemesinden sonraki gözlenen commit'i `02e5792c209149e98ec4e14d77c087f9d8faf49b`. Görev defterinde 34 görev: 21 completed, 13 in_progress; açık işlere completed statüsü verilmedi.


## 13 Kasım 2026 — #34 canlı API hata kaynağı ayrıştırıldı
- Önceki gerçek Actions canlı sözleşme koşusu `43319831631` iş kayıtları incelendi: GitHub API `ok` ve 20 aday, GitLab API `ok` fakat 0 aday, Codeberg API `HTTPError` nedeniyle başarısız. Bu sonuç tüm üç kaynağın canlı kabulü değildir.
- Güncel `main` üzerindeki `v2/discovery_34_live_contract.py`, HTTP durum kodunu `HTTP_<code>` biçiminde, sağlayıcı ve endpoint host ile raporlar; 408/425/429/5xx için en fazla üç deneme uygular. 403 kalıcı erişim/izin engeli olarak tekrar denenerek başarıya çevrilmez. `v2/discovery_34.py` Codeberg için Forgejo `/api/v1/repos/search` yolunu ve `data` yanıt listesini bekler.
- Harici API dokümantasyonu Forgejo/Codeberg repository-search endpoint'inin `/api/v1/repos/search` olduğunu ve `data` alanlı yanıt kullandığını doğruluyor; dolayısıyla mevcut kanıt, endpoint/JSON şema hatasından çok CI çıkışının Codeberg tarafından 403 ile reddedilmesiyle uyumlu. Bu, Codeberg'in kendi tarafında kalıcı arıza olduğu anlamına gelmez.
- Güncel main üzerinde canlı sözleşme yeniden çalıştırılmadı; mevcut GitHub bağlantısı workflow_dispatch başlatma yetkisi sağlamıyor. Bu nedenle #34 canlı kabulü açık bırakıldı; hata gizlenmedi, Codeberg başarısızlığı başarı sayılmadı. Yeni kanal taraması ve playlist değişikliği yapılmadı.


## 13 Kasım 2026 — #34 Codeberg blocker kaydı ana dala alındı
- PR #79 squash merge `2d2bd9193cf06fbd81077912e4e4d434316e7c5e`.
- Actions `43455836114`: SUCCESS. Güvenlik, playlist invariants, görev defteri, Stage 6 offline paket/arşiv, Stage 2/3 kimlik-EPG-kurtarma ve #34 offline adaptör adımları PASS.
- Bu koşu canlı Codeberg API çağrısı değildir. #34 açık: önceki canlı koşuda Codeberg HTTPError; güncel main canlı API tekrar çalıştırılmadı. GitHub Actions bağlantısı workflow_dispatch başlatma sağlamıyor.


## 13 Kasım 2026 — #34 altı arama terimli canlı sözleşme altyapısı
- PR #86 squash merge `ec02cb3993f54d42d3b3a4a71670eb50c87c6adc`.
- Actions `43457308527`: SUCCESS. Çevrimdışı güvenlik, görev defteri, Stage 2/3, Stage 6 ve #34 adapter/integration regresyonları PASS.
- `v2/discovery_34_live_contract.py` artık yalnızca `turkish-iptv` örnek terimini değil, `QUERIES` içindeki altı terimin tamamını GitHub/GitLab/Codeberg için ayrı ayrı kontrol ediyor. Sağlayıcı ve sorgu bazında başarısızlıkları görünür kılıyor; HTTP status/reason, Retry-After ve rate-limit kalan sayısını güvenli biçimde raporluyor; response body veya gizli veri yazmıyor.
- Yeni offline testler altı terim kapsamını ve Codeberg 403 tanılamasını doğruladı. Bu Actions koşusu canlı sağlayıcı çağrısı değildir; Codeberg canlı API sonucu henüz alınmadı. #34 açık kaldı.
- Yeni kapsamlı kanal taraması yapılmadı; ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi.


## 2026-11-13 — encrypted archive restore size-bound acceptance (current main)
- PR #89 merged as `207f5c3f4a83cc1bb716deddf1344cf8c1f36e16`; head `3396cb0806da203aae336d3b3b3083bc198632a5`; Production Security Gate run `43457399513` SUCCESS. All grouped steps passed, including Stage 2 identity metadata, Stage 6 archive/package regressions, Stage 2/3 offline identity/EPG/recovery, Discovery 34 offline adapters and protected IBO invariants.
- `v2/secure_archive.py`: `decrypt` now rejects encrypted blobs larger than the format header + MAX_INPUT plaintext + AES-GCM tag before decryption. `v2/test_secure_archive.py` covers the upper bound in addition to malformed/truncated, tamper, round-trip and same-path cases.
- Offline/security acceptance only. Does not close #28–#33 real production package/independent restore gates, #15 unmatched historical identities, #17–#21 final mapping/live evidence, or #34 live provider/AV/archive gate. No scan or playlist write; protected lists unchanged.


## 13 Kasım 2026 — Güncel main Production Security Gate ve canlı #34 teşhisi
- Main commit `478aba262b0b37c39019a85bcc3abfc812b04208` için Actions run `43458337072`: offline Production Security Gate SUCCESS; ayrı `live-discovery-diagnostic` işi SKIPPED. Bu run canlı sağlayıcı kanıtı değildir.
- Canlı altı-terim denetimi ayrı olarak main commit `436d5492b71394a2958b08cc8895156f5c111ed0` üzerindeki Actions run `43458069505` ile yapıldı. Ana Production Security Gate SUCCESS; ayrı canlı diagnostic işi Codeberg HTTP 429 nedeniyle FAILURE oldu (iş `continue-on-error` olduğundan offline ana gate başarılı kaldı).
- GitHub: altı sorgunun tamamı başarılı; aday kayıtları sırasıyla 11, 20, 20, 20, 12, 19 (toplam 102 ham kayıt; benzersiz kanal sayısı değildir). GitLab: altı sorgunun tamamı başarılı, 0 aday. Codeberg: altı sorgunun tamamında HTTP 429; her sorgu üç denemeye kadar sürdü, Retry-After/rate-limit kalan başlığı yoktu.
- PR #117 squash merge `eda23b30c3cc05a019e79e42235234488110d4f1`; Actions run `43458662138` SUCCESS. İlk tükenmiş 429 sonrasında sağlayıcı devre kesicisi açılır, kalan sorgulara istek gönderilmez; sorgular skipped olarak raporlanır ve genel durum error kalır.
- Codeberg için sayısal ve HTTP-date Retry-After desteği 60 saniye üst sınırıyla main'de mevcut. Devre kesici düzeltmesiyle yeni tek seferlik canlı doğrulama bu dokümantasyon commitinden sonra tetiklenecek; Codeberg başarılı yanıt vermeden #34 kapatılmaz.
- PR #130 squash merge `3fc54210d22d6dd52bf97c85dae2fe7576102bf7`; Actions run `43459495298` SUCCESS. XMLTV timezone offset sınırları ve geçersiz programme start/stop aralıkları için üç yeni test PASS; EPG bütün kaynaklarının gerçek içerik kabulü değildir.
- Stage 6 (#28–#33) offline paketleme, M3U doğrulama, şifreli arşiv/geri-yükleme regresyonları; Stage 2/3; #34 offline adapter ve güvenlik/invariant kapıları PASS. Gerçek FFmpeg AV, bağımsız harici depodan restore veya gerçek 1000/2000 kanal paketi değildir.
- Görev defteri 21 completed / 13 in_progress olarak korundu; gerçek yayın kanıtı, bağımsız harici geri yükleme ve gerçek paket kanıtları olmadan görev kapatılmadı.
- Yeni kapsamlı kanal taraması yapılmadı. Ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi.


## 13 Kasım 2026 — canlı keşif ve gerçek AV kanıtlarının yeniden denetimi
- PR #128 birleştirildi (`e0d533e5f17996c02f614b33cbf9a3966e7611f7`). Güncel Production Security Gate ve Stage 2/3 + Stage 6 + #34 çevrimdışı kabulü run `43459603986` içinde PASS.
- Aynı run'ın tek seferlik canlı metadata tanılama işi: GitHub altı sorgunun tamamında geçerli yanıt verdi; ham sonuç sayıları `11, 20, 20, 20, 12, 19` (toplam 102 ham eşleşme; sorgular arası tekilleştirme yapılmadı). GitLab altı sorguda da geçerli boş listeler döndürdü. Codeberg `turkiye.m3u` sorgusunda üç sınırlı denemeden sonra HTTP 429 verdi; devre kesici kalan beş terimi atladı. 30/60 saniyelik geri çekilme Codeberg sınırını kaldırmadı. Bu canlı iş non-blocking olarak başarısız; ana güvenlik işi başarılı.
- #34 kodu tüm altı terimi kapsıyor, HTTP 429 sonrası sağlayıcıya tekrar tekrar yüklenmiyor; Codeberg canlı kabulü açık. Tam kanal taraması yapılmadı, playlist değişmedi.
- Eski gerçek dünya AV raporu run `42216075104`, artifact `13524765368`: 35.327 aday, 13.884 mevcut-run FFmpeg video+ses decode, 9 RSA-sealed shard. Aynı rapor tarihî 4.955 hash'in 4.949'unu worldwide raporla eşleştiriyor; 3.080 tarihî hash için AV decode kanıtı var. Ancak `historical_broadcaster_identity_verified=false` olduğu için #15 kapanmaz.
- Ayrı #24 run `43241168321` restore receipt: 801 AV sonuç (800 TR/AZ), 7.819 arşiv kaydı geri yüklendi. Bu rapor ile worldwide raporun hash örtüşmesi henüz hesaplanmadı; sayılar toplanmadı.
- 1000/2000 gerçek paketler henüz üretilmedi. Worldwide URL shard'ları RSA-3072 alıcı public key ile mühürlü; açma işlemi kullanıcıya ait private key gerektiriyor ve bu private key depoda bulunmuyor. Ana İBO/YEDEKLER/YENİLER/FAVORİLER korunuyor. Sentetik paketler gerçek teslim sayılmadı.

## 13 Kasım 2026 — Stage 5 kanıt kapısı ve #34 sorgu ölçümü güncellemesi
- PR #134 Stage 5 evidence-gated IBO export/final-acceptance code and offline regressions squash merge 917dcddaff863ae56f9099a0539d63b6f85765c9; main Production Security Gate run 43460202117 SUCCESS, including Stage 5 evidence-gate tests.
- Bu kabul yalnızca kanıt kapısının ve dışa aktarma doğrulama kodunun çevrimdışı testidir. Gerçek 1.000/2.000 kanal paketi, FFmpeg AV, IBO cihaz oynatımı veya kullanıcı onayı yerine geçmez; #31–#33 açık kalır.
- PR #132 sorgu sayımı düzeltmesi squash merge ee2471b28804fb7c2c212f83f62d73d06566bed9; offline Production Security Gate run 43460164276 SUCCESS. queries_checked gerçek ağ çağrılarını sayar; queries_total ve queries_skipped ayrıdır.
- Canlı run 43459603986 sonucu: GitHub 6/6 geçerli, 102 ham aday satırı; GitLab 6/6 geçerli boş liste; Codeberg ilk sorguda HTTP 429/3 deneme, kalan beş sorgu atlandı. Codeberg için başarılı canlı kabul yok; #34 açık.
- Worldwide tarama kapsamı seçeneği --worldwide mevcut main'de etkinleştirilebilir; offline kapsam testi geçti. Bu seçenekle yeni tarama başlatılmadı.
- Ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi; yeni kapsamlı kanal taraması yapılmadı.


## 13 Kasım 2026 — worldwide kaynakların AV tarama hattına bağlanması
- PR #141 squash merge `703bf12d3cb3e61cf4b5e9505350ed6dd698f302`: GitHub 403 rate-limit exhaustion da sağlayıcı devre kesicisini açar; sıradaki beş sorguya istek gönderilmez.
- PR #144 squash merge `6c10d7d3467a145931ca05c91942db8a930a1faf`: workflow yalnızca read-only `github.token` ile GitHub API sorgular; token yalnızca `api.github.com` host'una gönderilir. Public Gist'lerin son 200 kaydı içinde M3U/M3U8/TXT dosyaları için bounded arama ve parse eklendi. Main Production Security Gate run `43462401762` SUCCESS.
- PR #145 squash merge `50d839b3c1e2860921105768aa3450bc02e04a7e`: GitLab ve Codeberg public repo arama/tree/raw M3U adaptörleri; altı terim, repo/dosya limitleri, 429/403 rate-limit circuit breaker ve offline regresyonlar. Unified discovery report ve manual scan workflow'una bağlandı. Main Production Security Gate run `43463214901` SUCCESS.
- PR #142 squash merge `6ffa52d24271c161c573052594b765e185357ca8`: GitHub/Gist M3U kaynak raporu birleşik keşif raporuna ve scanner'ın M3U feed girişine bağlandı.
- PR #143 squash merge `d0d2b4a53ebca4f210b55640689c26f859201c3d`: kritik AV kabul düzeltmesi. Scanner artık yalnızca ffprobe stream metadata'sına bakarak AV verified saymaz; gerçek video frame ve audio frame decode için `verify_decoded_av` başarılı olmalıdır. Main Production Security Gate run `43461691392` SUCCESS.
- PR #146 squash merge `078aafaf0e5d16ea57aae042e81b55d10736e08f`: official broadcaster directory worldwide moduna genişletildi; YouTube Live ve official site sayfaları yt-dlp ile doğrudan HTTPS HLS URL'lerine çözülür; signed URL'ler yalnızca authenticated encrypted raporda saklanır. Scanner şifreli raporu bellekte açar ve FFmpeg gerçek ses+görüntü decode olmadan kabul etmez. Manual scan workflow'u `--worldwide`, birleşik M3U adayları ve şifreli direct stream raporuyla hazırlandı. Main Production Security Gate run `43464677927` SUCCESS.
- PR #147 squash merge `d970a0da1f73e3bdd3552c193a144d9ded9a0be1`: 340 dakikalık manuel workflow bütçesine göre dünya çapı tarama aday tavanı 3.000'e ayarlandı; gerçek 1.000/2.000 paket üretim hedefleri ayrı kanıt kapısında kalır.
- Main canlı diagnostic run `43464785708`: read-only token sonrası GitHub 6/6 sorgu başarılı (11,20,20,20,12,19 ham eşleşme; toplam 102, benzersiz kanal sayısı değildir). GitLab 6/6 sorgu başarılı fakat 0 aday. Codeberg ilk sorguda HTTP 429 verdi; bir sorgu denendi, kalan beş sorgu circuit breaker ile atlandı. Offline ana güvenlik işi SUCCESS, ayrı canlı diagnostic FAILURE. Codeberg canlı kabulü yok; #34 açık.
- Tarama workflow'u yalnızca `workflow_dispatch` ile başlar ve bu değişiklikler sırasında çalıştırılmadı. Yeni kapsamlı kanal taraması yapılmadı. M3U kaynaklarının bulunması/ayrıştırılması playback kabulü değildir; YouTube/official resolver adayları da FFmpeg decode öncesi verified sayılmaz.
- Görev defteri 21 completed / 13 in_progress olarak kaldı: #15, #17–#21, #28–#34 açık. #15 tarihî yayıncı kimliği; #17–#21 nihai metadata/EPG/kategori/çözünürlük ve gerçek yayın kanıtı; #28–#33 gerçek paket, harici restore ve cihaz kabul kanıtı; #34 Codeberg canlı API ve tüm kaynakların gerçek AV kabulini bekler.
- Ana İBO, YEDEKLER, YENİLER ve FAVORİLER'e yazılmadı; hiçbir görev gerçek kanıt olmadan kapatılmadı.


## 13 Kasım 2026 — YouTube Live worldwide sorgu ve bölge dağılımı
- PR #149 squash merge `2d828e24805bcd41900c4e9212fb5d134068a7dc`. YouTube Live arama kümesi 18 TR/AZ sorgusunu koruyarak 12 dünya sorgusu ekledi (Afrika, Asya, Avrupa, Latin Amerika, Arapça, Hintçe, İspanyolca, Fransızca, Portekizce, Japonca/Korece ve uluslararası haber/TV). Her aday TR/AZ/WORLD bölge etiketi taşır; birleşik rapor ve şifreli doğrudan HLS resolver bu etiketi korur.
- Resolver bütçesi bounded ve dengeli: en çok 60 YouTube live adayı (TR/AZ/WORLD için 20/10/30 başlangıç kotası) ve en çok 60 official site adayı (ülke başına önce bir aday, kalan bütçe round-robin). Direct URL'ler authenticated encrypted dosyada saklanır; FFmpeg gerçek video frame + audio frame decode olmadan AV verified sayılmaz.
- Main Production Security Gate run `43466178239` SUCCESS; YouTube sorgu bölgesi, resolver bütçesi, encrypted round-trip ve scanner intake offline regresyonları PASS. Canlı YouTube keşfi veya geniş kanal taraması bu gate içinde çalıştırılmadı.
- Manuel worldwide scan workflow'u 3.000 aday tavanıyla hazırdır; `workflow_dispatch` dışında tetiklenmez ve henüz çalıştırılmamıştır.
- Son canlı sağlayıcı tanısı `43464785708`: GitHub token ile 6/6 başarılı ve 102 ham eşleşme; GitLab 6/6 geçerli boş sonuç; Codeberg ilk sorguda HTTP 429, kalan beş sorgu circuit breaker ile atlandı. Codeberg canlı kabulü açık kaldı.
- Görev defteri 21 completed / 13 in_progress; #15, #17–#21, #28–#34 gerçek yayın, paket, bağımsız restore ve cihaz kanıtları bekliyor. Ana İBO/YEDEKLER/YENİLER/FAVORİLER değişmedi; yeni tarama ve playlist yazımı yok.


## 13 Kasım 2026 — #19 EPG yanlış kimlik ataması ve program zamanı koruması (PR #155)
- `v2/build_epg.py` artık yalnızca bire bir `tvg-id` eşleşmesini veya tek anlamlı normalize edilmiş EPG isim eşleşmesini kullanıyor. Aynı ada birden çok XMLTV kaynağı karşılık gelirse önceki gibi en çok programa sahip kaynağı seçip yanlış rehber atamıyor; eşleşme atlanıyor ve `ambiguous_entries_skipped` ile raporlanıyor.
- Rehber dışa aktarımında zaman damgaları `epg_integrity.parse_xmltv_time` ile ayrıştırılıyor. Geçersiz UTC ofseti, eksik/ters başlangıç-bitiş ve sıfır süreli programlar dışa alınmıyor; gerçek +0300 saat farkı göz önüne alınıyor.
- `v2/test_build_epg.py` yeni çevrimdışı testleri ve `.github/workflows/v2-main-production-safety-gate.yml` içinde zorunlu kabul bağlantısı eklendi.
- PR #155 merge commit `5ec41d2e98930f6610c592ccf458b6bcf8c694e9`; head `49dab604eae5a57640157512d2994818c58f392c`; Actions run `43479698309` SUCCESS. Stage 2/3 kimlik/EPG/kurtarma, Stage 5/6 paket ve arşiv, #34 çevrimdışı keşif ve ana İBO güvenlik korumaları SUCCESS.
- Bu yalnızca çevrimdışı EPG eşleştirme/yayınlama doğrulamasıdır; 303 EPG boşluğunun giderildiği, gerçek EPG kaynaklarının tamamının güncel olduğu veya #19 nihai kabulünün geçtiği anlamına gelmez. #19 açık kalır. Yeni kanal taraması yapılmadı; ana İBO, YEDEKLER, YENİLER ve FAVORİLER değiştirilmedi.

## 13 Kasım 2026 — #19 XMLTV program aralığı kabulü (PR #156)
- PR #156 squash merge `5842d47a3617ccd3bc523632144e0c0eaffc0b9d` ile `identity_metadata.verify_epg_ids` program uygunluğu için tekil XMLTV channel ID, iki geçerli UTC tarih/saat alanı ve `stop > start` şartlarını zorunlu kılar. EPG ID tam eşleşmesi ile geçerli program aralığı ayrı kanıtlar olarak tutulur.
- Eksik `stop`, geçersiz saat/ofset, ters/sıfır süreli aralık ve duplicate channel regresyonları eklendi. İlk PR denemesi Stage 2 test fixture'ında eksik `stop` nedeniyle FAIL oldu; fixture gerçek zaman aralığıyla düzeltildi. Son PR Actions `43480044886`: SUCCESS; ilgili Stage 2, Stage 3, Stage 5/6, #34 ve ana İBO korumalarının tamamı PASS. Merge sonrası ana dal run `43480208051`: SUCCESS.
- Gerçek XMLTV kaynaklarındaki 303 eksik eşleşme giderilmiş sayılmaz ve #19 görevi gerçek kaynak/kanal kanıtı olmadan kapatılmadı. Yeni tarama yok; ana İBO, YEDEKLER, YENİLER, FAVORİLER değiştirilmedi.


## 13 Kasım 2026 — Stage 5 FFmpeg decode kanıtı ve özel İBO koruması (PR #162)
- PR #162 squash merge `86fe138f793ff42148a34faa6b4ca249dc6ee65f`, ana dal güvenlik kapısı Actions `43480354832` SUCCESS; PR kabul koşusu `43480221367` SUCCESS.
- Kanıt dosyası yalnızca ffprobe akış başlıklarını taşımasıyla kabul edilmiyor: yerel FFmpeg framemd5 çıktısında hem görüntü kareleri hem ses örneklerinin gerçekten decode edilmesi gerekiyor. Kimlikte `tvg-id` ile `channel_id` eşitliği aranıyor.
- Dışa aktarım sadece yeni `private-*.m3u8` dosyasına, O_EXCL/O_NOFOLLOW + 0600 ile yapılır; korunan ana İBO, YEDEKLER, YENİLER, FAVORİLER üzerine yazma yok.
- Yanlış kimlik, sahte kanıt, çakışan dosya ve yalnız görüntü akışı regresyonları PASS. GitHub runner'da FFmpeg bulunmadığı için yerel klip entegrasyon testi SKIPPED; çevrimdışı mock regresyonları PASS. Gerçek 1.000/2.000 kanal paketleri veya cihaz AV kabulü yapılmadı; #31–#33 açık.


## 13 Kasım 2026 — Stage 5 (#31–#33) medya kanıtı tekilliği ve kabul
- PR #176 squash merge `1951340476326f5812072b1161b8795e2c5f04a2`; PR Actions run `43481008490` SUCCESS; merge sonrası main Production Security Gate run `43481158009` SUCCESS (Stage 5 regresyonları, Stage 2/3/6, #34 offline ve korunan İBO kontrolleri).
- `v2/stage5_evidence_export.py`: ayrı kanal kimlikleri aynı SHA-256 medya kanıtını iki kez kullanamaz. Geçersiz kütüphane hedef değerleri (0, negatif, boolean, >2000, metin) reddedilir. Üretim CLI hedefleri yalnızca 1000 ve 2000 olarak kalır.
- `v2/test_stage5_evidence_export.py`: iki farklı dosya adıyla aynı medya baytlarını yeniden kullanan iki kanal kimliği için fail-closed regresyon eklendi; testler gerçek kanal delili değildir.
- Eşzamanlı oturumların ana dala aldığı daha güçlü Stage 5 korumaları (yerel FFmpeg protocol whitelist, tvg-id/channel-id eşlemesi, private-*.m3u8, O_EXCL/O_NOFOLLOW ve 0600) korunmuştur. Eski kodu geri getirecek PR #165 ve PR #169 birleştirilmeden kapatıldı.
- Gerçek 1000/2000 AV/doğrulama paketi, harici bağımsız şifreli geri yükleme ve IBO cihaz kabulü hâlâ eksik. #31–#33 nihai kabul açık; 34 görevde 21 completed ve 13 in_progress. Ana İBO, YEDEKLER, YENİLER, FAVORİLER değiştirilmedi ve yeni kanal taraması yapılmadı.


## 13 Kasım 2026 — Stage 5 yerel FFmpeg video+ses çözümleme testi zorunlu CI kabulü
- PR #177 squash merge `aa6b5b3f18b89c28a994a6f90484e18f879b14c1`. PR Actions `43481199861` SUCCESS; main Actions `43481413229` SUCCESS.
- GitHub Ubuntu runner'ında FFmpeg/FFprobe eksikse paketler kurulur. Yerel testte 1 saniyelik sentetik test medyası üretip gerçek decode üzerinden hem video frame hem ses örneği doğrulanır. `test_local_ffmpeg_decodes_both_real_fixture_tracks ... ok` ile bu kez atlanmadan geçti.
- Yalnızca test aracı için üretilen sentetik medya gerçek yayın veya gerçek İBO paketi kabul edilmedi. #31–#33 ve diğer gerçek yayın kanıtı bekleyen görevler açık. Yeni kapsamlı kanal taraması yapılmadı; ana İBO/YEDEKLER/YENİLER/FAVORİLER'e dokunulmadı.


## 13 Kasım 2026 — Stage 5 özel M3U çıktı koruması (PR #184)
- `v2/stage5_evidence_export.py` özel veya signed gerçek yayın URL'lerini içerebilen M3U test dosyalarının Git deposu içine, `v2/reports` dâhil, yazılmasını reddeder. Yalnızca depo dışındaki `private-*.m3u8` hedefler kabul edilir; `O_EXCL/O_NOFOLLOW` ve `0600` korumaları değişmedi.
- `v2/test_stage5_evidence_export.py` repo içindeki hedefin hiçbir dosya yaratılmadan reddedildiğini kontrol eder.
- PR #184 merge commit `c400b1f3aff3744c65f110e41629cabc5ed90596`; Actions run `43481525275` SUCCESS. Stage 2/3 kimlik/EPG, Stage 5 yerel FFmpeg video+ses decode, Stage 6 paket/arşiv, #34 offline ve ana İBO güvenlik kapıları geçti.
- Daha önce birleştirilen farklı kanalın aynı kanıt SHA-256'sını yeniden kullanamaması kuralı korunarak eşzamanlı Stage 5 değişiklikleriyle çakışma giderildi; PR #180 zorla birleştirilmeden kapatıldı.
- Bu altyapı güvenlik kabulü, mevcut 4.301 URL'lik M3U parçaları için gerçek cihaz oynatımı, bütün kanalların bağımsız AV/kimlik kabulü veya harici üretim geri yüklemesi anlamına gelmez. #28–#33 açık kalır. Yeni toplu tarama veya korunan İBO/YEDEKLER/YENİLER/FAVORİLER dosyası değişikliği yapılmadı.


## 13 Kasım 2026 — #19 farklı EPG kaynaklarında tekrarlanan XMLTV ID koruması
- PR #202 birleştirildi: `e5a233b8c281208b5ebc4662f741968002819d38`; PR CI `43484557050` SUCCESS, main CI `43484812015` SUCCESS.
- Aynı XMLTV channel ID birden fazla feed'de veya tek feed içinde birden fazla kez bildirilirse kanaldaki programlar eşleştirmeden çıkarılır. Bildirilmeyen program id'leri, XML DTD/ENTITY ve signed feed hata sorgu parametreleri reddedilir/redakte edilir. Yeni çevrimdışı regresyonlar PASS.
- Aynı PR'da #28–30'un eski test fixture'ındaki eksik `decoded_av_verified` ve `decode_status` alanları güncellendi; üretim kanıt standardı düşürülmedi.
- Gerçek EPG kaynak yayını taranmadı. 303 önceki EPG boşluğu ve bağımsız yayıncı kimliği kanıtı hâlâ açık. #19 completed yapılmadı. Ana İBO/YEDEKLER/YENİLER/FAVORİLER değişmedi.

## 13 Kasım 2026 — #19 ve Stage 6 kabul düzeltmeleri (son Actions)
- #19 EPG güvenliği: PR #172 merge `eb827b9c0bc4fe7eef507b8637ef37284be91dbd`; geçerli program aralığı/tekil XMLTV kimlik kanıtı ile ham EPG eşleşmesi ayrı raporlanır, DTD/ENTITY engellenir. PR Actions `43480892500`, main Actions `43481012343`: SUCCESS. 303 gerçek EPG açığı kaldı; #19 açık.
- Stage 6/M3U: PR #194 merge `8dff642a1e3d3dbf6b4aa133b323fc7bdfdfb7b6`, Unicode C1/format ayırıcılarla sahte M3U satır enjeksiyonunu ve şifreli JSONL envanterde bozuk türlerin paketi çökertmesini engeller. PR Actions `43483502608` SUCCESS.
- Ana dal run `43483992949` eşzamanlı yeni `decoded_av_verified + DECODED_AV` kabul kuralı nedeniyle geçersiz test fixture'ı üzerinden FAILED. Üretim kuralı gevşetilmeden PR #203 merge `70a6925566c37fdd7e31b85a3b7903790aacb1c0` ile test kanıtı düzeltildi; PR run `43484486032` ve main run `43484653370` SUCCESS.
- Kaydedilmiş gerçek 4.301 URL'lik M3U paket parçaları ve yapısal SHA/EXTINF denetimi, bütün kanalların güncel ses+görüntü/kimlik ve IBO cihaz kabulü değildir. #28–#33 açık. Kapsamlı yeni tarama ve ana İBO, YEDEKLER, YENİLER, FAVORİLER üzerinde yazma yapılmadı.


## 15 Kasım 2026 — YEDEKLER spor kanalları geniş tekrar denetimi ve açık takip
- Korunan liste: `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8`. YEDEKLER toplamı 1.087. PR #274 ile 58, PR #275 ile dört Bicolor+ futbol yayını, PR #276 ile AntenaPlay Events ve Nautical Channel eklenerek listenin sonundaki spor bölümü **64 kayıt** (1024–1087) oldu. Bu, kesin ve eksiksiz spor kanalı envanteri olduğu anlamına gelmez; yayınlar bağımsız görüntü+ses kanıtıyla doğrulanmış değildir.
- 15 Kasım yeniden tarama: spor bölümünün dışındaki 1.023 kaydın adları ve şüpheli kayıtların URL/kimlik ipuçları incelendi. Şüpheli/manuel kimlik doğrulaması bekleyenler: **GS TV (600), HSTV (643), MAKINA TV (785), AMERICAN NINJA WARRIOR (178), CANAL DO BOI (322), JUBILO TV (714), MK SIX (840), NHTV (984), BYU TV (301), CATVE2 (342)**. Bu adlar spor kanalı olduklarının kanıtı değildir; örneğin HSTV'nin akışı iptv-org Hindistan listesinde bulunur ancak spor sınıfı kanıtlanmadı.
- **Adrenalina Pura TV Brazil (152)** spor değil: resmi yayıncı ve Pluto TV envanteri aksiyon/gerilim filmleri olarak tanımlar. Sadece adındaki 'adrenalin' nedeniyle taşınmayacak.
- Takip işi (AÇIK): 1.087 kaydın `tvg-id`, `group-title`, kaynak ülke/kimlik, yayıncı resmi kategori ve uygun olduğunda gerçek ses/görüntü örnekleriyle çok dilli yeniden sınıflandırılması; belirsizlerin ayrı raporlanması. Doğrulanan yeni spor kanalları, mevcut 64 kayıtla birlikte YEDEKLER'in sonuna kararlı sırayla taşınacak. **İlk iki YEDEKLER kaydı ve tüm stream URL'leri korunacak; silme yapılmayacak.** Spor kanal sayısı %100 kesin olarak raporlanmayacak; gerçek AV kabulü olmadan 'çalışıyor' denmeyecek.
- Bu turda doğrulanmamış şüpheli kanallar taşınmadı. Bu kayıt açık takip olarak kalır; kullanıcı istemeden tamamlandı işaretlenmez.


## 15 Kasım 2026 — YEDEKLER kullanıcı inceleme / arşiv geri yükleme doğrulaması
- Kullanıcı iş akışı: YEDEKLER geçici deneme alanı; TRT 1 1440P QHD ve DHA CANLI 720P HD ilk iki sabit kanal. Kullanıcı İBO Player'da dener; çalışan Türk kanallarını onayladığı ana kategorilere, çalışmayanları ve yabancıları kayıpsız arşive ayırmak ister. Kullanıcının seçmediği kanallar kaybolmamalı ve talep üzerine YEDEKLER'e yeniden yüklenebilmeli. Tarihî 38 kanalın özgün kayıtları korunacak; 38 ayrı ve güncel 1.087 toplamın dışında ek bir sayı olarak yorumlanmayacak.
- Mevcut `v2/ibo_parity.py` sadece okuma/karşılaştırma yapıyor. Mevcut tarihî keşif arşivleri, YEDEKLER'den seçili kanal çıkarma ve isteğe göre birebir geri yükleme mekanizmasının doğrulandığı anlamına gelmez.
- İlk güvenli doğrulama için `v2/ibo_archive_verify.py` eklendi: gerçek M3U dosyasını ham baytlarıyla SHA-256 korumalı kayıpsız arşivler, yeni hedef dosyaya geri yükler, var olan hedefin üstüne yazmaz. `v2/test_playlist_invariants.py` içinde gerçek playlist üzerinde geçici dizinde birebir geri yükleme testi var. Üretim playlisti değiştirilmiyor.
- **AÇIK**: Seçilen 30/1000 gibi kanal bazlı sınıflandırma, arşivden kısmi geri yükleme, kalıcı bağımsız depo ve İBO Player canlı senkronizasyonu henüz uygulanmış/doğrulanmış değil. Bunlar geçmeden YEDEKLER'den toplu silme veya taşıma yapılmayacak. CI yeşil olsa bile sadece kayıpsız tam dosya geri yükleme testini kanıtlar.


## 16 Kasım 2026 — 7.650 eski sistem adayı / iki tarama sonrası devam (AÇIK)
- Kullanıcı kararı: Şu anda başlatılmış iki tarama bitsin; ardından 7.650 aday için yeni sürümde **tek kez** `v2-real-iptv-scan.yml` manuel `Run workflow` başlatılacak. Kullanıcıya iki taramanın tamamlandığı bildirilecek; kullanıcı başlatmayı onaylayacak.
- İzlenecek taramalar: **#43787744310** (ilk tarama; eski revizyon), **#43788739181** (ikinci tarama; önceki 500'lük kuyruk revizyonu). Her ikisinin de terminal statüsü kontrol edilmeli; başarısızlık varsa ayrıca raporlanmalı. Eski iki tarama 7.650 adayın tümünü test etmiş sayılmaz.
- **PR #304** ile 7.650 benzersiz aday 4 arşiv parçasına alındı; **PR #305** ile `v2/verify_legacy_7650_queue.py` eklendi; **PR #306** ile tek-500 kuyruk bağlandı; **PR #307** ile izinli gerçek tarama workflow'una 16 ayrı batch matrix işi eklendi. Son değişiklik ana dalda; önceki iki tarama eski commitlerden çalıştığı için matrix'i içermez.
- Yeni sürümde 16 batch × en çok 500 kanal (sonuncu 150) ffprobe + ffmpeg görüntü/ses çözümleme testinden geçirir; sonuçları `v2-legacy-7650-batch-*` artifact'larına kaydeder. **Henüz gerçek testlerin tamamlandığı veya 7.650 kanalın çalıştığı doğrulanmadı.** Paralel işlerin GitHub Actions süresi ve başarısızlıkları denetlenecek.
- **Ana 838 kanal, mevcut YEDEKLER, 2.881 kanallık `v2/arsiv/yabanci_kanallar_2026-11-16_2881.m3u8` değiştirilmeyecek.** AV doğrulamasından geçenler tekrar/kimlik kontrolünden sonra kullanıcı onaylı güvenli YEDEKLER aktarımına aday; otomatik listeye yazma şu an etkin değil.
- Otomatik yeni-run tetikleme (`workflow_run`, cron vb.) mevcut güvenlik kapısınca yasak; koruma değiştirilmedi. Bu nedenle iki tarama bitince yeni çalışmayı kendiliğinden başlatma **kurulmuş değil**. Kullanıcıya haber verilip birlikte başlatılacak.
- Kabul şartı: 16 batch artifact'ı ve 7.650 benzersiz URL için sonuçlar; çalışanların gerçek AV kanıtı; korunan liste SHA/parite kontrolleri; ardından kontrollü YEDEKLER aktarımı. **AÇIK — tamamlandı işaretlenmeyecek.**


## 17 Kasım 2026 — Genel scan korumalı yabancı arşiv sayısı uyumsuzluğu (AÇIK)
- 7.650 eski sistem adayının 16/16 AV yeniden test job'u başarılı; bu tüm kanalların oynatılabilir olduğu anlamına gelmez. Ayrı genel `scan` job'u eski commit üzerinde başarısız kalmıştır.
- Güncel `v2/arsiv/yabanci_kanallar_2026-11-16_2881.m3u8` dosyası adı tarihî 2881 değerini taşısa da içeriğinde 4768 farklı URL ve 4768 EXTINF vardır. `v2/real_ibo_scan.py` hâlâ 2881 beklediği için yeni çalışmada da bütünlük kontrolünden geçemeyecektir.
- Ayrı düzeltme dalında gerçek 4768 benzersiz arşiv girdisi için fail-closed doğrulama güncellendi. **Arşiv içeriği, ana İBO listesi ve YEDEKLER değiştirilmedi.**
- Kabul şartı: PR birleştirmesi, güncel main üzerinde yeni workflow_dispatch scan, gerçek log ve raporlarla başarı; ayrıca 16 batch artifact'ındaki AV sonuçlarının toplu denetimi. **AÇIK — yeni scan yeşil doğrulanmadan tamamlandı sayılmayacak.**


## 17 Kasım 2026 — PR #374 Stage 6 kırmızı test düzeltmesi (CI kabulü bekliyor)
- Stage 6 hata çıktısının kök nedeni: `v2/real_ibo_scan.py` korunan yabancı arşiv için 4.768 kayıt + 4.768 benzersiz URL şartına güncellenmişti; `v2/test_real_ibo_scan_offline.py` içindeki üç CLI regresyon senaryosu ise sahte tarihî arşiv envanterini hâlâ 2.881 kayıtla kuruyordu. Scanner test başında fail-closed arşiv sayımında durduğu için senaryoların asıl zorunlu-kaynak/dinamik-rapor davranışlarına ulaşamıyordu.
- PR #374 dalında üç offline fixture `range(2881)` → `range(4768)` olarak hizalandı. Commit: `037b53654b8ff56a24da212955508fd7a4190948` (`test(scan): align offline archive fixtures with 4768-entry invariant`). Üretim scanner kodu, korunan arşiv, ana İBO ve YEDEKLER değiştirilmedi.
- Kabul durumu: düzeltme commit'i PR dalına yazıldı; bu commit için Actions koşusu/yeşil Stage 6 sonucu henüz doğrulanmadı. PR birleştirilmeyecek ve genel scan başlatılmayacak; CI kanıtı bekleniyor.


## 17 Kasım 2026 — Kullanıcı onaylı eski 1.110 listesi kaldırma ve tüm M3U envanteri
- Kullanıcının açık talimatı: `MADSC55_IBO_NEWLISTTR_YEDEKLER_TEST.m3u8` (1.110 kayıt) ile dört parçalı eski sistem arşiv adayları (7.650 kayıt) ana `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8` dosyasının `🗂️ YEDEKLER` kategorisinde bulunsun; tekrar dosyası kaldırılsın; diğer M3U listeleri sayılsın.
- `main` üzerindeki M3U envanteri okundu (8 dosya): ana İBO 18.912 toplam / 18.074 YEDEKLER; `MADSC55_TV_IBO_YEDEKLER_DUZELTILMIS_TEST.m3u8` 18.960 toplam / 18.122 YEDEKLER; eski `MADSC55_IBO_NEWLISTTR_YEDEKLER_TEST.m3u8` 1.110 toplam / 65 YEDEKLER (443 benzersiz URL); yabancı arşiv 4.768; dört eski aday parçası sırasıyla 2.000, 2.000, 2.000, 1.650 (7.650 benzersiz URL).
- URL düzeyinde karşılaştırma: 7.650/7.650 eski adayın tamamı ve 1.110/1.110 eski küçük liste kaydı ana İBO'nun YEDEKLER kategorisinde zaten var. Eksik URL sıfır. Bu nedenle 18.074 mevcut YEDEKLER'e yeniden kopyalama yapılsaydı 8.760 gereksiz tekrar oluşacaktı; ana playlistin tek bir baytı değiştirilmedi. Eski küçük listedeki aynı URL'ye ait bazı ad/metadata farklılıkları arşivlenmiş Git geçmişinde korunur; bu karşılaştırma kanal kimliği/AV kabulü değildir.
- 18.122 YEDEKLER içeren alternatif test playlisti ana dosyaya göre +48 farklı URL taşıyor; bu 48 URL, `v2/archives/test001_quarantined_48.json` içindeki koruma altına alınan 48 kaydın aynısı. Bu test dosyası ana İBO yerine geçmez ve 48 kanal otomatik geri alınmaz.
- Kullanıcının silme talimatı uyarınca tek eski `MADSC55_IBO_NEWLISTTR_YEDEKLER_TEST.m3u8` dosyası **ayrı PR dalından kaldırıldı**; eski sürümü Git commit geçmişinden geri yüklemek mümkün. Ana İBO, diğer yedi M3U ve tüm kategori satırları değiştirilmedi. Güvenlik kontrolleri ve PR kabulü doğrulanmadan tamamlandı denmez.


## 18 Kasım 2026 — Türkçe yayın kanıtı / güvenli medya örneği (PR #411–#417)
- **Tamamlandı, main'e birleştirildi:** #411 WebVTT dil beyanı için offline review-only adapter; #412 dış ASR/OCR gözlemi için offline adapter; #413 OCR provenance düzeltmesi; #414 dil etiketi doğrulama ve metin saklamama regresyonları; #415 isteğe bağlı tek-yayın FFmpeg örnek alma ve testleri; #416 yerel/özel ağ hedefleri ile symlink çıktısına karşı kontroller; #417 yalnız genel IP literal kabulü ve HTTP yönlendirme kapatma kontrolleri.
- **#417 güvenlik kanıtı:** V2 Main Production Security Gate run `44367839772` SUCCESS, merge commit `2c65e7f05e84a02f16c280d567f52d59579b7aed`. Önceki #417 kırmızı koşu `44366873405` üç eski test fixture'ındaki hostname kullanımından kaynaklandı; testler düzeltildi ve yeşil koşu doğrulandı.
- **Sınırlar:** `v2/turkish_media_sample_capture.py` yalnızca açıkça çağrılan tek akışta, en fazla 12 saniyelik örnek ve 17 saniyelik subprocess zaman aşımı uygular. DNS hostname'leri reddedilir; normal IPTV hostname bağlantıları bu modda kullanılamaz. Örnek yakalama tek başına Türkçe konuşma, OCR, altyazı, kesintisiz yayın veya İBO Player cihaz kabulü **kanıtı değildir**. Gerçek ASR/OCR çıkarımı, güvenli hostname çözümleme ve doğrulanmış kaynak kanıt zinciri **AÇIK**.
- **Koruma:** Ana İBO playlisti, YEDEKLER playlisti, ANA/TURK/YABANCI arşivleri ve EPG değiştirilmedi. 48 engelli kanal geri eklenmeyecek; 1003 sabit kuralı kullanılmayacak. Ayrı 2.500'lük İBO Player test/arşiv döngüsü bu dil kanıtı geliştirmesiyle karıştırılmayacak.
- **Sonraki işler (AÇIK):** Önce 13 prescan görevini tamamlayıp readiness gate doğrulamak; gerçek medya örneğinden izinli ve kanıtlı ASR/OCR çıktısı üretmek; FFmpeg örneklerinin güvenli depolama/temizleme ve DNS-hostname gereksinimlerini ayrı güvenlik incelemesine almak; yalnızca kanıtla Türk/Türkî/yabancı sınıflandırma ve kullanıcı onaylı arşiv taşıma. Geniş çaplı tarama veya otomatik playlist değişikliği yapılmayacak.


## 18 Kasım 2026 — PR #422 FFmpeg çıktı sınırı, doğrulama ve devir
- **Tamamlandı ve main'e birleştirildi:** PR #422 `security(v2): enforce media sample size limit while FFmpeg runs`; güvenlik koşusu `44377930613` (V2 Main Production Security Gate, run #1327) **SUCCESS**, merge commit `ed6bb51a5d73627ce8ef5fd313a226d2e4508401`.
- `v2/turkish_media_sample_capture.py` FFmpeg komutuna `-fs MAX_BYTES` sınırı eklendi; mevcut sonradan boyut denetimi korundu. `v2/test_turkish_media_sample_capture.py` komut sınırı ve fazla büyük çıktının reddedilip temizlenmesi için regresyon içerir.
- **Kapsam sınırı:** FFmpeg `-fs` bir işlem-içi çıktı sınırı önlemidir; güvenilmeyen ağ hedeflerini güvenli hale getirmez, gerçek AV/Türkçe dil kanıtı veya İBO Player kabulü sağlamaz. 13 prescan görevi kapanmış sayılmaz. Gerçek ASR/OCR, hostname güvenliği, canlı kaynak keşfi, EPG/kimlik ve cihaz kabulü AÇIK.
- **Koruma:** Ana İBO, YEDEKLER, ANA/TURK/YABANCI arşivleri, EPG ve 48 engelli kanal değiştirilmedi; 1003 kuralı kullanılmadı. Sonraki değişiklikler güvenlik SUCCESS olmadan main'e birleştirilmeyecek.


## 18 Kasım 2026 — #15 önceki altı hash denetimi ZATEN YAPILMIŞ (tekrar etmeyin)

19 Kasım güncellemesinde son iki adres de doğrulandı. Güncel sonuç dosyanın başındaki 19 Kasım kaydındadır.
- Mevcut main raporu: `v2/reports/task15-historical-url-hash-recovery-20261118.json`. Eski `6 eşleşmeyen` ifadesi **güncelliğini yitirmiştir**: 6 tarihî kimliğin adı ve SHA-256 değeri belirlenmiş; Arica TV, HTV Sports, Tooncast, Bir TV için 4 birebir tarihî adres eşleşmesi bulunmuş; Xinjiang TV 3 ve American Ninja Warrior için 2 birebir adres eşleşmesi açık. Eski dünya raporundaki 4.949 + ayrı arşiv/kaynaklarda doğrulanmış 4 = 4.953/4.955 **kanıt kapsamı**, ancak tek dünya raporunun kendi 4.949 sayısı değişmez.
- Arica TV resmî canlı sayfasında akış sunucusuna bağlantı görüldü; sayfada aynı tam adres gözlenmedi. Bu, yayıncı sahipliği için kesin kanıt değildir. Dört eşleşmeyi tekrar araştırma veya kanal araması başlatma.
- #15 **in_progress** kalır: iki exact-hash eşleşmesi ve bağımsız yayıncı sahipliği kanıtı eksik. Kullanıcı açıkça sistem tamamlanmadan yeni kanal araması/AV taraması yapılmamasını istedi. Kanal taraması gerektiren adımlar SON FAZA ertelendi. Ana İBO, YEDEKLER, arşiv ve EPG değiştirilmedi.


## 18 Kasım 2026 — #17/#18/#20 toplu mevcut kanıt mutabakatı (kanal araması YOK)
- Esas kaynak: `v2/reports/task17-18-20-bounded-retry-20261118.json` (zaten main üzerinde). 20.148 şifreli kuyruk kimliğinin 3.781'i iki playlistte eşleşiyor; ana İBO'da 333 eşleşme, ikinci listede 3.781 eşleşme (örtüşme nedeniyle toplanmaz). 3.781'in 15'i önceki denemede 17 girişimle test edilmiş; 1 TRT Kurdî AV, 8 HTTP404, 6 HTTP503. 3.766 eşleşmiş ama bu denemede işlenmemiş ve 16.367 bu iki listede eşleşmemiş kimlik açık. Önceden yapılmış 15 denemeyi veya 16/16 tarihî test paketini tekrar başlatma.
- Raporda `sealed_checkpoint_updated=false`; bağımsız gözlemlerin şifreli checkpoint'e güvenli, idempotent işlenmesi hâlâ açık. Şifreleme anahtarı veya gerçek checkpoint olmadan güncellendi iddiasında bulunma. 404 incelemesi, 503 gecikmeli yeniden denemesi, gerçek AV/cihaz kabulü SON KANAL TEST FAZINDA; kullanıcının açık talimatıyla şimdi kanal araması başlatılmaz.
- #17, #18 ve #20 görevleri mevcut kanıt korunarak `in_progress` tutuldu; ana İBO/YEDEKLER/ANA-TURK-YABANCI arşiv/EPG değişmedi. Diğer görevleri tekrar başlatma.


## 19 Kasım 2026 — #19 EPG güncel kanıt birleştirme takibi
- PR #457 (38b766ef44180f18679ee24dec0b7b6f974e2445) main dalına birleştirildi; aynı değişiklikler tekrar uygulanmadı.
- PR #455'in main ile çakışan güncel EPG düzeltmeleri, #457'nin başlık/benzersiz kanal kanıtı korunarak PR #458 altında iki dosyada birleştirildi: `v2/epg_integrity.py` ve `v2/test_epg_integrity.py`. Geçmiş program aralığı, en son bitiş zamanı ve güncel eşleşen program kaynağı raporu eklendi. Geçmiş programların güncel kanıt sayılmaması için regresyon testi eklendi.
- PR #458 Production Security Gate henüz SUCCESS vermeden birleştirilmeyecek. #454 logo PR'ı güvenlik FAILURE nedeniyle beklemede. #455 eski çakışan PR körlemesine birleştirilmeyecek.
- #19 tarihsel 303 EPG boşluğu bağımsız kanıt olmadan çözülmüş sayılmayacak. #17/#18/#20, #28–33 ve cihaz kabulü açık kalır. Ana İBO playlisti ve arşivler değiştirilmedi; genel kanal taraması başlatılmadı.


## 21 Kasım 2026 — Aşama 7 İBO Player cihaz kanıtı kabul altyapısı

- PR [#556](https://github.com/Madsc55/MADSC55-TV-V2/pull/556) squash ile main'e alındı: `4819b3b98074243a23b0a23bdb24c61e6fdca3a3`.
- Yeni `v2/ibo_device_acceptance.py` doğrulayıcısı, raporu yalnızca kullanıcının kesin ana playlist URL'sine, playlist SHA-256 değerine, cihaz/uygulama bilgisine, saat dilimli test zamanına, kategori/YEDEKLER/favori/EPG gözlemlerine ve kanal bazında video/ses kanıtına bağlar.
- `v2/test_ibo_device_acceptance.py` sentetik/offline testleri ve Production Security Gate entegrasyonu PR run `44841708299` üzerinde SUCCESS verdi. Önceki düzeltilmemiş commit run `44841668393` başarısızdı; son commit `12ff506eb3dea467f81e10d340813a7e1bb7174c` için başarılı koşu esas alınır.
- Doğrulayıcı tam rapor geldiğinde bile yalnızca `EVIDENCE_COMPLETE_REQUIRES_HUMAN_REVIEW` döndürür; `production_accepted=false` ve `device_playback_certified=false` sabittir. Sentetik fixture gerçek cihaz oynatımı kanıtı değildir.
- Ana playlist, kanal kayıtları, kategoriler ve arşivler değiştirilmedi; canlı tarama/oynatma başlatılmadı. Yeni playlist oluşturulmadı.
- **Açık kalan:** Gerçek İBO Player cihazından model/uygulama sürümü, test zamanı, ana playlist SHA-256, kategori/EPG ekranları ve seçilmiş kanalların gerçekten görüntü/ses verdiğine ilişkin kanıtlar henüz toplanmadı. Bu nedenle cihaz kabulü ve Stage 6/7 üretim teslimi açık kalır.


## 21 Kasım 2026 — Çalışma sırası ve ilerleme kaydı

- Kullanıcı talimatı: yapılmış/yapılmamış tüm işler kalıcı kaydedilecek ve açık işler sırayla tek tek tamamlanacak. Esas plan: `v2/tasks/WORK_ORDER_2026-11-21.md`.
- Başlangıçta denetlenen main Security Gate #44837457969 SUCCESS; arşiv kabul PR #551 run #44838963882 SUCCESS ve 12 arşiv regresyonu PASS. Canlı playlist yazımı yapılmadı.
- Özgün YEDEKLER AV raporu bulundu: run #44640007709, artifact #14587983768, `yedekler_av_audit.json`; 1.107 AV verified / 685 recheck. Rapor dosyası SHA-256 `30de600eca7d8e3140f423bb3fc248dc2f57df6ff031b0bf97276a9a861dba2c`; tarihî playlist SHA-256 `eee260cce3926caff18238f9583958b40475e362ce7650fb7fac51a66a84ee1c`; ZIP SHA-256 `d6fefd9dabc036302dcadf0e52fa66542c51d9032d9abf8aeb3e3b88233a9f73`.
- Kaynak commit `1e8bd6d46762366f151e1270cc767f598c8e63e8` ve güncel main'deki 1.792 YEDEKLER EXTINF+URL blokları sırası korunarak byte-byte aynı. Tam playlist SHA'ları farklı; diğer kategoriler değişmiştir. PR #547 importer önce tarihî kaynağı ve artifact'ı sabitleyip, sonra bu 1.792 blok eşitliğini doğrulayarak yalnız preview üretmek üzere güncelleniyor.
- #547 CI testlerinde ilk hata Unicode bytes literal idi; UTF-8 encode düzeltildi. Son düzeltme commit'i `c6a1b91842c4045ad502b62ade3936e4363cc88d`; yeni Actions sonucu kontrol edilecek. PR draft ve playlist değişikliği yok.
- 685 kayıt henüz tekrar taranmadı/taşınmadı; yeni scan yok. Tek ana playlist, 48 karantina, URL tekrar yasağı, 1003 kuralının uygulanmaması ve İBO 2.500 kullanıcı döngüsünün ayrılığı korunuyor.


## 21 Kasım 2026 — Ara kabul: eski AV kanıtı, FFmpeg ve mükerrer PR temizliği

- **Aşama 1 arşiv:** #551 birleşti. Arşiv regresyonları ve kanıt SUCCESS; bu, kullanıcının gerçek playlistinde bu inceleme tarafından yeni taşıma yapıldığı anlamına gelmez.
- **Aşama 2 özgün AV kanıtı:** [read-only run #44640007709](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44640007709) artifact **14587983768** ve tam `yedekler_av_audit.json` indirildi, ZIP ve dosya SHA-256 eşleşmeleri doğrulandı. Schema 1, 1.792 benzersiz URL kimliği ve 1–1.792 kesintisiz pozisyon; 1.107 video+audio decoded, 685 RECHECK_REQUIRED.
- **685 belirsizin ayrıntısı:** PROBE_FAILED 621; TIMEOUT 26; NO_MEDIA 23; AV_STREAMS_PRESENT (decode doğrulanmamış) 14; AUDIO_ONLY 1. **Hiçbiri kesin ölü ilan edilmedi.**
- #547 importer ve offline regresyonları main'e birleşti; main CI run [44842749390](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44842749390) SUCCESS. Ancak mevcut kayıtta özgün artifact'tan **gerçek preview+manifest üretiminin uçtan uca kanıtı henüz yok**; bu yüzden #497 üretim uygulaması tamamlandı sayılmaz, 685 kanala yeni test/taşıma yapılmadı.
- **Aşama 3 FFmpeg:** #543 birleşti; main CI [44842692873](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44842692873) SUCCESS. Bu kısa örnekte gerçek video+audio decode kabulüdür; 18.074 kanalın tümünün işlendiği veya İBO Player cihazda onaylandığı anlamına gelmez.
- **Mükerrer işler:** #514 ve #535'in ortak reconciler/test dosyaları mevcut main'de SHA eşitliğiyle doğrulandı; #535'in eski importer'ı #547 ile güçlendirildi. #514, #535 ve eski eksik-artifact notlu #552 gerekçeli yorumla birleştirilmeden kapatıldı.
- İşlem delili: [v2/reports/issue497-original-artifact-audit-20261121.json](v2/reports/issue497-original-artifact-audit-20261121.json). `v2/tasks/state.json` içinde yalnız yeni devir/gözlem alanı eklendi; 34 görev statüsüne ve ana playlist/URL/kategorilere dokunulmadı.
- **Sonraki tek adım:** #547 importer'ı kimlik ve SHA kilitleriyle gerçek mevcut artifact üzerinden yalnız read-only önizleme/manifest üretip doğrulamak; ardından ASR/OCR/WebVTT kanıt zincirindeki açık gerçek işleri ele almak.


## 21 Kasım 2026 — #497 raporundan gerçek önizlemeye uçtan uca doğrulama

- Gerçek kaynak: Actions run `44640007709`, artifact `14587983768` (`yedekler_av_audit.json`), kaynak dosya SHA-256 `30de600eca7d8e3140f423bb3fc248dc2f57df6ff031b0bf97276a9a861dba2c`.
- Gerçek işleme: `44842749390` run, `14681388150` artefaktı (`manifest.json` + `preview.m3u8`). Manifest SHA-256 `b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc`.
- Bağımsız ZIP denetimi: kanonik liste tam **18.912** kayıt; YEDEKLER **1.792**, TÜRK ARŞİVİ **424**, YABANCI ARŞİVİ **284**, ANA ARŞİV **15.574** ve diğer kategoriler **838**. Kaynak rapordaki 1.792 pozisyon/ad/URL-hash eşleşmesinin **1.792'si** güncel YEDEKLER ile doğru, 0 uyumsuzluk; 685 retry manifest hash'i kaynak belirsiz kayıtlarla aynı sırada ve benzersiz.
- **1.107 verified**, **685 uncertain**, **0 failed**; video+audio kanıtı 1.107 verified için mevcut, belirsizler kesin ölü ilan edilmedi. Belirsiz dağılım: 621 PROBE_FAILED, 26 TIMEOUT, 23 NO_MEDIA, 14 AV_STREAMS_PRESENT, 1 AUDIO_ONLY.
- Önizleme Git blob SHA-1 `f3d39e4522d27912fccd6e67240a10fd16c4923b` ve SHA-256 `18ac8386964e2f336105bb83f8f1be0af008b6b9ea83f679a2fd1ca582097abe`; main kanonik playlistin **aynı dosyasıdır**. Hiçbir kategori/sıra/URL değişmedi.
- PR #560 SHA kilidi güvenlik düzeltmesi CI PASS ile merge edildi. Önceki PR #561 envanter güncellemeleri başka merge'lerle çakıştığından, tek manuel salt-okunur preview workflow'u güncel main üzerine çatışmasız taşınıyor. Workflow dispatch sadece **mevcut raporu** indirir; stream probe/FFmpeg/new scan içermez. Gerçek retry ayrı aşamadır.



## 21 Kasım 2026 — YEDEKLER tek tetik ve Stage 4 capture güvenlik kapısı

- PR [#561](https://github.com/Madsc55/MADSC55-TV-V2/pull/561) main'e `0137e18a2df527afd3124b6bd01d953cae21112a` commit'iyle birleşti. Manuel `v2-yedekler-result-reconcile.yml` workflow'u mevcut 1.792 satırlık kanıtı yeniden indirir, hash/kimlik bağını doğrular, 1.107 verified + 685 uncertain için **salt-okunur** manifest ve önizleme üretir. PR Production Security Gate [#44843702938](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44843702938) SUCCESS. Bu iş akışı AV testi başlatmaz; 685 kanala yeni retry veya playlist yazımı yapmaz.
- PR [#571](https://github.com/Madsc55/MADSC55-TV-V2/pull/571) main'e `4b45245f094ffc1aba4e7ecff24f125d502f6d4e` commit'iyle birleşti. Mevcut `v2/turkish_media_sample_capture.py` FFmpeg çağrısında kontrol/boşluk/backslash ve URL authority percent-encoding reddi ile açık HTTP/HTTPS/TCP/TLS/crypto protokol allowlist'i eklendi; HTTP redirect kapalı tutuldu. Sentetik ve network kullanmayan testler [#44843819098](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44843819098) SUCCESS.
- Bu **DNS hostname çözümleme, IP pinning, HLS çocuk URL egress filtresi veya gerçek yayın örneği kabulü değildir**. `validate_url` DNS hostname'lerini reddetmeye devam eder; sadece FFmpeg protokol allowlist'i SSRF izolasyonu sağlamaz. Yetkili URL/kaynak ve ağ sınırları belirlenmeden bu engel kaldırılmayacak.
- Sonraki gerçek iş: Stage 4 için ağdan izole edilmiş, DNS/IP pinleyen, tüm alt kaynak isteklerini ve redirectleri denetleyen egress politikası ve offline regresyonları; ardından yetkili gerçek konuşma/altyazı örneğiyle ASR/OCR/WebVTT kanıt doğrulaması.
- Kullanıcının **testleri sona bırakma** kuralı geçerlidir: 18.074 tam tarama, 685 retry, 2.500'lük İBO cihaz testi başlatılmadı. Ana playlist, 48 karantina, ana/arşiv kategorileri ve 1.003 kuralı değişmedi. Bu iki PR kod/CI kabulüdür, canlı kanal veya cihaz kabulü değildir.

- PR [#567](https://github.com/Madsc55/MADSC55-TV-V2/pull/567) main'e `7bbefc113b02e25e0d8da1709273c39e9bbb4f12` ile birleşti: ilk 1.107 verified kaydı tekrar taramamak için 685 uncertain kimliğine bağlı, **manuel tetiklemeli ve playlist yazmayan** bounded AV retry + fail-closed reconcile kodu eklendi. Bu kabul yalnız kod kapsamıdır; yeni retry çalıştırması yapılmadı. Merge sonrası main Security Gate `44843984931` SUCCESS. #561 main gate `44843901219` ve #571 main gate `44843949176` de SUCCESS.


## 21 Kasım 2026 — #497 gerçek artefakt ve 685 belirsiz yeniden deneme için güvenli devir (kayıt)

- Denetlenen `main`: `7bbefc113b02e25e0d8da1709273c39e9bbb4f12` (#567 merge). Sonrasında çalıştırılan Production Security Gate: [44843984931](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44843984931) **SUCCESS**. Bu run'da #497 hedefli belirsiz retry çevrimdışı regresyonları **11/11 PASS**; otomatik FFmpeg canlı taraması değil.
- **Kaynak (gerçek, tarihsel):** [44640007709](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44640007709), artifact `14587983768` (`yedekler_av_audit.json`), dosya SHA-256 `30de600eca7d8e3140f423bb3fc248dc2f57df6ff031b0bf97276a9a861dba2c`. Kaynak JSON içinde **1.792 satır = 1.107 WORKING + 685 RECHECK_REQUIRED**; 685 kesin çalışmayan olarak sınıflandırılmadı.
- **Gerçek işleme çıktısı:** [44842749390](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44842749390), artifact `14681388150` (`v2-497-existing-audit-preview`). Arşiv içindeki `manifest.json` SHA-256 `b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc`; `preview.m3u8` SHA-256 `18ac8386964e2f336105bb83f8f1be0af008b6b9ea83f679a2fd1ca582097abe`, Git blob `f3d39e4522d27912fccd6e67240a10fd16c4923b`, güncel ana listenin blob değeriyle aynı. Manifestte tam **685** farklı `channel_sha256` kimliği var ve hepsinin durumu `uncertain`.
- **Playlist envanteri (yukarıdaki gerçek preview):** 18.912 toplam; ANA ARŞİV 15.574; YEDEKLER 1.792; TÜRK ARŞİVİ 424; YABANCI ARŞİVİ 284; diğer kategoriler 838. Toplam arşiv 18.074, ancak YEDEKLER tek başına 18.074 değildir. Tarihsel 1.792 ile bugünkü YEDEKLER 1.792/1.792 aynı EXTINF+URL kayıt ve sırasıyla eşleşti.
- **Birleşmiş PR'lar:** #560 (orijinal dosya hash kilidi), #561 (yalnız manuel/salt-okunur eski sonuç önizleme workflow'u), #562 (kanıt raporu), **#567 (yalnız 685 belirsiz için hedefli retry kodu)**. #567'nin güncel CI sonucu yukarıda başarılı. Kodda 1.107 doğrulanmış yeniden taranmaz; yalnız iki tekrarlanabilir deterministik medya hatası kesin başarısız sayılabilir. 11 çevrimdışı regresyon bu korumaları kontrol ediyor.
- **Gerçek yeni retry durumu:** Bu denetimde `YEDEKLER uncertain AV retry (685 only, read-only)` için gerçekleşmiş workflow run/üretilmiş yeni retry raporu görülmedi. Sadece elle tetiklenebilir; **çalıştırılmadı**. 685 belirsiz kaydın yeni AV sonucu **henüz bilinmiyor**. Çalışan 1.107 için mevcut kanıt tarihsel, cihazda güncel canlı oynatma garantisi değil.
- **Güvenlik ve sınırlar:** Tek ana `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8` playlisti korunmuştur. Bu not için kanal/URL/kategori taşınmadı, 48 engelli kanal geri eklenmedi, yeni playlist oluşturulmadı. İBO Player cihaz testi ayrı ve kullanıcı sorumluluğunda; 34 görev statüsü değiştirilmedi.
- **Devam noktası:** #567 kodu, güvenlik kapısı ve gerçek ilk manifest kabul edildi; **685 hedefli canlı yeniden deneme işlemi ayrı bir gerçekleştirme aşamasıdır**, tamamlanmış yazılmayacak. Tekrarlama/atlama yok; sonraki bağımsız öncelik #6 şifreli harici kasa gerçek geri-yükleme kanıtının doğrulanması ve kalan kabul engelleridir.


## 21 Kasım 2026 — Aşama 4 güvenli DNS örnek alma kodu ve açık HLS sınırı

- PR [#572](https://github.com/Madsc55/MADSC55-TV-V2/pull/572) **merge edildi**, commit `8e9e86b0a422a59b2cfccdd9d732c0a16b442c99`. PR CI [#44844424809](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44844424809) **SUCCESS**; 14 mevcut capture testi + 12 yeni DNS güvenlik testi PASS. Merge sonrası main CI #44844614127 ayrı izlenecek.
- `v2/turkish_safe_dns_capture.py` geliştirildi: tüm A/AAAA adreslerini genel/unicast olarak denetle, tek doğrulanmış IP'ye pinle, SNI/TLS sertifikasını orijinal hostname ile doğrula; 30x, özel IP, multicast, manifest, ffconcat ve aşırı boyutu reddet. `v2/turkish_media_sample_capture.py` DNS için yalnız indirilen yerel dosyayı, `file` whitelist ve sabit FFmpeg demuxer ile açar; hedef dosyanın üstüne yazmaz.
- Açık sınırlama: nested HLS/DASH alt istekleri henüz desteklenmiyor; her segment/anahtar için IP pinning ve egress kontrolü gerekir. Mevcut IP-literal FFmpeg modu whitelist kullansa da ağ firewall'u değildir. Aşama 4 bütünüyle bitti ilan edilmeyecek.
- Gerçek bir IPTV yayınına ağ örneği alma testi yapılmadı; ASR/OCR/WebVTT'nin gerçek Türkçe kanıtı, 685 retry, 18.074 medya doğrulaması, dış şifreli yedek kabulü ve İBO Player cihaz kabulü açık. Testler en son kontrollü aşamada.
- Tek ana playlist/URL/kategori/EPG değişmedi; 48 karantina kanalı geri gelmedi; mükerrer URL eklenmedi; yeni playlist açılmadı; 1003 kuralı yeniden uygulanmadı.
- Kanıt dosyası `v2/reports/stage4-pinned-dns-capture-20261121.md`, ayrıntılı ana çalışma planı `v2/tasks/WORK_ORDER_2026-11-21.md`. Sonraki iş güvenli HLS alt kaynak collector/egress izolasyonunu ve IP-literal eski modun kapısını tamamlamak.

## 21 Kasım 2026 — Aşama 5 / gerçek eski dünya raporu ile 18.074 YEDEKLER hash mutabakatı

- **Kalıcı devir noktası:** 1–4. aşamalardaki birleşmiş işler tekrarlanmayacak. #543 (FFmpeg AV), #547 (özgün 1.792 raporu) ve #565 (Türkçe örnek incelemesi kanıt zamanı/yöntemi) main'e birleşti. #547'nin son PR CI'ı `44842556117`, #565'in PR CI'ı `44843144422`: SUCCESS. #497 1.792'lik preview artefaktı `14681083208` üretildi; kullanıcı ana playlistine yazma yok.
- **Özgün dünya raporu, kaynak git ve ZIP SHA kanıtı:** run `42216075104`, head `062cf6ae9783803bb45b06efd4e877bcb6333f8e`, artifact adı `v2-grouped-av-evidence-42216075104`, ID `13524765368`; indirilen ZIP SHA-256 `6bec426291330c6b4b305e2871b721a25c44583f892c14d893472cdc3e80f87d`. Gerçek `final-worldwide-acceptance.json` dosya SHA-256 `41d96419250fc466786753b7d889503d0d4fc83fceb562d47eaf614a99624f0d`; `historical-worldwide-av-crosswalk.json` dosya SHA-256 `a108f9009a8f32d65920ec61e85c9a023f9e7aa169ba2aa858eceda2cc0551fe`.
- **Eski gerçek rapor içeriği:** 35.327 benzersiz dünya adayı; 13.884 AV decode, tarihsel 4.949 URL SHA eşleşmesi ve 3.080 tarihsel AV eşleşmesi. Bu rakamlar 18.074 başlangıç YEDEKLER kanalına doğrudan uygulanamaz. İBO Player onayı FALSE, konuşma dili doğrulaması 0, korunan ana playlist yazımı FALSE.
- **Kategori defteri mevcut main (salt-okunur):** `v2/yedekler_batch/state.json` özgün `18.074` kaydı referanslıyor ve ilk 2.500 durumunda `TEST=1.792, TURK=424, YABANCI=284` var. Beklenen güncel kanonik dağılım `YEDEKLER=1.792, ANA ARŞİV=15.574, TÜRK=424, YABANCI=284, OTHER=838, TOTAL=18.912`. Farklı tarihî snapshot'lar karıştırılmayacak.
- **Yeni hazırlanan kontrollü işlem:** `v2/yedekler_worldwide_crosswalk.py`, `v2/test_yedekler_worldwide_crosswalk.py` ve yalnız okuyan Production Security Gate aşaması, dünya raporunun URL SHA-256'larını özgün 18.074 envanter ve güncel 18.912 kayıtla eşleştirip `manifest.json` + `crosswalk.json` üretmek üzere ayrı branch'te. Özgün run, ZIP ve rapor hash'leri sabit; 2.500 durum kimliği, 838 diğer kategori, mükerrer URL ve kaynak/kategori uyumsuzluğu fail-closed. Eski rapordaki `PRIOR_RUN_HASH_ONLY_NOT_FRESH` gerçek yeni AV PASS diye yükseltilmez.
- **Henüz kesinleşmeyen:** 18.074 envanter üzerinde gerçek eşleşme sayıları, yeni Stage 5 CI/artefaktı ve gerekli son PR merge kanıtı. CI başarı/rapor ortaya çıkmadan bu aşamayı tamamlandı olarak işaretleme.
- **Değişmezler:** Tek ana `MADSC55_TV_IBO_CALISANLAR_TEST.m3u8` korundu; yeni playlist, yayın taraması, kanal silme/taşıma, 48 engelli kayıt geri eklemesi, 1003 kuralını yeniden uygulama veya eski 112–486/59–181 taşımasını yeniden yapma yok. İBO Player 2.500 kullanıcı testi bağımsız kalır.
- **Sıradaki tek adım:** bu branch için açık PR'da offline negatif testleri ve tam tarihsel artifact hash eşleştirme CI'ını çalıştır; `v2-stage5-historical-worldwide-crosswalk` artifact'ından kesin mevcut eşleşme sayılarını doğrula. Başarılıysa yalnız güvenli read-only kod/kanıt merge edilsin. 685 belirsiz kayıt yeniden taranmış kabul edilmesin.


### Aşama 5 ek denetim — canlı 18.912 satır ve 18.074 kaynak eşleşmesi

- GitHub blob `57d55f3a339099e741b33ecbb55fc0ef809d1d61` özgün `YEDEKLER_ARCHIVE.m3u8`: tam **18.074 kayıt ve 18.074 farklı URL**. Önceden yanlış kaynak olarak seçilen `d5291424da8c273d48395b0c261feb87ae1ebf72` tarihsel **18.912 satırlık tam playlist**, yalnız YEDEKLER arşivi değil; Stage 5 kaynak blob sabiti düzeltildi.
- GitHub main playlist blob `f3d39e4522d27912fccd6e67240a10fd16c4923b`: **18.912 kayıt, 18.074 farklı URL**. Bunların 838 korunan kanal URL'si, arşivde bulunan kayıtlarla bilinçli olarak örtüşüyor. Bunlar silinecek mükerrer arşiv kaydı değildir; karşılaştırıcı yalnız arşiv kategorilerindeki mükerrerleri reddedecek şekilde düzeltildi.
- Güncel main'e karşı **18.074/18.074 arşiv URL'si bulundu, kaynak sıra defterindeki hedef kategori uyumsuzluğu 0**. Kategoriler: YEDEKLER 1.792, ANA 15.574, TÜRK 424, YABANCI 284, OTHER 838. İlk 2.500 işlem durumları: TEST 1.792, TURK 424, YABANCI 284. Bu kategori/URL kimlik karşılaştırmasıdır, gerçek yayın AV kanıtı değildir.
- PR #585 ilk CI `44844890250` Stage 5 çevrimdışı test adımında Python paket import yolu nedeniyle **FAILED** (7/7 hata aynı `ModuleNotFoundError` kök neden); eski kaynak rapor taraması çalışmadı. `PYTHONPATH=v2:.` düzeltmesi commit `c410fbf889fabf4546f4b9f016535930153bfb79` ile eklendi. Başarı iddiası yok; yeni CI sonucu bekleniyor.


## 21 Kasım 2026 — Aşama 5 kapanış: gerçek dünya raporu / 18.074 tam hash mutabakatı

- **Uygulama birleşti:** [PR #585](https://github.com/Madsc55/MADSC55-TV-V2/pull/585), merge commit `cf4b28f16c25af59295c7ee13c3dc5f659585ce1`. PR Production Security Gate [run 44845062944](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44845062944) **SUCCESS**; offline negatif test, tam kaynak artifact crosswalk üretimi, arşiv/playlist invariants ve diğer regresyonlar geçti. Yeni main push run `44845291731` başlangıçta in_progress, ayrıca kontrol edilecek.
- **Tam kanıt:** workflow run `42216075104` exact tarihsel worldwide artifact ID `13524765368`; yeni read-only crosswalk Actions artifact `14682746793`, adı `v2-stage5-historical-worldwide-crosswalk`, indirilen ZIP SHA-256 `b995abbb3eca5726d63c1a311a2132c57ded83caf87ca11eee778fc27463692f`. ZIP `manifest.json` + tam 18.074 hash kayıtlı `crosswalk.json` içeriyor; yayın URL'leri yazılmadı.
- **18.074 özgün arşiv kaydı:** dünya raporuyla tam URL SHA-256 eşleşmesi **16.931**; eşleşmeyen **1.143**. Eşleşenlerden aynı dünya koşusunda çözülmüş ses+görüntü AV kanıtı **1.904**; yalnız eski koşudan aktarılmış hash-only **10.947**; AV kanıtı olmayan başka eşleşme **4.080**. Bu 1.904 tarihsel kanıttır, 2026-11-21'de yeni canlı yayın testi yapılmadı.
- **Güncel 1.792 YEDEKLER:** dünya raporunda **1.436** hash eşleşmesi; **356** yok. Tarihsel dünya koşusunda doğrudan AV decode **161**; eski koşudan yalnız hash aktarımı **863**.
- **#497 ile örtüşme:** özgün 20 Kasım AV raporunun 1.107 WORKING + 685 RECHECK_REQUIRED kimliğinin tamamı yeni hash haritasındaki 1.792 TEST kaydıyla **1.792/1.792 birebir eşleşiyor**. Belirsiz 685 kayıttan **20** eski dünya çalıştırmasında gerçek AV çözülmüş (bunların güncel rapor durumu: PROBE_FAILED 11, AV_STREAMS_PRESENT 5, TIMEOUT 4); **63** yalnız önceki hash-only; **208** dünya raporunda hiç yok. Eski 20 AV, yeni belirsiz sonucu otomatik geçersiz kılamaz; recheck kuyruğunda kalır.
- **Envanter ve ana liste:** orijinal `YEDEKLER_ARCHIVE.m3u8` blob `57d55f3a339099e741b33ecbb55fc0ef809d1d61` içinde **18.074/18.074 benzersiz URL**; main'de 18.912 satır ve 18.074 benzersiz URL (838 korunan kanal kaydı arşiv adresleriyle bilerek örtüşüyor). Özgün 18.074 arşiv URL'sinin **18.074'ü main'de mevcut**, hedef kategori uyuşmazlığı **0**. Kategoriler: YEDEKLER=1.792, ANA=15.574, TURK=424, YABANCI=284, OTHER=838. İlk 2.500 defteri TEST=1.792, TURK=424, YABANCI=284.
- **Sınırlar:** Gerçek kanal taraması, yeni playlist, otomatik Türk/Yabancı ataması, kanal silme/taşıma, ana liste değişikliği, İBO Player kabulü yok. 48 engelli geri alınmadı; 1.003 kuralı yeniden uygulanmadı; önceki 112–486 ve 59–181 taşımaları tekrar edilmedi. `v2/tasks/state.json`'daki 34 görev durumuna dokunulmadı.
- **Sıradaki çalışma:** Aşama 6'da eski kanıtları yeniden çalıştırmadan, 685 belirsiz kimliği `url_sha256` ve en yeni rapor zamanını esas alarak idempotent, sınırlı, salt-okunur retry/inceleme planına bağla; geçmiş AV kanıtı ile güncel kesin kanıtı ayrı tut. Canlı yayın ve cihaz testi son kapı, kullanıcı onayı olmadan liste yazımı yok.



## 21 Kasım 2026 — Aşama 6 kod kabulü: 685 belirsiz için salt-okunur plan

- PR #594 **merged**: `c17af7945921ba61f29c9d2e2918425e897c6cc8`. `v2/ibo_497_retry_plan.py`, tam olarak 685 tarihsel `uncertain/recheck_required` satırını kaynak run/artifact/rapor SHA-256, güncel ana playlist SHA-256, kanal bloğu SHA-256 ve URL SHA-256 ile bağlayan deterministik plan üretir.
- Plan yalnızca ilk denemesi olan belirsiz kayıtları alır; kaynak zaman damgasını korur, YEDEKLER sırasını takip eder, URL veya yayın adresi yazmaz. Aynı girdiler aynı `plan_sha256` üretir; farklı mevcut dosyanın üzerine yazmaz.
- PR #594 Production Security Gate run `44846469069` **SUCCESS**: retry-plan testleri, Stage 2/3, Stage 5, Stage 6, FFmpeg fixture ve Türkçe kanıt offline regresyonları geçti. Main'e birleşme sonrası gate `44846692188` kontrol anında devam ediyordu; son sonucu ayrıca kontrol et.
- **Önemli ayrım:** Plan kodu ve sentetik/çevrimdışı testleri kabul edildi. Tek tıklamalı `workflow_dispatch` henüz çalıştırılmadı; gerçek 685 satırlı plan artefaktı henüz üretilmiş değil. Canlı retry, yeni tarama, FFmpeg canlı oynatma, otomatik sınıflandırma, playlist veya arşiv yazımı yapılmadı. Her satır `PENDING_FINAL_TEST_AUTHORIZATION` durumunda.
- Aşama 4 güvenlik kodu DNS hostname ve public IP kaynaklarını aynı pinlenmiş indirme yoluna alır; FFmpeg yalnız yerel dosya görür. Çok parçalı HLS/DASH segment/anahtar toplayıcısı ve gerçek yayıncı örneği hâlâ açık. Bu yüzden 685 canlı retry kilidi kapalı kalır.
- **Sıradaki sıra:** Stage 5 18.074 hash-only crosswalk kanıtını satır bazında incele; özel şifreli kasanın gerçek, bağımsız harici restore kabulünü tamamla. Ardından güvenli HLS/DASH segment taşıma ve gerçek yayıncı örneği. 18.074 tam medya taraması, 685 canlı retry ve İBO Player kullanıcı testi son test aşamasına kadar bekler.


## 21 Kasım 2026 — Drive arşivi salt-okunur yapısal inceleme

- Mevcut MADSC55-TV-V2 — Independent Encrypted Recovery Archive klasöründeki MADSC55-TV-V2 stage4-24 acceptance archive.enc dosyası yetkili Drive bağlantısından okundu; dosya boyutu **7.832.688 bayt**.
- İndirilen baytların SHA-256 değeri 29f5498c3173b39afe5c4bee824e4423cc8229961fb5f7cbf26e402d449f4241; önceki nottaki hash ile eşleşti.
- legacy_drive_archive_audit.py yapısal kontrolü yeniden üretildi: 7.819 JSONL kaydı, her kayıtta schema 1, 12 bayt nonce ve ciphertext; 7.819 nonce benzersiz. **Yalnızca yapısal PASS.**
- Şifre çözme, kimlik/içerik doğrulaması veya restore yapılmadı. Bu dosya secure_archive.py Scrypt/AES-GCM tek-blob formatı ya da turk_authorized_vault.py Fernet kasası ile aynı format olarak varsayılmamalı. Uyumlu anahtar/şema ve bağımsız beklenen restore hash'i yok.
- Drive izin metadatasında dosya sahibi ve yedek servis hesabı görünüyor; herkese açık (anyone) izin gözlenmedi. Dosya değiştirilmedi.
- **#6 açık:** Yetkili anahtar ve doğru format uygulaması bulunmadan bağımsız şifre çözme/restore PASS denmeyecek. Sonraki adım formatla eşleşen anahtar erişimini ve beklenen hash kaynağını doğrulamak; ardından yalnız izole geçici hedefe restore ve kanal/URL hash karşılaştırması yapmak.


## 21 Kasım 2026 — KRİTİK DÜZELTME: 12 Kasım gerçek harici Drive restore kabulü

- Önceki “Stage4-24 Drive arşivi hiçbir zaman şifresi çözülmedi / restore test edilmedi” iddiası tarihsel olarak YANLIŞ. GitHub Actions run 43241168321 (12 Kasım) SUCCESS; bağımsız Drive restore job 131291179781 SUCCESS. Bu job mevcut Google Drive arşivinin revision 4 sürümünü ayrı runner'a indirdi, gerekli sırlarla kayıtları doğrulayarak restore etti ve kabul makbuzu üretti.
- Mevcut Drive dosyası MADSC55-TV-V2 stage4-24 acceptance archive.enc ile üretici artifact 13957249280 içindeki inventory.enc BAYT BAYT AYNI. Boyut 7.832.688, SHA-256 29f5498c3173b39afe5c4bee824e4423cc8229961fb5f7cbf26e402d449f4241. Kaynak ZIP hash 92766f43a713de6363577b6c179d9669e3d14ae3131e8e0efccd5f6c8007f369.
- Bağımsız restore artifact 13958867734 ZIP hash b84546022f16e1c1e6583ec132e650f80c09c3ba5ade4e547cba4c086200427c; accepted.json hash 66790f47497edab8e3a813e53ee6a606eaba70d34f3b450a325e1804ce1adf68. Rapor: restored_from=google-drive-independent-runner, Drive version 4, 7.819 restore edilmiş arşiv satırı, 4.955 korunmuş tarihsel kayıt, 7.769 aday, 46 kaynak ve 801 geçmiş AV sonucu. Kaynak receipt.json hash 7d29d1e96f1cdf69bc6310637711a8fa8ec7f03f55cbd3297d6c5f33dbf051f6.
- Yeni v2/stage4_historical_restore_verify.py yalnızca imzalanmış/pinlenmiş artifact ZIP hash, kaynak/restore makbuzları ve Drive şifreli baytlarını eşleştirir; yeni şifre çözme veya geri yükleme yapmaz. Üç özel dosya veya herhangi bir anahtar repoya eklenmedi.
- ÖNEMLİ KAPSAM: Bu kabul yalnız 12 Kasım tarihsel Stage4 canlı keşif envanteri şifreli Drive arşividir. Ayrı Türk yetkili özel URL kasası (issue #6, turk_authorized_vault.py, Fernet ve ayrı karar geçmişi) için gerçek harici yedek/restore kabulü HALA AÇIK. Stage4 dosyası #6 kasasının yerine kullanılamaz.
- 34 görev statüleri otomatik tamamlanmadı. Ana playlist, kanallar, kategoriler, arşivler değişmedi; 685 canlı retry, geniş tarama ve İBO Player cihaz testleri başlatılmadı.
- Kanıt: https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43241168321 ; rapor v2/reports/stage4_historical_drive_restore_provenance_20261121.json.


## 21 Kasım 2026 — #34 hız sınırı kapıları main'e alındı; gereksiz PR'lar temizlendi

- PR #600 merged: commit 49917175ee03965de1551c3edda70ac5f4042b0c, PR CI run 44889818997 SUCCESS ve main CI run 44889981141 SUCCESS. HTTP 200 içinde GitHub/Codeberg/GitLab rate-limit hatası döndüğünde salt-okunur keşif tanılaması aynı sağlayıcının sonraki sorgularını durdurur. Provider body/token çıktı olarak yayınlanmaz. Hata sadece bir sorguya indirgenir, kalan sorgular SKIPPED olur; normal boş sonuçlar başarılı kalır.
- PR #601 merged: commit d2843941b30c6dfbe053aad5f3b62de860b920b5, PR CI run 44890242563 SUCCESS. Gerçek ağ-etkin discovery_34.py kolektörü de HTTP 200 throttle cevabında fail closed, provider cooldown ve kalan beş sorguyu SKIPPED olarak kaydeder; 429/403 eski sağlam akış korunur. Main run 44890387099 bu kayıt anında çalışıyordu, sonucunu ayrı doğrula.
- Eski PR #500 (91 commit gerideki throttle fix) ve #215 (eski 429 devre düzeltmesi), yeni kod altında yinelenme olduğu için birleştirmeden kapatıldı. Salt-okunur devir notu PR'ları #576/#570/#506/#375/#363/#293/#262 kapatıldı. #280 ayrı izole M3U çıkaracağı ve kullanıcı ayrı test playlisti istemediği için kapatıldı; cihaz favorileri ve ana liste korunuyor.
- Hiçbir gerçek kanal keşif workflow_dispatch çalıştırılmadı; GitHub güvenlik koşuları yalnız offline fixture/metadata geçmiş artefakt testleri yaptı. Yeni playlist, kategori, kanal taşıması, arşiv yazımı yok. 48 yasaklı kanal geri gelmedi, ilk 1.003 koruma kuralı tekrar uygulanmadı. Canonical main playlist Git blob SHA f3d39e4522d27912fccd6e67240a10fd16c4923b değişmedi.
- KALAN gerçek kabul: Ayrı Türk-yetkili özel Fernet kasa #6 harici özel yedek + bağımsız gerçek restore kanıtı eksik (GitHub issue #6 21 Kasım'da kapalı görünse de onay kanıtı dosyası yok); güvenli çok kaynaklı HLS/DASH taşıma, gerçek Türkçe ses/altyazı, 685 canlı retry ve İBO Player cihaz testi kullanıcı final test aşamasına ertelenmiş durumda. Tarihsel Stage4 Drive restore PASS, ayrı Türk özel kasa #6 kabulü değildir.


## 21 Kasım 2026 — Açık PR ve issue temizliği, main mutabakatı

- Main HEAD `493e1699f45e6d893db46ff29690a86b7a8f06eb`, kanonik playlist blob `f3d39e4522d27912fccd6e67240a10fd16c4923b` (salt okunur doğrulandı).
- Birleştirilmeden kapatılan eski/mükerrer PR'lar: #200, #75, #57, #66, #620, #221, #216, #210, #206, #93, #83, #73, #67, #64, #60, #52, #44, #40, #11, #9. Tarihsel GitHub kayıtları silinmedi.
- Açık tutulan PR'lar: #618 (6 logo resmi kaynak doğrulaması bekliyor), #372 (182 Türkçe aday inceleme raporu, kesin sınıflama değil), #365 (eski test/arşiv dalı, otomatik merge edilmez). Eski `plan/18074-kanal-akilli-test-arsiv-20261117` dalı main'e göre 233 ahead / 329 behind; güvenlik ve kod eşdeğerliği incelemesi gerekir.
- Açık issue'lar #3, #4, #5, #6, #7, #8, #10, #497. #6 Türk özel Fernet kasa harici restore kanıtı eksik; #497 685 canlı retry güvenlik kilidi korunuyor. Önceki 685 satırlık plan artifact #14702596056 yeniden üretilmeyecek.
- GitHub commit workflow-run connector sorgusu yalnız PR-triggered ilk sayfayı verir; main push veya bütün başarısız Actions koşularının eksiksiz envanteri değildir. `493e1699` commit status listesinin boşluğu CI PASS anlamına gelmez. Eski başarısız run'lar aynı kodda güncel başarılı kabul olmadan çözülmüş ilan edilmez.
- Ana playlist, kategori, arşiv ve 34 kanonik görev statüsü değiştirilmedi. Canlı tarama ve İBO cihaz kabulü son aşamaya ertelendi. Kalan iş: #365/#372/#618 dosya incelemesi, eksiksiz Actions başarısızlık mutabakatı, #6/#497 bağımsız kabul kapıları.

### Actions başarısızlıklarının karşılaştırmalı job kanıtı (21 Kasım 2026)

- Run `41186910011`: `discovery-tests` FAILURE, `safety` SKIPPED; sonraki run `41186924198`: `compile`, `protect`, `discovery-tests`, `safety` SUCCESS. Tarihsel offline test hatası sonradan düzeltilmiş.
- Main run `43483992949`: `Verify suspended publishers, no cron and immutable IBO` FAILURE; sonraki main run `43484653370`: aynı iş SUCCESS. Eski fixture hatası sonrası başarılı kontrol var.
- PR run `44844890250`: aynı güvenlik işi FAILURE; sonraki PR run `44845062944`: SUCCESS. Import yolu düzeltmesi sonrası başarılı kontrol var.
- PR #622 run `44921917164` güvenlik işi bu kayıt anında IN_PROGRESS; başarılı sonuç henüz doğrulanmadı. Bunlar tespit edilen tarihsel koşulardır, tüm repository Actions geçmişinin eksiksiz envanteri değildir.


## 21 Kasım 2026 — son GitHub görev kaydı mutabakatı

- `main` denetim tabanı: `05da09ca8a2ab87550436df6c8cc43267d28e21a` (#622 squash merge). Ana playlist blob SHA `f3d39e4522d27912fccd6e67240a10fd16c4923b`; bu denetimde playlist değiştirilmedi.
- Açık PR yalnız **#365** (eski dal, güvenli modül karşılaştırması gerekli) ve **#618** (6 logonun gerçek kimlik ve URL doğrulaması bekliyor). #365'in karşılaştırma farkındaki 44 `v2/*.py` dosya yolunun 10'u main'de mevcut, 34'ü yok; dosya yokluğu işlev yokluğu değildir. Her ikisi de doğrulamasız merge edilmez.
- Açık issue yalnız **#497, #3, #4, #5, #6, #7, #8, #10**. #497 mevcut raporları otomatik güvenle işleme altyapısıdır; #8 son aşama kullanıcı İBO cihaz testi; #10 son aşama keşif ve gerçek AV. Mükerrer sayılarak kapatılmayacaklar. #3–#7 görevleri ayrı altyapı kabul sınırlarıyla issue başlıklarında ayrıştırıldı.
- Doğrulanmış tarihsel Actions failure → success: `41186910011` → `41186924198` (archive acceptance), `43483992949` → `43484653370` (Stage 6 offline package), `44844890250` → `44845062944` (Stage 5 hash crosswalk). #622 security run `44921994257` **SUCCESS**; canlı diagnostic **SKIPPED**. Bunlar tüm Actions tarihinin eksiksiz envanteri değildir.
- Eski/mükerrer 20 PR ve #372 daha önce **merge edilmeden kapatıldı**. Tek kanonik playlist kuralı; yeni playlist yok; 48 kaldırılmış kanal geri gelmez; canlı test en son. Hiçbir teknik kabul kanıtsız `DONE` yapılmadı.


## 21 Kasım 2026 — PR #624 birleşti; görev defteri güncellendi
- GitHub PR [#624](https://github.com/Madsc55/MADSC55-TV-V2/pull/624) `main` dalına squash-merge edildi: `406976ca22c9787daac7d7496a8d8d9cc2b92492`.
- Actions [44944789787](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/44944789787): Production Security Gate **SUCCESS**; canlı keşif işi **SKIPPED**.
- `v2/ibo_yedekler_archive.py` ve `v2/ibo_yedekler_assign.py`: tarihsel sabit 18.074 YEDEKLER koşulu kaldırıldı, isteğe bağlı `--expected-count` koruması eklendi. `v2/test_yedekler_current_count.py` offline regresyonu eklendi.
- Kanonik playlist blob SHA **değişmedi**: `f3d39e4522d27912fccd6e67240a10fd16c4923b`.
- Açık PR'lar: **#365, #618**. Açık issue'lar: **#3, #4, #5, #6, #7, #8, #10, #497**. Bunlar kanıtsız kapatılmadı. Eski/çift PR temizliği önceki kayıtlar uyarınca tamamlanmıştı.
- #497 **tamamlanmadı**: mevcut raporların otomatik ve güvenli içeri alınması/uygulanması ayrıca gerekiyor. #365 eski dalı doğrudan merge edilmez; #618 gerçek logo doğrulaması bekler. #8/#10 canlı İBO ve AV aşamaları en sona bırakıldı.


## 21 Kasım 2026 — eski PR #365 arşivlendi, teknik durum ayrıştırıldı
- `main` doğrulanan SHA: `b4b2a845c9f296545c0bb66272648177db369ea2` (#627 squash merge). PR #624, #625, #626, #627 birleşti; ilgili güvenlik koşuları sırasıyla `44944789787`, `44947424127`, `44949181505`, `44950371186` SUCCESS.
- PR #365 **birleştirilmeden kapatıldı**: büyük eski dalın güvenli işlevleri #624/#626/#627 ile seçici aktarıldı. Kalan özgün altyapı kabul maddeleri #3/#4/#5/#6/#7; son aşama canlı testler #8/#10. PR #618, gerçek logo eşleşmesi bağımsız doğrulama beklediğinden açık bırakıldı.
- Kanonik playlist SHA: `f3d39e4522d27912fccd6e67240a10fd16c4923b`, değişmedi. Ayrı playlist oluşturulmadı, canlı tarama yapılmadı.
- Açık issue sorgusu #497'yi artık döndürmüyor; önceki #497 kayıtları #624/#626 kanıtlarını içerir, fakat uçtan uca otomatik artefakt/karar defteri kabulü doğrulanmış sayılmaz. Açık issue sayısı 7. Tarihsel Actions başarısızlık envanteri henüz eksiksiz değil.


## 3 Aralık 2026 — Sahip onaylı dört paketli kalıcı yürütme programı

- Single canonical playlist and parts; no second playlist
- Never touch MASTER_TODO.md, old encrypted archive research, YABANCI ARŞİVİ or ANA ARŞİV records; no unauthorized deletion; preserve 48 banned and 685 SECURITY HOLD
- No live stream requests, FFmpeg or HLS tests in A/B/C; existing scans untouched
- One implementation PR per package; same head Offline CI and Production Security Gate success before merge; verify actual main physical result and record evidence in all three task files before advancing; no owner reapproval required for authorized scope
- If evidence or safe scope missing, remain in current package, record blocker; no fabricated completion; no bypass of security gates. Existing deleted archive index only if available, no old archive search. Unknown media stays provisional.

- Paket A (1, 2, 3, 4, 5, 9): Six metadata-only sources; append eligible Turkish/Turkic candidates to canonical YEDEKLER; dedup, exclusions, owner physical commands and authorized subset of 384 checkpoint without archive changes. Durum: in_progress.
- Paket B (6, 7, 8): Active Turkish/Turkic logo, 25 candidate tvg-id mappings, XMLTV and hourly metadata-only checks. Durum: pending.
- Paket C (14, 15): Issue 693 evidence-based formatting repair in authorized scope only; canonical playlist and parts integrity. Do not assume cause or alter protected archives. Durum: pending.
- Paket D (10, 11, 12, 13, 16, 17): Authorized safe live AV/language/quality and labels, preserve alternatives, synchronize records and close 905 only on proof. Durum: pending.

Başlangıç: Paket A / evidence_check. #925 merge fcd9512ac80be5e32a4cfa806417e9a5b6f8abcb; main Offline CI 47128666319 ve Security Gate 47128666286 SUCCESS. Fiziksel YEDEKLER yayını kanıtlanmadı. 47128666071 mevcut yabancı arşiv koşusu sorguda pending; müdahale yok. Önceki görev numaraları ve statüleri korunur. Bu kayıt yürütme planıdır, tamamlanma kanıtı değildir.


### 2026-12-03 — Boş tur yasağı

Boş tur yasağı: Her çalıştırmada mevcut PR ve kanıtları denetle; düzeltilebilir eksik varsa aynı turda kodu yaz ve PR aç veya mevcut PR dalını düzelt; aynı head iki kapı PASS ise merge et. Testler sürüyorsa, gerçek yetki/güvenlik engeli varsa veya fiziksel kanıt henüz yoksa bunu kaydet; sırf turu doldurmak için mükerrer PR açma veya güvenlik kapısını atlama.

Paket A: #927 main 96f747685a51; main CI 47146916177 ve 47146916164 PASS. Metadata-only CI bağlantısı bu düzeltme PR’ında; fiziksel yayınlama henüz doğrulanmadı.


### 2026-12-03 — Paket A fiziksel kısmi kabul

#928 merge 5e96aeae; #932 merge 59e14057, PR CI 47175194514/47175194838 PASS. Main CI 47175879508/47175879537 PASS; canonical build 47175879454 and safety 47175879521 PASS: 18332 channels, 22 SHA-bound parts. Receipt 47163255077: CBC Sport and Xezer TV appended provisionally to YEDEKLER, 0 deletions, 0 live tests. Main authorization result SHA256 55973fdcd850e0736ac63efc30aa8c86e0267903a1d6b1d4403c289e7a304c19. Dedup audit 3136 groups, 0 proposals. GitHub/GitLab/YouTube observed; Gist HTTP 403, Codeberg rate limit, official TV 74/193 page failures. Six-source acceptance and actual authorized 384 subset evidence remain open; Paket A stays in progress, B/C/D pending. No archive research or live stream tests authorized.

### 2026-12-03 — Kalıcı sahip kuralları (önceki çelişen talimatların yerine)

1. Mevcut engelleme listeleri ve koruma kayıtları sessizce uygulanır; kullanıcı mesajlarında sayıları veya koruma adlarını tekrarlama.
2. Altı kaynak keşfinde sadece Türk, KKTC, Azerbaycan ve Türkî TV adayları; açık yabancı, radyo, şifreli/DRM ve engelli kayıtları aday aşamasında ele. Metadata ile belirlenemeyen yayın durumu kesin kabul sayılmaz; canlı inceleme başlatma.
3. Kurulum A→B→C ile sınırlıdır. D ve tüm otomatik canlı görüntü/ses/dil/kalite/FFmpeg/HLS incelemeleri askıda; ancak kurulum bitince sahibin açık ve kapsamı belirli yeni talimatıyla çalıştır. C bitince saatlik yürütme durur.
4. Doğrudan OWNER kanal/kategori komutlarını tek mevcut playlist ve parts üzerinde, tekrar onay ve gereksiz ara iş akışı olmadan uygula. Yetki kapsamı, engelleme, bütünlük ve gerekli birleştirme kontrolleri korunur; medya testi yalnız açık talimatla.
5. PR #924 sabit 187 adayından yalnız mevcut kaynakla birebir eşleşen, filtrelerden geçen ve YEDEKLER'de URL'si bulunmayan kayıtları sona kopyala; kaynak kayıtlarını değiştirme veya silme. PR #934 bu işlem için açıldı.

Paket A açık; B/C sırada; D yalnız yeni açık sahip emriyle. PR #934 henüz fiziksel yayın kanıtı değildir.

### 2026-12-03 — PR #935 fiziksel kabul
187 kayıt YEDEKLER sonuna kopyalandı; kaynaklar korundu, silme ve canlı medya testi yok. Merge `f76033e52148d39d8b2a55eea2daafd040a12825`. Main build 47210863756, bütünlük 47210863727, güvenlik 47210863709, Offline CI 47210863866: tamamı PASS. Paket A sağlayıcı ve kalan yetkili kapsam eksikleri nedeniyle açık. Yalnız A→B→C; D beklemede.

### 2026-12-03 — Son sahip emri
YABANCI ARŞİVİ içindeki Türk/Türkî arama, tespit, kopyalama, taşıma ve ilgili 384 aday checkpoint işleri iptal edildi; arşiv olduğu gibi korunacak. Önceki 187 kopyalama tamamlanmış tarihsel işlemdir; tekrar edilmeyecek. Kalan dış kaynak keşif altyapısı ve OWNER işlemleri (A), Logo/EPG (B), #693 ve bütünlük (C) devam eder. D kapalıdır. Bu talimat önceki çelişen görevlerin yerine geçer; iptal edilen işler tamamlanmış olarak gösterilmez.

### 2026-12-04 — Paket B başlangıcı
Paket A entegrasyonları kuruldu; dış sağlayıcı erişim eksikleri açık kaydedildi (son metadata koşusu 47220224190). Güncel main üzerinden yalnız aktif Türk/Türkî TV kayıtları için eksik logo, tvg-id ve güncel XMLTV kanıtı hazırlanacak. Pasif/arşiv kapsamı dışarıda. Fiziksel uygulama kanıtı olmadan B kapatılmaz. Yeni işler güncel main üzerinden açılır; eski PR dalları kullanılmaz, mevcut güncel PR mükerrer açılmaz. B kabulü sonrası C; D kapalı.


### 2026-12-04 — Bölüm 1 doğrulama ara kaydı
#941 merge d7ae7b07775d48264c89621035e0aa79bfbd71a4, PR CI 47301920694/47301920625 PASS. #954 merge 44706bb276095d6037c23ac5ebe966be56c58f70, PR CI 47354727505/47354727506 PASS, main security 47355637962 PASS; main metadata job 145120132576 in progress at inspection. #955 merge 77044387bd8ed1c0f9e0c5c1655d06e3f199594e, PR CI 47356088619/47356088614 PASS: missing EPG IDs require independent publisher evidence. Historical #940 physical receipt: two metadata records, 61 programmes, zero deletions; not full current acceptance. Refresh active metadata receipt on reviewed main using [package-b-active-metadata]. No new playlist, archive changes or live media checks. Section 1 remains OPEN: provider access, current physical logo/EPG, #693 and final integrity/ledger reconciliation not fully verified. Section 2 remains disabled pending explicit owner order. Hourly schedule unchanged.

### 2026-12-04 — Güncel 1. Bölüm EPG kanıtı
#956 main `3514cb6`; main Offline CI 47358000094 ve Production Security Gate 47357999847 PASS. Package B job 145129971612 / artifact 15851124302: 141 aktif kayıt, 0 playlist değişikliği; güncel EPG 61 program, 6 süresi geçmiş slot yerine 6 gelecek slot. Tek ana playlist ve 22 parça birebir eşleşiyor (18.519 kayıt); cihazdaki İBO #693 görünümü bu kontrolden ayrı ve açık. Altı kaynak koşusu 47355637984 tamamlandı; Codeberg hız sınırı ve resmî TV 55/193 erişim sorunu açık. Bu PR yalnız EPG dosyasını ve üç görev defterini günceller; 1. Bölüm açık, 2. Bölüm kapalı, saatlik otomasyon değişmez.

### 4 Aralık 2026 — Aktif Türk kanalları ve İBO sayaçlarının kontrolü

#957 sonrasında ana daldaki rehber, doğrulanmış XMLTV çıktısıyla bayt düzeyinde aynı. TV4'ün 61 programı ana listedeki 24. ve 180. kayıtlara bağlı. Ana dal testleri başarılı. [Rehber](https://github.com/Madsc55/MADSC55-TV-V2/blob/286381f7f2039cd80b5d3d9ad5845354ff8f736a/madsc-epg.xml) · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/47360577448) · [Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/47360577338)

Logo ve EPG için yalnızca aktif kategorilerdeki, katalog ülkesi TR olarak doğrulanan TV kanalları işlenir. Yeni çıktı eksik logo ve tvg-id sayılarını, önerilen alan değişikliklerini ve gerçek programı olan kayıtları ayrı gösterir. [Kapsam ve testler](https://github.com/Madsc55/MADSC55-TV-V2/pull/958)

Ana dosya ile 22 parçası birebir eşleşiyor. 16 kategoride toplam 18.519 kayıt var. Diğer IPTV uygulamasında BELGESEL 19, YEDEKLER 1.708 ve ANA ARŞİV 1 görünüyor. Sahip İBO'da aynı kategori sırasını bildirdi. Güncel İBO sayaç teyidi ve kalan Türk kanallarının Logo/EPG kabulü açık. Bölüm 2 sahibin açık emrini bekliyor. [İBO takibi](https://github.com/Madsc55/MADSC55-TV-V2/issues/693)


### 2026-12-04 — Ek sahip emri: kalan işler ve iki yeni keşif kaynağı
Mevcut iş sırası ve saatlik otomasyon kesilmez. Bölüm 1 keşif adımına aşağıdaki açık görevler eklenir; mevcut ilerleme ve numaralar korunur. Yalnız Türkiye (TR) TV, yabancı/radyo/DRM hariç; yalnız yetkili açık kaynaklar. Bölüm 2 en sonda ve kapalı; stream/FFmpeg/HLS canlı test yok. İptal edilen yabancı arşiv işleri ve eski muafiyetler yeniden açılmaz.
- [ ] TR-37: General live-TV websites: discover authorized public Turkish TV M3U8 URL metadata without requesting streams or bypassing restrictions.
- [ ] TR-38: Public IPTV/M3U/M3U8/TR/Türkiye Turkish playlist websites and repositories: automatic metadata discovery, provenance, TR-only identity, dedup and existing exclusions.
- [ ] TR-39: Integrate both sources into existing hourly Section 1 discovery, bounded retry and provisional YEDEKLER publication; no live media tests.
- [ ] TR-40: Resolve Codeberg throttling, official TV 55/193 page failures, intermittent Gist access; verify provider acceptance.
- [ ] TR-41: Complete active TR-only logo/tvg-id/XMLTV physical acceptance, unresolved mappings and hourly metadata refresh.
- [ ] TR-42: Reconcile #693 current device evidence, single unparseable record, authorized owner transaction and ledger/final integrity acceptance; preserve protected archives.
Bölüm 2 bekleyen gerçek AV/dil/kalite, alternatif kalite sıralaması ve yetkili kapsamın canlı kabulü yalnız yeni açık sahip emriyle. #956 zaten main'de; #957 EPG kanıtı korunur. #693 ve #905 kanıtsız kapatılmaz. Bu ek plan uygulama veya tamamlanma kanıtı değildir.


### 2026-12-04 — Cross-audit follow-up / Section 1 owner execution order
#962 merged 449439bd; same-head Offline CI 47365625942 and Production Security Gate 47365625869 passed. Preserve completed items and current progress. Section 1 A discovery → B naming/OWNER → C active TR logo/EPG → D integrity/ledger only. Section 2 remains disabled, including old package D live tests. Hourly executor must read latest main, continue authorized work without reapproval, merge only same-head two gates PASS, record real evidence; pause only when Section 1 fully accepted and issue the owner's requested notification. Do not modify existing schedule or active scans from this PR.
- [ ] TR-43 (A): Verify all authorized TR discovery adapters preserve a single candidate snapshot, source-loss guard, per-source coverage, bounded Retry-After/resume and durable provenance; do not treat incomplete queries as successful.
- [ ] TR-44 (A): Reconcile authorized TR public source inventory from v2/reports/DEVIR_2026-11-01.md and task21-evidence-handoff; check public official YouTube live metadata and sustainable authorized URLs without sign-in/geo bypass or stream requests.
- [ ] TR-45 (C): Verify active TR logo identity using publisher branding and trusted catalog ID mapping; preserve uncertain fields; verify legacy EPG dependency before any migration (no legacy repository deletion).
- [ ] TR-46 (D): Reconcile #693 current owner count confirmation against current canonical SHA; keep device playback acceptance separate; reconcile final source coverage and evidence ledger.
Cross-audit sources: v2/WORK_PLAN.md, v2/README.md, v2/OPERATIONS.md, v2/docs/ runbooks, v2/tasks/ 12-stage and work-order plans, v2/reports/ DEVIR, task21, Stage C, logo, AV and checkpoint handoffs. Historical archive recovery, foreign scope and old manual batch instructions stay excluded; real media/device playback and new independent restore acceptance remain deferred to Section 2. One report pr391-logo-reconciliation_20261119.md returned 404; exhaustive non-Markdown audit not yet proven. Do not mark audit complete until remaining task-bearing records and missing file are reconciled. No playlist changes.


### 2026-12-04 — Sahip emri: dünya çapında Türk TV web keşfi
- [ ] TR-47 (Bölüm 1 A): Add bounded general web search discovery for authorized public Turkish TV metadata worldwide, across countries, languages and domains, using approved search APIs and public publisher/index pages. No geographic restriction on source location; only independently identified catalogue country TR television candidates. Search for Turkish TV, Türkiye canlı TV, IPTV/M3U/M3U8 and equivalent multilingual terms. Track query coverage, provenance, source authorization, deduplication, throttling/resume, and incomplete coverage. Never claim exhaustive internet coverage; no access-control bypass, stream requests, radio, DRM or foreign-channel admission. Integrate with TR-37–44 and existing hourly metadata-only pipeline; preserve existing protections and Section 2 lock. Implementation and actual provider acceptance remain pending.


### 2026-12-04 — Son sahip emri: dünya çapında Türk/Türkî kaynak grupları
Bölüm 1 A otomatik keşif kapsamı önceki yalnız TR kuralının yerine Türkiye, KKTC (CY-NORTH), Azerbaycan, Türkmenistan, Kazakistan, Özbekistan, Kırgızistan katalog TV kimlikleridir. Yabancı/radyo/şifreli/DRM/mükerrer URL hariç; yalnız izinli açık yayın metadata, büyük harf, geçici YEDEKLER sonu, AV doğrulanmamış etiketi. Logo/EPG kapsamı önceki aktif TR kuralında kalır. Çalışan tarama ve arşivlere dokunma. Bölüm 2 kapalı.
- [ ] TR-48: official broadcaster websites and official public YouTube live metadata for target origins.
- [ ] TR-49: GitHub, Gist, GitLab/snippets, Codeberg, Gitea/Forgejo (gitea.com, codefloe.com, notabug.org, git.disroot.org), Bitbucket, SourceForge, SourceHut (git.sr.ht), static *.github.io, *.gitlab.io, *.codeberg.page, *.pages.dev.
- [ ] TR-50: authorized public IPTV/M3U/M3U8/TR/Türkiye lists, community repositories, pastebin.com, rentry.co, dpaste.org and equivalent public text boards.
- [ ] TR-51: worldwide general live-TV websites and approved search APIs; authorized public metadata only, no stream fetching or access-control bypass.
- [ ] TR-52: connect each adapter to hourly Section 1 A; per-source coverage, provenance, independent catalogue identity, exclusions, bounded retry/resume, uppercase provisional append, same-head CI and actual acceptance. Existing six adapters retained; additional adapter implementation and live provider metadata evidence are pending. No claim of complete internet coverage.


### 2026-12-04 — Ek sahip emri: açık depolar ve izinli CDN aynaları
- [ ] TR-53 (Bölüm 1 A): Add Hugging Face (huggingface.co), GitFlic (gitflic.ru), GitVerse (gitverse.ru), Framagit (framagit.org), GitGud (gitgud.io), Launchpad (launchpad.net), Pagure (pagure.io), Gitee (gitee.com), Internet Archive (archive.org) to authorized public metadata source discovery inventory.
- [ ] TR-54: Verify authorized public list mirrors on githubusercontent.com (including raw.githubusercontent.com), cdn.jsdelivr.net and cdn.statically.io; respect provider quotas, access rules, provenance, freshness and canonical source identity. No promise of unlimited access or rate-limit bypass.
- [ ] TR-55: Evaluate iptv-org/iptv TR and AZ lists, Free-TV/IPTV, UzunMuhalefet/Legal-IPTV and SphinxRoot/IPTV for actual current availability, authorization and exact catalogue identity. Names are owner-supplied candidates, not verified endorsements. Do not fetch media or publish unknown/unauthorized streams.
- [ ] TR-56: Integrate verified sources into existing Section 1 A hourly metadata pipeline with bounded retries, source coverage, URL deduplication, uppercase provisional YEDEKLER append and existing exclusions. Target catalogue TV origins TR, CY-NORTH, AZ, TM, KZ, UZ, KG; foreign/radio/known encrypted/DRM excluded; unknown encryption is not verified clear. Section 2 remains disabled; no running scan, archive, or schedule changes. New adapters and actual acceptance remain pending.


### 2026-12-04 — Sahip emri: diaspora Türkçe TV keşfi
- [ ] TR-57 (Bölüm 1 A): Search worldwide foreign-country lists/sites for Turkish-language television, especially DE, NL, FR, BE, AT, CH, GB/UK, US, BG, GR, MK, XK, RU and other countries. Search EURO D, EURO STAR, SHOW TÜRK, ATV AVRUPA, KANAL 7 AVRUPA, TV8 INT, TRT TÜRK, TRT AVAZ, TGRT EU, YOL TV, CAN TV, ARTI TV, TÜRKSHOW, RUMELİ TV, BALKAN TÜRK; Turkish characters and TR/TURK/TURKISH/TÜRKÇE/AVRUPA/EURO are discovery hints. A foreign catalogue country is not itself a rejection reason. Exact catalogue URL and unique identity plus explicit Turkish language metadata or exact owner-named channel identity required for provisional admission; ambiguous name-only hints remain pending, not verified language. No actual speech/media checks before Section 2.
- [ ] TR-58: Apply same radio/known encrypted/DRM exclusions, authenticated URL block and duplicate protection, uppercase provisional YEDEKLER append; preserve archives, existing scans and schedule. Verify real authorized metadata coverage before closing. Section 2 remains disabled.


### 2026-12-04 — Bölüm 1 A: metadata entegrasyonu, doğrulanmış CI kanıtları
- #970 merged `b39127cec8351f5191eec9cff2dcc4810f3cc2f5`: TR/AZ fixed public list document adapter. PR Offline CI 47382864574, Production Security Gate 47382864572; main Offline CI 47383674035, Production Security Gate 47383674154: PASS.
- #971 merged `bf8ed412b75eb28bc3e64cd3d57a7227268edf55`: seven fixed list documents (TR/AZ/TM/KZ/UZ/KG and Turkish language); PR Offline CI 47384703799, Production Security Gate 47384704112; main Offline CI 47385520194, Production Security Gate 47385520174: PASS.
- #972 merged `89795087a71a2de13d564a6ab45d46b4a27a54ea`: exact feed language metadata join; PR Offline CI 47387710432, Production Security Gate 47387710387; main Offline CI 47388811074, Production Security Gate 47388811009: PASS.
- TR-38/55/56/57/58 remain open: authorized live metadata access, feed schema evidence, remaining source adapters and actual acceptance not established by offline CI. CY-NORTH remains with existing providers. No media or playlist changes in these PRs; Section 2 remains disabled.

### 2026-12-04 — Free-TV Türkiye metadata kanıtı
[PR #975](https://github.com/Madsc55/MADSC55-TV-V2/pull/975). Kaynak Git blobları: Free-TV/IPTV lists/turkey.md `0d82b9af90d38668c0c8ed7bfcea8a8a3f1e3c29`, iptv-org/api gh-pages streams.json `67ae5d770eacc9c25488bb25cc51679f386138c2`, iptv-org/database data/feeds.csv `77d2055e347c2fd8716df7bf809d5b806d44c609`. Gerçek kaynak içerikleri yerel adaptörle işlendi: 16 etkin satır, 13 tam katalog URL eşleşmesi, yalnız Türkçe feed metadata kontrolünü geçen 10 aday. 21 regresyon testi geçti. Üretim çalıştırıcısında ham kaynağa erişim ve nihai aday kabulü açık. UzunMuhalefet liste gövdesi doğrulanamadı; SphinxRoot için GitHub 403. TR-38/55–58 açık.


### 2026-12-04 — Bölüm 1 A: kaynak hata ve şema doğrulama kanıtı
- [#982](https://github.com/Madsc55/MADSC55-TV-V2/pull/982) merge `db4a0fafdf47c352f4384c903573ec6b0f832b98`: güvenli sağlayıcı hata kodları korunur, hassas exception ayrıntıları rapora alınmaz. PR CI 47419436352/47419436310 PASS; main CI 47420006504/47420006643 PASS.
- [#983](https://github.com/Madsc55/MADSC55-TV-V2/pull/983) merge `38b985adfc279f8a6b37a878556c76dcbd1a23e7`: açık proje ve Archive.org metadata şema doğrulaması, hatalı manifest izolasyonu regresyonu. PR CI 47420805079/47420805118 PASS; main güvenlik 47421109789 PASS, Offline CI 47421109791 son sorguda devam ediyor.
- TR-38/55–58 gerçek üretim erişimi, kaynak yetkisi ve aday kabulü açık; offline CI bunların kanıtı değildir. Bölüm 2 kapalı; playlist ve otomasyon değişmedi.


### 2026-12-04 — Bölüm 1 aktif Türk kanal adları
Altı mevcut aktif kayıt (ARAS TV, HABER61 TV, TV DEN; her biri iki kategoride) yalnız görünen adları büyük harf olacak şekilde düzeltildi. URL, tvg-id, logo, kategori ve kayıt sırası korunur. Aktif kategori parçalarında birden fazla veya eksik HTTP(S) URL içeren kayıt tespit edilmedi; tüm playlistte daha önce raporlanan ayrıştırılamayan tek kaydın konumu henüz doğrulanmadı, bu görev açık. Ana playlist 18.519 kayıt ve 22 parça ile SHA-256 doğrulandı; yeni ana dosya SHA-256 b7e46d2731d1ca851f9ac5cf8707d9af1246d2776b48751ca6e99a5d33dfdf19. Logo/tvg-id kaynak doğrulaması ayrı açık iş. Bölüm 2 kapalı, otomasyon değişmedi.


## 2026-12-05 — Son OWNER emri: 60 maddelik yürütme planı
Bu plan önceki çelişen iş sıralarına üstündür; güvenlik kuralları ve tarihsel kanıtlar korunur. #991 GitHub API ile kapatıldı; bu yalnız kilitli PR engelinin kaldırılmasıdır, kalan kod/playlist ve kabul işleri açık. Workflow değişikliği yasak. 1–45 sırasıyla yürütülür; 46–60 açık OWNER emrine kadar kilitli. Tek toplu PR üzerinde ilerle.

# MADSC55 TV V2 — KALAN BÜTÜN İŞLER

5 Aralık 2026 — Kalıcı çalışma programı

## 1. BÖLÜM — SİSTEM KURULUMU

### A — Otomasyon ve sistem

1. ✅ PR #991 kilitlenme sorununu gider.
2. ✅ Workflow dosyalarını değiştirme görevini iptal et.
3. ✅ Mevcut saatlik otomasyonu kullan.
4. Başarısız testlerin nedenlerini bul ve düzelt.
5. Kalan teknik eksikleri tek toplu PR altında tamamla.
6. Offline CI, Production Security Gate, merge ve fiziksel yayın zincirini doğrula.

### B — Arama kaynakları

7. GitHub, Gist, GitLab, Snippets ve Codeberg kaynaklarının erişim eksiklerini gider.
8. Resmî YouTube canlı yayın kaynaklarını tamamla.
9. Resmî TV sitelerindeki 55/193 erişim sorununu gider.
10. Genel canlı TV sitelerini, IPTV, M3U ve M3U8 liste sitelerini sisteme bağla.
11. Dünya çapındaki izinli internet arama motorlarını ve arama API'lerini entegre et.
12. Gitea, Forgejo, Codefloe, NotABug, Disroot, Bitbucket, SourceForge ve SourceHut kaynaklarını tamamla.
13. Hugging Face, GitFlic, GitVerse, Framagit, GitGud, Launchpad, Pagure, Gitee ve Internet Archive kaynaklarını tamamla.
14. GitHub Pages, GitLab Pages, Codeberg Pages ve Cloudflare Pages kaynaklarını tamamla.
15. Pastebin, Rentry ve Dpaste kaynaklarını tamamla.
16. Raw GitHub, GitHubusercontent, jsDelivr ve Statically CDN kaynaklarını tamamla.
17. IPTV-ORG, Free-TV/IPTV, UzunMuhalefet/Legal-IPTV ve SphinxRoot/IPTV kaynaklarını doğrula.
18. Bütün yeni kaynakların gerçek metadata erişimini doğrula ve mevcut saatlik keşif sistemine bağla.

### C — Türk ve Türkî kanal keşfi

19. Türkiye, KKTC, Azerbaycan, Türkmenistan, Kazakistan, Özbekistan ve Kırgızistan TV kanallarının keşfini tamamla.
20. Dünya çapında Türkçe yayın yapan diaspora TV kanallarını bul.
21. Almanya, Hollanda, Fransa, Belçika, Avusturya, İsviçre, İngiltere, ABD, Balkanlar, Rusya ve diğer ülkelerdeki Türkçe yayın kaynaklarını araştır.
22. EURO D, EURO STAR, SHOW TÜRK, ATV AVRUPA, KANAL 7 AVRUPA, TV8 INT, TRT TÜRK, TRT AVAZ, TGRT EU, YOL TV, CAN TV, ARTI TV, TÜRKSHOW, RUMELİ TV ve BALKAN TÜRK gibi kanalların kaynak kapsamını tamamla.
23. Yabancı isim taşıyan Türkçe TV kanallarının kimlik tespitini ve belirsiz aday inceleme sistemini tamamla.

### D — Otomatik kanal ekleme

24. Kaynak yetkisi, kanal kimliği, kaynak güncelliği, mükerrer kayıt, URL ve kapsam filtrelerini tamamla.
25. Kaynak kaybı koruması, kontrollü yeniden deneme, kaldığı yerden devam etme ve tek aday havuzu sistemlerini doğrula.
26. ✅ Yabancı dildeki yayınları, radyo, şifreli ve DRM yayınlarını keşif aşamasında ele.
27. Uygun yeni kanalları BÜYÜK HARF isimleriyle, görüntü ve ses doğrulaması bekliyor işaretiyle YEDEKLER kategorisinin sonuna fiziksel olarak ekle.
28. Saatlik otomatik keşif ve kanal ekleme sisteminin gerçek üretim kabulünü tamamla.

### E — İsimlendirme ve OWNER komutları

29. Yetkili kapsamdaki kanal isimlerini BÜYÜK HARF yap, gereksiz karakterleri ve biçim hatalarını düzelt.
30. ✅ Çözünürlük etiketleme altyapısını tamamla. Ölçülmemiş kalite etiketi verme.
31. ✅ M3U, EXTINF ve ayrıştırılamayan tek kanal kaydını düzelt.
32. OWNER kanal ekleme, silme, taşıma, kopyalama, isim, URL, logo, EPG ve sıra değiştirme komutlarının fiziksel kabulünü tamamla.
33. Kategori oluşturma, gizleme, sıralama, geri yükleme ve sıra aralığıyla işlem yapma komutlarını tamamla.
34. OWNER hızlı komutlarının gereksiz onay almadan tek ana playliste fiziksel uygulanmasını ve İBO Player görünürlüğünü doğrula.

### F — Logo, TVG-ID ve EPG

35. Aktif Türk TV kanallarının eksik ve yanlış logolarını düzelt. Doğru logoları ana playliste fiziksel yaz.
36. Bekleyen 25 tvg-id eşleşmesini doğrula ve uygun olanları fiziksel olarak ana playliste yaz.
37. Eksik ve yanlış tvg-id değerlerini, SD/HD kimlik uyuşmazlıklarını düzelt.
38. Aktif Türk TV kanallarının güncel XMLTV program rehberlerini tamamla.
39. EPG kaynak erişimi, saat dilimi, program zaman aralıkları ve eski EPG bağımlılığı sorunlarını gider.
40. Süresi geçmiş programların temizlenmesini, yeni programların eklenmesini ve saatlik logo/EPG güncellemelerini doğrula.

### G — İBO Player ve sistem bütünlüğü

41. İBO Player #693 kanal görünürlüğü, önbellek, filtreleme, eksik kanal, kimlik çakışması ve kategori sayısı sorunlarını çöz. Gerçek cihaz kanıtıyla doğrula.
42. ✅ Tek ana playlist ile parts dosyalarının fiziksel bütünlüğünü doğrula.
43. ✅ Eski 34 görev, 63 maddelik görev defteri, yeni TR-37–58 görevleri ve eksik tarihsel raporları uzlaştır. Bitmiş işleri tekrarlama.
44. Kalan bütün birinci bölüm işlerini tamamla. Testleri geçir, main dalına merge et, fiziksel sonucu doğrula ve üç kalıcı görev defterine kanıtları yaz.
45. Birinci bölüm tamamen bitince kurulum otomasyonunu beklemeye al ve kullanıcıya ikinci bölüm için emir beklediğini bildir.

## 2. BÖLÜM — GERÇEK YAYIN KONTROLLERİ

KULLANICININ AÇIK EMRİ GELMEDEN BAŞLATILMAYACAK.

46. Yetkili kapsamdaki Türk ve Türkî TV kanallarını ve YEDEKLER kategorisindeki uygun kanalları ayrı ayrı gerçek yayın testinden geçir.
47. Gerçek görüntü, ses, görüntü-ses uyumu, siyah ekran, donma, kesinti, açılış süresi ve yayın kararlılığını kontrol et.
48. HLS, DASH ve FFmpeg analizlerini tamamla. Gerektiğinde üç ayrı doğrulama turu gerçekleştir.
49. Yanlış kanal yayını, yalnız görüntü, yalnız ses, radyo, TV dışı, şifreli ve DRM yayınlarını tespit et.
50. Gerçek Türkçe ve Türkî yayın dillerini, çoklu ses dillerini, ASR, OCR, Türkçe altyazı ve WebVTT kontrollerini tamamla.
51. Gerçek çözünürlük, bitrate, kare hızı, görüntü ve ses kalitesini ölç.
52. Kanal isimlerine ölçülen gerçek çözünürlük etiketlerini ekle: 4K UHD, 1080P FHD, 720P HD, 576P SD, 480P SD ve diğer gerçek çözünürlükler.
53. Aynı kanalın bütün farklı yayın alternatiflerini bağımsız test et. En kaliteli ve kararlı yayını ilgili ana kategoriye taşı, diğer çalışan alternatifleri YEDEKLER'de koru.
54. Birebir aynı kanal ve akışa ait mükerrer URL kayıtlarını tekilleştir. Ortak URL veya sunucu kullanan farklı kanalları bağımsız değerlendir. Toplu engelleme yapma.
55. Ana kanalın tvg-id değerini koru. YEDEKLER'deki alternatiflere benzersiz tvg-id ver. İBO Player favori çakışmalarını gider.
56. Yayın kalitesi sorunlu, yalnız görüntü, yalnız ses, radyo, TV dışı ve ek inceleme gereken kanallara uygun işaretleri koy.
57. Ek inceleme gereken kayıtları sonuçlandır. Çalışmadığı kesinleşen yetkili kayıtları tek tek DELETED_BROKEN_ARCHIVE içine al. Silme nedenlerini ve kanıtlarını sakla.
58. Gerçek görüntü, ses ve özgün kaynak satırı kanıtlarını tamamla. Bağımsız S3 yedekleme ve geri yükleme kabulünü gerçekleştir.
59. Saatlik yayın sağlık kontrolü, otomatik kalite yönetimi, kesinti sonrası devam ve İBO Player gerçek cihaz oynatma kabulünü tamamla.
60. Nihai regresyon testlerini, fiziksel playlist bütünlüğünü, görev kayıtlarını ve #905 nihai sistem kabulünü tamamla.

## DEĞİŞMEZ ÇALIŞMA KURALLARI

- Yalnız MADSC55-TV-V2 üzerinde çalış.
- Tek ana playlist kullanılacak. İkinci playlist oluşturulmayacak.
- YABANCI ARŞİVİ'ne dokunulmayacak.
- Yabancı kanallar otomatik işlem kapsamına alınmayacak.
- Mevcut koruma kuralları sessizce uygulanacak.
- Workflow dosyalarına dokunulmayacak.
- Çalışan taramalara müdahale edilmeyecek.
- Boş tur yapılmayacak.
- Bitmiş işler tekrar yapılmayacak.
- İptal edilen işler yeniden başlatılmayacak.
- Mikro ve mükerrer PR açılmayacak.
- Düzeltilebilir eksikler aynı çalışma turunda giderilecek.
- Yetkili işlemlerde tekrar kullanıcı onayı beklenmeyecek.
- İki zorunlu test kapısı PASS olmadan merge yapılmayacak.
- Fiziksel uygulama kanıtı olmadan iş tamamlandı denmeyecek.
- Gerçek dışı test ve tamamlanma raporu verilmeyecek.
- Her turda güncel main ve üç kalıcı görev defteri kontrol edilecek.
- Yeni eklenen görevler kalıcı çalışma programına kaydedilecek.
- Birinci bölüm tamamlanmadan ikinci bölüm başlatılmayacak.

TOPLAM: 60 ANA GÖREV
1. Bölüm: 45 ana görev.
2. Bölüm: 15 ana görev.

Bu program önceki 210 maddelik ayrıntılı çalışma ve kabul kontrol listesinin birleştirilmiş sürümüdür. Tarihsel dosyalarda henüz doğrulanmamış eksikler tespit edilirse programa eklenecektir.

ÇALIŞMA EMRİ: Mevcut saatlik otomasyon bu sıraya göre ilerlesin. Birinci bölümdeki bütün eksikleri tamamlasın. İkinci bölüm kapalı kalsın.

PR #992: #991 dalındaki İBO sayaç karşılaştırması ve kayıt konumu denetimi regresyonlarıyla aktarıldı. Yeni tvg-id atamaları verilen XMLTV rehberinde ilgili kimliğe bağlı, geçerli zaman aralığı olan program gerektiriyor. Fiziksel logo/tvg-id yayımı ve güncel cihaz doğrulaması açık.

2026-12-05 — #992, 35–37. Ana playlistin ilk 12 kategori parçasındaki 868 kayıtta 257 boş tvg-id ve bir boş logo bulundu (09.KANAL 7 TÜRKNET). İncelenen Free-TV katalog kesitinde boş kimliklerden yalnız TRT COCUK 1440P QHD tam URL ile eşleşti; katalog feed etiketi SD. Bu sınırlı kesit, tarihsel 25 adayın listesi değildir. Yayıncı ve rehber doğrulaması açık. XMLTV ad eşleştirmesinde aynı kaynak kanalın çelişkili SD/HD etiketleri artık aday üretmez. İlgili 19 test geçti. Playliste yazılan logo/kimlik: 0.

2026-12-05 — #992 toplu Bölüm 1 doğrulaması. #991 kapalı, workflow değişikliği görevden çıkarıldı ve saatlik görev #992 / 1–45 sırasına bağlı (1–3). Ana dosya SHA-256 981ce3ff2c70e9c8f419ef046524f9e2fa9b46fdef7ff1d7dca8f19fbd0da7a4: 18.519 kayıt, 0 bozuk kayıt ve 22 parça birebir doğrulandı (31, 42). Resmî site dizini iki gerçek API yanıtıyla 298 katalog sitesi döndürdü. Bu sayı sitelerin tek tek erişilebilirliğini göstermez. Kaynak katalog Git blobları: channels.csv dee06378874f977f2a2a1842b80c995758caceaa ve feeds.csv 9546ba3a03ff06a04480c3d4e680d9c1cd7dc6dd. YouTube sorguları hedef ülkeler ve diasporaya uyarlandı, açık radyo ve şifreli adaylar elendi. 35 odak testi geçti. Fiziksel metadata hazırlığında DNS_UNVERIFIED; yeni logo/tvg-id yayımı ve güncel İBO cihaz gözlemi açık.


2026-12-05 — OWNER #994: 23 yeni TVG-ID atamasının tamamı, Production Security Gate tarafından kabul edilmeyen işlem olarak geri alındı. Tek ana playlist, parçaları, manifest ve önceki yetkilendirme kaydı main tabanıyla birebir korundu. 25 adayın yeniden değerlendirilmesi (23 yeni, 2 mevcut) açık; logo/TVG-ID için gerçek yayıncı ve yayın kanıtı gereklidir. OWNER Bölüm 2 (46–60) için açık izin verdi. Yalnız aktif Türk/Türkî kanallar ve YEDEKLER, yabancı arşiv hariç. Gerçek görüntü/ses/dil/çözünürlük, yayıncı kimliği, kalite sıralaması ve İBO favori çakışması kabulü açık. Bu kayıt test PASS veya fiziksel metadata yayımı iddiası değildir.
Paket 1 başlatıldı

## 2026-12-05 — Bölüm 1: defter mutabakatı (43)

- ✅ 1–3, 31 ve 42: #992 kanıtı, doğrulanan taban `cbf737c32d771e62795abdc9a1d22c9935e77b7e`. ✅ 43: tarihsel kayıtlar ve güncel açık işler aşağıdaki eşleştirmeyle ayrıldı.
- 29 açık: #989 yalnız altı fiziksel ad düzeltmesi; tüm yetkili kapsamın biçim temizliğini kanıtlamaz.
- Eski 1/7–10/24–26/34; 63’lük 29–36; TR-37–40/43–44/47–58 → Bölüm 1 B–D (8–28). #995 yalnız kaynak grup tanımları; erişim, köken ve fiziksel üretim kabulü açık.
- Eski 14/22/27; 63’lük 15–28; TR-42/58 → 32–34 ve 42. Doğrulanan playlist bütünlüğü işlem kapsamı, arşiv geri yüklemesi veya cihaz kabulü yerine geçmez.
- Eski 10/19; 63’lük 49–54; TR-41/45 → 35–40. #988 rehber yayımı, #993 aday kanıtı, #994 geri alınan 23 atama ve önceden dolu 2 aday ayrı kaydedildi. Fiziksel Kanal 7 logosu ve TVG-ID yayımı bu uzlaştırmada yapılmadı.
- Eski 3–6/28–33; 63’lük 57–59; TR-42/46 → 31, 41–42. #992 ve güncel taban: 18.519 kayıt, sıfır ayrıştırma hatası, 22 parça birebir. Eski İBO sayımları değişen playlist için yeni cihaz kanıtı değildir.
- MASTER_TODO ve v2/reports altındaki kaynak devir, task21, issue497 ve 1000/2000 paket kanıtları tarihsel olarak korunur. 34/34 eski kapanış (14 teknik/kapsam, 20 kısmi/idari) ve 4/63 onaylı tarihsel kapanış güncel teknik kabule taşınmaz. Eksik/erişilemeyen tarihsel kanıtlar ilgili açık maddelerde izlenir.
- Eski 12/13/15–21/28–33; 63’lük 37–48/55–56 → tarihsel kanıt ve kalan canlı/restore kontrolleri ayrı. Bölüm 2 (46–60) açık yeni emir gelene kadar kapalı; #994 içindeki izin notu güncel kilidi değiştirmez.

## OWNER — Kalıcı fiziksel manifest kuralı

OWNER KALICI KURAL: Her yetkili fiziksel ana playlist güncellemesinde (Türk/Türkî kanal ekleme, logo/EPG/TVG-ID, büyük harf ve OWNER işlemleri) aynı PR ve aynı commit içinde v2/ibo_authorized_change.json mevcut şemaya uygun gerçek base_sha256, result_sha256, operation, request ve channels ile üretilir. Güvenlik kodu ve workflow değişmez; aynı head Offline CI ve Production Security Gate PASS zorunludur. Manifest tek başına PASS garantisi değildir. Bölüm 2 kapalı.
Madde 35: KANAL 7 TURKNET logosu

TARİHSEL (saatlik görev iptal edildi; yürütme talimatı değildir) — TOPLU TEK SEFERDE BİTİRME: Her :52 turunda kanıtlı ve uygulanabilir TÜM hazır Bölüm 1 maddelerini aynı çalıştırmada topluca uygula; logo, büyük harf, yetkili kanal ekleme, EPG ve defter güncellemeleri dahil. Her fiziksel işlemde mevcut şemaya uygun gerçek önceki/sonraki SHA-256 manifestini aynı commit içinde üret; farklı işlem türleri gerekiyorsa aynı PR içinde ayrı geçerli işlem commitleri kullan, mevcut gate koşullarını koru. Aynı head iki zorunlu test PASS olmadan merge etme. Main sonucunu doğrula. 45/45 gerçek kabulde dur ve '1. Bölüm tamamen bitti, 2. Bölüm (46–60) için emrini bekliyorum' yaz. Bölüm 2 kapalı.

- PR #1000: KANAL 7 TÜRKNET logo işlemi güncel main üzerinde mevcut; eski dal güncel main ile eşitlenerek tekrar uygulanması önlendi. PR kabulü yeni CI sonucuna bağlıdır.


## OWNER — 2026-12-05 kapsam değişikliği
KANAL 7 TÜRKNET logo işi #1000 ile zaten main üzerinde tamamlandı (f494c697; CI 47571276608 ve 47571276613 PASS). Tekrar işlem yapılmayacak. Tarihsel 25 TVG-ID adayının fiziksel ataması OWNER emriyle kapsam dışıdır; mevcut değerler korunacak, bu adaylar için yeniden arama veya düzeltme yapılmayacak. Bu idari kapsam muafiyetidir, doğrulanmış eşleşme değildir. Diğer kalan Bölüm 1 işleri, özellikle 37–41 ve kaynak/OWNER işleri, devam eder; genel TVG-ID çalışması bu 25 adayın yeniden açılmasını gerektirmez. Bölüm 2 kapalı.


## OWNER — EPG kapsam muafiyeti (2026-12-05)
EPG/XMLTV ve EPG amaçlı TVG-ID işleri (37–40; 36 önceki muafiyet) OWNER emriyle kapsam dışıdır. Mevcut rehber ve kimlikler korunur; bu işler için yeni araştırma, düzeltme veya PR açılmaz. İdari kapsam kapanışı, teknik kabul değildir. #1008 kod düzeltmesi main üzerinde (1008c72c; CI 47573237246 ve 47573237179 PASS). İBO #693 (41) ve diğer kalan Bölüm 1 işleri devam eder; favori kimlik çakışması gibi EPG dışı İBO işleri muafiyet kapsamına girmez. Mevcut workflow ve playlist değiştirilmez; Bölüm 2 kapalı.


## OWNER — Zorunlu logo ve keşif kapsamı (2026-12-05)
35. madde zorunludur: yalnız yetkili Türk, KKTC, Azerbaycan, Türkî ve diaspora Türkçe TV kanallarının eksik, yanlış veya bozuk logoları doğrulanıp fiziksel ana playliste yazılır; yeni uygun kanallarda logo zorunludur. EPG/XMLTV ve EPG amaçlı TVG-ID işleri kapalı kalır. Yabancı dilde TV, radyo, şifreli/DRM yayın keşfi, eklenmesi ve logo işlemleri kapsam dışıdır. Yabancı arşiv değişmez. İBO #693 ve diğer kalan işler devam eder. Bölüm 2 kapalı.


## OWNER — 2026-12-06 manuel yürütme
Saatlik ChatGPT otomasyonu OWNER emriyle durduruldu; çalışmalar bu sohbetten manuel turlarla yürütülür. Otomasyon yeniden başlatılmaz. Önceki saatlik ve EPG talimatları tarihsel olup yürütme yetkisi değildir. EPG/XMLTV ve EPG amaçlı TVG-ID tamamen kapsam dışıdır. Logo zorunluluğu ve hedef kanal filtreleri korunur. #1012 ve #1013 main üzerinde iki zorunlu test PASS ile birleşti (47575443896/47575443984 ve 47575750970/47575751020); bu kod kabulü fiziksel logo kabulü değildir. #1014 fiziksel olmayan logo düzeltme hazırlığıdır; CI sonucu bekleniyor. Bölüm 2 kapalı; tek ana playlist, yabancı arşiv ve workflow koruması devam eder.


## OWNER — 2026-12-06 madde 35 kapsam kapanışı
✅ Madde 35, OWNER tarafından belirlenen Bölüm 1 kapsamıyla tamamlandı. İncelenen main: 654770bd9add7b023ac9c8987651fffe34b6f258. Aktif 868 kaydın tamamında logo alanı dolu; bu sayım mevcut logoların tek tek erişilebilirliği veya doğruluğu anlamına gelmez. YEDEKLER'de 790 logosuz kayıt bulundu; aktif kayıtlarla birebir ad ve URL eşleşmesi olan tekil logo adayı bulunmadı. Yedi ortak katalog kimliği tek başına bağımsız yayıncı kimliği kanıtı değildir. Tahminle logo atanmadı. OWNER emriyle doğrulanamayan yedeklerin logo kabulü Bölüm 2'ye ertelendi; Bölüm 2 başlatılmadı. #1000 fiziksel logo kabulü korunur; #1012–1014 kod ve CI kabulü fiziksel logo doğrulaması değildir. Bu turda playlist/parts değişmedi; yeni SHA-256 manifesti gerekmedi, mevcut manifest korundu. Kapanış sınırlı kapsam ve OWNER ertelemesidir, bütün logoların teknik doğrulaması değildir.


## OWNER — 2026-12-06 dış erişim kapsamı aktarımı
OWNER emriyle 7–23 ve 27–28 maddelerinin dış kaynak erişimi, canlı keşif, yeni kanal doğrulaması ve fiziksel ekleme/üretim kabulü Bölüm 2'ye aktarılmıştır. Bu maddeler Bölüm 1 için idari kapsam kapanışıdır; teknik tamamlanma değildir. Bölüm 2 başlatılmaz. 24–26 depo içi filtre, retry/resume ve kapsam regresyonları, 29–30 isim/etiket altyapısı, 32–34 OWNER ve 41 İBO işleri açık kalır. İBO cihaz kabulü kanıtsız kapatılamaz. Main ab2363eaa840a0af84b8b961ffd33acccecbbd42 üzerinde 868 aktif kayıt adında Türkçe büyük harf, baş/son boşluk ve ardışık ASCII boşluk denetiminde 0 hata görüldü. YEDEKLER'de küçük harfli kayıtlar mevcut; yetkili kayıt kimliği ve fiziksel manifest doğrulanmadan toplu değişiklik yapılmadı; 29 açık. #1016 iki zorunlu test PASS (47628722098, 47628722099) ve main merge ile 35 sınırlı kapsamda kapalıdır. Otomasyon kapalı, EPG iptal, yabancı arşiv ve workflow değişmez.


2026-12-06 — #1024: 30. madde Bölüm 1 kod kabulü. Kaynak çözünürlük etiketinden ölçülmemiş kalite sınıfı türetilmesi engellendi. PR head 76eaaa28306dc30ca7dc6163d364c7419683c6c6: Offline CI 47640380078 ve Production Security Gate 47640380048 PASS. Main 678f6f6625f42fadc7e011b9fb8d3dcdcdb315cd: Offline CI 47640539571 ve Production Security Gate 47640539548 PASS. Gerçek yayın ölçümü Bölüm 2 kapsamındadır; playlist değiştirilmedi. 29 ve 32–34, 41 fiziksel kabulü açık.

## Bölüm 1 — Tek toplu OWNER işlemi

OWNER ad düzenleme ve sıralama artık ilgisiz kategori başlıklarını yeniden yazmaz; yalnız kayıt sayısı değişen kategoriler sayılır. Ad düzenlemesi CRLF satır sonunu korur; parts ve giriş manifesti SHA-256 ile doğrulandı. Bu değişiklik üretim playlistine dokunmaz; 29, 32–34 ve 41 teknik kabulü açık. 40 hedefin kesin kayıt listesi doğrulanmadan kapsam dışı kayıtlar değiştirilmez.

### Madde 29 — Güvenlik kararı ve saklanan yama

18 kesin YEDEKLER adı düzeltmesi eb2345e’de hazırlanıp SHA-256 ve playlist bütünlüğü doğrulandı. Production Security Gate bu sınırlı isim güncellemesini reddetti. OWNER güvenlik koduna dokunulmamasını istedi; fiziksel yama ayrı saklama dalında kaldı, main’e alınmadı. 29. madde açık. Uygulanabilir OWNER kod düzeltmesi bu PR’da bağımsız yürütülür; cihaz ve üretim kabulü iddiası yok.

### Bölüm 1 — Sıralı sistem kabulü

Öncelik: 24–26 → 32–34 → 41 → 44–45. 29 ayrı engelde; güvenlik kodu, workflow ve ana liste değiştirilmez. 24–26: bozuk URL/ad, yabancı dil, radyo, DRM ve engelli kayıt uygun sağlam adayı durdurmuyor; kesinti sonrası şifreli kuyruk ve tekrarlı çalıştırma yerel senaryoda doğrulandı. 32–34: taşıma manifesti sayaç değişen diğer kanalları değil, yalnız seçilen kayıtları içerir; üretilen parça ve SHA-256 yerel olarak geri okundu. Üretim işlemi, dış erişim ve İBO cihaz kabulü yapılmadı; teknik/cihaz açıkları korunur. İkinci bölüm kapalı, yürütme manuel.

### Bölüm 1 — Üretim kanıtı ve OWNER kapsamı (6 Aralık 2026)

- Taşıma: #943, #944 ve #990; kopyalama: #935; logo düzenleme: #1003; kategori içi sıralama: #946. Fiziksel merge ve iki zorunlu kontrol her PR için doğrulandı. Güncel main’de SDM TV, YEDEKLER’in son kaydı. Bu kanıt bütün OWNER komutlarının üretimde test edildiği anlamına gelmez.
- OWNER kararı: Şu anda kategori gizlenmez. Gizle/geri yükle üretim uygulaması sistem tamamlandıktan sonraya ertelendi; #1019 çevrimdışı sıra ve kayıt koruma kanıtı olarak tutulur. Başka kanal veya kategori işlemi için açık komut gerekir.
- #41 İBO cihaz karşılaştırması: SHA-256 `57007db45e96c7d9e33e483e8d169ee54914fdd780b85cc473c59b9d8e844984`; 18.519 kayıt, 22 parça, 16 kategori, 0 bozuk kayıt. Ana liste sayaçları BELGESEL 19, YEDEKLER 1.709, ANA ARŞİV 1. Bunlar cihazdan alınmış sayılar değildir; güncel cihaz görünümü ve varsa favori davranışı ayrı doğrulanır.
- Ana playlist, İBO kimlikleri, workflow ve güvenlik kapısı değişmedi. Bölüm 2 kilitli; saatlik görev kapalı.

### Madde 41 — İBO cihazında kategori sayaçları (6 Aralık 2026)

Sahibin mobil oynatıcı kategori ekranlarında 16 kategorinin sayacı ve 18.519 toplam kayıt görüldü. Güncel main ana playlistinin SHA-256 `57007db45e96c7d9e33e483e8d169ee54914fdd780b85cc473c59b9d8e844984` değerine karşı tüm kategori sayıları karşılaştırıldı: fark yok. BELGESEL 19, YEDEKLER 1.709, ANA ARŞİV 1. Bu kanıt cihazda liste görünürlüğü ve sayımı doğrular; cihazın yüklediği dosyanın SHA-256 değeri, eski önbellek farkının nedeni, favori etkileşimi ve canlı oynatma kanıtı değildir. Gerçek oynatma çalıştırılmadı; 2. Bölüm kilitli. Fotoğraflar repoya eklenmedi.

Madde 26, Bölüm 1 yazılım/çevrimdışı kapsamı: kaynak metadata alanında doğru/1/yes bayrakları aynı değerlendirilir; yanlış ülke/dil türü ve radyo/DRM girişleri geçerli adayı durdurmaz veya kabul edilmez. 73 odak testi geçti. Canlı kaynak erişimi, bilinmeyen DRM için gerçek medya denetimi ve fiziksel yayın kabulü Bölüm 2 kapsamındadır; başlatılmadı.

Madde 24, Bölüm 1 çevrimdışı doğrulama: İki OWNER girişinde aynı kesin URL ve kanal kimliği filtresi uygulanıyor. Belirsiz, kapanmış, yerine yeni kanal geçmiş, kapsam dışı veya engellenmiş kayıtlar yayıncı kontrolüne ulaşmıyor. Tek başına kaynak metadatası yayıncı kanıtı değildir. 106 odak testi ve make test geçti. Dış kaynak güncelliği canlı olarak doğrulanmadı; 24 açık, Bölüm 2 kilitli. Ana playlist, workflow ve güvenlik kapısı değişmedi.

Madde 25, Bölüm 1 çevrimdışı doğrulama: kaynak okumasında yasaklı HTTP 403, kalıcı DNS hatası ve geçersiz veri yeniden denenmiyor. Geçici hatalar mevcut bekleme sınırlarına uyularak en çok üç istekle sınırlandı. Kuyruk, devam ve kaynak kaybı fixture testleri dahil 120 odak testi ve make test geçti. Dış kaynakta canlı kabul çalıştırılmadı; 25 açık, Bölüm 2 kilitli.

32–34, çevrimdışı OWNER kabulü: mevcut veya yeni kategoriye ekleme komutunda HTTPS logo adresi zorunlu. Ekleme ve silme makbuzları yalnız seçilen kanalı ve giriş/sonuç SHA-256 değerlerini içeriyor. Silinen kayıt şifreli arşivde aynı baytlarla doğrulandı; yalnız silinen kategorinin sayacı güncellendi. Fiziksel OWNER çıkışında EPG/TVG-ID değişikliği reddediliyor. 45 odak testi ve make test geçti. Üretim işlemi yapılmadı; gerçek logo erişimi, cihaz ve güvenlik kapısı kabulü doğrulanmış sayılmaz. Ana playlist, workflow ve güvenlik kodu değişmedi; Bölüm 2 kilitli.

Madde 41: İBO içe aktarma denetimi virgüllü adları eksiksiz okuyor, başlık/sayaç farkını ayırıyor ve birden çok TVG-ID’yi çakışma kanıtı saymıyor. Kaydedilmiş cihaz sayıları ana listenin aynı SHA-256 sürümünde 16 kategori ve 18.519 kayıtla eşleşiyor; ayrıştırılamayan kayıt yok. YABANCI ARŞİVİ’nde iki biçim uyarısı var: 4016. kayıtta iki TVG-ID, 11404. kayıtta bitişik nitelikler. Yabancı arşiv ve ana playlist değiştirilmedi. 46 odak testi ve make test geçti. Cihazın gerçek dosya özeti, eski önbellek farkının nedeni, favori etkileşimi ve canlı oynatma doğrulanmadı; 41 açık, Bölüm 2 kilitli.

44–45, salt okunur kapanış denetimi: `PYTHONPATH=v2:. python -m v2.section1_acceptance` ana listeyi 22 parçadan birebir doğruluyor; son fiziksel işlem makbuzunun SHA-256 sonucu aynı, 18.519 kayıt ve İBO’da 16 kategori sayımı eşleşiyor. 35 odak testi ve make test geçti. #1032, #1033 ve #1034 için tam PR head seviyesinde Offline CI / Production Security Gate sonuçları tekrar doğrulandı: 47661779640/47661779634, 47663540531/47663541038, 47663880270/47663880291. Denetim kapanışı engelliyor: 4, 5, 6, 24, 25, 29, 32, 33, 34 ve 41 hâlâ açık; 44–45 kapatılmadı. 19 Bölüm 2 aktarımı ve 5 EPG kapsam iptali teknik tamamlanma değildir. Ana liste ve yabancı arşiv değişmedi; saatlik otomasyon ve Bölüm 2 kapalı.

OWNER (6 Aralık 2026): mevcut SDM TV kaydının YEDEKLER’de 1709. sıradan 1. sıraya taşınması. URL, diğer kayıt baytları ve kategori sayıları aynı. Önce: 57007db45e96c7d9e33e483e8d169ee54914fdd780b85cc473c59b9d8e844984; sonra: 7f068db20b07024c1b37a545d4d3027368bd53a49423829c949342f11aa9b88b. Yayıncının https://sdmtv.com.tr/logo.png görüntüsü doğrulandı ancak logo ve sıra değişikliğini birleştiren aday zorunlu güvenlik kontrolünden geçmedi. Bu işlem yalnız sıralamayı içerir; logo uygulanmadı. 22 parçanın yerel bütünlüğü doğrulandı. Canlı test yapılmadı.

OWNER 6 Aralık: Kalıcı logo kuralına izin verildi. Yalnız ana dalda önceden onaylanmış, kesin kayıt ve yayın URL’si SHA-256 ile eşleşen Türk/Türkî/Türkçe TV kayıtlarının boş logo alanı doldurulur. Logo aynı resmî yayıncı sitesinde doğrulanır; kayıt sırası, kanal adı, yayın adresi, TVG-ID ve yabancı arşiv değişmez. Doğrulama kaydı ve fiziksel yayın ayrı PR’larda ele alınır; değişiklik kendi yetkisini ekleyemez. İlk doğrulanmış kaynak SDM TV’nin resmî logosu; bu PR logo yazmaz. 39 güvenlik testi ve make test geçti; workflow ve 2. Bölüm değişmedi.

İlk fiziksel logo uygulaması: SDM TV’nin boş logo alanı, ana dalda önceden onaylanmış https://sdmtv.com.tr/logo.png ile dolduruldu. YEDEKLER birinci sırası, yayın URL’si, kanal kimliği, 18.519 toplam kayıt ve diğer kayıtların baytları korundu. Önce: 7f068db20b07024c1b37a545d4d3027368bd53a49423829c949342f11aa9b88b; sonra: 217bad9a4c1b3e62114e09b7d469f9bac4b2e5b2862ca209ca0c33bcbc1dc44c. 22 parçanın yerel bütünlüğü doğrulandı. Cihaz oynatma ve Bölüm 2 çalıştırılmadı.

YEDEKLER logo çalışması, ilk toplu yayın: TRT 2, TRT AVAZ, TRT GENC, TRT SPOR, TRT SPOR YILDIZ (iki ayrı yayın kaydı) ve TRT TÜRK. TRT’nin resmî logo galerisindeki 6 PNG ile 7 boş logo alanı dolduruldu. Önce: 217bad9a4c1b3e62114e09b7d469f9bac4b2e5b2862ca209ca0c33bcbc1dc44c; sonra: 1ddcc3248feb5cd622d071413c806f01d39b99138db5e2cb2e81c3a90baeff2a. Ana liste 18.519, YEDEKLER 1.709 kayıt; yayın URL’leri, sıra, kimlikler, yabancı arşiv korundu. 22 parçanın yerel bütünlüğü doğrulandı; kalan logosuz kayıtlar için kimlik ve resmî logo eşleştirmesi gerekiyor. Canlı test yapılmadı.

YEDEKLER logo çalışması, ikinci toplu yayın: AS TV, Lalegül (iki kayıt), TV8, Jambyl, Sport+ Qazaqstan, Cheksiz TV ve Semei. Kamuya açık katalogda kesin yayın URL’leri ve dil alanları, yayıncının kendi sitesinde sunulan 7 logo ile eşleştirildi; 8 boş logo alanı dolduruldu. Önce: 1ddcc3248feb5cd622d071413c806f01d39b99138db5e2cb2e81c3a90baeff2a; sonra: 22cb30fad20669441a4b9c885b2e4c8426bacc29be904f1e19d430227f954209. Toplam 18.519, YEDEKLER 1.709 kayıt; yayın URL’leri, sıra, kimlikler, yabancı arşiv korundu. 22 parçanın yerel bütünlüğü doğrulandı. Canlı test yapılmadı.

YEDEKLER logo çalışması, üçüncü toplu yayın: Diyanet TV (iki kayıt), DMAX, Sözcü TV’nin resmî YouTube kaydı, TRT Spor, İctimai TV, BIZ Cinema ve BIZ TV. Yayıncı veya kesin katalog eşleşmesi ve gerçek logo dosyasıyla 8 boş logo alanı doğrulandı. Önce: 22cb30fad20669441a4b9c885b2e4c8426bacc29be904f1e19d430227f954209; sonra: 66ea530b07d5fd7381dd25e3805f3745b9f28dcfb70dd94e830c6146c2efb2d9. Toplam 18.519, YEDEKLER 1.709 kayıt; yayın URL’leri, sıra, kimlikler ve yabancı arşiv korundu. 22 parçanın yerel bütünlüğü doğrulandı. Gerçek oynatma veya Bölüm 2 çalıştırılmadı.

OWNER: YEDEKLER’deki logo alanı boş veya yok olan 766 kaydın tamamı kategorinin ilk 766 sırasına alındı. Logosuz 766 kayıt ve logolu 943 kayıt kendi önceki sıralarını korur; SDM TV logolu grubun başında, YEDEKLER’de 767. sırada. Hiçbir kayıt baytı, logo, yayın adresi, TVG-ID veya başka kategori değişmedi; YABANCI ARŞİVİ korundu. 18.519 kayıt ve 22 parça birebir doğrulandı. Önce: 66ea530b07d5fd7381dd25e3805f3745b9f28dcfb70dd94e830c6146c2efb2d9; sonra: 41c30c1e5dd9356d4064fdf63478489491bbb11840230127f463ff86390ae177. Oynatma testi yapılmadı.

YEDEKLER logo çalışması, dördüncü toplu yayın: 24 TV, Çiftçi TV (iki kayıt), Dost TV (iki kayıt), İlke TV, Kanal B, Lalegül TV, Meltem TV, Number 1 Türk, Number 1 TV, Semerkand TV ve Yol TV. Yayıncı sayfaları ve ana listedeki aynı yayın kimlikleriyle doğrulanmış 13 boş alan dolduruldu. YEDEKLER’de 753 boş alan kaldı (tümü kapsam içi değildir). Önce: 41c30c1e5dd9356d4064fdf63478489491bbb11840230127f463ff86390ae177; sonra: 5e068ef6f06126e04ad1dfde7bca2a913e2b2d59d790413e728933d79fa5fc6f. Toplam 18.519, YEDEKLER 1.709 kayıt; yayın URL’leri, sıra, kimlikler, logolu alanlar ve yabancı arşiv korundu. 22 parçanın yerel bütünlüğü doğrulandı. Canlı test yapılmadı.

OWNER: YEDEKLER’de görünen adı ayrı TR önekiyle başlayan 345 kayıt TÜRK ARŞİVİ sonuna taşındı (308 `TR:`, 37 `TR `). TRT gibi TR öneki olmayan adlar seçilmedi. YEDEKLER 1.364, TÜRK ARŞİVİ 348; ana liste 18.519 kayıt ve 22 parça. Yalnız bu iki kategori ve sayaçları değişti; ad, logo, yayın adresi, TVG-ID ve diğer kategoriler byte düzeyinde korundu. Bu taşıma şifreleme sınıflandırması değildir. Önce: 5e068ef6f06126e04ad1dfde7bca2a913e2b2d59d790413e728933d79fa5fc6f; sonra: f4d754aba4dacde8aff89171f1a159767daea7940d33bab9cb9ff00983772b13.

YEDEKLER logo çalışması, beşinci toplu yayın: 24 TV, Euro D (2), Eurostar, HT Spor, Sports TV (3), TLC (2), TV Den ve TV4. Yalnız yayıncı veya kurumsal yayıncı grubunun orijinal görsel dosyalarıyla 12 boş alan dolduruldu. #1048 sonrası YEDEKLER’deki 411 boş alandan 399’u kaldı (tümü kapsam içi değildir). Önce: f4d754aba4dacde8aff89171f1a159767daea7940d33bab9cb9ff00983772b13; sonra: 9059354f2485301c7cf16e9309d3de52ba0c51fee6ce2b578ee902570054ca71. Toplam 18.519, YEDEKLER 1.364 kayıt; sıra, adres, kimlikler, logolu alanlar ve bütün arşivler korundu. 22 parçanın yerel bütünlüğü doğrulandı. Canlı test yapılmadı.

YEDEKLER logo çalışması, altıncı toplu yayın: Aqjaiyq, Aqtobe, Atyray, Ertis, Kokshe, Qostanai, Qyzyljar, Saryarqa, Qyzylorda ve Ontustik. Yayıncının kendi sitelerinde doğrulanan orijinal PNG marka görselleriyle 10 boş alan dolduruldu. YEDEKLER’de 389 boş alan kaldı (tümü kapsam içi değildir). Önce: 9059354f2485301c7cf16e9309d3de52ba0c51fee6ce2b578ee902570054ca71; sonra: d0db9a59a115379b0e598f276825c5bc3ac956a188ae53cb76e3594445ab0472. Toplam 18.519, YEDEKLER 1.364 kayıt; sıra, adres, kimlikler, logolu alanlar ve bütün arşivler korundu. 22 parçanın yerel bütünlüğü doğrulandı. Canlı test yapılmadı.
