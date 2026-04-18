import streamlit as st
import os
from PIL import Image
import json

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Defect Detection System",
    page_icon="🛠️",
    layout="wide"
)

# ---------------- TITLE ----------------
st.title("🛠️ AI-Based Defect Detection Dashboard")
st.subheader("Select Process, Material & Defect to view generated results")

st.markdown("---")

# ---------------- SIDEBAR INPUTS ----------------
st.sidebar.title("🔧 Input Panel")

process = st.sidebar.selectbox(
    "Select Process",
    ["Casting", "Welding", "Machining", "Forging"]
)

material = st.sidebar.selectbox(
    "Select Material",
    ["Steel", "Aluminium", "Plastic", "Copper"]
)

defect = st.sidebar.selectbox(
    "Select Defect Type",
    ["Crack", "Rust", "Porosity", "Deformation"]
)

st.sidebar.markdown("---")

generate = st.sidebar.button("🚀 Generate Result")

# ---------------- SAVE INPUTS (for Colab model communication) ----------------
input_data = {
    "process": process,
    "material": material,
    "defect": defect
}

# Path where Colab reads input
input_path = r"G:/My Drive/input.json"

with open(input_path, "w") as f:
    json.dump(input_data, f)

# ---------------- IMAGE PATH ----------------
base_path = r"G:/My Drive/generated_images"
folder_path = os.path.join(base_path, process, material, defect)

# ---------------- UI DISPLAY ----------------
st.markdown(f"### 📂 Selection: *{process} → {material} → {defect}*")

# ---------------- GENERATE BUTTON ACTION ----------------
if generate:
    st.success("Inputs sent to model. Loading results...")

    if os.path.exists(folder_path):

        images = os.listdir(folder_path)

        if len(images) == 0:
            st.warning("No images found for this selection.")
        else:
            st.success(f"{len(images)} images loaded 🎉")

            # Grid display
            cols = st.columns(3)

            for i, img_name in enumerate(images):
                img_path = os.path.join(folder_path, img_name)

                try:
                    img = Image.open(img_path)

                    with cols[i % 3]:
                        st.image(img, caption=img_name, use_container_width=True)

                except:
                    st.error(f"Error loading {img_name}")

    else:
        st.error("Folder not found. Check Google Drive structure.")

# ---------------- DEFAULT VIEW ----------------
else:
    st.info("👈 Select inputs and click 'Generate Result' to view images")

# ---------------- SIDEBAR INFO ----------------
st.sidebar.markdown("---")
st.sidebar.info("Images are loaded from Google Drive synced folder")

# ---------------- FOOTER ----------------
st.markdown("---")
st.caption("Built using Streamlit + Google Colab + Google Drive 🚀")