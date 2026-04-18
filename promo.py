import streamlit as st
from PIL import Image
import os

st.title("AI Manufacturing Defect Generator")

# --- DROPDOWNS ---
process = st.selectbox("Select Process", ["welding", "casting"])
defect = st.selectbox("Select Defect", ["crack", "porosity"])
severity = st.selectbox("Select Severity", ["low", "medium", "high"])

# --- GENERATION FUNCTION ---
def generate_image(process, defect, severity):
    try:
        # Load base image
        base_path = f"{process}_base.png"
        base = Image.open(base_path).convert("RGBA")

        # Load defect image (FIXED, not random)
        defect_path = f"{defect}.png"
        defect_img = Image.open(defect_path).convert("RGBA")

        # --- CONTROL SIZE (severity) ---
        if severity == "low":
            size = (40, 40)
        elif severity == "medium":
            size = (70, 70)
        else:
            size = (100, 100)

        defect_img = defect_img.resize(size)

        # --- CONTROL POSITION (not random) ---
        if defect == "crack":
            x, y = base.width // 2, base.height // 2   # center
        elif defect == "porosity":
            x, y = base.width // 3, base.height // 2   # side
        else:
            x, y = base.width // 4, base.height // 2

        # Paste defect on base
        base.paste(defect_img, (x, y), defect_img)

        return base

    except Exception as e:
        return str(e)


# --- BUTTON ---
if st.button("Generate Image"):
    result = generate_image(process, defect, severity)

    if isinstance(result, Image.Image):
        st.image(result, caption=f"{process} with {defect} ({severity})")
    else:
        st.error(result)