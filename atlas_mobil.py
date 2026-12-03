"""Afet Atlas v24 - yalnızca küçük ekranlar için duyarlı tasarım.

Referans: madran.net'in sade, okunabilir, tek sütunlu mobil içerik yaklaşımı.
Masaüstü stilleri ve veri/harita hesaplamaları bu modülde değiştirilmez.
"""

MOBILE_CSS = r"""<style>
/*
  v24: Mobil deneyim. Tüm kurallar bu iki media sorgusunda tutulur.
  >= 901px görünümünde CSS kuralı uygulanmaz. v23 masaüstü birebir korunur.
  Web sitesi referansı: https://madran.net/ (sade başlık, kolay okunan içerik ve gezinti).
*/
@media screen and (max-width: 900px) {
  /* Kullanıcı dar ekranda sayfayı yatay kaydırmak zorunda kalmasın;
     yalnızca filtre şeritleri kendi içinde yatay hareket etsin. */
  [data-testid="stMain"] {
    max-width: 100%;
    overflow-x: clip;
  }
  [data-testid="stMain"] .block-container {
    box-sizing: border-box;
    width: 100%;
    min-width: 0;
    max-width: 100%;
    padding: .82rem .9rem 2.8rem !important;
  }

  /* Madran.net'teki gibi sade bir başlık ve dikey okunabilirlik.
     Mevcut marka renkleri ve karanlık görünüm aynen kalır. */
  .atlas-brand {
    max-width: 100%;
    line-height: 1.18;
    margin-bottom: 8px !important;
    overflow-wrap: anywhere;
  }
  .atlas-brand small {
    line-height: 1.35;
    letter-spacing: .095em;
  }
  .atlas-inline-intro {
    max-width: 62ch;
    font-size: 12px;
    line-height: 1.55;
    margin-bottom: 11px;
  }
  .st-key-atlas_desktop_nav {display: none !important;}
  [data-testid="stSidebar"] [data-testid="stButton"] button {
    min-height: 48px !important;
  }
  [data-testid="stSidebar"] [data-testid="stExpander"] summary {
    min-height: 48px !important;
  }

  /* v23 masaüstündeki 6 eşit filtre aynen kalır; mobilde de alt alta düşmez.
     Scroll yalnızca bu satırda gerçekleşir. */
  .stApp .st-key-atlas_disaster_filter_row,
  .stApp .st-key-home_filter_row {
    display: block;
    width: 100%;
    max-width: 100%;
    min-width: 0;
    overflow-x: auto !important;
    overflow-y: hidden !important;
    overscroll-behavior-x: contain;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: thin;
    scrollbar-color: #5c93b9 #13243a;
    padding-bottom: 9px;
    border-radius: 7px;
  }
  .stApp .st-key-atlas_disaster_filter_row::before,
  .stApp .st-key-home_filter_row::before {
    content: "Filtreleri görmek için sağa kaydır  →";
    display: block;
    width: max-content;
    max-width: 100%;
    font-size: 11px;
    line-height: 1.35;
    font-weight: 650;
    color: #9ebed2;
    padding: 1px 0 5px;
  }
  .stApp .st-key-atlas_disaster_filter_row [data-testid="stHorizontalBlock"] {
    display: grid !important;
    grid-template-columns: repeat(6, minmax(174px, 174px)) !important;
    width: max-content !important;
    min-width: 1084px !important;
    gap: 8px !important;
    align-items: start !important;
  }
  .stApp .st-key-home_filter_row [data-testid="stHorizontalBlock"] {
    display: grid !important;
    grid-template-columns: repeat(4, minmax(168px, 168px)) !important;
    width: max-content !important;
    min-width: 696px !important;
    gap: 8px !important;
    align-items: start !important;
  }
  .stApp :is(.st-key-atlas_disaster_filter_row, .st-key-home_filter_row)
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    flex: none !important;
    width: 100% !important;
    max-width: none !important;
    min-width: 0 !important;
  }
  .stApp :is(.st-key-atlas_disaster_filter_row, .st-key-home_filter_row)
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    min-height: 46px !important;
  }
  .stApp :is(.st-key-atlas_disaster_filter_row, .st-key-home_filter_row)
    [data-testid="stSelectbox"] label p {
    line-height: 1.25 !important;
    white-space: nowrap !important;
    font-size: 12px !important;
  }

  /* Afet başlığı ile Sıfırla düğmesi aynı satırda ve görünür kalsın. */
  .stApp .st-key-atlas_disaster_filter_toolbar [data-testid="stHorizontalBlock"] {
    display: grid !important;
    grid-template-columns: minmax(0, 1fr) minmax(84px, auto) !important;
    align-items: center !important;
    gap: 7px !important;
  }
  .stApp .st-key-atlas_disaster_filter_toolbar [data-testid="stColumn"] {
    min-width: 0 !important;
    width: 100% !important;
    max-width: none !important;
    flex: none !important;
  }
  .stApp .st-key-atlas_disaster_filter_toolbar .filter-strip-title {
    letter-spacing: .05em;
    padding: 5px 0 1px;
    white-space: nowrap;
  }
  .stApp .st-key-atlas_disaster_filter_toolbar button {
    min-height: 40px !important;
  }

  /* Harita alanı ve bilgi paneli: telefonda/tablette gerçek dikey akış.
     Yalnızca içinde harita bileşeni (iframe) bulunan iki-sütun satırları hedeflenir.
     Filtre şeritleri ve sıradan iki-sütun bölümleri etkilenmez. */
  .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] iframe) {
    flex-direction: column !important;
    align-items: stretch !important;
    gap: 12px !important;
  }
  .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] iframe)
    > [data-testid="stColumn"] {
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    flex: none !important;
  }
  .stApp [data-testid="stCustomComponentV1"] {
    width: 100%;
    max-width: 100%;
  }
  /* Haritanın yüksekliğine ve reset düğmesinin harita üstündeki pozisyonuna
     dokunmuyoruz; iframe içi Leaflet kadrajı yanlışlıkla kesilmesin. */

  /* Tek-sütun okunabilirlik, dokunmaya uygun kontroller ve tablolar. */
  .stApp .quick-facts {gap: 7px; margin: 6px 0 10px;}
  .stApp .quick-facts span {
    font-size: 12px;
    line-height: 1.25;
    padding: 8px 10px;
  }
  .stApp [data-testid="stDataFrame"],
  .stApp [data-testid="stPlotlyChart"] {
    max-width: 100%;
    min-width: 0;
  }
  .stApp [data-testid="stDataFrame"] {overflow-x: auto;}
  .stApp [data-baseweb="tab-list"] {
    max-width: 100%;
    overflow-x: auto !important;
    overflow-y: hidden;
    flex-wrap: nowrap !important;
    scrollbar-width: thin;
  }
  .stApp [data-baseweb="tab-list"] [data-baseweb="tab"] {
    white-space: nowrap;
    flex-shrink: 0;
    min-height: 44px;
  }
  .stApp [data-testid="stTextInput"] input,
  .stApp [data-testid="stTextArea"] textarea {
    font-size: 16px !important; /* iOS Safari'de odaklanınca otomatik yakınlaşma olmasın. */
  }
  .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    min-height: 46px !important;
  }
}

@media screen and (max-width: 600px) {
  [data-testid="stMain"] .block-container {
    padding: .62rem .7rem 2.4rem !important;
  }
  .atlas-brand {
    font-size: 20px;
    padding-left: 38px;
    margin-bottom: 6px !important;
  }
  .atlas-brand small {font-size: 9px; margin: 3px 0 0;}
  .atlas-inline-intro {font-size: 11.8px; line-height: 1.5;}
  .stApp .filter-strip-title {font-size: 10px;}
  .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] iframe) {
    gap: 10px !important;
  }
  .stApp [data-testid="stExpander"] summary {min-height: 44px;}
  .stApp [data-testid="stMetricValue"] {overflow-wrap: anywhere;}
}
</style>"""


def mobil_css() -> str:
    """Dönüşümlü ekran tasarımı: yalnızca <=900px CSS kuralları."""
    return MOBILE_CSS
