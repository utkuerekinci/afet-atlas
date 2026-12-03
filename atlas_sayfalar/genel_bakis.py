"""Genel Bakış ekranı: Streamlit multipage mimarisinde ayrı sayfa içeriği."""
from html import escape
import streamlit as st
from atlas_ui import veri_yukle, il_sinirlari, ortak_harita, il_secimi, ilce_arama
from genel_bakis import (OVERVIEW_TOPICS, prepare_provinces, available_layers, layer_frame, city_summary)
from atlas_gemini_yorum import il_baglam, genel_bakis_detay_kontrolu


def render(*, yardim_ipucu, git_modul):
    yardim_ipucu('Genel Bakış')
    try:
        with st.spinner('Türkiye atlası hazırlanıyor...'):
            raw, overview_status=veri_yukle()
            if raw is None:
                st.stop()
            geo=il_sinirlari()
            districts,provinces=prepare_provinces(raw,geo)
        # Genel Bakış filtreleri tek satırda, soldan sağa aynı hizada kalır.
        # Dar ekranlarda yatay kaydırılır; diğer ekranların sütunları etkilenmez.
        with st.container(key='home_filter_row'):
            topic_column,filter_column,city_column,district_column=st.columns([1.08,1.08,0.93,1.11],gap='small',wrap=False)
            with topic_column:
                topic=st.selectbox('Keşif alanı',OVERVIEW_TOPICS,key='home_v40_topic',filter_mode=None)
            labels=available_layers(provinces,topic)
            if labels:
                with filter_column:
                    layer=st.selectbox('Harita göstergesi',labels,key='home_v40_layer_'+topic,
                                       help='Haritada renklendirilecek veriyi seç.',filter_mode=None)
                with city_column:
                    city=il_secimi(sorted(provinces['İl'].tolist()),'home_v40',label='Şehir ara / seç')
                with district_column:
                    ilce_arama(districts,'home_v40',label='İlçe ile il bul')
        if not labels:
            st.caption('Bu keşif alanına ait harita verisi bulunamadı.')
        else:
            layer_data,layer_col,layer_text=layer_frame(provinces,topic,layer)
            map_column, info_column=st.columns([2.2,1],gap='medium')
            with map_column:
                ortak_harita(geo,layer_data,layer_col,layer_text,'home_v40')
            city=st.session_state.get('secilen_il',city)
            details=city_summary(districts,provinces,city,topic,layer,
                                 safety_snapshot=layer_data if topic=='Doğal afetler' else None)
            population_text=f'{details["nufus"]:,}'.replace(',','.')
            words=str(details['text']).split('. ')
            short='.'.join([]) if not words else '. '.join(words[:2]).rstrip('.')+'.'
            with info_column:
                with st.container(border=True):
                    st.markdown(f'### 📍 {escape(city)}')
                    st.markdown(f'<div class="quick-facts"><span>{population_text} nüfus</span><span>{details["ilce"]} ilçe</span></div>',unsafe_allow_html=True)
                    fact_col, learn_col = st.columns([1.1, 1.25], gap='small', vertical_alignment='center')
                    with fact_col:
                        st.markdown(f'<div class="quick-facts"><span>{escape(str(details["key_label"]))}: {escape(str(details["key_value"]))}</span></div>',unsafe_allow_html=True)
                    with learn_col:
                        extra_text = genel_bakis_detay_kontrolu(
                            il_baglam(districts,provinces,city,topic,layer,details),
                            key='home_city',
                        )
                    # Ayrıntı, kısa açıklamanın yerini alır; yanına veya altına
                    # ikinci kez yazılmaz. Kapatınca Python açıklaması geri gelir.
                    st.write(extra_text if extra_text else short)
                    st.markdown('**Bu ili analiz et**')
                    for idx,target in enumerate(('Afet Analizi','Yaşam Kalitesi','Ticari Potansiyel')):
                        if st.button(target+' →',key='home_city_nav_'+str(idx),use_container_width=True, type='primary'):
                            git_modul(target)
    except Exception:
        import logging
        logging.getLogger(__name__).exception('Genel Bakış haritası oluşturulamadı')
        st.caption('Harita verileri yüklenemedi. Sayfayı yeniden açmayı dene.')
