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
            size = …
import streamlit as st
from diffusers import StableDiffusionImg2ImgPipeline
from PIL import Image
import torch
import os

# Metrics
import numpy as np
from torchvision import transforms
import piq
import lpips
from pytorch_fid import fid_score

# -------------------------------
# Load Model
# -------------------------------
@st.cache_resource
def load_model():
    pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
        "runwayml/stable-diffusion-v1-5",
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
    )
    pipe = pipe.to("cuda" if torch.cuda.is_available() else "cpu")
    pipe.enable_attention_slicing()
    return pipe

pipe = load_model()

# -------------------------------
# Load Base Image
# -------------------------------
def load_base_image(process):
    path = f"base_images/{process}.png"
    if os.path.exists(path):
        return Image.open(path).convert("RGB").resize((512, 512))
    return None

# -------------------------------
# Prompt Generator
# -------------------------------
def generate_prompt(process, defect):
    return (
        f"industrial inspection photo, close-up of {process} metal surface, "
        f"showing {defect} defect, realistic texture, high detail, "
        f"factory environment, no humans"
    )

# -------------------------------
# Generate Image
# -------------------------------
def generate_image(base_image, prompt):
    image = pipe(
        prompt=prompt,
        image=base_image,
        strength=0.5,
        guidance_scale=7.5
    ).images[0]
    return image

# -------------------------------
# Save Image
# -------------------------------
def save_image(image, process, defect):
    os.makedirs("generated_images", exist_ok=True)
    filename = f"generated_images/{process}{defect}{np.random.randint(10000)}.png"
    image.save(filename)
    return filename

# -------------------------------
# Load Images for Metrics
# -------------------------------
def load_images(folder):
    transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor()
    ])
    
    images = []
    for file in os.listdir(folder):
        img = Image.open(os.path.join(folder, file)).convert("RGB")
        images.append(transform(img))
    
    return torch.stack(images)

# -------------------------------
# Evaluation Metrics
# -------------------------------
def evaluate_metrics():
    real_path = "real_images"
    fake_path = "generated_images"

    if not os.path.exists(real_path) or not os.path.exists(fake_path):
        return "Folders missing!"

    # FID
    fid = fid_score.calculate_fid_given_paths(
        [real_path, fake_path],
        batch_size=8,
        device="cuda" if torch.cuda.is_available() else "cpu",
        dims=2048
    )

    # Load tensors
    real = load_images(real_path)
    fake = load_images(fake_path)

    # KID
    kid = piq.KID()(real, fake).item()

    # SSIM
    ssim_scores = []
    for i in range(min(len(real), len(fake))):
        score = piq.ssim(real[i].unsqueeze(0), fake[i].unsqueeze(0))
        ssim_scores.append(score.item())
    mean_ssim = np.mean(ssim_scores)

    # LPIPS
    loss_fn = lpips.LPIPS(net='alex')
    lpips_scores = []
    for i in range(min(len(real), len(fake))):
        score = loss_fn(real[i].unsqueeze(0), fake[i].unsqueeze(0))
        lpips_scores.append(score.item())
    mean_lpips = np.mean(lpips_scores)

    return {
        "FID": fid,
        "KID": kid,
        "SSIM": mean_ssim,
        "LPIPS": mean_lpips
    }

# -------------------------------
# STREAMLIT UI
# -------------------------------
st.title("🔧 AI Manufacturing Defect Generator + Evaluation")

process = st.selectbox(
    "Select Process",
    ["welding", "casting", "machining", "molding", "forming"]
)

defect = st.selectbox(
    "Select Defect",
    ["crack", "porosity", "misalignment", "burn mark", "surface roughness"]
)

# Generate Image
if st.button("Generate Image"):
    base_image = load_base_image(process)

    if base_image is None:
        st.error(f"Base image for '{process}' not found!")
    else:
        with st.spinner("Generating..."):
            prompt = generate_prompt(process, defect)
            output = generate_image(base_image, prompt)

            st.image(base_image, caption="Base Image", use_container_width=True)
            st.image(output, caption=f"{process} + {defect}", use_container_width=True)

            filename = save_image(output, process, defect)
            st.success(f"Saved: {filename}")

# Evaluate Metrics
if st.button("Evaluate Model"):
    with st.spinner("Calculating metrics..."):
        results = evaluate_metrics()

        if isinstance(results, dict):
            st.subheader("📊 Performance Metrics")
            st.write(f"*FID:* {results['FID']:.2f}")
            st.write(f"*KID:* {results['KID']:.4f}")
            st.write(f"*SSIM:* {results['SSIM']:.4f}")
            st.write(f"*LPIPS:* {results['LPIPS']:.4f}")
        else:
            st.error(results)