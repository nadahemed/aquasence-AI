import plotly.express as px

def render_map(df):
    color_discrete_map = {
        'functional': '#22c55e',
        'functional needs repair': '#f59e0b',
        'non functional': '#ef4444'
    }
    
    fig = px.scatter_mapbox(
        df, 
        lat="latitude", 
        lon="longitude", 
        color="status_group",
        color_discrete_map=color_discrete_map,
        hover_name="id",
        hover_data=["region", "basin"],
        zoom=4.5,
        center={"lat": -6.3690, "lon": 34.8888},
        mapbox_style="carto-darkmatter"
    )
    fig.update_layout(
        margin={"r":0,"t":0,"l":0,"b":0},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01,
            bgcolor="rgba(30,41,59,0.8)",
            font=dict(color="white")
        )
    )
    return fig
