import csv, math, urllib.request
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image
from ultralytics import YOLO

BASE = Path(__file__).parent
DATA = BASE / "data"
REPORTS = DATA / "hazard_reports.csv"
MODEL = BASE / "models" / "pothole_best.pt"
MODEL_URL = "https://huggingface.co/peterhdd/pothole-detection-yolov8/resolve/main/best.pt"

st.set_page_config(page_title="LaneLens AI", page_icon="🛣️", layout="wide")
st.title("🛣️ LaneLens AI")
st.subheader("Intelligent Two-Wheeler Road Hazard Early-Warning System")
st.write("Detect visible potholes, report road hazards and check whether a reported hazard is near a rider's entered location.")

st.warning("Student proof-of-concept only. Do not use this app while riding. It does not provide certified navigation, guaranteed detection, automatic GPS tracking or emergency alerts. Stop in a safe place before using a phone.")

def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2-lat1)
    dl = math.radians(lon2-lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*r*math.asin(math.sqrt(a))

def load_reports():
    if REPORTS.exists():
        try:
            return pd.read_csv(REPORTS)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame(columns=["timestamp","hazard_type","location_name","latitude","longitude","severity","notes","source"])

def save_report(row):
    DATA.mkdir(exist_ok=True)
    exists = REPORTS.exists()
    with REPORTS.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        if not exists:
            w.writeheader()
        w.writerow(row)

@st.cache_resource
def get_model():
    if not MODEL.exists():
        with st.spinner("Downloading the public pothole model for first use..."):
            urllib.request.urlretrieve(MODEL_URL, MODEL)
    return YOLO(str(MODEL))

tab_detect, tab_report, tab_nearby = st.tabs(["🔎 AI pothole detection", "📍 Report a road hazard", "🚨 Nearby hazard check"])

with tab_detect:
    st.markdown("### Analyse a road photograph")
    photo = st.file_uploader("Choose a road image (JPG, JPEG or PNG)", type=["jpg","jpeg","png"], key="road_image")
    if photo:
        image = Image.open(photo).convert("RGB")
        st.image(image, caption="Uploaded road image", use_container_width=True)
        if st.button("Detect potholes with AI", type="primary"):
            try:
                model = get_model()
                result = model.predict(image, conf=0.25, verbose=False)[0]
                count = len(result.boxes) if result.boxes is not None else 0
                annotated = result.plot()
                st.image(annotated, caption="AI pothole detections", channels="BGR", use_container_width=True)
                st.metric("Potholes detected", count)
                if count:
                    st.info("Potential pothole(s) detected. Please verify visually and report the location. Detection confidence does not measure pothole depth or danger.")
                else:
                    st.info("No pothole was detected in this image. This does not prove the road is safe; the model can miss hazards.")
                st.caption("The included public model detects one class: pothole. It does not detect pedestrians, gravel, open drains or waterlogging.")
            except Exception as e:
                st.error(f"Could not load or run the model: {e}")
                st.write("Check internet access and install requirements from requirements.txt.")

with tab_report:
    st.markdown("### Add a hazard report")
    st.write("Enter coordinates from a map or use sample coordinates for a classroom demonstration. This prototype does not read GPS automatically.")
    with st.form("hazard_form"):
        htype = st.selectbox("Hazard type", ["Pothole","Loose gravel / debris","Waterlogging hiding road damage","Open drain / broken road edge","Other"])
        name = st.text_input("Road / landmark name", placeholder="Example: Ukkadam bus stand road, Coimbatore")
        c1,c2 = st.columns(2)
        lat = c1.number_input("Latitude", value=11.0168, format="%.6f")
        lon = c2.number_input("Longitude", value=76.9558, format="%.6f")
        severity = st.select_slider("Reported severity (human estimate)", options=["Low","Medium","High"], value="Medium")
        notes = st.text_area("Additional notes (optional)")
        submitted = st.form_submit_button("Save hazard report")
        if submitted:
            if not name.strip():
                st.error("Enter a road or landmark name.")
            elif not (-90 <= lat <= 90 and -180 <= lon <= 180):
                st.error("Enter valid latitude and longitude.")
            else:
                save_report({"timestamp":datetime.now().isoformat(timespec="seconds"),"hazard_type":htype,"location_name":name.strip(),"latitude":lat,"longitude":lon,"severity":severity,"notes":notes.strip(),"source":"Manual community report"})
                st.success("Hazard report saved on this computer.")

with tab_nearby:
    st.markdown("### Check for reported hazards near a rider")
    st.write("Enter the rider's current coordinates while safely stopped. The app compares them with saved reports.")
    c1,c2,c3 = st.columns(3)
    rider_lat = c1.number_input("Rider latitude", value=11.0168, format="%.6f", key="r_lat")
    rider_lon = c2.number_input("Rider longitude", value=76.9558, format="%.6f", key="r_lon")
    radius = c3.slider("Search radius (km)", 0.1, 10.0, 2.0, 0.1)
    df = load_reports()
    if st.button("Find nearby reported hazards"):
        if df.empty:
            st.info("No saved reports yet. Add one in the Report a road hazard tab.")
        else:
            df["distance_km"] = df.apply(lambda x: haversine_km(rider_lat,rider_lon,float(x["latitude"]),float(x["longitude"])),axis=1)
            nearby = df[df["distance_km"] <= radius].sort_values("distance_km")
            if nearby.empty:
                st.success(f"No saved reports found within {radius:.1f} km. This does not mean the road is hazard-free.")
            else:
                st.error(f"{len(nearby)} reported hazard(s) found within {radius:.1f} km. Review only when safely stopped.")
                st.dataframe(nearby[["hazard_type","location_name","severity","distance_km","timestamp","notes"]], use_container_width=True, hide_index=True)

st.divider()
st.markdown("### Community hazard dashboard")
df = load_reports()
if df.empty:
    st.caption("No hazard reports yet. Add a report to populate the dashboard.")
else:
    st.metric("Saved reports", len(df))
    st.dataframe(df.sort_values("timestamp", ascending=False), use_container_width=True, hide_index=True)
    st.download_button("Download hazard reports (CSV)", df.to_csv(index=False).encode("utf-8"), "lanelens_hazard_reports.csv", "text/csv")
st.caption("LaneLens AI | Prototype build | Reports require independent verification by road authorities.")
