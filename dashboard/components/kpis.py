import streamlit as st

def render_kpis(total, functional, needs_repair, non_functional, alerts_today):
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Pompes (Live)</div><div class="kpi-value">{total}</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">Fonctionnelles</div><div class="kpi-value kpi-functional">{functional}</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">À Réparer</div><div class="kpi-value kpi-repair">{needs_repair}</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">En Panne</div><div class="kpi-value kpi-nonfunctional">{non_functional}</div></div>', unsafe_allow_html=True)
    with col5:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">Alertes (24h)</div><div class="kpi-value kpi-alert">{alerts_today}</div></div>', unsafe_allow_html=True)
