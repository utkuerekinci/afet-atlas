"""Afet Analizi: mevcut veri/filtre/harita işlevlerini koruyan sayfa içeriği."""
import streamlit as st
from atlas_afet_ui import diger_afet_sayfasi
from atlas_afet_veri import REGIONS
from atlas_ui import il_secimi


def render(*, yardim_ipucu, deprem_filtreleri, deprem_bul, dis_dashboard):
    afetler=['Deprem','Orman yangını','Sel / taşkın','Heyelan','Çığ','Fırtına','Kuraklık']
    aktif_afet=st.session_state.get('v36_disaster','Deprem')
    if aktif_afet not in afetler:
        aktif_afet='Deprem'
    yardim_ipucu('Afet Analizi')
    # İl seçimi tüm afet türlerinde aynı yerde; filtrelerin en solundadır.
    # Mevcut 81 il listesi, kaynakta doğrulanan coğrafi bölge tablosundan gelir.
    iller=sorted({il for bolge in REGIONS.values() for il in bolge})
    if len(iller)!=81:
        raise ValueError('Afet filtreleri için 81 il bekleniyor.')
    with st.container(key='atlas_disaster_filters'):
        with st.container(key='atlas_disaster_filter_toolbar'):
            filtre_title, reset_area = st.columns([5,1.0],gap='small',vertical_alignment='center',wrap=False)
            with filtre_title:
                st.markdown('<div class="filter-strip-title">◉ HARİTA FİLTRELERİ</div>',
                            unsafe_allow_html=True)
            with reset_area:
                if aktif_afet=='Deprem' and st.button('↺ Sıfırla',key='v45_reset_deprem',
                               help='2025 yılı ve M ≥ 4.5 başlangıç filtrelerine dön.',
                               use_container_width=True):
                    for widget_key in ('v45_year_start','v45_year_end','v45_min_m','v45_distance'):
                        st.session_state.pop(widget_key,None)
                    st.session_state.update(_atlas_y0=2025,_atlas_y1=2025,_atlas_m=4.5,_atlas_mesafe=0)
                    st.rerun()
        with st.container(key='atlas_disaster_filter_row'):
            il_kutusu, tur_kutusu, y0_kutusu, y1_kutusu, buyukluk_kutusu, mesafe_kutusu = st.columns(
                [1, 1, 1, 1, 1, 1],gap='small',wrap=False)
            with il_kutusu:
                il_secimi(iller,'disaster',label='Haritada incelenecek il')
            with tur_kutusu:
                disaster=st.selectbox('Afet türü',afetler,key='v36_disaster',
                                      help='Haritada gösterilecek afet türünü seç.',filter_mode=None)
            if disaster=='Deprem':
                y0,y1,m,distance=deprem_filtreleri((y0_kutusu,y1_kutusu,buyukluk_kutusu,mesafe_kutusu))
            else:
                # Aynı satırın kalan kutuları diğer afet türlerinde veri yılı
                # ve varsa gösterge için kullanılır.
                y0=y1=m=distance=None
                diger_filtre_sutunlari=(y0_kutusu,y1_kutusu,buyukluk_kutusu,mesafe_kutusu)
    if disaster=='Deprem':
        try:
            with st.spinner('USGS deprem analizi yapılıyor...'):
                geo,depremler,illers,eslesenler=deprem_bul(y0,y1,m,distance)
            dis_dashboard(geo,depremler,illers,eslesenler)
        except Exception as exc:
            st.error('Deprem verisi yüklenemedi.')
            st.code(str(exc))
    else:
        diger_afet_sayfasi(disaster,filtre_sutunlari=diger_filtre_sutunlari)
