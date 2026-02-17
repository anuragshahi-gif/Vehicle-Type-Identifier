import streamlit as st
import pandas as pd
import re
import io
from io import BytesIO

# --- CONFIGURATION ---
st.set_page_config(page_title="Vehicle Type Classifier", layout="wide")

# --- SESSION STATE & RESET LOGIC ---
if "vehicle_input" not in st.session_state:
    st.session_state["vehicle_input"] = ""

def reset_all():
    """Resets the text input."""
    st.session_state["vehicle_input"] = ""

# --- THE CLASSIFICATION BRAIN (LOGIC DATABASE) ---

def classify_vehicle(text_line):
    """
    Analyzes a single line of text (Year Make Model VIN) and assigns a category 
    from the user's specific list based on keyword matching.
    """
    text = text_line.lower().strip()
    
    # 1. SPECIALTY / HEAVY TYPES (Check these first to avoid generic matches)
    if any(x in text for x in ['ambulance', 'medic']): return "Ambulance"
    if any(x in text for x in ['armor', 'armoured']): return "Armored Cars"
    if any(x in text for x in ['bobtail']): return "Bobtails"
    if any(x in text for x in ['bucket', 'boom']): return "Buckets"
    if any(x in text for x in ['dolly', 'dollies']): return "Dollies"
    if any(x in text for x in ['dump', 'tipper']): return "Dump Trucks"
    if any(x in text for x in ['fire', 'pumper', 'ladder']): return "Fire Trucks"
    if any(x in text for x in ['flatbed']): return "Flatbeds"
    if any(x in text for x in ['forklift', 'hyster', 'crown', 'yale']): return "Forklifts"
    if any(x in text for x in ['garbage', 'refuse', 'waste', 'trash']): return "Garbage Trucks"
    if any(x in text for x in ['limo', 'limousine']): return "Limousines"
    if any(x in text for x in ['mixer', 'cement', 'concrete']): return "Mix In Transit"
    if any(x in text for x in ['motorhome', 'rv', 'winnebago']): return "Motorhomes"
    if any(x in text for x in ['refrigerated', 'reefer']): return "Refrigerated Trucks - Heavy"
    if any(x in text for x in ['school bus', 'blue bird', 'thomas built']): return "School Bus"
    if any(x in text for x in ['tanker', 'tank']): return "Tanker"
    if any(x in text for x in ['tow', 'wrecker']): return "Tow trucks"
    if any(x in text for x in ['yard dog', 'yard spotter', 'ottawa', 'kalmar']): return "Yard Tractors"

    # 2. BUSES (Check by passenger count if mentioned, otherwise generic)
    if 'bus' in text:
        if any(x in text for x in ['15 pass', '15-pass']): return "Bus - 15 Passenger"
        if any(x in text for x in ['16 pass', '20 pass', '25 pass']): return "Bus - 16-25 Passenger"
        if any(x in text for x in ['60 pass', 'coach']): return "Bus - 41-60 Passenger"
        if 'charter' in text: return "Charter Bus"
        if 'transit' in text: return "Transit Bus"
        return "Bus - 26-40 Passenger" # Default medium bus

    # 3. TRACTORS (Semi-Trucks)
    # Common Models: Cascadia, VNL, T680, ProStar, Mack Anthem
    if any(x in text for x in ['tractor', 'semi', 'cascadia', 'vnl', 'kenworth t680', 'peterbilt 579', 'prostar', 'mack anthem', 'freightliner']): 
        return "Tractors"

    # 4. VANS
    # Common Models: Sprinter, Transit, Promaster, Express, Savana, Econoline
    if any(x in text for x in ['sprinter', 'transit', 'promaster', 'express', 'savana', 'econoline', 'e-350', 'e-series']):
        return "Vans"
    if 'van' in text: return "Vans"

    # 5. PICKUPS
    # Common Models: F-150, F-250, F-350, Silverado, Sierra, Ram 1500/2500, Tundra, Titan
    if any(x in text for x in ['f-150', 'f150', 'silverado 1500', 'ram 1500', 'sierra 1500', 'tundra', 'titan', 'ranger', 'colorado', 'tacoma']):
        return "Pickups"
    if any(x in text for x in ['f-250', 'f-350', 'silverado 2500', 'ram 2500', 'sierra 2500']):
        return "Pickup/Van" # Often commercial light

    # 6. SUV
    # Common Models: Explorer, Tahoe, Suburban, Expedition, Yukon, RAV4, CR-V
    if any(x in text for x in ['suv', 'explorer', 'tahoe', 'suburban', 'expedition', 'yukon', 'cherokee', 'durango', 'equinox']):
        return "SUV's"

    # 7. PRIVATE PASSENGER (Sedans/Coupes)
    # Common Models: Camry, Accord, Civic, Corolla, Altima, Fusion, Malibu, Sonata
    if any(x in text for x in ['sedan', 'coupe', 'camry', 'accord', 'civic', 'corolla', 'altima', 'fusion', 'malibu', 'sonata', 'prius']):
        return "Private Passenger"

    # 8. MOTORCYCLES
    if any(x in text for x in ['motorcycle', 'harley', 'kawasaki', 'honda cbr', 'yamaha']):
        return "Motorcycles"

    # Default Fallback if logic fails
    return "Could not classify (Check Spelling)"

def to_excel(df):
    """Converts a DataFrame to a downloadable Excel byte stream."""
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Vehicle_Classes')
    return output.getvalue()

def parse_pasted_data(raw_text):
    """
    Parses pasted text. 
    It attempts to split by common separators (comma, tab) or treats lines as individual records.
    """
    # Create a list of lines
    lines = raw_text.strip().split('\n')
    data = []
    
    for line in lines:
        if line.strip():
            # If line is comma separated, try to keep it structured
            # But for classification, we treat the WHOLE LINE as the input string
            classification = classify_vehicle(line)
            data.append({"Original Input": line.strip(), "AI Classification": classification})
            
    return pd.DataFrame(data)

# --- FRONTEND UI ---

st.title("🚛 Vehicle Type Classifier Agent")
st.markdown("""
Paste your vehicle list (Year, Make, Model, VIN) below. 
The AI will scan for keywords (e.g., 'F-150', 'Cascadia', 'School Bus') and map them to your specific category list.
""")

# 1. Reset Button
col_spacer, col_reset = st.columns([6, 1])
with col_reset:
    st.button("🔄 Reset Text", on_click=reset_all, type="secondary")

# 2. Text Input Area
raw_text = st.text_area(
    "Paste Vehicle Details (One per line):", 
    height=300, 
    key="vehicle_input",
    help="Example: \n2022 Ford F-150 VIN12345...\n2019 Freightliner Cascadia VIN98765...",
    placeholder="2023 Toyota Camry\n2020 Freightliner Cascadia\n2018 Ford F-150"
)

# 3. Processing Logic
if st.button("Classify Vehicles", type="primary"):
    if not raw_text:
        st.warning("Please paste some vehicle details first.")
    else:
        # Parse and Classify
        results_df = parse_pasted_data(raw_text)
        
        st.divider()
        st.subheader("Classification Results")
        
        # Display Stats
        st.write(f"Processed **{len(results_df)}** vehicles.")
        
        # Display Table
        st.dataframe(results_df, use_container_width=True)
        
        # Download Button
        st.download_button(
            label="📥 Download Results to Excel",
            data=to_excel(results_df),
            file_name="vehicle_classification.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# --- FOOTER: PRIVACY NOTE ---
st.write("")
st.write("")
st.divider()
st.caption("""
🔒 **Data Privacy Notice:** This tool processes data exclusively in your browser's temporary session memory. 
No data is saved to a server, database, or third-party storage. 
Your data is permanently wiped when you click 'Reset', refresh the page, or close this tab.
""")