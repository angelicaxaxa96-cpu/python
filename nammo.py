import streamlit as st
import os
import random
from PIL import Image

# ---------------------------
# CONFIGURATION
# ---------------------------
# Change this if your Drive uses another letter/path
BASE_PATH = r"G:\My Drive\manufacturing_datasets"

st.set_page_config(page_title="Manufacturing Image Selector", layout="wide")

st.title("🔍 Manufacturing Defect Image Viewer")

# ---------------------------
# DROPDOWNS
# ---------------------------
process = st.selectbox(
    "Select Process",
    ["welding", "casting", "machining"]
)

defect = st.selectbox(
    "Select Defect Type",
    ["crack", "rust", "porosity", "dent"]
)

# ---------------------------
# BUILD FOLDER PATH
# Example:
# G:\My Drive\manufacturing_datasets\welding\crack
# ---------------------------
folder_path = os.path.join(BASE_PATH, process, defect)

st.write("📁 Folder Path:", folder_path)

# ---------------------------
# LOAD IMAGE
# ---------------------------
if st.button("Generate Image"):

    if os.path.exists(folder_path):

        image_files = [
            f for f in os.listdir(folder_path)
            if f.lower().endswith((".png", ".jpg", ".jpeg"))
        ]

        if image_files:
            selected_image = random.choice(image_files)
            image_path = os.path.join(folder_path, selected_image)

            st.success("Image Found ✅")
            st.image(image_path, caption=selected_image, use_container_width=True)

        else:
            st.warning("No images found in this folder.")

    else:
        st.error("Folder does not exist. Check path.")