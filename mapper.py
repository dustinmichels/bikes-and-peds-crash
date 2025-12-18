import folium
import pandas as pd
from folium.plugins import TimestampedGeoJson


def make_map(gdf, boundary_gdf=None):
    # Ensure your datetime column is in ISO format
    gdf["Crash DateTime"] = pd.to_datetime(gdf["Crash DateTime"])

    # Convert GeoDataFrame to GeoJSON features with 'time'
    features = []
    for _, row in gdf.iterrows():
        feature = {
            "type": "Feature",
            "geometry": row["geometry"].__geo_interface__,
            "properties": {
                "time": row["Crash DateTime"].isoformat(),
                "popup": str(row["Crash DateTime"]),  # optional popup
            },
        }
        features.append(feature)

    geojson = {"type": "FeatureCollection", "features": features}

    # Center map at boundary if provided, otherwise use crash data
    if boundary_gdf is not None:
        centroid = boundary_gdf.geometry.centroid.iloc[0]
        center = [centroid.y, centroid.x]
    else:
        center = [gdf.geometry.y.mean(), gdf.geometry.x.mean()]

    m = folium.Map(location=center, zoom_start=12)

    # Add boundary polygon if provided
    if boundary_gdf is not None:
        folium.GeoJson(
            boundary_gdf,
            style_function=lambda x: {
                "fillColor": "transparent",
                "color": "blue",
                "weight": 2,
                "fillOpacity": 0.1,
            },
            name="Project Area",
        ).add_to(m)

    TimestampedGeoJson(
        geojson,
        period="PT1H",  # time step, e.g., 1 hour (ISO 8601 format)
        add_last_point=True,
        auto_play=False,
        loop=False,
        max_speed=1,
        loop_button=True,
        date_options="YYYY-MM-DD HH:mm:ss",
        time_slider_drag_update=True,
    ).add_to(m)

    return m
