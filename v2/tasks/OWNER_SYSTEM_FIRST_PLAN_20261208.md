## 22 Aralık 2026 — OWNER kapsam kararı: Google araması, sağlık ve güvenli devam

- Google Custom Search JSON API (madde 23 alt kapsamı) emekli: yeni müşteri kabulü yok, 1 Ocak 2027 kapanış. Yeni kurulum işi, açık kabul veya zorunlu API anahtarı değildir. Brave ve diğer izinli kaynakların açık kabulü ayrı kalır. Önceki Google kayıtları yalnız tarihsel kanıttır.
- Sağlık değerlendirmesi geçici hata nedenlerini korur; farklı günlerdeki kesin ve tutarlı kök hata nedenleri üç gün zincirini kesmez. Aynı gün karışık sonuç, DNS, TLS, timeout ve bağlantı hataları DEAD değildir. URL geçmişi korunur; metadata değişen/çakışan kayıtlar yalnız ayrı inceleme sayacına girer.
- Paket 8 toplam aday sınırı yerine kimlik özetiyle bağlı güvenli 8'li gruplar; yeni OWNER izni ve MAIN manuel tetikleme şartı. Üretim araması, taşıma, otomatik merge ve yayınlama kapalı.
- Forgejo ve SearXNG için adres gözlemleri, KKTC için bağımsız resmi yayıncı dizini katalog envanterinde kayıtlıdır. Doğrulanmamış API veya akış kabulü açık kalır. Fiziksel liste ve arşivler değişmez.

# OWNER — Sistem öncelikli açık işler (2026-12-08)

## 2026-12-09 — OWNER: yalnız V2 kapsamı

2026-12-09 OWNER: yalnız MADSC55-TV-V2 geçerlidir. Eski Madsc TV ile karşılaştırma, kanıt mutabakatı, kurtarma ve eski sistem kabulü kapsam dışıdır. Mevcut V2 playlist ve arşivler, eski kökenli olsalar bile V2 verisidir; hiçbir kayıt veya mevcut güvenlik engeli silinmez.

Madde 55 yürütme kapsamı dışındadır (numarası ve geçmiş kayıt korunur). Madde 50 yalnız V2 verilerine uygulanır. #880/#853 eski sistem mutabakatı veya kurtarma görevi değildir; V2'de mevcut korumalar devam eder. Eski sistemle ilgili önceki açık iş talimatlarının yerini bu karar alır. Kanal araması, yayın ve mevcut kanal testi, saatlik otomasyon kapalı; EPG iptal.


2026-12-08 OWNER: önce sistem kurulumu; kanal taşıma, günlük YEDEKLER düzenleme, gerçek kanal araması ve medya testleri durur. Bölüm 2 ayrı açık emir olmadan başlamaz. EPG ve EPG amaçlı TVG-ID iptal. Mevcut playlist ve arşivler değişmez. 89 çalışma kalemi eski 72/60/63/34 numaralarının yerine yeni bir yürütme kırılımıdır, tarihsel kimlikler ve kanıtlar korunur; tamamlanan alt işler tekrarlanmaz. Kaynakların tam canlı kanal kabulü ikinci bölümde; kurulumda nötr kaynak bağlantısı, fixture ve offline test. Mevcut ortak URL'li kayıtlar silinmez; yeni keşifte normalize edilmiş aynı URL yasak. Farklı path/query korunur, fragment yok sayılır. Arşivlerin doğrulanmış tüm URL indeksleri olmadan ekleme yok. Yalnız yetkili açık Türk/Türkî/diaspora TV; radyo/yabancı/DRM yok. İki zorunlu kapı aynı head PASS olmadan merge yok. Yeni cron yok. #905 yalnız gerçek nihai kabul ile kapanır.

## 2026-12-09 — OWNER öncelik güncellemesi

EPG, Google Drive, S3 ve diğer harici bulut yedekleme/geri yükleme işleri **ASKIDA**. Bileşenler silinmez, yeni geliştirme veya çalıştırma yapılmaz. Önceki kaldırma kararı geçersizdir. Harici kabul işleri kurulum önceliğini engellemez; tamamlandı sayılmaz. GitHub silinen/bozuk/mükerrer URL hafızası, yerel arşiv koruması ve mevcut playlist korunur.

Öncelik: yetkili kaynak arama altyapısı, Türkiye/KKTC/Türkî/diaspora TV kimliği, dünya çapında Türkçe ses ve altyazı (yabancı isimli kanallar dahil), bağımsız logo, gerçek AV ve ölçülmüş kalite, ortak URL engeli. Dil ipucu kabul kanıtı değildir. Farklı URL/çözünürlük korunur. Canlı keşif, yeni medya koşuları, saatlik otomasyon ve fiziksel değişiklik kapalı; önceden yetkilendirilmiş salt okunur denetim kesilmez. Bölüm 2 canlı çalıştırma kilidi korunur; çevrimdışı kod/test hazırlığı yapılabilir.

## 2026-12-09 — OWNER öncelikli ortak URL / MPTS koruma işi (AÇIK)

Mevcut 89 madde yeniden numaralandırılmaz. Bu zorunlu alt iş 1–7, 12, 38, 56, 58, 81–83 ile ilişkilidir. Kurulum kodu ve ağsız regresyonları gerçek keşiften önce tamamlanır; canlı ve cihaz kabulü ayrı kalır.

- [ ] PAT/PMT ile bir URL içindeki farklı programları ve her programın ayrı video/ses PID'lerini tespit et; HLS çözünürlük alternatifleriyle karıştırma.
- [ ] Program kimliğini bağımsız kanal kimliği kanıtıyla doğrula; URL + program numarası tek başına yayıncı adı kanıtı değildir.
- [ ] Her programı kendi program seçicisi ve PID kapsamıyla bağımsız çöz: gerçek görüntü/ses, kesinti/donma, ölçülmüş çözünürlük/bitrate/FPS, tüm desteklenen ses seçeneklerinde ASR, altyazı parçalarında gerçek cue ve Türkçe dil incelemesi. Başka programın AV/dil kanıtı bu programa atanmaz. Sınır nedeniyle incelenmeyen parçalar açıkça eksik olarak raporlanır.
- [ ] Her programın gerçek kanal adını yayıncı/servis metadata, bağımsız marka/OCR ve güvenilir kaynak kimliği ile doğrula; orijinal logo doğrulaması ayrı tutulur. Yayın kesilmişse önceki doğrulanmış program kimliği kullanılabilir, kimlik yoksa silme durur. Türkçe altyazı ses kanıtı değildir.
- [ ] Program bazlı rapor ve regresyon: aynı URL'de TRT 1 başarısız, A/B/C/D başarılı; her programın adı, AV durumu, ses dilleri, altyazı durumu ve kalite kanıtı ayrı görünür. OWNER yalnız TRT 1'i kaldırırsa A/B/C/D kayıtları, seçicileri ve URL korunur; başarısız test otomatik silme yetkisi vermez. Türkçe ses/altyazı kanıtı olmayan yayın otomatik hedef kabulü almaz.

- [ ] Keşif, mükerrer kontrolü, silme/taşıma ve arşiv indekslerinde doğrulanmış program düzeyindeki kimliği koru. Aynı URL + farklı doğrulanmış programlar mükerrer sayılmaz; belirsiz ortak URL otomatik kabul veya silmeye uygun değildir.
- [ ] OWNER yalnız TRT 1'i sil dediğinde yalnız doğrulanmış TRT 1 programına bağlı seçili kayıt arşivlenir. Aynı URL'deki A/B/C/D programları ve diğer yetkisiz kayıtlar korunur; ortak URL tümüyle kara listeye alınmaz. Program düzeyinde arşiv engeli kullanılır. Mevcut URL-düzeyindeki arşiv engelleri yetkisiz biçimde gevşetilmez.
- [ ] Program kimliği, seçici, mevcut arşiv kapsamı veya oynatıcı desteği belirsizse işlem durur; URL düzeyinde toplu silme yapılmaz.
- [ ] Ağsız regresyon: dört programlı ortak URL'de bir programın yetkili kaldırılması diğer üçünü ve URL erişimini korur; tekrar arama yalnız kaldırılan programı engeller; yanlış veya belirsiz seçim fail-closed. İBO Player ayrı program oynatma kabulü gerçek cihazda ayrıca doğrulanır.

Durum: planlanan iş, henüz kod/üretim kabulü tamamlanmadı. Playlist, arşiv, mevcut denetim ve zamanlama değiştirilmez.

## Paket 1 — Kesin keşif filtreleri

- [ ] 1. Ortak URL normalizasyonu
- [ ] 2. Ana liste URL tekrar engeli
- [ ] 3. YEDEKLER URL tekrar engeli
- [ ] 4. DELETED_BROKEN_ARCHIVE tüm URL engeli
- [ ] 5. DEDUP_ARCHIVE tüm URL engeli
- [ ] 6. Aday havuzunda tekil URL
- [ ] 7. Yalnız gerçekten farklı yayın adresi alternatifleri
- [ ] 8. Yabancı kanal keşfini tüm motorlarda kapat
- [ ] 9. Radyo ve yalnız ses elemesi
- [ ] 10. DRM/şifreli ret, bilinmeyen şifre kesin kabul değil
- [ ] 11. TR/KKTC/Türkî/diaspora ortak kimlik filtresi
- [ ] 12. Tüm keşif ve yazma yollarında zorunlu kontrol; arşiv yoksa fail closed

## Paket 2 — Kaynaklar

- [ ] 13. GitHub/Gist tam entegrasyon kabulü
- [ ] 14. GitLab/Snippets yetkili API kabulü
- [ ] 15. Codeberg 429 ve erişim
- [ ] 16. Gitea/Forgejo/Codefloe/NotABug/Disroot
- [ ] 17. Bitbucket/SourceForge/SourceHut
- [ ] 18. Hugging Face/GitFlic/GitVerse/Framagit/GitGud/Launchpad; Pagure emekli kaynak durum yönetimi
- [ ] 19. Gitee/Internet Archive
- [ ] 20. GitHub/GitLab/Codeberg/Cloudflare Pages
- [ ] 21. Pastebin/Rentry/Dpaste
- [ ] 22. Raw GitHub/GitHubusercontent/jsDelivr/Statically
- [ ] 23. Brave ve onaylı arama API'leri
- [ ] 24. Resmî YouTube altyapısı
- [ ] 25. Resmî TV erişim ve kimlik
- [ ] 26. Hedefli canlı TV/IPTV/M3U/M3U8 siteleri
- [ ] 27. IPTV-ORG/Free-TV/Legal-IPTV/SphinxRoot

## Paket 3 — Ortak motor

- [ ] 28. Tek komut ortak keşif
- [ ] 29. Kaynak ve dağıtım yetkisi
- [ ] 30. Güncellik, köken, yayıncı kimliği
- [ ] 31. 403/404/429/503/DNS/timeout yönetimi
- [ ] 32. Kaynak kaybı ve eksik tarama koruması
- [ ] 33. Sınırlı retry/resume
- [ ] 34. Tek aday snapshot
- [ ] 35. Kalıcı karar hafızası entegrasyonu
- [ ] 36. Yetkili otomatik ekleme ve fiziksel yayın zinciri hazırlığı
- 37. **İPTAL (OWNER)** — saatlik otomasyon; yapılmayacak.

## Paket 4 — OWNER ve metadata

- [ ] 38. Kanal komutlarının kalan üretim kabulü
- [ ] 39. Ad/URL/logo/sıra komut entegrasyonu
- [ ] 40. Kategori oluşturma/sıralama/gizleme
- [ ] 41. Kategori kaldırma ve kayıpsız restore altyapısı
- [ ] 42. Sıra/aralık komut doğrulaması
- [ ] 43. Sohbet OWNER komut zinciri
- [ ] 44. Zorunlu hedef kanal logo motoru
- [ ] 45. Yeni kanal ad standardı

## Paket 5 — Arşiv ve İBO

- [ ] 46. DELETED_BROKEN_ARCHIVE bağımsız restore
- [ ] 47. DEDUP_ARCHIVE bağımsız restore
- [ ] 48. Şifreli özel kanal kasası bağımsız restore
- 49. **İPTAL (OWNER)** — AWS S3; Google Drive tek harici yedek.
- [ ] 50. V2 kimlik/karar hafızası ve mevcut arşiv hash bütünlüğü
- [ ] 51. Kayıpsız arşiv ve restore garantisi
- [ ] 52. İBO #693 görünürlük/önbellek/sayaç
- [ ] 53. İBO favori çakışma altyapısı
- [ ] 54. 1000/2000/2500 paket altyapısı kalan kabul
- 55. **KAPSAM DIŞI (OWNER kararı)** — eski sistem mutabakatı yürütülmeyecek.

## Paket 6 — Kurulum güvenliği

- [ ] 56. Ortak filtre/arşiv regresyonu
- [ ] 57. HLS/DASH/FFmpeg ağ izolasyonu altyapısı
- [ ] 58. Yetkisiz yazma/hatalı aday/mükerrer işlem engeli
- [ ] 59. Rollback ve güvenli toparlanma
- [ ] 60. Yeni zincirde tek playlist/parts bütünlüğü
- [ ] 61. Toplu PR, iki kapı ve merge sonrası dosya doğrulama
- [ ] 62. Üç görev defterinde gerçek kanıtla kurulum kapanışı

## Paket 7 — Gerçek keşif (KİLİTLİ)

- [ ] 63. Türkiye tam keşif (KKTC kapsamı OWNER emriyle iptal).
- 64. **İPTAL (OWNER)** — AZ/TM/KZ/UZ/KG keşifleri; mevcut kayıtlar korunur.
- [ ] 65. Avrupa Türk diasporası
- [ ] 66. Dünya Türk diasporası
- [ ] 67. Yabancı isimli Türkçe TV kimliği
- [ ] 68. Tam yetkili kaynak kapsamı ve eksiklerin yeniden değerlendirilmesi
- [ ] 69. Yeni uygun yetkili URL fiziksel kabul

## Paket 8 — Gerçek AV/dil/kalite (KİLİTLİ)

- [ ] 70. Bağımsız görüntü ve ses
- [ ] 71. Siyah ekran/donma/kesinti/AV uyumu
- [ ] 72. HLS/DASH/FFmpeg canlı kabul
- [ ] 73. Üç tur gerektiğinde retry
- [ ] 74. Yanlış kanal/TV dışı içerik
- [ ] 75. ASR
- [ ] 76. OCR
- [ ] 77. WebVTT/altyazı
- [ ] 78. Çözünürlük/bitrate/FPS/açılış/kalite
- [ ] 79. Ölçülmüş kalite etiketi
- [ ] 80. En iyi yayın seçimi ve alternatif koruma
- [ ] 81. Tekil kayıt ve mükerrer ayrımı
- [ ] 82. Benzersiz alternatif İBO kimliği
- [ ] 83. Kesin bozukların kanıtlı arşivi
- [ ] 84. Yetkili YouTube relay/yenileme

## Paket 9 — Nihai kabul (KİLİTLİ)

- [ ] 85. Gerçek İBO AV/favori cihaz kabulü
- [ ] 86. Gerçek kanıtlı paket cihaz/bütünlük kabulü
- 87. **İPTAL (OWNER)** — saatlik sağlık/kalite; günlük 08:23 TSİ salt-okunur gözlem ayrı yetkilendirildi.
- [ ] 88. Kesinti ve bağımsız restore uçtan uca
- [ ] 89. Issue #905 gerçek nihai kabul

## Kanıt sınırları

- 7 Aralık görev kayıtları ve güncel keşif kodu esas alındı. Eski kayıtlar idari/offline/canlı kabul ayrımıyla korunur.
- GitLab yetkili Snippets kabulü, Codeberg 429, GitFlic 403, GitVerse token, paste kaynakları ve gerçek cihaz/harici restore eksikleri açık. GS TV/KANAL D2 özel fiziksel taşıma kabulü OWNER emriyle iptal; yeniden açılmaz.
- DEVAM_NOTU.md tam içerik okuması kesilme uyarısı içerdiğinden dosya üzerine yazılmayacak; bu yeni dosya ve state/remaining bağlantısı devir kaydıdır.

Güncel OWNER kapsamı: tarihsel 27 kilitli canlı madde kanıtı korunur; 64 ve 87 iptal, 63 yalnız Türkiye olacak şekilde daraltıldı. 25 kalan kilitli canlı başlık, yeni çalışma yetkisi değildir.
