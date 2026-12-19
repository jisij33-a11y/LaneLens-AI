# LaneLens AI — Intelligent Two-Wheeler Road Hazard Early-Warning System

**Selected hackathon theme:** Protecting Two-Wheeler Riders and Pedestrians  
**Participant/team size:** Solo participant (1 member)  
**Project status:** Student proof-of-concept starter build. Test on your own computer before describing it as a working demo.

## 1. Theme
This project addresses the hackathon theme **Protecting Two-Wheeler Riders and Pedestrians**. Its first prototype focuses on helping two-wheeler riders identify and share reports of visible road hazards.

## 2. Problem definition
Potholes and other damaged-road hazards can destabilise two-wheelers or cause sudden braking and swerving. Riders may encounter hazards they did not know about, while road reports can be scattered and difficult to prioritise for inspection.

## 3. Road users and place
Primary users are two-wheeler riders; pedestrians may also benefit from better reporting of dangerous road edges and damaged walking areas. Secondary users are road-maintenance teams. A proposed initial pilot area is selected roads in Coimbatore, Tamil Nadu; no field deployment or local survey is claimed yet.

## 4. Proposed solution
LaneLens AI combines (a) AI pothole detection from an uploaded road image, (b) community entry of road hazard reports with coordinates, and (c) a nearby-hazard check that calculates distance between a rider-entered coordinate and saved reports. A dashboard displays reports and supports CSV export.

## 5. Novelty
The novelty is the combined workflow: visual pothole screening, geotagged community reports, and distance-based nearby-hazard lookup in one rider-safety prototype. Unlike a standalone image detector, it connects a detected hazard to a location-reporting and awareness workflow. The first build uses manual coordinate entry; automatic GPS, route-aware alerts and live mobile notifications are future work, not current capabilities.

## 6. Road safety impact
Target outcome: make visible road hazards easier to report and help riders and road-maintenance teams find previously reported hazards. Pilot measures should include detection precision/recall on a labelled image set, percentage of reports confirmed during field checks, duplicate-report rate, and time from report to inspection. No crash reduction or real-world safety improvement is claimed until evaluated in a controlled pilot.

## 7. Evidence
The IIT Madras Centre of Excellence for Road Safety hackathon page describes the three themes and cites 2024 road-fatality statistics, including the high share of two-wheeler occupants and pedestrians among road deaths. See: https://coers.iitm.ac.in/road-safety-hackathon-2027/ . The prototype uses a public one-class pothole detector: https://huggingface.co/peterhdd/pothole-detection-yolov8 . Its model card states YOLOv8s, one class (pothole), and Apache-2.0 model-card licence. The model has not been independently evaluated by this project team.

## 8. Feasibility
Initial deployment needs a Windows/Linux laptop, internet for installing packages and downloading model weights, and road images from a phone camera. The prototype uses Python, Streamlit, Pandas, Pillow and Ultralytics. Estimated incremental cost can be near ₹0 if existing devices and free software are used; data/internet and optional hosting costs may apply. A real deployment would require field validation, privacy safeguards, reliable GPS, a mobile interface and coordination with road authorities.

---

# Technical README — Proof of Concept

## Theme and problem
Theme: Protecting Two-Wheeler Riders and Pedestrians. The prototype helps identify visible potholes and organise location-based reports of road hazards.

## Solution overview
The app has three tabs:
1. AI pothole detection from an uploaded image.
2. Manual hazard reporting with road name, coordinates and human-estimated severity.
3. Nearby hazard lookup using the Haversine distance formula and rider-entered coordinates.
A dashboard lists saved reports and allows CSV download.

## How it works
- Streamlit provides the web interface.
- Ultralytics YOLO loads a publicly available one-class pothole model on first detection.
- The model draws bounding boxes around detected potholes.
- The user can separately report potholes, gravel/debris, waterlogging, open drains or damaged road edges.
- The app stores reports locally in `data/hazard_reports.csv`.
- Nearby lookup calculates straight-line distance from the entered rider coordinate to each report coordinate.

**Important technical limits:** the AI model detects potholes only; other hazard categories are manual reports, not AI detections. The app does not automatically read GPS, track a rider, understand lane position, predict collision risk, issue a background audio warning or send live notifications. Distance is straight-line distance, not road-route distance. Users must stop safely before using the phone.

## Setup and run (Windows)
1. Install Python 3.10 or newer.
2. Extract the ZIP file.
3. Open the `LaneLens_AI_PoC` folder.
4. Click the File Explorer address bar, type `cmd`, and press Enter.
5. Run these commands one by one:
   ```bat
   python -m venv .venv
   .venv\Scripts\activate
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   streamlit run app.py
   ```
6. The browser should open the local app, usually at `http://localhost:8501`.
7. The first AI detection downloads the model weights and requires internet access.

Alternative: double-click `run_windows.bat` from the project folder.

## Test plan
- Test at least 20 road images, including clear potholes, small potholes, shadows, patched roads, wet roads and normal roads.
- Save the image, model output and whether the detection was correct.
- For a labelled set, calculate precision, recall and F1; do not claim accuracy without a defined test set.
- Add two sample reports with known coordinates and check that nearby distance ordering is sensible.
- Record any false positives and missed potholes.

## Model and third-party references
- Pothole model card: https://huggingface.co/peterhdd/pothole-detection-yolov8
- Ultralytics prediction documentation: https://docs.ultralytics.com/modes/predict
- Streamlit: https://streamlit.io/
- Python: https://www.python.org/

Check the terms and licences of the model and dependencies before redistribution or commercial use. This is a student proof-of-concept, not a certified safety product.
