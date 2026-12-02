# Afet Atlas v15 — Harita ve filtre düzenlemesi

- **Afet Analizi:** Afet türü ilk sırada, depremde başlangıç yılı, bitiş yılı, büyüklük ve sınır yakınlığı aynı yatay şeritte. Satır, genel CSS'in sütunları alt alta düşürmesini engeller.
- **Diğer afetler:** Tür seçimi aynı şeritte, veri yılı ve orman yangını göstergesi hemen yanında; var olmayan göstergeler uydurulmaz.
- **Harita başlıkları:** Afet, Yaşam Kalitesi ve Ticari Potansiyel başlıkları "Nasıl kullanılır?" ile aynı üst satırda, aşağıdaki tekrarları kaldırıldı.
- **Türkiye görünümü:** Folium/Leaflet haritasında 0,1 zoom adımı ve 81 ilin gerçek sınırlarını kullanarak fitBounds; aşırı küçük görünümü azaltır.
- **Korunanlar:** Koyu tema, mavi filtreler, kırmızı eylem düğmeleri, il seçimi ve analiz hesaplama altyapısı.

Not: Statik doğrulama yapılmıştır; Streamlit tarayıcı görünümü canlı test gerektirir.
