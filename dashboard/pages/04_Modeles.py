import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

st.title("🤖 Modèles & Performances")
st.markdown("Vue d'ensemble des modèles entraînés durant le projet (Sprint 5).")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CSV_PATH = PROJECT_ROOT / "reports" / "sprint_05_final_comparison.csv"

if CSV_PATH.exists():
    df = pd.read_csv(CSV_PATH)
    
    st.subheader("Tableau Comparatif Final")
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    st.subheader("Analyse Radar des Champions")
    
    # Radar chart
    categories = ['F1-Macro', 'F1 needs repair', 'F1 non-functional', 'Accuracy', 'ROC-AUC']
    
    top_models = df.head(3)
    
    fig = go.Figure()
    
    for i, row in top_models.iterrows():
        fig.add_trace(go.Scatterpolar(
            r=[row[c] for c in categories],
            theta=categories,
            fill='toself',
            name=row['Modèle']
        ))
        
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1])
        ),
        showlegend=True,
        template="plotly_dark",
        margin=dict(l=80, r=80, t=20, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.markdown("### 🏆 Explication du Modèle Champion (XGBoost)")
    st.info(\"""
    **Pourquoi XGBoost ?**
    - Il offre le meilleur **F1-Macro** global.
    - Excellente capacité à isoler la classe minoritaire **'needs repair'** (grâce à la pondération et l'ajustement du seuil).
    - Un temps d'inférence extrêmement faible (idéal pour un dashboard en temps réel recevant des flux MQTT).
    - Contrairement aux ensembles hybrides ou au Deep Learning pur, il conserve une forte **interprétabilité** avec l'extraction des Feature Importances.
    \""")
    
    if st.button("Générer Rapport PDF"):
        st.success("Fonctionnalité de génération de rapport déclenchée (Mock).")
else:
    st.warning("Fichier de comparaison introuvable (sprint_05_final_comparison.csv). Assurez-vous d'avoir exécuté le notebook du Sprint 5.")
