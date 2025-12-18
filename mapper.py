import folium
import geopandas as gpd
import pandas as pd
from folium.plugins import TimestampedGeoJson

CATEGORIES = {"Pedestrian": "red", "Bicyclist": "blue", "Car-Car": "grey"}


def get_centroid(gdf):
    """Get centroid of a GeoDataFrame by projecting to MA State Plane."""
    # MA State Plane (NAD83) - EPSG:26986
    gdf_projected = gdf.copy().to_crs(epsg=26986)
    centroid = gdf_projected.geometry.centroid.iloc[0]
    # Project back to WGS84 for folium
    centroid_gdf = gpd.GeoDataFrame(geometry=[centroid], crs=26986)
    centroid_wgs84 = centroid_gdf.to_crs(epsg=4326).geometry.iloc[0]
    return [centroid_wgs84.y, centroid_wgs84.x]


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
        center = get_centroid(boundary_gdf)
        zoom_start = 16  # Closer zoom for boundary
    else:
        center = [gdf.geometry.y.mean(), gdf.geometry.x.mean()]
        zoom_start = 12

    m = folium.Map(location=center, zoom_start=zoom_start)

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


def make_map_categorized(gdf, boundary_gdf=None):
    # Ensure your datetime column is in ISO format
    gdf["Crash DateTime"] = pd.to_datetime(gdf["Crash DateTime"])

    # Center map at boundary if provided, otherwise use crash data
    if boundary_gdf is not None:
        center = get_centroid(boundary_gdf)
        zoom_start = 16  # Closer zoom for boundary
    else:
        center = [gdf.geometry.y.mean(), gdf.geometry.x.mean()]
        zoom_start = 12

    m = folium.Map(location=center, zoom_start=zoom_start)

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

    # Add points for each category
    for category, color in CATEGORIES.items():
        # Filter data for this category
        category_gdf = gdf[gdf["User Category"] == category]

        if len(category_gdf) > 0:
            # Create feature group for this category
            feature_group = folium.FeatureGroup(name=category)

            # Add each point
            for _, row in category_gdf.iterrows():
                folium.CircleMarker(
                    location=[row.geometry.y, row.geometry.x],
                    radius=5,
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=0.6,
                    opacity=0.8,
                    popup=f"{category}<br>{row['Crash DateTime']}",
                ).add_to(feature_group)

            feature_group.add_to(m)

    # Add layer control to toggle categories
    folium.LayerControl().add_to(m)

    return m
