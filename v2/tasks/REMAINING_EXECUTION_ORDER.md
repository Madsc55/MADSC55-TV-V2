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
