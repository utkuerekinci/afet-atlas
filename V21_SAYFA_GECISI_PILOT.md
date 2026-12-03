# Afet Atlas v21 — Çok sayfalı geçiş pilotu

## Kapsam

- Kaynak: Afet Atlas v20 tam ZIP'i.
- `st.navigation(..., position='hidden')` ve `st.Page` ile dokuz modül kayıt altına alındı.
- **Genel Bakış** ve **Afet Analizi** içerikleri `atlas_sayfalar/` klasöründe ayrı sayfa modüllerine taşındı.
- Diğer sekmeler eski gövdelerini koruyan geçici sayfa çağrıcıları kullanıyor; kaybolan özellik yok.
- Masaüstü üst menüsü, mobil kenar menüsü, panel geçişleri ve yönetici giriş bağlantısı `st.switch_page` ile gerçek Streamlit sayfa geçişine bağlandı.
- `secilen_il` ve `_atlas_zoom_city` oturum durumu korunuyor; eski `st.empty()` sayfa yuvası kaldırıldı.
- Afet hesaplamaları, Gemini, özel yönetici paneli, veri kaynakları ve Türkiye haritası değiştirilmedi.

## Dosyalar

- `app.py`: çok sayfalı yönlendirme, eski modülleri geçici sayfa olarak çalıştırma.
- `atlas_ui.py`: il paneli geçişlerini Streamlit sayfalarına yönlendirme.
- `atlas_sayfalar/__init__.py`: paket.
- `atlas_sayfalar/genel_bakis.py`: Genel Bakış sayfa içeriği.
- `atlas_sayfalar/afet_analizi.py`: Afet Analizi sayfa içeriği.
- `test_v21_navigation.py`: sayfa ve kod bütünlüğü testleri.

## Test ve sınırlar

Yerel `python -m unittest -v test_v21_navigation` testleri başarılı. Eski v20 ile yeni v21 sayfa gövdelerinin Python AST karşılaştırması 9/9 eşleşti. Python dosyaları sözdizimi denetiminden geçti.

**Canlı tarayıcı testi yapılmadı**: bu çalışma ortamında `streamlit` / `streamlit-folium` kurulu değil ve paket indeksine ağ erişimi başarısız oldu. Bu nedenle ilk açılıştaki eski filtrelerin kısa süreli görünmesi sorununun kesin çözüldüğü doğrulanmadı. Streamlit kendi stale-node davranışını koruyabilir. Hedef, koşullu `app.py` sayfa değişiminden resmî çok sayfalı API'ye geçerek sorunu izole etmektir.

## Yükleme

Küçük ZIP'in içindeki dosyaları ve `atlas_sayfalar/` klasörünü GitHub deposunun köküne kopyala. `.streamlit` yapılandırmasını veya `secrets.toml` dosyasını değiştirme. `Commit to main` ve `Push origin` işlemlerini yap.

Yedek: sorun çıkarsa v20'deki `app.py` ve `atlas_ui.py` geri alınabilir; yeni klasör diğer sürümü çalıştırmaz, ancak temiz tutulması tavsiye edilir.
