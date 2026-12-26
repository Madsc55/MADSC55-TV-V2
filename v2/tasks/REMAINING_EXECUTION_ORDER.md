## 23 Aralık 2026 — Adım 1–6 teknik kurulum tamam (doğrulanmış kapanış)

MAIN `695882507728b3888d700010df6f95f0dba2cb30` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51301240542) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51301240548) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51301240538)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1544 head dc1fcf7faa1b45396caa0cb34017014ffc182314: üç PR ve üç MAIN zorunlu test PASS; resmi Adım 6 tamam. Bu son kayıt yalnız doğrulanmış kabul makbuzudur; yeni teknik kapsam veya kanal işlemi değildir.
- 59 aktif kurulum kaleminin 94 hedefli çevrimdışı testi PASS. 32 yalnız teknik madde tamamlandı, 27 harici/cihaz/gerçek yayın kabulü pending, 3 iptal/kapsam dışı. 27 ikinci bölüm maddesi kilitli.
- Tek playlist 18.058 kayıt, 22 parça: 24/24 ana veri ve 13/13 bağımsız YEDEKLER/arşiv Git blobu değişmedi. Gerçek kanal araması/testi, yazma, harici restore veya #905 kapanışı bu kayıtla başlatılmadı; Adım 7 ayrı OWNER emriyle.

## 23 Aralık 2026 — Adım 6 teknik kurulum kabulü

MAIN `6acf7f7967b2dc700def34f3426b3b53a6c267c6` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51297355935) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51297356002) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51297355979)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

SETUP-ITEM-EVIDENCE-20261223: 4fc0b434a47ceaabc735b76812def6ca2c6910d48aba3020b8bee256c12e9d3e | offline=59 | external_pending=27 | live_locked=27

- #1538–#1543 gerçek PR ve MAIN üç zorunlu kontrol kanıtları state.json içinde head/merge ve run kimlikleriyle kayıtlı; eski #1542 Paket B çalışması 51293511407 kanal testi başlamadan iptal, #1543 MAIN run 51297355942 eski audit işi SKIPPED, offline köprü PASS.
- Kurulum başı ile karşılaştırma: ana playlist + 22 parça + manifest 24/24 Git blob aynı; bağımsız YEDEKLER ve arşiv kapsamı 13/13 Git blob aynı.
- 59 aktif kurulum maddesinin her biri için 94 ayrı hedefli çevrimdışı test PASS, madde bazında test adları state.json içinde. 32 yalnız teknik kurulum maddesi kod/test bakımından kapalı, 27 harici kabul bekliyor; bunlar canlı kaynak/kimlik/logo, harici şifreli geri yükleme, OWNER gerçek işlem ve İBO cihaz kabulüdür; üretim kabulü değildir.
- 37 saatlik otomasyon iptal, 49 AWS S3 iptal, 55 eski sistem mutabakatı kapsam dışı; EPG/XMLTV ve yabancı kanal işlemleri iptal/yasak.
- 63–89 (27 canlı kabul kalemi) ve resmi Adım 7–9 ayrı OWNER emrine kadar KİLİTLİ. Yeni kanal araması, mevcut canlı yayın testi veya fiziksel işlem yapılmadı.
- Adım 6 yeni PR ve MAIN aynı commit'te üç zorunlu kontrol PASS olduğunda teknik kurulum kapanır; hiçbir cihaz/harici canlı kabul veya Issue #905 kapanışı varsayılmaz.

## 23 Aralık 2026 — Adım 4 doğrulandı; Adım 5 güvenlik ve bütünlük

- Adım 4: #1541 MAIN dc4b53e186d02509873df220fded0b906ca68a4a; PR 51287463578 / 51287463550 / 51287463512; MAIN 51288559882 / 51288559438 / 51288559398 PASS. Gerçek harici restore ertelendi; yeni yedek alınmadı.
- Adım 5: eski medya, canlı keşif ve fiziksel işlem CLI girişleri ortak OWNER kurulum kilidini kullanır; sentetik self-test ile salt-okunur istek doğrulaması ayrı. Parts build ve command-branch işleri kurulum sırasında iki literal false korumasıyla kapalı; Security Gate yeniden açılmasını reddeder.
- Manifest şema/tür, çift JSON alanı, sıra ve parça hash doğrulaması; kanonik URL envanteri tamamen ayrıştırılır, receipt ayrı doğrulanır. Kesinti kurtarma disk readback sınırlandırıldı, FIFO açılışı beklemez. Playlist, 22 parça, arşivler ve otomasyon değişmez; kanal arama/yayın testi yok.
- Adım 5 teknik kapanışı PR ve MAIN üç zorunlu kontrol PASS olduğunda; Adım 6 görev defteri ve kurulum nihai kabulü sırada.

## 23 Aralık 2026 — Adım 3 doğrulandı; Adım 4 arşiv ve kurtarma

- Adım 3: #1540 MAIN be53268af540aa6e9c716e2c37544349efc94e53; PR 51284360921 / 51284360954 / 51284360929 ve MAIN 51285388158 / 51285388117 / 51285388135 PASS.
- Adım 4: mevcut Google Drive yedekleri tekrar alınmaz. İki bağımsız pinli receipt ağ bağlantısından önce doğrulanır, iki saklanan revizyon okunup şifresi çözülür, ardından tek izole kurtarma dizini atomik oluşturulur; yarım çift, hatalı 2. dosya ve çakışan hedef kabul edilmez.
- Karar hafızası orijinal şifreli gözlemler, kararlar ve receipt ile aynı atomik, üzerine yazmayan doğrulanmış dizin yoluna bağlandı. Türk yetkili kasası doğrulanan şifreli baytları aynen ve özel izinle kurtarır; çift JSON alanı reddedilir.
- Gerçek anahtarlı dış restore OWNER tarafından ertelenmiş durumdadır; sentetik test gerçek kabul değildir. Yeni Drive yedeği, kanal arama/testi, playlist/arşiv değişikliği ve otomasyon yok. Adım 4 teknik kapanışı üç PR ve MAIN zorunlu PASS sonrası; sonra Adım 5.

## 23 Aralık 2026 — Adım 2 doğrulandı; Adım 3 teknik kaynak bağlantısı

- Adım 2: #1539 MAIN 8f81a0d45f2d626d0fba9b6f4cdba2acfb1d9481; PR 51207567550 / 51207567504 / 51207567556; MAIN 51208434439 / 51208434512 / 51208434469 PASS.
- Adım 3: Forgejo ve SearXNG önceden incelenmiş sabit varsayılan adresleri; Forgejo misafir metadata yolu, Codeberg ortak kota koruması. KKTC resmî yayıncı dizini yalnız nötr bağlantı kanıtı. Ortak motor ve mevcut kaynak raporu tek gözlem kullanır; gerçek arama kabulü ileri aşamaya kalır.
- Ana ve bağımsız YEDEKLER dışlama girdileri tam ayrıştırılır; eksik/bozuk kayıt ağ isteği başlamadan durdurulur. Kanal araması ve yayın testi kapalı; hiçbir playlist/arşiv değişikliği yok.
- Adım 3 ancak üç zorunlu PR ve MAIN kontrolü PASS olunca kapanır. Sonra Adım 4.

# DEĞİŞTİRİLEMEZ KALICI HAFIZA ANAYASASI

## 23 Aralık 2026 — Adım 1 doğrulandı; Adım 2 OWNER teknik zincir

MAIN `49f41baa86c59b448406293c6b034519fe79a113` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51196320911) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51196320873) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51196320879)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- Adım 1 #1538 exact PR ve MAIN üç zorunlu çalışma PASS; resmi dokuz adım korunur, 08.23 TSİ sağlık işlerinin iki koşulu false. 1.015 yerel test. Canlı test, keşif, fiziksel liste yazma yok.
- Adım 2: Türkçe kesin sohbet komutları mevcut ortak OWNER grameri ile tekil ve 2–10 sıralı replays; taşı/kopyala/sırala + kesin isim/logo seçiminin birleşik işlemi. URL, ekleme, silme, arşiv ve kategori yönetimi için yalnızca doğrulanmış işlemin kapsamını ve revizyonu bağlayan güvenli önizleme. Genel URL değiştirme yolu imzalı aynı kanal onarım kanıtı olmadan kapalı; gerçek OWNER eklemesi güncel şifreli arşiv/karar ve bağımsız YEDEKLER engel kontrolünden geçer.
- OWNER fiziksel teklif dosyaları Adım 1 atomik izole hazırlık yolunu kullanır. Resmi dokuz adım /owner-status çıktısına eklenir; kurulum kilidi iki üretim gönderim yolunda ayrı OWNER emrine kadar açık kalır. İBO, canlı yayın, fiziksel yayınlama ve #905 kabulü çıkarılmaz.
- Adım 2 teknik kapanışı yalnız exact PR ve MAIN üç zorunlu kontrol PASS olduğunda; sonra Adım 3. EPG, S3, saatlik otomasyon ve yabancı kanal işleri kapalı.

## 23 Aralık 2026 — OWNER onaylı resmi 9 adımlık plan: Adım 1

MAIN `66c27dd122d070e8b90c6ed28de3bb48de32cd3c` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51188034169) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51188034180) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51188034602)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1537 exact PR/MAIN üç zorunlu çalışma PASS; imzalı izole URL onarımı, şifreli kişisel aday hazırlığı, üç defter mutabakatı. Canlı test veya fiziksel ekleme yapılmadı.
- OWNER: kurulum tamamlanana kadar her türlü mevcut yayın testi ve yeni kanal keşfi durdurulur. 08.23 TSİ sağlık iş akışında her iki işin koşulu false; tam workflow güvenlik kontrolü ve regresyon yeniden etkinleştirmeyi reddeder.
- Adım 1: playlist, parçalar, manifest ve değişen şifreli arşivler izole kardeş dizinde birlikte, atomik dosyalarla yazılır; bütün baytlar ve yeniden birleştirme kontrol edilmeden çıktı yayımlanmaz. Kesinti ve son hedef çakışması testleri; canonical listeye veya Drive'a hiçbir yazma yok.
- Adım 1'in kapanışı ancak ilgili exact PR ve MAIN üç zorunlu kontrolü geçtiğinde geçerli, sonrasında Adım 2. Google Drive yedeği tekrar alınmaz.

### Sabit uygulama sırası (1–6 kurulum; 7–9 ayrı OWNER emrine kadar kilitli)

1. Mevcut günlük yayın testini kurulum bitene kadar kilitle; OWNER işlem paketinin kesinti koruması.
2. OWNER komut motorunda kalan teknik entegrasyon ve izole yazılım testleri; URL, kanal/kategori, logo, kimlik ve sıra.
3. Eksik kaynak bağlantısı, API ve ortak motorun teknik kabulü; kanal araması yok.
4. Arşiv, karar hafızası, şifreli kasa ve mevcut Google Drive yedeğinin kurtarma zinciri; tamamlanmış yedeği tekrar alma.
5. Bütün güvenlik, kesinti ve 22 parça bütünlüğü testleri; eski giriş yollarının koruması.
6. Üç görev defterini uzlaştır; bütün teknik kurulum maddelerini gerçek kanıt ve zorunlu testlerle kapat.
7. Kurulum tamamlanıp ayrı OWNER emri geldikten sonra mevcut yayınların gerçek sağlık, ses, görüntü, dil, logo ve kalite testleri; karantina değerlendirmesi.
8. Yeni Türk/Türkî/diaspora kanal araması ve doğrulanmış yayınların yetkili YEDEKLER eklemesi.
9. Gerçek İBO cihaz kabulü, favoriler, oynatma ve #905 nihai kapanış. Cihaz kabulü OWNER sorumluluğunda.

EPG/XMLTV, AWS S3, saatlik otomasyon, yabancı kanal işleri ve eski sistem mutabakatı kapsam dışı.

## 23 Aralık 2026 — #1534–#1536 MAIN kanıt mutabakatı

MAIN `cbd0beb07fc344953d8cca28bfdb7b7869947b7f` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51181671889) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51181671891) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51181671917)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1534–#1536 exact PR ve MAIN üç zorunlu çalışması başarıyla doğrulandı; koşular state.json'da.
- #1534 gerçek OWNER salt okunur [51159261369](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51159261369): 152 aktif karar, 734 tarihi koruma; fiziksel kabul değil. #1535 Forgejo sürüm metadata ve KKTC resmi dizin kanıtı; SearXNG 429 ve tam arama açık.
- #1536 eski girişleri güncel mühürlü arşiv/karar girdilerine bağladı; eksik veya bozuk girdiyle yazma yok. 18.058 kayıt, 22 parça, 24 korumalı nesne değişmedi.
- Mevcut Türk yayınlarının izole onarım izni zaten açık, fiziksel yayınlama ayrı; imzalı tam URL komutu ve şifreli kişisel aday hazırlığı teknik kapsamdır. Kamuya açık playlist'e kişisel gözlem kanıtıyla yayınlama yok. Canlı ve cihaz kabulü, bağımsız Drive/kasa geri yüklemesi, #905 kapanışı açık kalır.

## 22 Aralık 2026 — #1531–#1533 doğrulanmış kabul ve OWNER durum yolu

MAIN `0199da768a35fb4672165d4e0b5f5792de2541c3` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51152880890) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51152880999) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51152881173)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1531, #1532 ve #1533 exact PR ve MAIN üç zorunlu çalışma PASS; sabit playlist ve 22 parça değişmedi.
- #1532 [Package C makbuzu](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51150036221) (artifact 17586971772): iki gerçek şifreli arşivin izole restore ve 152 geçerli kararın izole geri okuması doğrulandı. Google Drive kopyasının bağımsız bayt eşliği önce doğrulandı; Drive'dan anahtarla içerik çözümü ve özel kasa restore kabulü yapılmadı.
- #1533 kişisel salt okunur yayın incelemesini mevcut yayıncı sayfası makbuzlarıyla genişletti ve ret nedenlerini topluca saydı. Bu kod kabulüdür; gerçek medya denemesi, ekleme, dağıtım yetkisi veya cihaz kabulü değildir.
- OWNER durum yolu kişisel kapsamda yayınlama girdileri olmadan mevcut mühürlü arşiv/karar sayımlarını ayrı raporlamak üzere düzenleniyor. Güvenlik kapıları, tarihi kilitler, fiziksel yayınlama ve İBO kabulü değişmez.

## 22 Aralık 2026 — Arşiv yedeği ve doğrulanmış MAIN kanıtları

MAIN `d54562daab9a8e2fde15bcf1f2b668280f78f242` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51139107586) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51139107564) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51139107546)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1526–#1530 birleşti; her PR ve birleşen MAIN için üç zorunlu çalışma PASS doğrulandı. 18.058 kayıt, 22 parça, 24 korumalı Git nesnesi önceki güvenli MAIN ile aynı.
- #1527/#1528 üç gerçek şifreli girdiyi mühürledi, 28.844 tarihsel gözlemin migrasyonu doğrulandı. #1529/#1530 manuel kişisel oynatma gözlem yolunu açtı. [51140286972](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51140286972) 35/35 katalog ve 1.899 metadata adayı; 0 uygun medya adayı, 0 canlı test, 0 yeni kayıt. OWNER bu işi şimdilik erteledi; hiçbir yayın hakkı ve fiziksel kabul uydurulmadı.
- [51116990968](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51116990968) kaynaklı üç şifreli arşiv girdisinin 195.220 baytlık ZIP kopyası mevcut bağımsız Google Drive arşivine kaydedildi. Drive'dan tekrar indirilen baytlar birebir aynı; SHA-256 `4a4c661961c526bc295715e63dae5e403c63250ef611f1131c3737db6c6c69c2`. Drive erişim kitlesi doğrulandı; genel paylaşıma açılmadı. Özel erişim kimlikleri bu açık deftere yazılmadı.
- Bu sonuç şifreli yedek ve ayrı kaynaktan bayt doğrulaması kanıtıdır; anahtarla içerik çözümü/bağımsız geri yükleme ve kalıcı revizyon saklama kabulü henüz yapılmadı. İBO cihaz kabulü, #1428 gerçek üretim readback ve #905 açık kalır.

## 22 Aralık 2026 — Yeni yayın araması

MAIN `e69292bc5dd54d5346bc393ecf3af4e24ddab536` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51098490370) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51098490363) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51098490706)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- [Katalog incelemesi](../reports/package8-catalogue-review-20261222.json) için 35 aktif kaynağın içeriği yeniden alındı. SHA-256 değerleri #1525 MAIN kaynak raporuyla eşleşti. Ortak motor 72.276 satırdan 1.899 farklı adres adayı çıkardı. Ana liste, bağımsız yedek listesi, iki arşiv kopyası ve tarihsel engeller kontrol edildi.
- Tekil dizin eşleşmesi 6, yayıncı sitesiyle eşleşme 4, hedef dil ve kimlik bilgisi bulunan yayın 3. Bu üç kaydın hiçbirinde yalnız Türkçeyi gösteren dil bilgisi doğrulanmadı. Codeberg HTTP 429 verdi. SearXNG ve Forgejo için onaylı sunucu bekleniyor.
- Altı arşiv ve karar girdisi eksik. Güncel yayın izni ve bağımsız yayın kanıtı doğrulanamadı. Canlı ses ve görüntü testi yapılmadı. YEDEKLER'e 0 ekleme yapıldı. 180 boş logo için 67 onaylı kayıtta uygun eşleşme bulunmadı. Liste, parçalar ve manifest değişmedi.

## 22 Aralık 2026 — Tek günlük sağlık özeti ve güvenli katalog ön incelemesi

MAIN `873ac7cd11efe91eed16794ac5b9d29ab54bd472` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51084458320) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51084458284) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51084458656)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- [Önceki taramanın özeti](../reports/stream-health-history/2026-12-22-manual-summary.json) 515 hedeften 506'sını kapsıyor. 241 çalışan, 173 belirsiz ve 92 tek günlük kök hata bildirildi. ÇALIŞMAYANLAR içindeki 9 kaydın URL seçicisi nedeniyle kapsam dışı kaldığı MAIN parçalarından kontrol edildi. Kanal bazlı ölçümler ve imzalı günlük kayıt bulunmadığından üç günlük arıza sayacına eklenmedi. Ekleme ve taşıma yok.
- Eksik altı giriş, `DELETED_BROKEN_ARCHIVE`, `DEDUP_ARCHIVE` ve `V2_COMMON_DECISIONS` için birer `_B64` ve `_SHA256` değeridir. Depo seçeneği `v2/config/package8-production-inputs/` altında aynı adları taşıyan üç `.enc` dosyası ve `manifest.json` gerektirir. Eski 28.844 kararın makbuzu güncel karar belgesi yerine kullanılamaz.
- Paket 8'de altı giriş de yoksa ayrı OWNER yetkisiyle yalnızca ilk katalog ön incelemesi yapılabilir. Doğrulanan 257 ve 23 kayıtlık anlık kopyalar, tarihsel engeller, ana liste ve YEDEKLER kullanılır. Yalnızca geçici sayı raporlanır. Eksik karar hafızasıyla medya incelemesi, devam belirteci ve yayınlama kapalıdır. Kısmi veya bozuk girdi işlemi durdurur. Canlı keşif başlatılmadı.

## 22 Aralık 2026 — Mevcut playlist temizlik adaylarının güncel denetimi

MAIN `ee6b12f71f8700fe798826aaaf79fea6a6729bf1` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51080316499) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51080316301) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51080316244)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1523 MAIN ve PR üç zorunlu kontrolü geçti; üç defterin OWNER/Drive kabul durumu korunur.
- Aktif kimlik: #1477 eski 36 grubu 0'a indirdi. Güncel 376 aktif kayıtta aynı dolu kimliğe bağlı farklı URL grubu 0. 125 boş/eksik ID'den 15'i aynı adlı farklı URL'li sekiz grupta; bağımsız kimlik ve cihaz kanıtı olmadan yeni ID yazılmadı. EPG iptal.
- YEDEKLER 1.224 kayıt, 180 boş logo. 67 onaylı kayıt ve yerel logo taşıyan 126 mevcut kayıt kontrolünde boş kayıtlar için tam URL/kimlik eşleşmesi 0; yeni logo veya yabancı kayıt değişikliği yapılmadı.
- ÇALIŞMAYANLAR 139 kayıt/102 benzersiz adres. Önceki 58 inceleme adayının hepsi aynı ad ve adresle mevcut; diğer 81 açık. Tarihsel 28.844 kararın makbuzu var, güncel şifreli karar girdisi doğrulanmadı. Yeni kesin arıza kararı, taşıma veya silme yok.
- [Salt okunur kanıt](../reports/metadata-cleanup-readback-20261222.json) güncel MAIN ile bağlıdır. Ana playlist, 22 parça, manifest ve arşivler değişmedi; fiziksel kabul/Drive/cihaz açık.

## 22 Aralık 2026 — OWNER ve Google Drive kabul kanıtları

MAIN `92cdff5f80fc65eb9e0a851559aec1340d14b633` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51026109551) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51026109519) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51026109585)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1520–#1522 PR ve MAIN üç zorunlu kontrolü geçti; tam koşu numaraları `setup_main_checkpoint` kaydında.
- #1428 [Offline CI 51026109551](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51026109551): 63 OWNER testi ve beş izole yaşam döngüsü testi geçti. Geçmiş önizleme/durum 50337263294, 50517285315 ve izole teklif 50340687236, 50342110380 başarılı. 38–43 teknik kanıtları işlendi; bütün gerçek komut çeşitlerinin MAIN fiziksel ve cihaz kabulü açık.
- Drive tarihsel 7.819 kayıtlık şifreli dosyanın boyut ve SHA-256'sı [43241168321](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/43241168321) bağımsız önceki restore kanıtıyla eşleşti. Güncel iki şifreli arşiv, kasa, bağımsız makbuzlar ve onaylı klasör erişimi doğrulanamadı. Yeni gerçek yedek ve restore yapılmadı; 46–48 ve 51 açık, 49 AWS S3 iptal.
- Ana playlist, 22 parça ve manifest aynı 24 Git nesnesiyle korundu. EPG/XMLTV, AWS S3, saatlik otomasyon iptal. Canlı keşif ve fiziksel işlemler kapalı; #905 açık.

## 22 Aralık 2026 — OWNER kapsam kararı: Google araması, sağlık ve güvenli devam

- Google Custom Search JSON API (madde 23 alt kapsamı) emekli: yeni müşteri kabulü yok, 1 Ocak 2027 kapanış. Yeni kurulum işi, açık kabul veya zorunlu API anahtarı değildir. Brave ve diğer izinli kaynakların açık kabulü ayrı kalır. Önceki Google kayıtları yalnız tarihsel kanıttır.
- Sağlık değerlendirmesi geçici hata nedenlerini korur; farklı günlerdeki kesin ve tutarlı kök hata nedenleri üç gün zincirini kesmez. Aynı gün karışık sonuç, DNS, TLS, timeout ve bağlantı hataları DEAD değildir. URL geçmişi korunur; metadata değişen/çakışan kayıtlar yalnız ayrı inceleme sayacına girer.
- Paket 8 toplam aday sınırı yerine kimlik özetiyle bağlı güvenli 8'li gruplar; yeni OWNER izni ve MAIN manuel tetikleme şartı. Üretim araması, taşıma, otomatik merge ve yayınlama kapalı.
- Forgejo ve SearXNG için adres gözlemleri, KKTC için bağımsız resmi yayıncı dizini katalog envanterinde kayıtlıdır. Doğrulanmamış API veya akış kabulü açık kalır. Fiziksel liste ve arşivler değişmez.

## 22 Aralık 2026 — Madde 2, 3, 12, 32 ve 33 için ek teknik kanıt

MAIN `e73829c46be05d0ebdf45c3dc8dfcbdbaf87ec5e` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51012176607) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51012176556) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51012176452)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1518, madde 2/3/12: iki eski çevrimiçi girişte eksik ana liste ve YEDEKLER girdileri, kaynaklar okunmadan reddedilir; boş tarihsel kaynak başarı sayılmaz. 
- #1519, madde 32/33: yeni kaynak hataları, belirsiz durum ve boş kapsam raporda görünür; mevcut checkpoint tekrar deneme davranışı regresyonla doğrulandı.
- #1517–#1519 için üç zorunlu kontrol PR ve MAIN üzerinde PASS; commit ve koşular `setup_main_checkpoint` ile ilgili beş maddenin yeni teknik kanıt alanında. Üretim ve harici kabul yok; görev durumları yapay olarak kapatılmadı.
- Ana playlist, 22 parça ve manifest aynı 24 Git nesnesiyle korundu. EPG/XMLTV, AWS S3 ve saatlik otomasyon iptal; canlı arama ve fiziksel işlemler kilitli.

## 22 Aralık 2026 — Kaynak ve karar geri okuma kanıtları

MAIN `2fc2d0691ec78b5c0bd975125b7e87359d1b3568` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50923977445) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50923977502) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50923977500)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1513 üç defteri eşitledi. #1514 eksik katalog kayıtlarını ve geçersiz kaynak kanıtlarını reddeder. #1515 yalıtılmış karar geri yüklemesinde kayıt sayısının yanı sıra içeriği de karşılaştırır. #1516 doğrulanmış karar girdisini ve geri okuma sonucunu ayrı raporlar.
- Bu dört PR için üç zorunlu kontrol PR ve MAIN üzerinde başarılı; commit ve koşular `setup_main_checkpoint` kaydında. Ana playlist, 22 parça ve manifest aynı 24 Git nesnesiyle korundu.
- Kaynakların gerçek dağıtım yetkisi, #1428 üretim kanıtı, bağımsız Drive geri yüklemesi, fiziksel İBO kabulü ve #905 kapanışı bu doğrulamalarla tamamlanmış sayılmaz. Canlı keşif ve fiziksel kanal işlemleri kilitlidir; EPG/XMLTV, AWS S3 ve saatlik otomasyon iptal.

## 22 Aralık 2026 — Paket 1 YEDEKLER koruması ve güncel kurulum kanıtı

MAIN `2b1f55da10c08e5e4324ca3c181dac10deb2e1f4` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50909368363) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50909368333) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50909368301)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- [#1511](https://github.com/Madsc55/MADSC55-TV-V2/pull/1511) ve [#1512](https://github.com/Madsc55/MADSC55-TV-V2/pull/1512), eksik veya bozuk YEDEKLER girdisini yeni kaynak bağlantısı denenmeden reddeder. Normal dış katalog ayrıştırması değişmedi. PR ve MAIN kontrollerinin üçü de geçti; koşular `setup_main_checkpoint` kaydında.
- `38f927722097a93a6f6de964c8ef44ed9065ba2f` ile bu MAIN arasında ana playlist, 22 parça ve manifest için 24 Git nesnesi aynı.
- Canlı arama ve fiziksel kanal işlemleri yapılmadı; arşivler değişmedi. #1428 üretim kanıtı, bağımsız Drive geri yüklemesi, yetkili canlı sağlayıcı kabulü, İBO cihaz kabulü ve #905 kapanışı bu kod/test kanıtıyla tamamlanmış sayılmaz.
- Google Drive tek harici yedekleme yoludur. EPG/XMLTV, AWS S3 ve saatlik otomasyon iptal; ayrı OWNER emri gerektiren işler kilitli.

## 22 Aralık 2026 — Kurulum kanıtı ve geçerli OWNER kapsamı

MAIN `464b1a18f221c14146739ae9be8922137f40f452` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50901098591) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50901098700) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50901098650)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1504–#1509 için PR ve MAIN kontrollerinin üçü de geçti. Tam commit ve koşu numaraları `setup_main_checkpoint` kaydında; sonraki commitlere aktarılmaz. Önceki checkpoint tarihsel kanıt olarak korunur.
- `38f927722097a93a6f6de964c8ef44ed9065ba2f` ile bu MAIN arasında ana playlist, 22 parça ve manifest için 24 Git nesnesi aynı.
- #1504 kaynak bağlama, OWNER ve Drive erişim doğrulaması; #1505 Drive geri yükleme giriş denetimi; #1506 OWNER ret nedeni; #1507 parça okuma sınırı; #1508 sağlık sayıları; #1509 Paket 8 kaynak kanıtı. Bunlar canlı sağlayıcı kabulü, fiziksel kanal işlemi veya bağımsız geri yükleme değildir.
- OWNER kapsamı: **EPG/XMLTV, AWS S3 ve saatlik otomasyon iptal. Tek harici yedekleme Google Drive.** Eski notların S3 veya EPG kayıtları tarihsel; yeni görev değildir. Mevcut salt okunur sağlık kontrolünün ayarı bu değişiklikle değişmez.
- Canlı arama, fiziksel kanal işlemleri ve kilitli görevler ayrı OWNER emrine bağlı. #1428 üretim kanıtı, bağımsız Drive geri yüklemesi, canlı sağlayıcı kabulü, İBO cihaz kabulü ve #905 açık; kanıtsız kapanış yok.

## 21 Aralık 2026 — #1503 sonrası kurulum doğrulaması

MAIN `a8a56909c9c20a313d5c5c6a7bcacaaa9d1a6717` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50873044390) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50873044392) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50873044408)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1501, #1502 ve #1503 için PR ve MAIN kontrollerinin üçü de başarılı. Ayrı çalışma numaraları `state.json` içindeki `setup_main_checkpoint` kaydında. Bu sonuçlar sonraki değişikliklere aktarılmaz.
- `38f927722097a93a6f6de964c8ef44ed9065ba2f` ile yukarıdaki MAIN arasında ana playlist, 22 parça ve manifest için 24 Git nesnesi aynı.
- #1497 birleştirilmeden kapatıldı. Offline CI düzeltmesi #1496 ile uygulandı. #1499 iki ayrı tarama iş akışını kapsıyor.
- #1428 fiziksel işlemi ve #905 nihai kabulü açık. Sağlayıcı erişimleri ve İBO cihaz kabulü doğrulanmadı. Bağımsız Drive geri yüklemesi ertelendi. Canlı arama, otomasyon ve kilitli görevler kapalı. EPG iptal.

## 21 Aralık 2026 — Kurulum ve üç görev defteri

MAIN `80e77227344526aadaf068d8cd5252dc8464e395` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50870978244) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50870978381) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50870978395)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- Yukarıdaki üç başarılı kontrol yalnızca belirtilen MAIN sürümüne aittir. #1501 ve #1502 için ayrı PR kontrol numaraları `state.json` içindeki `setup_main_checkpoint` kaydındadır.
- #1497 birleştirilmeden kapatıldı. Offline CI düzeltmesi #1496 ile geldi. #1499 iki ayrı tarama iş akışının FFmpeg kurulumunu düzeltti. #1500 kurulum kontrollerine Package A koşulunu ekledi.
- #1501, #1428 teklifleri için üç zorunlu test işini ve 22 parçayı denetler. Drive yedeği için klasör sahipliğini ve saklanan sürümü doğrular. Gerçek bağımsız Drive geri yüklemesi ertelendi.
- #1502, gözden geçirilmiş depo ve koleksiyon kimliklerini ortak motora bağladı. Aynı API üzerindeki kota beklemeleri paylaşılır. Kimlik doğrulaması yayın hakkı vermez.
- #1502 sonrası MAIN `0fa62262a8049733d0172643ccff3e184888c4fd` ile `38f927722097a93a6f6de964c8ef44ed9065ba2f` arasında ana playlist, 22 parça ve manifest için 24 Git nesnesi aynı. FAVORİLER 128, ULUSAL-HEPSİ 238, YEDEKLER 1.224.
- #1428 için fiziksel yayın kanıtı, bağımsız arşiv kabulü, sağlayıcı erişimleri, İBO cihaz kontrolü ve #905 açık. Canlı kanal araması, fiziksel işlemler, otomasyon ve kilitli görevler açılmadı. EPG iptal. Aşağıdaki eski envanterler tarihsel kayıttır.

## 21 Aralık 2026 — MAIN kanıt mutabakatı

- MAIN `9e5f0a99e4219639b04d420397e3a472789b0e75`: [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50827485588), [Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50827485522) ve [Paket A](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50827485493) başarılı. #1496 FFmpeg kurulum düzeltmesini içerir; açık #1497 ayrıca birleşmiş değildir.
- Ana manifest: 18.058 kayıt, 22 parça; FAVORİLER 128, ULUSAL-HEPSİ 238, YEDEKLER 1.224. Depo envanteri cihaz kabulü değildir.
- #1489–#1491 OWNER toplu komut, görünen ad ve doğrulanmış kimlikli logo desteğini getirdi. #1492 URL ön kontrolü; URL yayına alma kapalı. #1493 salt okunur kanıt hazırlığı; gerçek yayın kanıtı değildir. #1496 aynı PR commit'inde üç başarılı kontrolü zorunlu tutar.
- #1494–#1495 geçmiş ve arşiv girdisi doğrulama altyapısıdır. Son gözlenen planlı sağlık koşusu [50809114371](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50809114371) atlandı; tamamlanmış deneme günü değildir. Bu mutabakat tarama başlatmaz.
- #1428 OWNER zincirinin uçtan uca üretim kanıtı, fiziksel İBO kabulü ve #905 açık. Kanal ekleme, silme/arşiv, kategori ve taşıma işleri ayrıca izin gelmeden açılmaz.

## 20 Aralık 2026 — Öncelik 1: güncel MAIN kanıt mutabakatı

Okunan MAIN: `3c0d48ba72a36fca94b29c38c66974298b31983d` (#1479). [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50675486513), [Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50675486567) ve [Paket A](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50675486611) SUCCESS. Bu kanıtlar okunan MAIN sürümüne aittir; bu not değişikliğinin kendi CI sonucunun yerine geçmez.

- **Güncel dosya envanteri:** tek ana playlist, 18.058 kayıt ve 22 parça; aktif 376 (ULUSAL-HEPSİ 365), YEDEKLER 1.224, TÜRK ARŞİVİ 446, YABANCI ARŞİVİ 15.872, ÇALIŞMAYANLAR 139, ANA ARŞİV 1. #1477 sonrasında fiziksel dosya değişmedi; #1478 ve #1479 sadece kod/test/kılavuz kapsamındadır. Önceki MAIN ve 334 boş logo/36 açık grup sayıları tarihsel kanıttır.
- **#1477 fiziksel metadata:** 36 aktif farklı yayın kimliği çakışması 0'a indi; aynı yayının kategori kopyalarının kimliği korunur. YEDEKLER'e 153 logo eklendi; aktif boş logo 0, YEDEKLER boş logo 181. Aktif 125 ve YEDEKLER 910 boş TVG-ID alanı otomatik hata sayılmaz; buna EPG veya cihaz kabulü denmez. Yalnız doğrulanmış hedef yayınlar ve özgün logolar; yabancı arşiv ve logo kapsam dışı. [İşlem makbuzu](../reports/paket4-ibo-logo-20261220.json)
- **Kaynaklar:** #1453–#1476 ortak filtre, kaynağa bağlama, kota/kesinti ve sabit tanılama kabulünü ilerletti. #1475/#1476 #1474 ile MAIN'de. 193 yayıncı sayfasının 162'si erişilebilir, 31'i açık. Gitea/Forgejo/NotABug, GitLab Snippets, Codeberg kota sonrası tam kapsam, GitLab Pages, SourceHut ve SearXNG için kalan yetkili erişimleri ayrı doğrula. Sabit sağlayıcı/proje/sayfa makbuzları gerçek dağıtım hakkı, kanal keşfi veya canlı yayın kabulü değildir.
- **Arşiv:** #1478 manuel paket arşivleri için S3 gerektirmeyen Google Drive yolunu, #1479 kullanım düzeltmesini getirdi. Mevcut iki eski Drive geri yükleme kanıtı korunur. OWNER 20 Aralık'ta güncel arşivlerin gerçek Drive geri yükleme testini erteledi; yeni yedek yüklenmedi, geri yükleme doğrulanmadı. AWS S3 zorunlu değildir. Ayrı şifreli kasa, iki doğrulanmış güncel arşiv girdisi ve 28.844 tarihsel kararın güncel sisteme kayıpsız aktarımı doğrulanmış sayılmaz.
- **#1428 gerçek OWNER giriş kanıtı:** [komut önizlemesi](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50337263294) ve [durum komutu](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50517285315) SUCCESS; [iki](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50340687236) [öneri koşusu](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50342110380) ayrı teklif dallarına çıktı. Önizleme ve teklif üretimi ilk kez yapılacak iş değildir. Eski tabanlı dallar güncel MAIN'e alınmaz; genel komut kapsamı ve güncel fiziksel kabul ayrı açık kalır.
- **Açık kabul:** #1428 sohbetten farklı komut tiplerini tek mesajdan gerçek yetkili MAIN sonucuna kadar doğrulama; #693 güncel cihaz sayacı/görünürlük/favori ve 1.000/2.000/2.500 paketlerin cihaz kabulü; uygun logolar ve yayın kimliği/AV/dil/kalite için kayıt bazlı kanıt; ortak motorun gerçek girdilerle güvenli kabulü ve #905 nihai mutabakat. 116 tekrar açılmayan ULUSAL-HEPSİ kaydı kalıcı arıza/silme kanıtı değildir. Günlük 14 günlük gözlem başlamadı; saatlik tarama iptal, otomatik taşıma ve birleştirme kapalı. EPG, eski sistem ve yabancı yayınlar kapsam dışı.

Sıradaki etkin adım: mevcut OWNER sohbet zincirinde eksik giriş bağlantısını doğrula; yalnız güvenli önizleme ve kanıtlı kabul. Canlı liste, workflow, güvenlik kapısı, arşiv ve kilitler bu kayıtla değişmez. #905 ve #1428 açık kalır.

## Güncel MAIN envanteri ve üç defter mutabakatı — 20 Aralık 2026

Denetlenen MAIN: `b6388128575c4f7545857d6fa5f51e29bbfa1c14` (#1447). Offline CI [50524111641](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50524111641), Production Security Gate [50524111605](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50524111605), Package A [50524111693](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50524111693): SUCCESS.

- Güncel manifest: **18.058 kayıt, 22 parça**; ULUSAL-HEPSİ 365, diğer 11 aktif kategori 11 (376 aktif toplam), YEDEKLER 1.224, TÜRK ARŞİVİ 446, YABANCI ARŞİVİ 15.872, ÇALIŞMAYANLAR 139, ANA ARŞİV 1. Playlist SHA-256 `30c948154f9ca10da5bd1d58385a604cd2a69c5097d45a5474b72e5bd9540b92`; manifest SHA-256 `5aad70b83f33594016453fb0d32d6eeb246d433320dc5a4c8536790957f474c2`. Önceki 18.412 sayımı tarihsel kanıttır.
- #1426 aktif düzenleme, #1429 alfabetik sıra, #1434 yedi İBO kimlik grubunun fiziksel çözümü; 36 grup kalan. #1439 AV kanıt mutabakatı; #1440 görünen ad biçimi kabulü; #1441 durum envanteri. #1443/#1445 TV8.5 ve Kanal B orijinal logo uygulaması; #1446 güvenli teklif devamı ve #1447 merge sonrası teklif ağacının doğrulanması altyapısı MAIN'de. #1442/#1444 kaynak onaylarıdır; cihaz kabulü değildir.
- Güncel 13 aktif/YEDEKLER parçasındaki EXTINF başlıkları: aktif 0, YEDEKLER 334 boş logo; aktif 125, YEDEKLER 910 boş TVG-ID. Boş ID tek başına hata değildir; yalnız yetkili Türk yayınları ve bağımsız kimlik kanıtı değerlendirilir. Yabancı logo ve EPG işleri kapsam dışı.
- 19 Aralık AV raporları 50387012951 / 50395662483: 376 aktif kaydın son örneğinde 245 çalışan, 7 kesintili, 124 örneklerde açılmayan; 1.223 YEDEKLER kaydı test edildi. Kalıcı arıza kanıtı veya cihaz kabulü yok. #1411 merge edilmedi.
- Açık: gerçek OWNER sohbet yayın kabulü, uygun eksik logolar/kimlikler, yayın kalite ve dil kabulü, kaynak erişim/yayın hakları ve üretim keşfi, arşiv/karar hafızası ve bağımsız harici restore, gerçek İBO cihaz/paket kabulü, sağlık otomasyonu ve 14 günlük dry-run, #905/#1428 kapanışı. CI başarısı bu işleri kapatmaz.
- Bu mutabakat yalnız üç görev defterini günceller. Playlist, arşivler, EPG/XMLTV, güvenlik kapısı ve otomasyon değişmez. Eski kanıtlar tarihsel olarak korunur; genel üretim kabulü açık.

## Tarihsel MAIN envanteri — 14 Aralık 2026

PR #1379 ile 139 kayıt fiziksel olarak ⚠️ ÇALIŞMAYANLAR kategorisine taşındı. MAIN `e3b04f501a771e1cc3a80a69451452ed3f49fa2e` üzerinde 18.412 kayıt, 15.872 yabancı arşiv kaydı ve 22 parça doğrulandı. Ana playlist SHA-256 `361e816c21f7c301b33671f3655296ddd01a865ad69f3441c1153fed28ad8525`, parça manifesti SHA-256 `12015535c74bf0db1ff64f33cd6cbdc16be3e1ed799823c77fe0116cc5e37ac7`. Özgün kategoriler `v2/ibo_authorized_change.json` makbuzunda kayıtlıdır. EPG/XMLTV korunmuştur.

**Tarihsel envanter**

`234d5250e7cc7e789cbab74dfe036c834d2276ff` sürümünde ana playlist 18.412 kayıt, 22 parça, SHA-256 `9a545080cc0df3d6ad05292c741915d1ac58d7e9b742dd9d2faf61d77ae14f95`. Önceki 18.157 kayıt tarihsel ölçümdür. İzole 10 OWNER testi kategori üyelikleri, mükerrer temizliği, kalan çalışan kayıt ve OWNER korumasını doğrular.

## 2026-12-09 — OWNER: yalnız V2 kapsamı

2026-12-09 OWNER: yalnız MADSC55-TV-V2 geçerlidir. Eski Madsc TV ile karşılaştırma, kanıt mutabakatı, kurtarma ve eski sistem kabulü kapsam dışıdır. Mevcut V2 playlist ve arşivler, eski kökenli olsalar bile V2 verisidir; hiçbir kayıt veya mevcut güvenlik engeli silinmez.

Madde 55 yürütme kapsamı dışındadır (numarası ve geçmiş kayıt korunur). Madde 50 yalnız V2 verilerine uygulanır. #880/#853 eski sistem mutabakatı veya kurtarma görevi değildir; V2'de mevcut korumalar devam eder. Eski sistemle ilgili önceki açık iş talimatlarının yerini bu karar alır. Kanal araması, yayın ve mevcut kanal testi, saatlik otomasyon kapalı; EPG iptal.


**#880, tarihsel koruma (EPG dışı):** Özgün AV raporu arşivi #14587983768 ve ondan üretilen kilitli plan arşivi #14702596056 ayrı kaynaklardır. İkisinin GitHub SHA-256 değeri doğrulandı; yalnız plan mevcut MAIN’e karşı salt okunur karşılaştırıldı. 685 kilitli kimliğin 562’si tek, 118’i birden çok, 5’i hiçbir URL eşleşmesi vermedi. Eksikler bozuk ilan edilmedi; 118 alternatif grubu korunuyor. Yeniden deneme, yayın, playlist yazımı veya şifreli kasadan geri yükleme yapılmadı; dış kasa kabulü açık. Bu kayıt önceki anonim HTTP 401 engelini giderir. [Kanıt](../reports/historical-lock-readback-20261207.json).

**Bölüm 1, ilk toplu kabul (#1149, MAIN #1160 sonrası):** Paket 1 (2–16) mevcut kaynak kanıtları yeniden okundu. Sabit Pastebin/Rentry/Dpaste sayfaları bir kez denendi; bu çalıştırmada üç erişim de başarısız, madde 9 açık. Paket 2 (17–23) çevrimdışı; üretime yeni kanal eklenmedi. Madde 24 manuel kapsamda, zamanlama kapalı.
**Kanıtla doğrulanan özel işler:** #1154’ün 69 işareti fiziksel #1157 ile giderilmiş; aynı dönüşüm eski dosyadan birebir yeniden üretildi. Dört arşiv işaretsiz ve sıralı. #1159 sonrası YEDEKLER 1.375; MAIN 18.484 kayıt ve 22 parça birebir, İBO cihaz görünürlüğü ayrı ve açık. #1160 tek PR zincirinin PR ve MAIN kontrolleri geçti. #1073’ün sekiz tarihsel sayfa başlığı kanıtı alındı, yayın/keşif kabulü değildir. #903 DNS izolasyonu ve #872/#864 kapsam içi tanılama ile #869 doğru yayın adresi ayrımı ağsız test edildi.
**Açık veya kapsam dışı:** #880 koruma girdisinin arşiv indirmesi yetki gerektiriyor (HTTP 401); EPG alınmadı. #860 yalnız eski #852/#853 sürümüne ait; kilitli koşucu değiştirilmedi. #853, #852’nin playlist baytlarını değiştirmedi; GS TV/KANAL D2 için düzeltilen seçim fiziken kabul edilmiş sayılmaz. #961’de EPG dışı bir değişiklik yok. 47–60 ve 72 kilitli; 67–71 iptal. [Toplu kanıt](../reports/section1-first-batch-evidence-20261207.json).

**Paket 3, madde 28 (taşıma ve kopyalama, çevrimdışı):** Komut önerilerinde yalnız URL sayıları değil, seçilen kayıtların tam içeriği ve kategori üyeliği de karşılaştırılır. Aynı URL’li fakat adı, kimliği veya oynatıcı ayarı farklı bir kaydın yanlışlıkla taşınması/kopyalanması testte reddedildi. Gerçek kayıt, arşiv, logo ve güvenlik kuralları değiştirilmedi.

**Paket 3, maddeler 25–26 (salt okunur):** `PYTHONPATH=v2:. python -m v2.owner_name_review` YEDEKLER’deki ad biçimi sorunlarını sayar. İsteğe bağlı tek kayıt önizlemesi için playlist SHA-256 ve kategori içi kesin sıra gerekir. Türkçe büyük harf önizlemesi dil veya ad değiştirme yetkisi kanıtı değildir. Mevcut kaynakta 1.341 kayıt kontrol edildi; başında veya sonunda boşluk olan 1 ad bulundu. Adlar, URL’ler, logolar ve arşivler değiştirilmedi.

**Paket 2, madde 23 (çevrimdışı):** Dışa aktarılan öneri, ana listeye yazılmadan önce kaynak ve sonuç SHA-256 değerleri, parça bütünlüğü ve yalnızca YEDEKLER sonuna eklenen kayıtlar üzerinden yeniden doğrulanır. Boş öneri, mevcut listeyi değiştiremez. Bu test gerçek kanal ekleme veya yayın kabulü değildir; madde 24 kapsamında zamanlama açılmadı.

**Paket 2, maddeler 20–22 (çevrimdışı):** Sonuç üretirken kesilen sağlayıcı ortak havuza aday veya kaynak kaydı bırakamaz. Sağlayıcının açıkça raporladığı tamamlanmış kısmi sonuçlar ayrı tutulur. Ana listedeki ve arşivlerdeki mevcut URL’ler ile engelli kayıtlar yeni aday sayılmaz; farklı URL varyantı korunur. Kanal araması, yayın testi, zamanlama ve playlist değişikliği yok.

**Paket 2, maddeler 18–19 (çevrimdışı):** Elle çalıştırılan katalog denetimi kota bekleme süresini kontrol noktasına yazar. Aynı sunucudaki kaynaklar süre dolana kadar bekler; bağımsız kaynaklar durmaz. Sonraki çalıştırma önceki denetimden devam eder. Engelli kaynaklar başarılı veya boş sayılmaz. Paket 1 erişim engelleri açık; canlı arama, yayın testi, zamanlama ve playlist değişikliği yok.

**Paket 1, maddeler 3, 5 ve 6:** Sabit Bitbucket depo kimliği canlı API’de doğrulandı; eski 404 kaydı korunur. Codeberg HTTP 429 verdi ve yeni bekleme kaydı tutuldu. [Pagure’un salt okunur arşiv duyurusu](https://docs.pagure.org/) nedeniyle eski API çağrısı devreden çıkarıldı, yerine ağ isteği açılmadı. GitFlic proje API’si HTTP 403 verdi; [GitVerse REST dokümanı](https://gitverse.ru/docs/developers/public-api/repositories/api-get-repo-info) okuma belirteci istiyor. Kimlik bilgisi kullanılmadı. [Erişim kanıtı](../reports/non-tv-source-access-recheck-20261207.json).

**Paket 1, maddeler 11–16:** Hedefli Brave sorgu biçimi, kayıtlı yayıncı YouTube bağlantıları, yayıncı erişim kanıtları, M3U/HLS ayrımı, katalog depo kimlikleri ve ortak motor tek çevrimdışı testte birleştirildi. Açık adaptör haritası boşsa canlı varsayılanlara düşmez; bir sağlayıcının hata vermesi diğerlerini durdurmaz. [Toplu kayıt](../reports/non-tv-package1-source-contracts-20261207.json). Canlı erişim ve tam kaynak kabulü açık; kanal araması yok.

**Paket 1, maddeler 1–10:** Kaynak kurulum kanıtları tek çevrimdışı kabul komutunda birleştirildi: `python -m v2.package1_setup_acceptance`. SourceHut üzerinde açık bir deponun Git HEAD ilanı doğrulandı; Git paketi indirilmedi. Sabit örnek kanıtları tam arama kabulü sayılmaz; madde kapatılmadı. [SourceHut kanıtı](../reports/non-tv-sourcehut-git-head-20261207.json).

**Paket 1, maddeler 4 ve 6:** Gitea ve Disroot Forgejo’da sabit, kuruluşla sınırlı depo araması; Framagit’te sabit açık proje kimliği doğrulandı. Bu üç kontrol kaynak kurulum kanıtıdır; genel kaynak kabulü veya kanal araması değildir. [Doğrulama kaydı](../reports/non-tv-repository-source-checks-20261207.json).

**Paket 1, maddeler 6 ve 10:** Launchpad Ubuntu dağıtım kimliği doğrulandı. Aynı sabit yayın dışı dosya GitHub Raw, jsDelivr ve Statically üzerinden SHA-256 ile birebir doğrulandı. Bu, genel arama veya kanal keşfi kabulü değildir. Kanıt: [Launchpad](../reports/non-tv-launchpad-identity-20261207.json), [CDN karşılaştırması](../reports/non-tv-pinned-file-mirrors-20261207.json).

**Paket 1, maddeler 3–7 (sabit yayın dışı kaynak kontrolleri):** Codeberg arama HTTP 429; bekleme kaydı tutuldu. Gitea beklenen depoyu döndürmedi, Gitee yanıtı doğrulanmadı, Pagure proje API’si HTTP 404. SourceForge 7-Zip proje kimliği ve Internet Archive sabit koleksiyon araması geçti. Bu kanıt sağlayıcıların tam kabulü veya kanal araması değildir. [Toplu kaynak kanıtı](../reports/non-tv-package1-metadata-20261207.json).


**2026-12-07 OWNER güncel yürütme emri:** [72 maddelik öncelikli toplu PR planı](OWNER_72_PRIORITY_PLAN.md). GitLab yetkili kabulü ertelendi; bağımsız kurulum işleri madde 3'ten sürer. Önceki kabul kayıtları tarihsel kanıttır; tamamlanmış alt işler tekrarlanmaz.

**Paket 1, madde 2 (GitLab depo tarafı):** Açık depo kimliği, dosya revizyonu ve o revizyona ait ham dosyanın SHA-256 eşitliği 3/3 canlı kontrolde doğrulandı. Açık proje Snippet’i ayrıca doğrulanmıştı. Kimlik isteyen genel Snippets listesi kabul edilmedi; 2. madde açık. [Depo kabul kanıtı](../reports/non-tv-gitlab-public-repository-20261207.json).


**Paket 1, madde 2 (GitLab Snippets):** GitLab’ın el kitabındaki açık proje örneği için canlı API kimliği ve ham dosyanın SHA-256 eşitliği geçti. Bu, kimlik isteyen genel Snippets API listesinin kabulü değildir; madde 2 bundan dolayı açık. [Açık proje kanıtı](../reports/non-tv-gitlab-public-project-snippet-20261207.json).


**Paket 1, madde 2 (GitLab ve GitLab Snippets): açık.** Gerçek kamuya açık GitLab depo kimliği doğrulandı. Snippets için yalnız GitLab.com API’ye yetkili salt okunur istek, sabit kamuya açık örnek kimliği ve ham içerik SHA-256 doğrulaması hazır. Kimliksiz Snippets isteği HTTP 401 döndürdü; yetkili uçtan uca kabul yapılmadı ve 3. maddeye geçilmedi. Kanal keşfi ve ana playlist değişikliği yok. [Kabul kaydı](../reports/non-tv-gitlab-snippets-acceptance-20261207.json).


**Paket 1, madde 1 (GitHub/Gist kaynak bağlantısı): tamamlandı.** Sabit yayın dışı örneklerle gerçek GitHub depo araması, tam Git ağacı, ham dosya/Git blob eşitliği; Gist liste şeması, kamuya açık Gist kimliği ve sürüme sabitlenmiş ham içeriğin API ile bayt eşitliği doğrulandı (6/6). Türk/Türkî kanal keşfi, yayın kabulü, İBO ve ikinci bölüm açılmadı; ana playlist değişmedi. Kanıt: [kabul kaydı](../reports/non-tv-github-gist-operational-acceptance-20261207.json).


## 1. Kilit hafıza ve yürütme
Her yeni sohbet ve her saatlik çalıştırma başlangıcında güncel main üzerindeki DEVAM_NOTU.md, v2/tasks/state.json ve v2/tasks/REMAINING_EXECUTION_ORDER.md okunur; açık PR ve kanıtlar doğrulanır. Bu anayasa önceki çelişen talimatlara üstün gelir; tamamlanan iş tekrarlanmaz, açık iş unutulmaz, iptal edilen kapsam kendiliğinden açılmaz. Yalnız sahibin açık yeni emri ile sürümlü PR ve kayıt üzerinden değişiklik yapılabilir. Bu kayıt teknik olarak değişmez değildir; değişiklikler izlenir. MASTER_TODO ve büyük playlist sohbet içine alınmaz; yetkili salt okunur not denetimi ayrı yürütülür.

## 2. Kaynaklar ve arama
Dünya çapında, farklı dil ve ülkelerde, yetkili açık metadata: resmî TV siteleri, resmî YouTube canlı yayınları, genel canlı TV siteleri (.m3u8), onaylı arama API'leri; GitHub, Gist, GitLab (+snippets), Codeberg, Gitea/Forgejo (gitea.com, codefloe.com, notabug.org, git.disroot.org), Bitbucket, SourceForge, SourceHut (git.sr.ht), Hugging Face (huggingface.co), GitFlic (gitflic.ru), GitVerse (gitverse.ru), Framagit (framagit.org), GitGud (gitgud.io), Launchpad (launchpad.net), Pagure (pagure.io), Gitee (gitee.com), Internet Archive (archive.org), *.github.io, *.gitlab.io, *.codeberg.page, *.pages.dev, githubusercontent.com/raw.githubusercontent.com, cdn.jsdelivr.net, cdn.statically.io, pastebin.com, rentry.co, dpaste.org. IPTV/M3U/M3U8/TR/Türkiye güncel açık listeleri ve iptv-org/iptv (TR/AZ), Free-TV/IPTV, UzunMuhalefet/Legal-IPTV, SphinxRoot/IPTV aday projeleri. Kaynak yetkisi, güncellik, köken, tek aday snapshot, kaynak kaybı koruması, sorgu kapsamı, sınırlı retry/resume ve kota kuralları doğrulanır; erişim kısıtı atlatılmaz. Envanter kaydı çalışan adaptör kanıtı değildir.

## 3. Kanal kapsamı ve diaspora
Türkiye, KKTC, Azerbaycan, Türkmenistan, Kazakistan, Özbekistan, Kırgızistan TV ve dünya çapında Türkçe yayın yapan diaspora TV. Almanya, Hollanda, Fransa, Belçika, Avusturya, İsviçre, İngiltere, ABD, Balkanlar (Bulgaristan, Yunanistan, Makedonya, Kosova), Rusya ve diğer ülkeler; EURO D, EURO STAR, SHOW TÜRK, ATV AVRUPA, KANAL 7 AVRUPA, TV8 INT, TRT TÜRK, TRT AVAZ, TGRT EU, YOL TV, CAN TV, ARTI TV, TÜRKSHOW, RUMELİ TV, BALKAN TÜRK ve Türkçe karakter/TR/TURK/TURKISH/TÜRKÇE/AVRUPA/EURO ipuçları özel aranır. Yabancı ülke tek başına ret nedeni değildir; benzersiz katalog kimliği ve Türkçe metadata ile geçici kabul, isim-only belirsizlik inceleme kuyruğu. Gerçek dil/AV kanıtı olmadan kesin kabul iddiası yok.

## 4. Temel yayın ve OWNER kuralları
Tek ana playlist ve parts korunur. Yabancı dilde kapsam dışı TV, radyo, bilinen şifreli/DRM ve aynı URL mükerrerleri elenir; bilinmeyen şifre durumu kesin açık sayılmaz. Yetkili uygun yeni adaylar büyük harf, AV UNVERIFIED, YEDEKLER sonu. Farklı sağlam URL alternatifleri korunur. Koruma kayıtları sessiz uygulanır; yetkisiz silme yok. OWNER açık kanal/kategori komutları tekrar onay ve gereksiz ara iş akışı olmaksızın doğrudan uygulanır; zorunlu yetki, SHA, bütünlük ve CI/güvenlik kontrolleri atlanmaz. Mevcut arşivler ve çalışan taramalar korunur.

## 5. Bölüm 1 manuel sıra
A keşif ve kaynak erişimi (TR-37–58 dahil ilgili görevler), B isim/OWNER ve arşiv koruma bağlantıları, C yetkili hedef TV logo doğrulaması ve fiziksel güncelleme (EPG/XMLTV ve EPG amaçlı TVG-ID kapsam dışı), D #693 İBO cihaz görünümü, tek ayrıştırılamayan kayıt, canonical playlist/parts bütünlüğü, eski 34/63 kayıt mutabakatı ve nihai kanıt. Her manuel turda güncel main, açık PR ve üç defter kontrolü; sahibin yeniden onayı olmadan yetkili somut düzeltme, aynı head Offline CI + Production Security Gate PASS ardından merge ve gerçek kanıt kaydı. Boş tur/mükerrer PR yok; test/gerçek engel açık kaydedilir. #905 yalnız gerçek nihai kabul ile kapanır. Bölüm 1 tamamen kanıtlanınca yalnız kurulum otomasyonunu beklemeye al ve '1. Bölüm tamamen bitti, 2. Bölüm (görüntü, ses, dil, altyazı ve çözünürlük/kalite kontrolü) için emrini bekliyorum' yaz.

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

# MADSC55 TV V2 — Kalıcı kalan işlerin uygulama sırası

Tarih: 2026-12-01. Başlangıç: 1. madde; 4/63 kullanıcı onaylı aşama kapanışı. Bu liste önceki 63 maddelik denetim planını korur; doğrulanmamış işler takipte kalır. Yeni PR kanıtlarını önce kontrol et; tamamlanmış işleri yeniden yapma. Bu belge tek başına teknik tamamlanma kanıtı değildir.

## Sabit kurallar

- Büyük ana M3U8 dosyasını sohbetten açma; yalnız güvenli otomatik hash/manifest kontrolleri kullan.
- Yetkisiz kanal silme, taşıma veya değişiklik yapma. Sağlam farklı URL alternatiflerini koru.
- Çalışan yabancı arşiv taramasına dokunma; durdurma, yeniden başlatma, schedule değiştirme yok.
- Yalnız Türk, KKTC, Azerbaycan, Türkî ve yabancı isimli Türkçe yayınlar hedeflenir. Yabancı yayın keşfi ve IBO Player cihaz testi yasak. Pasif/arşiv kategorilerine EPG/logo arama yok.
- 685 SECURITY HOLD ve 48 yasaklı kayıt korumasını kaldırma. MASTER_TODO.md değiştirme.
- Her adımda önce mevcut kanıtı kontrol et; eksikse düzelt, regresyon ve gerekli gerçek canlı kabulü doğrula. Aynı head SHA için Offline CI ve Production Security Gate SUCCESS olmadan merge yok. SKIPPED canlı kabul değildir.
- Her maddeyi kalıcı numarasıyla izle; tamamlandığında kanıt URL, commit, PR, tarih ve kabul kapsamı ekle. Engelliyse nedenini ve sonraki adımı yaz; bağımlı işi kanıtsız geçme. Yeni işler yeni numarayla eklenir, eskiler silinmez. DEVAM_NOTU.md ve state.json ile mutabakat yap. İdari kapanış teknik PASS değildir. Kapsam dışı geçmiş işler yeniden yetkilendirilmeden açılmaz.
- Başlangıç kanıtı: PR #852–858 için 14/14 PR CI başarı; #46203302788 canlı Stage 2 failure; #869–880 ve daha yeni sonuçlar kontrol edilecek. #853 manifest-only, #854–856 kısmi entegrasyon açıklamaları. Geçmiş Drive restore #43117212383 ve #43241168321 yeni kasa restore kanıtı değildir.

## Aşama 1 — Durum ve güvenlik

- [x] 1. En son PR #869–#880 ve sonraki PR/main Actions sonuçlarını, #46203302788 Stage 2 başarısızlığını ve sonraki düzeltmeleri mutabık hale getir; yalnız hâlâ açık hataların kök nedenlerini düzelt.
- [x] 2. 34 kanonik görev ile MASTER_TODO ve DEVAM_NOTU kayıtlarını karşılaştır; idari kapanışları gerçek kabulden ayır, yeni kanıtı olanları yeniden çalıştırma.
- [x] 3. 685 SECURITY HOLD ve 48 engelli kanal korumasını tüm giriş/yayınlama yollarında doğrula; kilitleri kaldırma.
- [x] 4. Mevcut çalışan yabancı arşiv taramasına dokunmadan bitmiş checkpoint/artifact ve kapsam sonuçlarını oku; güvenli devam noktasını belirle.

## Aşama 2 — YABANCI ARŞİVİ

- [ ] 5. Mevcut tarama sonuçlarını tamamlanmış paketlerden birleştir; 15.940 tarihsel kapsamı güncel kanıtla mutabık hale getir.
- [ ] 6. Türkiye kanallarını tespit et.
- [ ] 7. KKTC kanallarını tespit et.
- [ ] 8. Azerbaycan kanallarını tespit et.
- [ ] 9. Türkî ülkelerin kanallarını tespit et.
- [ ] 10. Yabancı isimli Türkçe yayınları gerçek dil kanıtıyla tespit et.
- [ ] 11. Uygun kanalların gerçek görüntü ve ses kanıtını doğrula.
- [ ] 12. PR #853 GS TV/KANAL D2 manifest düzeltmesinin fiziksel uygulanmasını kontrol et; eksikse yalnız yetkili değişikliği uygula.
- [ ] 13. Kabul edilmiş hedef kanalları YABANCI ARŞİVİ kategorisinin 1. sırasından başlayarak kayıpsız fiziksel taşıma zincirini tamamla.
- [ ] 14. 384 adayın saatlik yeniden inceleme entegrasyonunu doğrula; çalışan taramayı yeniden başlatma.
- [ ] 15. Ana M3U8 ve parts sıra, içerik ve SHA bütünlüğünü otomatik kontrol et.

## Aşama 3 — OWNER_DIRECT_COMMAND

- [ ] 16. Kanal ekleme, yetkili silme, taşıma, kopyalama komutlarını tamamla.
- [ ] 17. Kanal adı, sıra, URL, logo ve EPG düzenleme komutlarını tamamla.
- [ ] 18. Kategori oluşturma ve sıralama komutlarını tamamla.
- [ ] 19. Kategori gizleme komutunu tamamla.
- [ ] 20. Kategoriyi playlistten kaldırırken şifreli arşivde kayıpsız koruma komutunu tamamla.
- [ ] 21. Kategoriyi şifreli arşivden tek komutla geri yüklemeyi tamamla.
- [ ] 22. Sohbet komutlarını doğrulanmış yetki, SHA bağlı fiziksel M3U8/parts yayınlama ve regresyon zincirine bağla.

## Aşama 4 — Arşiv ve tekrar engelleri

- [ ] 23. DELETED_BROKEN_ARCHIVE için ad, URL, tvg-id ve logo alanlarını doğrula.
- [ ] 24. Yetkili silinmiş ve kesin bozuk kayıtların şifreli saklama zincirini tamamla.
- [ ] 25. Arşiv engelleme filtresini bütün keşif kaynaklarına bağla.
- [ ] 26. Yeniden arama, test ve ekleme engellerini uçtan uca doğrula.
- [ ] 27. DEDUP_ARCHIVE birebir URL ve kesin ölü kayıtların yetkili şifreli arşivlenmesini tamamla.
- [ ] 28. Farklı URL'li sağlam yayınların ve aynı isimli farklı kimliklerin korunmasını doğrula.

## Aşama 5 — Türk/Türkî keşif

- [ ] 29. GitHub gerçek hedef odaklı keşif kabulü.
- [ ] 30. Gist gerçek hedef odaklı keşif kabulü.
- [ ] 31. GitLab gerçek hedef odaklı keşif kabulü ve hız sınırı koruması.
- [ ] 32. Codeberg gerçek hedef odaklı keşif kabulü ve hız sınırı koruması.
- [ ] 33. YouTube gerçek canlı yayın keşif ve yayıncı doğrulaması.
- [ ] 34. Resmî TV gerçek yayın keşif kabulü.
- [ ] 35. Yabancı yayınların aranmadığını ve kabul edilmediğini doğrula; geçmiş Internet Archive kanıtını yalnız hedef kapsam için değerlendir, yabancı keşfi yeniden açma.
- [ ] 36. Yeni adresleri karar hafızası ve mükerrer filtresine bağla.
- [ ] 37. Yeni adayların üç aşamalı gerçek AV kontrolünü tamamla.
- [ ] 38. Sağlam yeni kanalları YEDEKLER sonuna otomatik fiziksel ekleme zincirini tamamla.

## Aşama 6 — Medya ve kalite

- [ ] 39. HLS güvenli canlı medya kabulü.
- [ ] 40. DASH güvenli canlı medya kabulü.
- [ ] 41. FFmpeg izolasyonunu tüm medya motorlarına bağla.
- [ ] 42. ASR gerçek konuşma tespiti ve hata izolasyonu kabulü.
- [ ] 43. OCR gerçek ekran metni kabulü.
- [ ] 44. WebVTT gömülü/ayrı gerçek altyazı kabulü.
- [ ] 45. Bağımsız Türk/Türkî yayın kimliği doğrulaması (eski #15 kapsam muafiyetini geriye dönük bozma).
- [ ] 46. Gerçek çözünürlük, bitrate ve açılış süresi ölçümü.
- [ ] 47. En kaliteli aynı kimlikli yayını ana kategoriye otomatik taşıma zinciri.
- [ ] 48. Sağlam alternatiflerin YEDEKLER'de otomatik korunması.

## Aşama 7 — Logo ve EPG

- [ ] 49. Aktif gerçek AV kanıtlı Türk/Türkî kapsamı kesinleştir.
- [ ] 50. Pasif/arşiv kategorilerini logo ve EPG aramalarından çıkaran filtreyi doğrula.
- [ ] 51. Eksik logoları güvenilir kaynaklardan tamamla.
- [ ] 52. Eksik tvg-id kimliklerini kesin eşleştir; çözümsüzleri yanlış eşleştirme yerine kaydet.
- [ ] 53. Güncel XMLTV program bilgilerini doğrula.
- [ ] 54. Doğrulanan metadata değişikliklerini yetkili fiziksel playlist yayınlama zincirine bağla.

## Aşama 8 — Nihai kabul

- [ ] 55. Ayrı Türk yetkili özel Fernet kasasının bağımsız harici restore kabulü.
- [ ] 56. Yeni DELETED_BROKEN_ARCHIVE ve DEDUP_ARCHIVE üretim arşivlerinin gerçek bağımsız geri yüklemesini doğrula.
- [ ] 57. Ayrıştırılamayan playlist kaydını incele; düzeltme ayrı yetkiye bağlı.
- [ ] 58. Eski inceleme kuyruklarını güncel kullanıcı kapsamıyla mutabık hale getir: #3 46 çözümsüz kimlik, #4 1866 inceleme/19 eksik hash, #5 26 eşleşmemiş EXTINF, #6 2643 eski kayıt, #9 engelli resmî kaynak, #15 kimlik/AV kapsam sınırı, #16 89 retry, #17–21 ve #34 canlı eksikler, 7650 eski aday, 1143 arşiv hash farkı; yalnız hedef kapsam ve yetki dahilinde, geçmiş kapsam muafiyetleri ve karar hafızası korunarak. 685 kilitli kaydı canlı teste alma.
- [ ] 59. #28–33: 1000/2000 kayıtlık paketlerin gerekiyorsa gerçek teknik bütünlük, AV ve restore kanıtlarını mutabık hale getir; IBO cihaz testi hariç.
- [ ] 60. Dört bloğun birleşik test paketinin CI entegrasyonunu doğrula.
- [ ] 61. Offline CI ve Production Security Gate sonuçlarını aynı güncel commit için doğrula.
- [ ] 62. Uçtan uca otomatik yayınlama, koruma, geri yükleme ve idempotency kabulünü doğrula.
- [ ] 63. DEVAM_NOTU.md ve v2/tasks/state.json dahil görev kayıtlarını yalnız gerçek kabul kanıtlarıyla güncelle; kalan/engellenen işleri kaybetme.

## Aşama 1 — 2026-12-01 ara kanıt (henüz kabul değil)

- Madde 1: #881 aynı head 8878d57 için Offline CI 46728004615 ve Production Security Gate 46728004613 SUCCESS; merge a0e27316. #876 (46685034880/46685034891), #878 (46704540582/46704540489), #879 (46712602868/46712602844), #880 (46724293823/46724293908) PR kapıları SUCCESS. #880 sorgu anında merged=false. Tüm main canlı koşuları ve eski 46203302788 başarısızlığının güncel kapanışı henüz mutabık değil.
- Madde 2: main state.json 34/34 completed; önceki denetimde 14 görev kabul kapsamında teknik, 20 kısmi/idari olarak ayrıldı. #5/6/17–21/28–34 kapsam kapanışları gerçek canlı kabul yerine geçmez; #15 tarihsel hash kabulü canlı AV değildir. 63 madde ve kapsam muafiyetleri korunur. Güncel tüm alt kayıtların mutabakatı açık.
- Madde 3: 46728004613 güvenlik job SUCCESS; exact authorized 685 migration kontrolü SUCCESS, 685 eski retry plan üretimi SKIPPED, arşiv/paket ve Türkçe triage regresyonları SUCCESS. Tüm giriş/yayınlama yolları ve 48 engelli kanalın güncel uçtan uca doğrulaması açık. Kilitler kaldırılmadı.
- Madde 4: 46512399712 artifact listesi 15424142303, 15423298110, 15423158287, 15422758570 erişilebilir (expired=false); bunlar güncel tüm yabancı arşiv checkpoint kapsamı değildir. Güncel paket/coverage mutabakatı ve güvenli devam noktası açık; çalışan tarama değiştirilmedi.
- 2026-12-01 kullanıcı kararı: 48 yasaklı kayıt mevcut arşivde korunacak, ekstra işlem yapılmayacak. Aşama 1 maddeleri 1–4 kullanıcı onayıyla kapatıldı (4/63); bu idari aşama kabulü, yukarıdaki eksik teknik kanıtların tamamlandığı iddiası değildir. Güncel main #881 sonrası 46728669412 ve 46728669599 SUCCESS. Stage 2 canlı 46687905092 job 142786890162 SUCCESS. Yabancı arşiv planı 46723757844 job 142915923606 SUCCESS, artifact 15528920833; tam kapsam henüz doğrulanmadı, madde 5 altında takip edilecek. 48 kayıt envanteri 48/48, blob b4c4cf8290f5053eeab9e340e94a4ff981c79f25. Tüm giriş yollarının teknik kabulü sonraki ilgili arşiv maddelerinde korunur.

## Aşama 2 — runner hazırlığı (kabul bekliyor)

- 2026-12-01: 46723757844 schedule run SUCCESS; 20 batch (0–19), plan 15528920833 ve review 15533980493 SHA256 ile sabitlendi (stage2_wave_inputs.json).
- #853 yetkili 13 occurrence, KANAL D2 dahil, GS TV seçili önek dışında korunarak; runner mevcut checkpoint ve review SHA bağlarını, kayıpsız sıralamayı, fiziksel geçici M3U8/parts üretimini ve SHA kontrolünü doğrulayacak. Repo yayınlama yetkisi verilmedi; mevcut production gate connector-only politikasına dokunulmadı.
- 384 aday için 16 paketlik replay ve stale revision regression eklendi; gerçek saatlik queue kabulü ayrıca gerekir.
- 5–15 açık: runner sonucu, fiziksel main yayını ve gerçek tam kapsam kanıtı olmadan tamamlanmış işaretlenmez. Sayacı 4/63 olarak koru.

## Paket A — ortak işlem entegrasyonu, kabul bekliyor

- #883 merge 0b172872; Offline CI 46734470027 ve Security Gate 46734470034 SUCCESS; runner receipt artifact 15536036260 mevcut. Fiziksel main yayın kabulü henüz yok.
- package_a_transaction.py ortak SHA bağlı owner/metadata/kategori arşiv/dedup/kalite/admission fiziksel öneri motoru; iki doğrulanmış arşiv zorunlu. test_package_a_transaction.py ve mevcut cross-block regresyonlar Offline CI içine bağlandı. Üretim arşivleri, altı canlı kaynak ve connector yayın işlemi bu fixture testleriyle kabul edilmiş sayılmaz.
- 5–38 maddeleri açık; canlı kanıt, fiziksel main yayın ve tüm keşif/test yollarına arşiv engeli entegrasyonu ayrı kabul gerektirir. 4/63 kullanıcı onaylı kapanış korunur.

## Devam kaydı

- Sıradaki: 5. madde. Aşama 1 kullanıcı onaylı kapanış; teknik eksikler yukarıda kayıtlı.
- Bu belge değişikliği yalnız takip planıdır; playlist, arşiv, workflow ve görev statülerini değiştirmez.

## Paket B — 2026-12-01

- Paket A #884 merge f8c9a8be; Offline CI 46737808025 ve Security Gate 46737807929 PASS.
- Paket B: aktif hedef kanal metadata/EPG fiziksel öneri, bağımsız arşiv hash doğrulama ve medya/kalite/1000–2000 paket regresyonları CI hattına eklendi.
- 5–63 gerçek üretim kabulü açık; 4/63 kullanıcı onaylı kapanış korunur. Canlı AV, fiziksel main yayını, bağımsız gerçek kasa restore ve tüm paket kanıtları olmadan nihai state/DEVAM kapanışı yapılmaz.

## 1 Aralık 2026 — Başlangıçtan bugüne birleşik denetim ve kalıcı devam emri

Kullanıcı isteği: Yapılan, kalan ve sonradan eklenen bütün işler kayıt altında tutulacak; sonraki oturumlar bu listeyi okuyarak kaldığı yerden devam edecek. Bu bölüm önceki 63 maddeyi silmez, yeniden numaralandırmaz veya kanıtsız kapatmaz. Eski 34 görev ayrı numara dizisidir.

### Gerçek durum ve tamamlanan çalışmalar
- Eski state.json: 34/34 completed; kabul kapsamına göre 14 teknik/kapsam kabulü, 20 kısmi/idari (aşağıdaki özet). Yeni defter: 4/63 kullanıcı onaylı kapanış, 59 açık; bunun içindeki 60–61 için kod/son PR CI kanıtı mevcut, kalıcı kapanış ayrı mutabakat gerektirir.
- Eski görev 1 kaynak entegrasyonu, 2 gruplu CI, 7 adaptörler, 8 doküman/Archive kaynak araştırması, 10 TR/AZ API/EPG eşleştirme altyapısı, 11 83 referans/68 hash, 12 34209/34209 tarihsel tarama (12968 gerçek AV), 13 yetkili Drive restore 4955+107, 14 tarihsel koruma, 15 4955/4955 adres mutabakatı (yayıncı sahipliği muaf), 22 tarihsel YEDEKLER TRT1 QHD/DHA HD sıra, 23 canlı Master, 24 entegre keşif 46 kaynak/7769 aday/801 AV ve 7819 restore, 25 zaman aşımı/retry, 26 hata izleme, 27 SHA/görev motoru kabul kayıtları. Bu 16 başlığın bir kısmı yalnız kaynak veya tarihsel kapsam kabulüdür; önceki 14/20 denetim sınıflaması daha dar teknik ölçüt kullanmıştır. Sayılar birbirine eklenmez.
- Eski 3: 50 kimlik, 4 AV, 46 çözümsüz. 4: 4955 kimlik, 1866 inceleme (1658 kısmi medya, 173 kaynak, 30 retry, 5 diğer), 19 eksik hash. 5: 26 eşleşmemiş EXTINF (6 placeholder, 19 URI yok, 1 erişilemez), 6: 2643 eski kayıt kapsam muafiyeti, 9: 27 resmî sayfa/26 erişim/TRT Spor 403, 16: 89 retry/0 yeni AV. 17–21: tarihsel kurtarma/AV/EPG/checkpoint/kaynak açıkları idari kapsam kapanışı; 28–33: 1000/2000 paketler yapısal 4301 eşleşme, sıfır mükerrer/eşleşmemiş, nihai AV/restore kabulü açık; 34: sağlayıcı hız sınırı ve canlı kaynak kabulü açık. Kullanıcı muafiyetlerini bozma; sadece güncel hedef kapsamı ele al.
- #852 Türk/Türkî seçim, #853 GS TV/KANAL D2 manifest-only, #854 komut/arşiv, #855 keşif/kalite/YEDEKLER, #856 medya güvenliği/restore, #881 kalıcı plan, #882 ilk dört madde, #883 pinned wave runner, #884 Paket A ortak işlem, #885 Paket B metadata/restore/regresyon main dalında. Kod merge'i fiziksel yayın değildir.
- #882 merge 6a9c456e, CI 46729696185/46729696165 PASS; #883 merge 0b172872, CI 46734470027/46734470034 PASS; #884 merge f8c9a8be, CI 46737808025/46737807929 PASS (574f21b1 fixture kodlama düzeltmesi); #885 merge 4d251500, CI 46739523909/46739523892 PASS. Main #885 sonrası security gate 46740290488 PASS, Offline CI 46740290561 denetim anında çalışıyor; sonraki sonucu oku.
- Ana playlist blob 7100032562cdca498035afc169e05ef20312180a; parts manifest blob da4531ad1c5a3b69864640b4897ed384b4a2eb8b. Büyük playlist içeriği sohbetten açılmadı. #883 receipt 15536036260 mevcut; gerçek main yayını kabulü açık.
- Yabancı arşiv kalıcı raporu: 46225300038'e kadar 80/638 paket, 2000/15940 kayıt (%12,55), 558 paket/13940 kayıt bu eski rapora göre kalan. 46723757844 başarılı 20 paket (0–19) önceki kapsamla örtüşebilir; doğrudan toplama. 384 aday gerçek saatlik replay kabulü açık. 685 SECURITY HOLD, 48 yasaklı kayıt korunacak; 7650 eski aday ve 1143 hash farkı tarihsel, çakışma mümkün.

### Bundan sonra uygulama sırası (sekiz iş paketi; gereksiz yeni altyapı yazma)
1. **5–15 YABANCI ARŞİVİ:** bitmiş checkpointleri revision/occurrence bazında birleştir; 15940 kapsamı mutabık hale getir; TR, KKTC, AZ, Türkî ve yabancı isimli Türkçe yayınları gerçek AV/dil kanıtıyla ayır. #853 yetkili 13 önek (KANAL D2 dahil, GS TV önek dışı fakat silinmez) ve kabul edilen diğerlerini kategori 1. sırasından başlayarak kayıpsız fiziksel ana M3U8/parts olarak connector PR'ına uygula. 384 saatlik kuyruk ve SHA/record conservation kabulünü doğrula. Aktif tarama değiştirilmez.
2. **16–22 OWNER_DIRECT_COMMAND:** Türkçe doğal komut kapsamı (ekle, yetkili sil, taşı, kopyala, ad/sıra/URL/logo/EPG, kategori oluştur/sırala/gizle/şifreli kaldır/geri yükle); gerçek yetkili SHA-bağlı işlem → fiziksel dosya → iki kapı → main ve geri okuma. Mevcut package_a_transaction.py kullan; fixture ile gerçek kabulü karıştırma.
3. **23–28 Arşivler:** DELETED_BROKEN_ARCHIVE ad/URL/tvg-id/logo ve şifreli saklama, tüm altı kaynak ve test öncesi tekrar arama/test/ekleme engeli; DEDUP_ARCHIVE kesin ölü ve yetkili birebir URL kopyaları, aynı isimli farklı kimlik ve sağlam alternatifler korunur. Üretim arşivlerini doğrula; yetkisiz silme yok.
4. **29–38 Keşif:** GitHub, Gist, GitLab, Codeberg, YouTube, Resmî TV gerçek hedef keşfi; yalnız Türk/Türkî/Türkçe, yabancı keşif yok. Hız sınırı, karar hafızası, mükerrer engel, üç turlu gerçek AV; yeni sağlam kayıtları YEDEKLER sonuna otomatik fiziksel ekle. Dizin bilgisi tek başına yeterli değil.
5. **39–48 Medya/kalite:** güvenli canlı HLS/DASH, bütün FFmpeg yolları izolasyonu, ASR/OCR/WebVTT gerçek kanıt, bağımsız kimlik, çözünürlük/bitrate/açılış ölçümü; en iyi aynı kimlikli yayın ana kategoriye, diğer sağlamlar YEDEKLER'e fiziksel taşınır. Eski #15 muafiyetine dokunma.
6. **49–54 Logo/EPG:** yalnız aktif gerçek AV kanıtlı hedef yayınlar; pasif/arşiv hariç. Güvenilir eksik logo, kesin tvg-id, güncel XMLTV, fiziksel metadata yayını. Önceki 46201976947 raporu 18330 toplam/17311 eksik ID/4363 eksik logo/1636 yayıncı kontrolü/68 program/0 yeni öneri; toplam eksiklerin hepsi hedef kapsam değildir. Paket B proposal motoru var, canlı yayın kabulü açık.
7. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): **55–59 Restore/paket/eski kuyruk:** ayrı Türk yetkili Fernet kasası ve yeni silinen/bozuk/mükerrer arşivler bağımsız harici restore; önceki Drive kanıtı yeni kasanın kanıtı değil. Tek ayrıştırılamayan kayıt salt okunur inceleme, düzeltme ayrı yetki. Eski kuyrukları güncel kapsam ve muafiyetlerle mutabık hale getir; gerçek 1000/2000 paket AV/SHA/restore. IBO cihaz testi hariç.
8. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): **60–63 Nihai kabul:** mevcut birleşik regresyonlar ve iki CI kapısının güncel head kanıtı, gerçek otomatik yayın/koruma/restore/idempotency zinciri ve DEVAM_NOTU.md/state.json final mutabakatı. 63/63 sadece gerçek kabul veya açıkça belirtilmiş kullanıcı kapsam kapanışı ile; fixture, skipped ve merge tek başına yeterli değil.

Kalıcı devam noktası: **5. madde / Paket 1**. Her yeni çalışmada önce güncel main ve mevcut Actions kanıtını oku, bitmiş işleri tekrar yapma, eksiklerin kök nedenlerini düzelt. Yeni talepler yeni kalıcı maddelerle kayıt edilir. Her kabul için tarih, PR, commit, run/artifact, kapsam ve açık eksik kaydı ekle. Kullanıcıya ilerleme sayısını gerçek defterden bildir. Bu denetim yalnız dokümantasyon güncellemesidir; playlist, parts, arşiv ve çalışan workflow'lar değişmez.


## 2 Aralık 2026 — Kullanıcı kapsam değişikliği (önceki yabancı arşiv planına üstün gelir)

YABANCI ARŞİVİ şimdilik yalnız kullanıcının açık komutlarıyla yönetilir: taşıma, yer/sıra değiştirme, kategoriden kaldırma ve açıkça yetkilendirilmiş silme. Kaldırma ile kalıcı silme ayrı işlemlerdir; yetkisiz silme yok. Mevcut güvenlik, SHA, kayıt bütünlüğü ve arşiv koruması devam eder.

- 5–14: otomatik yabancı arşiv tarama, TR/KKTC/AZ/Türkî/dil tespiti, AV/kalite incelemesi, #853 ve diğer otomatik önek sıralaması, 384 adayın otomatik yeniden incelemesi şimdilik kapsam dışı/ertelendi. Tamamlanmış olarak işaretlenmez. Kullanıcı yeniden yetki verene kadar yeni çalışma veya yayın koşusu başlatılmaz. Mevcut çalışan taramaya müdahale edilmez.
- 15: yalnız yetkili manuel işlem sonrasında M3U8/parts ve kayıt bütünlüğü kontrolü kalır.
- Yabancı arşiv için otomatik keşif/ekleme, logo/EPG ve otomatik kalite taşıması yapılmaz. 29–54 diğer yetkili hedef kategoriler için geçerlidir; yabancı arşiv hariç.
- #886 kalıcı denetim main merge 0f42c5dd, CI 46848903018/46848902979 PASS. #887 main merge 1ec78138, CI 46849560840/46849560912 PASS; main yayın koşusu 46850045301 eski arşiv kimliği uyuşmazlığı nedeniyle başarısız, otomatik yayın kabulü yok. #894 bu otomatik yayın düzeltmesi kullanıcı kararıyla ertelendi; merge edilmez. #891 ve #893 yetkili manuel 8+10 kayıt taşıması main'de; #892 fast-track main'de. Bu önceki manuel taşımalara dokunulmaz.
- 4/63 kullanıcı onaylı kapanış korunur; 10 madde (5–14) ertelendi, 49 diğer açık madde. Teknik kabul ile kapsam ertelemesi birbirinden ayrılır.
- Yeni devam noktası: **15 (manuel bütünlük kontrolü), ardından 16–22 OWNER_DIRECT_COMMAND**; sonra 23–63 mevcut kapsamla sırayla. Eski tarihsel görev kayıtları silinmez. 685 SECURITY HOLD ve 48 yasaklı kayıt koruması aynen sürer.


## 2 Aralık 2026 — Birleşik final entegrasyonu, teknik kabul ayrımı

- #896 main merge 678529ab, Offline CI 46855188085 ve Security Gate 46855188092 PASS: kesin sıra/aralık komutları ve kayıpsız arşive kaldırma.
- #897 main merge 918636bf, Offline CI 46857733661 ve Security Gate 46857733365 PASS: Türkçe metadata, kanal ekleme, yeni kategori, gizle/geri yükle altyapısı. Gerçek üretim komut yayını kabulü açık.
- Final dal: final_integration.py, doğrulanmış şifreli engel indeksini altı sağlayıcılı adaptör zincirine bağlar; eksik sağlayıcıda işlem reddedilir; doğrulanmış adayların YEDEKLER'e kayıpsız kabulü, kalite ve aktif metadata önerileri, yabancı arşiv byte koruması ve kaynak SHA bağlı parts yeniden üretimi. XMLTV zaman aralığı doğrulaması sıkılaştırıldı. Birleşik fixture testleri mevcut Paket B CI kapsamına eklendi.
- 23–63 için bu commit canlı kabul, gerçek harici restore veya fiziksel main yayını kanıtı değildir. Kullanıcının 63/63 nihai teslim hedefi kayıtlıdır; kanıtsız teknik tamamlanma işaretlenmez. 5–14 ertelenmiş kapsam olarak korunur, 4 idari kapanış ve 49 açık madde kalır. Yeni entegrasyonun CI sonucu ve canlı kabul ayrı izlenir.
- Yabancı arşiv taramasına, playlist ve arşivlere dokunulmadı; gerçek kanal silinmedi.


## 2 Aralık 2026 — Kalıcı kullanıcı politikası: yalnız açık Türk/Türkî yayın

Şifreli/DRM yayın kabulü, şifreli kanal arşiv kategorisi oluşturma/taşıma, yabancı yayın keşfi/tarama/otomatik sıralama iptal. Eski yabancı ve şifreli yayın workflow işleri kaldırılır; yeni otomatik yabancı arşiv koşusu başlatılmaz. Önceden çalışan koşulara müdahale edilmez. Mevcut playlist ve kategoriler bu politika PR'ında fiziksel olarak silinmez. Kullanıcı yetkili manuel taşıma/kaldırma/silme komutları mevcut kayıtlar için korunur.
Yeni otomatik kabul yalnız Türkiye, KKTC, Azerbaycan, Türkî ülkeler ve bağımsız doğrulanmış Türkçe/Türkî yayın; gerçek üç AV turu ve URL hash bağlı şifresiz kanıt zorunlu. DRM/şifreli kanıt varsa DELETED_BROKEN_ARCHIVE şifreli kara listeye URL hash olarak eklenir; oynatılabilir kayıt veya kategori oluşturulmaz. Belirsiz şifre durumu kabul edilmez. Yeni entegrasyonun gerçek üretim arşivine kalıcı yayın ve tüm eski giriş yolları ayrı doğrulanır. Şifreli kayıt saklama güvenliği ile şifreli yayın birbirinden farklıdır; silinen/bozuk arşiv verisi şifreli korunmaya devam eder.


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


### 2026-12-04 — Nihai sahip emri: iki bölüm
Bölüm 1 sırası: (1–9) altı kaynak erişimi, metadata filtreleri, saatlik fiziksel YEDEKLER ekleme, büyük harf ve ölçülmüş kalite etiketi altyapısı; (10–18) gerçek OWNER işlemleri ve aktif hedef logo/tvg-id/XMLTV fiziksel güncelleme; (19–21,34–36) #693 biçim, tek ayrıştırılamayan kayıt, canonical parts bütünlüğü, saatlik otomasyon ve eski 34/63 görev teknik mutabakatı. Eski kayıtların kanıtsız kapanışları açık kalır, iptal edilmiş arşiv kapsamı geri açılmaz. Bölüm 2 (22–33 ve canlı kabul gerektiren eski maddeler) yalnız yeni açık sahip emriyle. Ölçülmemiş çözünürlük etiketi uydurulmaz. Bölüm 1 gerçek kabulünden sonra saatlik kurulum durdurulur; #905 ancak gerçek kanıtla kapatılır. Her adım güncel main temelli gerçek uygulama PR'ı, aynı head iki kapı PASS, merge ve fiziksel kabul gerektirir. İlk değişiklik yeni metadata adaylarının büyük harf normalizasyonudur; kaynak erişimi ve diğer kabul maddeleri henüz açık.

### 2026-12-04 — Bölüm 1 kaynak erişimi devamı
#947 main `351291b42a1f044fb360f64682d0afdc559697a9`, main CI 47319131767/47319131973 PASS. Metadata job 144994362764 SKIPPED because squash commit omitted required marker; no live provider acceptance. This checkpoint requests a fresh metadata-only receipt via existing reviewed trigger. No playlist edits or AV tests.

### 2026-12-04 — Güncel altı kaynak kanıtı
#948 main 0a524cd57cc0abfd932c838ebc5051b610dc382f. Main CI 47320060045 and security 47320059879 PASS; metadata job 144997479048 SUCCESS. GitHub 133 hints, YouTube 6, Gist and GitLab observed (0 hints), Codeberg rate limited, official TV 55/193 failed. Added 0, deleted 0, live tests 0. No physical append needed; full source acceptance remains open. Next: bounded official publisher diagnostics and Codeberg retry without weakening transport checks.


### 2026-12-04 — Bölüm 1 doğrulama ara kaydı
#941 merge d7ae7b07775d48264c89621035e0aa79bfbd71a4, PR CI 47301920694/47301920625 PASS. #954 merge 44706bb276095d6037c23ac5ebe966be56c58f70, PR CI 47354727505/47354727506 PASS, main security 47355637962 PASS; main metadata job 145120132576 in progress at inspection. #955 merge 77044387bd8ed1c0f9e0c5c1655d06e3f199594e, PR CI 47356088619/47356088614 PASS: missing EPG IDs require independent publisher evidence. Historical #940 physical receipt: two metadata records, 61 programmes, zero deletions; not full current acceptance. Refresh active metadata receipt on reviewed main using [package-b-active-metadata]. No new playlist, archive changes or live media checks. Section 1 remains OPEN: provider access, current physical logo/EPG, #693 and final integrity/ledger reconciliation not fully verified. Section 2 remains disabled pending explicit owner order. Hourly schedule unchanged.

### 2026-12-04 — Güncel 1. Bölüm EPG kanıtı
#956 main `3514cb6`; main Offline CI 47358000094 ve Production Security Gate 47357999847 PASS. Package B job 145129971612 / artifact 15851124302: 141 aktif kayıt, 0 playlist değişikliği; güncel EPG 61 program, 6 süresi geçmiş slot yerine 6 gelecek slot. Tek ana playlist ve 22 parça birebir eşleşiyor (18.519 kayıt); cihazdaki İBO #693 görünümü bu kontrolden ayrı ve açık. Altı kaynak koşusu 47355637984 tamamlandı; Codeberg hız sınırı ve resmî TV 55/193 erişim sorunu açık. Bu PR yalnız EPG dosyasını ve üç görev defterini günceller; 1. Bölüm açık, 2. Bölüm kapalı, saatlik otomasyon değişmez.

### 4 Aralık 2026 — Aktif Türk kanalları ve İBO sayaçlarının kontrolü

#957 sonrasında ana daldaki rehber, doğrulanmış XMLTV çıktısıyla bayt düzeyinde aynı. TV4'ün 61 programı ana listedeki 24. ve 180. kayıtlara bağlı. Ana dal testleri başarılı. [Rehber](https://github.com/Madsc55/MADSC55-TV-V2/blob/286381f7f2039cd80b5d3d9ad5845354ff8f736a/madsc-epg.xml) · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/47360577448) · [Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/47360577338)

Logo ve EPG için yalnızca aktif kategorilerdeki, katalog ülkesi TR olarak doğrulanan TV kanalları işlenir. Yeni çıktı eksik logo ve tvg-id sayılarını, önerilen alan değişikliklerini ve gerçek programı olan kayıtları ayrı gösterir. [Kapsam ve testler](https://github.com/Madsc55/MADSC55-TV-V2/pull/958)

Ana dosya ile 22 parçası birebir eşleşiyor. 16 kategoride toplam 18.519 kayıt var. Diğer IPTV uygulamasında BELGESEL 19, YEDEKLER 1.708 ve ANA ARŞİV 1 görünüyor. Sahip İBO'da aynı kategori sırasını bildirdi. Güncel İBO sayaç teyidi ve kalan Türk kanallarının Logo/EPG kabulü açık. Bölüm 2 sahibin açık emrini bekliyor. [İBO takibi](https://github.com/Madsc55/MADSC55-TV-V2/issues/693)

### 4 Aralık 2026 — Son sahip emri: yalnız Türk TV kanalları
Yeni otomatik keşif, geçici YEDEKLER kabulü ve aktif Logo/EPG işlemleri yalnız katalog ülkesi TR olarak doğrulanan TV kanallarıyla sınırlıdır. Türkî ülke ve diğer yabancı kanallar otomatik kapsam dışıdır. Mevcut kayıtlar ve arşivler değiştirilmez; canlı medya incelemesi ve Bölüm 2 kapalı kalır. Bu kural önceki geniş Türkî keşif kapsamının yerine geçer. Gerçek erişim ve fiziksel kabul ayrı doğrulanır.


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

<!-- CI checkpoint: PR #967 retargeted to main; require both exact-head gates before merge. No operational change. -->

### 2026-12-04 — Sahip emri: diaspora Türkçe TV keşfi
- [ ] TR-57 (Bölüm 1 A): Search worldwide foreign-country lists/sites for Turkish-language television, especially DE, NL, FR, BE, AT, CH, GB/UK, US, BG, GR, MK, XK, RU and other countries. Search EURO D, EURO STAR, SHOW TÜRK, ATV AVRUPA, KANAL 7 AVRUPA, TV8 INT, TRT TÜRK, TRT AVAZ, TGRT EU, YOL TV, CAN TV, ARTI TV, TÜRKSHOW, RUMELİ TV, BALKAN TÜRK; Turkish characters and TR/TURK/TURKISH/TÜRKÇE/AVRUPA/EURO are discovery hints. A foreign catalogue country is not itself a rejection reason. Exact catalogue URL and unique identity plus explicit Turkish language metadata or exact owner-named channel identity required for provisional admission; ambiguous name-only hints remain pending, not verified language. No actual speech/media checks before Section 2.
- [ ] TR-58: Apply same radio/known encrypted/DRM exclusions, authenticated URL block and duplicate protection, uppercase provisional YEDEKLER append; preserve archives, existing scans and schedule. Verify real authorized metadata coverage before closing. Section 2 remains disabled.

<!-- CI checkpoint: PR #968 retargeted to main; require both exact-head gates before merge. No operational change. -->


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


### 2026-12-04 — Son sahip emri: tek toplu Bölüm 1 PR
Mikro-PR yasak. #985 iki kapı PASS ile main'e `2a1477e7f64443e8a4e965dcbdcf490c03b39a95` olarak birleştirildi. Kalan tüm Bölüm 1 teknik değişiklikleri tek çalışma dalında birleştir: TR-37–58 yetkili kaynak erişimi ve metadata, OWNER/arşiv koruma bağlantıları, aktif TR logo/tvg-id/XMLTV fiziksel eşleştirme, #693 İBO biçim/sayaç ve canonical playlist/parts bütünlüğü, görev mutabakatı. Aynı PR'da kod ve regresyonları tamamla; iki exact-head kapı PASS olmadan merge etme. Merge sonrası gerçek metadata keşfi ve yetkili fiziksel logo/EPG yayımını doğrula. Bölüm 2 kapalı, tek ana playlist ve mevcut taramalar korunur. Bu başlangıç kaydı teknik tamamlanma kanıtı değildir; toplu PR hazır olana dek draft kalır.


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

7. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): GitHub, Gist, GitLab, Snippets ve Codeberg kaynaklarının erişim eksiklerini gider.
8. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Resmî YouTube canlı yayın kaynaklarını tamamla.
9. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Resmî TV sitelerindeki 55/193 erişim sorununu gider.
10. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Genel canlı TV sitelerini, IPTV, M3U ve M3U8 liste sitelerini sisteme bağla.
11. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Dünya çapındaki izinli internet arama motorlarını ve arama API'lerini entegre et.
12. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Gitea, Forgejo, Codefloe, NotABug, Disroot, Bitbucket, SourceForge ve SourceHut kaynaklarını tamamla.
13. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Hugging Face, GitFlic, GitVerse, Framagit, GitGud, Launchpad, Pagure, Gitee ve Internet Archive kaynaklarını tamamla.
14. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): GitHub Pages, GitLab Pages, Codeberg Pages ve Cloudflare Pages kaynaklarını tamamla.
15. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Pastebin, Rentry ve Dpaste kaynaklarını tamamla.
16. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Raw GitHub, GitHubusercontent, jsDelivr ve Statically CDN kaynaklarını tamamla.
17. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): IPTV-ORG, Free-TV/IPTV, UzunMuhalefet/Legal-IPTV ve SphinxRoot/IPTV kaynaklarını doğrula.
18. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Bütün yeni kaynakların gerçek metadata erişimini doğrula ve mevcut saatlik keşif sistemine bağla.

### C — Türk ve Türkî kanal keşfi

19. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Türkiye, KKTC, Azerbaycan, Türkmenistan, Kazakistan, Özbekistan ve Kırgızistan TV kanallarının keşfini tamamla.
20. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Dünya çapında Türkçe yayın yapan diaspora TV kanallarını bul.
21. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Almanya, Hollanda, Fransa, Belçika, Avusturya, İsviçre, İngiltere, ABD, Balkanlar, Rusya ve diğer ülkelerdeki Türkçe yayın kaynaklarını araştır.
22. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): EURO D, EURO STAR, SHOW TÜRK, ATV AVRUPA, KANAL 7 AVRUPA, TV8 INT, TRT TÜRK, TRT AVAZ, TGRT EU, YOL TV, CAN TV, ARTI TV, TÜRKSHOW, RUMELİ TV ve BALKAN TÜRK gibi kanalların kaynak kapsamını tamamla.
23. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Yabancı isim taşıyan Türkçe TV kanallarının kimlik tespitini ve belirsiz aday inceleme sistemini tamamla.

### D — Otomatik kanal ekleme

24. Kaynak yetkisi, kanal kimliği, kaynak güncelliği, mükerrer kayıt, URL ve kapsam filtrelerini tamamla.
25. Kaynak kaybı koruması, kontrollü yeniden deneme, kaldığı yerden devam etme ve tek aday havuzu sistemlerini doğrula.
26. ✅ Yabancı dildeki yayınları, radyo, şifreli ve DRM yayınlarını keşif aşamasında ele.
27. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Uygun yeni kanalları BÜYÜK HARF isimleriyle, görüntü ve ses doğrulaması bekliyor işaretiyle YEDEKLER kategorisinin sonuna fiziksel olarak ekle.
28. ↪ Bölüm 2'ye aktarıldı (teknik kabul açık): Saatlik otomatik keşif ve kanal ekleme sisteminin gerçek üretim kabulünü tamamla.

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

ÇALIŞMA EMRİ: Bu sohbetten manuel olarak birinci bölümün kapsam içi eksiklerini tamamla. Saatlik otomasyon kapalı; ikinci bölüm kapalı.

PR #992: #991 dalındaki İBO sayaç karşılaştırması ve kayıt konumu denetimi regresyonlarıyla aktarıldı. Yeni tvg-id atamaları verilen XMLTV rehberinde ilgili kimliğe bağlı, geçerli zaman aralığı olan program gerektiriyor. Fiziksel logo/tvg-id yayımı ve güncel cihaz doğrulaması açık.

2026-12-05 — #992, 35–37. Ana playlistin ilk 12 kategori parçasındaki 868 kayıtta 257 boş tvg-id ve bir boş logo bulundu (09.KANAL 7 TÜRKNET). İncelenen Free-TV katalog kesitinde boş kimliklerden yalnız TRT COCUK 1440P QHD tam URL ile eşleşti; katalog feed etiketi SD. Bu sınırlı kesit, tarihsel 25 adayın listesi değildir. Yayıncı ve rehber doğrulaması açık. XMLTV ad eşleştirmesinde aynı kaynak kanalın çelişkili SD/HD etiketleri artık aday üretmez. İlgili 19 test geçti. Playliste yazılan logo/kimlik: 0.

2026-12-05 — #992 toplu Bölüm 1 doğrulaması. #991 kapalı, workflow değişikliği görevden çıkarıldı ve saatlik görev #992 / 1–45 sırasına bağlı (1–3). Ana dosya SHA-256 981ce3ff2c70e9c8f419ef046524f9e2fa9b46fdef7ff1d7dca8f19fbd0da7a4: 18.519 kayıt, 0 bozuk kayıt ve 22 parça birebir doğrulandı (31, 42). Resmî site dizini iki gerçek API yanıtıyla 298 katalog sitesi döndürdü. Bu sayı sitelerin tek tek erişilebilirliğini göstermez. Kaynak katalog Git blobları: channels.csv dee06378874f977f2a2a1842b80c995758caceaa ve feeds.csv 9546ba3a03ff06a04480c3d4e680d9c1cd7dc6dd. YouTube sorguları hedef ülkeler ve diasporaya uyarlandı, açık radyo ve şifreli adaylar elendi. 35 odak testi geçti. Fiziksel metadata hazırlığında DNS_UNVERIFIED; yeni logo/tvg-id yayımı ve güncel İBO cihaz gözlemi açık.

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

TARİHSEL (saatlik görev iptal edildi; yürütme talimatı değildir) — TOPLU TEK SEFERDE BİTİRME: Her :52 turunda kanıtlı ve uygulanabilir TÜM hazır Bölüm 1 maddelerini aynı çalıştırmada topluca uygula; logo, büyük harf, yetkili kanal ekleme ve defter güncellemeleri dahil. Her fiziksel işlemde mevcut şemaya uygun gerçek önceki/sonraki SHA-256 manifestini aynı commit içinde üret; farklı işlem türleri gerekiyorsa aynı PR içinde ayrı geçerli işlem commitleri kullan, mevcut gate koşullarını koru. Aynı head iki zorunlu test PASS olmadan merge etme. Main sonucunu doğrula. 45/45 gerçek kabulde dur ve '1. Bölüm tamamen bitti, 2. Bölüm (46–60) için emrini bekliyorum' yaz. Bölüm 2 kapalı.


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

YEDEKLER logo çalışması, son manuel tur: Number 1 TV, TV 41 (iki ayrı yayın kaydı) ve Astana TV’nin dört boş alanı, kesin katalog yayın eşleşmesi ve yayıncıya ait orijinal dosyalarla dolduruldu. YEDEKLER 1.364 kayıt, 385 boş logo alanı; bu sayı kapsam dışı ve doğrulanamayan kayıtları da içerir. Yabancı arşiv, kayıt sırası, diğer metadata, EPG ve Bölüm 2 değişmedi. Logo kabulü tamamlandı olarak işaretlenmedi.

Madde 25, çevrimdışı kaynak kaybı ve toparlanma düzeltmesi: HTTP 200 ile gelen boş liste, HTML hata sayfası ve tek yayının HLS manifesti başarılı keşif kaynağı sayılmaz. Önceki sağlam rapor karşılaştırma sırasında ezilmez; kaynak geri gelince ayrı rapor üretilir. Hata, yeniden deneme sınırı ve toparlanma testleri çevrimdışı geçti. Canlı kaynak kabulü açık; ana playlist, logo ve Bölüm 2 değişmedi.

Madde 32–34, çevrimdışı OWNER komutları: tek kanal, kaynak kategorisindeki kesin sırası verilerek başka kategoriye taşınabilir veya mevcut FAVORİLER kategorisine kopyalanabilir. Aynı URL’yi kullanan farklı favori kaydı taşınmaz ve ezilmez; belirsiz kopya reddedilir. Aynı URL’li iki ayrı kayıttan yalnız seçilen sıranın taşındığı, sağlam kaydın ve yabancı arşivin korunduğu, sonucun SHA-256 manifestiyle yeniden birleştiği test edildi. Üretim işlemi veya İBO cihaz testi yapılmadı; Bölüm 2 ve logo işi beklemede.

Madde 33–34, çevrimdışı OWNER kategori sırası: iki mevcut kategori tek komutla yer değiştirebilir. Komut listenin tam SHA-256 sürümüne bağlanır, diğer kategorilerin göreli sırası ile kayıt içerikleri korunur. Korunan arşivi etkileyen veya doğrulanmamış kayıt içeren işlem reddedilir. SHA-bağlı playlist ve parts üretimi çevrimdışı doğrulandı. Canlı işlem, kategori gizleme, ana playlist, saatlik otomasyon ve Bölüm 2 değişmedi.

Madde 24–25, manuel kaynak metadata doğrulaması ve toparlanma: 2026-12-06 18:10:59–18:11:02 UTC arasında yapılandırılmış IPTV-org Türkiye (184) ve Azerbaycan (7) katalog kaydı okundu. Aynı kontrol tekrar edildiğinde 0 yeni istekle iki kontrol noktası yeniden kullanıldı. Kesinti ve başarısız kaynak tekrarları sentetik verilerle doğrulandı. Kontrol noktası yalnız kaynak kimliği, durum, zaman ve sayıları tutar; yayın adresleri yazılmaz. Bu sonuç kanal/yeniden yayın yetkisi, canlı yayın, dil veya üretim kabulü değildir; 24–25 açık, Bölüm 2 ve saatlik otomasyon kapalı.

Madde 32–34, OWNER üretim önerisi ön kontrolü: PR açılmadan önce aynen mevcut Production Security Gate, tam ana dal commit’ine bağlı ayrı yerel kopyada çalışır. --check-only PR oluşturmadan sonucu verir. Güncel ana listenin yalıtılmış kopyasında sıra değişikliği geçti, onaysız tekil ad değişikliği reddedildi. Ana playlist, arşiv, güvenlik kodu ve workflow değişmedi; fiziksel üretim kabulü açık.

✅ 6. madde tamamlandı (CI → Production Security Gate → main merge → fiziksel yayın): #1048’in (0bec952) ve #1054’ün (8193277) tam PR başlarında iki zorunlu kontrol de başarılı. İki fiziksel işlemin önce/sonra SHA-256 makbuzları git içerikleriyle eşleşti; yabancı arşiv değişmedi. #1059 sonrası main (b841e73) üzerinden sunulan ana M3U8’in indirilen baytları, 18.519 kayıt ve 22 parçanın doğrulanmış bileşimiyle birebir aynı. SHA-256: 0bb95ac256c76d557fa8731546d7c69d5f7a923030996c2662524b2511fef475. Bu, İBO cihazı/içe aktarma veya canlı yayın kabulü değildir; 4, 5 ve 44–45 açık.

Tarihsel kabul ayrımı (6 Aralık 2026): ilk 34 kayıt kapalı görünür ama bu etiket güncel üretim kabulü değildir. Kimlikleri değiştirmeden idari kapsam (5–6), çevrimdışı kod (2/21/25/27), tarihsel kısmi, belirli geçmiş kontroller, kayda geçen Google Drive geri yüklemesi (13/14/24) ve iptal EPG (19) olarak ayrı gösterilir. Google Drive koşuları 43117212383 ve 43241168321, AWS S3 kanıtı değildir. Tarihsel 46 çözümsüz kimlik, 1.866 inceleme kaydı, 2.643 eski kapsam kaydı, 19 eksik URL kimliği ve 26 eşleşmemiş EXTINF ayrı kümelerdir; bunlar toplanmaz veya güncel kanal açığı sayılmaz. 63 madde, TR-37–58 ve 210’dan birleşen 60 madde üst üste binen defterlerdir. #905, gerçek S3 geri yüklemesi, güncel İBO cihazı ve 1000/2000 paket kabulü açık. Bu işlem mevcut 1./2. Bölüm durumlarını, EPG iptalini, logo arasını ve arşivi değiştirmez.

Madde 4 ve 25, keşif/toparlanma başlatma hatası: PYTHONPATH tanımlı değilken doğrudan çevrimdışı test, doğrudan kaynak kontrolü ve python -m ile kaynak kontrolü ModuleNotFoundError veriyordu. Script ve modül biçimlerinde aynı giriş noktaları düzeltildi ve ayrık ortamda regresyon eklendi. Türkiye metadata kataloğu standart modül çağrısıyla 184 kayıt okudu; gerçek yayın, yeniden yayın yetkisi ve canlı üretim kabulü yapılmadı. Ana playlist, güvenlik kuralı, workflow, otomasyon, logo ve Bölüm 2 değişmedi.

Madde 25: manuel metadata kontrol noktası artık ayrı, yapılandırmaya bağlı sağlam bir önceki çalışmayla karşılaştırılabilir. Yarıdan fazla kaynak kaybı başarı sayılmaz; sonraki çalıştırmada yalnız etkilenen veya başarısız kaynak yenilenir. Sağlam referans yazılmaz. 10→1→10 kayıp/toparlanma çevrimdışı doğrulandı. Türkiye (184) ve Azerbaycan (7) kataloglarının iki gerçek metadata okumasında büyük kayıp görülmedi. Yayın, dağıtım yetkisi, ana playlist, workflow, güvenlik kuralı, otomasyon, logo ve Bölüm 2 değişmedi; tam üretim kabulü açık.

Madde 41: İBO sayımı eski listenin SHA-256 sürümüyle ayrı, bugünkü dosya farkı ayrı gösterilir. Kaydedilen 16 cihaz kategorisi kendi eski dosyasıyla eşleşir; güncel dosyada yalnız iki kategori sayısı farklı: YEDEKLER 1.709→1.364, TÜRK ARŞİVİ 3→348. Bu farklar dosyadaki taşımanın sonucudur; güncel cihaz aktarımı, önbellek nedeni ve favori davranışı doğrulanmış değildir. Canlı test yapılmadı; üretim listesi, logo, arşiv, güvenlik kuralı ve 2. Bölüm değişmedi.

Madde 24–25: keşif raporu ve özel anlık görüntü için tek aday havuzu kullanılır. Aynı URL ve kimlikte kaynak kanıtları birleştirilir; farklı kanal adları, TVG kimliği veya program seçicileri çakıştığında ilk kaynak otomatik seçilmez, iddialar yalnız incelemede tutulur. Radyo olarak işaretli grup aday değildir. Türkiye/Azerbaycan kataloglarının 191 metadata kaydı güncel listeyle karşılaştırıldı; 16 yalnız metadata adayı, 0 yayın ve 0 ekleme. 122 çevrimdışı test geçti. Yayın yetkisi ve üretim kabulü açık; ana playlist, arşiv, logo ve Bölüm 2 değişmedi.

Madde 41: İBO için yalnız 1. Bölüm kategori sayımı doğrulama yolu (schema_version=2) eklendi. Kategori görünürlüğü, rapor kanıtı ve liste SHA-256’sı kontrol edilir; eksik veya eski sayım PASS olmaz. Bu akış EPG, favori etkileşimi, ses veya görüntü testi istemez ve üretim/cihaz aktarımını onaylamaz. Önceki oynatma kanıtı şeması ayrı korunur. 79 çevrimdışı test geçti. Gerçek güncel cihaz teyidi beklemede; ana playlist, workflow, güvenlik kuralı, otomasyon, logo ve 2. Bölüm değişmedi.

Tarihsel İBO 1.000 ve 2.000 paketleri: üretilen yerel paketin dosya özeti artık kaynak M3U revizyonuna da bağlı. --verify-output ve --manifest ile paket baytları, kayıt sırası ve kaynak SHA-256’sı yazma yapmadan tekrar kontrol edilir; aynı sayıda ama değişik sıralı paket veya değişmiş kaynak reddedilir. Paket biçiminin atacağı yayın seçici yönergeler sessizce silinmez. İki boyut sentetik verilerle test edildi; gerçek kanal paketi yayımlanmadı ve cihaz kabulü yapılmadı. Ana playlist, arşiv, logo ve Bölüm 2 değişmedi.

Madde 32–34, çevrimdışı OWNER düzenleme: yeni adres başka bir kayda aitse öneri dosyası oluşturulmaz. Farklı sorgu parametresi taşıyan alternatifler ve geçmişte mevcut ortak URL kayıtları korunur. Tekil adres düzenlemesi virgüllü kanal adını, VLC satırını ve satır sonlarını değiştirmez. Çevrimdışı testler geçti; gerçek kanal adresiyle işlem açılmadı. Ana playlist, arşiv, güvenlik kuralı, workflow, otomasyon, logo ve Bölüm 2 değişmedi; üretim kabulü açık.

Madde 24/26: ortak keşif havuzu açık M3U radyo, ses-only, şifreleme ve DRM alanlarını okur. Pozitif işaret varsa kayıt aday olmaz; başka kaynak aynı URL’deki işareti görmezden gelse de aday açılmaz. Oynatıcı yönergelerinde yalnız alan adı değerlendirilir, lisans değeri tutulmaz. 124 çevrimdışı test geçti. Türkiye/Azerbaycan kataloglarının 191 metadata kaydı okundu; bu iki örnekte açık işaret bulunmaması yayınların şifresiz olduğunu kanıtlamaz. Ana playlist, arşiv, logo, workflow, güvenlik kuralı, otomasyon ve Bölüm 2 değişmedi.

7, 9, 10, 14, 16–18 için salt okunur erişim kanıtı: yapılandırılmış 23 TR/AZ katalog kaynağından 21’inde M3U metadata ayrıştırıldı, Gist’te sabit tarife ait dosya 404 verdi ve bir liste 2 MB denetim sınırını aştı. GitHub/Gist/GitLab ve TRT/TRT Avaz HEAD erişimi 200; Codeberg 429 ve tekrar zorlanmadı. HEAD erişimi kaynak keşfi veya kanal/yayın yetkisi değildir. Ayrıntı: v2/reports/configured-tr-az-source-access-20261206.json. 19 ertelenmiş iş teknik olarak kapatılmadı. EPG, logo işi, otomasyon, yabancı arşiv, ana playlist ve 2. Bölüm yayını değişmedi.

OWNER görseli: TÜRK ARŞİVİ 345–348 sıralarındaki TR:YOL TV HD, TR: ATV HD, TR: CINE5 ve TR: TIVI6 HD kayıtları YEDEKLER’in sonuna aynı sırayla taşındı. Üstte kısmen görünen WWE SMACKDOWN ve YABAN TV taşınmadı. YEDEKLER 1.368, TÜRK ARŞİVİ 344; 18.519 toplam kayıt ve 22 parça. Yalnız kategori ve sayaç değişti; ad, adres, logo, yabancı arşiv ve diğer kayıtlar korundu. Yayın/şifreleme/cihaz testi yapılmadı.

Madde 8–9, kısmi kaynak kanıtı: TRT Haber, TRT Avaz, TRT Türk, Diyanet TV, A Haber, TGRT Haber, ATV ve SÖZCÜ TV’nin YouTube kanal bağlantısı kendi yayıncı sayfasında doğrulandı. Yalnız yayıncı HTML bağlantıları okundu; YouTube video sayfası, yayın, ses/görüntü veya yayın izni test edilmedi. Kanıt: v2/reports/official-youtube-publisher-links-20261206.json. 8 ve 9’un tamamı kapanmadı; ana playlist, logo, EPG, otomasyon ve Bölüm 2 değişmedi.

OWNER sıra düzeltmesi: önce hedef kaynak sitelerinin envanteri, sonra bağlantı ve entegrasyon testleri; kanal/yayın araması sistem kurulup doğrulanana kadar çalıştırılmaz. #1073 birleştirilmedi. Madde 7/12–14/16/18 için kısmi kurulum kanıtı: kanal içermeyen sabit örneklerle 11 platform uç noktası denetlendi, 10 beklenen yanıtı verdi; Statically 301 döndürdü, yönlendirme takip edilmedi. Rapor yalnız kaynak kurulum erişimidir: v2/reports/non-tv-provider-setup-20261206.json. Codeberg sürüm uç noktasının çalışması önceki 429 arama kısıtını kaldırmış sayılmaz. Ana playlist, EPG, logo, saatlik otomasyon ve Bölüm 2 değişmedi.

Kaynak envanteri (ilk adım): Mevcut plandaki 42 platform/yüzey ve yapılandırılmış 34 katalog tek envanterde ayrıldı. `python -m v2.source_platform_inventory` ağ kullanmadan mevcut entegrasyon dosyası, önceki nötr erişim sonucu ve eksik bağlantıyı ayrı gösterir. Kurulum örneğindeki 10 başarı ve bir yönlendirme, entegrasyon kabulü değildir. Önce bu envanterdeki eksik bağlantılar kurulur ve doğrulanır; kanal araması, oynatma ve ana playlist değişikliği yapılmadı.

Kaynak bağlantıları, ikinci adım: Envanterdeki dokuz yeni yüzey kanal içermeyen sabit örneklerle doğrulandı. Gitee ve Internet Archive metadata; GitLab Pages ve Cloudflare Pages nötr dağıtım; Pastebin API belgesi ve Rentry ana sayfası beklenen yanıtı verdi. Bitbucket örneği 404, Framagit sürüm uç noktası 401, Dpaste belgesi 403 verdi. Rapor: v2/reports/non-tv-provider-setup-expansion-20261206.json. Entegrasyon kabulü, kanal araması, oynatma ve ana playlist değişikliği yapılmadı.

Kaynak entegrasyonu: Gitee ve Internet Archive için sabit nötr örneklerle salt okunur kimlik bağdaştırıcıları eklendi. Gitee ilk bağlantı hatasından sonra açık depo kimliğini, Internet Archive koleksiyon kimliğini doğruladı. Yanlış kimlik, özel depo veya kısıtlı koleksiyon kabul edilmez. Arama bağdaştırıcılarının kabulü, kanal taraması ve oynatma yapılmadı; ana playlist değişmedi.

Pages kaynak adımı: GitHub Pages, GitLab Pages, Codeberg Pages ve Cloudflare Pages üzerinde dört sabit nötr dağıtım doğrulandı. Envanter gerçek dağıtım sonucunu genel ürün sayfasından ayrı gösterir. Kontrol alt bağlantıları, formu veya medya adreslerini açmaz. Arama kabulü yapılmadı; kanal araması kapalı, ana playlist değişmedi.

7 Aralık 2026 — Madde 30 çevrimdışı etiket kodu güncellendi. Güncel fiziksel yayın denetiminde `32baa83f` ana dosyasıyla ağdan indirilen dosyanın SHA-256'sı aynı. 18.515 kayıt ve 22 parça birebir. Eski cihaz sayımı bu sürüm için kabul kapsamı dışındadır. Detay ve Actions koşuları DEVAM_NOTU.md içinde.

## YouTube canlı yayın aktarıcısı

- [ ] Bölüm 2’de, aktarım yetkisi doğrulanmış YouTube canlı yayınları için İBO Player’a sabit HTTPS M3U/HLS adresi sunan bir aktarıcıyı değerlendir ve uygula. Docker veya Cloudflare Workers seçimini barındırma ve HLS gereksinimlerine göre yap. Süresi dolan yayın adreslerini yenileme, kesinti sonrası toparlanma ve gerçek İBO oynatma kabulünü doğrula. Çalışmaya Bölüm 1 kabulü ve Bölüm 2 için açık OWNER emrinden sonra başla.


## OWNER — 8 Aralık 2026 sistem öncelikli yeni çalışma sırası

2026-12-08 OWNER: önce sistem kurulumu; kanal taşıma, günlük YEDEKLER düzenleme, gerçek kanal araması ve medya testleri durur. Bölüm 2 ayrı açık emir olmadan başlamaz. EPG ve EPG amaçlı TVG-ID iptal. Mevcut playlist ve arşivler değişmez. 89 çalışma kalemi eski 72/60/63/34 numaralarının yerine yeni bir yürütme kırılımıdır, tarihsel kimlikler ve kanıtlar korunur; tamamlanan alt işler tekrarlanmaz. Kaynakların tam canlı kanal kabulü ikinci bölümde; kurulumda nötr kaynak bağlantısı, fixture ve offline test. Mevcut ortak URL'li kayıtlar silinmez; yeni keşifte normalize edilmiş aynı URL yasak. Farklı path/query korunur, fragment yok sayılır. Arşivlerin doğrulanmış tüm URL indeksleri olmadan ekleme yok. Yalnız yetkili açık Türk/Türkî/diaspora TV; radyo/yabancı/DRM yok. İki zorunlu kapı aynı head PASS olmadan merge yok. Yeni cron yok. #905 yalnız gerçek nihai kabul ile kapanır.

Açık işlerin güncel 89 kalemlik listesi: [OWNER_SYSTEM_FIRST_PLAN_20261208.md](OWNER_SYSTEM_FIRST_PLAN_20261208.md). Önce 1–62, sonra ayrı açık emirle 63–89. Bu yalnız plan kaydıdır; yeni teknik kabul veya kanal değişikliği değildir.

### 2026-12-08: Paket 1 çevrimdışı koruma, PR #1170

Ana playlist ve YEDEKLER, doğrulanmış silinen/bozuk arşiv ve DEDUP kayıtları, aday kuyruğu ve son ekleme için ortak URL karşılaştırması eklendi. Yol ve sorgu alanları korunur. Yabancı dil, radyo, DRM ve şifre durumu belirsiz kayıtlar son kabulden geçmez. Çevrimdışı regresyon: 421 test; 18.435 ana kayıt ve 22 parça değişmedi. Canlı keşif, otomasyon, yayınlama veya İBO kabulü çalıştırılmadı. Üretim arşiv girdilerinin bağlanması, eski giriş yollarının tam kapsamı ve yalnız eski ham hash olarak saklanan kayıtlar açık. Paket 1 kapatılmadı, Bölüm 2 kilitli.

#1170 ek çevrimdışı kabul: iki eski doğrudan liste yazma komutu kapatıldı. Yeni yayın önerisi iki şifreli arşivin doğrulaması başarısızsa PR açamaz. 425 test geçti; mevcut dedup-readonly-audit dosyaları çakışma raporu, üretim arşivi değildir. Gerçek arşiv kabulü açık.

#1170 Paket 1 ilerleme: dünya kaynağı tarayıcısında kapsam atlama kaldırıldı. Arşivler doğrulanmadan eski tarayıcı ağ kullanamaz. Şifre durumu doğrulanmayan akış ve eski kanıtsız kayıt kabul edilmez. Metadata önerisi artık listeye ekleme üretmez. İki arşiv için SHA-256 ve kimlik doğrulamalı çevrimdışı ön kontrol eklendi. 463 test; 18.435 ana kayıt ve 22 parça değişmedi. İki gerçek üretim arşivinin onaylanmış girdileri yok; çalışma planı 1–12 açık, canlı keşif ve merge yok.


### 8 Aralık 2026 — #1171 bağlantı ilerlemesi

Paket 1: #1170 main 93bcea26; Offline CI 48048617868 ve Production Security Gate 48048618033 PASS. OWNER, canlı şifreli kasa anahtar testini madde 48'e erteledi; gerçek arşiv indeksleri doğrulanmadan ekleme yasağı korunur. Paket 2: 13–27 kaynak kayıtları, seçili kataloglar için ortak motor bağlantısı ve kota/retired koruması eklendi. Sağlayıcıya özel arama API uygulamaları ve kabul kanıtı eksik; tam kapanış yapılmadı. Bölüm 2 kilitli, yayın ve otomasyon değişmedi.


### 8 Aralık 2026 — Paket 3 ortak motor altyapısı

28–37 için ortak yapılandırılmış katalog motoru, şifreli revizyon bağlı checkpoint, HTTP/DNS/timeout yönetimi, kaynak kaybında aday çıkışını durdurma, kalıcı ret defteri okuması ve OWNER onaylı yayın önerisi bağlantısı eklendi. Birim testleri eklendi; Actions sonucu bekleniyor. Tüm eski sağlayıcı yolları ve bağımsız dağıtım/yayıncı kanıtı kabulü henüz tamamlanmadı. 28–37 açık; canlı arama, fiziksel yayın, zamanlama ve Bölüm 2 kapalı.


### 8 Aralık 2026 — Paket 3 ve 4

#1172 main a1d8fac; Offline CI 48052857385 ve Production Security Gate 48052857327 PASS. Paket 3 bağımsız kaynak/yayıncı kabulü ve eski sağlayıcıların tam bağlantısı açık. Paket 4: OWNER yeni ad normalizasyonu, kategori kaldırma için kayıpsız gizleme yolu, normalize arşiv hash engeli, doğrulanmış logo hazırlığı ve güvenli sohbet komutu preflight bağlantısı eklendi. Gerçek üretim kabulü ve bütün logo kaynaklarının keşif entegrasyonu açık. Playlist ve otomasyon değişmedi, Bölüm 2 kapalı.

#1173: İlk head 4237087 iki zorunlu kapı PASS (48054510552, 48054510443). Türk/Türkî hedef kimliği, bağımsız yayıncı logo kanıtı, SHA-256 ve görüntü biçimi kontrolü ile yeni ad standardı için testler eklendi. OWNER komut grameri kapsam testi eklendi. Yeni head testleri ve canlı üretim kabulü açık; 28–45 tam kapanmadı.


### 8 Aralık 2026 — Paket 5 arşiv/İBO altyapısı

46–55: iki arşiv için SHA-256 ve kimlik doğrulamalı ayrı dosyaya restore, sürümlü S3 bağlantı sözleşmesi, eski hash mutabakatı, doğrulanmış alternatif favori kimliği planı ve 2500 kayıt paket desteği eklendi. Mevcut kasa restore ve #693 sayaç denetimi korunur. Canlı AWS/secret/cihaz kanıtı, tarihsel tam mutabakat ve üretim kabulü açık. Playlist ve otomasyon değişmedi.


### 8 Aralık 2026 — Paket 6 / 89 maddelik plan mutabakatı

#1170–#1174 MAIN birleşimleri ve PR üzerindeki iki PASS kayıtları state.json içinde ilişkilendirildi. 1–62 maddeler için kapsam kanıtı eklendi; eksik canlı kaynak, dağıtım, cihaz, dış restore ve eski yol entegrasyonu teknik tamamlanmış sayılmadı. 56–60 için ortak aday kapısı, izole şifreli recovery, ana playlist/22 parça ve tam head kontrolü eklendi. MAIN #1174 sonrası ayrı workflow sonucu bulunamadı; yeni PR kapıları ve merge sonrası kontrol açık. 63–89 kilitli, saatlik otomasyon kapalı.

#1175: Eski kısa FFmpeg çözümleyici artık uzak URL yerine güvenli sınırlı örnek ve pipe protokolü kullanır; DASH/XML manifestleri kapalı reddedilir. Ağ izolasyonu regresyon testi güncellendi. Canlı DASH kabulü ve tüm eski yolların bağımsız denetimi açık; 1–62 tamamlanmış ilan edilmedi.


### 8 Aralık 2026 — OWNER Paket 7 yetkisi

OWNER, 1. Bölümün idari kabulünü ve 63–69 kapsamında gerçek keşif iznini verdi. #1175 son head ccb6dba iki kapı PASS (48062031653, 48062031764), MAIN aa52dc20. Teknik açıklar silinmedi. İki üretim arşivi ve bağımsız kaynak/yayın kanıtı sağlanmadığından operasyonel keşif ve fiziksel yazma kapıları kapalı; 0 yeni kanal. Otomasyon kapalı, 70–89 kapsam dışı. DEVAM_NOTU.md tam içerik erişimi kısıtlı olduğundan mevcut dosya korunmuştur.

Paket 7: OWNER main-only workflow_dispatch, iki şifreli base64 arşiv ve bağımsız SHA-256 girdisi ile fail-closed doğrulama ve salt okunur keşif bağlantısı eklendi. Secrets değerleri ve GitHub Actions canlı kabulü doğrulanmadı. Fiziksel PR yayınlama kapısı ve orijinal logo/diaspora tam kabulü açık. Cron eklenmedi.

Paket 8: güvenli HLS/yerel FFmpeg üç tur, ASR/OCR/WebVTT gözlem bağlantısı, fps ölçümü, kanıtlı kalite planı ve TVG-ID önerisi ile relay yetki önkoşulu eklendi. DASH canlı decode, tüm üretim yolları, fiziksel promotion/arşiv/relay ve gerçek kabul açık. Paket 7 canlı kabulü tamamlanmadı; zamanlama kapalı.

Paket 9: #1178 iki kapı PASS ile MAIN 02a4a6231a3bc385a4d48a2344b9a86af5d1ee4f. İBO cihaz kanıtı doğrulama, saatlik hazırlık (cron kapalı), izole kesinti/restore ve #905 kanıt şablonu eklendi. Gerçek cihaz, harici restore ve 89 madde nihai kabulü açık. DEVAM_NOTU.md tam içerik erişimi kesildiğinden korunmuştur.

## 2026-12-08 — Package 6 PR #1192

Code integration and offline fixtures submitted; exact-head CI and individual technical evidence pending. No 1–62 completion assertion. Section 2 remains locked. DEVAM_NOTU.md is not rewritten from a truncated read.


## 2026-12-08 — Kurulum kod ve CI ayrımı (PR #1170–#1195)

- ✅ **40/62 Kod & CI Tamamlandı** — OWNER planındaki paket düzeyi kod/çevrimdışı CI muhasebesi.
- 🟡 **22/62 Canlı Ortam Kabulü Bekliyor** — 13–27, 46–49, 52–54.
- Doğrulanan paket PR'ları: #1170, #1171, #1172, #1173, #1174, #1192, #1194, #1195; #1195 main `4498b459ff5ac4a7555f3b5e63aa7123ed9a2194`, Offline CI 48162011795, Production Security Gate 48162011783 PASS.
- Bu sınıflandırma bağımsız madde bazlı teknik kapanış veya yalnızca canlı kabul kaldığının kanıtı değildir; mevcut teknik açık durumları korunur. Legacy statik CLI denetimi tüm çağrılabilir üretim yollarını kanıtlamaz. Bölüm 2, kanal araması, yayın taraması ve saatlik otomasyon kapalı; playlist değişmedi.

| Madde | Paket | Kod/CI sınıflandırması | Paket PR | Offline CI | Security Gate |
|---|---|---|---|---|---|
| 1 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 2 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 3 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 4 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 5 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 6 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 7 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 8 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 9 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 10 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 11 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 12 | 1 | ✅ Kod & CI Tamamlandı | #1170 | 48048617868 | 48048618033 |
| 13 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 14 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 15 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 16 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 17 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 18 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 19 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 20 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 21 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 22 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 23 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 24 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 25 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 26 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 27 | 2 | 🟡 Canlı Ortam Kabulü Bekliyor | #1171 | 48051044956 | 48051044915 |
| 28 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 29 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 30 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 31 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 32 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 33 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 34 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 35 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 36 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 37 | 3 | ✅ Kod & CI Tamamlandı | #1172 | 48052857385 | 48052857327 |
| 38 | 4 | ✅ Kod & CI Tamamlandı | #1173 | 48055844050 | 48055844047 |
| 39 | 4 | ✅ Kod & CI Tamamlandı | #1173 | 48055844050 | 48055844047 |
| 40 | 4 | ✅ Kod & CI Tamamlandı | #1173 | 48055844050 | 48055844047 |
| 41 | 4 | ✅ Kod & CI Tamamlandı | #1173 | 48055844050 | 48055844047 |
| 42 | 4 | ✅ Kod & CI Tamamlandı | #1173 | 48055844050 | 48055844047 |
| 43 | 4 | ✅ Kod & CI Tamamlandı | #1173 | 48055844050 | 48055844047 |
| 44 | 4 | ✅ Kod & CI Tamamlandı | #1173 | 48055844050 | 48055844047 |
| 45 | 4 | ✅ Kod & CI Tamamlandı | #1173 | 48055844050 | 48055844047 |
| 46 | 5 | 🟡 Canlı Ortam Kabulü Bekliyor | #1174 | 48056767699 | 48056767663 |
| 47 | 5 | 🟡 Canlı Ortam Kabulü Bekliyor | #1174 | 48056767699 | 48056767663 |
| 48 | 5 | 🟡 Canlı Ortam Kabulü Bekliyor | #1174 | 48056767699 | 48056767663 |
| 49 | 5 | 🟡 Canlı Ortam Kabulü Bekliyor | #1174 | 48056767699 | 48056767663 |
| 50 | 5 | ✅ Kod & CI Tamamlandı | #1174 | 48056767699 | 48056767663 |
| 51 | 5 | ✅ Kod & CI Tamamlandı | #1174 | 48056767699 | 48056767663 |
| 52 | 5 | 🟡 Canlı Ortam Kabulü Bekliyor | #1174 | 48056767699 | 48056767663 |
| 53 | 5 | 🟡 Canlı Ortam Kabulü Bekliyor | #1174 | 48056767699 | 48056767663 |
| 54 | 5 | 🟡 Canlı Ortam Kabulü Bekliyor | #1174 | 48056767699 | 48056767663 |
| 55 | 5 | ✅ Kod & CI Tamamlandı | #1174 | 48056767699 | 48056767663 |
| 56 | 6 | ✅ Kod & CI Tamamlandı | #1192 | 48153416756 | 48153416748 |
| 57 | 6 | ✅ Kod & CI Tamamlandı | #1192 | 48153416756 | 48153416748 |
| 58 | 6 | ✅ Kod & CI Tamamlandı | #1192 | 48153416756 | 48153416748 |
| 59 | 6 | ✅ Kod & CI Tamamlandı | #1192 | 48153416756 | 48153416748 |
| 60 | 6 | ✅ Kod & CI Tamamlandı | #1192 | 48153416756 | 48153416748 |
| 61 | 6 | ✅ Kod & CI Tamamlandı | #1192 | 48153416756 | 48153416748 |
| 62 | 6 | ✅ Kod & CI Tamamlandı | #1192 | 48153416756 | 48153416748 |


## OWNER — 89 madde + dört issue kanıt ayrımı (toplu kurulum)

Her madde için `kod_kaniti`, `test_kaniti`, `uretim_kaniti`, `kabul_kaniti` alanları state.json içindeki `owner_system_first_plan_20261208.items` ve `issue_evidence` altında tutulur. Boş değer bağımsız kanıtın bu kayıtta kurulmadığını belirtir; eski kanıtlar ve durumlar korunur. Paket CI geçmişi tekil teknik kabul değildir. #880, #693, #853, #905 aynı dört alanla izlenir. Kanal araması, yayın ve mevcut kanal testi, playlist/arşiv yazımı, saatlik otomasyon ve Bölüm 2 kapalı; EPG iptal. Yeni PR testleri doğrulanmadan PASS kaydedilmez.

| Madde | kod_kaniti | test_kaniti | uretim_kaniti | kabul_kaniti |
|---|---|---|---|---|
| 1 | state.json | state.json (kapsamlı değil) | — | — |
| 2 | state.json | state.json (kapsamlı değil) | — | — |
| 3 | state.json | state.json (kapsamlı değil) | — | — |
| 4 | state.json | state.json (kapsamlı değil) | — | — |
| 5 | state.json | state.json (kapsamlı değil) | — | — |
| 6 | state.json | state.json (kapsamlı değil) | — | — |
| 7 | state.json | state.json (kapsamlı değil) | — | — |
| 8 | state.json | state.json (kapsamlı değil) | — | — |
| 9 | state.json | state.json (kapsamlı değil) | — | — |
| 10 | state.json | state.json (kapsamlı değil) | — | — |
| 11 | state.json | state.json (kapsamlı değil) | — | — |
| 12 | state.json | state.json (kapsamlı değil) | — | — |
| 13 | state.json | state.json (kapsamlı değil) | — | — |
| 14 | state.json | state.json (kapsamlı değil) | — | — |
| 15 | state.json | state.json (kapsamlı değil) | — | — |
| 16 | state.json | state.json (kapsamlı değil) | — | — |
| 17 | state.json | state.json (kapsamlı değil) | — | — |
| 18 | state.json | state.json (kapsamlı değil) | — | — |
| 19 | state.json | state.json (kapsamlı değil) | — | — |
| 20 | state.json | state.json (kapsamlı değil) | — | — |
| 21 | state.json | state.json (kapsamlı değil) | — | — |
| 22 | state.json | state.json (kapsamlı değil) | — | — |
| 23 | state.json | state.json (kapsamlı değil) | — | — |
| 24 | state.json | state.json (kapsamlı değil) | — | — |
| 25 | state.json | state.json (kapsamlı değil) | — | — |
| 26 | state.json | state.json (kapsamlı değil) | — | — |
| 27 | state.json | state.json (kapsamlı değil) | — | — |
| 28 | state.json | state.json (kapsamlı değil) | — | — |
| 29 | state.json | state.json (kapsamlı değil) | — | — |
| 30 | state.json | state.json (kapsamlı değil) | — | — |
| 31 | state.json | state.json (kapsamlı değil) | — | — |
| 32 | state.json | state.json (kapsamlı değil) | — | — |
| 33 | state.json | state.json (kapsamlı değil) | — | — |
| 34 | state.json | state.json (kapsamlı değil) | — | — |
| 35 | state.json | state.json (kapsamlı değil) | — | — |
| 36 | state.json | state.json (kapsamlı değil) | — | — |
| 37 | state.json | state.json (kapsamlı değil) | — | — |
| 38 | state.json | state.json (kapsamlı değil) | — | — |
| 39 | state.json | state.json (kapsamlı değil) | — | — |
| 40 | state.json | state.json (kapsamlı değil) | — | — |
| 41 | state.json | state.json (kapsamlı değil) | — | — |
| 42 | state.json | state.json (kapsamlı değil) | — | — |
| 43 | state.json | state.json (kapsamlı değil) | — | — |
| 44 | state.json | state.json (kapsamlı değil) | — | — |
| 45 | state.json | state.json (kapsamlı değil) | — | — |
| 46 | state.json | state.json (kapsamlı değil) | — | — |
| 47 | state.json | state.json (kapsamlı değil) | — | — |
| 48 | state.json | state.json (kapsamlı değil) | — | — |
| 49 | state.json | state.json (kapsamlı değil) | — | — |
| 50 | state.json | state.json (kapsamlı değil) | — | — |
| 51 | state.json | state.json (kapsamlı değil) | — | — |
| 52 | state.json | state.json (kapsamlı değil) | — | — |
| 53 | state.json | state.json (kapsamlı değil) | — | — |
| 54 | state.json | state.json (kapsamlı değil) | — | — |
| 55 | state.json | state.json (kapsamlı değil) | — | — |
| 56 | state.json | state.json (kapsamlı değil) | — | — |
| 57 | state.json | state.json (kapsamlı değil) | — | — |
| 58 | state.json | state.json (kapsamlı değil) | — | — |
| 59 | state.json | state.json (kapsamlı değil) | — | — |
| 60 | state.json | state.json (kapsamlı değil) | — | — |
| 61 | state.json | state.json (kapsamlı değil) | — | — |
| 62 | state.json | state.json (kapsamlı değil) | — | — |
| 63 | state.json | — | — | — |
| 64 | state.json | — | — | — |
| 65 | state.json | — | — | — |
| 66 | state.json | — | — | — |
| 67 | state.json | — | — | — |
| 68 | state.json | — | — | — |
| 69 | state.json | — | — | — |
| 70 | state.json | — | — | — |
| 71 | state.json | — | — | — |
| 72 | state.json | — | — | — |
| 73 | state.json | — | — | — |
| 74 | state.json | — | — | — |
| 75 | state.json | — | — | — |
| 76 | state.json | — | — | — |
| 77 | state.json | — | — | — |
| 78 | state.json | — | — | — |
| 79 | state.json | — | — | — |
| 80 | state.json | — | — | — |
| 81 | state.json | — | — | — |
| 82 | state.json | — | — | — |
| 83 | state.json | — | — | — |
| 84 | state.json | — | — | — |
| 85 | state.json | — | — | — |
| 86 | state.json | — | — | — |
| 87 | state.json | — | — | — |
| 88 | state.json | — | — | — |
| 89 | state.json | — | — | — |
| #880 | — | state.json (kapsamlı değil) | — | — |
| #693 | state.json | — | — | — |
| #853 | — | — | — | — |
| #905 | state.json | — | — | — |


## OWNER — Paket 4–6 toplu çevrimdışı devam

Mevcut kod korunarak geçersiz adın logo isteğinden önce reddi, sıra/aralık sınırı, karar JSON tekrar anahtarı reddi, 75 sentetik favori grubunun deterministik kimlik planı, DASH pipe-only regresyonu, bozuk rollback makbuzu ve sınırlı playlist/makbuz okuması eklendi. Kanıt referansları state.json içinde ilgili maddelerin dört alanına ayrıldı; yeni CI sonucu henüz doğrulanmadı. 75 gerçek üretim grubu incelenmiş sayılmaz. #853 fiziksel işlem, gerçek S3/kasa/cihaz kanıtı ve diğer eksikler kapatılmadı. Kanal araması, yayın ve kanal testi, playlist/arşiv yazımı, saatlik otomasyon ve Bölüm 2 kapalı; EPG iptal.


## 2026-12-09 — V2 çevrimdışı kurulum paketi

- 18.435 kayıt/22 parça mevcut manifest dayanağı; 61 TVG-ID çakışma grubu hedefi gerçek CI okumasıyla ayrı doğrulanır. Alternatif kimlikler yalnız öneridir, fiziksel değişiklik yok.
- 1000/2000/2500 sentetik paket birebir doğrulama ve bozuk çıktı reddi; gerçek İBO cihaz kabulü açık.
- 13–27 kaynak kayıtlarının onaysız origin reddi ağsız test edilir; canlı API erişimi/kapsam kabulü değildir.
- 46/47/51 iki dolu sentetik şifreli arşivin izole birebir geri yükleme testi; gerçek B64 ve dış ortam kabulü ayrı, S3 askıda.
- #1216–#1220 doğrulanmış head/merge ve iki PASS koşu kimliği state.json içinde. Yeni testler henüz doğrulanmadı; eski kanıtlar korunur. Madde 55 kapsam dışı.
- Kanal araması, yayın ve mevcut kanal testi, saatlik otomasyon kapalı; playlist ve arşiv değişmez; EPG iptal.


## V2 final kod kanıtı — 2026-12-09

#1221 MAIN `7dfd7cc9b8e9f94cbc41c88d13f1a087495bc091`; Offline CI 48211271265 ve Security Gate 48211271299 PASS. Yeni kesin regresyon 18.435 kayıt, 22 parça, 61 çapraz kategori TVG-ID grubu, her oluşumun hash/sıra eşleşmesi ve benzersiz öneri ID doğrulamasını zorunlu kılar. 13–27 için sabit isim envanteri ve her kayıtlı adaptörün fixture, origin, kilit, timeout ve rate-limit sözleşmeleri test edilir. Yeni CI henüz PASS değil; gerçek cihaz, yayıncı kimliği ve canlı API kabulü ayrı. Eski sistem kapsam dışı, EPG iptal, playlist/arşiv ve otomasyon değişmez.


**#1222 CI düzeltmesi:** 48212102258 koşusunda gerçek V2 playlist planı 61 değil 135 çapraz kategori TVG-ID grubu buldu. 61 önceki beklentiydi; yeni kesin test 135 grubun bağımsız kapsam, sıra, hash ve benzersiz öneri ID doğrulamasını zorunlu tutar. Yeni head CI sonucu bekleniyor. Playlist/arşiv değişmedi.


## 2026-12-09 — V2 ortak filtre ve kaynak motoru entegrasyonu

#1222 MAIN `0f398990e12e2debd3d6138a29f6dd3e3393a71c`, iki PASS koşusu 48212361806 / 48212362063. 1–36, 56, 58 için sabit origin kayıtlarının tamamı ortak katalog havuzu fixture testine bağlandı; metadata yolları OWNER kilidinden geçer, yapılandırılmamış/retired kaynaklar açıkça ayrılır, şifreli karar defteri tekrar anahtarı reddedilir. İzole yayın önerisi ortak filtreleri ve yanlış head güvenlik kapısının merge reddini test eder. Yeni CI bekleniyor. Canlı API/secret/izin ve gerçek arşiv kabulü ayrı; bütün eski çağrılabilir yolların kapsandığı iddia edilmez. 37/49/55/63–89 ve canlı çalıştırma kapalı, playlist/arşiv değişmez.


## 2026-12-09 — V2 son çevrimdışı entegrasyon paketi

#1223 MAIN `1ed10cb33e1fbf01469b0fd5a812e1f5f6f6f5ba`; Offline CI 48213502649 ve Security Gate 48213502619 PASS. MPTS ayrı program ekleme önerisi, iki arşiv ve YEDEKLER koruması, ayrı altyazı sınıflandırıcı bağlantısı ve normalleştirilmiş farklı URL grup sayısı eklendi. Yeni fixture testleri CI bekliyor. Gerçek anahtar, cihaz, yayıncı kanıtı, üretim gate bağlantısı ve bağımsız sınıflandırıcı dağıtımı ayrı; bütün maddelerin teknik kabulü iddia edilmez. 37/49/55/63–89 kilitli/askıda/kapsam dışı; playlist ve arşiv değişmez.


## 2026-12-09 — Final V2 guard reconciliation

#1223 and #1224 merged with both exact-head checks PASS (48213502649/48213502619 and 48263280198/48263280220). 62 items reconciled: 55 excluded; 37/49 suspended; 59 active. External/independent evidence categories in state.json: 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29, 30, 38, 44, 46, 47, 48, 50, 51, 52, 53, 54. Independent code/evidence review: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 28, 31, 32, 33, 34, 35, 36, 39, 40, 41, 42, 43, 45, 56, 57, 58, 59, 60, 61, 62. 0/59 canonical technical acceptance statuses completed, not an implementation progress metric. New OWNER program admission preflight validates mandatory exclusion and reconstructed parts; materialization stays blocked pending independent production authorization. Pinned local fastText classifier connected to media review, actual model/runtime provisioning separate. New CI pending. No live execution, playlist/archive change or scheduler activation.


## 2026-12-09 — OWNER final görev ve filtre mutabakatı

Madde 37: **İPTAL (yapılmayacak)**. Saatlik tarama kurulum/kabul hedefi değildir; zamanlama kapalı. Madde 49 askıda, 55 kapsam dışı. Güncel görev kaynağı `v2/tasks/state.json`; bulunmayan kök `state.json` güncel bağımlılık değildir.

Madde 61–62: #1225 head `743527766f1c33b49e931c100c633ca90c617d5a`, PASS 48264710843 / 48264710763, main `2c81de9edd855c364d908756e44139f99cf2bb89`; #1226 head `0c32fbf7defaf883ca96ed9944f15774dcf82a49`, PASS 48265884756 / 48265884762, main `4358a3bce92a9ffbd0d80935ac62c6084f36a498`, main PASS 48266594387 / 48266594496. Gerçek fastText model CI kurulumu PASS. Yeni toplu çevrimdışı regresyon bilinen üretim girişleri ve ortak filtre sözleşmelerini kapsar; yeni CI bekleniyor, tüm olası Python çağrı yolları kanıtlanmış sayılmaz. DEVAM_NOTU.md tam ve doğrulanabilir içerik alınamadığı için korunur. Madde bazında teknik ve dış ortam kabulü açık. MPTS kilitleri, playlist, arşivler ve canlı işlem engelleri değişmez.


## 2026-12-09 — Bağımsız çevrimdışı kabul paketi

Maddeler 1–12, 28, 31–36 (19 madde): `v2/test_independent_setup_acceptance.py`, test commit `dc8f41a0c8bfa5399295703e0fa67830e7580719`; CI sonucu bekleniyor. Sentetik ana liste ve YEDEKLER, iki doğrulanmış şifreli test arşivi, URL eşdeğerliği, yabancı/radyo/DRM retleri, farklı yayın URL'leri, ortak aday havuzu, eksik girdilerde ağ öncesi ret, hata sınıfları, retry/resume, kaynak kaybı ve kalıcı karar defteri test edilir. Bilinen giriş yolları önceki regresyonla korunur; bütün çağrılabilir yolların kesin kapsandığı veya gerçek üretim kabulü iddia edilmez. 37 iptal; canlı işlemler, playlist, arşivler ve MPTS kilitleri değişmez. DEVAM_NOTU.md eksik içerik erişimi nedeniyle korunur.


## 2026-12-09 — Son bağımsız çevrimdışı kabul paketi

#1228 head `08f7187a6853e170369d178f105ebf223ba4fcad`: Offline CI 48270713550 ve Security Gate 48270712529 PASS; MAIN `74dc6c896e0158479abd1232f5d45bd9d4c8c644`. Maddeler 1–12, 28, 31–36 için sınırlı çevrimdışı test kanıtı doğrulandı (19 madde). 39–43, 45, 56–62 için `v2/test_final_independent_acceptance.py` eklendi (13 madde); yeni CI bekleniyor. Toplam 32 maddeye ait test referansları state.json içinde kayıtlıdır; kapsamlı bağımsız teknik kabul, tüm çağrı yolları ve gerçek üretim kabulü iddia edilmez. DEVAM_NOTU.md tam içerik erişimi doğrulanamadığından korunur. 37 iptal, MPTS kilitleri, playlist/arşivler ve canlı işlem engelleri değişmez.


## 2026-12-09 — OWNER sistem kurulumu / doğrulanmış kanıt mutabakatı

#1229 head `397c544fe0ce142365506123b2ecdb55aea2acee`, Offline CI 48273970345, Security Gate 48273970906 PASS; main `2034ad3f568427eca694f3de33d15ce69c6d212d`. 39–43, 45, 56–62 için sınırlı çevrimdışı test referansları doğrulandı. #1228 ile birlikte 32 madde test referansına sahip; hiçbir maddeye yeni üretim kabulü verilmedi. #1232 sonrası main `eb9f18f7e278ae13829f21ae2a41b9c429492a83`: Offline CI 48299287264, Security Gate 48299287976, parts build 48299287236 PASS. Gerçek yayın denetimi ve kanal onarımı OWNER tarafından ertelendi. Yeni kanal araması, yayın/kanal testi, saatlik otomasyon ve Bölüm 2 kapalı; MPTS kilitleri, playlist ve arşivler değişmez. DEVAM_NOTU.md önceki blob `9d87650c787666dab2606711fbee8c015fbebea4` içeriği birebir SHA doğrulandı ve ekleme ile korundu; dosyadaki tarihsel truncation uyarısı daha önce kaybolmuş olabilecek geçmişin kurtarıldığı anlamına gelmez. Madde 37 iptal, 49 askıda, 55 kapsam dışı. Madde 62 tam kabulü ve diğer bağımsız/üretim kanıtları açık.


## 2026-12-09 — Sistem kurulum güvenlik ve entegrasyon paketi

#1234 main `c6490e2b67ec8f5f3835e42542773c2997576b0b`, Offline CI 48315559817 ve Production Security Gate 48315559650 PASS. Yeni paket: ortak motor checkpoint ve karar dosyası güvenliği, komut metnine bağlı OWNER onayı, kategori arşivinde mükerrer JSON anahtarı reddi, 37/49/55 kapsam ayrımı. Yeni testler CI bekliyor; bağımsız teknik ve üretim kabulü iddia edilmez. 32 teknik referans ve 27 dış ortam kabulü açık. Kanal araması, yayın denetimi, onarım, saatlik otomasyon ve Bölüm 2 kapalı; playlist, arşivler ve MPTS kilitleri değişmez.


## 2026-12-09 — V2 repo içi teknik kapanış kanıtı

Main `54cb6dc62ce43bf72d6753426f072803ac758df7`: Offline CI 48318234805 PASS (ana regresyon 310/310), Production Security Gate 48318234916 PASS. 32 teknik madde için repo içi çevrimdışı test referansı doğrulandı: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 28, 31, 32, 33, 34, 35, 36, 39, 40, 41, 42, 43, 45, 56, 57, 58, 59, 60, 61, 62. Madde 12: kayıtlı üretim çağrı yollarının statik sıralama ve ortak filtre sözleşmesi testi eklendi; yeni CI bekleniyor, dinamik/arbitrary çağrı grafiği için mutlak kanıt değildir. Madde 36: üretim yayın yetkisi OWNER kararıyla kapalı. Madde 62: üç deftere aynı kanıt işlendi; yeni PR CI ve bağımsız tam kabul bekleniyor. Bu kayıt üretim kabulü veya 32 maddenin eksiksiz bağımsız kabulü değildir. 27 dış ortam kabulü açık; 37 iptal, 49 askıda, 55 kapsam dışı. Kanal araması, yayın denetimi, onarım, saatlik otomasyon ve Bölüm 2 kapalı; playlist, arşivler ve MPTS kilitleri değişmedi.


## 2026-12-09 — V2 nihai kabul mutabakatı (salt okunur)

Main `55cff2c731cca300f6bc2c5f9d6c1689b15ef108`: Offline CI 48324274397 ve Production Security Gate 48324274604 PASS; ana regresyon 310/310. 32 teknik maddenin çevrimdışı kanıtları doğrulandı; tüm dinamik yolların kesin kabulü iddia edilmez. Madde 12 kayıtlı çağrı yolları statik testleri PASS; madde 36 OWNER üretim kilidi kapalı; madde 62 bu üç defterde mutabakat, yeni PR CI bekliyor.

Gerçek kanonik dosya kontrolü: 18.435 kayıt, 22 parça birebir yeniden birleştirme; SHA-256 d306fec4e7d9ea2740f61390c49ab7e62b4ce0501208981f7943de1f100346f4. 135 kategoriler arası TVG-ID grubu: 61 farklı yayın adresi, 74 aynı yayın adresi; öneriler uygulanmadı. 1000/2000/2500 paket testleri sentetik veriyle PASS, gerçek cihaz kabulü değildir.

Madde 50: 27 Kasım karar hafızası kayıt dizini ve GitHub artifact 15228706985 metadata digest eşleşti; run 46060758978 import ve bağımsız restore işleri PASS, 28.844 satır tarihsel kayıt. Güncel ledger içerik/decryption ve üretim bağlantısı doğrulanmadı. Madde 46–48,51: gerçek B64/SHA-256 ve bağımsız arşiv restore kanıtı erişilebilir değil; sentetik testler PASS, açık kalır. OWNER GitHub izin seviyesi admin doğrulandı; secret isimlerinin workflow referansları mevcut, gerçek secret listesi API bağlantısınca erişilemedi. Setup22 workflow S3 erişimi de içerdiğinden çalıştırılmadı. Madde 52–54: Canlı Cihaz Gözlemi Bekliyor; dosya/kimlik planı ve sentetik paket kanıtı ayrı kaydedildi. Madde 13–27,29,30,38,44: dış ortam kabulü bekliyor, kanal araması veya gerçek işlem başlatılmadı. 37 iptal, 49 AWS S3 askıda, 55 kapsam dışı.

Kanal araması, yayın denetimi, onarım, saatlik otomasyon ve Bölüm 2 kapalı. Playlist, arşivler, MPTS kilitleri ve kod/testler değişmedi. Kesin teknik/üretim kabulü açık kalan kanıtlar nedeniyle verilmedi.


## 2026-12-09 — Bağımsız şifreli yedek salt okunur kanıtı

Madde 50: GitHub artifact 15228706985 ve Google Drive bağımsız kopyası (1xxfBUHPIj-kjRIX-ruMv1vDFvTvgvEp1) yeniden alındı; 22.035.701 bayt birebir eşleşti; ZIP CRC PASS; ZIP SHA-256 ef54521aa1d55079eef9111c521a846113cf9d346ef461448b6defbdd41b8031. Üç şifreli üye gerçek baytlarından hesaplanan SHA-256 değerleri receipt.json ile eşleşti: before.enc 7327c323864bbb991428bea609f3bf439968637a2d30a6215df50f2d242ecd32; ibo-scan-progress.enc 984e01ffe5f6689f9fa81bb4e814f93d55e53defff5512e312ea1c55a1e94dde; fresh-observations.zip.enc 9a96fd001327b6f21fd6db3e66647a6fe70f3348a1bc665fe0037770b152cd38. Tarihsel bağımsız restore job 140714284970 logu 28.844/28.844, replay_insertions=0 ve aynı hashleri doğruluyor. Güncel common-decisions.enc şifre çözümü ve üretim bağlantısı doğrulanmadı.

Madde 51 için sınırlı tarihsel kanıt: Google Drive Stage4 arşivi (1BBzSDVaET3SXC005HzlUHcBwGg8fm03Q) 7.832.688 bayt, SHA-256 29f5498c3173b39afe5c4bee824e4423cc8229961fb5f7cbf26e402d449f4241, 7.819 şifreli JSONL kayıt ve 7.819 benzersiz nonce. Tarihsel bağımsız restore run 43241168321/job 131291179781 PASS, aynı SHA ve 7.819 restore, 4.955 geçmiş kayıt. Bu Stage4 dosyası DELETED_BROKEN_ARCHIVE, DEDUP_ARCHIVE veya AUTHORIZED_TURKISH_VAULT yerine geçmez. Madde 46–48,50,51 açık: gerçek güncel B64 ve anahtarlar erişilebilir değil; yeni şifre çözümü/restore yapılmadı. 52–54 cihaz gözlemi bekliyor; diğer dış ortam ve teknik kabul eksikleri değişmedi. AWS S3 askıda; hiçbir kaynak arşiv, playlist, MPTS kilidi veya kod değişmedi; kanal araması, yayın denetimi, onarım ve otomasyon başlatılmadı.


## 2026-12-09 — OWNER Paket 1–3 mutabakatı

Paket 1 PR #1239: Offline CI 48335174482 ve Production Security Gate 48335174409 PASS; merge 1c8e5ef9342ccc8dfd35a32a4c6ebeec8e62d8e8. Metadata çelişkileri, radyo/DRM etiketleri, belirsiz program seçicileri ve MPTS bağımsız kanıt ayrımı düzeltildi. #1231 kapatıldı; başlangıç sorunu #1232 ile giderilmişti. Paket 2 PR #1240: Offline CI 48336317216 ve Production Security Gate 48336317287 PASS; merge 0bab6a26194355b98701e6d28cd5acfa066b2695. Gitee sorgu kapsamı, tekrar eden YouTube sayfa belirteçleri, geçici DNS hataları, checkpoint ve baseline doğrulaması düzeltildi. Paket 3: logo boyut sınırı ve piksel decode, recovery yazmadan önce şifreli roundtrip, playlist/parts üst dizin symlink kontrolü ve çevrimdışı regresyon testleri. Bu değişiklikler nihai teknik/harici kabul değildir; Paket 3 CI henüz doğrulanmadı. Madde 36 üretim yetkisi verilmedi. 46–48,50,51 gerçek güncel restore, 52–54 cihaz ve harici kabul açık kalır. 37 iptal, 49 askıda, 55 kapsam dışı, 63–89 kilitli. Kanal araması, yayın denetimi, onarım/taşıma, saatlik otomasyon ve S3 kapalı. Playlist, arşiv içeriği ve MPTS üretim kilitleri değişmedi.


## 2026-12-09 — OWNER: Saatlik otomasyon kaldırıldı

Madde 37 kalıcı olarak iptal; saatlik otomasyon planlama yardımcı fonksiyonu kaldırıldı. Zamanlanmış GitHub workflow tetikleyicilerinin geri gelmesini önleyen çevrimdışı regresyon eklendi. scheduler_enabled=false güvenlik kilidi ve geçmiş kayıtlar korunur; manuel checkpoint/kurtarma altyapısı silinmez. Kanal araması, yayın denetimi, onarım, üretim yetkisi ve ikinci aşama kapalı. Playlist, arşiv, MPTS ve S3 değişmedi. PR CI bekliyor.


## 2026-12-09 — OWNER: Bağımsız mevcut Türk TV onarım yetkisi

existing_turkish_repair_enabled=true yalnızca mevcut, kesin kayıt SHA ve playlist SHA ile bağlı, bağımsız doğrulanmış TR menşeli açık TV için video/ses/ad/logo onarım niyetini salt okunur hazırlamaya izin verir. repair_publication_enabled=false; canlı yürütücü, yayın taraması, URL değiştirme, yeni kanal ekleme, yabancı kategori müdahalesi, MPTS veya ortak URL işlemi yetkilendirilmedi. Her istek ayrı OWNER bağlamı, doğrulanmış kimlik ve iki şifreli dışlama arşivi ile kilitli envanter gerektirir. Kanal keşfi, taşıma, ikinci aşama, Madde 36 ve saatlik otomasyon kapalı; playlist ve arşivler değişmedi. CI bekliyor.


## 2026-12-09 — Sistem kurulum mutabakatı (PR #1251–1254)

#1251–1254 MAIN'e birleşti; her birinin aynı-head Offline CI ve Production Security Gate sonuçları PASS. Kaynak setup sözleşmeleri, ortak motor checkpoint/transport ve OWNER seçim doğrulaması geliştirildi; bu kanıtlar tekil maddelerin nihai kabulü değildir. 46–48,50,51 gerçek şifreli V2 arşiv/karar girdileri; 52–54 gerçek İBO cihaz gözlemleri bekliyor. 49 askıda, 55 kapsam dışı, 37 iptal, 63–89 kilitli. 56–62 için recovery ve exact-head kanıt doğrulama iyileştirmesi önerildi; yeni PR CI ve bağımsız madde kabulü bekliyor. Madde 36 üretim yetkisi kapalı. Kanal keşfi, yayın denetimi ve playlist/arşiv yazma yapılmadı; MPTS kilitleri değişmedi. Üç defterdeki bu kayıt nihai kapanış iddiası değildir.


## 2026-12-09 — 1–62 madde kabul mutabakatı (MAIN #1255)

Repo kayıtlarına dayalı madde bazlı inceleme; nihai teknik kabul iddiası yok. #1255 aynı-head Offline CI 48422625032 ve Production Security Gate 48422625060 PASS; merge 1ca7835868b7866ea988c44fef919063b113aa8f. Yeni PR API girdileri, bağımsız arşiv symlink/hash ve İBO gözlem girdileri için güvenlik düzeltmeleri ve ağsız regresyon içerir; CI bekliyor. Üretim yetkisi verilmedi. Kanal keşfi, yayın testi, playlist/arşiv yazma yok; MPTS kilitleri ve 63–89 korunur.

| Madde | Sınıf | Açık kabul |
|---|---|---|
| 1 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 2 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 3 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 4 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 5 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 6 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 7 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 8 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 9 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 10 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 11 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 12 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 13 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 14 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 15 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 16 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 17 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 18 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 19 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 20 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 21 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 22 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 23 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 24 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 25 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 26 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 27 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 28 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 29 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 30 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 31 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 32 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 33 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 34 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 35 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 36 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 37 | İptal | OWNER kapsam kararı |
| 38 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 39 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 40 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 41 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 42 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 43 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 44 | Dış Ortam / Canlı Cihaz Bekliyor | Reviewed source, publisher, OWNER or API evidence as applicable |
| 45 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 46 | Dış Ortam / Canlı Cihaz Bekliyor | Authenticated real V2 archive / decision inputs |
| 47 | Dış Ortam / Canlı Cihaz Bekliyor | Authenticated real V2 archive / decision inputs |
| 48 | Dış Ortam / Canlı Cihaz Bekliyor | Authenticated real V2 archive / decision inputs |
| 49 | Askıda | OWNER kapsam kararı |
| 50 | Dış Ortam / Canlı Cihaz Bekliyor | Authenticated real V2 archive / decision inputs |
| 51 | Dış Ortam / Canlı Cihaz Bekliyor | Authenticated real V2 archive / decision inputs |
| 52 | Dış Ortam / Canlı Cihaz Bekliyor | IBO device observations and imported revision |
| 53 | Dış Ortam / Canlı Cihaz Bekliyor | IBO device observations and imported revision |
| 54 | Dış Ortam / Canlı Cihaz Bekliyor | IBO device observations and imported revision |
| 55 | Kapsam dışı | OWNER kapsam kararı |
| 56 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 57 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 58 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 59 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 60 | Repo içi teknik kabul bekliyor | Independent per-item code and acceptance review; do not assume live-only |
| 61 | Repo içi teknik kabul bekliyor | Independent file readback and item acceptance; prior exact-head and main CI verified |
| 62 | Repo içi teknik kabul bekliyor | Three-ledger reconciliation incomplete until all original text is available; independent per-item technical acceptance remains open |


## 2026-12-09 — 32 madde tekil çevrimdışı kanıt eşleştirmesi

MAIN 5aec124cf5b6d97411f9701e83bf5cd514dbbde8; PR #1256 head bce3c4199651ab2b61d6fb41db4aa0b75a8848c1: Offline CI 48425723919 ve Production Security Gate 48425723860 PASS. Aşağıdaki test isimleri CI logunda başarılı görüldü. Merge commit için ayrı workflow sonucu bulunmadı. Kapsam sınırlı çevrimdışı kanıttır; nihai teknik kabul veya üretim yetkisi verilmez. 27 dış kabul ve 3 pasif madde değişmedi.

| Madde | Kod | PASS testleri | Sınır |
|---|---|---|---|
| 1 | shared_url_identity.normalized_url | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 2 | discover.candidate_pool | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 3 | package6_setup_security.guarded_inventory_candidates | test_package3_common_engine.test_backup_binding_and_exclusion | Bounded offline fixture; no production acceptance |
| 4 | package3_common_engine.run_catalogues | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 5 | package3_common_engine.run_catalogues | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 6 | discover.candidate_pool | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 7 | shared_url_identity.normalized_url | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 8 | discover.candidate_pool | test_independent_setup_acceptance.test_conflicting_and_ambiguous_metadata_never_enters_ordinary_pool | All engines not exhaustively exercised |
| 9 | owner_metadata_filter.excluded_metadata | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 10 | package6_setup_security.guarded_candidates | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 11 | owner_metadata_filter.target_channel | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Full target-country/diaspora matrix not established by cited fixture |
| 12 | package3_common_engine.run_catalogues | test_independent_setup_acceptance.test_missing_or_corrupt_inputs_before_adapter | All entrypoints not exhaustively proven |
| 28 | package3_common_engine.run_configured | test_package3_common_engine.test_all_fixed_catalogue_adapters_share_filtered_pool | Fixed catalogue routes only |
| 31 | package3_common_engine.failure | test_independent_setup_acceptance.test_error_classes_and_source_loss | Bounded offline fixture; no production acceptance |
| 32 | package3_common_engine.run_catalogues | test_independent_setup_acceptance.test_error_classes_and_source_loss | Bounded offline fixture; no production acceptance |
| 33 | package3_common_engine.run_catalogues | test_independent_setup_acceptance.test_retry_resume_and_decision_persistence | Bounded offline fixture; no production acceptance |
| 34 | package3_common_engine.production_snapshot | test_package3_common_engine.test_production_entrypoint_stops_on_hold_before_inputs | Hold tested; full snapshot execution not established |
| 35 | package3_common_engine.load_decisions | test_independent_setup_acceptance.test_retry_resume_and_decision_persistence | Bounded offline fixture; no production acceptance |
| 36 | package3_common_engine.prepare_owner_publication | test_block3_publish_transaction.test_isolated_publication_filters_and_exact_gate | Fixture publication only; production hold retained |
| 39 | block2_owner_integration.parse_command | test_owner_physical_pr.test_verified_url_edit_cannot_reuse_another_record_address; test_package_a_transaction.test_owner_metadata_add_category_and_restore; test_package_a_transaction.test_owner_range_reorder_and_removal | Bounded offline fixture; no production acceptance |
| 40 | block2_owner_integration.parse_command | test_package_a_transaction.test_owner_metadata_add_category_and_restore; test_package_a_transaction.test_explicit_turkish_category_order | Bounded offline fixture; no production acceptance |
| 41 | block2_category_archive.transform | test_final_independent_acceptance.test_category_roundtrip_and_unrelated_mutation_rejection | Bounded offline fixture; no production acceptance |
| 42 | block2_owner_integration.bind_exact_selectors | test_final_independent_acceptance.test_owner_revision_range_and_confirmation; test_final_independent_acceptance.test_strict_owner_text_and_delete_selection | Bounded offline fixture; no production acceptance |
| 43 | package4_owner_metadata.prepare_bound_chat_command | test_final_independent_acceptance.test_owner_revision_range_and_confirmation; test_owner_physical_pr.test_check_only_and_rejected_preflight_never_write_to_github | Mock confirmation and preflight; actual chat execution not proven |
| 45 | package4_owner_metadata.clean_new_name | test_final_independent_acceptance.test_name_normalization | Bounded offline fixture; no production acceptance |
| 56 | package6_setup_security.guarded_inventory_candidates | test_independent_setup_acceptance.test_pool_and_last_mile_exclusion_matrix | Bounded offline fixture; no production acceptance |
| 57 | safe_dash_review.decode_track | test_final_independent_acceptance.test_network_isolation_and_decoder_boundary; test_package6_setup_security.test_unreviewed_dash_stops_before_read | Bounded decoder and selected route tests, not exhaustive network isolation |
| 58 | package6_setup_security.guarded_candidates | test_package6_setup_security.test_candidate_archive_and_duplicate_guard; test_block3_publish_transaction.test_missing_archive_stops_before_proposal_or_connector | Bounded offline fixture; no production acceptance |
| 59 | package6_setup_security.recover_to_isolated_file | test_final_independent_acceptance.test_recovery_integrity_and_exact_head_gate | Bounded offline fixture; no production acceptance |
| 60 | package6_setup_security.playlist_integrity | test_final_independent_acceptance.test_readonly_playlist_and_task_scope | Bounded offline fixture; no production acceptance |
| 61 | package6_setup_security.exact_head_checks | test_final_independent_acceptance.test_recovery_integrity_and_exact_head_gate; test_package6_setup_security.test_bundle_rejects_invalid_authorization_on_readback | PR-head checks verified; merge-commit workflow inventory empty |
| 62 | package6_setup_security.review_closure_evidence | test_package6_setup_security.test_missing_closure_evidence | Three-ledger individual full closure not yet established |


## 2026-12-10 — 34 katalog / 44 sağlayıcı erişim mutabakatı

`v2/config/catalogue_access_inventory.json` tüm mevcut katalogları ve sağlayıcıları, API anahtarı veya onaylı adres ihtiyaçlarını içerir. Yeni onaylı doğrudan katalog adresi kanıtı bulunmadığından adres uydurulmadı; 34 mevcut kayıt korunur. Legal-IPTV liste gövdesi doğrulanmamış, SphinxRoot erişimi önceki kayıtta 403. Nötr fixture veya çevrimdışı test, harici kabul değildir. Canlı keşif, fiziksel değişiklik ve MPTS kilitleri korunur. Nihai kabul açık.

| Sağlayıcı | Katalog sayısı | Durum | Gerekli yapılandırma |
|---|---:|---|---|
| github | 0 | API Anahtarı Bekliyor | GITHUB_READ_API_TOKEN |
| gist | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| gitlab | 0 | API Anahtarı Bekliyor | GITLAB_READ_API_TOKEN |
| gitlab-snippets | 0 | API Anahtarı Bekliyor | GITLAB_READ_API_TOKEN |
| codeberg | 0 | API Anahtarı Bekliyor | CODEBERG_READ_API_TOKEN |
| gitea | 0 | API Anahtarı Bekliyor | GITEA_READ_API_TOKEN |
| forgejo | 0 | API Anahtarı Bekliyor | FORGEJO_READ_API_TOKEN |
| codefloe | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| notabug | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| disroot | 0 | API Anahtarı Bekliyor | DISROOT_READ_API_TOKEN |
| bitbucket | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| sourceforge | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| sourcehut | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| hugging-face | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| gitflic | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| gitverse | 0 | API Anahtarı Bekliyor | repository read token (documented; adapter pending) |
| framagit | 0 | API Anahtarı Bekliyor | FRAMAGIT_READ_API_TOKEN |
| gitgud | 0 | API Anahtarı Bekliyor | GITGUD_READ_API_TOKEN |
| launchpad | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| pagure | 0 | EMEKLİ | — |
| gitee | 0 | API Anahtarı Bekliyor | GITEE_READ_API_TOKEN |
| internet-archive | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| github-pages | 6 | Katalog tanımlı; dış kabul açık | — |
| gitlab-pages | 2 | Katalog tanımlı; dış kabul açık | — |
| codeberg-pages | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| cloudflare-pages | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| pastebin | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| rentry | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| dpaste | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| github-raw | 10 | Katalog tanımlı; dış kabul açık | — |
| githubusercontent | 1 | Katalog tanımlı; dış kabul açık | — |
| jsdelivr | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| statically | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| brave-search | 0 | API Anahtarı Bekliyor | BRAVE_SEARCH_API_KEY |
| searxng | 0 | Onaylı adres bekliyor | — |
| google-custom-search | 0 | API Anahtarı Bekliyor | GOOGLE_CUSTOM_SEARCH_API_KEY, GOOGLE_CUSTOM_SEARCH_ENGINE_ID |
| youtube | 0 | API Anahtarı Bekliyor | YOUTUBE_DATA_API_KEY |
| official-broadcasters | 0 | Onaylı adres bekliyor | — |
| other-authorized-tv-directories | 0 | Onaylı adres bekliyor | — |
| iptv-org | 11 | Katalog tanımlı; dış kabul açık | — |
| free-tv | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| legal-iptv | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| sphinxroot-iptv | 0 | Dış doğrulama / onaylı katalog bekliyor | — |
| onureroz-catalogue | 4 | Katalog tanımlı; dış kabul açık | — |


### Paket 2 — 2026-12-10: mevcut ülke kataloglarının ortak bağlantısı
- `v2/paket4_sources.py` içindeki `PUBLIC_LIST_DOCUMENTS` listesinden TM, KZ, UZ ve KG adresleri `v2/config/sources.json` ortak kayıtlarına aktarıldı; 34 → 38 katalog, 44 sağlayıcı. Yeni adresler mevcut repo kayıtlarından alınmıştır, canlı erişim/izin kabulü değildir.
- `catalogue_access_inventory.json` ve birim testleri eşitlendi. Yeni katalogların bağımsız, doğrulanmış kaynak baseline kaydı henüz yok; mevcut üretim kapısı değiştirilmedi. KKTC için kesin adres uydurulmadı. Legal-IPTV dış doğrulaması ve SphinxRoot erişimi açık. Canlı keşif ve fiziksel değişiklik yok; MPTS kilitleri korunur.


### Paket 3 — 2026-12-10: ortak motor çevrimdışı kabul adayı (28–36)
- Mevcut katalog/metadata yönlendirmeleri, HTTP/DNS/timeout, kaynak kaybı, retry/resume, tek aday havuzu ve kalıcı karar hafızası regresyonları korunur. Bağımsız şifreli kaynak/yayıncı kanıtı, URL hash, yetki referansı, güncellik ve ayrı kaynak/yayıncı hostu eşleştirmesi eklendi; eksik kanıt kabul edilmez.
- OWNER üretim girişleri için kapalı durum regresyonu eklendi. Gerçek harici kaynak kanıtı, tüm eski sağlayıcıların canlı kapsamı ve Madde 36 üretim kabulü açık; CI sonucu bekleniyor. Canlı keşif, fiziksel yazma ve yabancı müdahalesi kapalı; MPTS ve arşivler değişmedi.


### Paket 1 — 2026-12-10: şifreli indeks ve eski girişler çevrimdışı regresyonu
- İki şifreli sentetik arşiv girdisinin SHA-256 ve kimlik doğrulaması, ortak keşif havuzu ve son kabul filtresi ile birlikte sınanır. Eski ham politika hashleri korunur; sürümsüz politika hashleri, hatalı digest ve anahtar reddedilir. Kayıtlı eski CLI girişlerinin OWNER kilidi ağ kapalıyken sınanır; iki argüman işleyen giriş için mevcut statik sıralama kontrolleri korunur.
- CI bekleniyor. Gerçek şifreli üretim girdisi, özgün URL'si bilinmeyen eski hashlerin tüm eşdeğer biçimleri ve tüm dinamik çağrı yollarının kapsamı ayrı açık kalır. Canlı keşif, fiziksel yazma, yabancı müdahalesi ve madde 36 yetkisi kapalı; MPTS ve arşiv içerikleri değişmedi.


### Paket 4 — 2026-12-10: çevrimdışı mutabakat ve zorunlu iş kapısı
PACKAGE4-20261210: 38=external_pending,39=repo_review_pending,40=repo_review_pending,41=repo_review_pending,42=repo_review_pending,43=repo_review_pending,44=external_pending,45=repo_review_pending,46=external_pending,47=external_pending,48=external_pending,49=suspended,50=external_pending,51=external_pending,52=external_pending,53=external_pending,54=external_pending,55=excluded,56=repo_review_pending,57=repo_review_pending,58=repo_review_pending,59=repo_review_pending,60=repo_review_pending,61=repo_review_pending,62=repo_review_pending
25 madde için ayrı sınıflandırma, exact-head ve run-attempt bağlı iki zorunlu job doğrulayıcısı ve üç defter mutabakat regresyonu eklendi. CI bekleniyor. Bu kayıt nihai teknik kabul değildir; repo incelemesi ve harici kabul açık. 49 askıda, 55 kapsam dışı. Üretim yetkisi, keşif, yazma, yabancı müdahalesi ve zamanlama kapalı; MPTS ve arşivler değişmedi.


### Paket 4 — 2026-12-10: OWNER onaylı çevrimdışı teknik inceleme kapanışı
39–43, 45, 56–62: 13/13 repo içi inceleme, mevcut çevrimdışı test kapsamı için idari olarak kapatıldı. Kanıt: PR #1266 head 7fd68fbee2fe7ea3ac1379c25238142f374bfa0b; Offline CI 48530283175, offline-tests 149095614901, Production Security Gate 48530282041 PASS; merge 5f99957865ac228337cf3dcdcef6bf6a370ddbc5. İncelenen 10 kaynak/test blob kimliği eşleşti; ayrı MAIN CI kaydı bulunmadı. Tam dinamik veya üretim kabulü iddiası yoktur. Önceki PACKAGE4-20261210 işareti tarihsel regresyon girdisi olarak korunur.
- 39: test_exact_owner_grammar_coverage
- 40: test_category_removal_is_lossless_hide
- 41: test_category_delta_exact_roundtrip
- 42: test_owner_range_limits_before_transform
- 43: test_bound_chat_requires_confirmation_before_submit
- 45: test_new_name
- 56: test_pool_and_last_mile_exclusion_matrix
- 57: test_network_isolation_and_decoder_boundary
- 58: test_candidate_archive_and_duplicate_guard; test_bundle_rejects_invalid_authorization_on_readback
- 59: test_recovery_isolated_no_overwrite
- 60: test_protected_snapshot_integrity
- 61: test_exact_required_jobs_reject_stale_or_skipped_results
- 62: test_package4_three_ledgers_and_unsubstantiated_acceptance
10 harici kabul (38,44,46–48,50–54) ve 2 askıda/kapsam dışı (49,55) sabit. Canlı keşif, yazma, yabancı müdahalesi, madde 36 ve zamanlama kapalı; MPTS ve arşivler değişmedi. Bu kapanış PR'ının CI ve merge kabulü ayrıca beklenir.


### 2026-12-10 — Madde 38: gerçek playlist salt okunur OWNER ret matrisi
Güncel checkout playlist baytları ve sabit 685 envanteri kullanılarak 12 kanıtsız/hatalı OWNER komutu, ağ kapalıyken, izole hedeflerde reddedilme testine eklendi. Önceki fiziksel öneri fixture testleri korunur. Gerçek playlist ve korunan kayıtlar için bayt eşitliği sınanır; onaysız gönderim için istemciye çağrı olmaması sınanır. CI bekliyor. Gerçek doğrulanmış kanal kanıtı ve başarılı gerçek snapshot komut dönüşümleri henüz yok; Madde 38 üretim kabulü açık. Canlı keşif, yazma, yabancı müdahalesi ve madde 36 kapalı; MPTS ve arşivler değişmedi.


### 2026-12-10 — Madde 38: özgün artifact ile izole kabul matrisi
Run 44842749390 / artifact 14681388150, manifest.json SHA-256 b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc. Offline CI salt okunur artifact erişimi ile 685 benzersiz kimliği ve mevcut playlist kopyasına eklenen test kayıtlarında 10 OWNER dönüşümünü sınayacak. Gerçek kayıtlar değiştirilmez; logo ve kanal kanıtları yalnız sentetik test kayıtları içindir. CI sonucu bekleniyor. Bu, gerçek kanal/üretim kabulü değildir; madde 38 gerçek kanıt beklemeye devam eder. Üretim yetkileri, MPTS, arşivler ve playlist korunur.


### 2026-12-10 — 13–30 gerçek salt-okunur erişim gözlemi (PR #1278)
Kanıt: Offline CI 48648333912 / offline-tests 149516546684 / artifact 16456463674, head 9dc92109b6c27b8254518b0b5b044895c7ee052c; Security Gate 48648334304 PASS. Yalnız açık uç noktalar; Secrets bu PR'a aktarılmadı, dolayısıyla depoda anahtarın bulunmadığı iddia edilmez. Kabul Edildi yalnız gözlenen sabit uç nokta içindir, tam kaynak/üretim kabulü değildir.
- 13 github: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 13 gist: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 14 gitlab: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 14 gitlab-snippets: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 15 codeberg: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 16 gitea: READ_OR_DECODE_ERROR [READ_OR_DECODE_ERROR]
- 16 forgejo: APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING [APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING]
- 16 codefloe: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 16 notabug: READ_OR_DECODE_ERROR [READ_OR_DECODE_ERROR]
- 16 disroot: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 17 bitbucket: HTTP_404 [HTTP_404]
- 17 sourceforge: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 17 sourcehut: READ_OR_DECODE_ERROR [READ_OR_DECODE_ERROR]
- 18 hugging-face: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 18 gitflic: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 18 gitverse: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 18 framagit: HTTP_401 [HTTP_401]
- 18 gitgud: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 18 launchpad: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 18 pagure: RETIRED [RETIRED]
- 19 gitee: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 19 internet-archive: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 20 github-pages: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 20 gitlab-pages: READ_OR_DECODE_ERROR [READ_OR_DECODE_ERROR]
- 20 codeberg-pages: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 20 cloudflare-pages: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 21 pastebin: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 21 rentry: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 21 dpaste: Dış Engel (test edilen GET uç noktası) [HTTP_405]
- 22 github-raw: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 22 githubusercontent: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 22 jsdelivr: Kabul Edildi (sabit uç nokta) [SETUP_FIXTURE_OK]
- 22 statically: READ_OR_DECODE_ERROR [READ_OR_DECODE_ERROR]
- 23 brave-search: API Anahtarı Bekliyor (PR ortamı) [OPTIONAL_API_KEY_MISSING]
- 23 searxng: APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING [APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING]
- 23 google-custom-search: API Anahtarı Bekliyor (PR ortamı) [OPTIONAL_API_KEY_MISSING]
- 24 youtube: APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING [APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING]
- 25 official-broadcasters: APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING [APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING]
- 26 other-authorized-tv-directories: APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING [APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING]
- 27 iptv-org: Kabul Edildi (sabit uç nokta) [METADATA_IDENTITY_OK]
- 27 free-tv: Kabul Edildi (sabit uç nokta) [METADATA_IDENTITY_OK]
- 27 legal-iptv: Kabul Edildi (sabit uç nokta) [METADATA_IDENTITY_OK]
- 27 sphinxroot-iptv: HTTP_403 [HTTP_403]
- 26 onureroz-catalogue: APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING [APPROVED_ENDPOINT_OR_CONFIGURATION_PENDING]
Kataloglar: 34/38 belge erişimi; başarısız: hayatiptv-tr=HTTP_404, akan1970-newlisttr=HTTP_404, iptv-org-gitlab-tur=UNVERIFIED_OSError, iptv-org-gitlab-tr=UNVERIFIED_OSError. Yayıncı bağlantıları: 8/8. Pastebin/Rentry açık sayfa yanıtı verdi; katalog kabulü veya dış engel kanıtı yok. 28–30 yetki/güncellik/tam kapsam kabulü açık. Keşif, playlist yazımı, yabancı müdahalesi, EPG, madde 36 ve zamanlama kapalı; MPTS ve arşivler değişmedi.


### 2026-12-10 — 13–30 kaynak yeniden erişim denetimi (PR #1279)
Kanıt: head f765abe8b4d79a550fd09615ef15f9dbd4088165, Offline CI 48651543815, offline-tests 149528011831, Production Security Gate 48651544025 PASS; gözlem 2026-12-10T21:29:11.005095+00:00. Ayrıntılı gerçek sonuç: v2/reports/source-live-recheck-20261210.json. 44 sağlayıcıdan 30 sabit uç nokta olumlu; 38 katalogdan 30 belge erişilebilir; 8/8 yayıncı YouTube bağlantısı doğrulandı. Secrets aktarılmadı; gerçek anahtar mevcudiyeti bilinmiyor. HTTP yanıtı tek başına dağıtım yetkisi/güncellik kabulü değildir.
- 13 github: Kabul Edildi (sabit uç nokta)
- 13 gist: Kabul Edildi (sabit uç nokta)
- 14 gitlab: Kabul Edildi (sabit uç nokta)
- 14 gitlab-snippets: Kabul Edildi (sabit uç nokta)
- 15 codeberg: Kabul Edildi (sabit uç nokta)
- 16 gitea: READ_OR_DECODE_ERROR
- 16 forgejo: APPROVED_INSTANCE_PENDING
- 16 codefloe: Kabul Edildi (sabit uç nokta)
- 16 notabug: READ_OR_DECODE_ERROR
- 16 disroot: Kabul Edildi (sabit uç nokta)
- 17 bitbucket: Kabul Edildi (sabit uç nokta)
- 17 sourceforge: Kabul Edildi (sabit uç nokta)
- 17 sourcehut: READ_OR_DECODE_ERROR
- 18 hugging-face: Kabul Edildi (sabit uç nokta)
- 18 gitflic: Kabul Edildi (sabit uç nokta)
- 18 gitverse: Kabul Edildi (sabit uç nokta)
- 18 framagit: Kabul Edildi (sabit uç nokta)
- 18 gitgud: Kabul Edildi (sabit uç nokta)
- 18 launchpad: Kabul Edildi (sabit uç nokta)
- 18 pagure: RETIRED
- 19 gitee: Kabul Edildi (sabit uç nokta)
- 19 internet-archive: Kabul Edildi (sabit uç nokta)
- 20 github-pages: Kabul Edildi (sabit uç nokta)
- 20 gitlab-pages: READ_OR_DECODE_ERROR
- 20 codeberg-pages: Kabul Edildi (sabit uç nokta)
- 20 cloudflare-pages: Kabul Edildi (sabit uç nokta)
- 21 pastebin: Kabul Edildi (sabit uç nokta)
- 21 rentry: Kabul Edildi (sabit uç nokta)
- 21 dpaste: Kabul Edildi (sabit uç nokta)
- 22 github-raw: Kabul Edildi (sabit uç nokta)
- 22 githubusercontent: Kabul Edildi (sabit uç nokta)
- 22 jsdelivr: Kabul Edildi (sabit uç nokta)
- 22 statically: Kabul Edildi (sabit uç nokta)
- 23 brave-search: OPTIONAL_API_KEY_MISSING
- 23 searxng: APPROVED_INSTANCE_PENDING
- 23 google-custom-search: OPTIONAL_API_KEY_MISSING
- 24 youtube: OFFICIAL_LINK_RESULTS_SEPARATE_API_PENDING
- 25 official-broadcasters: PUBLISHER_RESULTS_SEPARATE
- 26 other-authorized-tv-directories: CATALOGUE_RESULTS_SEPARATE
- 27 iptv-org: Kabul Edildi (sabit uç nokta)
- 27 free-tv: Kabul Edildi (sabit uç nokta)
- 27 legal-iptv: Kabul Edildi (sabit uç nokta)
- 27 sphinxroot-iptv: HTTP_403
- 26 onureroz-catalogue: CATALOGUE_RESULTS_SEPARATE
Başarısız kataloglar (adresler değiştirilmedi; kanıtsız alternatif veya kapsam kaybı yok):
- hayatiptv-tr: HTTP_404 — Exact configured document not found; replacement identity unverified
- akan1970-newlisttr: HTTP_404 — Exact configured document not found; replacement identity unverified
- iptv-org-gitlab-tur: UNVERIFIED_OSError — Transport error; exact cause not captured; do not assume removal
- iptv-org-gitlab-tr: UNVERIFIED_OSError — Transport error; exact cause not captured; do not assume removal
- onureroz-turk-index: HTTP_403 — HTTP access refused on this run; no bypass
- onureroz-turk-all: HTTP_403 — HTTP access refused on this run; no bypass
- onureroz-turk-karma: HTTP_403 — HTTP access refused on this run; no bypass
- onureroz-world-index: HTTP_403 — HTTP access refused on this run; no bypass
Dpaste, Bitbucket, Framagit, Statically olumlu. Pastebin/Rentry/Dpaste yalnız açık sayfa erişimi; onaylı katalog yok. Madde 28–30 tam kapsam, bağımsız dağıtım yetkisi, içerik güncelliği ve yayıncı kabulü açık. Üretim yetkisi, keşif, yazma, yabancı müdahalesi, EPG ve zamanlama kapalı; MPTS ve arşivler değişmedi.


### 2026-12-10 — PR #1279 takip düzeltmesi
İki kez 404 gözlenen hayatiptv-tr ve akan1970-newlisttr OWNER talebiyle salt-okunur envanterde KALICI_404_PASIF olarak işaretlendi; URL'ler silinmedi, kalıcı sunucu silinmesi kanıtlanmadı. Onureroz istekleri seri ve 2 saniye aralıklı; erişim engeli aşılmaz. HTTP durum, Date, Last-Modified, ETag, domain ve katalog özeti kayda alınır; bağımsız dağıtım yetkisi ve içerik güncelliği kanıtı değildir. GitLab alternatif katalog adresleri ve Gitea/NotABug/SourceHut çalışan uç noktaları henüz doğrulanmadı; SearXNG/Forgejo onaylı instance bekliyor. Secrets mevcudiyeti doğrulanmadı. Yeni CI ve canlı sonuçlar bekleniyor. Üretim kilitleri, MPTS, arşivler ve playlist değişmedi.


### 2026-12-10 — PR #1280 gerçek canlı denetim sonucu
Kanıt: e140235180314d9aa9fd65bbd9a3ac5e11745a31, Offline CI 48656556162, offline-tests 149545824199, Production Security Gate 48656556121 PASS. Gözlem: 2026-12-10T21:55:55.913422+00:00. Ayrıntılı kanıt: v2/reports/source-final-public-endpoints-20261210.json.
- Madde 13 github: HTTP_403
- Madde 13 gist: HTTP_403
- Madde 14 gitlab: SETUP_FIXTURE_OK
- Madde 14 gitlab-snippets: SETUP_FIXTURE_OK
- Madde 15 codeberg: SETUP_FIXTURE_OK
- Madde 16 gitea: READ_OR_DECODE_ERROR / UNVERIFIED_OSError
- Madde 16 forgejo: APPROVED_INSTANCE_PENDING / METADATA_IDENTITY_OK
- Madde 16 codefloe: SETUP_FIXTURE_OK
- Madde 16 notabug: READ_OR_DECODE_ERROR / UNVERIFIED_OSError
- Madde 16 disroot: SETUP_FIXTURE_OK
- Madde 17 bitbucket: METADATA_IDENTITY_OK
- Madde 17 sourceforge: SETUP_FIXTURE_OK
- Madde 17 sourcehut: READ_OR_DECODE_ERROR / UNVERIFIED_OSError
- Madde 18 hugging-face: READ_OR_DECODE_ERROR / UNVERIFIED_OSError
- Madde 18 gitflic: SETUP_FIXTURE_OK
- Madde 18 gitverse: SETUP_FIXTURE_OK
- Madde 18 framagit: SETUP_FIXTURE_OK
- Madde 18 gitgud: SETUP_FIXTURE_OK
- Madde 18 launchpad: SETUP_FIXTURE_OK
- Madde 18 pagure: RETIRED
- Madde 19 gitee: SETUP_FIXTURE_OK
- Madde 19 internet-archive: SETUP_FIXTURE_OK
- Madde 20 github-pages: SETUP_FIXTURE_OK
- Madde 20 gitlab-pages: READ_OR_DECODE_ERROR / PUBLIC_PAGE_OBSERVED
- Madde 20 codeberg-pages: SETUP_FIXTURE_OK
- Madde 20 cloudflare-pages: SETUP_FIXTURE_OK
- Madde 21 pastebin: SETUP_FIXTURE_OK
- Madde 21 rentry: SETUP_FIXTURE_OK
- Madde 21 dpaste: SETUP_FIXTURE_OK
- Madde 22 github-raw: SETUP_FIXTURE_OK
- Madde 22 githubusercontent: SETUP_FIXTURE_OK
- Madde 22 jsdelivr: SETUP_FIXTURE_OK
- Madde 22 statically: SETUP_FIXTURE_OK
- Madde 23 brave-search: OPTIONAL_API_KEY_MISSING
- Madde 23 searxng: APPROVED_INSTANCE_PENDING / PUBLIC_INSTANCE_DIRECTORY_OBSERVED
- Madde 23 google-custom-search: OPTIONAL_API_KEY_MISSING
- Madde 24 youtube: OFFICIAL_LINK_RESULTS_SEPARATE_API_PENDING
- Madde 25 official-broadcasters: PUBLISHER_RESULTS_SEPARATE
- Madde 26 other-authorized-tv-directories: CATALOGUE_RESULTS_SEPARATE
- Madde 27 iptv-org: HTTP_403
- Madde 27 free-tv: HTTP_403
- Madde 27 legal-iptv: HTTP_403
- Madde 27 sphinxroot-iptv: HTTP_403
- Madde 26 onureroz-catalogue: CATALOGUE_RESULTS_SEPARATE
Katalog: 30/36 aktif erişilebilir, 2 pasif; GitLab tur/tr UNVERIFIED_OSError; dört Onureroz HTTP 403. Alternatif URL doğrulanmadı, mevcut adresler korundu. 8/8 ilk taraf yayıncı domain ve bağlantısı olumlu. Madde 28 kapsam kabulü açık; 29 dağıtım yetkisi ve içerik güncelliği açık; 30 tam yayıncı kabulü açık. Madde 13–15, 23 ve 24 API: Opsiyonel API Anahtarı Bekliyor (PR ortamına anahtar aktarılmadı; repo secret varlığı doğrulanmadı). Forgejo kamu uç noktası ve SearxNG instance dizini erişilebilir, onaylı arama instance kabulü açık. Test PASS erişim başarısı veya yayın yetkisi anlamına gelmez. Bütün üretim kilitleri korundu.


### 2026-12-10 — Toplu Paket A / PR #1281
Main push kimlik bilgisi denetimi ve salt-okunur kaynak kabul raporu bağlandı. 28–30 için eksik/çift kayıt, onaysız kapsam ve bağımsız kanıt yokluğu kabulü engeller. Son tarihsel gözlem: 30/36 aktif katalog, 8/8 yayıncı bağlantısı; dört Onureroz 403, iki GitLab taşıma hatası, bağımsız KKTC katalog adresi ve yetki/güncellik kanıtı açık. Forgejo/SearXNG onaylı instance bekliyor; kamu sayfası erişimi tam kabul değildir. Yeni canlı sonuç ve CI bekleniyor. Playlist, keşif, yeni kayıt, yabancı müdahalesi, EPG, madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmez.


### 2026-12-11 — Toplu Paket B (1–12, 31–35)
API secret adları mevcut canonical adlara öncelik vererek eşlendi; yerleşik GitHub installation token Gist erişimi kanıtı değildir. Gerçek şifreli iki arşiv ve kalıcı karar defteri için salt-okunur main kabul raporu eklendi; eksik veya doğrulanamayan girdiler açık kalır. Mevcut legacy giriş noktası, ortak havuz ve checkpoint regresyonları ayrı CI adımında bağlandı. Eksiksiz legacy callable kapsamı ve eski yalnız-hash kayıtlarının normalizasyonu harici kanıt bekliyor. Üretim yetkisi verilmedi; playlist, arşiv, MPTS, EPG, madde 36 ve saatlik tarama değişmedi.


### 2026-12-11 — Toplu Paket C (38, 44, 46–48, 50–51)
Mevcut gerçek snapshot OWNER negatif kabulü ve izole fixture matrisi korunur; OWNER fiziksel öneri regresyonları ayrı CI adımına bağlandı. Onaylı logo registry görüntülerinin güncel byte/digest doğrulaması ve iki şifreli arşiv, özel kasa, kalıcı karar defteri için salt-okunur geçici kopya geri yükleme raporu eklendi. Gerçek girdiler ve bağımsız yayıncı kimliği/harici depo kanıtları bekleniyor; pozitif gerçek OWNER kabulü tamamlanmadı. Playlist, yeni kanal, yabancı müdahalesi, EPG, madde 36 ve saatlik tarama kapalı, MPTS ve arşivler değişmez.


### 2026-12-11 — Toplu Paket D / Birinci bölüm nihai mutabakat (52–54)
Paket A–C MAIN birleşimleri: #1281, #1282, #1283; repo testleri ile gerçek üretim kabulü ayrı tutulur. İBO kategori fiziksel sayımı, aynı tvg-id farklı normalize URL çakışmaları ve 1000/2000/2500 yapısal kopya readback raporu main-only salt-okunur olarak bağlandı. Üç hedef için bağımsız AV kanıtı bağlama sözleşmesi ve mevcut çevrimdışı regresyonlar eklendi. Gerçek cihaz kategori/görünürlük/önbellek, favori etkileşimi, bağımsız AV ve fiziksel paket import kabulü açık. Önceki A–C harici kabul açıkları kapanmış sayılmaz. Birinci bölüm nihai üretim kabulü tamamlanmadı; tüm üretim kilitleri, playlist, MPTS, arşivler ve EPG değişmez.


## 2026-12-11 — Paket E kaynak erişimi (CI ve harici kabul açık)

Hedef/diaspora katalog denetimi genişletildi; API yetki planı, OWNER kilitli ortak sayfalama bağlantısı ve kaynak kaybı hata sınıflandırması eklendi. Çevrimdışı regresyon testleri eklendi; CI henüz doğrulanmadı. Altı tarihsel başarısız katalog ve bağımsız KKTC kataloğu gerçek erişim/bağlantı kabulü açık. Playlist yazımı, yeni kanal keşfi/ekleme, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi. Üretim kabulü verilmedi.


## 2026-12-11 — Paket E nihai erişim doğrulama altyapısı

GitLab katalogları mevcut kanonik karşılıklarıyla ayrı raporlanır; Onureroz 403 başarısızlık olarak korunur. Bağımsız KKTC kaynağı henüz doğrulanmış değildir. MAIN push üzerindeki salt-okunur API yetki ve nötr sayfalama kabulü eklenmiştir. Eksik anahtar, tekrarlanan sayfa, erişim engeli veya doğrulanmamış kaynak başarı sayılmaz. CI ve harici kabul bekleniyor. Canlı kanal keşfi, playlist yazımı, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.


## 2026-12-11 — Paket E MAIN gerçek kabul mutabakatı

MAIN 4dbe5cafad770023170b449a75964971fca6c22a; Actions 48747740650, artifact 16502706520. 36 aktif katalogdan 34 erişilebilir; Onureroz dört katalog HTTP 200 ve katalog belgesi doğrulandı (madde 2 kapalı). GitLab iki orijinal URL OSError; kanonik GitHub karşılıkları 2/2 HTTP 200, orijinal erişim açık. Bağımsız KKTC doğrulanmadı. GitHub depo metadata ve GitLab API erişimi doğrulandı; Gist installation token desteklenmiyor; Codeberg, Brave, Google CSE, YouTube yapılandırması eksik. GitHub/GitLab nötr iki farklı sayfa gözlendi, tam kapsama kanıtı yok. Madde 6 önceki PR #1286 ile kapalı. 2/6 kapalı, 4/6 açık. Üretim yetkisi verilmedi; playlist, yabancı, EPG, Madde 36, saatlik tarama, MPTS ve arşiv korumaları devam ediyor.


## 2026-12-11 — Paket E alias ve kabul takibi

İki GitLab kaydı tarihsel envanterde PASSIVE_ALIAS; mevcut HTTP 200 GitHub karşılıkları aktiftir. Kıbrıs genel kataloğu Türk yayıncı metadata filtresiyle yapılandırıldı; canlı kabul bekliyor, bağımsız KKTC kaynağı Harici Kaynak Bekliyor. Gist açık uç nokta alternatifi eklendi; anahtarsız API sağlayıcıları Anahtar Bekliyor, çalıştığı kanıtlanmayan uç noktalar aktif sayılmaz. Nötr sayfalama 10 sayfa bütçesi ve bitiş kanıtı; bütçe dolarsa kısmi kalır. Yeni CI ve canlı kabul henüz doğrulanmadı. Üretim kilitleri, MPTS ve arşivler değişmedi.


## 2026-12-11 — Paket E MAIN kabul ve imleçli sayfalama

MAIN 258451469ab068adaab8fb8f431f56ae4bb1043f, Actions 48753322570, artifact 16503308628: 35/35 aktif katalog HTTP 200; iki GitLab PASSIVE_ALIAS, iki önceden pasif kayıt; Onureroz 4/4; Kıbrıs filtreli katalog HTTP 200, bağımsız KKTC dış kaynak bekliyor. GitHub depo metadata, Gist public ve GitLab API erişim kabulü kayıtlı. Önceki 10 sayfa sınırı tam kapsam kanıtı değildir. Yeni imleçli döngü Link/X-Next-Page, tutarlı toplam, tekrarsız kimlik ve bitiş kanıtı kontrol eder; sağlayıcı üst sınırı, zaman bütçesi, HTTP hatası veya eksik imleç tam kabul sayılmaz. Codeberg anahtarsız sürüm uç noktası ve nötr public arama doğrulaması eklendi; yeni MAIN canlı kanıtı ve CI bekleniyor. Brave, Google CSE, YouTube anahtarları bekliyor. Playlist, keşif, yabancı, EPG, Madde 36, saatlik tarama, MPTS ve arşiv korumaları değişmedi.

## 2026-12-11 — Paket E MAIN gerçek terminal kabul kanıtı

MAIN be9c139255779c5c56037c259833b2d6ef5e7532, Actions 48756141670, artifact 16505927325, SHA-256 472dee420b4bf8a7e42e4546d555ea8b90b507804a08bdcf0ad9ce14bb5395f4 (doğrulandı). Salt okunur iş ve offline-contract PASS; repository unchanged PASS. Madde 4: GitHub metadata, Gist public, GitLab API ve Codeberg public endpoint doğrulandı; Codeberg token yok, Brave, Google CSE API/Engine ID ve YouTube yapılandırması eksik. Madde 5: GitHub 20 sayfa/1000 kayıt, MISSING_OR_TRUNCATED_CONTINUATION; GitLab 1 sayfa/50 kayıt, INVALID_RESPONSE; Codeberg 0/0 HTTP_429; Brave ve Google 0/0 MISSING_CONFIGURATION; YouTube sayfalama raporunda yok. Hiçbir sağlayıcı için full_coverage_verified=true değil; toplam sağlayıcı kayıt sayısı raporlanmamış. Önceki 4/6 kabul korunur (1,2,3,6; bağımsız KKTC dış kaynak hâlâ açık); 4 ve 5 açık, nihai 6/6 kabul yok. GitLab imleç/yanıt uyumu, GitHub sağlayıcı tavanı ve Codeberg 429 güvenli çözümü; eksik anahtarlar ve yeni gerçek terminal kanıtı gerekli. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.

## 2026-12-11 — Paket E tarih dilimli MAIN kabul kanıtı

MAIN d4fae56b3a5672c8ad5c289df2cf837d38c8bb91, Actions 48764567672, artifact 16512191823, SHA-256 db3cf2315cc933d6cdcc7ed70a61943835566101987607ada5b9863cbcab1992 (doğrulandı). Offline CI, Production Security Gate, offline-contract, main-readonly ve repository unchanged PASS. Aktif katalog belge erişimi 35/35; bağımsız KKTC belgesi doğrulanmadı. Madde 4: GitHub REPOSITORY_METADATA_ACCESS_VERIFIED, Gist PUBLIC_ENDPOINT_VERIFIED, GitLab ACCESS_VERIFIED, Codeberg PUBLIC_ENDPOINT_VERIFIED (token yok); Brave, Google CSE API/Engine ID ve YouTube MISSING_CONFIGURATION. Madde 5: GitHub 58 sayfa/2725 kayıt, 4 bitmiş tarih dilimi (2008-01-01..2017-06-21: 13/603; 2017-06-22..2019-11-03: 16/768; 2019-11-04..2021-01-09: 14/651; 2021-01-10..2022-03-17: 15/703; her dilim STABLE_TOTAL_MATCH), exhaustive_complete=false, full_coverage_verified=false, TIME_BUDGET_EXHAUSTED. GitLab 1 sayfa/50 kayıt INVALID_RESPONSE; Codeberg 0/0 HTTP_429; Brave ve Google 0/0 MISSING_CONFIGURATION; YouTube sayfalama raporunda yok. Önceki 4/6 kabul (1,2,3,6; 3 yalnız filtreli Kıbrıs kataloğu) korunur, 4 ve 5 açık. Tam sağlayıcı kapsamı kanıtlanmadı; Package A item28/29/30 tam kabul edilmedi. Kalan: GitHub güvenli zaman bütçesi/devam tasarımı, GitLab gerçek imleç uyumu, Codeberg hız sınırı, eksik API anahtarları, yeni terminal kanıtı. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.

## 2026-12-11 — Paket E checkpoint ve opsiyonel API ayrımı

GitHub tamamlanmış tarih dilimleri ve hash kimlikleriyle kapsamı doğrulayan checkpoint mevcut sayfalama JSON artifact içine eklenir; aynı güvenilir MAIN işi içinde zaman bütçesi dolunca bir defa devam eder. Başka iş akışına otomatik artifact taşıma eklenmedi; mevcut birebir onaylı workflow ve izinler değişmez. GitLab list/dict yanıtları ve Link/X-Next-Page uyumu, Codeberg 10 kayıt sayfa boyutu ve sınırlı 429 Retry-After/backoff, Brave/Google CSE/YouTube eksik anahtar OPTIONAL_KEY_NOT_CONFIGURED ayrımı eklendi. Opsiyonel durum gerçek erişim kabulü değildir; 4/6 korunur, 4/5 canlı kanıt bekler. CI bekliyor. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.

## 2026-12-11 — Paket E checkpoint MAIN gerçek kabul kanıtı

MAIN 7f9b3286dbd692182e4037b34f08b35d733647a7, Actions 48772097331, artifact 16517377423, SHA-256 5ba18384b35cd5ce6ef47302c08a2a36ba35fba733a966c9353714413b3eec97 (doğrulandı). Offline CI, Production Security Gate ve Package A Source Receipts PASS. Madde 4: GitHub REPOSITORY_METADATA_ACCESS_VERIFIED, Gist PUBLIC_ENDPOINT_VERIFIED, GitLab ACCESS_VERIFIED, Codeberg PUBLIC_ENDPOINT_VERIFIED; Brave, Google CSE ve YouTube OPTIONAL_KEY_NOT_CONFIGURED, gerçek erişim kabulü değil. Madde 5: GitHub 13 sayfa/603 kayıt, 2008-01-01..2017-06-21 STABLE_TOTAL_MATCH; exhaustive_complete=false, full_coverage_verified=false, SLICE_INCOMPLETE_OR_CHANGED. Checkpoint v1: 603 hash kimliği, 1 tamamlanan dilim, 3 bekleyen aralık: 2017-06-22..2019-11-03, 2019-11-04..2022-03-17, 2022-03-18..2026-12-11. Önceki 2725 kayıt tarihsel ayrı çalışmadır; toplama eklenmez. Otomatik çalışmalar arası restore doğrulanmadı. GitLab 1 sayfa/50 kayıt INVALID_RESPONSE; Codeberg 0/0 HTTP_429; Brave/Google 0/0 OPTIONAL_KEY_NOT_CONFIGURED; YouTube sayfalama raporunda yok. Package A katalog erişimi tam, bağımsız KKTC belgesi yok, item28/29/30 kabul false. Önceki 4/6 (1,2,3,6; 3 filtreli Kıbrıs) korunur; 4 ve 5 açık. Kalan: dilim değişikliği/eksikliği teşhisi, güvenilir checkpoint devamı, GitLab gerçek yanıt uyumu, Codeberg 429 ve gerçek terminal kanıtı. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.


## 2026-12-11 — Paket E MAIN checkpoint aktarımı ve canlı kabul

MAIN 31e94192c358b02777e2a90c95bc0815112df928, Actions 48785876945, artifact 16523479956, SHA-256 cca4155fb8b40a9fb4c38864b2f0badeb3935bfbd08e6912bf2df5120113dbfa (ZIP özeti ve JSON içerikleri doğrulandı). Offline CI, Production Security Gate, offline-contract, main-readonly ve repository unchanged PASS. Aktif katalog 35/35; iki GitLab pasif alias karşılığı erişilebilir, Onureroz 4/4; filtreli Kıbrıs katalog erişimi mevcut, bağımsız KKTC dış kaynak bekliyor. Madde 4: zorunlu GitHub/Gist/GitLab/Codeberg API 4/4; Brave/Google CSE/YouTube OPTIONAL_KEY_NOT_CONFIGURED, erişim kabulü değil. Madde 5: GitHub checkpoint önceki tamamlanan dilimi içeriyor; 130 sayfa/6176 benzersiz hash kimliği, 9 terminal dilim (2008-01-01..2025-06-19), TIME_BUDGET_EXHAUSTED; bekleyen 2025-06-20..2025-10-05 ve 2025-10-06..2026-12-11. GitLab 1 sayfa/50 kayıt INVALID_RESPONSE, Codeberg 0/0 HTTP_429; tüm üç sağlayıcı full_coverage_verified=false. Önceki çalışma kayıtları yeniden toplanmaz. 5/6 kabul (1,2,3 filtreli kapsam,4 zorunlu API,6); Madde 5 açık, nihai kapanış yok. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.


## 2026-12-11 — Paket E GitHub terminal MAIN kabul kanıtı

MAIN 6db9658330e74b321f7186790b833ed3632873af, Actions 48796744605, artifact 16529495352, SHA-256 693f75455b5fcc8de59bcfb757f9ad62405716a359994867d35592e73ea10c57 (ZIP SHA-256 ve JSON doğrudan doğrulandı). Offline CI, Production Security Gate, offline-contract, main-readonly ve repository unchanged PASS. Aktif katalog belge erişimi 35/35; iki GitLab alias karşılığı erişilebilir, Onureroz 4/4; bağımsız KKTC dış kaynak bekliyor. Madde 4: GitHub REPOSITORY_METADATA_ACCESS_VERIFIED, Gist PUBLIC_ENDPOINT_VERIFIED, GitLab ACCESS_VERIFIED, Codeberg PUBLIC_ENDPOINT_VERIFIED (token yok); Brave/Google CSE/YouTube OPTIONAL_KEY_NOT_CONFIGURED, erişim kabulü değil. Madde 5: GitHub nötr metadata sorgusu 2008-01-01..2026-12-11, 21 terminal tarih dilimi, 297 sayfa/14291 kayıt; dilim toplamları mutabık; exhaustive_complete=true, full_coverage_verified=true, ALL_CREATED_SLICES_TERMINAL. Bu sonuç kanal keşfi veya tüm GitHub depolarının taranması değildir. GitLab 6 sayfa/300 kayıt, UNVERIFIED_RESPONSE/INVALID_RESPONSE, full_coverage_verified=false. Codeberg API preflight PUBLIC_ENDPOINT_VERIFIED fakat arama 0/0 HTTP_429, full_coverage_verified=false. Madde 5 açık; 5/6 (1,2,3 filtreli kapsam,4 zorunlu API,6) korunur. Nihai 6/6 kabul yok; GitLab terminal kanıtı ve Codeberg arama hız sınırı çözümü bekleniyor. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.


## 2026-12-11 — Paket E MAIN GitLab terminal kanıtı

MAIN 23fe746964d00307e5e348a00a5eae18686d8ae2, Actions 48801369770, artifact 16532065756, SHA-256 14e0514e261e3eeb5fc4da915d623063edefdd663e79db5769c7e6a35be2ba18 (ZIP SHA-256 eşleşti, JSON doğrudan okundu). Aktif katalog 35/35; iki GitLab alias karşılığı erişilebilir, Onureroz 4/4; bağımsız KKTC dış kaynak bekliyor. GitHub/Gist/GitLab/Codeberg zorunlu API 4/4; Brave/Google CSE/YouTube OPTIONAL_KEY_NOT_CONFIGURED. Madde 5: GitLab 8 sayfa/368 kayıt, STABLE_TOTAL_MATCH, exhaustive_complete=true, full_coverage_verified=true. GitHub bu yeni çalışmada 169 sayfa/8065 benzersiz hash (dilim sayfaları ve kayıt toplamları mutabık), 12 tamamlanan dilim, SLICE_INCOMPLETE_OR_CHANGED, exhaustive_complete=false, full_coverage_verified=false; checkpoint bekleyen 2026-01-22..2026-03-16, 2026-03-17..2026-05-09, 2026-05-10..2026-12-11. Önceki 48796744605 GitHub terminal raporu tarihsel ayrı kanıttır; yeni çalışmaya eklenmez ve yeni MAIN tam kabulü sayılmaz. Codeberg API preflight PUBLIC_ENDPOINT_VERIFIED; arama 0 sayfa/0 kayıt HTTP_429, rate_limited_complete=false, full_coverage_verified=false. Madde 5 açık; 5/6 (1,2,3 filtreli kapsam,4 zorunlu API,6 önceki regresyon/defter kabulü). Nihai 6/6 yok. Yeni MAIN GitHub terminal kanıtı ve Codeberg doğrulanmış arama erişimi bekliyor. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.


## 2026-12-11 — Paket E OWNER kapsam kabulü ve artımlı sayfalama

OWNER, Codeberg doğrulanmış açık API erişimi ve kontrollü HTTP 429 duruşunu arama tam kapsamından ayrı kabul istisnası olarak onayladı. GitHub önceki 21 dilim/14291 kayıt/297 sayfa terminal kanıtı (run 48796744605, artifact 16529495352) korunur; yeni oluşturulma tarihleri ayrı artımlı pencere olarak doğrulanır, geçmiş kayıt sayısı yeni sonuçla körlemesine toplanmaz. GitLab run 48801369770, 8 sayfa/368 kayıt terminal kanıtı korunur. Codeberg public endpoint doğrulandı, arama 0/0 HTTP 429; tam arama kapsamı doğrulanmadı, OWNER kabul istisnası. Bu kapsam değişikliğiyle kapanış adayı 6/6; yeni kod CI ve MAIN artımlı kanıtı bekliyor. Tam arama kapsamı iddiası yoktur. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı; MPTS ve arşivler değişmedi.


## 2026-12-11 — Tek son repo/CI kapanış adayı, canlı ve harici kabul ayrımı

Paket E OWNER kapsam kabulü 6/6 KAPALI: MAIN 5f62f4dfadfb530827b5479ddfc87fe5e14697b1, run 48810064035, artifact 16535377039, ZIP SHA-256 641fb86c7c090f961c9b5cb0beb918f4630fec11e9aca02232968e859a134b59 doğrulandı; JSON doğrudan okundu. GitHub tarihsel 297 sayfa/14291 kayıt/21 dilim; 2026-12-12..2026-12-11 boş artımlı pencere, NO_NEW_CREATED_DATE_WINDOW, exhaustive_complete=true. GitLab 8/368 STABLE_TOTAL_MATCH. Codeberg PUBLIC_ENDPOINT_VERIFIED, HTTP_429, 0/0, rate_limited_graceful_complete=true, full_coverage_verified=false, OWNER istisnası. Paket A: aktif katalog erişimi tamam; Gitea/NotABug/SourceHut/Hugging Face READ_OR_DECODE_ERROR; GitLab Pages PUBLIC_PAGE_OBSERVED tanısı fakat asıl fixture başarısız; Forgejo METADATA_IDENTITY_OK tanısı ve SearXNG PUBLIC_INSTANCE_DIRECTORY_OBSERVED tanısı, onaylı instance bekliyor. Sabit güvenli tanılar ile tam API erişimi ayrıldı; yeni MAIN doğrulaması bekliyor. Bağımsız KKTC, Brave, Google CSE, YouTube harici/isteğe bağlı bekliyor. Paket B: arşivler ve karar hafızası MISSING_OR_UNVERIFIED_INPUT; salt okunur giriş teşhisi eklendi, anahtar/şifreli girdi olmadan kriptografik PASS yok. Paket C: 31/50 mevcut logo hash eşleşmesi, 19 doğrulanmamış, 0 değişmiş; kayıtlı yayıncı sayfasında logo bağlantısı doğrulama eklendi, bağımsız kanal kimliği bundan çıkarılmaz. 46/47/48/50/51 girdileri eksik; harici kasa kanıtı yok. Paket D Madde 6 OWNER Fiziksel TV Kontrolü Bekliyor: 18435 kayıt/16 kategori, 0 başlık uyuşmazlığı/0 bozuk kayıt; 75 farklı URL kimlik çakışma grubu, 17412 eksik kimlik, 2 belirsiz kayıt; 1000/2000/2500 yapısal readback geçti, gerçek AV ve cihaz import/favori açık. Repo/CI son aday; yeni CI ve canlı kanıt olmadan yüzde 100 teknik kabul yok. Playlist, keşif, yabancı müdahalesi, EPG, Madde 36 ve saatlik tarama kapalı, MPTS ve arşivler değişmedi.

## 2026-12-11 — Toplu Paket F giriş mutabakatı

#1301 MAIN `53be16477833e37e783edf83f79c9cf06d45eb9d` için Package A source setup receipts çalıştırması 48815683498 başarılı. Artifact 16539185965 (ZIP SHA-256 `f307d2555a95ad6a04026bbeddfce4fc9535d917a885d059f1080f3c4e04696e`) içindeki salt okunur arşiv ve karar raporunda iki şifreli arşiv, karar hafızası ve ilgili üç SHA-256 girdisi eksik. Çalıştırma başarısı kriptografik kabul sayılmaz. Üretim akışı ve karar makbuzu aynı doğrulayıcıyı kullanır. Keşif, playlist ve arşiv yazımı yapılmadı.


## 2026-12-11 — Öncelik 5+6 salt-okunur kabul adayı

#1309 MAIN 28e1ac8f3a854e1c102e910ef999483fba9f5933 sonrası izole şifreli arşiv çiftinin byte/digest ve özel izin readback kontrolü, İBO kimlik çakışması/kategori raporu ve değişiklik yapmayan favori planı kabul yardımcıları ile sentetik regresyonlar eklendi. CI ve gerçek şifreli girdiler, bağımsız depolama ve fiziksel İBO kategori/favori kanıtı bekliyor. Üretim kabulü yok; yabancı, EPG, playlist, MPTS, gerçek arşiv yazımı ve kilitli 7–15 işlemleri kapalı.


## 2026-12-11 — Öncelik 7–9 gerçek MAIN salt-okunur tarama kanıtı (KISMİ)

RUN 48882538916, artifact 16574595156, MAIN 0eeb76dc607feb5bec5f412165d059422be4e5cd, ZIP SHA-256 066eb848e65d6a8c341c16d8ecb4c91af2aedba2c1ae668ce6675c75c3ab85d7 doğrulandı; JSON doğrudan okundu. İş akışı ve değişmezlik kontrolü PASS; üretim kabulü değil. 2116 hedef kaydın 659'u (274 ana kategori, 385 YEDEKLER), 389 benzersiz URL tarandı; 1456 metadata doğrulanamadığı, 1 TV dışı/korumalı olduğu için atlandı. İki örnekte görüntü+ses 108 URL/266 kayıt; ikisinde de görüntü/ses yok 277/386; yalnız görüntü 3/6; yalnız ses 0/0; değişken 1/1. Kalıcı kırık kanıtı yok. İlk ölçülebilen örneğe göre URL başına SD 9, HD 54, FHD 49, ölçülemedi 277; FPS 25:89, 50:10, 30:7, 23.976:2, 29.97:2, 24:1, anormal 0.02:1. Türkçe konuşma gözlenen URL 0; ASR TypeError core.py:479 217 track, diğer SAMPLE_ERROR 2, AUDIO_UNAVAILABLE 229. Dil kabulü yok. Öncelik: ASR hatasını düzelt, güvenilir Türk kanal kimliği eksiklerini salt-okunur incele, eksik kapsama ve gerçek kararlılık kanıtına devam et. Playlist, yabancı kanallar, EPG, MPTS, gerçek arşivler, yeni kanal ekleme, Madde 36 ve saatlik tarama kilitleri korunuyor.


## 2026-12-11 — Öncelik 7–9 geniş kapsam MAIN canlı tarama (KISMİ KABUL)

RUN 48886744473, artifact 16576441502, MAIN c83862ab048757ce0252e67325ffb291daa6809a; ZIP SHA-256 3f1e1820b8e8566d1c68d0685e7ca248ca8d047520e5a0f66d87cfe73f117a7b doğrulandı, JSON doğrudan okundu. İş akışı, değişmezlik ve artifact yükleme PASS. 2116 hedef kaydın 2115'i (%99,95; 791 ana kategori, 1324 YEDEKLER), 1267 benzersiz URL tarandı; 1 TV dışı/korumalı kayıt ve 16319 kapsam dışı kayıt atlandı. 1456 kaydın hedef kimliği metadata üzerinden doğrulanmadı; kategori üyeliği dil/kimlik kanıtı değildir. İki örnekte görüntü+ses 490 URL/1025 kayıt; ikisinde de görüntü/ses yok 759/1040; yalnız görüntü 6/10; yalnız ses 0/0; değişken 12/40. Ana kategori: 493 çalışıyor, 271 tam AV başarısız, 27 kararsız; YEDEKLER: 532/779/13. Kalıcı kırık kanıtı yok. İlk ölçülebilen URL örneğinin yüksekliğine göre SD 85 (<720), HD 197 (720–1079), FHD 226 (1080–2159), ölçülemedi 759. FPS: 25:402, 30:34, 50:31, 29.97:16, 24:10, 15:6, 60:3, 59.94:2, 23.976:2, anormal 0.02:2. ASR TypeError 0, yeni ValueError 992 track (spoken_language_sample_review.py:29), AUDIO_UNAVAILABLE 1016 track; Türkçe konuşma gözlenen URL 0, dil kabulü yok. Öncelik: gerçek FFmpeg WAV pipe başlık/PCM uzunluk uyumluluğunu incele, ASR hatasını gerçek yerel fixture ve regresyonla düzelt, dil/kimlik ve süreklilik kanıtını tamamla. Üretim kabulü yok; playlist yazımı, yeni kanal ekleme, yabancı kanallar, EPG, MPTS, gerçek arşiv yazımı, Madde 36 ve saatlik tarama kilitleri korunuyor.


## Öncelik 7–9 — MAIN canlı ASR düzeltme kanıtı (RUN 48895172838)

Artifact 16584975068, MAIN 6a383a4674aea248cba40ef520ff4215b81e7cca, ZIP SHA-256 4c1bda737c295b1536b6da60256ce38f4a6c0fdf89f0846f5eab1f2e4d329999 doğrulandı; gerçek JSON okundu. İş akışı, değişmezlik ve artifact yükleme PASS. 2116 hedef kaydın 2115'i, 1267 benzersiz URL tarandı; 1 TV dışı/korumalı ve 16319 kapsam dışı kayıt atlandı. İki örnekte görüntü+ses 506 URL/1064 kayıt; ikisinde de görüntü/ses yok 749/1022; yalnız görüntü 6/10; yalnız ses 0/0; değişken 6/19. Ana kategori 791 kayıt (517 çalışıyor, 263 başarısız, 11 kararsız); YEDEKLER 1324 (547/769/8); başarısız kategori toplamı sessiz kayıtları da içerir. Kalıcı kırık kanıtı yok. İlk ölçülebilen URL örneğinin yüksekliğine göre SD 88, HD 203, FHD 227, ölçülemedi 749; FPS 25:406, 50:36, 30:34, 29.97:16, 24:12, 15:6, 60:3, 59.94:3, anormal 0.02:2. ASR TypeError 0, ValueError 0 (önceki 992), model sonuç izi 1017, AUDIO_UNAVAILABLE 1043. Türkçe konuşma en az bir örnekte 273 URL/650 kayıt; iki örnekte 192/481. Bunlar model gözlemi, kesin dil veya yayıncı kimliği kabulü değil. 1456 kaydın metadata hedef kimliği doğrulanmadı. Kalan: kimlik/konuşma bağımsız doğrulaması, 1022 AV başarısız + 10 sessiz + 19 kararsız kayıt sürekliliği, iki anormal FPS ölçümü; nihai üretim kabulü yok. Playlist, yeni kanal ekleme, yabancı kanallar, EPG, MPTS, gerçek arşiv yazımı, Madde 36 ve saatlik tarama kilitleri korunuyor.

Paket A kayıt karşılaştırması (RUN 48895172838). Önceki 1.040 başarısız kayıttan 20’sinde iki denemede de görüntü ve ses geldi, 1’i değişken, 1.019’u yine görüntüsüz ve sessiz. Önceki 40 değişken kayıttan 32’sinde iki denemede de görüntü ve ses geldi, 8’i değişken. Yalnız görüntülü 10 kayıt aynı durumda. Hedef kimliği açık 1.456 kaydın 172 tanesi tek hedef katalog kaydıyla eşleşti. Yayıncı doğrulaması açık. Kanıt dosyası v2/reports/package-a-live-comparison-20261212.json

### Paket B: 12 Aralık MAIN erişim kanıtı (#1319)

[48906606593 koşusu / 16585698754 artifact](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/48906606593/artifacts/16585698754), commit `556c537f`, ZIP SHA-256 `efce81f126f92f19e11381b72bbb2ba11da0e1c80fdb638f3e70a96ce058a906` ile doğrulandı. Hugging Face sabit kurulum kontrolü `SETUP_FIXTURE_OK`. Gitea ve GitLab Pages’in kamu tanısı olumlu, asıl erişim doğrulanmadı. Forgejo ve SearXNG için onaylı sunucu bekliyor. NotABug ve SourceHut `TRANSPORT_FAILED`; yanıt veya erişim kabulü yok. Beş kamu tanısı olumlu, bu tam API ya da dağıtım yetkisi kanıtı değildir. Arşiv ve kalıcı karar hafızası girdileri bu koşuda doğrulanmadı. Paket B açık; playlist, arşiv, keşif, EPG, MPTS ve saatlik tarama değiştirilmedi.

### Paket A: üçüncü yayın denetimi ve temizlik sonrası yeniden inceleme

[48902170317 / artifact 16587009400](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/48902170317/artifacts/16587009400) ZIP SHA-256 `6acee038eedd56bcaa2e40b17039e680f5074ebf8c0e5b763cee540d7f52f5b8` doğrulandı. 2.115 aynı kayıt, temizlik öncesi `d306fec4…` playlisti. 1.057 kalite/çözünürlük/FPS ve 326 paket-bitrate ölçümü; 13 siyah ekran, 23 donma, 56 sessizlik gözlemi (örtüşebilir). 630 Türkçe konuşma ipucu; bağımsız Türkçe altyazı ve yayıncı/logo eşleşmesi doğrulanmadı. 314 yalnız katalog eşleşmesi; 1.801 eşleşme doğrulanmadı. ASR ValueError/TypeError gözlenmedi. Sürekli çalışırlık kabulü yok.

İlk iki örnekte görüntü ve ses vermeyip #1321 yedeğine alınan 257 ana kategori kaydından 4’ünde üçüncü koşunun iki örneğinde de görüntü ve ses var: TRT EBA 720P HD (458) ve TRT GENÇ 1440P QHD (459, 460, 656). Kalan 253 kayıtta üç koşuda da görüntü ve ses görülmedi; kalıcı bozukluk sonucu çıkarılmaz. Yayına dönen dört kayıt inceleme adayıdır, otomatik geri eklenmedi. BEYAZ TV 2 yedeği iki örnekte çalıştı, TV8.5 2 yedeği değişken. Bu kanıt #1321 sonrası `765261f9…` playlistin canlı kabulü değildir; Paket A açık, playlist ve arşiv bu PR’da değişmedi.


## 12 Aralık 2026 — OWNER Paket 4 (4.1–4.6) gerçek kabul girdi denetimi

MAIN `6896700526752e58906062712fe023422b4dad9b` temelinde salt okunur GitHub ve Drive envanteri incelendi. Paket F artefaktı 16539185965 süresi dolmamış; kayıtlı archive/decision durumu MISSING_OR_UNVERIFIED_INPUT. Bilinen Drive klasöründe altı dosya görüldü; hedefli ad araması DELETED_BROKEN, DEDUP veya yetkili Fernet kasasını tanımlamadı. Bu arama yokluğun kesin kanıtı değildir. 4.1–4.3 ve 4.6 gerçek girdi/bağımsız kopya/anahtar kanıtı bekliyor; 4.4–4.5 yalnız tarihsel kısmi kanıt, güncel kabul açık. Yeni restore veya çevrimdışı test yapılmadı; gerçek arşiv, playlist, yeni kanal, yabancı kanal, EPG, MPTS, madde 36 ve saatlik otomasyon değişmedi. Önceki görev durumları korunur. Kanıt: `v2/reports/owner-package4-input-audit-20261212.json`. Gerçek girdiler ve bağımsız doğrulama sağlanmadan paket kapatılmaz.


## 12 Aralık 2026 — OWNER Paket 1 / #1326 sonrası kanıt mutabakatı

#1326 MAIN merge `2f0196f45a19e71147f07b4fbb65fa5471856127`; PR head `927e7d8b34cde0ec2e7cf7bef71a7613bbc36ccf`, Offline CI 48914518754 ve Production Security Gate 48914518802 SUCCESS. 18.180 → 18.157 kayıt; 23 birebir aynı kategori kopyası ayrı `archive/snapshots/dedup_20261212_23/` yedeğine alındı, 22 parça. Playlist SHA-256 `f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf`. Bu fiziksel değişiklik kabulü, güncel revizyonun canlı AV kabulü değildir.

Tarihsel RUN 48886744473 / 48895172838: 2.115 eşleşen kayıt, 1.012 iki koşuda da iki örnekte AV; ikinci koşuda 10 yalnız görüntülü, 19 değişken, 1.022 iki örnekte AV yok; 650 Türkçe konuşma ipucu (481 iki örnekte), 172 yalnız katalog eşleşmesi. RUN 48902170317: 13 siyah ekran, 23 donma, 56 sessizlik gözlemi, 630 Türkçe konuşma ipucu, 314 yalnız katalog eşleşmesi, 1.801 doğrulanmamış eşleşme; bağımsız altyazı/yayıncı/logo ve süreklilik kabulü yok. Önceki konumlar güncel revizyona doğrudan uygulanmaz; kalan sayı güncel kayıt hash eşleştirmesi olmadan kesinleştirilmez. TRT EBA ve TRT GENÇ dört tarihsel kayıt geri dönme adayı, TV8.5 2 değişken; otomatik geri ekleme veya değişim yok. Paket 1 açık: güncel revizyona bağlı canlı AV, Türkçe ses/altyazı, süreklilik, yayıncı/kimlik/logo ve ölçüm kabulü bekliyor. Yeni tarama veya playlist yazımı yapılmadı; yabancı kanallar, EPG, MPTS, eski arşivler, Madde 36 ve saatlik otomasyon kilitli.


## 2026-12-12 — Paket 2 salt okunur karar kuralı (kısmi)

Mevcut MAIN görev defterindeki RUN 48886744473 / 48895172838 karşılaştırması ve üçüncü RUN 48902170317 (#1322) kayıtları esas alındı; ZIP yeniden indirilmedi. Üçüncü koşuda 13 siyah ekran, 23 donma, 56 sessizlik gözlemi (örtüşebilir), 1057 kalite/çözünürlük/FPS ve 326 paket-bitrate ölçümü, 630 Türkçe konuşma ipucu, 314 katalog eşleşmesi ve 1801 doğrulanmamış eşleşme kayıtlı. Bağımsız Türkçe altyazı ve yayıncı/logo kabulü eksik. Yeni decide_package2 kuralı aday seviyesinde kusurları dışlar; açık kapsam, bağımsız kimlik/logo, ses/altyazı durumu, iki temiz örnek ve ölçülen çözünürlük/bitrate/FPS gerektirir. Testler eklendi, çalıştırılmadı. Gerçek kayıt bazlı sıralama ve canlı kabul açık; playlist, yabancı kanallar, EPG, MPTS, arşivler, Madde 36 ve saatlik otomasyon değişmedi.


### 2026-12-12 — Paket 2: kayıtlı örneklerden kalite kararı (kısmi)

48886744473, 48895172838 ve 48902170317 koşularının SHA-256 doğrulanmış ZIP'leri aynı temizlik öncesi 2.115 kayda bağlandı. Siyah ekran, donma veya sessizlik görülen 71 kayıt sıralamadan çıktı; 13/23/56 gözlemi örtüşüyor. İki tam, temiz ve farklı ölçüm örneği bulunmadığı için 965 kayıt kalite sıralamasına girmedi; 1.079 kaydın son koşu görüntü/ses kabulü yok. 630 Türkçe konuşma ipucu; bağımsız Türkçe altyazı, yayıncı kimliği ve logo eşleşmesi doğrulanmadı. Seçim ve üretim kabulü yok. Kanıt: `v2/reports/package2-sample-review-20261212.json`. Yeni tarama ve playlist değişikliği yapılmadı.


### 2026-12-12 — Paket 3: kaynak kurulum hata kanıtı (çevrimdışı, kısmi)

`4cdc4de5`: Sabit kaynak kontrolündeki DNS, TLS, zaman aşımı, HTTP ve yanıt doğrulama nedenleri kamu tanısından ayrı kaydediliyor. Kamu yanıtı yetkili API erişimi veya yayın dağıtım yetkisi sayılmıyor. 51 ilgili çevrimdışı test geçti. Gitea ve GitLab Pages asıl erişimi, NotABug ve SourceHut erişimi, Forgejo ve SearXNG onaylı sunucusu ve GitLab Snippets yetkili erişimi açık. Hugging Face için önceki sabit kurulum kanıtı geçerli; tam API kabulü değil. Yeni canlı kanal taraması, playlist veya arşiv yazımı yapılmadı.

## 2026-12-12 — Paket 6 teknik aday

Taban 6896700526752e58906062712fe023422b4dad9b. #693 belirsiz metadata yanlış kimlik çakışması kanıtı engellendi; virgüllü EXTINF ayrıştırma düzeltildi; fiziksel playlist/parts sayım doğrulaması ve üç AV-kanıt bağlı paket için bellekte hazırlama eklendi. Regresyonlar Makefile zincirinde; CI bekliyor. #1320 tekrar edilmedi. Eksik gerçek kimlik kanıtı, fiziksel metadata yazımı, gerçek AV girdileri ve OWNER cihaz testi açık. Playlist, yabancı kanallar, arşivler, MPTS, EPG, Madde 36 ve saatlik tarama kilitli; üretim kabulü yok.

### 2026-12-12 — Paket 6: güncel MAIN salt okunur İBO kanıtı
`f7993359` için 18,157 kayıt ve 22 SHA-256 bağlı parça byte olarak eşleşti; 16 kategori, 11 sayaç etiketi farkı, 0 bozuk kayıt. 1.000, 2.000 ve 2.500 önekleri yapısal olarak doğrulandı; gerçek görüntü/ses ve cihaz içe aktarımı doğrulanmadı. Kanıt: `v2/reports/package6-ibo-readback-20261212.json`. Playlist, arşiv ve OWNER kilitleri değişmedi.

## 12 Aralık 2026 — OWNER Paket 5 (5.1–5.5) izole kabul

Geçici sentetik dosyada kanal ekleme/düzenleme/silme, taşıma/kopyalama, kategori oluşturma/sıralama, gizleme/kaldırma/kayıpsız geri yükleme ve sohbet komutundan SHA bağlı fiziksel öneriye zincir testleri eklendi. Mevcut Offline CI test modülüne dahil edildi. CI henüz doğrulanmadı; gerçek üretim kabulü iddia edilmez. Gerçek playlist, arşiv, yabancı kanallar, EPG, MPTS, Madde 36 ve saatlik otomasyon değişmez. Paket 5 açık; PR/merge yok.

Paket 5 taşıma/kopyalama fixture düzeltmesi: 8d661e2c için GitHub 48916599541 PASS. İzin kuralları değişmedi; izole test sonucu üretim kabulü değildir.


## 12 Aralık 2026 — Paket 1 güncel canlı örnek kanıtı (#1331)

[RUN 48957443497 / artifact 16611187128](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/48957443497/artifacts/16611187128) SUCCESS, MAIN `df488cefb560134aed279bf7ff65c5f96c5dc856`. ZIP bytes SHA-256 `f015421241677d3ad498606e6596e6263bc1676f9818813e6df7c386df85ded8` GitHub digest ile eşleşti; JSON playlist SHA-256 `f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf` güncel manifest ile eşleşti. 18.157 toplam kayıttan 1.837 kapsam içi kayıt / 1.263 URL; 1 TV dışı veya korumalı, 16.319 kapsam dışı. Ana 513 (470 iki örnekte çalışıyor, 25 değişken, 18 örneklerde çalışmadı); YEDEKLER 1.324 (537/15/772). Toplam 1.007 çalışır örnek, 40 değişken, 790 örnek başarısız; kalıcı bozukluk kanıtı değil. 12 yalnız görüntülü deneme (kayıt sayısı değil). 1.057 çözünürlük/FPS ve 340 paket bitrate ölçümü; 611 Türkçe konuşma model ipucu (390 iki örnekte); bağımsız Türkçe ses/altyazı kabulü 0. 3 siyah ekran, 18 donma, 37 sessizlik gözlemi (örtüşebilir); tam medya örneği 0, süreklilik doğrulanmadı. 282 yalnız katalog eşleşmesi, 1.555 eşleşme doğrulanmadı; yayıncı kimliği kabulü yok. Metadata hedefi doğrulanmamış 1.265 kayıt. Paket 1 güncel örnek kanıtı kayıt altına alındı, nihai yayın kabulü açık. Playlist değişmedi; keşif, yabancı kanallar, EPG, MPTS, eski arşivler, Madde 36 ve saatlik otomasyon kilitli. Otomatik taşıma/silme/ekleme yok.


## 12 Aralık 2026 — Paket 2 güncel canlı kabul kanıtı (KISMİ)

#1331 MAIN df488cefb560134aed279bf7ff65c5f96c5dc856, RUN 48957443497 PASS, artifact 16611187128 ZIP SHA-256 f015421241677d3ad498606e6596e6263bc1676f9818813e6df7c386df85ded8 doğrulandı; JSON doğrudan okundu. Playlist f76355dd…: 1.837 kayıt, 1.263 URL. Ana kategori 513 (470 çalışıyor, 25 değişken, 18 örneklerde çalışmıyor); YEDEKLER 1.324 (537/15/772). 611 Türkçe konuşma ipucu; bağımsız altyazı ve yayıncı kimliği 0, 282 katalog eşleşmesi ve 1.555 doğrulanmamış katalog eşleşmesi. 1.057 çözünürlük/FPS ve 340 paket-bitrate ölçümü. 3 siyah ekran, 18 donma, 37 sessizlik gözlemi; örtüşme nedeniyle 51 farklı kusurlu kayıt. Salt okunur örnek kararları: 51 kusur, 830 AV teyitsiz, 956 yetersiz kalite, 0 ölçülebilir aday (iki tam örnek yok). Kesin en iyi alternatif, sürekli yayın, bağımsız dil/kimlik/logo ve üretim kabulü açık. Bu rapor kalıcı bozukluk veya silme yetkisi değildir. Playlist, yabancı kanallar, EPG, MPTS, eski arşivler, Madde 36 ve saatlik otomasyon değiştirilmedi. Kanıt: v2/reports/package2-current-live-receipt-48957443497.json.


## 12 Aralık 2026 — OWNER Paket 8.1 salt okunur hazırlık

Taban MAIN `6e7c51db499cc72dec0d814b65aca0b1c16ff21c`. `v2/test_package8_1_prep.py` mevcut ortak kuralları sentetik ülke/diaspora, KKTC filtresi, ana liste/YEDEKLER/iki arşiv hash engeli, tekil aday ve alternatif, bağımsız yayıncı yetkisi ve harici API/instance ayrımı ile sınar. Ağ bağlantısı ve DNS testte engellenir; gerçek arşivler okunmaz. Makefile çevrimdışı test zincirine eklendi. CI henüz doğrulanmadı; gerçek keşif, yayın ve üretim kabulü yok. Fiziksel ekleme, yabancı kanallar, EPG, MPTS, arşivler, Madde 36 ve saatlik otomasyon kilitli; diğer paket durumları korunur.


## 12 Aralık 2026 — OWNER Paket 4 teknik kapanış adayı

Taban MAIN `07d145074783c0704e44065963de350de1d188cd`. #1324 izole 4.1–4.6 teknik kapsamı korunur; önceki PR için Offline CI 48913618278 ve Production Security Gate 48913618256 SUCCESS. Yeni odak testi tarihsel makbuzdaki 28.844 satır ölçeğinde SENTETİK ret kayıtlarını şifreli uzlaştırma, güncel ortak motor, normalleştirilmiş URL engeli ve checkpoint replay üzerinden sınar; gerçek 28.844 kayıt veya olumlu kararlar doğrulanmış sayılmaz. Yeni PR zorunlu kontrolleri bekleniyor. Üretim DELETED_BROKEN, DEDUP, özel kasa, güncel karar ledger ve bağımsız S3/Drive restore anahtar/girdi kabulü açık; 49 askıda. Gerçek arşivler, playlist ve bütün OWNER kilitleri korunur.


## 2026-12-12 — Paket 2 üç artifact karşılaştırması (KISMİ)

16576441502, 16611187128 ve 16614047346 ZIP SHA-256 doğrulandı. 1.833 ortak URL/kayıt anahtarının 27'si birden çok satırla eşleşti ve değerlendirme dışı kaldı. Benzersiz eşleşmelerin 937'si (470 URL) ilk iki örneklemede çalıştı. Aynı playlist SHA-256 ve kayıt konumuyla eşleştirilen 956 kayıtlık hedefli tekrar testinde, bu 937 kaydın 454'ü (212 URL) ölçülebilir aday oldu; 103 kusur gözlemi, 252 görüntü/ses doğrulanamadı, 77 ölçüm yetersiz. Kalan 51 kayıt hedefli taramada yoktu. Ölçülebilir adayların hiçbirinde bağımsız yayıncı kimliği doğrulanmadı; birincil yayın seçilmedi. 52 katalog logo/kimlik adayı fiziksel olarak uygulanmadı. Kanıt: `v2/reports/package2-two-artifact-final-review.json`; yeniden üretim: `v2/package2_two_artifact_review.py`. Yeni tarama veya playlist/arşiv/EPG/MPTS/yabancı kanal/saatlik otomasyon değişikliği yok. Paket 2 açık.

## 12 Aralık 2026 — OWNER Paket 1 fiziksel değişiklik olmadan denetim kapanışı

OWNER kararı: ek fiziksel silme yapılmadan Paket 1 mükerrer denetim kapsamı kapatılır; nihai canlı yayın/ürün kabulü açık kalır. Taban MAIN `fdf698d5b0a7d0b51ffc4fccff3485c8dc11e59a`. RUN 48957443497 / artifact 16611187128 ZIP SHA-256 `f015421241677d3ad498606e6596e6263bc1676f9818813e6df7c386df85ded8` ile yeniden doğrulandı: aynı kategori içinde 85 URL grubu / 190 kayıt. 64 grup kategoriler arası URL ile çakışıyor, 21 grup çakışmıyor. Çakışmayan 21 grubun 5’inde tüm satırlarda Türk metadata işareti var; bağımsız doğrulanmış yayıncı kimliği 0. 236 kategoriler arası ortak URL ve kimliği belirsiz kayıtlar korundu. Ana playlist ile 22 parçanın birleştirilmiş içeriği bayt düzeyinde aynı: 18.157 kayıt, SHA-256 `f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf`. Taban Offline CI 48983023414 ve Production Security Gate 48983023439 PASS; yeni PR kontrolleri beklenir. Silme/taşıma/onarım 0, yeni canlı tarama yok. TRT EBA/TRT GENÇ ve TV8.5 2 kesin onarım kabulü, canlı süreklilik ve kimlik doğrulaması açık. Yabancı kanallar, keşif, EPG, MPTS, eski arşivler, Madde 36 ve saatlik otomasyon kilitleri korundu.


1–10 teknik mutabakatı. Paket 2 raporu 27 belirsiz anahtarın eski 52 ve güncel 31 kayıt sırasını ayrı tutuyor. İLKE TV (996) ve LALEGÜL TV (1160) için yayıncının oynatıcısı ile mevcut kaydın HTTPS yayın adresi eşleşti. Bu iki kayıt 52 boş logo adayının dışında. Fiziksel güncelleme yok. 52 aday ve aynı kanalın alternatifleri arasında nihai seçim açık. Paket 3 kayıtlı girişlerin ortak filtre/karar/checkpoint regresyonu, Paket 4 sentetik 28.844 kayıt ve Paket 5 izole OWNER zinciri için mevcut 49 test geçti. Gerçek arşiv girdisiyle mutabakat, fiziksel OWNER işlemi ve dağıtım yetkisi ayrıca açık. Kanıt: v2/reports/package2-two-artifact-final-review.json.

## 12 Aralık 2026 — OWNER Paket 7 teknik kapanış adayı

Taban MAIN `3d2dd0172860f61217cbb58204e1e868bdf499cc` (Paket 1 #1339 dahil). Gerçek checkout üzerinde ana playlist, bayt düzeyinde doğrulanan 22 parçayla aynı: 18.157 kayıt, SHA-256 `f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf`. Mevcut izole kesinti/toparlanma ve güvenli sınır testleri yeniden yazılmadan güncel taban üzerinde ilgili 21 test geçti. Taban Production Security Gate 48988246050 PASS; Offline CI 48988246061 ve kaynak kontrolleri 48988246054 ayrı iş akışlarıdır. Bu dalın yeni CI sonucu ve üretim kabulü açık. Playlist, arşivler, yabancı kanallar, EPG, MPTS, Madde 36 ve saatlik otomasyon kilitleri korundu; 1. Bölüm kapanışı veya fiziksel cihaz kabulü yapılmadı.

## 12 Aralık 2026 — 1–10 güncel teknik kanıt mutabakatı

Taban MAIN `7ff95474f4b06218c39241c528ca5ff43e6b9e8b`. #1341 ve #1342 birleşmiş; her iki PR için Offline CI ve Production Security Gate SUCCESS (sırasıyla 48994354804/48994354782 ve 48996107049/48996107030). 1: 27 belirsiz ortak anahtarın eski/güncel konumları ayrı raporlanır, fiziksel tekilleştirme yapılmaz. 2–3: İLKE TV (996) ve LALEGÜL TV (1160) için yayıncı ve kayıt bazlı ölçüm eşleşmesi `v2/reports/package2-publisher-quality-join-20261212.json` ile kayıtlı; 52 katalog logo adayı bağımsız logo kanıtı olmadan bekler, nihai alternatif seçimi ve dağıtım yetkisi açık. 4–6: #1338 ve #1341 kayıtlı ortak giriş, filtre, karar ve checkpoint çevrimdışı regresyonu; tüm harici sağlayıcı ve gerçek üretim kabulü açık. 7: #1336 sentetik 28.844 kayıt ölçekli entegrasyon, gerçek tarihsel kayıtlar doğrulanmadı. 8–10: #1330 ve #1341 izole OWNER metadata, kategori geri yükleme ve SHA bağlı öneri zinciri; gerçek sohbetten fiziksel üretim kabulü açık. Mevcut testler yeniden yazılmadı; yeni canlı tarama veya playlist/arşiv/EPG/MPTS/yabancı kanal/Madde 36/saatlik otomasyon değişikliği yok. Bu kayıt teknik kanıt mutabakatıdır, tüm 1–10 üretim kapanışı değildir.

## 12 Aralık 2026 — Paket 5 OWNER CLI çevrimdışı doğrulaması

Taban MAIN `7ff95474f4b06218c39241c528ca5ff43e6b9e8b`. Mevcut OWNER testleri tekrar yazılmadı. Yeni çevrimdışı test, komut ve kanıt dosyalarından gerçek CLI girişini çalıştırır: eski playlist özeti çıktı üretmeden reddedilir, doğru özet izole ve doğrulanabilir değişiklik önerisi üretir, GitHub yazma çağrısı yapılmaz. Yerel güvenlik ön kontrolünün çağrısı bu testte izole; gerçek güvenlik kapısı ayrı mevcut testte sınanır. İlgili 29 test geçti. Gerçek OWNER yayınlama ve cihaz kabulü açık; playlist ve arşivler değişmedi.


## 12 Aralık 2026 — OWNER 11–18 teknik kapsam ve 11 kategori sayaç düzeltmesi

Taban MAIN `99bc0238a77d4bb88ad62ea7a7f5843dc44b493b` (#1344 dahil); kaynak SHA-256 `f76355dd1845727075cec37778435f39478708ea672481d9c1668e6e50c731cf`, sonuç SHA-256 `be21b125a93607864255ddacbb6b91bcdf74c86aa453431822f43d81c9d8272c`. OWNER emriyle yalnız 11 aktif kategori başlık sayacı düzeltildi: ⭐ FAVORİLER (65) → ⭐ FAVORİLER (39); ⭐ FAVORİLER 1 (60) → ⭐ FAVORİLER 1 (38); 🇹🇷 ULUSAL-HEPSİ (390) → 🇹🇷 ULUSAL-HEPSİ (254); 🎬 SİNEMA (5) → 🎬 SİNEMA (3); 📺 HABER (83) → 📺 HABER (51); ⚽️ SPOR (23) → ⚽️ SPOR (15); 🌍 BELGESEL (10) → 🌍 BELGESEL (5); 🧸 ÇOCUK (22) → 🧸 ÇOCUK (17); 🎧 MÜZİK (38) → 🎧 MÜZİK (30); 📍 YEREL (72) → 📍 YEREL (45); 🕌 DİNİ (22) → 🕌 DİNİ (15). 18.157 kayıt ve 22 parça korunur; 512 kayıt başlığında yalnız group-title sayacı değişir, diğer 11 parça bayt düzeyinde korunur. Kanıt: `v2/reports/items-11-18-category-correction-20261212.json`. 12–14: 75 genel kimlik çakışma grubu, iki belirsiz metadata kaydı ve 17.325 genel eksik kimlik önceki salt okunur rapor kapsamındadır; bağımsız Türk kimlik kanıtı olmadan hiçbir tvg-id değişmez. 15: #1340 izole toparlanma, 16: mevcut HLS/DASH/FFmpeg çevrimdışı güvenlik testleri (önceki MAIN Offline CI 48997374530 ve PSG 48997374521 PASS; tüm canlı çağrı kabulü ayrı açık), 17: üç defter mutabakatı, 18: #1335 salt okunur 8.1 hazırlığı (CI 48973566896, PSG 48973566909 PASS). Yeni PR kontrolleri beklenir. Yabancı kanallar, arşivler, EPG, MPTS, Madde 36 ve saatlik otomasyon kilitli; fiziksel İBO kabulü OWNER'a aittir. Bu kayıt 12–14 veya gerçek üretim kabulünü kapatmaz.


## 12 Aralık 2026 — OWNER tamamlama emri (güncel yetki, PR #1346)

OWNER 63–89 arasındaki 27 görevin idari kilidini kaldırdı; tamamı sırayla yürütülmek üzere açık ve yeniden yetkilidir. Gerçek keşif ve yetkili fiziksel ekleme, MPTS, gerçek arşiv/Drive/S3 geri yükleme, OWNER yönetimi, Madde 36 ve saatlik otomasyon (37/87) yeniden kapsamda. EPG/XMLTV ve EPG amaçlı TVG-ID kesinlikle kapalı. Eski Madsc TV kapsam dışı. Yetkisiz yayın dağıtımı, arşiv URL engelleri ve veri koruma kuralları değişmez. Yeni yürütme yetkisi önceki idari kilit kararlarının yerine geçer; tarihsel kurulum planı ve kanıt statüleri korunur. Güncel 27 görev statüsü `owner_full_completion_authorization_20261212` kaydında pending; yetki manifesti `v2/tasks/OWNER_FULL_COMPLETION_AUTHORIZATION_20261212.json`. Çalıştırma bayrakları güvenlik ön koşulları sağlanana kadar fail-closed; bu commit gerçek keşif, otomasyon veya üretim kabulü başlatmaz. #1346 sayaç düzeltmeleri ve SHA bağlı `v2/ibo_authorized_change.json` aynen korunur. İki zorunlu exact-head CI kapısı PASS olmadan merge yok.


## 12 Aralık 2026 — Wave 1 teknik hazırlık

MPTS seçili program ölçümü ve SHA bağlı arşiv ön kontrolü ile 60 dakikalık otomasyon ön kontrolü `d5ac4ef905f0127b29c0844ed42b83ae4500b617` commitinde hazırlandı; gerçek üretim kabulü ve cron kapalı. Aktif Türk kapsamı için bağımsız kanıta bağlı ana kimlik korunarak -alt2/-alt3 alternatif öneri kontrolü eklendi; fiziksel kimlik değişikliği ve cihaz kabulü yok. Tarihsel 28.844 karar kaydı referansı: `v2/reports/decision-memory-20261127-index.json`, run 46060758978, artifact 15228706985, ZIP SHA-256 ef54521aa1d55079eef9111c521a846113cf9d346ef461448b6defbdd41b8031. Güncel gerçek motor aktarımı ve iki üretim arşiv girdisi doğrulanmadı. EPG/XMLTV kapalı; yabancı kayıtlar değişmedi. Yeni testler PR kabulü bekliyor.


## Wave 2 — karar girdisi çalışma zamanı ön kabulü (12 Aralık 2026)

Mevcut MAIN salt okunur Package A/B makbuz akışına gerçek şifreli karar girdisinin izole çalışma zamanı okuyucusu ile birebir kontrolü eklendi. Tarihsel 28.844 kayıt referansı ve artifact 15228706985 saklıdır; tarihsel formatın güncel ret defterine aktarımı kanıtlanmadı. DELETED_BROKEN / DEDUP gerçek girdileri ve bağımsız dağıtım hakları bekliyor; kaynak erişimi izin değildir. S3/Google Drive kurtarma anahtarları ayrı açık iş. Keşif, yayınlama, cron, EPG/XMLTV başlatılmadı; playlist ve yabancı arşiv değişmedi.


## 12 Aralık 2026 — Tarihsel karar aktarımı

`v2/decision_memory_migrator.py` tarihsel SHA bağlı tarama ve gözlem girdilerini kayıpsız şifreli saklar, yalnızca mevcut yetkili REJECT kararlarının normalize edilmiş eşlerini deterministik çalışma zamanı şemasına aktarır. Başarısız AV örneği kalıcı ret değildir; olumlu gözlem güncel AV veya dağıtım izni değildir. 28.844 gerçek kayıt için artifact 15228706985 ve güncel şifreli ret defteri/anahtar gereklidir; gerçek aktarım yapılmadı. İzole fixture testi eklendi. EPG/XMLTV, playlist, yabancı kanallar ve arşivler değişmedi.

## 12 Aralık 2026 — Artifact 15228706985 doğrulaması

GitHub ZIP fiziksel olarak indirildi (22035701 bayt); ZIP, before.enc, ibo-scan-progress.enc ve fresh-observations.zip.enc SHA-256 değerleri sabit MAIN referansıyla eşleşti. Kanıt: `v2/reports/artifact-15228706985-verification.json`. İzole çalışma ortamında anahtar bulunmadı; 28.844 satır tarihsel referanstır, gerçek aktarım yapılmadı. Paket 8 mevcut OWNER dağıtım yetkisi defterine fail-closed yapılandırma ile bağlı; açık kaynak katalog lisansı yayın dağıtım izni değildir. Gerçek yetki kayıtları doğrulanmadı, yeni yetki verilmedi. EPG/XMLTV, yabancı kanallar, arşivler, playlist ve otomasyon değişmedi; canlı keşif başlatılmadı.

## 12 Aralık 2026 — OWNER Paket 8 tek seferlik keşif

OWNER onayı yalnız Paket 8’in tek seferlik makbuzuna bağlı; genel kanal araması ve ikinci bölüm bayrakları kapalı kalır. MAIN push ve iş akışı dosyası değişikliği ile sınırlı, zamanlamasız, salt okunur keşif; iki arşiv, güncel kalıcı ret defteri, bağımsız kaynak kanıtı ve dağıtım yetkisi doğrulanmadan çalışmaz. Dört kapsamda en fazla ikişer aday gerçek AV/dil/kimlik incelemesine alınır. 28.844 tarihsel aktarım ayrı açık; EPG/XMLTV, MPTS, yabancı kanallar, arşivler ve playlist değişmez. Gerçek RUN ve CI henüz doğrulanmadı.

## 12 Aralık 2026 — Toplu teknik kabul

MAIN `6d3fd3eb` üzerindeki Paket 8 koşusu 49023915942 ön kontrolde durdu. Artifact 16637549823 kapsamında dört bölgede toplam 0 deneme ve 0 doğrulanmış aday var. Aynı MAIN'in 16637988505 numaralı makbuzunda iki arşiv girdisi, iki arşiv özeti, karar girdisi ve karar özeti eksik. İBO makbuzu 18.157 kayıt ve 0 kategori başlığı farkı gösteriyor. Fiziksel cihaz kabulü açık.

Kalite yolu arşivlere ek olarak şifreli kalıcı kararları denetler. Dağıtım izni ölçüm bitiminde yeniden kontrol edilir. Kalite değişimi yalnız seçilen kayıtların yerlerine uygulanır. MPTS kimlik ve logo incelemesi farklı taşıyıcı örneklerinde aynı programın tekrarlanan içeriğini bağımsız kanıt saymaz. OWNER genel silme sırası kategoriyle karıştırılamaz. İBO kimlik incelemesi belirsiz öznitelikli kayıtları reddeder. Hedefli 107 çevrimdışı test geçti. Gerçek yayıncı/dağıtım kanıtı, tarihsel üretim aktarımı, MPTS üretim kabulü ve #693 cihaz kabulü açık.

## 12 Aralık 2026 — Paket 8 girdileri ve nihai teknik kabul

MAIN `7886b601`, RUN 49025223429, artifact 16638831089. İki üretim arşivi, güncel kalıcı karar defteri ve üçünün beklenen SHA-256 girdileri makbuzda eksik. Paket 8 bunları şifreli veri yayımlamadan ayrı ayrı raporlar; özeti yalnız doğrulanmış baytlardan çıkarır. Tarihsel tarama ZIP özeti güncel karar defterinin yerine geçmez.

Ana playlist ve 22 parça birebir doğrulandı. 18.157 kayıt, SHA-256 `be21b125a93607864255ddacbb6b91bcdf74c86aa453431822f43d81c9d8272c`. Nihai İBO kontrolü 1.000, 2.000 ve 2.500 kayıtlık paketleri destekler. Cihazın favori kanıtı tüm playlistteki aynı kimliklerle karşılaştırılır. 60 dakikalık ön kontrol hem arşiv hem cihaz makbuzunun aynı MAIN sürümüne ait olmasını gerektirir. Zamanlama kapalıdır. Drive sürümlü kopyalama ve geri okuma arayüzü ile mevcut S3 arayüzü çevrimdışı sınandı. Fiziksel cihaz, bağımsız bulut geri yüklemesi, üretim girdileri ve #905 nihai kabulü açık.

## 2026-12-13 — Kalıcı OWNER komut kuralları

- OWNER kanal ekleme, silme, taşıma, kopyalama, favorilere alma veya kategori sırası değiştirme emri verdiğinde büyük playlist dosyaları elle düzenlenmez. Yalnız `v2/owner_command_queue.json` sepetine açık emir, güncel playlist SHA-256 ve OWNER onayı yazılır; `python scripts/apply_owner_manifest.py --queue` çalıştırılır. Ana playlist, 22 parça, kategori sayaçları ve yetki makbuzu birlikte doğrulanır; zorunlu CI ve güvenlik kapısı geçmeden yayınlanmaz.
- Aynı kanalın farklı kategorilerde ve favorilerde (Ulusal-Hepsi, Haber/Spor, Favoriler 1/2 dahil) bulunması mükerrer değildir; bu üyelikler otomatik silinmez. Tek kalan çalışan kanal ve OWNER kayıtları otomatik temizlikten muaftır. Açık OWNER silme/taşıma emri ayrı kapsamdır.
- EPG/XMLTV ve yabancı kanallar korunur. Bu kayıt politika talimatıdır; otomatik temizlik uygulamasının teknik kabulü ayrıca kanıtlanmalıdır.

## 2026-12-13 — Kalıcı OWNER karantina kuralı

Çalışmayan, açılmayan veya sorunlu tespit edilen Türk/OWNER kanalları otomatik olarak doğrudan silinmez; orijinal kategori bilgisi ve kayıt kimliği korunarak ⚠️ ÇALIŞMAYANLAR karantina kategorisine taşınır. OWNER, İBO Player üzerinden kontrol edip çalışan kayıtları özgün kategorisine geri alabilir. Yabancı kanallar, EPG/XMLTV ve mevcut güvenlik korumaları değişmez. 139 kaydın fiziksel taşıması PR #1379 ile doğrulandı. Cihazdan geri yükleme kabulü açıktır. Önceki otomatik bozuk kayıt silme talimatlarına bu kural üstün gelir.


## 2026-12-13 — OWNER uçtan uca uygulama: iki zorunlu AÇIK görev (birinci öncelik)

1. **AÇIK — Sohbetten doğrudan OWNER komutu.** Tek mesajdaki kanal ekleme/silme/taşıma/kopyalama, favori, isim/logo/URL, kategori oluşturma ve sıralama, sıra ve aralık emirlerini güncel playlist sürümüne bağla; işlemleri verilen sırada topluca ve doğru kayıt kimlikleriyle resmi OWNER motorunda uygula. Normal işlemlerde kullanıcı tekrar emir vermemeli, GitHub Actions düğmesine basmamalı veya testleri takip etmek zorunda kalmamalı. Belirsiz veya çakışan seçimleri güvenli biçimde bildir.
2. **AÇIK — Canlı playlisti güvenli kaydetme ve doğrulama.** Fiziksel çıktıyı mevcut Security Gate'i değiştirmeden yetkili GitHub bağlantısı ve PR zinciri ile MAIN'e kaydet. Ana playlist, 22 parça, kategori sayaçları, SHA-256 manifesti ve geri alma makbuzu uyumlu olmalı; zorunlu testler PASS ve merge sonrası gerçek dosya okuması ile sonuç kanıtlanmalı. EPG/XMLTV ve yabancı arşiv korunmalı. Açık OWNER silme emri dışında kayıt kaybı olmamalı; karantinada sıfır silme ve eski kategori bilgisi korunmalı.

**Kapanış şartı:** Bu iki görev gerçek uçtan uca uygulama kanıtı olmadan kapatılamaz. Yalnız test PASS, geçici runner çıktısı, kuyruk kaydı veya indirilebilir artifact tamamlanma değildir. İlk canlı kabul: Run 49124334185 / artifact 16681418599 ile 139 adayın ⚠️ ÇALIŞMAYANLAR kategorisine taşınması, 18.412 toplam kayıt ve 22 parça korunarak MAIN'de doğrulanması. Son doğrulamada MAIN'de 0/139; açık. Sonraki kabul tek mesajdaki çoklu OWNER düzenlemelerinin fiziksel MAIN readback'idir. Yeni keşif veya gereksiz tekrar taraması yerine bu iki eksik önceliklidir; diğer güvenlik ve keşif kilitleri değişmez.


## 2026-12-14 — MAIN #1379–#1394 / görev defteri mutabakatı (Madde 1, 24, 26)

Kanonik kanıt: `v2/tasks/state.json` → `pr_1379_1392_reconciliation_20261214`. #1393 MAIN `0e79c01b18e713cf59df0976bd66fe84a4fc2d9e` üzerinde state.json güncellendi; #1394 MAIN `1f5bd3fdbdb7bf28b26dda8e5c5852eeab8b82a5` üzerinde DEVAM_NOTU.md aynı kanıtlarla hizalandı. #1393 exact-head Offline CI 49227992061, Production Security Gate 49227992102, Package A 49227992105 PASS; #1394 exact-head Offline CI 49236208471, Production Security Gate 49236208453, Package A 49236208469 PASS. Önceki MAIN 5b272fb9c8d7de8e6282b18f015082ad21fa8a27 üzerindeki üç PASS: 49226618927, 49226618869, 49226618893.

- #1379 (`4b251e1e502130bc3ac2a71201f14ab5f685db60`): 139 kayıt karantinaya fiziksel taşındı; özgün kategori korundu, silme yok; #1388 readback.
- #1380 (`6a36d3660ccb0b9af2a58def72b19c17d46a93d4`): Sürüm bağlı çoklu OWNER komut kuru çalışması; genel üretim kabulü açık.
- #1381 (`16e55b781993f78435c5efa792732a819e6b350c`): Sıralı fiziksel kuyruk, silme ve metadata işlemleri; genel yayın kabulü açık.
- #1382 (`31ad6a2603667b0be4ad7fe7e73865141c37c275`): İBO favori izolasyonu ve başlangıç tercihleri; cihaz kabulü açık.
- #1383 (`b1dbaebc321e0c29791768be199e162b00b03867`): İzole metadata aday havuzu; canlı keşif veya ekleme yok.
- #1384 (`65ff1555ec0d3b18a3c18ee79c1ab5790230f804`): İki ayrı ölçüm ve yayıncı kimliğine bağlı kalite sıralaması; fiziksel yazım yok.
- #1385 (`f4a79ee42ccb199bbbd47b02443400c44187d019`): Birleşik makbuz ve sağlayıcı mutabakatı; harici kabul açık.
- #1386 (`4718134b57f042b28be90f6e7973f3dc49a31cef`): Arşiv çifti, Drive/S3 eşliği ve 28.844 tarihsel kayıt aktarım ön kontrolü; gerçek restore açık.
- #1387 (`e3b04f501a771e1cc3a80a69451452ed3f49fa2e`): Manuel salt okunur dünya keşfi ve tek kaynak modu; tam canlı kapsam açık.
- #1388 (`a8dee74f2d129c6be608ce4e54ea305f5b5952a4`): 18.412 kayıt, 22 parça, 15.872 yabancı ve 139 karantina fiziksel readback.
- #1389 (`3c1a233b881f2e21d27587127c7f3d6266f688de`): İki gerçek sıralı kategori komutu, kuyruk tüketimi ve özgün sıranın geri dönüşü; genel OWNER kabulü açık.
- #1390 (`a3487d8e341bf78e1ebb365a7319cd641ab885ac`): Türkçe büyük harf ve ölçülen çözünürlük standardı; fiziksel yazım yok.
- #1391 (`72a0457f54ee2847b25f7b034cacacfee9ebf067`): FFmpeg örneğine bağlı kalite, isim ve logo incelemesi; nihai canlı sonuç kabul edilmedi.
- #1392 (`5b272fb9c8d7de8e6282b18f015082ad21fa8a27`): Karma kategori checkpoint, kesilmiş parçanın reddi ve özgün parçanın geri yüklenmesi, yerel iki programlı FFmpeg ve süreli relay yetki testi; canlı kabul açık.
- #1393 (`0e79c01b18e713cf59df0976bd66fe84a4fc2d9e`): state.json mutabakatı.
- #1394 (`1f5bd3fdbdb7bf28b26dda8e5c5852eeab8b82a5`): DEVAM_NOTU.md mutabakatı.

#860 sabit PIN değişikliği artık kullanılmadığından merge edilmeden kapatıldı; kapanış yorumu 7689833682. #1392 mevcut checkpoint denetimi ve kesinti regresyonu teknik PASS; gerçek Stage 1/2 canlı kabulü açık.

Güncel fiziksel envanter (#1388): 18.412 kayıt, 22 parça, 15.872 yabancı arşiv, 139 ⚠️ ÇALIŞMAYANLAR. Eski 0/139 notu geçersizdir. Playlist SHA-256 `361e816c21f7c301b33671f3655296ddd01a865ad69f3441c1153fed28ad8525`, manifest SHA-256 `12015535c74bf0db1ff64f33cd6cbdc16be3e1ed799823c77fe0116cc5e37ac7`.

63–89 üretim kabulü: **0/27**; genel sistem yüzdesi değildir. #49224800637 koşusu GitHub üzerinde success; artifact 16724547007, içerik ölçümleri ayrıca doğrulanmalıdır. Sonuçlar uygulanmadı. Playlist, yabancı arşiv, EPG/XMLTV, arşivler ve diğer görev defterleri bu commit ile değişmez. Bu son defter mutabakatı ancak kendi zorunlu CI/merge kabulü ile kapanır; kalan üretim görevleri açık kalır.

## 2026-12-15 — PR #1397–#1408 MAIN mutabakatı

MAIN `ad726b306cd883b4bfcd266b68d4805d2e593e8e`; #1408 Offline CI `49541546028`, Production Security Gate `49541546080`, Package A `49541546177`: PASS. Önceki görev kayıtları ve numaraları korunur; bu blok üretim kabulü değildir.

- #1397–#1400: OWNER kesin kayıt seçimi, sıra/kategori ve 441 metadata artifact doğrulama/yayın altyapısı; gerçek yerel uygulama bekler.
- #1401: salt okunur logo/kimlik ve benzersiz İBO kimliği önerileri; fiziksel kabul yok.
- #1402, #1404–#1406: yayın triyajı, 43 kayıt/6 kanal değişim planı, üç birebir eksik URL kilidi, 58 karantina kaydı/43 URL/29 kanal adı önceliği; 81 kayıt ayrı bekler.
- #1403, #1407–#1408: sağlayıcı hata toleransı, 28.844 tarihsel kayıt, arşiv dışlama, MPTS ve yetkili YouTube ortak çevrimdışı doğrulama kapısı; üretim girişinin etkin entegrasyonu ve gerçek kabul açık.

**Bekleyenler:**
- Artifact 16780848193: 441 metadata records, 13 changed + 9 unchanged parts; pinned local OWNER preflight and physical PR/readback pending; no application.
- 697 missing logo occurrences; independently verify publisher/logo identity and unique IBO IDs; physical application and device readback pending.
- 43-record swap plan (6 channels): reserve existing slots for 3 exact missing ATV/HABERTURK URLs, preserve displaced URLs and count; 58 quarantine records (43 URLs, 29 name keys) need fresh two-sample AV and identity review; remaining 81 records need authorized source research. Name match is not live proof.
- Authenticated DELETED_BROKEN, DEDUP, private vault/current decision ledger and independent external restore inputs/keys pending; 28844-row historical receipt is not current runtime acceptance.
- Gitea, GitLab Pages, NotABug, SourceHut, Forgejo and Searxng approved instances, GitLab Snippets authorized API; actual access and full source coverage pending.
- Unified offline gate present; production entrypoint wiring and real evidence acceptance pending. MPTS program identity/AV and authorized YouTube relay runtime/device acceptance pending. No live discovery or hourly automation without explicit authorization.
- IBO #693 visibility/count/cache, unique favorite identities, actual import/playback and 1000/2000/2500 packages pending.

18.412 kayıt, 22 parça, 15.872 yabancı arşiv, 139 ⚠️ ÇALIŞMAYANLAR; Security Gate ve EPG/XMLTV korunur. Sıfır silme/ekleme. Keşif ve saatlik otomasyon kapalı. Bu defter güncellemesi fiziksel işlem yetkisi vermez.

## 2026-12-19 — Yayın denetimi kanıt mutabakatı

İki başarılı denetim aynı kaynak dilimini kapsadı. 1.174 yayın grubunda 376 aktif ve 1.223 YEDEKLER kaydı okundu. İkinci aktif ölçümde 245 kayıt çalıştı, 7 kayıt kesintiliydi, 124 kayıt örneklerde çalışmadı. 131 aktif kayıt yeniden doğrulama bekliyor. Kalıcı yayın kaybı ve cihaz kabulü açık. [İlk Actions](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50387012951) · [İkinci Actions](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50395662483)

#1411’deki beş yayın adresi güncel denetimlerle birebir eşleşti. GUNAZ TV iki ölçümde de görüntü ve ses verdi. Üç adres DNS, bir adres desteklenmeyen DASH biçimi nedeniyle doğrulanamadı. Eski toplu taşıma önerisinin güncel kabul koşulları karşılanmadı. [PR #1411](https://github.com/Madsc55/MADSC55-TV-V2/pull/1411)

#1435 karantina kanıtı kuralı, #1436 ölçüm karşılaştırması ve #1437 uyarlanabilir HLS etiketi ayrımı MAIN’de. #1438 ile yalnız BRÜKSEL TÜRK 720P HD etiketi yayımlandı. İlgili üst görevlerin üretim kabulü ayrıca açık. [PR #1438](https://github.com/Madsc55/MADSC55-TV-V2/pull/1438)

## 2026-12-19 — Madde 29 görünen ad biçimi kabulü

2026-12-19 — 376 aktif ve 1.224 YEDEKLER kaydının Türkçe büyük harf, NFC ve boşluk biçimini MAIN dosyasında doğruladık. Görünen adlarda biçim hatası bulunmadı. Playlist SHA-256: 7f33aad184ba1e6efa93272ff8f1db69bbd9b871ba4f6fb6de76d165cdabc68e.

## 23 Aralık 2026 — Güncel OWNER kapsamı
- Ekrandaki 29–34: KKTC, Azerbaycan, Türkmenistan, Kazakistan, Özbekistan, Kırgızistan yeni kanal keşfi OWNER kararıyla iptal/kapsam dışı, tamamlandı sayılmaz. Önceki grup numaraları tarihsel; Türkiye ve diaspora kapsamı korunur. Mevcut kanallar değişmez.
- Adım 7: yalnız mevcut 376 aktif + 1.224 YEDEKLER + 139 karantina; exact playlist'e bağlı OWNER manuel tek seferlik sağlık koşusu. 41 yabancı kayıt hariç; 1.589 örneklenebilir kayıt/1.226 URL; 109 diğer değerlendirme dışı. Tek günlük arıza veya geçmiş kalite kaydı taşıma/kimlik/logo kanıtı değildir. Güncel yerel kanıtla 0 fiziksel değişiklik; gerçek koşu bekleniyor. Adım 8–9, otomatik işlem ve zamanlayıcı kapalı.


## 23 Aralık 2026 — Adım 7 ilk gerçek sağlık kanıtı
OWNER manuel MAIN [51313473258](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51313473258), job 158518360205 PASS, artifact 17655155776 SHA-256 ac2b4c5c4b521bd1444635db97ea8abf1976a4551141768b8b9073f00b41ed6c. Ayrı dosyada hash ve ordinal eşleşmesiyle 1.589/1.589 kayıt doğrulandı: 615 AV çalışıyor, 866 belirsiz, 108 üç aynı gün 404 (kalıcı arıza değil). 1.226 farklı URL: 415 OK, 728 belirsiz, 83 tek günlük hata. Karantinada 15 çalışan, 27 belirsiz, 88 tek günlük arıza; diğer kategorilerde 20 tek günlük arıza (5 ULUSAL-HEPSİ, 1 Favoriler, 14 YEDEKLER). Üç bağımsız güne ait sürekli kanıt yok; 0 kalıcı arıza, 0 taşınan/geri alınan, 0 yeni logo/ID yazımı. 41 yabancı ve 109 diğer kapsam dışı/değerlendirilemeyen. Kanıt: v2/reports/stream-health-history/2026-12-23-step7-manual.json (hash e73c2bb751aa788887fede535b830f77e0be411aa8954ab38f82d096ea889f3c). Bu tek günlük gerçek manuel gözlemdir; imzalı otomatik üç günlük geçmiş olarak sayılmaz. Canlı arama, otomatik taşıma/merge ve günlük/saatlik zamanlayıcı hâlâ kapalı. Adım 7 kalite, dil, kimlik, süreklilik ve logo kabulü açık.

- Adım 7 kalite: #1548 gerçek AV olumlu 615 kayıt/415 URL, exact sağlık makbuzu ve playlist hash'ine bağlanmış mevcut decoder/ASR/OCR/altyazı örneklemesi; manuel READ_ONLY_STEP7_QUALITY. Tek örnek/hint gerçek yayıncı kimliği veya logo onayı değildir; yeni kanal araması yok.

## 23 Aralık 2026 — Adım 7 gerçek kalite örneklemesi
[MAIN koşusu 51352590899](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51352590899), job 158651793917 PASS; artifact 17673759001 ZIP SHA-256 7274b4110acddd3ad6ebe65b141e5ab48edcc2050604dccc92c8b0fe8c186d09. #1548 sağlık makbuzundaki 615 olumlu kayıt / 415 URL birebir eşleşti; 830 örneğin 799'u görüntü ve ses verdi. Kayıtlar: 583 çalışan örnek, 16 kararsız, 16 örnekte çalışmadı; farklı URL: 396/7/12. Tam uzunluklu örnek 0; 26 sessizlik, 24 donma, 8 siyah aralık gözlemi (örtüşebilir). 220 URL'de Türkçe konuşma ipucu; bağımsız yayıncı kimliği ve doğrulanmış Türkçe altyazı yok. Ölçüm kanıtı: v2/reports/step7-quality-20261223.json SHA-256 b82e45def7d20b13da23d1333f14e86f047373af9dc8b5e80a374269249ab1b2. Kesin arıza, kalıcı kalite etiketi, logo/ID değişikliği veya kesintisizlik kabulü çıkarılmaz. Üç ayrı gün sağlık geçmişi ve gerekli uzun örnek/kimlik/metadata kabulü açık. Playlist, 22 parça, arşivler değişmedi; keşif ve otomatik işlem açılmadı.

## 23 Aralık 2026 — Adım 7 uzun kalite ölçümü
#1551 MAIN `aee1c199b1f190f2dcecd0cfd03e35ac8c9092ed`, üç kontrol PASS (51381216378 / 51381216424 / 51381216369). [MAIN koşusu 51383811570](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51383811570), job 158760218872 PASS; artifact 17690947398 ZIP SHA-256 666f81bc568fd8ae3db6c4664b8fb91bb2fe8fae39a3cb1e6dda7ad051fb926a. İlk günün 615 olumlu kaydı / 415 URL birebir eşleşti. 830 ölçüm: 598 AV örneği, 540 tam süreli örnek, 471 kusursuz uygun örnek; 205 farklı URL (302 kayıt) iki farklı tam örnek ve aynı program hash koşulunu sağladı. URL durumları 293 çalışan, 12 değişken, 110 örneklerde çalışmadı; kayıt durumları 421/18/176. 42 donma, 20 sessizlik gözlemi; 210 URL Türkçe konuşma ipucu, 0 doğrulanmış Türkçe altyazı, yayıncı kimliği bağımsız doğrulanmadı. 110 örnek başarısızlığı kalıcı arıza değildir; aynı gün yeni sağlık günü olarak sayılmaz. Kanıt: v2/reports/step7-long-quality-20261223.json SHA-256 50a863171269e14ad8668021413d25253f0b512a4fa17172de6b23a538aaed5c. Üç ayrı gün sağlık kontrolü ve eksik kimlik/logo kabulü açık. Playlist, 22 parça, arşivler değişmedi; keşif ve otomatik işlem açılmadı.

## 23 Aralık 2026 — İptal edilen keşif ülkelerinin çalışma zamanı koruması
#1546 OWNER iptali artık Adım 8 çalışma zamanında da uygulanır: KKTC (CY ve CY-NORTH), Azerbaycan, Türkmenistan, Kazakistan, Özbekistan ve Kırgızistan. 8 ülkeye özgü katalog kaynağı çağrılmayacak; 27 etkin katalog kalır. Karma katalogda iptal edilmiş ülke iddiası olan URL reddedilir; başka kaynaktaki çelişkili iddia korumayı atlatamaz. Gerçek medya incelemesinden önce kesin kapsam denetlenir. Türkiye ve açık Türkçe dil metadata bilgisi olan diaspora adayları kalır; bu bilgi tek başına yayıncı veya fiziksel kabul değildir. Eski kaynak/kanıt kayıtları korunur. Mevcut kanallar, playlist, 22 parça, arşivler ve canlı keşif kilitleri değişmez. Yeni kanal araması yapılmadı.


## 24 Aralık 2026 — Toplu salt okunur kaynak erişimi
SHA-bağlı kanıt: `v2/reports/public-source-neutral-recheck-20261224.json` (SHA-256 `54301bf0f957dc329bdbdd471f6329990ebd6fa01a86771765135e2983f2a774`). Forgejo resmi geliştirme origin, Gitea ve Disroot sürüm API'leri, Hugging Face sabit model metadatası, SourceHut sabit proje sayfası HTTP 200. Codeberg ve SearXNG 429; NotABug resmi sitesi hizmet kesintisini bildiriyor. Bu sadece nötr bağlantı ön kontrolüdür; tam API/katalog/üretim kabulü değildir. İptal edilen ülke kapsamları, mevcut playlist, 22 parça, arşivler ve zamanlayıcı değişmez; yeni keşif yapılmadı.


## 24 Aralık 2026 — OWNER iptal kapsamının kaynak ön kontrolünde korunması
Adım 8 çalışma zamanı korumasıyla aynı ülke kapsamı, salt okunur kaynak makbuzlarına da uygulanır. 8 iptal edilmiş katalog ve bağımsız KKTC dizini ağ üzerinden çağrılmaz; OWNER_CANCELLED_SCOPE olarak ayrı kaydedilir, aktif kabul paydasına veya bekleyen isteğe dahil edilmez. Türkiye/diaspora kapsamı, eski kanıtlar, mevcut kanallar ve arşivler korunur. 82 odaklı çevrimdışı test geçti; zorunlu PR ve MAIN kontrolleri beklenir. Yeni keşif ve playlist değişikliği yok.


## 24 Aralık 2026 — Mevcut Drive yedeği ve gerçek anahtarlı kurtarma kanıtının eşliği
Kanıt: `v2/reports/current-drive-keyed-restore-correspondence-20261224.json` (SHA-256 `e1cc1c3c34a8834b42051aabb35e10af8040723062492a5720586865bc7fdd2c`). Mevcut 195.220 bayt Drive ZIP dosyasının SHA-256 ve CRC değerleri doğrulandı; iki arşiv ve 152 karar kaydını içeren üç şifreli üye, #1532 kaynak MAIN ve güncel MAIN manifestiyle birebir aynı. #1532 koşusu 51150036221, artifact 17586971772 üzerinde gerçek anahtarlı izole iki arşiv ve karar indeksi geri yüklemesi başarılı. Bu eşlik kayıpsız şifreli kopya ve anahtarlı kurtarılabilirlik için kanıttır; doğrudan Drive anahtarlı restore, sürümün kalıcı saklama işareti, ayrı özel kanal kasası ve tam üretim kabulü açık. #1389 gerçek iki sıralı OWNER kategori komutu ve MAIN üç test PASS tarihsel kapsamda doğrulandı; bütün güncel sohbetten fiziksel yayına kabul yerine sayılmaz. Yeni yedek, izin değişikliği, playlist veya keşif yok.

## 24 Aralık 2026 — Mevcut kaynak bağlantısı kabulü (Gitea/GitLab Pages)

- MAIN `57953362f148e5fd898bb3445e52f2d416c8726f` üzerinde daha önce READ_ERROR bildirilen iki asıl sabit nötr bağlantı çalışıyor: Gitea `gitea/helm-gitea` API kimliği HTTP 200 ve GitLab Pages `Plain HTML site using GitLab Pages` dağıtımı HTTP 200. Framagit kamu proje sayfası 200, sürüm API'si 401; GitFlic ana sayfa ve GitVerse dokümanı 200 (tam API kabulü değildir). Kesin URL, gövde SHA-256 ve kapsam `state.json` içindeki `primary_provider_connection_recheck_20261224` kaydında. Bu sadece bağlantı alt maddesi kanıtıdır; tam kaynak/arama/dağıtım izni kabul edilmedi. Kanal keşfi, yayın testi, playlist/arşiv/otomasyon değişikliği yok.

## 24 Aralık 2026 — İptal edilen katalogların kabul hesabı

- #1558 MAIN [Package A makbuzu](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51455439587), artifact 17714212418 ve SHA-256 doğrulandı: 39 satır = 27 aktif katalog gözlemi, 8 OWNER iptal, 2 pasif 404, 2 pasif alias. Eski kabul hesaplayıcısı sekiz iptal kaydını gözlem eksikliği sayarak `catalogue_access_complete=false` döndürüyordu. Gerçek kayıtla düzeltilen hesap `true`; eksik, sahte iptal, yanlış aktif durum ve mükerrer kanıt halen reddedilir. KKTC kabul edilmiş değil, OWNER iptal. 54 hedefli test PASS. Arşiv 152 engel ve karar indeksi izole geri okuma doğrulandı; tam API, 28.844 tarihsel gözlemin üretim kullanımı, haklar, cihaz ve harici restore açık. Playlist, arşiv, keşif, otomasyon ve yayınlama kuralları değişmedi.

## 24 Aralık 2026 — Adım 7 ikinci bağımsız sağlık günü
[OWNER manuel MAIN koşusu 51545315491](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51545315491), job 159303899562 PASS, artifact 17750309027 ZIP SHA-256 545ef9c9273405ca7e1fca3b37f1fd881808ed5cf8da14bbc4b4a328009e8de7. Aynı playlist SHA-256, 18.058 kayıt ve 22 parça birebir doğrulandı; her iki günde aynı 1.589 kayıt / 1.226 URL, 41 yabancı ve 109 diğer değerlendirme dışı. İkinci gün: 607 AV OK, 869 belirsiz, 113 günlük 404 (kalıcı değil); URL 412/729/85. İlk günle 590 kayıt iki gün OK, 107 iki gün arıza, 846 iki gün belirsiz; 19 iki günlük arıza karantina dışı, karantinada 12 iki gün OK. 1.226 ortak URL, 34 sonuç/neden değişikliği; yeni/kayıp URL sıfır. Kanıt: v2/reports/stream-health-history/2026-12-24-step7-manual.json SHA-256 762b14226a0dda3858e864d66ffb7419280b805f2fe812ebb3604b0a214d7dc3. Üç bağımsız gün tamamlanmadı; iki manuel imzasız rapor otomatik imzalı geçmiş yerine geçmez. Kalıcı arıza, fiziksel taşıma, geri yükleme, logo yazımı ve yeni keşif sıfır; zamanlayıcı ve otomatik işlemler kapalı. Üçüncü sağlık günü ayrı UTC tarihte; İBO ve kimlik/logo/kalite kabulü ayrı açık.

## 24 Aralık 2026 — Güncel kaynak erişimi ve iki gerçek hata nedeninin korunması
#1560 MAIN [Package A koşusu 51548141439](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51548141439), artifact 17751363626 SHA-256 3e1f190e715c2c8da7ccc840bf372816448e3c5988f2e8b501b2c688f0a36de9: 27/27 aktif katalog gözlemi, 8 OWNER iptal, 8/8 yayıncı bağlantısı. #1559'daki dört OnurEroz HTTP 415 bu makbuzda yok; tam keşif/hak/güncellik kabulü değildir. Disroot ve SphinxRoot sabit metadata işlemleri HTTP 403, ancak önceki primary_failure_reason null; mevcut hesapta HTTP_RESPONSE olarak korunur, genel okuma/çözümleme hatası DNS/TLS diye tahmin edilmez. Gerçek makbuz durumlarıyla izole tekrar, 50 hedefli test PASS. İki erişim hâlâ harici bekliyor; yeni ağ isteği, kanal araması, yayın veya playlist/arşiv değişikliği yok.

## 24 Aralık 2026 — Mevcut sağlık/kalite girişlerinde karar hafızası koruması
#1561 MAIN c6e1af6cc992aa537b7438f66c61187a47b4472a; Offline CI, Security Gate ve Package A (51559532301, 51559532225, 51559532252) PASS. Asıl kayıtlı karar hafızası kabul eksiği: mevcut sağlık ve kalite girişlerinde doğrulanmış REJECT karar hashleri okunuyor fakat medya koruma kümesine aktarılmıyordu. İki mevcut giriş aynı kapalı-girdili çözümleyiciyi kullanır: tarihsel engeller + doğrulanmış arşiv hashleri + açık REJECT kararları. Yalnız bilinen mevcut kökün tanısal okuma istisnası değişmedi; reddedilmiş ikincil yönlendirme/parçalar engelli. İzole 76 test PASS. Üçüncü ayrı gün ve gerçek üretim kabulü henüz açık; manuel imzasız raporlar otomatik streak değildir. Playlist, 22 parça, manifest, arşivler, keşif ve zamanlayıcı değişmedi.

## 24 Aralık 2026 — Üretim Aşama 1 tarihsel karar geri okuması
#1562 MAIN 464ed9f: 2.903 dosya tarandı, 560 Python AST hatasız. Mevcut Drive ZIP 195.220 bayt SHA-256 4a4c661961c526bc295715e63dae5e403c63250ef611f1131c3737db6c6c69c2, CRC ve üç şifreli MAIN girdisi birebir eşleşti. Package A gerçek anahtar koşusu 51563814750, artifact 17759267008: 257+23 arşiv kaydı ve 152 karar doğrulandı; doğrudan Drive restore veya 28.844 güncel tarihsel kabulü değildir. Önceden mevcut Group 2 bağımsız restore girişi, doğrulanmış 15228706985 tarihsel makbuzunu güncel sealed runtime kararlarıyla tekrar karşılaştıracak; pozitif/negatif AV gözlemleri otomatik REJECT değildir. 21 yerel izole test PASS; gerçek anahtarlı koşu henüz bekliyor. Doğrudan Drive restore, canlı kullanım kabulü ve Aşama 1 kapanışı açık. Playlist/22 parça/manifest/arşiv/keşif ve zamanlayıcı değişmedi.

## 24 Aralık 2026 — Gerçek tarihsel geri okuma ve tek seferlik tetik ayrımı
#1563 MAIN 8c970f3, Offline CI [51608092064](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51608092064), Group 2 job 159513188850 PASS: CURRENT_SEALED_HISTORY_READBACK_VERIFIED; 28.844 tarihsel satır, 8.696 pozitif, 152 güncel karar, yeni REJECT 0. Gerçek anahtar ve pinli arşiv doğrulandı. Eski paylaşılan tetikleyici nedeniyle iki kapsam dışı legacy job başladı ve başarısız oldu: 159513188553 OWNER hold, 159513188662 cryptography eksikliği; bunlar yeniden başlatılmayacak. Sadece mevcut salt okunur Group 2 için ayrı [group2-current-history-readback] işareti, diğer job koşulları ve güvenlik kilitleri değişmedi; 61 hedefli test PASS. EPG, S3, cron, playlist, 22 parça, arşiv ve keşif değişikliği yok. Direct Drive restore ve canlı runtime kabulü açık.

## 24 Aralık 2026 — OWNER Aşama 1 eşdeğer kabulü ve üçüncü gün hazırlığı
#1564 MAIN 7bb0837e, üç koşu 51609915910/51609915810/51609915821 PASS; Group 2 159519385432 gerçek anahtarla 28.844 tarihsel gözlem ve 152 karar doğruladı. OWNER 18:18 TSİ eşdeğer Drive ciphertext + bağımsız gerçek anahtarlı restore kanıtını kabul etti, Aşama 2 yetkisi verdi; doğrudan Drive restore yapılmadı ve canlı runtime kabulü henüz yok. 25 Aralık UTC bağımsız gününe bağlanan tek seferlik READ_ONLY_STEP7_DAY3 girişinde ikinci günün 287 incomplete_sample + 77 timeout kaydı (267 benzersiz URL) pinli makbuzdan seçilir ve mevcut sınırlandırılmış 20 sn çok parçalı örnekleme kullanılır; diğer kapsam aynıdır. Üçüncü gün çalışmadı, eski iki gün imzasız, kron/otomatik taşıma/keşif/playlist/arşiv kapalı.

## 24 Aralık 2026 — OWNER gerçek çoklu komut giriş kanıtı ve güvenli kaldığı yerden devam
#1565 MAIN 8c8bb5f, üç zorunlu PASS. #1428 OWNER yorum 8038327545 ile gerçek salt okunur GitHub koşusu 51617720111/job 159545541879 PASS: iki sıralı gerçek mevcut kayıt komutu (copy, reorder), yerel ve runner sonuç SHA-256 8feaf5b7b42833d8069834402fca90714c0422c475c9bacf33d69e9fcd6cd36b birebir; 18.058→18.059 yalnız önizleme; playlist_written=false, proposal_pushed=false. Önceki gerçek chat branch/PR kanıtları 50340687236/#1431 ve 50342110380/#1433 kapalı, birleşmemiş; eski taslak tekrar açılmayacak. Önceki gerçek OWNER toplu taşıma #1485 MAIN c0df295, üç zorunlu PASS 50682760388/50682760512/50682760407; güncel playlist ve manifest Git blobları aynı, 18.058 kayıt/22 parça kanıtı. Yeni düzeltme: owner_command_proposal.py --resume-pr ile exact head/base ve mevcut PR'ı kullanır; birleşmiş PR'a yeniden merge göndermez, MAIN korunan dosyaları ve üç exact MAIN push/job kontrolünü okur; henüz geçmemişse kabul vermez, açık PR'da mevcut OWNER yayınlama kilidini yeniden kontrol eder. 106 hedefli izole test PASS. Gerçek yeni fiziksel sohbet yayınlama, ekleme/silme/URL ve cihaz kabulü bu kanıtlarla tamamlanmış sayılmaz; mevcut kilitler, playlist, arşivler, keşif, cron, EPG/S3 değişmedi.

## 24 Aralık 2026 — OWNER yedekleme ve veri güvenliği 8 iş kanıtı
Mevcut üç gerçek Drive dosyasının sağlayıcı SHA-256 ve revizyon bilgileri karşılaştırıldı; yeni yedek, kopya, anahtar veya canlı kanal işlemi yapılmadı. 195.220 bayt güncel kurtarma ZIP'i ve 22.035.701 bayt tarihsel karar ZIP'i, önceki sabit SHA-256 kanıtıyla birebir eşleşiyor; ikisinin kalıcı revizyon işareti **false**. 7.832.688 bayt tarihsel Stage4 şifreli arşiv önceki 7.819 kayıt gerçek bağımsız restore makbuzuyla eşleşiyor ve güncel revizyonu **keepForever=true**. Bu tarihsel kabul yeniden çalıştırılmadı. OWNER 18:18 TSİ güncel yedeğin byte-eşliği + gerçek anahtarla izole 257 ve 23 kayıt arşiv/152 karar restore eşdeğerini kabul etti. #1564 gerçek Group 2 job 159519385432 üzerinde 28.844 tarihsel gözlem, 152 karar doğrulandı; gerçek runtime karar kabulü ve ayrı özel Fernet kasa restore doğrulanmadı. Mevcut Drive klasörlerinde bu ayrı kasaya ait kimliği doğrulanmış bir kopya bulunmadı; #6 kapanmış görünse de restore kanıtı yok. Şu anki MAIN #1566 zorunlu üç test 51622759215/51622759218/51622759268 PASS. Güncel iki ZIP için keepForever, doğrudan anahtarlı Drive restore, özel kasa, canlı çalışma zamanı ve gerçek kesinti/kayıpsız kurtarma kabulü açık. Playlist/22 parça/manifest/arşiv/keşif ve cron korunuyor.


### 24.12.2026 UTC — Gerçek MAIN kopyasında kesinti / yeniden başlatma kanıtı
- MAIN `45da25574d1de7ff3bad53dfec4f0611fa75a0a9`: gerçek playlist (18.058 kayıt), manifest, 22 parça ve üç şifreli arşiv/karar dosyası (27 dosya). Manifestten yeniden birleştirme playlist ile baytça aynı.
- Üretimde kullanılan `materialize_isolated_files` işlevi ayrı geçici dizinde gerçek dosyalarla çalıştırıldı; staging sırasında gerçek alt süreç SIGSTOP ardından SIGKILL (-9) ile kesildi. Hedefte yarım paket görünmedi; bir gizli staging dizini kaldı. Yeniden başlatma başarılı: 27 dosyanın tüm baytları kaynakla aynı, kaynaklar değişmedi; testin kendi geçici dizini temizlendi.
- Bu gerçek veriyle izole kesinti kanıtıdır; canlı MAIN'de kesinti/yazma, harici Drive anahtarlı restore, ayrı özel kasa ve üretim çalışma zamanı kabulü değildir. Stage2 üçüncü bağımsız sağlık günü ve diğer korumalar değişmedi.


### 24.12.2026 UTC — OWNER medya analiz motoru (12 mevcut görev)
- Mevcut 12 işin kodu ve önceki gerçek kanıtları karşılaştırıldı. DASH tam örnek için sonlu, sıralı ve kesintisiz PTS; AV ortak zaman penceresi/başlangıç-bitiş farkı ve belirsiz/uyumsuz bayrakları; çözümlenen kare zamanından ayrı FPS gözlemi; Step7 ve Package8 kalite için açık hizalama kanıtı; WebVTT yerel çözülmüş iz/parça/metin ipuçlarının korunması; ASR/OCR kimlik için CAPTURED örneği, geçerli hash ve sonlu 0,8–1 güven puanı düzeltildi.
- 181 hedefli yerel regresyon PASS. MPTS program/PID, siyah ekran, donma/sessizlik ve kaynak kaybı korumaları mevcut; gereksiz yeniden yazılmadı. 51383811570 gerçek eski kanıtı: 415 adres, 598 AV örneği, 540 tam örnek, 471 uygun tam örnek, 205 adres/302 kayıt çift örnek, 42 donma ve 20 sessizlik bayrağı, 210 adres Türkçe konuşma ipucu; pozitif siyah ekran bu raporda yok, bağımsız doğrulanmış Türkçe altyazı 0. Bu önceki kanıt yeni PTS hizalaması veya üretim kabulü sayılmaz.
- Canlı keşif, yayın denetimi, fiziksel playlist/arşiv/22 parça, zamanlayıcı ve 25 Aralık bağımsız üçüncü gün planı değişmedi. Gerçek AV dudak senkronu, canlı DASH/MPTS, yayıncı kimliği ve bağımsız altyazı dili kabulü açık kalır. Uzatılmış sağlık ölçümündeki yeni kalite bayrakları arıza zincirini zorlamaz, belirsiz örnek olarak kalır.


### 24.12.2026 UTC — Medya motoru kaynak kaybı/eksik tarama koruması
- #1569 sonrası mevcut MAIN `8eeff8b06a9865938ed54c3e65b326d8b0248473` üzerinde iki boş kaynak denetim raporunun yanlışlıkla `NO_LARGE_REGRESSION` verdiği doğrudan yeniden üretildi. Artık `REVIEW_REQUIRED / NO_SOURCE_COVERAGE`; bunun yanında boş seçilmiş kaynak kümesi checkpoint katmanında I/O öncesi reddedilir. Gerçek, ilk başarılı kaynak bulunan boş başlangıç raporu hâlâ geçerli.
- Kaynak regresyonu, checkpoint, Package E ve discovery çevrim dışı regresyonları: 84 PASS. Canlı kaynak/medya taraması, playlist, arşiv, manifest, 22 parça ve zamanlayıcı değişmedi; bu teknik koruma canlı üretim kabulü değildir.


### 24.12.2026 UTC — Ani kesinti sonrası izole işlem paketi güvenliği
- #1568 gerçek MAIN kopyası kesinti kanıtındaki sahipsiz staging ve hedef rezervasyonu boş kalma riski giderildi. Linux atomik no-replace taşıma, süreç ölünce serbest kalan üst dizin kilidi ve yalnız tanınan özel, hedefe bağlı işaretli staging temizliği; ilgisiz dizinler korunur, var olan boş hedef de ezilmez.
- `38f7a328e93ed3ba43ca28b3425341ea4562e93a` gerçek snapshot 27 dosya, 22 parça, üç şifreli arşiv ve manifest: ayrı izolasyonda iki gerçek SIGKILL (-9); ilkinde yalnız 1 dosya yazılmıştı, diğerinde tam staging doğrulama sonrası kesildi. İkisinden sonra 27 dosya kayıpsız yeniden oluşturuldu, hedefte yarım paket görünmedi, tanınan geçici paket temizlendi, ilgisiz dosya ve kaynaklar korundu. 121 hedefli yerel regresyon PASS. Bu gerçek veriyle izole kanıttır; canlı MAIN/Drive anahtarlı restore/özel kasa veya canlı üretim kurtarma kabulü sayılmaz.
- Playlist, manifest, 22 parça, arşivler ve zamanlayıcı değişmedi; 25 Aralık üçüncü sağlık günü ayrı.


### 25.12.2026 UTC — OWNER 6 sistem mekanizması / 69 workflow kilit denetimi
- `bee350ab5698b709d8dc6206d6eb941366b55930` üzerindeki 69 YAML, 125 job tek tek ayrıştırıldı, mevcut `audit_one` denetiminde 0 ihlal. Yedi bilinçli kapalı job: parts build ve command-branch; owner-turkic-prefix; Paket B current-turkish-audit; günlük sağlık observe ve archive-diagnostic; YEDEKLER AV retry. Bunlar unutulmuş kilit gibi kaldırılmaz. Günlük 08:23 ve fiziksel parts üretimi, otomatik taşıma/birleştirme canlı kabul öncesi kapalı kalır. OWNER chat teklif rotası mevcut (#1566); gerçek fiziksel kabul bunlardan ayrıdır.
- İki tarihsel tek seferlik dal yayıncısı (ibo-authorized-500 ve run_move_685) açık OWNER aktörü, tetikleyici, repository, main branch, ilk koşu ve varsayılansız ayrı onay girdisi olmadan başlatılabiliyordu. İş akışı koşulları ve tam SHA-256 güvenlik denetimi sıkılaştırıldı; doğrudan MAIN push/merge genişletmesi reddedilir. 69 hedefli test PASS, tüm 69 workflow tekrar statik denetim PASS. Tarihsel işleri çalıştırmadık veya yeni yetki vermedik.
- Aşama 2 üçüncü gün koşusu 51691215616 başladı; mevcut koşu, cron, playlist, parça, manifest, arşiv ve keşif değişmedi. Bu teknik güvenlik kanıtı otomatik taşıma/merge veya canlı üretim kabulü değildir.


### 25.12.2026 UTC — Üçüncü bağımsız sağlık günü: imzalı gerçek kanıt
- OWNER tek koşu 51691215616, MAIN `bee350ab5698b709d8dc6206d6eb941366b55930`, workflow 465275836, observe job 159789840182 ve authenticate-day3 job 159793757418 PASS. 03:06–03:15 TSİ. 1.589 kayıt, 1.226 ayrı adres; 267 adres uzatılmış örnekleme kapsamı. 597 OK, 883 UNCERTAIN, 109 günlük HTTP 404. Ayrı URL: 405 OK, 739 belirsiz, 82 günlük arıza. İmzalı artifact 17812060676 ZIP SHA-256 `f95fdbfc232884e8fb2168c09688403327a0c5e5afbab7d64f05027f892c36a2`, gerçek HMAC readback log DAY3_SINGLE_SIGNED_RECEIPT_VERIFIED; önceki iki gün imzasız. Signed JSON `v2/reports/stream-health-history/2026-12-25-step7-day3-signed.json` SHA-256 `9515c19d88d17725026a2bcec1de2697fbc3c265908f7b11bfcadcdeea60ba51`; unsigned özgün artifact 17810164311 ZIP SHA-256 `dcc2a1f0da729bf20629b2400e6203a7cf456463f6ef468688fd1825bd1e3d87`; signed payload unsigned içeriğiyle birebir aynı. Kalıcı özet `v2/reports/stream-health-history/2026-12-25-step7-manual.json` SHA-256 `e6849a0539b9e232ced756079873a5f552b37406a3798d2d66773ce6ec5e8c14`.
- 23/24/25 Aralık üç gerçek günün 1.589 pozisyon, kategori, kayıt ve URL hash eşleşmesi: 105 kayıt/80 ayrı adres üç gün HTTP 404 (86 karantinada, 13 YEDEKLER, 5 ULUSAL-HEPSİ, 1 FAVORİLER; karantina dışı 19 kayıt/15 adres); 577 kayıt üç gün OK, karantinadaki önceki 12 aday/4 adres üç gün OK. İki günlük 107 arızanın 2’si üçüncü gün belirsiz. Bu gözlemsel aday listesi kalıcı özette konum ve hash ile kayıtlıdır. Bir imzalı ve iki imzasız manuel gün üç imzalı otomatik karar zinciri değildir. Kanıt yetkisi eksik, hiçbir otomatik taşıma/merge, kalıcı arıza veya fiziksel kurtarma yapılmadı; 105 kesin cihaz arızası ilan edilmedi.
- 18.058 kayıt, 22 parça, ana playlist SHA `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b` ve manifest bütünlüğü eşleşti; yeni keşif, fiziksel yazım ve zamanlayıcı değişmedi. #1572 yeni MAIN yalnız OWNER güvenliği; day3 koşusu önceki exact MAIN üzerinde doğrulandı.


### 25.12.2026 — OWNER günlük 08:23 salt okunur sağlık açılışı
- #1573 gerçek üçüncü gün imzalı raporu ve mevcut playlist SHA ile bağlı, 26 Aralık UTC'den önce başlamayan ayrı dar kapsamlı OWNER release. Mevcut `stream-health-monitor.yml` tek günlük 05:23 UTC / 08:23 TSİ cron; yalnız repository MAIN, schedule, ilk deneme ve `STREAM_HEALTH_DRY_RUN_ENABLED=true` sunucu değişkeni koşuluyla. Değişkenin gerçek değeri bu oturumda doğrulanamadı; gerçek zamanlanmış koşu/üretim kabulü henüz yok. Saatlik otomasyon, genel keşif, fiziksel yazım, otomatik taşıma ve merge kapalı.
- Mevcut 1.589 kayıt/1.226 adres, 41 yabancı kuyruk adresi hariç; üç doğrulanmış arşiv/karar girdisi ve tarihsel engel hafızası yeniden kullanılır. Önceki 267 uzatılmış örnekleme kapsamında aynı mevcut kayıt kimlikleri korunur. Bilinen müzik odaklı 51 adres medya çekilmeden belirsiz/unsupported kalır. Playlist SHA veya kapsam değişirse durur. Ayrı günün gerçek HMAC imzalı raporu yüklenip geri okunur; önceki iki imzasız manuel gün yeniden imzalanmaz. Mevcut zincir reset güvenliği ve 14 günlük otomatik işlem kapıları korunur; ilk scheduled gün zincir reset olsa bile ayrı imzalı gözlem saklanır.
- 146 hedefli yerel test ve 69 YAML statik güvenlik denetimi PASS. Yeni koşu başlatılmadı ve playlist/22 parça/manifest/arşivler değişmedi. Gerçek ilk günlük çalışma sunucu değişkeni ve koşu kanıtından sonra doğrulanacaktır; otomatik kanal değişikliği yok.


### 25.12.2026 — 685 tarihsel koruma kanıtının kalıcı girdisi
- Süresi 19 Şubat 2027'de dolacak gerçek Actions artifactleri 14681083208 (44842556117) ve 14681388150 (44842749390) ZIP SHA-256 değerleri doğrulandı. İçlerindeki 320.325 bayt manifest birebir aynı ve önceki sabit SHA-256 b001bf48f07437e9ae67ed9f73b12ea9cfcab653523973435cf3b1cee3c31fcc ile eşleşiyor; 685 farklı URL hash kaydı ve 48 ayrı karantina koruması korunuyor. Yalnız hash içeren orijinal manifest depoya eklendi; playlist önizlemesi veya yeni yayın adresi yayımlanmadı.
- Günlük sağlık, Adım 7 manuel sağlık/kalite, Offline CI item38 ve Package A OWNER review girişleri aynı sabit kanıtı artık depodan alır; kopyadan önce ve sonra SHA-256 kontrolü zorunlu, değiştirilmiş kaynak kopyalanmadan reddedilir. Diğer tarihsel/kilitli iş akışları değiştirilmedi. 151 hedefli test, 69 YAML güvenlik denetimi PASS; mevcut gerçek kayıtta 685 kilit / 829 korunan oluşum ve 10 izole OWNER dönüşümü item38 PASS. Bu teknik kanıt yeni canlı yayın veya fiziksel OWNER kabulü değildir.
- Ana playlist, manifest, 22 parça, arşivler, 08:23 koşulları ve ayrı üretim/otomatik taşıma/birleştirme kilitleri değişmedi; ilk zamanlanmış gerçek koşu henüz doğrulanmadı.


### 25.12.2026 — Paket 8 tarihsel karar ve kalite girdilerinin korunması
- #1575 MAIN `99224133f6ea7832d2baa9ce9602235be2d3a843` üzerinden Paket 8 salt okunur keşif ve şifreli kalite önerisi girişlerindeki süreli 685 manifest bağımlılığı aynı kalıcı doğrulanmış SHA-256 girdisine geçirildi. Kopyadan önce/sonra doğrulama zorunlu.
- Gerçek Actions 15147217790 ZIP SHA-256 `42c8a2481fda6989bc8a351ae370f6af11a52207f7e64a9c3c3ca29e7a22eab5`, iç 1.562 kayıtlık rapor SHA-256 `dbdbdc6d1d19d343bdb1b7693649c83537d8ba40e9a6da7ad13e8374102ad99d` doğrulandı. Eski `history_urls` fonksiyonunun 143 ayrı olumlu URL hash sonucu, yeni sabit hash-only makbuzdan birebir okunuyor; tam ham rapor yayımlanmadı ve tarihsel veri güncel canlı kabul sayılmadı.
- 135 hedefli test ve 69 workflow güvenlik denetimi PASS; her iki gerçek restore adımı izole çalıştırıldı ve değiştirilmiş girdi reddedildi. OWNER kilitleri, keşif, yayın testi, yayıncı/bağımsız kanıt kuralları, playlist, 22 parça, arşivler ve zamanlayıcı değişmedi.


### 25.12.2026 — Kaynak API 429 bekleme zincirinin korunması
- #1576 MAIN gerçek Package A koşusu 51784252414 / artifact 17847438268, ZIP SHA-256 `166c2f9b9adddb5546291e4a68b225f510d8f1fccb2acddfdea0fb68f6fae681`, kaynak makbuzu SHA-256 `1f756f38122d70db0a35ed75704c54dde77b34c1a5fe9e3e3225e35d49ffd019`: SearXNG HTTP 429 ve 1798201431 UTC bekleme sınırı görüldü. Mevcut kod yeni MAIN koşusunda beklemeyi sıfırlıyor, aynı sabit onaylı origin ayrıca ayarlanmışsa tekrar istek atabiliyordu.
- Son başarılı MAIN ata koşusunun aynı artefaktından doğrulanmış kaynak makbuzu ve SHA-256 ile bağlı bekleme zamanı artık korunur. Gerçek önceki makbuzdan süre dolmadan ve tam dolduğunda okuma kanıtlandı. Aynı origin için tekrar istek yok; farklı origin/başarılı erişim varsayılmadı. 429 engeli aşılmadı ve kaynak kabul edilmiş sayılmadı.
- 164 hedefli test, 69 YAML güvenlik denetimi PASS. Kanal keşfi, medya testi, arşiv, playlist, 22 parça, zamanlayıcı ve yetki kuralları değişmedi.


### 25.12.2026 — OWNER kaynak/API toplu kabul kontrolü
- #1577 MAIN 51787260336 / artifact 17849346737, gerçek ZIP SHA-256 `fb43823af3655e1b41cc79a981f2d799896534776b231d900c112f29351772a0` ve kaynak makbuzu `3aaebeccbb4fa19ef48f62783e7e4ade877d788f8c500d1b994db088f576a8af` doğrulandı. 44 sağlayıcı satırı (Google Custom Search ve Pagure kapsam dışı), 34 gerçek salt-okunur metadata olumlu gözlemi; 27 aktif katalogdan 21 belge okunmuş, 8/8 birinci taraf yayıncı bağlantısı doğrulanmış. İptal edilen 8 katalog yeniden açılmadı. Her sağlayıcının gerçek durum satırı state.json içinde.
- GitHub 309 sayfa/14.658 satır ve GitLab 7 sayfa/317 satır nötr tarama terminal kanıtı var; yayın arama/kabulü değil. Codeberg tam API HTTP429, SearXNG HTTP429; Disroot/SphinxRoot HTTP403; Brave anahtar yok, YouTube API kabulü açık. NotABug, SourceHut, GitLab Pages, Framagit ve GitFlic önceki bağlantı/metadata hatasından bağımsız olumlu cevap gözlendi; tam arama/yayın kabulü değildir.
- Altı katalog aynı saniyede aynı raw.githubusercontent.com hostundan 503 döndürdü. Aynı host için tek eşzamanlı istek, kısa 503 bekleme sınırı ve en çok bir yeniden deneme; uzun Retry-After kaldığı süre boyunca ertelenir, 429/403 tekrar edilmez, özel OnurEroz aralığı korunur. 137 hedefli test ve 69 workflow denetimi PASS. Gerçek kaynak erişimi ancak yeni MAIN makbuzuyla doğrulanır. Yayın keşfi, medya, playlist, manifest, 22 parça, arşiv, zamanlayıcı ve izinler değişmedi.


### 25.12.2026 — #1578 gerçek kaynak belge kabulü
- MAIN `3ee2e3d9704ae53c4673e80aeb88adbe121de609`: [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51825005025), [Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51825004975) ve [Package A](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51825005010) üçü de SUCCESS. Artifact 17863119940 ZIP SHA-256 `8b2b0501390859bdf5e30ec34c23554bd180105bba0b657478ae78c76fbbce6a`, gerçek kaynak makbuzu SHA-256 `7f84fb516aeadaf604499340714d5f2738828be710413861a5cd85ae0015d518`, hash ve kapsam ayrı doğrulandı.
- 27/27 aktif katalog belge erişimi başarılı (önceki 21/27). Altı HTTP503 kaydı da bu koşuda 200 ve belge hash kanıtıyla okundu; 2 kalıcı pasif, 2 eşdeğer alias ve 8 OWNER iptali değişmedi. 44 sağlayıcıdan 34 salt-okunur metadata olumlu, 8/8 birinci taraf bağlantısı doğrulandı. Tam kaynak/yayın kabulü olarak işaretlenmedi. Kaynak bazlı durumlar, belge SHA-256 ve kapatılmamış maddeler state.json içinde.
- GitHub 309 sayfa / 14.658 satır ve GitLab 7 sayfa / 316 satır nötr terminal kabulü; Codeberg/SearXNG 429, Disroot/SphinxRoot 403, Brave/YouTube API eksikliği açık. Legal-IPTV onaylı bağımsız katalog eksik; kaynak güncelliği, yayın kimliği ve gerçek yayın kabulü ayrı. Playlist, 22 parça, manifest, arşivler, yetkiler ve zamanlayıcı değişmedi. Yeni keşif veya yayın testi başlatılmadı.


### 25.12.2026 — Forgejo kayıtlı API arama kabul yolu
#1579 sonrasında Forgejo önceki sabit sürüm gözlemi gerçek arama kanıtı değildir. Zaten onaylı resmi geliştirme origininde, resmi dokümanda kayıtlı forgejo/runner açık depo kimliği için tek sınırlı nötr API sayfası doğrulanır; kullanıcı yayını aranmaz, sonuç bağlantıları izlenmez. Boş, özel, hatalı ve mükerrer kimlikler reddedilir, 429 bekleme koruması ve 403 engeli korunur. 111 hedefli test PASS, 69 workflow YAML geçerli. Gerçek GitHub Actions MAIN makbuzu beklenir; tam kanal keşfi/kapsam/üretim kabulü değildir. Playlist, 22 parça, arşivler, güvenlik ve zamanlayıcı değişmez.


### 25.12.2026 — #1580 Forgejo gerçek yanıt sıralama düzeltmesi
#1580 MAIN c0875cf55fac436e44e930352436375ccc7cedfc, Package A 51833236118 / main-readonly 160246668534 üç zorunlu kontrol PASS, Forgejo UNVERIFIED_ValueError. Bağımsız kamu tarayıcısı gözlemi: genel sorgu 20/20 açık ve benzersiz sonuç döndürdü; 0 doğrudan resmi repo, 12 sonuçta yalnız iç içe parent eşleşmesi. Resmi program hesabı (owner ID 3) ile sınırlı sorgu tek gerçek açık, arşivlenmemiş ve fork olmayan forgejo/runner depo ID 2 döndürdü. Başarısızlığa neden olan genel arama sıralaması düzeltilerek kapsam ve doğrudan kimlik denetimi güçlendirildi; güvenli hata ayrımı ve 429 bekleme koruması korunuyor. 112 hedefli test PASS, 69 YAML; MAIN gerçek makbuzu henüz bekleniyor. Bu kamu tarayıcısı gözlemi tam kanal keşfi, üretim kabulü veya GitHub runner makbuzu değildir. Playlist, 22 parça, arşivler ve diğer kilitler değişmedi.


### 25.12.2026 — #1581 Forgejo gerçek nötr API kabulü
MAIN `8d8c637e03f71147057c6a87ce641d2142dfeb08`: Offline CI 51835343639, Package A 51835343526, Production Security Gate 51835343540 üçü de SUCCESS; Security Gate ilk FFmpeg kurulum zaman aşımı (124) sonrası aynı commit üzerinde yalnız başarısız iş yeniden çalıştırıldı, gerçek job 160255681171 PASS. Package A main-readonly job 160253416832 / artifact 17868320332 ZIP SHA-256 `0e42220d23146da6d94537980466bbb2d4461361fda526de6fffe19435007047` ve gerçek kaynak makbuzu SHA-256 `1000afed33ff4aef8b4fb1a55ba2c1d88143324e04fcae236002117c58a4cb8d` bağımsız bayt doğrulandı. Forgejo PUBLIC_NEUTRAL_JSON_API_VERIFIED: tek doğrudan açık resmi forgejo/runner (owner ID3, repo ID2), yanıt SHA-256 `bf8e108e483aa9721f7ce707dd5a07e906722022179ddda374c4cabdae442d56`. Bu gerçek nötr API arama kanıtıdır, tam kanal keşfi/yayın izni/üretim kabulü değildir. Bu koşuda 23/27 katalog okunmuş; dört OnurEroz kaydı HTTP415, daha önceki 27/27 belge kanıtı korunur. Playlist, 22 parça, arşivler, güvenlik kuralları ve zamanlayıcı değiştirilmedi.


### 25.12.2026 — GitLab Snippets yetkili açık liste eksik kabul yolu
#1582 MAIN 4c0ff5e14c43c2f2c706a5b2e385944bdaf9ec8f / main-readonly job 160261292533: GitLab mevcut kimlikli API ACCESS_VERIFIED, Snippets yalnız doküman SETUP_FIXTURE_OK. Önceden doğrulanan açık proje örneği, genel Snippets listesi değildir. Aynı mevcut GitLab read API token ile MAIN kimlik kontrolünde resmi /snippets/public?per_page=1 uç noktasında yalnız tek açık metadata kaydı doğrulanır; hiçbir sonuç adresi izlenmez, ham snippet okunmaz, kimlik/başlık/URL/token yazılmaz. Manuel OWNER ham dosya fixture kilidi ve tam Snippets kabulü ayrı kalır. 68 hedefli test PASS, 69 YAML; gerçek MAIN sonucunu bekle. Gitee son MAIN HTTP403 ve bağımsız bağlantı zaman aşımı nedeniyle açık, güvenlik kuralı aşılmadı. Playlist, 22 parça, arşiv ve zamanlayıcı değişmedi.


### 25.12.2026 — #1583 GitLab Snippets gerçek açık liste API kabulü
MAIN `4b10c853cc9a01bec87ae215caa0dfe2f8ac54f4`: Offline CI 51840975408, Production Security Gate 51840975407, Package A 51840975420 üçü de SUCCESS. Package A main-readonly 160271417546 / artifact 17870086490 ZIP SHA-256 `eb2f21bb945e9ec16e8e593e5bf19c612036ea3c91769f55414997e5d68c3d5b`, kaynak makbuzu `110c4b8f45d3695accd0b5f96a0368f20288ebc030c74c4814590aed3e1e3fa2` ve kimlik makbuzu `9b62fbfddfed4ccb8c3648e705179674be7453c90ba008171251217d2a2636f1` gerçek artifact baytlarıyla doğrulandı. PUBLIC_SNIPPET_LISTING_VERIFIED, global_public_listing_verified=true. Mevcut GitLab read anahtarıyla API açık liste kontrolü kabul edildi; tam Snippets API kapsamı, OWNER onaylı ham fixture okuması ve kanal keşfi ayrı kalıyor. Yeni gizli bilgi, ham snippet, yayın veya kanal kaydı alınmadı. Üç görev defteri dışında playlist, 22 parça, arşivler ve zamanlayıcı değişmedi.


### 25.12.2026 — Zorunlu CI FFmpeg kurulum zaman aşımı düzeltmesi
Gerçek #1581 MAIN Security Gate 51835343540 job 160253416969, önce sabit release HTTP404 sonra APT refresh 90 saniye zaman aşımı (124); aynı commit tekrar job 160255681171 PASS. Mevcut iki zorunlu test akışındaki Ubuntu FFmpeg kurulumunu tek sınırlı yardımcıya bağladık. Yalnız runner’ın imzalı Ubuntu kaynak dosyası kullanılır, ilgisiz üçüncü taraf APT kaynakları hariç; iki sınırlı indeks yenileme denemesi, başarılı tam yenileme olmadan kurulum yok, imza doğrulaması kapatılmaz. Önceki SHA doğrulama yolu, FFmpeg/ffprobe, görüntü-ses ve OCR güvenlik testleri korunur. Altı izole regresyon PASS; değişen iki YAML ve shell sözdizimi doğrulandı. Gerçek GitHub CI bekleniyor; playlist, manifest, 22 parça, arşivler, yetki kuralları ve zamanlayıcı değişmedi.

- #1585 ilk PR/branch Offline CI 51844485782 / 51844469994 aynı tek statik regresyonda durdu: FFmpeg 1200s komutunun YAML içinde birebir bulunması bekleniyordu. Yardımcıya taşınan aynı zaman sınırı ve imza güvenliği yeni gerçek çağrı üzerinden doğrulanır; önceki diğer güvenlik denetimleri korunur. Altı yeni test standart Makefile hedefine eklendi. İzole mevcut assertion ve altı yeni regresyon PASS; tam CI yeniden çalışacak.


### 25.12.2026 — Hugging Face kaynak arama API kabul yolu
#1585 MAIN `6e72577ec18c472b95e1788f5166e33796ac5fcf` üç zorunlu test PASS (Security 51846308846, Offline 51846308916, Package A 51846308807); iki gerçek FFmpeg kurulumu da imzalı Ubuntu kaynağından geçti. Mevcut Hugging Face kabulü yalnız sabit model kimliğiydi. Resmi Hub API'de bağımsız tarayıcı gözlemi: tek açık, kapısız, etkin ve tam kimlikli stanfordnlp/sst2 veri deposu döndü. Mevcut MAIN kaynak kontrolünde bu sabit nötr arama doğrulanacak; içerik/medya indirilmez, geniş arama yok, erişim reddi/429 güvenli kaydedilir ve bekleme sonraki MAIN'e taşınır. Üç izole regresyon ve Python sözdizimi PASS. Gerçek MAIN runner makbuzu beklenir; tam kaynak kapsamı ve yayın kabulü değildir. Playlist, 22 parça, arşivler, güvenlik ve zamanlayıcı değişmedi.


### 26.12.2026 — #1586 Hugging Face gerçek MAIN API makbuzu
#1586 MAIN `a503332b6d3f2dc3d7a4ff65a7afd52f16e7be46` Security 51848154858, Offline CI 51848154804, Package A 51848154736 (offline-contract ve main-readonly) PASS. Gerçek MAIN kaynak işi 160294448663: `PUBLIC_NEUTRAL_DATASET_SEARCH_VERIFIED`, stanfordnlp/sst2, 1 sonuç, yanıt SHA-256 `b4ea36fb6b7ffcf200b2fbcfd28d642e552f40420e8db86c46d8ea6eb5688c1a`. Artifact 17873221882 bağımsız indirildi; ZIP SHA-256 `e81ff5b570e3677fbc3fd7e78bace24900276a13639e8806ebe79177f6104e1f`, source-live-receipt.json SHA-256 `8f9c210c1442acb02362dc35f9e9a7c3f6389900f9de758b35cb8e5cafded904` doğrulandı. Hugging Face sabit model kimliğinin ötesinde gerçek sınırlı nötr veri deposu API arama kanıtı kabul edildi; tam kapsam/yayın araması ve dağıtım yetkisi kabulü değil. Bu koşuda katalog erişimi 23/27, yayıncı bağlantıları 7/8; önceki başarılı kayıtlar korunur, bu koşu tüm kaynakların canlı kabulü değildir. Kanal keşfi, playlist, 22 parça, arşiv, yayın yetkisi değişikliği yok.


### 26.12.2026 — Launchpad kaynak arama API kabul yolu
Mevcut Launchpad kabulü yalnız sabit Ubuntu dağıtım kimliği. Resmi Launchpad API `projects?ws.op=search&text=launchpadlib&ws.size=5` bağımsız tarayıcıda 5 benzersiz, etkin, açık ve özel olmayan proje satırı ile toplam 15 sonucunu bildirdi; bu yalnız nötr metadata sorgusu. MAIN kaynak kontrolüne sabit sınır (5 satır, 256 KiB), benzersiz kanonik proje kimliği/doğru API ve web bağlantısı, public/active doğrulaması, 403/429/503 kontrollü kayıt ve bekleme aktarımı eklendi. Sonuç bağlantıları veya sayfalama izlenmez, proje dosyası, medya ve kanal yayını okunmaz; tam kaynak kapsamı ve yayın kabulü değildir. Üç izole regresyon ve Python sözdizimi PASS. Gerçek MAIN runner makbuzu bekleniyor. Playlist, 22 parça, arşivler, güvenlik ve zamanlayıcı değişmedi.


### 26.12.2026 — #1588 Launchpad gerçek MAIN API makbuzu
#1588 MAIN `04c736ec516092fdf07e5853f4e5c5ec00c58b3a` Security 51851404534, Offline CI 51851404577, Package A 51851404556 (offline-contract ve main-readonly) PASS. Gerçek MAIN kaynak işi 160304884666: `PUBLIC_NEUTRAL_PROJECT_SEARCH_VERIFIED`, 5 açık proje satırı, bildirilen toplam 15, yanıt SHA-256 `e402c1b4f21e371a7e15cfd6690c5f34e459b7b6d47745292c157ddafb80cf19`. Artifact 17874128298 bağımsız indirildi; ZIP SHA-256 `58d9000114089685f15d92539a8a737f7cb4e001a28b03f887f14f57ef04c6dc`, source-live-receipt.json SHA-256 `ba9316780660a1e34e61867c0c49639373551864795d11f8ece77ce43d83b508` doğrulandı. Launchpad sabit dağıtım kimliği ötesinde sınırlı gerçek nötr proje API arama kanıtı kabul edildi; tam kapsam, gerçek yayın araması ve dağıtım yetkisi kabulü değil. Bu koşuda katalog 19/27 (1 HTTP503, 7 kontrollü bekleme), yayıncı bağlantıları 8/8; #1587 koşusunda 27/27 erişim sağlandı. Beklemeler atlanmaz. Kanal keşfi, playlist, 22 parça, arşiv ve yayın yetkisi değişikliği yok.


### 26.12.2026 — SourceForge gerçek REST kimliği ve Bitbucket açık sorgu gözlemi
Mevcut SourceForge kanıtı sabit açık HTML sayfasıydı. Resmi Allura REST `https://sourceforge.net/rest/p/sevenzip` bağımsız tarayıcıda sevenzip/7-Zip; değişmez kimlik `50c218025fcbc909b58b271b`, açık, etkin ve kanonik proje URL’siyle doğrulandı. Mevcut MAIN kaynak kontrolü bu sabit REST kimliğini 256 KiB sınırla doğrular; 403/429/503 kaydedilir, bekleme korunur, reddi aşmak için aynı origin HTML’ye dönüş yok. Araç, dosya, medya veya bulunan bağlantılar takip edilmez. İki izole regresyon + sözdizimi PASS; gerçek MAIN kanıtı beklenir. Ayrı Bitbucket sabit workspace filtre sorgusu 0 sonuç döndürdü, bu kaynak arama kabulü değildir; ek boş sorgular yapılmadı. Tam kaynak kapsamı, gerçek yayın araması, playlist/22 parça, arşiv ve yayın yetkisi değiştirilmedi.


### 26.12.2026 — #1590 SourceForge gerçek MAIN REST makbuzu
#1590 MAIN `3d1575bbd1b6bba93da8fc008e79cce8747c64f4` Security 51854415335, Offline CI 51854415255, Package A 51854415302 (offline-contract ve main-readonly) PASS. Gerçek MAIN kaynak işi 160314554786: `PUBLIC_PROJECT_REST_IDENTITY_VERIFIED` (sevenzip), yanıt SHA-256 `629d58847d570168c2ae5ccdea6d7f72753497580ae4d5d5b45711eecf6eea41`. Artifact 17874619822 bağımsız indirildi; ZIP SHA-256 `b336661650d83eea486fda51334bab3cd03f6202faec179f12cc5933be54c828`, source-live-receipt.json SHA-256 `fb083b9035b23e354f4d0c681934952fb326dff4a9335ed1fdb93676beb25d6d` doğrulandı. SourceForge HTML ötesinde sabit gerçek REST kimliği kabul edildi; tam kaynak kapsamı, yayın araması ve dağıtım yetkisi kabulü değildir. Bu koşuda katalog 27/27, yayıncı bağlantısı 8/8; tam yayıncı kabulü yine açık. Kanal keşfi, playlist, 22 parça, arşiv ve yayın yetkisi değişikliği yok.


### 26.12.2026 — OWNER kalan kaynak işleri toplu kabul altyapısı (15 madde)
#1591 MAIN `0a8ffb82f5d01131d0c24e560efd747bacbed435` Security 51855686225, Package A 51855686130, Offline CI 51855686181 PASS; SourceForge kanıt kaydı tamamlandı. Bir toplu değişiklik: (1) Raw GitHub/GitHubusercontent/jsDelivr/Statically mevcut `source_setup_pinned_file` motoru MAIN’e bağlandı; sabit eski commit `d958809c972620b94404be477168c178a5fa3fcc`, Global/macOS.gitignore Git blob `e5328c061b39eb6a3ab3a4310a2a0a0dfb3b2ec8`, 904 bayt, SHA-256 `7f5b14d9528c1aa2bf5f5071f6ef2bf41815282b14a2f7e0b0946c6c50d99c72` bağımsız GitHub tree/bilinen baytla eşleşti. 3 ayrı origin; githubusercontent ortak raw-host kanıtı, dördüncü bağımsız istek değil. (2) GitHub Pages, Codeberg Pages, Cloudflare Pages mevcut gerçek dağıtım doğrulayıcısı eşsiz HEAD title ve SHA-256 ile MAIN’e bağlandı (GitLab Pages çözülmüş karşı kontrol tekrarlanmadı). (3) CodeFloe/GitGud sabit resmi proje API rotaları, Framagit aynı-origin gereksiz ikinci çağrının kaldırılması, Gitee 10919030 açık depo kimlik kontrolü; gerçek MAIN makbuzları beklenir, dış 401/403/429/503 engelleri korunur. (4) Pastebin/Rentry/Dpaste yalnız mevcut açık dokümanlar; dpaste ilk hata + ikinci başarı doğru ayrılır, aynı-origin 403/429/503 durdurulur; onaylı paste kimliği/kataloğu yok, tam kabul değil. (5) Yayıncı link kontrolü kayıtlı roster, gerçek aynı-host 200 ve HTML MIME, sınırlı gövde ve SHA-256 ile bağlandı; canlı yayın güncelliği/dağıtım yetkisi kabul edilmez. Legal-IPTV repo 750553387 tam ağaç `550016fcc816606e962e0f8a542631e089aa7a95` (truncated=false), 1498 video ve 21 kamera blobu, bağımsız canlı TV kataloğu yok; içerik okunmadı. Codeberg cross-run cooldown ayrı teknik paket; SearXNG 429, Disroot/SphinxRoot 403, GitVerse/GitFlic yetkili API, Brave/YouTube anahtarı ve Bitbucket boş arama açık kalır. Altı yeni + 17 mevcut izole çevrimdışı regresyon PASS, sözdizimi PASS; bir kapsamlı inventory testi yerel çalıştırılmadı, gerçek CI bekleniyor. Kanal/medya erişimi, playlist/22 parça, arşiv, güvenlik, zamanlayıcı ve üretim yetkisi değişmedi.


### 26.12.2026 — #1592 toplu gerçek MAIN kanıtları ve üç ortak düzeltme
#1592 MAIN `cd1ca17a920180cd47efc70f0f1235bcd344b07f` Security 51857928343, Offline 51857928296, Package A 51857928314 (offline-contract + main-readonly) PASS. Gerçek kaynak işi 160325883442 artifact 17875429740 bağımsız indirildi; ZIP SHA-256 `cb63961809adf2c930d23f31759ed83f5834d01a7834b3052f1547c6a299637d`, source-live-receipt.json SHA-256 `4d957ffb65a9871912fcd915ddf63f00c766255753b4620b6269969cace94ca9`, pagination SHA-256 `46b23d87a993f86149a6e3f35bbed4476b2f3b21799f6bef4ab4c13f872b1ca8` doğrulandı. 3 ayrı CDN 904 bayt ve aynı doğrulanmış SHA/Blob, GitHubusercontent ortak raw-host alias; 3 Pages gerçek dağıtım kimliği ve hash; CodeFloe, Framagit, Gitee gerçek sabit proje kimliği PASS. Pastebin API dokümanı, Rentry ana sayfası, Dpaste ana sayfası olumlu; Dpaste GET yazma uç noktası HTTP405, GitGud public kimlik yanıtı arşiv alanı olmadığından eski denetimde eşleşmedi. 8/8 yayıncı resmi bağlantısı gerçek HTML ve SHA ile doğrulandı; 27/27 kaynak dokümanı erişildi. Tam kanal araması ve canlı güncellik/dağıtım izni doğrulanmadı.
Aynı toplu PR’da üç gerçek kalan sorun: Codeberg anahtar/versiyon, sayfalama ve varsa aynı-host Forgejo yolunda önceki güvenilir MAIN artifact’inin 429 bekleme son tarihi hash ile taşınır; aktif bekleme sıfır sorgu, eski 429 zaman bilgisi yoksa 60 saniyelik muhafazakâr politika (sunucudan alınmış süre değil); ilk kimlik sorgusu tekrar edilmez. Security Gate `PACKAGE_A_READONLY_SCOPE_CHANGED` hatasından sonra korunan workflow MAIN ile bayt eşit tutuldu; Codeberg ilk adımda yalnız anahtar varlığını kaydeder, mevcut restore sonrası sayfalama adımında tek preflight tamamlanır. İzin, tetikleyici ve yayın kilitleri değişmedi. GitGud `47086`, grup `145528`, `gitgud/ggdl.io` açık API’de bağımsız doğrulandı; eksik archived alanı aktiflik kanıtı sayılmaz. Dpaste resmi https://docs.dpaste.org/api/ dokümanı POST `/api/` ile paste oluşturulduğunu belgeliyor; yalnız doğru doküman GET’ine geçildi, POST, paste ID ve içerik erişimi yok. 63 yeni/mevcut izole regresyon + sözdizimi PASS; bir tam modül import çevresi testi yerelde atlandı, gerçek zorunlu testler beklenir. Codeberg 429 dış sağlayıcı kabulü açık, sistem artık deadline’ı güvenli şekilde uygulamayı hedefler. Playlist, manifest, 22 parça, arşiv, keşif, güvenlik ve zamanlayıcı değişmedi.


### #1593 MAIN gerçek kaynak kabul kanıtı (26.12.2026)
MAIN `9f58b4fad479e8c284909d70053ffeac6ba8425e`; Offline CI `51860017013`, Security Gate `51860017015`, Package A `51860017003`: üçü PASS (PR ve branch kontrolleri de PASS). Paket A gerçek read-only job `160332562286`, artifact `17876854971`, ZIP SHA-256 `3bb92e5c3ed827e5a8de37e1d536c2a1b80fb1a6c403f493a47c5b5046404f7b`; source `c3f07185d3f2b7e9058deb22c8f649768a04cea6b92a81bd58886626c914f9b0`, pagination `0e91c1fb8923d2deeabe5f4b64194f3afe96ef8157805a421a41ba7d894ef26a`, credentials `7e1024cea9aa0cb9088b8c32833a181d24d212361a88726bea3671ca420830ae` bağımsız indirildi ve doğrulandı. Önceki gerçek MAIN artifact run 51857928314 doğrulandı; korunan workflow önceki MAIN ile bayt eşit.
- Codeberg: credential ve pagination COOLDOWN_ACTIVE, sıfır sayfa/satır; rate_limit_encountered=false; credential/pagination retry_not_before=1798239115, source=1798239129 (eski zamansız 429 için 60 saniye muhafazakâr politika yeniden hesaplandı; sunucu tarafından verilen zaman değildir). Bekleme koruması kanıtlandı, API token yok ve tam arama kabulü açık.
- GitGud: FIXED_PROJECT_IDENTITY_OK, 1 gerçek sorgu, `gitgud/ggdl.io`, namespace 145528, SHA `a72063a2fa1241b5ceda889147eed8136e2f1681178db6738a53fa401eb3dd34`; archived alanı yok, archival_status_verified=false; tam arama kabulü açık.
- Dpaste: ana sayfa ve resmî `https://docs.dpaste.org/api/` GET SETUP_FIXTURE_OK; API dokümanı gözlendi. Paste okuma/yazma, API erişimi veya seçim kabulü yok.
27/27 katalog dokümanı ve 8/8 yayıncı bağlantı kimliği erişim kanıtı; yayın güncelliği ve dağıtım izni kanıtlanmadı. Yayın/keşif/playlist/manifest/22 parça/arşiv/güvenlik/zamanlayıcı değişmedi. Diğer harici erişim engelleri ve gerçek kanal/cihaz kabulü açık.


### 26.12.2026 — Üç OWNER komut motoru kabul maddesinin toplu uzlaştırması
MAIN `4291c7bc9f0349930327a17fab35c0664d7f8fc1`, üç zorunlu test PASS. #1428 gerçek sohbet iki komutlu önizlemesi 51617720111/job 159545541879, fiziksel yazım değil. Tarihsel gerçek MAIN komutları: #1161 1 ve #1164 3 kesin kayıt silme; #1358 130 ve #1361 125 arşivden geri ekleme; #1485 127 kayıt taşıma. İlgili merge, makbuz ve başarılı MAIN kontrolleri state.json'da. #1361 revert_positions boş; yeni kaynak ekleme veya fiziksel URL onarımı kabulü olarak sayılmaz. Önceki işlemler yeniden yapılmadı.
Bağımsız güncel MAIN Package A job 160337669153 artifact 17878272671 ZIP SHA-256 `1511d5592561089ba3850ff5594559a429dca3039dfe51625c4371a5e28a1cbe`, package-d SHA-256 `e93dfbcb70abdaf8813ba1758d664454a7d19806b4172588af53a10d2ec54f8b` indirildi/doğrulandı. Ana playlist SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`: 18.058 kayıt, 22 parça, 17 kategori, 0 sayaç hatası, 0 hatalı kayıt. #1485 ile ana playlist, yetki makbuzu ve 23 parça/manifest blobu toplam 25 dosya eşit. Cihaz kabulü değil.
Gerçek üretim sonrası finisher artık yalnız Git ağaç eşitliğine dayanmaz: güncel MAIN'den 22 parçayı, manifesti ve yetki makbuzunu ayrı ayrı blob hash'i/bayt ile okur; eski playlist SHA ile bağlar, mevcut üretim bütünlük doğrulayıcısını çalıştırır. Geçerli squash birleştirmesi ancak aynı base ve exact tree ile kabul edilir. Git olay/PR/üç test ve OWNER yayınlama kilitleri korunur. Gerçek geçici Git reposu ile readback ve 15 hedefli regresyon PASS. Yeni fiziksel işlem, playlist değişikliği, kanal keşfi, yeni kaynak veya URL onarımı yapılmadı; kesin işlem hedefi ve korumalı eylemler için mevcut gerçek kanıt gereklidir. #1428 açık — bu teknik ve tarihsel kanıt, yeni gerçek sohbetten uçtan uca fiziksel kabul değildir.


### 26.12.2026 — OWNER tek seferlik iki FAVORİLER kaydı karantina taşıması
OWNER kişisel cihazından 24 TV 1 1080P FHD ve 24 TV 3 720P HD çalışmıyor bildirdi; yalnız FAVORİLER 2–3 sıralarındaki kayıtları ÇALIŞMAYANLAR sonuna taşıma emri. MAIN gerçek 18.058 kayıt ve 22 parçadan yerelde bütün sonuç doğrulandı. FAVORİLER 128→126, ÇALIŞMAYANLAR 139→141; 0 silme/ekleme, URL/logo/diğer kayıtlar korunur. SHA-256 sonuç 48a7c7bc68963d2223032ec895a9cc75690e5bc3d8d899c7b2bd781883b58bae. Yalnız ana playlist, 0000 ve 0014, manifest ve yetki makbuzu değişebilir. Bu PR yalnız tam hash-bağlı tek işlem yetkisi ve mevcut sohbet motoru güvenli uygulama yolu; genel kurulum, keşif, medya, diğer fiziksel yazım kilitleri ve tüm zorunlu testler aynen korunur. 17 yerel odak testi PASS, gerçek MAIN kopyasında mevcut bütünlük doğrulandı. Yayınlanmadı; OWNER sohbet dalı ve ayrı gerçek fiziksel PR, test/merge/geri okuma beklenir. Bağımsız üç günlük sağlık arızası iddia edilmez.


### #1597 gerçek OWNER sohbet → fiziksel MAIN işlemi (26.12.2026)
#1428 comment 8079378469 (Madsc55 OWNER), run 51866408921 job 160353079897 başarılı; ilk sohbet head 241391507ba8b23bcd74d67db4c03d8e1f574119, #1598 sonrası aynı beş doğrulanmış blob ile head b571ef75660f118ed7bec520f980ffdd9c0c36e7. #1597 üç zorunlu PR testi PASS, gerçek hızlı move yolu çalıştı. MAIN `bffd1f772d3c829a83cf1ac713939b94daa42602` tree `6ffd3f873a29c07cff9df7a0265304f1cc572c98`. 24 TV 1 1080P FHD ve 24 TV 3 720P HD FAVORİLER’den ÇALIŞMAYANLAR sonuna taşındı; FAVORİLER 128→126, ÇALIŞMAYANLAR 139→141, 18.058 toplam / 22 parça, URL/logo/diğer kayıtlar korunur. Gerçek MAIN baytları, beş dosya ve bağımsız Package D artifact 17881020515 ZIP SHA-256 `e9828455ad7144587b226edc24e7b9a04c622419144331d36ee2fddcd7249d96`, receipt SHA-256 `772eacbf91f42b107ab2d9533e2a207ad7e7d4a46fac7a2f8959c707bcd81cfa` doğrulandı; sayaç ve hatalı kayıt 0. Cihaz oynatma kabulü değildir, üç günlük bağımsız sağlık arızası iddia edilmez. MAIN Security ve Package A, Playlist Safety Invariants PASS; MAIN Offline CI iki tarihsel üçüncü gün testinde FAIL (eski playlist pinine yeni MAIN verildi); bu iki test kesin tarihsel Git snapshot'a taşındı, 3 ilgili yerel test PASS. Yeni fiziksel işlem tekrarlanmaz, mevcut tek-seferlik yetki eski playlist SHA'ya bağlı ve tüketilmiş. #1428 yeni sohbetten gerçek taşıma ve MAIN geri okuma kanıtı tamam; yeni kaynak ekleme ve gerçek URL onarımı ayrıca açık.

### 2026-12-26 — #1599 MAIN ve kalıcı OWNER taşıma yolu
- #1599 MAIN `c605b2fdc4f387f7c167ed940735275e20dd375f`: Offline CI 160363604239, Security Gate 160363603262, Package A 160363603333/160363603612 PASS. Önceki iki tarihsel test gerçekten kapandı.
- Tek seferlik altyapı PR'ı gerektirmeyen, yalnızca açık OWNER komutuna bağlı mevcut aktif kanaldan aktif kategoriye veya ÇALIŞMAYANLAR'a en fazla 10 kesin kaydın taşınması: mevcut MAIN commit, playlist blob/SHA256, sıra/isim/kayıt hash'i, değiştirilmemiş OWNER issue #1428 yorumu, ayrı doğrulama, 22 parça ve aynı günlük ağ kapsamı. 685/48 ve yabancı kapsamlar korunur; URL/ekleme/silme/keşif/arşiv/medya kilitleri kaldırılmaz. Zorunlu 3 PR kontrolü korunur.
- İzole gerçek MAIN kopyasında art arda iki taşıma, 18.058 kayıt, 22 parça, 5 aday dosya, ilgisiz kayıt ve günlük kapsam korunması; 5 yeni regresyon ve 15 mevcut proposal testi yerelde PASS. Gerçek yeni taşıma yapılmadı, canlı hız/üretim kabulü iddia edilmez. Önceden birleşmiş 24 TV iki kaydı tekrar taşınmadı.

### 2026-12-26 — Yedekleme ve veri güvenliği, tek paket
- #1600 gerçek MAIN Package A/B/C artifact 17881902758, ZIP SHA-256 `23b488b1b8155fecd33798148c9fb4e7aad0018b697124ac7fd4a7cd7de3d629`: 257+23 arşiv kaydı ve 152 karar anahtarla doğrulanmış; ayrı özel kasa `MISSING_OR_UNVERIFIED_EVIDENCE`. Drive güncel şifreli ZIP doğrudan indirildi, SHA-256 ve ZIP CRC ve üç şifreli arşiv manifest hash'i eşleşti; yeni doğrudan anahtarlı Drive restore iddia edilmez. Önceki OWNER eşdeğer kabulü korunur. İki Drive revizyonu hâlâ keepForever=false, geçmiş Stage4 keepForever=true; hiçbir Drive dosyası değiştirilmedi.
- Gerçek #1600 18.058 kayıt / 22 parça ve üç doğrudan Drive şifreli dosya ile 27 dosyanın izole no-clobber atomik rename SONRASINDA süreç SIGKILL(-9): tamamlanmış dizin değişmeden yeniden kabul edildi, her bayt ve 22 parça geri okundu, kaynak aynı kaldı, tanınmış stage temizlendi. Yeni gerçek veri kanıtı önceki iki pre-promotion kesintiden farklıdır; canlı üretim kesintisi iddiası değildir.
- Karar motoru: doğrulanmış gerçek arşiv kayıtlarının URL kimlikleri ve karar indeksini mevcut filtre ve aday havuzunda ağ erişimi olmadan test eden yeni MAIN salt-okunur makbuzu hazırlayan kod. Gerçek anahtarlı MAIN makbuzu henüz bekleniyor. 18 yerel test PASS. Yeni canlı kanal araması, fiziksel playlist, arşiv, workflow değişikliği yok.

### 2026-12-26 — Drive kalıcı saklama ve #1602 gerçek MAIN kanıtı
- #1602 MAIN `485135b43cc016ba4060011ee7c46a4075b204cc`: Offline CI 160383501303, Security Gate 160383500790, Package A 160383501900/160383502199 PASS. Artifact 17883661574 ZIP SHA-256 `bb80aba8bff8d56034af125338851e68b98ff713ce2b566eae0a4c8142274c86` doğrulandı. Gerçek anahtarlı karar filtresi 152/152 karar, 280/280 arşiv oluşumu, 43/43 izole aday engeli, 0 kaçan kayıt, 0 ağ erişimi. Salt-okunur runtime filtre kanıtı tamam; canlı keşif entegrasyonu kabulü değildir.
- 26.12.2026 05:08 TSİ: iki mevcut Drive ZIP'inin kendi dosya kimlikleri altında SHA-256 doğrulanmış birebir yeni sürümü oluşturuldu ve orijinal revizyonları **Daima sakla** işaretlendi. Drive revizyon API'sinden dört revizyonun (iki orijinal ve iki güncel) `keepForever=true` olduğu ve iki güncel dosyanın SHA-256 ve boyutlarının öncekilerle eşit olduğu doğrulandı: kurtarma 195220 bayt, tarihsel karar 22035701 bayt. Tarihsel Stage4 kalıcı işareti zaten true; tekrar işlem yok. Dosya içeriği, paylaşım ve playlist değişmedi.
- Doğrudan Drive anahtarlı restore için önceki OWNER eşdeğer kabulü geçerli; doğrudan anahtarlı çalıştırma yeni olarak kanıtlanmadı. Ayrı özel kasa `MISSING_OR_UNVERIFIED_EVIDENCE`; #1602 atomik promotion sonrası izole gerçek 27 dosya/22 parça/3 şifreli arşiv kurtarma PASS, gerçek canlı üretim kesintisi kabulü değil. #1428/#905 tam kabul açık. Kanal arama, URL değiştirme, playlist veya workflow değişikliği yok.


### 26.12.2026 — #1604 güncel MAIN sistem mekanizmaları ve üç görev defteri denetimi
- GitHub MAIN `722909729cf91458f39e7196fb683210be489122` birebir salt okunur kopyası: 2.954/2.954 takipli dosya, 779 kod/yapılandırma dosyası (177.961 satır), 583 Python, 126 JSON. Python AST, JSON, 69 YAML iş akışı/125 job ve bir shell dosyası hatasız; TODO/FIXME/NotImplementedError/placeholder/stub eşleşmesi yok. Mock/dummy kullanımları test veya gerçek kanıt korumalarıdır. MAIN workflow güvenlik denetimi `MAIN_WORKFLOW_FILE_LOCK_PASS`, beklenmeyen yazım 0; `test_playlist_invariants.py` PASS, 18.058 kayıt/22 SHA-bağlı parça, ana SHA-256 `48a7c7bc68963d2223032ec895a9cc75690e5bc3d8d899c7b2bd781883b58bae`.
- 08:23 TSİ salt okunur yeni imzalı koşu 26 Aralık 13:52 TSİ itibarıyla henüz gözlenmedi. #1597 gerçek açık OWNER iki kayıt taşıması, 22 parça üretim ve bağımsız MAIN readback geçerlidir; genel otomatik playlist üretimi ve sağlık-kararlı taşıma/birleştirme kapalıdır. Bu kontrollü kilitler kod stubları değildir ve canlı kabul henüz açık.
- #1604 MAIN Offline CI run 51934499019 ve Production Security Gate run 51934498830 SUCCESS, Package A run 51934498865 FAILURE; özel Drive kurtarma job 160571139846 `iam.serviceAccounts.getAccessToken PERMISSION_DENIED` aldı, Drive okuma başlamadı. Mevcut iki Drive dosyası ve klasörün servis hesabı okuyucu izni, iki dosyanın SHA-256 değerleri doğrulandı; dosyalar, paylaşım ve playlist değiştirilmedi. Önceki OWNER eşdeğer kabulü geçerli; gerçek doğrudan anahtarlı Drive restore, ayrı özel kasa ve canlı üretim kesinti kabulü açık. Bu denetim #1604 kırmızı koşusunu kapatmaz ve #905/#1428 nihai üretim kabulü değildir.
- İptal edilen işler kapsam dışı; hiçbir keşif, yayın kontrolü, URL değişikliği, otomatik üretim, taşıma veya merge kilidi açılmadı.


### 26.12.2026 — Kanonik playlist oluşturucusunun atomik yedek/kurtarma düzeltmesi
- #1605 üç PR testi PASS, GitHub native otomatik squash MAIN `b8308e5022f5b190f5a4f8668b43c89b360a5cfc`, üç görev defteri blobları birebir; MAIN Offline CI 51938065900, Security Gate 51938065866, Package A 51938065901 SUCCESS. Bu genel otomatik sağlık taşıması veya doğrudan Drive restore kabulü değildir.
- Mevcut `playlist_parts_manager.build()` fiziksel izin sonrasında doğrudan kanonik dosyayı yazıyordu; eski parça kaynağı hash ile bağlanmıyordu. Gerçek eksik giderildi: exact before SHA, değiştirilemeyen/birebir yerel kurtarma kopyası, fsync'li geçici dosya ve atomik rename, bağımsız readback; önceki fiziksel izin kilidi korunur. Başarısız veya stale üretim kaynağı reddedilir.
- Gerçek izole uygulama: MAIN `4dc9dbb0bc410fddda65f28663b3eb67192c3698` kanonik kaynak SHA `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`; mevcut 22 parça üretim sonucu SHA `48a7c7bc68963d2223032ec895a9cc75690e5bc3d8d899c7b2bd781883b58bae`, 18.058 kayıt, yedek önceki kaynakla birebir. Üç yeni hedefli regresyon PASS. Yeni canlı MAIN playlist yazımı veya otomatik sağlık hareketi yapılmadı; genel otomatik üretim iş akışı kilitli, gerçek canlı kabul açık; güncel #1604 doğrudan Drive IAM engeli ayrı.


### 26.12.2026 — OWNER toplu yedi medya kabul maddesi; tek salt okunur gerçek çalışma
- #1569–#1571 teknik motorları tekrar kurulmadı. 23 Aralık #1552 gerçek 205 bağımsız kalite URL'si, 210 Türkçe konuşma ipucu URL'si mevcut; yeni timestamp/FPS/açılış, kesin yayıncı markası ve bağımsız altyazı dili ayrı kabul.
- Mevcut kapsam 1.589 kayıt/1.226 URL. DASH: 7 kayıt, 6 farklı adres, bağımsız doğrulanmış resmi DASH kaynağı 0; üçüncü taraf beş adres üç gün HTTP404, biri eksik örnek. MPTS: 18.058 mevcut kayıtta program numarası etiketi yok, önceki 830 kalite denemesinde doğrulanmış çoklu program/PID yok. Bu iki motor teknik olarak hazır; gerçek kabul bilinmeyen kaynağa erişerek uydurulmaz.
- İLKE TV mevcut exact position 217, record SHA `b088cb0a979cfc95dcb398d5490b12d30ee869bdb49e26b912ccb61b6b3a01a8`, URL SHA `7a9a514c7b93bf56a0223dfdcf289822429772e1b47eb12a06e40508a134bfa7`; daha önce üç gün AV ve iki tam kalite örneği kaydı var. Resmi haber sayfası ve bağlı official player zinciri güncel exact HLS bağlantısını, gerçek anahtarlı arşiv/karar dışlamaları ise deneme kapsamını doğrulamadan medya erişimi yapılmaz. KANAL B mevcut arşiv dışlama nedeniyle yönetilen yeni örnekten çıkarıldı.
- Yalnız bu exact mevcut haber kaynağında tek MAIN push-owner koşusu: iki ayrı bounded, redacted 20s ölçüm, AV timestamp, decoded-frame FPS, açılış, bitrate, ASR/OCR, resmi yayıncı bağlantısı, gerçek WebVTT varsa bağımsız Türkçe classifier. Üç offline doğrulama PASS; kabul makbuzu gerçek MAIN job sonrası bekleniyor. Fiziksel dudak senkronizasyonu timestamp ile iddia edilmez. Yeni keşif, yayın kopyalama, açık medya dosyası, playlist/arşiv/otomasyon değişikliği yok.


### 26.12.2026 — #1607 gerçek MAIN medya kabul ölçüm makbuzu
- MAIN `f41cdf2b56b7bd88600aacc7997f3f5bf17e501b`: Offline CI 51944281817, Security Gate 51944281843 ve Package A 51944281815 SUCCESS; gerçek OWNER medya job 160601952086, artifact 17910522044 ZIP SHA-256 `970610fe56b202be0eb841d6292992769a92ceee526f724450dc64cc0222e19e`, JSON SHA-256 `bca9703bbd4f5ca312658b2ddcac8804e104f352488a363947e4d8f1f9836cb7` bağımsız indirildi ve doğrulandı. Tam redacted makbuz `v2/reports/owner-media-engine-acceptance-20261226.json`.
- İLKE TV mevcut exact record/URL: güncel resmi yayıncı sayfası ve bağımsız resmi player exact HLS bağlantısı doğrulandı; gerçek anahtarlı dışlama filtresinden sonra iki farklı bağımsız 20 saniye capture, aynı tek AV program, 0 kalite bayrağı. Ses/görüntü timestamp başlangıç farkları -0.082/-0.098 sn, bitiş -0.061/-0.077 sn, ortak süre 20.419/20.403 sn; timestamp kabulü PASS, fiziksel dudak senkronu iddia edilmez. 1920x1080, 25 decoded-frame FPS, 4.527.734/4.527.538 video bps, açılış 1.622/1.716 sn. Türkçe ASR konuşma güveni 0.9851/0.9915, iki sample PASS.
- OCR kesin kanal markası iki örnekte görülmedi; bağımsız sayfa/URL kimliği doğrulanmış olsa da yayın görüntüsünden tam kimlik kabulü açık. Altyazı track sayısı 0, NO_RENDITION; Türkçe altyazı kabulü yok. DASH 6 doğrulanmamış üçüncü taraf adres, 5 tarihsel HTTP404; resmi kaynak 0. MPTS exact program numarası kaydı yok, ölçülen mevcut yayın tek program; DASH/MPTS canlı kabul açık. Yeni kanal keşfi, fiziksel playlist/22 parça, arşiv veya otomatik taşıma değişimi yok. 7/7 kapanış iddiası değil.


### 26.12.2026 — İlk gerçek zamanlanmış Step 7 imzalı sağlık koşusu
- 08:23 TSİ (`23 5 * * *`) kontrollü salt okunur iş akışının ilk uygun gerçek koşusu 51943272786, event schedule/MAIN/attempt 1, GitHub başlangıç kaydı 14:47 TSİ (zamanlayıcı gecikmesi), head `3d9b3801b6daac78e49e75e93eb49e111a41055d`. Observe job 160598475388 ve archive-diagnostic job 160600675754 SUCCESS. Kayıt defteri ve RUNNER logunda `STEP7_SCHEDULED_SINGLE_SIGNED_DAY_VERIFIED` doğrulandı.
- 1.589 kayıt, 1.226 farklı URL: kayıt 546 OK, 935 UNCERTAIN, 108 günlük DEAD; URL 380 OK, 765 UNCERTAIN, 81 günlük DEAD. Günlük DEAD kalıcı arıza kararı değildir. Güncel playlist SHA-256 `48a7c7bc68963d2223032ec895a9cc75690e5bc3d8d899c7b2bd781883b58bae` ve önceki onaylı 22 parça yapısı değişmedi. İmza/çıktı dört artifact bağımsız indirme SHA-256 doğrulandı; standalone imzalı payload ile daily report birebir.
- İmzalı makbuz artifact 17910471979 (JSON SHA `e845244254fbc5b3f248d0698fe07f68e73d7abc6d9d55bcc444e30b036f4a52`), storage review 17909674836 (JSON SHA `a8e14ec2597c5439899a2030df9b718fac75819b99f29ff530fcb1d3224bb2e4`), chain-reset 17910547779 (JSON SHA `2db5f4d1d16f11f0c8710901a233e378d775a9e8e7d54b5a82a5554c3e30fb8d`) exact dosyaları stream-health-history altında saklandı. Günlük imza gerçek; önceki iki imzasız manuel gün geriye dönük imzalanmadı. History reset true, tamamlanmış durable dry-run gün 0, bugün standalone imza doğrulandı; otomatik hareket/birleştirme ve aday oluşturma kapalı. İlk zamanlanmış koşu kabulü artık tamam; durable zincir/otomatik karar kabulü ayrı açık. Yeni keşif veya fiziksel değişiklik yok.


### 26.12.2026 — Toplu kalan OCR/altyazı kabulü, #1609 MAIN takip kapanışı
- #1609 otomatik MAIN squash `36e6e23557e6c9421497a7a1542b959639ac4f8e`, üç PR ve üç MAIN kontrolü PASS (Offline CI 51950335499, Security Gate 51950335547, Package A 51950335570), imzalı sağlık üç makbuzu birebir, playlist değişmedi.
- #1608 tamamlanmış gerçek AV timestamp/ASR/yeni kalite ölçümleri yeniden kabul için çalıştırılmaz. Kalan OCR ve altyazı için exact mevcut İLKE TV (URL SHA `7a9a514c7b93bf56a0223dfdcf289822429772e1b47eb12a06e40508a134bfa7`) ve TRT HABER (URL SHA `4c5ca8294e02df6c52a7c406378996158a28df835cd85d3385b0a77a09221beb`), ikisi de 26 Aralık gerçek imzalı sağlık makbuzunda OK. Resmi publisher sayfası exact bağlantı kanıtı ve authenticated dışlama ön koşulu; bilinmeyen bağlantıda media fetch yok.
- Yeni tek seferlik MAIN salt okunur follow-up: üç video-only kare, dört logo-köşe kırpımı, exact OCR markası (stacked logo dahil), iki farklı capture ve farklı kare SHA gerekir; gerçek WebVTT varsa bağımsız pinned Türkçe sınıflandırıcı. 4 yerel test PASS, gerçek follow-up sonuç makbuzu bekleniyor. Bu OCR-only kanıt önceki ASR ile aynı-capture tam kimliği uydurmaz. DASH/MPTS uygun gerçek örnek yok, ayrı açık. Yeni keşif, yayın kopyalama, playlist/22 parça/arşiv/otomasyon değişikliği yok.


### 26.12.2026 — #1610 gerçek OCR/altyazı takip sonucu (MAIN)
- MAIN `ef0f207feca35b0154619072666c4c51e6764909`; üç PR ve üç MAIN kontrolü PASS (Offline CI 51951526272, Security Gate 51951526326, Package A 51951526101). Gerçek owner-ocr-subtitle-followup job 160624683930, attempt 1, success; artifact 17913652012 ZIP SHA-256 `58cef1cc4bd495e2f5a9f2a93ebc27ae1f8d9f25f09d979328955a5f6a3fd12d` ve JSON SHA-256 `965363810e26a7bc2333dc0adf5774b7db2419a28d55ca23416ca4ceed1024e4` birebir doğrulandı; redacted makbuz `v2/reports/owner-ocr-subtitle-followup-20261226.json`.
- İLKE: exact resmi yayıncı/player adresi doğrulandı; iki farklı gerçek video-only capture, toplam 6 kare ve 24 OCR denemesi. Bir capture'da exact marka bir karede bulundu, diğerinde bulunmadı. İki bağımsız OCR kanıtı koşulu sağlanmadı; OCR tam kabul ve aynı-capture tam kimlik açık. WebVTT NO_RENDITION; Türkçe altyazı kabulü açık.
- TRT HABER: yayıncı sayfası okundu ancak mevcut liste URL'sinin exact player source doğrulaması başarısız; media capture ve subtitle denemesi yapılmadı. Kaynak eşleşmesi açık, canlı OCR/altyazı kabulü verilmedi. Bu durum kanalı çalışmıyor yapmaz. Önceki #1608 ses/kalite/timestamp kabulü korunur; DASH/MPTS uygun doğrulanmış kaynak yok, açık; perceptual lip-sync ayrı açık. Yeni keşif, yayın kopyalama, fiziksel playlist/22 parça/arşiv/otomasyon değişikliği yok.


### 26.12.2026 — #1611 sonrası yeni TRT HABER resmî kaynak kanıtı
- #1611 MAIN `9513328f828e56d02abd6a95f8c9e23e4849cdaf`, üç MAIN kontrolü PASS (Offline CI 51953130829, Security Gate 51953130818, Package A 51953130815). Önceki İLKE ve TRT 1440p kısmi/başarısız OCR kabulü korunur, yeniden çalıştırılmaz.
- Bağımsız 26 Aralık HTTPS metadata-only gözlem: resmî TRT HABER sayfası exact player src ile master manifesti gösterdi (page SHA-256 `e5f85df6b016b610ac5f14f76a1ab51cf90f90a3b08dbdda88cfc7d28c865198`, master SHA-256 `6f56181b3884c0826fb9e94eff0d6fc964e912972bf1be8c57b44d461700722e`). Master mevcut 720p ve 1080p kayıtlarını listeliyor; önceki master_1440p adresi listelenmiyor. Altyazı rendition ilanı yok; bağımsız altyazı kabulü verilmiyor. Yerel denetim yalnız sayfa/master metadata; stream/segment indirilmedi.
- Mevcut 720p (position 345, URL SHA `fd47978b37ad69740dbde58b2c8e53fc05e4ffc6fec651380007237a096abf40`) ve 1080p (position 1267, URL SHA `f4953401db258c27a0de01d4972ad26d95cd330b401de820e2954067e530428c`) kayıtları 26 Aralık gerçek imzalı sağlık koşusunda OK. Sadece exact source link'i tekrar doğrulanırsa tek seferlik MAIN OCR ölçümü; iki farklı capture/kare gereklidir. 8 odak test PASS (4 yeni + 4 önceki). Yeni keşif, URL değişikliği, physical playlist/22 parça/yayın/arşiv/otomasyon değişikliği yok. Tam medya kabulü bekliyor.


### 26.12.2026 — #1612 gerçek TRT HABER OCR koruma sonucu (MAIN)
- MAIN `d443d8049f3cd52b34d95a44a566afc6f90c7542`; üç PR ve üç MAIN kontrolü PASS (Offline CI 51968136384, Security Gate 51968136401, Package A 51968136374). Gerçek owner-trt-variant-ocr job 160676965293 attempt 1 başarıyla bitti. Artifact 17919657711 ZIP SHA-256 `960575ef678445af48dc8896d8c5d71425133411b9492574ce5ac23a3c2c45bf`, JSON SHA-256 `7338138fa696fa05c4c4445366f12f7156a2c52f85bd82b2ffe99ad54fd446ce` birebir doğrulandı; redacted makbuz `v2/reports/owner-trt-variant-ocr-20261226.json`.
- Her iki exact mevcut kayıt AUTHENTICATED_EXCLUSION_BLOCKED. Resmî ana manifest URL SHA `76b663c6a225827812a66ad78808eba26c4015588574faeced73684c8fc48d53` doğrulanmış dışlama kümesinde; kod kaynak/manifest isteği öncesinde durdu. Belirli arşiv veya karar kaynağı ayrıştırılmadı. 720p/1080p kayıtlarının kendilerinin arızalı veya arşivli olduğu iddia edilmez. Önceki bağımsız HTTPS metadata-only gözlem geçerli, ancak runner kaynağı doğrulanmış/medya kabulü yapılmış sayılmaz.
- Sıfır capture; OCR, aynı-capture kimlik ve altyazı kabulü false. Güvenlik dışlaması aşılmadı, eski İLKE ve 1440p taraması tekrarlanmadı. Yeni keşif, URL değişikliği, fiziksel playlist/22 parça/yayın/arşiv/otomasyon değişikliği yok. Tam medya kabulü açık; yeni doğrulanmış uygun kaynak olmadan tekrar çalıştırılmaz.


### 26.12.2026 — #1613 sonrası yeni TVNET gerçek kaynak ve birleşik kimlik kabulü
- #1613 MAIN `c486e9d5e1030ec04e51f65b2f1c15da9b09aeb7`, üç MAIN kontrolü PASS (Offline CI 51969963228, Security Gate 51969963235, Package A 51969963216). TRT doğrulanmış dışlama engeli korunur, yeniden çalıştırılmaz.
- Bağımsız 26 Aralık HTTPS metadata-only gözlem: TVNET resmi canlı yayın sayfasındaki exact video source `https://www.tvnet.com.tr/canli-yayin` içinde mevcut playlist adresine eşleşti; page SHA-256 `532791ed0351c126f863c0df1dec735b888c1a6fce7dfd1965e931a8ffb8718a`, HLS master SHA-256 `8fb238ade272d51a7f651d96aa39a96da646a729070c1062cffbe1e5aa6a3630`. Tek variant, master'da altyazı rendition veya şifreleme ilanı görülmedi; segment indirilmedi, altyazı kabulü yok.
- Mevcut YEDEKLER position 1377, record SHA `a1d28422b194944afb5d8eb7fc19efa87a3a017ebd001f805d7c43b9343a2807`, URL SHA `9837791759889078ced6b6da31f282014546f750cdfec7e29c20b0ba6113dfbd` gerçek 26 Aralık imzalı sağlık koşusunda OK. Yeni tek koşu exact kaynak/kimlik/ASR/OCR aynı-capture kabulü için; archive/decision dışlama önce doğrulanır, iki bağımsız örnek ve farklı OCR kare hash'i şart. Önceki kalite/timestamp kabulü yeniden sayılmaz; perceptual lip-sync, DASH/MPTS, gerçek altyazı açık. Yeni keşif, URL değişikliği, playlist veya 22 parça yazımı yok.


### 26.12.2026 — #1614 gerçek TVNET birleşik kimlik sonucu ve yalnız eksik temiz örnek
- MAIN `96ec03064fd794926db8176f183b2de16d694be0`; üç PR ve üç MAIN kontrolü PASS (Offline CI 51974233356, Security Gate 51974233295, Package A 51974233268). Gerçek job 160696241504 attempt 1 success, artifact 17921837805 ZIP SHA-256 `83caa507bae8b4b43f9040b2bde9217b7d169153726449eada0fe90a5879db24`, JSON SHA-256 `4c96492cc2817c4adf68266426f0226ba30851222ed9e6347e1dd2686d01f8ff` birebir doğrulandı; redacted makbuz `v2/reports/owner-tvnet-identity-acceptance-20261226.json`.
- Exact TVNET resmî yayın kaynağı runner'da doğrulandı. İki farklı tam 20 saniyelik örnekte aynı AV program, 5 farklı eşleşen OCR kare SHA (3+2), Türkçe ASR .9898/.9871 ve AV timestamp aligned gerçek ölçüldü. İkinci örnekte SILENCE_INTERVAL bulundu; mevcut tam kabul koşulunda yalnız ilk örnek temiz. Önceki makbuz strict OCR/ASR/yayıncı tam kabul false değerleri korunur: gerçek gözlem var, strict kapanış yok. Perceptual lip-sync, altyazı, DASH/MPTS ayrı açık.
- Yeni dar tek seferlik MAIN koşusunda önceki gerçek temiz sample SHA `46381faa7b847e964b705e40a39a05a981fac2fec76071bb3ae62b981edd20be` exact JSON hash/source ile korunacak. Yalnız bir yeni temiz, farklı capture/kare ve aynı AV program gerekli; en çok iki deneme, ilk uygun örnekte dur. Flagged önceki örnek tekrar kabul edilmez; kalite/kimlik şartı gevşetilmedi. 74 odak/güvenlik test PASS; arşiv/karar dışlaması ve exact publisher doğrulaması ön koşul. Yeni keşif, URL değişikliği, physical playlist/22 parça/yayın/arşiv/otomasyon değişikliği yok.


### 26.12.2026 — #1615 gerçek tamamlayıcı TVNET kimlik sonucu (MAIN)
- MAIN `bbcb8790c1f9618ff0a750f95d90bb128efab6b7`; üç PR ve üç MAIN kontrolü PASS (Offline CI 51975865491, Security Gate 51975865478, Package A 51975865677). Gerçek owner-tvnet-identity-completion job 160701462312 attempt 1 success. Artifact 17923430477 ZIP SHA-256 `a4ee5a62a46d7f7ea4ec95e5e272b6eaef2815a3126dfdd4509a639a7744fffb`, JSON SHA-256 `e425fa9b586c510d7ae2644f3943f3e7d7e2b7b91d2041ca736d4e77c1dc0d9a` birebir doğrulandı; redacted makbuz `v2/reports/owner-tvnet-identity-completion-20261226.json`.
- Exact TVNET resmî kaynak tekrar doğrulandı. İki yeni farklı tam 20 saniyelik temiz AV örneği kaydedildi; aynı AV program, boş kalite bayrakları, Türkçe ASR .9899/.9953 ve AV timestamp aligned. Altı video karesi, 24 OCR denemesi, sıfır exact marka eşleşmesi. Önceki 2 gerçek OCR pozitif örnek/5 farklı eşleşen kare ve 2 ASR örneği korunur; toplam 4 farklı gerçek konuşma örneği, 3 temiz AV örneği, 2 OCR pozitif örnek. Tekil motorların gözlemlenmiş canlı ASR/OCR kanıtı mevcut, ancak iki ayrı temiz örnekte birlikte marka+konuşma strict koşulu sağlanmadı; kabul false. Önceki temiz örnek exact hash ile tutuldu, önceki SILENCE_INTERVAL örneği kabul için yeniden kullanılmadı.
- Yeni kabul sample SHA null; full broadcaster/same-capture kimlik açık. Altyazı, DASH/MPTS ve perceptual lip-sync ayrı açık; önceki kalite ve AV zaman kabulü yeniden sayılmaz. Yeni keşif, URL değişikliği, fiziksel playlist/22 parça/yayın/arşiv/otomasyon değişikliği yok. Yeni doğrulanmış kanıt olmadan aynı medya koşusu tekrarlanmaz.


### 26.12.2026 — #1616 sonrası 7 medya analiz motoru gerçek kanıtlarının toplu ayrıştırması
- #1616 MAIN `d3589f17ea6755fa25b41f865c7dec98e38fbbff`; üç PR ve üç MAIN kontrolü PASS (Offline CI 51978140689, Security Gate 51978140629, Package A 51978140630). `v2/media_engine_live_evidence.py` beş mevcut gerçek runner JSON makbuzunu exact SHA/source/run/playlist ile doğrular ve farklı sample SHA'larını sayar; aynı örnek farklı yayıncıya karıştırılmaz. Deterministik rapor `v2/reports/owner-media-engine-live-evidence-reconciliation-20261226.json`, SHA-256 `e13c4ee03e2b94da4b72ab8728f78c81b00fc670cfb01a5b1eb23d914b7ac932`, ağ isteği 0.
- 7 kalem: 4/7 gerçek motor kanıtı mevcut (AV timestamp ölçümü, bağımsız resmî kaynak+marka/speech gözlemi, ayrı ASR/OCR canlı gözlemi, kalite ölçümü). Strict tam kabul 1/7 (yeni kalite ölçümü); 3 kısmi (perceptual lip-sync, aynı-capture temiz yayıncı/OCR+ASR birleşik kabulü), 3 uygun gerçek giriş yok (DASH, MPTS/PID, altyazı dili). Bunlar birbirine eklenmez; 1 tam + 3 kısmi + 3 açık = 7.
- TVNET: 4 ayrı gerçek Türkçe konuşma, 2 distinct OCR pozitif örnek/5 farklı eşleşen kare, 2 aynı-capture gözlem; yalnız 1 temiz aynı-capture örnek. İLKE ile toplam 6 gerçek Türkçe ASR ve 6 AV timestamp aligned örnek; eski SILENCE_INTERVAL bayrağı korunur. Standalone motor gözlemi ile strict üretim kabulü ayrı; strict kapı değişmedi, yayına alma yetkisi verilmedi. Yeni discovery, canlı tekrar tarama, URL/playlist/22 parça/arşiv/otomasyon değişikliği yok.


### 26.12.2026 — Kayıtlı GitFlic/GitVerse iki kaynak için gerçek public Git HEAD entegrasyonu
- #1617 MAIN `cca902219b3871d7aa688670743114429b732006`, üç MAIN kontrolü PASS (Offline CI 51986558642, Security Gate 51986558789, Package A 51986558754). Medya analiz motoru gerçek kanıtları korunur. Mevcut kayıt dışı kanal keşfi yapılmaz; üç uygun gerçek medya girişi bekliyor.
- Gerçek bağımsız yerel HTTPS Git advertisement GET + git ls-remote --symref HEAD iki sabit resmî public depoda başarıyla eşleşti: GitFlic `gitflic/documentation` HEAD `2a62464bb87fe5f056cd17ef2121c869c49ea988`, 4481 byte, SHA-256 `e1f7afdfd1446b9e2ac8c1cbcc1b792bf9cfa7bb431005ccb7644cc50263fb75`; GitVerse `gitverse/rest-api-description` HEAD `f302cbef9a0e738d982ffdcaca9b94612aa53402`, 435 byte, SHA-256 `ed8ec43b402576b652f78daffe93d27f1662363c9c36cd014a30339f74285b1f`. İkisi de HTTP 200 ve smart Git advertisement MIME. Kodu klonlama/execute, geniş arama, token veya özel depo erişimi yok.
- Var olan kaynak kurulum motoruna `source_public_git_heads.py` sabit read-only HEAD route bağlandı; gerçek pkt-line/HEAD doğrulaması, 429/servis cooldown, tek istek, no-auth/no-redirect, exact provider/endpoint/receipt kontrolleri. MAIN Package A normal source receipt artık homepage/docs yerine bu iki gerçek Git HEAD route'u kullanır; aynı provider için fallback tekrar yok. 107 odak source/contract testi PASS, 18.058 kayıt/22 parça PASS. GitFlic native REST ve GitVerse API resmî dokümanlarında token gerekliliği mevcut; konfigüre API erişimi, arama kapsamı ve canlı katalog kabulü false. Gerçek MAIN source receipt bekleniyor. Yeni keşif, URL değişikliği, playlist/arşiv yazımı veya otomasyon değişikliği yok.

### 26 Aralık 2026 — #1618 gerçek MAIN GitFlic/GitVerse kaynak kanıtı
- MAIN `c5e1e6af28d307cbb6dd942aafc9e6658aa45cc0` üzerinde Offline CI [51991567763](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51991567763), Security Gate [51991567737](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51991567737) ve Package A [51991567758](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51991567758) PASS. Gerçek MAIN job 160750780343, artifact 17928918996; ZIP SHA-256 `2e2fb1b1d26e64da7918ae309aad5a3447db32349bac0f11f9f1d091d9f402fd`, source-live-receipt.json SHA-256 `7e8d3d20dfb67c5387975507c78d50f109fd7c24a64433b14badc67dbfbf4707` doğrulandı.
- GitFlic ve GitVerse sabit resmî depo HEAD advertisement gerçek MAIN sonucu `PUBLIC_GIT_HEAD_ADVERTISED`; iki revizyon, byte sayısı ve SHA-256 değerleri bağımsız yerel GET + ls-remote kanıtıyla birebir aynı. Her sağlayıcıda tek istek; API token erişimi, tam arama, kanal keşfi ve yayın yetkisi kabul edilmedi. Playlist değişmedi. Kapsam: yalnızca public Git HEAD okuma kabulü. Makbuz ayrıntıları state.json içindeki owner_gitflic_gitverse_public_head_main_receipt_20261226 kaydında.

### 26 Aralık 2026 — GitLab Pages / SourceHut kayıtlı gerçek okuma yolları
- #1619 MAIN `683ec64c8c8ca3a612b8b18ca8c9417cdd3e62d9`, üç MAIN kontrolü PASS (Security 51993105739, Offline CI 51993105683, Package A 51993105694); önceki GitFlic/GitVerse gerçek kanıtları korunur.
- GitLab Pages eski 24 Aralık sabit gerçek deployment kimliği HTTP 200 ve SHA-256 `5784fd92b4bf82d4915933d8517a9a8de21b68c2a3532551ad5067780458a478`. Ancak mevcut MAIN normal kaynak makbuzu sıkı deployment doğrulamasına bağlı değildi. Var olan parser sabit deployment yolu normal receipt'e bağlandı, endpoint/host/title/hash/kapsam doğrulamaları güçlendirildi. SourceHut mevcut sabit scdoc HEAD okuma yolu aynı sınırlı Git advertisement motoruyla normal MAIN ve OWNER neutral contract'a bağlandı; fallback, clone veya yeni arama yok.
- Güncel yerel iki güvenli okuma `DNS_UNVERIFIED`; bağlantı başarısı iddia edilmedi, güvenli DNS/TLS kapısı değiştirilmedi. 122 odak test PASS; tarihsel iptal edilmiş ülke kayıtlarının offline envanter testi OWNER iptal filtresini doğrulayacak şekilde düzeltildi. Gerçek MAIN kaynak makbuzu bekleniyor. Yeni keşif, yayın ekleme veya playlist/arşiv değişikliği yok.

### 26 Aralık 2026 — #1620 gerçek MAIN GitLab Pages ve SourceHut okuma kanıtı
- MAIN `c380d6c49b9cd057e6c2dd8cfef693c05b17e59a`, üç zorunlu MAIN kontrolü PASS (Security 51995161115, Offline CI 51995161082, Package A 51995161093). Gerçek job 160762203706 artifact 17930775526: ZIP SHA-256 `42f88d7bb67fc0c26d8b5b29ad41874e418fdfbccba83de49d1baefe1dbe6261`, source-live-receipt.json SHA-256 `620cf2c04177ced9b5ddee6c6174a44ef51fafa09f45314d8478948bbfc36af7`, head ve salt-okunur kapsam doğrulandı.
- GitLab Pages: `PAGES_DEPLOYMENT_OK`, sabit resmî deployment site başlığı ve SHA-256 `5784fd92b4bf82d4915933d8517a9a8de21b68c2a3532551ad5067780458a478` 24 Aralık gerçek bağımsız kanıtla aynı. SourceHut: `PUBLIC_GIT_HEAD_ADVERTISED`, sabit scdoc HEAD `3187b438ca5432bf7c97f68a53875409e374c5bd`, 5267 byte, SHA-256 `90488c29548fd38ee50fdc19c2dde6258cd2c0a1052c150387ddc55cdad7e65a`, tek istek. Yerel DNS_UNVERIFIED sonucuna rağmen gerçek MAIN güvenli okumalarda iki başarı gözlendi; bypass yok.
- Bu yalnızca kayıtlı public deployment / Git HEAD erişim kabulü; API kapsamı, kanal araması, yayın yetkisi ve yeni keşif false, playlist değişmedi. Ayrıntı state.json owner_gitlab_pages_sourcehut_main_receipt_20261226.

### 26 Aralık 2026 — Etkin OWNER görev kapsamı uzlaştırması
- 23 Aralık OWNER ülke iptali ve önceki saatlik iptal kararları, eski 89 maddelik planın değişmez 27 kilitli madde kanıtından ayrı etkin yürütme kapsamına bağlandı. 64 (AZ/TM/KZ/UZ/KG) ve 87 (saatlik sağlık/kalite) **iptal**; 63 Türkiye açık kapsam, KKTC iptal. 37, 49, 55, GS TV/KANAL D2 özel görevleri yeniden açılmaz.
- 27 tarihsel kilitli madde, 25 etkin kalan kilitli başlık (63 daraltılmış). Günlük 08:23 TSİ salt-okunur gözlem ayrıdır, saatlik otomasyonu geri getirmez. Mevcut kaynak filtreleri, playlist, kanıtlar ve operation locks değişmez. Yeni canlı yetki/production kabulü yok. OWNER komut durum raporu artık iki sayıyı ayırır.

### 26 Aralık 2026 — Mevcut medya kabulü için üç sabit resmî sayfa uygunluk kontrolü
- #1617'deki mevcut 7 medya başlığı gerçek kanıtları korunur (1 sıkı tamam, 3 kısmi, 3 uygun girdi yok); tekrar ölçülmez. TGRT Haber, Habertürk, Diyanet TV mevcut kapsamda, yerel resmî HTML okuması DNS_UNVERIFIED oldu.
- #1622 bazlı tek gerçek MAIN push'ta var olan salt-okunur Package A makbuzuna üç sabit resmî HTML sayfanın exact mevcut kayda bağlanma kontrolü eklendi. MIME başlık öncesi ağ güvenlik koruması, yalnız HTML byte okuması, yönlendirme yok, hash-bound mevcut 18.058/22 ve Türkiye kapsamı; sonuçta yalnız kayıt/adres hash ve taşıma/altyazı işareti. Manifest, medya, altyazı içeriği veya yeni kanal isteği yok. 73 odak test PASS. Gerçek MAIN uygunluk makbuzu bekleniyor, canlı kabul iddiası yok.

### 26 Aralık 2026 — #1623 üç resmî sayfa uygunluk makbuzu (negatif sonuç)
- MAIN `6ce03fb063888d1bb3f6a8c589cddfc9333c1f70`, [Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/52002032550), [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/52002032637), [Package A](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/52002032567) PASS. Gerçek artifact 17933287265 ZIP SHA-256 `dfb51f07ec0e22a0884b9d4a158c2eace177501f7fd4f96405d3705af07d6bcc`, source-live-receipt.json SHA-256 `b6a30856351e94504f42f88ecd5aa5a660b74bcb537e89384a572d4117f678c8` ve exact MAIN/salt-okunur kapsamı doğrulandı.
- TGRT Haber, Habertürk, Diyanet TV resmî HTML erişimleri başarılı; sırasıyla 10, 9 ve 6 mevcut kayıtla birebir bağlantı denetimi. 25 kayıt, 0 exact mevcut yayın bağlantısı, 0 sayfa altyazı markup ipucu. HTML sayfası kanıtı yayının veya altyazı/MPTS/DASH kabulünün yerine geçmez. Yerel DNS hatası MAIN'de aşılmadı; bağımsız doğru ortamda aynı güvenli yöntem başarılı oldu.
- #1617 sıkı medya kabulü değişmedi: 1 tamam, 3 kısmi, 3 uygun girdi bekliyor. Aynı üç sayfa testi yeni kanıt olmadan tekrarlanmaz. Manifest, medya, altyazı isteği; yeni kanal keşfi ve fiziksel yazım yok. Ayrıntılar state.json owner_existing_media_eligibility_main_receipt_20261226.
