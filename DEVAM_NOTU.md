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

- [Katalog incelemesi](v2/reports/package8-catalogue-review-20261222.json) için 35 aktif kaynağın içeriği yeniden alındı. SHA-256 değerleri #1525 MAIN kaynak raporuyla eşleşti. Ortak motor 72.276 satırdan 1.899 farklı adres adayı çıkardı. Ana liste, bağımsız yedek listesi, iki arşiv kopyası ve tarihsel engeller kontrol edildi.
- Tekil dizin eşleşmesi 6, yayıncı sitesiyle eşleşme 4, hedef dil ve kimlik bilgisi bulunan yayın 3. Bu üç kaydın hiçbirinde yalnız Türkçeyi gösteren dil bilgisi doğrulanmadı. Codeberg HTTP 429 verdi. SearXNG ve Forgejo için onaylı sunucu bekleniyor.
- Altı arşiv ve karar girdisi eksik. Güncel yayın izni ve bağımsız yayın kanıtı doğrulanamadı. Canlı ses ve görüntü testi yapılmadı. YEDEKLER'e 0 ekleme yapıldı. 180 boş logo için 67 onaylı kayıtta uygun eşleşme bulunmadı. Liste, parçalar ve manifest değişmedi.

## 22 Aralık 2026 — Tek günlük sağlık özeti ve güvenli katalog ön incelemesi

MAIN `873ac7cd11efe91eed16794ac5b9d29ab54bd472` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51084458320) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51084458284) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51084458656)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- [Önceki taramanın özeti](v2/reports/stream-health-history/2026-12-22-manual-summary.json) 515 hedeften 506'sını kapsıyor. 241 çalışan, 173 belirsiz ve 92 tek günlük kök hata bildirildi. ÇALIŞMAYANLAR içindeki 9 kaydın URL seçicisi nedeniyle kapsam dışı kaldığı MAIN parçalarından kontrol edildi. Kanal bazlı ölçümler ve imzalı günlük kayıt bulunmadığından üç günlük arıza sayacına eklenmedi. Ekleme ve taşıma yok.
- Eksik altı giriş, `DELETED_BROKEN_ARCHIVE`, `DEDUP_ARCHIVE` ve `V2_COMMON_DECISIONS` için birer `_B64` ve `_SHA256` değeridir. Depo seçeneği `v2/config/package8-production-inputs/` altında aynı adları taşıyan üç `.enc` dosyası ve `manifest.json` gerektirir. Eski 28.844 kararın makbuzu güncel karar belgesi yerine kullanılamaz.
- Paket 8'de altı giriş de yoksa ayrı OWNER yetkisiyle yalnızca ilk katalog ön incelemesi yapılabilir. Doğrulanan 257 ve 23 kayıtlık anlık kopyalar, tarihsel engeller, ana liste ve YEDEKLER kullanılır. Yalnızca geçici sayı raporlanır. Eksik karar hafızasıyla medya incelemesi, devam belirteci ve yayınlama kapalıdır. Kısmi veya bozuk girdi işlemi durdurur. Canlı keşif başlatılmadı.

## 22 Aralık 2026 — Mevcut playlist temizlik adaylarının güncel denetimi

MAIN `ee6b12f71f8700fe798826aaaf79fea6a6729bf1` · [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51080316499) · [V2 Main Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51080316301) · [Package A source setup receipts](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51080316244)

18058 kayıt · 22 parça · SHA-256 `016c779c8ccb47831d3765f0abfae6b2bc4589c7533af626b95259b277aad54b`

- #1523 MAIN ve PR üç zorunlu kontrolü geçti; üç defterin OWNER/Drive kabul durumu korunur.
- Aktif kimlik: #1477 eski 36 grubu 0'a indirdi. Güncel 376 aktif kayıtta aynı dolu kimliğe bağlı farklı URL grubu 0. 125 boş/eksik ID'den 15'i aynı adlı farklı URL'li sekiz grupta; bağımsız kimlik ve cihaz kanıtı olmadan yeni ID yazılmadı. EPG iptal.
- YEDEKLER 1.224 kayıt, 180 boş logo. 67 onaylı kayıt ve yerel logo taşıyan 126 mevcut kayıt kontrolünde boş kayıtlar için tam URL/kimlik eşleşmesi 0; yeni logo veya yabancı kayıt değişikliği yapılmadı.
- ÇALIŞMAYANLAR 139 kayıt/102 benzersiz adres. Önceki 58 inceleme adayının hepsi aynı ad ve adresle mevcut; diğer 81 açık. Tarihsel 28.844 kararın makbuzu var, güncel şifreli karar girdisi doğrulanmadı. Yeni kesin arıza kararı, taşıma veya silme yok.
- [Salt okunur kanıt](v2/reports/metadata-cleanup-readback-20261222.json) güncel MAIN ile bağlıdır. Ana playlist, 22 parça, manifest ve arşivler değişmedi; fiziksel kabul/Drive/cihaz açık.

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

Warning: truncated output (original token count: 88279)

## 20 Aralık 2026 — Öncelik 1: güncel MAIN kanıt mutabakatı

Okunan MAIN: `3c0d48ba72a36fca94b29c38c66974298b31983d` (#1479). [Offline CI](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50675486513), [Production Security Gate](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50675486567) ve [Paket A](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/50675486611) SUCCESS. Bu kanıtlar okunan MAIN sürümüne aittir; bu not değişikliğinin kendi CI sonucunun yerine geçmez.

- **Güncel dosya envanteri:** tek ana playlist, 18.058 kayıt ve 22 parça; aktif 376 (ULUSAL-HEPSİ 365), YEDEKLER 1.224, TÜRK ARŞİVİ 446, YABANCI ARŞİVİ 15.872, ÇALIŞMAYANLAR 139, ANA ARŞİV 1. #1477 sonrasında fiziksel dosya değişmedi; #1478 ve #1479 sadece kod/test/kılavuz kapsamındadır. Önceki MAIN ve 334 boş logo/36 açık grup sayıları tarihsel kanıttır.
- **#1477 fiziksel metadata:** 36 aktif farklı yayın kimliği çakışması 0'a indi; aynı yayının kategori kopyalarının kimliği korunur. YEDEKLER'e 153 logo eklendi; aktif boş logo 0, YEDEKLER boş logo 181. Aktif 125 ve YEDEKLER 910 boş TVG-ID alanı otomatik hata sayılmaz; buna EPG veya cihaz kabulü denmez. Yalnız doğrulanmış hedef yayınlar ve özgün logolar; yabancı arşiv ve logo kapsam dışı. [İşlem makbuzu](v2/reports/paket4-ibo-logo-20261220.json)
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

**#880, tarihsel koruma (EPG dışı):** Özgün AV raporu arşivi #14587983768 ve ondan üretilen kilitli plan arşivi #14702596056 ayrı kaynaklardır. İkisinin GitHub SHA-256 değeri doğrulandı; yalnız plan mevcut MAIN’e karşı salt okunur karşılaştırıldı. 685 kilitli kimliğin 562’si tek, 118’i birden çok, 5’i hiçbir URL eşleşmesi vermedi. Eksikler bozuk ilan edilmedi; 118 alternatif grubu korunuyor. Yeniden deneme, yayın, playlist yazımı veya şifreli kasadan geri yükleme yapılmadı; dış kasa kabulü açık. Bu kayıt önceki anonim HTTP 401 engelini giderir. [Kanıt](v2/reports/historical-lock-readback-20261207.json).

**Bölüm 1, ilk toplu kabul (#1149, MAIN #1160 sonrası):** Paket 1 (2–16) mevcut kaynak kanıtları yeniden okundu. Sabit Pastebin/Rentry/Dpaste sayfaları bir kez denendi; bu çalıştırmada üç erişim de başarısız, madde 9 açık. Paket 2 (17–23) çevrimdışı; üretime yeni kanal eklenmedi. Madde 24 manuel kapsamda, zamanlama kapalı.
**Kanıtla doğrulanan özel işler:** #1154’ün 69 işareti fiziksel #1157 ile giderilmiş; aynı dönüşüm eski dosyadan birebir yeniden üretildi. Dört arşiv işaretsiz ve sıralı. #1159 sonrası YEDEKLER 1.375; MAIN 18.484 kayıt ve 22 parça birebir, İBO cihaz görünürlüğü ayrı ve açık. #1160 tek PR zincirinin PR ve MAIN kontrolleri geçti. #1073’ün sekiz tarihsel sayfa başlığı kanıtı alındı, yayın/keşif kabulü değildir. #903 DNS izolasyonu ve #872/#864 kapsam içi tanılama ile #869 doğru yayın adresi ayrımı ağsız test edildi.
**Açık veya kapsam dışı:** #880 koruma girdisinin arşiv indirmesi yetki gerektiriyor (HTTP 401); EPG alınmadı. #860 yalnız eski #852/#853 sürümüne ait; kilitli koşucu değiştirilmedi. #853, #852’nin playlist baytlarını değiştirmedi; GS TV/KANAL D2 için düzeltilen seçim fiziken kabul edilmiş sayılmaz. #961’de EPG dışı bir değişiklik yok. 47–60 ve 72 kilitli; 67–71 iptal. [Toplu kanıt](v2/reports/section1-first-batch-evidence-20261207.json).

**Paket 3, madde 28 (taşıma ve kopyalama, çevrimdışı):** Komut önerilerinde yalnız URL sayıları değil, seçilen kayıtların tam içeriği ve kategori üyeliği de karşılaştırılır. Aynı URL’li fakat adı, kimliği veya oynatıcı ayarı farklı bir kaydın yanlışlıkla taşınması/kopyalanması testte reddedildi. Gerçek kayıt, arşiv, logo ve güvenlik kuralları değiştirilmedi.

**Paket 3, maddeler 25–26 (salt okunur):** `PYTHONPATH=v2:. python -m v2.owner_name_review` YEDEKLER’deki ad biçimi sorunlarını sayar. İsteğe bağlı tek kayıt önizlemesi için playlist SHA-256 ve kategori içi kesin sıra gerekir. Türkçe büyük harf önizlemesi dil veya ad değiştirme yetkisi kanıtı değildir. Mevcut kaynakta 1.341 kayıt kontrol edildi; başında veya sonunda boşluk olan 1 ad bulundu. Adlar, URL’ler, logolar ve arşivler değiştirilmedi.

**Paket 2, madde 23 (çevrimdışı):** Dışa aktarılan öneri, ana listeye yazılmadan önce kaynak ve sonuç SHA-256 değerleri, parça bütünlüğü ve yalnızca YEDEKLER sonuna eklenen kayıtlar üzerinden yeniden doğrulanır. Boş öneri, mevcut listeyi değiştiremez. Bu test gerçek kanal ekleme veya yayın kabulü değildir; madde 24 kapsamında zamanlama açılmadı.

**Paket 2, maddeler 20–22 (çevrimdışı):** Sonuç üretirken kesilen sağlayıcı ortak havuza aday veya kaynak kaydı bırakamaz. Sağlayıcının açıkça raporladığı tamamlanmış kısmi sonuçlar ayrı tutulur. Ana listedeki ve arşivlerdeki mevcut URL’ler ile engelli kayıtlar yeni aday sayılmaz; farklı URL varyantı korunur. Kanal araması, yayın testi, zamanlama ve playlist değişikliği yok.

**Paket 2, maddeler 18–19 (çevrimdışı):** Elle çalıştırılan katalog denetimi kota bekleme süresini kontrol noktasına yazar. Aynı sunucudaki kaynaklar süre dolana kadar bekler; bağımsız kaynaklar durmaz. Sonraki çalıştırma önceki denetimden devam eder. Engelli kaynaklar başarılı veya boş sayılmaz. Paket 1 erişim engelleri açık; canlı arama, yayın testi, zamanlama ve playlist değişikliği yok.

**Paket 1, maddeler 3, 5 ve 6:** Sabit Bitbucket depo kimliği canlı API’de doğrulandı; eski 404 kaydı korunur. Codeberg HTTP 429 verdi ve yeni bekleme kaydı tutuldu. [Pagure’un salt okunur arşiv duyurusu](https://docs.pagure.org/) nedeniyle eski API çağrısı devreden çıkarıldı, yerine ağ isteği açılmadı. GitFlic proje API’si HTTP 403 verdi; [GitVerse REST dokümanı](https://gitverse.ru/docs/developers/public-api/repositories/api-get-repo-info) okuma belirteci istiyor. Kimlik bilgisi kullanılmadı. [Erişim kanıtı](v2/reports/non-tv-source-access-recheck-20261207.json).

**Paket 1, maddeler 11–16:** Hedefli Brave sorgu biçimi, kayıtlı yayıncı YouTube bağlantıları, yayıncı erişim kanıtları, M3U/HLS ayrımı, katalog depo kimlikleri ve ortak motor tek çevrimdışı testte birleştirildi. Açık adaptör haritası boşsa canlı varsayılanlara düşmez; bir sağlayıcının hata vermesi diğerlerini durdurmaz. [Toplu kayıt](v2/reports/non-tv-package1-source-contracts-20261207.json). Canlı erişim ve tam kaynak kabulü açık; kanal araması yok.

**Paket 1, maddeler 1–10:** Kaynak kurulum kanıtları tek çevrimdışı kabul komutunda birleştirildi: `python -m v2.package1_setup_acceptance`. SourceHut üzerinde açık bir deponun Git HEAD ilanı doğrulandı; Git paketi indirilmedi. Sabit örnek kanıtları tam arama kabulü sayılmaz; madde kapatılmadı. [SourceHut kanıtı](v2/reports/non-tv-sourcehut-git-head-20261207.json).

**Paket 1, maddeler 4 ve 6:** Gitea ve Disroot Forgejo’da sabit, kuruluşla sınırlı depo araması; Framagit’te sabit açık proje kimliği doğrulandı. Bu üç kontrol kaynak kurulum kanıtıdır; genel kaynak kabulü veya kanal araması değildir. [Doğrulama kaydı](v2/reports/non-tv-repository-source-checks-20261207.json).

**Paket 1, maddeler 6 ve 10:** Launchpad Ubuntu dağıtım kimliği doğrulandı. Aynı sabit yayın dışı dosya GitHub Raw, jsDelivr ve Statically üzerinden SHA-256 ile birebir doğrulandı. Bu, genel arama veya kanal keşfi kabulü değildir. Kanıt: [Launchpad](v2/reports/non-tv-launchpad-identity-20261207.json), [CDN karşılaştırması](v2/reports/non-tv-pinned-file-mirrors-20261207.json).

**Paket 1, maddeler 3–7 (sabit yayın dışı kaynak kontrolleri):** Codeberg arama HTTP 429; bekleme kaydı tutuldu. Gitea beklenen depoyu döndürmedi, Gitee yanıtı doğrulanmadı, Pagure proje API’si HTTP 404. SourceForge 7-Zip proje kimliği ve Internet Archive sabit koleksiyon araması geçti. Bu kanıt sağlayıcıların tam kabulü veya kanal araması değildir. [Toplu kaynak kanıtı](v2/reports/non-tv-package1-metadata-20261207.json).


**Paket 1, madde 2 (GitLab depo tarafı):** Açık depo kimliği, dosya revizyonu ve o revizyona ait ham dosyanın SHA-256 eşitliği 3/3 canlı kontrolde doğrulandı. Açık proje Snippet’i ayrıca doğrulanmıştı. Kimlik isteyen genel Snippets listesi kabul edilmedi; 2. madde açık. [Depo kabul kanıtı](v2/reports/non-tv-gitlab-public-repository-20261207.json).


**Paket 1, madde 2 (GitLab Snippets):** GitLab’ın el kitabındaki açık proje örneği için canlı API kimliği ve ham dosyanın SHA-256 eşitliği geçti. Bu, kimlik isteyen genel Snippets API listesinin kabulü değildir; madde 2 bundan dolayı açık. [Açık proje kanıtı](v2/reports/non-tv-gitlab-public-project-snippet-20261207.json).


**Paket 1, madde 2 (GitLab ve GitLab Snippets): açık.** Gerçek kamuya açık GitLab depo kimliği doğrulandı. Snippets için yalnız GitLab.com API’ye yetkili salt okunur istek, sabit kamuya açık örnek kimliği ve ham içerik SHA-256 doğrulaması hazır. Kimliksiz Snippets isteği HTTP 401 döndürdü; yetkili uçtan uca kabul yapılmadı ve 3. maddeye geçilmedi. Kanal keşfi ve ana playlist değişikliği yok. [Kabul kaydı](v2/reports/non-tv-gitlab-snippets-acceptance-20261207.json).


**Paket 1, madde 1 (GitHub/Gist kaynak bağlantısı): tamamlandı.** Sabit yayın dışı örneklerle gerçek GitHub depo araması, tam Git ağacı, ham dosya/Git blob eşitliği; Gist liste şeması, kamuya açık Gist kimliği ve sürüme sabitlenmiş ham içeriğin API ile bayt eşitliği doğrulandı (6/6). Türk/Türkî kanal keşfi, yayın kabulü, İBO ve ikinci bölüm açılmadı; ana playlist değişmedi. Kanıt: [kabul kaydı](v2/reports/non-tv-github-gist-operational-acceptance-20261207.json).

Total output lines: 2163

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

## 7 Aralık 2026 — Madde 30 ve güncel fiziksel yayın kontrolü

Çözünürlük etiketleri, doğrulanmış kimliğe ve ölçülen desteklenen video boyutlarına dayanır. 480P SD ve 1440P QHD dahil desteklenen biçimler tek uygulamadan kullanılır; ad veya ölçülemediği bilinen boyut etiket üretmez. 46 odak testi ve toplu test geçti. Daha önce kapatılan 30. maddenin çevrimdışı kapsamı korunur; listeye etiket yazılmadı.

Main `32baa83f` üzerinde yayımdan bağımsız indirilen 18.515 kayıt, depodaki 22 parça ve son işlem makbuzuyla birebir eşleşti. SHA-256 `5f555cd7ffa87b7d3d8fbbd697e06adfb28cce475323cabcbe75fc136c02d06c`. #1095 birleştirme sonrası Offline CI 47724301052, Production Security Gate 47724300932, liste bütünlüğü 47724300897 ve parça derleme 47724300901 başarılı. Bölüm 1 denetiminde 4, 5, 24, 25, 29, 32, 33, 34, 41, 44 ve 45 açık. Kaydedilmiş cihaz sayımı eski SHA-256 sürümüne ait; güncel cihaz kabulü açık. Bölüm 2 kapalı.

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
- Birleşik kısa çevrimdışı test: `.github/workflows/v2-one-shot-final-contract.yml`, run 40965143233, SUCCESS. Python derleme, IBO/yedek bütünlüğü, güvenlik sözleşmesi, dil …18279 tokens truncated…ibo_scan.py` commit `2734c37`: önceki şifreli envanterde bulunan, ana listede olmayan ve yeni taramada kaybolmuş URL'ler yeniden aday havuzuna alınır ve ağ/video/ses testinden geçirilir. `recovered_from_previous_encrypted_inventory` raporlanır.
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

## Bölüm 1 — Ortak kaynak akışının çevrimdışı doğrulaması

Madde 24–25. Yapılandırılmış kataloglardan saklanan yerel M3U dosyaları, ortak aday havuzu ve kaynak kaybı denetiminden aynı komutla geçer. İki kaynaktan gelen eşleşen adayın kökenleri korunur. İkinci kaynak geçersiz HLS içeriğiyle yanıt verdiğinde rapor korunur ve komut hata verir. Bu kontrol kanal araması, oynatma veya üretim kabulü sayılmaz. Tekil yayıncı erişim incelemeleri toplu sistem kontrolünden sonraya bırakıldı.

### 2026-12-08: Paket 1 çevrimdışı koruma, PR #1170

Ana playlist ve YEDEKLER, doğrulanmış silinen/bozuk arşiv ve DEDUP kayıtları, aday kuyruğu ve son ekleme için ortak URL karşılaştırması eklendi. Yol ve sorgu alanları korunur. Yabancı dil, radyo, DRM ve şifre durumu belirsiz kayıtlar son kabulden geçmez. Çevrimdışı regresyon: 421 test; 18.435 ana kayıt ve 22 parça değişmedi. Canlı keşif, otomasyon, yayınlama veya İBO kabulü çalıştırılmadı. Üretim arşiv girdilerinin bağlanması, eski giriş yollarının tam kapsamı ve yalnız eski ham hash olarak saklanan kayıtlar açık. Paket 1 kapatılmadı, Bölüm 2 kilitli.

#1170 ek çevrimdışı kabul: iki eski doğrudan liste yazma komutu kapatıldı. Yeni yayın önerisi iki şifreli arşivin doğrulaması başarısızsa PR açamaz. 425 test geçti; mevcut dedup-readonly-audit dosyaları çakışma raporu, üretim arşivi değildir. Gerçek arşiv kabulü açık.

#1170 Paket 1 ilerleme: dünya kaynağı tarayıcısında kapsam atlama kaldırıldı. Arşivler doğrulanmadan eski tarayıcı ağ kullanamaz. Şifre durumu doğrulanmayan akış ve eski kanıtsız kayıt kabul edilmez. Metadata önerisi artık listeye ekleme üretmez. İki arşiv için SHA-256 ve kimlik doğrulamalı çevrimdışı ön kontrol eklendi. 463 test; 18.435 ana kayıt ve 22 parça değişmedi. İki gerçek üretim arşivinin onaylanmış girdileri yok; çalışma planı 1–12 açık, canlı keşif ve merge yok.


## 2026-12-08 — Paket 1–6 kurulum durumu (PR #1192)

Paket 1–5 kod ve çevrimdışı test altyapısı main dalında; Paket 6 PR #1192 üzerinde iki zorunlu kontrol f977afe için başarılı. 1–62 maddelerinin ayrı ayrı teknik kabul kanıtları henüz tamamlanmadı; 62/62 kapanış verilmedi. Bölüm 2, kanal araması, yayın taraması ve saatlik otomasyon kapalı; playlist değiştirilmedi.


## 2026-12-08 — Kurulum kod ve CI ayrımı (PR #1170–#1195)

- ✅ **40/62 Kod & CI Tamamlandı** — OWNER planındaki paket düzeyi kod/çevrimdışı CI muhasebesi.
- 🟡 **22/62 Canlı Ortam Kabulü Bekliyor** — 13–27, 46–49, 52–54.
- Doğrulanan paket PR'ları: #1170, #1171, #1172, #1173, #1174, #1192, #1194, #1195; #1195 main `4498b459ff5ac4a7555f3b5e63aa7123ed9a2194`, Offline CI 48162011795, Production Security Gate 48162011783 PASS.
- Bu sınıflandırma bağımsız madde bazlı teknik kapanış veya yalnızca canlı kabul kaldığının kanıtı değildir; mevcut teknik açık durumları korunur. Legacy statik CLI denetimi tüm çağrılabilir üretim yollarını kanıtlamaz. Bölüm 2, kanal araması, yayın taraması ve saatlik otomasyon kapalı; playlist değişmedi.


## OWNER — 89 madde + dört issue kanıt ayrımı (toplu kurulum)

Her madde için `kod_kaniti`, `test_kaniti`, `uretim_kaniti`, `kabul_kaniti` alanları state.json içindeki `owner_system_first_plan_20261208.items` ve `issue_evidence` altında tutulur. Boş değer bağımsız kanıtın bu kayıtta kurulmadığını belirtir; eski kanıtlar ve durumlar korunur. Paket CI geçmişi tekil teknik kabul değildir. #880, #693, #853, #905 aynı dört alanla izlenir. Kanal araması, yayın ve mevcut kanal testi, playlist/arşiv yazımı, saatlik otomasyon ve Bölüm 2 kapalı; EPG iptal. Yeni PR testleri doğrulanmadan PASS kaydedilmez.


## OWNER — Paket 4–6 toplu çevrimdışı devam

Mevcut kod korunarak geçersiz adın logo isteğinden önce reddi, sıra/aralık sınırı, karar JSON tekrar anahtarı reddi, 75 sentetik favori grubunun deterministik kimlik planı, DASH pipe-only regresyonu, bozuk rollback makbuzu ve sınırlı playlist/makbuz okuması eklendi. Kanıt referansları state.json içinde ilgili maddelerin dört alanına ayrıldı; yeni CI sonucu henüz doğrulanmadı. 75 gerçek üretim grubu incelenmiş sayılmaz. #853 fiziksel işlem, gerçek S3/kasa/cihaz kanıtı ve diğer eksikler kapatılmadı. Kanal araması, yayın ve kanal testi, playlist/arşiv yazımı, saatlik otomasyon ve Bölüm 2 kapalı; EPG iptal.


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


## 2026-12-14 — MAIN #1379–#1393 / Madde 1, 24 ve 26 görev defteri mutabakatı

Kaynak: `v2/tasks/state.json` → `pr_1379_1392_reconciliation_20261214`, #1393 ile MAIN `0e79c01b18e713cf59df0976bd66fe84a4fc2d9e` üzerine alındı. #1393 exact-head `d7a19253276d3a260e4ef4b16465a9c5f5f4b9fb`: Offline CI 49227992061, Production Security Gate 49227992102, Package A 49227992105 PASS. Önceki MAIN `5b272fb9c8d7de8e6282b18f015082ad21fa8a27`: Offline CI 49226618927, Production Security Gate 49226618869, Package A 49226618893 PASS. Aşağıdaki 15 PR birleşmiştir; kapsamları üretim kabulüyle karıştırılmaz.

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
- #1393 (`0e79c01b18e713cf59df0976bd66fe84a4fc2d9e`): yalnız state.json kanıt mutabakatı; 14 PR ve #860 kapanışı kayıtlı.

#860 sabit PIN değişikliği artık kullanılmadığından merge edilmeden kapatıldı; kapanış yorumu 7689833682. #1392 mevcut checkpoint denetimi ve kesinti regresyonu teknik PASS; gerçek Stage 1/2 canlı kabulü açık.

Güncel fiziksel envanter (#1388): 18.412 kayıt, 22 parça, 15.872 yabancı arşiv, 139 ⚠️ ÇALIŞMAYANLAR. Eski 0/139 notu geçersizdir. Playlist SHA-256 `361e816c21f7c301b33671f3655296ddd01a865ad69f3441c1153fed28ad8525`, manifest SHA-256 `12015535c74bf0db1ff64f33cd6cbdc16be3e1ed799823c77fe0116cc5e37ac7`.

63–89 üretim kabulü: **0/27**; genel sistem yüzdesi değildir. #49224800637 canlı kalite taramasına müdahale edilmedi; sonuçlar uygulanmadı. Playlist, yabancı arşiv, EPG/XMLTV, arşivler ve diğer görev defterleri bu commit ile değişmez. DEVAM_NOTU PR kendi CI/merge kabulü ayrıca doğrulanacaktır.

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


## OWNER — 2026-12-23 kanal keşfi kapsam iptali
Ekran görüntüsündeki 29–34: KKTC, Azerbaycan, Türkmenistan, Kazakistan, Özbekistan ve Kırgızistan kanal keşfi tamamen iptal ve kapsam dışıdır. Önceki planlardaki bu ülkelere ait keşif yükümlülükleri yeniden açılmaz ve kalan iş sayısına dahil edilmez. Bu idari iptal teknik tamamlanma değildir. Türkiye keşfi ve diğer görevler korunur; mevcut kanallar, playlist, arşivler ve canlı işlem kilitleri değişmez. Bu numaralar diğer görev defterlerindeki farklı numaralandırmalara uygulanmaz.

## 23 Aralık 2026 — Adım 7 OWNER yetkisi; mevcut kanallar
#1546 ile altı ülkenin yeni keşfi iptal; Türkiye/diaspora keşfi hâlâ ayrı emir gerektirir. #1544 ağaç denetimi: 2.927 dosya, 752 kod/yapılandırma; ana çalıştırılan kodda TODO/FIXME/NotImplementedError/placeholder ve Python sözdizimi hatası bulunmadı. Eski sağlık kapsamında yabancı YEDEKLER kuyruğunun kontrolü eksikti; yeni tek seferlik read-only OWNER iş akışı exact playlist'e sabitlenir, 41 mevcut yabancı kaydı ve adreslerini dışlar. 1.739 kapsam kaydı; 1.589 güvenli örneklenebilir kayıt (1.226 benzersiz URL); 109 diğer değerlendirme dışı. Mevcut 506 gözlemin özeti yalnız tek günlük kanıttır; kesin arıza/geri dönüş yok. Yerel logo/kimlik eşleşmesi yeniden sayıldı: 0 kanıtlı yazma. Ayrıntı: v2/reports/step7-existing-review-20261223.json. Gerçek yeni koşu, kalite/kimlik ve fiziksel kabul açık; otomatik hareket, zamanlayıcı ve keşif kapalı.


## 23 Aralık 2026 — Adım 7 ilk gerçek sağlık kanıtı
OWNER manuel MAIN [51313473258](https://github.com/Madsc55/MADSC55-TV-V2/actions/runs/51313473258), job 158518360205 PASS, artifact 17655155776 SHA-256 ac2b4c5c4b521bd1444635db97ea8abf1976a4551141768b8b9073f00b41ed6c. Ayrı dosyada hash ve ordinal eşleşmesiyle 1.589/1.589 kayıt doğrulandı: 615 AV çalışıyor, 866 belirsiz, 108 üç aynı gün 404 (kalıcı arıza değil). 1.226 farklı URL: 415 OK, 728 belirsiz, 83 tek günlük hata. Karantinada 15 çalışan, 27 belirsiz, 88 tek günlük arıza; diğer kategorilerde 20 tek günlük arıza (5 ULUSAL-HEPSİ, 1 Favoriler, 14 YEDEKLER). Üç bağımsız güne ait sürekli kanıt yok; 0 kalıcı arıza, 0 taşınan/geri alınan, 0 yeni logo/ID yazımı. 41 yabancı ve 109 diğer kapsam dışı/değerlendirilemeyen. Kanıt: v2/reports/stream-health-history/2026-12-23-step7-manual.json (hash e73c2bb751aa788887fede535b830f77e0be411aa8954ab38f82d096ea889f3c). Bu tek günlük gerçek manuel gözlemdir; imzalı otomatik üç günlük geçmiş olarak sayılmaz. Canlı arama, otomatik taşıma/merge ve günlük/saatlik zamanlayıcı hâlâ kapalı. Adım 7 kalite, dil, kimlik, süreklilik ve logo kabulü açık.

## 23 Aralık 2026 — Adım 7 çalışan yayınların sınırlı kalite incelemesi
#1548'in ilk gün gerçek sağlık kanıtından yalnız AV çalışan 615 kayıt / 415 tam URL kalite örneklemesine hazırlanır. Aynı tek seferlik OWNER iş akışında ayrı READ_ONLY_STEP7_QUALITY değeri; önceki receipt ve canonical SHA eşleşmezse durur. Mevcut sınırlı decoder, FFprobe, FFmpeg görüntü/ses kusuru ölçümleri, ASR/OCR/altyazı ipuçları kullanılır; iki kısa örnek kalıcı süreklilik, yayıncı kimliği veya logo kabulü değildir. Sağlık günü değiştirilmez, arama/zamanlayıcı/taşıma/yazma kapalı. Henüz kalite koşusu gerçekleşmedi.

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
