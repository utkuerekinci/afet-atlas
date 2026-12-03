# Afet Atlas v23 — Afet Filtrelerinde Eşit Combobox Genişliği

v22 temel alınmıştır. Değişen uygulama dosyaları:
- `atlas_sayfalar/afet_analizi.py`: Altı filtre sütununa eşit Python genişlikleri verildi (`[1, 1, 1, 1, 1, 1]`).
- `app.py`: Altı sütunun CSS grid genişlikleri eşitlendi (`repeat(6,minmax(160px,1fr))`).

Sıra korunur: Haritada incelenecek il, Afet türü, Başlangıç yılı, Bitiş yılı, Minimum büyüklük, İl sınırına yakınlık. Deprem dışında yıl/gösterge kutuları kullanılır. Ekran dar olduğunda filtre satırı yatay kayar; kutular daralıp alt alta geçmez.

Yalnızca Afet Analizi filtre satırı değiştirildi. Genel Bakış, diğer sayfalar, harita, zoom, Nasıl Kullanılır butonu, veri hesapları ve Streamlit navigation değiştirilmedi.

Doğrulama: Python sözdizimi, ZIP CRC, iki dosya dışındaki kaynak dosyalarının birebir korunması ve 7 afet türü filtre yerleşim testleri. Canlı tarayıcı görünümü burada test edilmedi.
