import geopandas as gpd
import pandas as pd

# load crash data
df = pd.read_excel("../data/crash_2016_2025.xls", skiprows=6)

# convert to geospatial
crash_data = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["X Cooordinate"], df["Y Cooordinate"]),
    crs="EPSG:26986",  # mass state plane
)

# load project area
project_area = gpd.read_file("../data/project_area.geojson")

# project it
project_area_stateplane = project_area.to_crs(epsg=26986)


crashes_in_area = crash_data.sjoin(
    project_area_stateplane, how="inner", predicate="within"
)
