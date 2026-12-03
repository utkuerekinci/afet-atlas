"""Afet Atlas v3.4 — ortak harita ile yaşam, ticaret ve açıklamalı sıralama."""
from __future__ import annotations

from html import escape
import re

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from atlas_harita import katman_haritasi, secilen_nokta
from atlas_analiz import illere_ozet, sirala_ilceler, neden_birinci, NAMES
from atlas_gemini_yorum import ilce_baglam, gemini_yorum_butonu
from bolge_puanlari import SEKTOR_AGIRLIKLARI
from ticaret_veri import zenginlestir_ilceler, SEKTOR_SUTUNLARI
from ilce_veri import SEGE_LOCAL, combine, fetch_population, read_sege_csv, normalize_name
from veri import il_sinirlarini_getir

@st.cache_data(ttl=21600,show_spinner=False)
def ilce_tablolari(data_version: str = ""):
    pop=fetch_population()
    sege=None
    if SEGE_LOCAL.exists():
        try: sege=read_sege_csv()
        except (ValueError,KeyError) as exc:
            st.warning('SEGE aktarımı doğrulanamadı: '+str(exc))
    merged,status=combine(pop,sege)
    extra,extra_status=zenginlestir_ilceler(merged)
    return extra,{**status,**extra_status}

@st.cache_data(show_spinner=False)
def il_sinirlari():
    return il_sinirlarini_getir()


def veri_yukle():
    try:
        from atlas_yonetim_depo import runtime_version
        return ilce_tablolari(runtime_version())
    except Exception as exc:
        st.error('2025 ilçe nüfusu indirilemedi veya 973 ilçe doğrulamasından geçmedi. Doğrulanmayan sayılar gösterilmeyecek.')
        with st.expander('Veri bağlantısı ayrıntısı'):
            st.code(str(exc))
            st.markdown('[İndirilebilir 2025 ilçe nüfusu](https://github.com/topografya/veri)')
        return None, {'nufus':'Bulunamadı','sege':'Bulunamadı'}


def _harita_yenile(scope: str) -> None:
    """Yalnızca harita panelini yenile; ilk tam çalıştırmada güvenli geri dönüş."""
    if scope == 'fragment':
        try:
            st.rerun(scope='fragment')
        except st.errors.StreamlitAPIException:
            # Kullanıcı çok erken tıklarsa ilk tam çalıştırmada fragment rerun
            # henüz mümkün olmayabilir. Streamlit API'nin güvenli yolu budur.
            st.rerun()
    else:
        st.rerun()


def ortak_harita(sinirlar: dict, province: pd.DataFrame, col: str,
                 label: str, key: str, secim: bool = True, *, il_degerlerini_yaz: bool = False,
                 yukseklik: int = 540, rerun_scope: str = 'app'):
    """Tam il yüzeyinden tıklanabilir, sürüklenemeyen, tek kadrajlı atlas."""
    from streamlit_folium import st_folium
    from atlas_sabit_harita import hazirla_harita, il_olayi

    chosen = st.session_state.get('secilen_il', 'Ankara')
    zoom=bool(st.session_state.get('_atlas_zoom_city',False))
    harita = hazirla_harita(province, col, label, chosen, il_degerlerini_yaz=il_degerlerini_yaz, yakinlastir=zoom)
    result = st_folium(
        harita, height=yukseklik, use_container_width=True,
        key='sabit_harita_'+key,
        returned_objects=['last_object_clicked','last_object_clicked_count','last_object_clicked_tooltip'] if secim else [],
    )
    new = il_olayi(result) if secim else None
    # Aynı GeoJSON olayı sayfa yenilenince tekrar dönebilir. Tekrar işleme.
    signature_key = '_v43_harita_olayi_'+key
    signature = (new, col, result.get('last_object_clicked_count')) if new and isinstance(result,dict) else None
    if signature and signature != st.session_state.get(signature_key):
        st.session_state[signature_key] = signature
        if new in set(province['İl']) and new != chosen:
            st.session_state['secilen_il'] = new
            st.session_state['_atlas_zoom_city'] = True
            if key in ('yasam', 'ticaret'):
                st.session_state['_atlas_mobile_focus'] = (key, new)
            _harita_yenile(rerun_scope)
    v=pd.to_numeric(province[col],errors='coerce').dropna()
    if not v.empty:
        gradient = ('#db5964,#ef9c72,#f3c57a,#68b9a9,#257e9a'
                    if 'güvenlik skoru' in str(label).casefold() else
                    '#426885,#4c93a6,#78b9ac,#f5bb79,#ea7566'
                    if 'nüfus' in str(label).casefold()
                    else '#20354c,#277080,#57a69b,#f5bb79,#ea7566')
        legend_color = '#acc4d5'
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:11px;color:{legend_color};font-size:11px;'
            'margin:3px 0 7px">'
            f'<span>{escape(label)} · Düşük: {v.min():,.1f}</span>'
            '<span style="flex:1;max-width:190px;height:7px;border-radius:8px;'
            f'background:linear-gradient(90deg,{gradient})"></span>'
            f'<span>Yüksek: {v.max():,.1f}</span></div>',unsafe_allow_html=True)
    if zoom:
        if st.button('← Türkiye görünümüne dön', key='map_reset_'+key):
            st.session_state['_atlas_zoom_city']=False
            _harita_yenile(rerun_scope)




def il_paneli_gecisleri(current_module: str, key: str) -> None:
    """Seçili ili kaybetmeden il profilinden diğer analizlere hızlı geçiş.

    Her hedefin anahtarında modül ve panel kimliği bulunduğundan
    farklı ekranlardaki widget kimlikleri birbiriyle çakışmaz.
    """
    targets = ('Genel Bakış', 'Afet Analizi', 'Yaşam Kalitesi', 'Ticari Potansiyel')
    available = [target for target in targets if target != current_module]
    st.markdown('**Diğer analizlere geç**')
    for index, target in enumerate(available):
        if st.button(target + ' →', key=f'province_navigation_{key}_{index}',
                     type='primary', use_container_width=True):
            # secilen_il ve harita yakınlaştırma durumu korunur.
            st.session_state['_atlas_zoom_city'] = True
            # Sayfa yönetimi aktifse gerçek st.Page yönlendirmesini kullan.
            pages = st.session_state.get('_atlas_nav_pages', {})
            if target in pages:
                st.switch_page(pages[target])
            else:
                st.session_state['v34_bolum'] = target
                st.rerun()


def _il_secimi_degisti(widget_key: str):
    st.session_state['secilen_il'] = st.session_state[widget_key]
    st.session_state['_atlas_zoom_city'] = True
    mode = widget_key.removeprefix('il_select_')
    if mode in ('yasam', 'ticaret'):
        st.session_state['_atlas_mobile_focus'] = (mode, st.session_state['secilen_il'])


def il_secimi(illist: list[str], key: str, label: str = 'Şehir seç'):
    """Harita ve farklı modüller arasında aynı ili koruyan seçim."""
    if not illist:
        raise ValueError('İl seçimi için liste boş olamaz.')
    chosen = st.session_state.get('secilen_il', 'Ankara')
    if chosen not in illist:
        chosen = illist[0]
        st.session_state['secilen_il'] = chosen
    widget_key = 'il_select_'+key
    # Widget'dan gelen kullanıcı değişikliği callback ile zaten ana state'e işlenir.
    if st.session_state.get(widget_key) != chosen:
        st.session_state[widget_key] = chosen
    return st.selectbox(
        label, illist, key=widget_key,
        on_change=_il_secimi_degisti, args=(widget_key,), filter_mode=None,
    )


def _ilce_arama_degisti(widget_key: str, lookup: dict[str, str]):
    value = st.session_state.get(widget_key)
    if value and value in lookup:
        st.session_state['secilen_il'] = lookup[value]
        st.session_state['_atlas_zoom_city'] = True
        mode = widget_key.removeprefix('district_search_')
        if mode in ('yasam', 'ticaret'):
            st.session_state['_atlas_mobile_focus'] = (mode, st.session_state['secilen_il'])


def ilce_arama(df: pd.DataFrame, key: str, label: str = 'İlçe ile il bul'):
    """İlçe adı biliniyorsa ilgili ile hızlı geçiş yap."""
    unique = df[['il', 'ilce']].drop_duplicates().copy()
    unique['etiket'] = unique['ilce'].astype(str) + ' (' + unique['il'].astype(str) + ')'
    unique = unique.sort_values('etiket', key=lambda series: series.map(turkce_sirala))
    lookup = dict(zip(unique['etiket'], unique['il']))
    placeholder = 'İlçe ara / seç'
    options = [placeholder] + unique['etiket'].tolist()
    widget_key = 'district_search_' + key
    current = st.session_state.get(widget_key, placeholder)
    if current not in options:
        st.session_state[widget_key] = placeholder
    return st.selectbox(
        label, options, key=widget_key,
        filter_mode='contains',  # Hem yazıp filtrele, hem tüm ilçe listesini koru.
        on_change=_ilce_arama_degisti, args=(widget_key, lookup),
    )


_TR_SORT = {letter: i for i, letter in enumerate('abcçdefgğhıijklmnoöprsştuüvyz')}


def turkce_sirala(value: str) -> tuple[int, ...]:
    """İl ve ilçe listelerini işletim sistemi yerel ayarına bağlı olmadan sırala."""
    normalized = str(value).translate(str.maketrans({'I':'ı','İ':'i'})).lower()
    return tuple(_TR_SORT.get(character,100+ord(character)) for character in normalized)


def ticari_firsat_il_katmani(districts: pd.DataFrame, sector: str) -> pd.DataFrame:
    """Ulusal karşılaştırmada her ilin en güçlü 3 ilçesinin fırsat ortalaması.

    İl içi sıralamanın normalize edilmiş puanları değil, aynı ulusal ölçek
    kullanılır; dolayısıyla farklı illerin harita tonları karşılaştırılabilir.
    """
    ranked, _ = sirala_ilceler(districts, 'ticaret', 'Türkiye geneli', '', sector, 'Dengeli')
    top_three = ranked.groupby('il', sort=False).head(3)
    result = top_three.groupby('il',as_index=False)['Fırsat puanı'].mean()
    return result.rename(columns={'il':'İl','Fırsat puanı':'Sektörel fırsat puanı'})


def _bar(df: pd.DataFrame, score: str, n: int = 10):
    """Sabit puan çubukları: skor yalnızca çubuğun üstüne gelince görünür."""
    plot = df.head(n).sort_values(score, ascending=True)
    labels = plot.il.astype(str) + ' / ' + plot.ilce.astype(str)
    fig = go.Figure(go.Bar(
        x=plot[score], y=labels, orientation='h', marker_color='#66d7c8',
        hovertemplate='<b>%{y}</b><br>Puan: %{x:.1f}<extra></extra>',
        hoverlabel=dict(bgcolor='#173149',
                        font=dict(color='#f3fafb',size=12)),
    ))
    fig.update_traces(width=0.66)
    fig.update_layout(
        height=max(230, min(315, len(plot) * 25 + 55)),
        margin=dict(l=3,r=6,t=5,b=3),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#d5e7f2',size=10), dragmode=False, hovermode='closest',
        xaxis=dict(range=[0,105],fixedrange=True,showticklabels=False,
                   showgrid=False,zeroline=False,title=None,showline=False),
        yaxis=dict(fixedrange=True,showgrid=False,title=None,automargin=True),
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True,
                    config={'displayModeBar': False, 'scrollZoom': False,
                            'doubleClick': False, 'displaylogo': False,
                            'staticPlot': False, 'responsive': True})


def aciklama_alani(ranked:pd.DataFrame, meta:dict, *, key_suffix: str = ''):
    """Özgün yorumu ve Gemini düğmesini göster; sayısal tablo ayrı bölümde kalır."""
    data=neden_birinci(ranked,meta)
    if 'hata' in data:return
    top=data['birinci']
    st.markdown('### 🏆 Neden Bu İlçe Birinci?')
    st.markdown(f"**{top['il']} / {top['ilce']}** · {top['puan']:.1f} puan")
    # Harita hizasini aşmayan, anlama uygun kısa açıklama.
    # Kaynağın ilk iki tam cümlesi kullanılır; kelime ortasından kesilmez.
    narrative = str(data.get('yorum_paragrafi', '')).strip()
    sentences = re.split(r'(?<=[.!?])\s+', narrative)
    summary = ''
    for sentence in sentences:
        if not sentence:
            continue
        if len(summary) + len(sentence) + 1 > 380:
            break
        summary = (summary + ' ' + sentence).strip()
        if len(summary) >= 220:
            break
    if not summary:
        words = narrative.split()
        summary = ' '.join(words[:48]).rstrip(' ,;:.') + ('…' if len(words)>48 else '')
    st.write(summary)
    gemini_yorum_butonu(ilce_baglam(ranked, meta, data),
                        key='ilce_'+meta['mod']+'_'+meta['kapsam'].replace(' ','_')+key_suffix)


def sayisal_ayrintilar_alani(ranked:pd.DataFrame, meta:dict):
    """Karşılaştırma kontrolünden SONRA gelen ağırlık ve katkı dökümü."""
    data=neden_birinci(ranked,meta)
    if 'hata' in data:return
    runner=data.get('ikinci')
    with st.expander('Karşılaştırmanın sayısal ayrıntıları'):
        if runner:
            st.write(f"İkinci ilçe: **{runner['il']} / {runner['ilce']}** · "
                     f"{runner['puan']:.1f} puan · fark: {data['fark']:.1f} puan")
        factors=pd.DataFrame(data['gostergeler']).rename(columns={
            'gosterge':'Gösterge','agirlik_yuzde':'Ağırlık (%)',
            'birinci_katki':'Birincinin katkısı','ikinci_katki':'İkincinin katkısı',
            'katki_farki':'Katkı farkı'})
        columns=[c for c in ['Gösterge','Ağırlık (%)','Birincinin katkısı',
                             'İkincinin katkısı','Katkı farkı'] if c in factors]
        st.dataframe(factors[columns],hide_index=True,use_container_width=True)

def _karsilastirmayi_ac(mode: str) -> None:
    """Aktif sıralama sekmesindeki karşılaştırmayı düğmeden aç."""
    assert mode in ('yasam', 'ticaret')
    active = st.session_state.get(f'atlas_rank_tab_{mode}', 'Türkiye genelindeki enler')
    scope_id = 'ilici' if active == 'Seçilen ildeki enler' else 'ulusal'
    st.session_state[f'atlas_cmp_{mode}_{scope_id}'] = True
    # Tekrarlı tıklamalarda JS içeriği değişsin: Streamlit aynı HTML bloğunu
    # yeniden oluşturmadığında, önceki sabit script ikinci kez çalışmayabilir.
    # Her düğme tıklaması yeni ve tek kullanımlık bir kaydırma isteğidir.
    counter_key = f'_atlas_compare_click_counter_{mode}'
    click_id = int(st.session_state.get(counter_key, 0)) + 1
    st.session_state[counter_key] = click_id
    st.session_state[f'_atlas_compare_focus_{mode}'] = (scope_id, click_id)


def _karsilastirmaya_kaydir(mode: str, scope_id: str, click_id: int) -> None:
    """Her düğme tıklamasında açık karşılaştırma başlığına yeniden kaydır."""
    assert mode in ('yasam', 'ticaret')
    assert scope_id in ('ulusal', 'ilici')
    assert isinstance(click_id, int) and click_id > 0
    # Sabit, uygulama içi CSS seçicisi. İl/ilçe kullanıcı girdisi JS'e eklenmez.
    selector = f'.st-key-atlas_cmp_{mode}_{scope_id}'
    st.html(f"""
<script>
(() => {{
  const selector = '{selector}';
  // Her tıklamada benzersiz değer: React aynı scripti atlayamasın.
  const clickId = {click_id};
  let attempts = 0;
  const scrollToCompare = () => {{
    const container = document.querySelector(selector);
    const expander = container?.querySelector('details');
    // Streamlit yeni sekmeyi ve genişlemiş kutuyu DOM'a işleyene kadar bekle.
    if (!container || container.getClientRects().length === 0 ||
        (expander && !expander.open)) {{
      if (++attempts < 150) requestAnimationFrame(scrollToCompare);
      return;
    }}
    const heading = container.querySelector('summary') || container;
    heading.style.scrollMarginTop = '24px';
    // İlk tıklamadan sonra expander açık olsa da her yeni istekte kaydır.
    if (clickId > 0) heading.scrollIntoView({{behavior: 'smooth', block: 'start'}});
  }};
  requestAnimationFrame(scrollToCompare);
}})();
</script>
""", unsafe_allow_javascript=True)


def _siralamaya_ve_karsilastirmaya_gecis(mode: str, *, location: str) -> None:
    """İl kartından sıralama ve iki ilçeyi karşılaştırmaya hızlı erişim."""
    assert mode in ('yasam', 'ticaret')
    assert location in ('mobile', 'desktop')
    with st.container(key=f'atlas_{mode}_quick_links_{location}'):
        first, second = st.columns([1, 1], gap='small', wrap=False)
        with first:
            st.html(
                f'<a href="#atlas-rankings-{mode}" '
                'style="box-sizing:border-box;display:flex;align-items:center;'
                'justify-content:space-between;gap:5px;width:100%;min-height:62px;'
                'padding:9px 8px;background:#14283d;border:1px solid #3c5873;'
                'border-radius:11px;color:#eaf3fa;text-decoration:none;'
                'font-size:12px;font-weight:700;line-height:1.35;cursor:pointer" '
                'aria-label="Türkiye geneli ve seçilen il sıralamalarına git">'
                '<span>📊 İlk 10 sıralaması</span>'
                '<span style="color:#ff7d91;font-size:17px" aria-hidden="true">↓</span>'
                '</a>'
            )
        with second:
            st.button('⚖️ 2 ilçeyi karşılaştır',
                      key=f'atlas_compare_jump_{mode}_{location}',
                      use_container_width=True,
                      on_click=_karsilastirmayi_ac, args=(mode,))
    # İlk 10 bağlantısı ile görsel tutarlılık; karşılaştırma butonu işlevi değişmez.
    # Metin dar ekranlarda kesilmek yerine alt satıra geçebilir.
    st.html(f"""<style>
.st-key-atlas_{mode}_quick_links_{location} [data-testid="stButton"] button {{
    min-height:62px!important; padding:9px 8px!important;
    background:#14283d!important; border:1px solid #3c5873!important;
    border-radius:11px!important; color:#ff94a6!important;
    font-size:12px!important; font-weight:700!important;
    line-height:1.35!important; white-space:normal!important;
    overflow:visible!important; text-overflow:clip!important;
    display:flex!important; align-items:center!important;
    justify-content:space-between!important; gap:5px!important;
    text-align:left!important; cursor:pointer!important;
}}
.st-key-atlas_{mode}_quick_links_{location} [data-testid="stButton"] button p,
.st-key-atlas_{mode}_quick_links_{location} [data-testid="stButton"] button span {{
    color:#ff94a6!important; white-space:normal!important;
    overflow:visible!important; text-overflow:clip!important;
    overflow-wrap:break-word!important; word-break:normal!important;
    max-width:100%!important; text-align:left!important;
}}
.st-key-atlas_{mode}_quick_links_{location} [data-testid="stButton"] button::after {{
    content:"↓"; color:#ff7d91; font-size:17px;
    font-weight:700; line-height:1; flex:0 0 auto;
}}
.st-key-atlas_{mode}_quick_links_{location} [data-testid="stButton"] button:hover {{
    border-color:#f04e66!important; background:#1a3047!important;
}}
.st-key-atlas_{mode}_quick_links_{location} [data-testid="stButton"] button:focus-visible {{
    outline:2px solid #ff94a6!important; outline-offset:2px!important;
}}
</style>""")


def _iki_ilce_karsilastir(ranked: pd.DataFrame, mode: str, scope: str, city: str, score: str):
    """Önce il, sonra alfabetik ilçe: iki tarafta bağımsız seçim."""
    scope_id = 'ilici' if scope == 'İl içi' else 'ulusal'
    with st.expander('İki ilçeyi karşılaştır', expanded=False,
                     key=f'atlas_cmp_{mode}_{scope_id}', on_change='rerun'):
        st.caption('Önce il, ardından karşılaştırmak istediğin ilçeyi seç.')
        if len(ranked) < 2:
            st.info('Karşılaştırma için en az iki ilçe bulunmalı.')
            return
        places = sorted(ranked['il'].unique(), key=turkce_sirala)
        first, second = ranked.iloc[0], ranked.iloc[1]
        col_a, col_b = st.columns(2, gap='medium')
        chosen_rows = []
        for label, box, suggested in (('Birinci',col_a,first), ('İkinci',col_b,second)):
            with box:
                # İl içi sekmesinde karşılaştırma yalnızca o ilin ilçeleri arasındadır.
                default_city = city if scope == 'İl içi' else str(suggested['il'])
                index = places.index(default_city) if default_city in places else 0
                current_city = st.selectbox(
                    f'{label} il', places, index=index,
                    key=f'cmp47_{mode}_{scope}_{city if scope == "İl içi" else "ulusal"}_{label}_il',
                    disabled=scope=='İl içi',
                )
                subset = ranked.loc[ranked['il'].eq(current_city)]
                district_names = sorted(subset['ilce'].astype(str).unique(), key=turkce_sirala)
                default_district = str(suggested['ilce']) if current_city == str(suggested['il']) else district_names[0]
                district_index = district_names.index(default_district) if default_district in district_names else 0
                current_district = st.selectbox(
                    f'{label} ilçe', district_names, index=district_index,
                    key=f'cmp47_{mode}_{scope}_{current_city}_{label}_ilce',
                )
                chosen_rows.append(subset.loc[subset['ilce'].eq(current_district)].iloc[0])
        if str(chosen_rows[0]['il'])==str(chosen_rows[1]['il']) and str(chosen_rows[0]['ilce'])==str(chosen_rows[1]['ilce']):
            st.info('Karşılaştırmak için iki farklı ilçe seç.')
            return
        compared = pd.DataFrame(chosen_rows)
        columns = ['il','ilce','nufus',score]
        if 'sege_sira' in compared: columns.insert(-1,'sege_sira')
        st.dataframe(compared[columns].rename(columns={
            'il':'İl','ilce':'İlçe','nufus':'Nüfus (2025)',
            'sege_sira':'SEGE Türkiye sırası',
        }), hide_index=True, use_container_width=True)
        a_score, b_score = float(chosen_rows[0][score]), float(chosen_rows[1][score])
        if abs(a_score-b_score) < .05:
            st.caption('Seçilen iki ilçenin puanı birbirine çok yakın.')
        else:
            better = chosen_rows[0] if a_score>b_score else chosen_rows[1]
            st.caption(f"Puan farkı: {abs(a_score-b_score):.1f} · Önde olan: {better['il']} / {better['ilce']}")


def siralama_alani(all_districts:pd.DataFrame,mode:str,city:str,sector:str,preference:str):
    # Sağdaki bilgi kartındaki bağlantının hedefi. Her iki sekmenin hemen üstünde.
    # Normal HTML bağlantısıdır: veri hesaplatmaz, Streamlit rerun tetiklemez.
    assert mode in ('yasam', 'ticaret')
    st.html(f'<div id="atlas-rankings-{mode}" style="scroll-margin-top:24px"></div>')
    a,b=st.tabs(['Türkiye genelindeki enler','Seçilen ildeki enler'],
                key=f'atlas_rank_tab_{mode}', on_change='rerun')
    for tab,scope in ((a,'Türkiye geneli'),(b,'İl içi')):
        with tab:
            rank,meta=sirala_ilceler(all_districts,mode,scope,city,sector,preference)
            score=meta['puan_sutunu']
            st.markdown(f"#### {scope} — ilk 10")
            st.caption(f"{len(rank)} ilçe · {meta['model']}")
            l,r=st.columns([1,1.32],gap='small')
            with l:
                show=['Sıra','il','ilce','nufus',score]
                if 'sege_sira' in rank: show.insert(-1,'sege_sira')
                if mode=='ticaret' and SEKTOR_SUTUNLARI[sector] in rank:
                    show.extend([SEKTOR_SUTUNLARI[sector],'osm_ulasim'])
                st.dataframe(rank[show].head(10).rename(columns={
                    'il':'İl','ilce':'İlçe','nufus':'Nüfus (2025)',
                    'sege_sira':'SEGE Türkiye sırası'}),
                    hide_index=True,use_container_width=True,height=318)
            with r:
                _bar(rank,score,min(10,len(rank)))
            # Üstteki sağ panel hem yaşam hem ticarette tek 'Neden Birinci?' yeridir.
            # Burada ikinci kez gösterilmeyip doğrudan karşılaştırmaya geçilir.
            _iki_ilce_karsilastir(rank,mode,scope,city,score)
            sayisal_ayrintilar_alani(rank,meta)
            st.download_button('Bu kapsamın sıralamasını indir',rank.to_csv(index=False).encode('utf-8-sig'),
                               file_name=f"afet_atlas_{mode}_{'turkiye' if scope=='Türkiye geneli' else city}.csv",
                               mime='text/csv',key=f'download_{mode}_{scope}')
    # Üst karttaki düğme tıklandıysa, sekme/expander Streamlit tarafında
    # açıldıktan sonra sadece bir kez ilgili başlığa kaydır.
    focus = st.session_state.pop(f'_atlas_compare_focus_{mode}', None)
    if isinstance(focus, tuple) and len(focus) == 2:
        scope_id, click_id = focus
        if scope_id in ('ulusal', 'ilici'):
            _karsilastirmaya_kaydir(mode, scope_id, click_id)


def _mobil_il_kartina_odaklan(mode: str, city: str) -> None:
    """İl seçildiğinde mobilde görünür bilgi kartına kaydır (masaüstünde pasif)."""
    if st.session_state.get('_atlas_mobile_focus') != (mode, city):
        return
    # Yeniden çalıştırmada yeniden kaydırmamak için olayı bir kez tüket.
    st.session_state.pop('_atlas_mobile_focus', None)
    # mode yalnızca fonksiyonu çağıran iki sabit mod değerinden gelir.
    assert mode in ('yasam', 'ticaret')
    selector = '.st-key-atlas_' + mode + '_mobile_result'
    st.html(f"""
<script>
(() => {{
  if (!window.matchMedia('(max-width: 900px)').matches) return;
  const selector = '{selector}';
  // React/Streamlit yerleşimi bitince hedefi kaydır. Mevcut sayfa dışında
  // başka bir öğeyi bulup kaydırmıyoruz; masaüstünde hiçbir eylem yok.
  let tries = 0;
  const findAndFocus = () => {{
    const el = document.querySelector(selector);
    if (el && el.getBoundingClientRect().height > 0) {{
      el.scrollIntoView({{behavior: 'smooth', block: 'start'}});
    }} else if (++tries < 12) {{
      window.requestAnimationFrame(findAndFocus);
    }}
  }};
  window.requestAnimationFrame(() => window.requestAnimationFrame(findAndFocus));
}})();
</script>
""", unsafe_allow_javascript=True)


def yasam_ticaret_sayfasi(mode:str):
    df,status=veri_yukle()
    if df is None: return None
    geo=il_sinirlari()
    canonical={normalize_name(f['properties']['shapeName']):f['properties']['shapeName']
               for f in geo['features']}
    if set(df.il.map(normalize_name)) != set(canonical):
        st.error('İlçe nüfusu ile 81 ilin harita adları örtüşmüyor; eksik alanlar düzeltilecek.')
        return None
    df=df.copy()
    df['il']=df['il'].map(lambda value: canonical[normalize_name(value)])
    province=illere_ozet(df)
    city=st.session_state.get('secilen_il','Ankara')
    if city not in province.İl.tolist():city='Ankara'
    name='Yaşam Kalitesi' if mode=='yasam' else 'Ticari Potansiyel'
    if mode=='yasam':
        options=['Nüfus (2025)','İlçe sayısı']
        if 'Ortalama ilçe SEGE sırası' in province:
            options.append('Ortalama ilçe SEGE sırası')
    else:
        options=['Sektörel fırsat puanı','Nüfus (2025)']
        if 'Ortalama ilçe SEGE sırası' in province:
            options.append('Ortalama ilçe SEGE sırası')
        options.append('İlçe sayısı')
        if status.get('osm_aktif'):
            options+=['OSM yeme-içme kaydı','OSM perakende kaydı','OSM hizmet kaydı',
                      'OSM lojistik kaydı','OSM ulaşım kaydı']

    # Masaüstünde mevcut 4 sütun oranı korunur. Mobilde bu ortak filtre
    # şeridi CSS ile tek satırda yatay kaydırılabilir hale gelir.
    with st.container(key=f'atlas_{mode}_filter_row'):
        filtre, ikinci_kutusu, ilkutusu, ilcekutusu = st.columns(
            [1.08, 1.08, 1.0, 1.18], gap='small', wrap=False)
        if mode=='yasam':
            with ikinci_kutusu:
                pref=st.selectbox('Yaşam tercihi',['Dengeli','Daha sakin','Daha hareketli'],
                                  key='v34_preference')
        with filtre:
            layer=st.selectbox('Harita göstergesi',options,key=mode+'_layer',filter_mode=None)
        if mode=='ticaret':
            with ikinci_kutusu:
                sector=st.selectbox('Analiz edilecek sektör',list(SEKTOR_AGIRLIKLARI),
                                    key='v34_sektor',filter_mode=None)
            province=province.merge(ticari_firsat_il_katmani(df,sector),on='İl',validate='one_to_one')
        else:
            sector='Yeme-içme'
        with ilkutusu:
            city=il_secimi(sorted(province.İl.tolist()),mode,label='Şehir ara / seç')
        with ilcekutusu:
            ilce_arama(df,mode,label='İlçe ile il bul')
    map_area, place_panel=st.columns([3.0,1.0],gap='small')
    if mode=='ticaret':
        pref='Dengeli'
    with map_area:
        ortak_harita(geo,province,layer,layer,mode,
                     il_degerlerini_yaz=(mode=='ticaret' and layer in ('Sektörel fırsat puanı', 'İlçe sayısı')),
                     yukseklik=610)
        if mode=='ticaret' and layer=='Sektörel fırsat puanı':
            st.caption(f'Harita sektörü: **{sector}** · Her ilin ulusal ölçekte en yüksek puanlı üç ilçesinin ortalaması.')
    city=st.session_state.get('secilen_il',city)
    local_rank,local_meta=sirala_ilceler(df,mode,'İl içi',city,sector,pref)
    # Mobilde harita ve il bilgisi ardışık görünür. Önceki düzende harita
    # sütunundaki sıralamalar, sağdaki il kartından önce geliyordu.
    # Masaüstü kartı aşağıda kendi sağ sütununda aynen korunuyor.
    with map_area:
        with st.container(key=f'atlas_{mode}_mobile_result'):
            with st.container(border=True):
                st.markdown('### 📍 '+city)
                _siralamaya_ve_karsilastirmaya_gecis(mode, location='mobile')
                if not local_rank.empty:
                    aciklama_alani(local_rank,local_meta,key_suffix='_mobile')
                il_paneli_gecisleri(name, key=mode+'_mobile')
        _mobil_il_kartina_odaklan(mode, city)
    with place_panel:
        with st.container(key=f'atlas_{mode}_desktop_result'):
            with st.container(border=True):
                st.markdown('### 📍 '+city)
                _siralamaya_ve_karsilastirmaya_gecis(mode, location='desktop')
                if not local_rank.empty:
                    aciklama_alani(local_rank,local_meta)
                il_paneli_gecisleri(name, key=mode)
    # Sıralamalar yalnızca HARİTA sütununda yer alır. Sağdaki il kartının
    # altına uzanmaz; harita genişliğiyle aynı sol hizaya sahiptir.
    with map_area:
        siralama_alani(df,mode,city,sector,pref)
    if mode=='ticaret':
        if status.get('osm_aktif'):
            with st.expander(f'İşletme ve ulaşım sayıları · {city}', expanded=False):
                subset=df[df.il==city].copy()
                business=SEKTOR_SUTUNLARI[sector]
                cols=['ilce','nufus',business,'osm_ulasim']
                st.dataframe(subset[cols].sort_values(business,ascending=False).rename(columns={
                    'ilce':'İlçe','nufus':'Nüfus (2025)',business:'OSM sektörel kayıt','osm_ulasim':'OSM durak/istasyon kaydı'}),
                    hide_index=True,use_container_width=True)
        if status.get('kira_kapsami'):
            st.markdown('### Ticari kira')
            local_rent=df[(df.il==city)&df.kira_m2_tl.notna()]
            if not local_rent.empty:
                st.dataframe(local_rent[['ilce','kira_m2_tl','ilan_adedi','kaynak','tarih']].rename(columns={
                    'ilce':'İlçe','kira_m2_tl':'İşyeri ilan kirası TL/m²',
                    'ilan_adedi':'İlan örneklemi','kaynak':'Kaynak','tarih':'Güncelleme tarihi'}),
                    hide_index=True,use_container_width=True)

    with st.expander('Veri kaynakları ve puanlama yöntemi'):
        st.markdown('**Nüfus:** 2025 TÜİK ADNKS temelli ilçe derlemesi. '
                    '**Gelişmişlik:** İlçe SEGE-2022, eğitim ve sağlık dahil 56 değişkenli araştırma. '
                    '**İşletme ve ulaşım:** OpenStreetMap / Geofabrik kayıtları.')
        st.write('Her ilçe aynı karşılaştırma evreninde kendi göstergelerine göre puanlanır. '
                 'Sektör ağırlıkları ve ikinci ilçeyle karşılaştırma yukarıdaki sayısal ayrıntılarda yer alır.')
        st.markdown('[OpenStreetMap / Geofabrik](https://download.geofabrik.de/europe/turkey.html) · '
                    '[2022 İlçe SEGE (Sanayi ve Teknoloji Bakanlığı)](https://www.sanayi.gov.tr/bolgesel-kalkinma-faaliyetleri/analitik-calismalar/01161b) · '
                    '[İlçe nüfusu](https://github.com/topografya/veri) · '
                    '[Sınır verisi](https://rodostoteknoloji.com/online-tools/turkey-boundaries.html)')
    return df
