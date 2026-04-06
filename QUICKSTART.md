# Quick Start Guide - Image Hallucination Detection

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Step 2: Setup Utils Module
Run the setup script once to create the utilities folder:
```bash
python _setup_utils.py
```

After it completes, you can delete the setup script:
```bash
# Windows
del _setup_utils.py

# Mac/Linux
rm _setup_utils.py
```

### Step 3: Launch the App
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 📖 Using the Image Detection Features

### Tab 3: Check AI Images

The app now has **3 detection modes** for images:

#### 🔍 Mode 1: Verify AI Description
**Use case:** Check if an AI's description of an image is accurate

**Steps:**
1. Upload an image (JPG, PNG, WEBP)
2. Paste the AI's description (e.g., from ChatGPT Vision, Claude, Gemini)
3. Click "Analyze Description"

**What you get:**
- Sentence-by-sentence accuracy scores
- Ground-truth caption from BLIP model
- Detected objects with confidence scores
- Color-coded verdict (Green = accurate, Red = hallucinated)

**Example:**
- Image: Photo of a cat on a couch
- AI says: "A fluffy white Persian cat lounging on a red velvet sofa"
- App checks: Is it white? Is it Persian? Is the sofa red velvet?

---

#### 🎨 Mode 2: Check Prompt-Image Match
**Use case:** Verify if a generated image matches its prompt

**Steps:**
1. Enter the text prompt you used
2. Upload the AI-generated image (DALL-E, Midjourney, Stable Diffusion, etc.)
3. Click "Check Alignment"

**What you get:**
- CLIP similarity score (0-100%)
- List of objects found vs missing
- Overall alignment verdict
- All detected objects

**Example:**
- Prompt: "A futuristic city at sunset with flying cars"
- Generated image: Cityscape with sunset, but no flying cars
- App detects: Missing "cars", has "buildings" and "sky"

---

#### ✅ Mode 3: Verify Object Claims
**Use case:** Check if claimed objects actually exist in an image

**Steps:**
1. Upload an image
2. Type your claims: "This image contains a dog, a car, and a tree"
3. Adjust confidence threshold (lower = more detections)
4. Click "Verify Claims"

**What you get:**
- ✓ Verified objects (found in image)
- ✗ Hallucinated objects (not found)
- All detected objects with confidence scores
- Percentage of false claims

**Example:**
- Claim: "This photo has a dog and a bicycle"
- Image: Actually contains a dog and a car (no bicycle)
- App shows: ✓ dog (verified), ✗ bicycle (hallucinated), Extra: car

---

## 🎯 Tips for Best Results

### Image Quality
- Use clear, well-lit images
- Avoid very small or blurry images
- Supported formats: JPG, JPEG, PNG, WEBP
- Max file size: 10 MB

### Confidence Threshold (Mode 3)
- **High (0.7-0.9)**: Fewer detections, but very accurate
- **Medium (0.4-0.6)**: Balanced (recommended)
- **Low (0.1-0.3)**: More detections, but may include false positives

### Object Claims (Mode 3)
- Use simple, common object names: "dog", "car", "tree"
- Avoid abstract concepts: "happiness", "energy"
- YOLO can detect 80 common objects (people, animals, vehicles, furniture, etc.)

---

## 🤖 Models Used for Images

| Model | Purpose | Size | Speed |
|-------|---------|------|-------|
| BLIP (base) | Generate image captions | 990 MB | ~2-3 sec |
| CLIP (ViT-B/32) | Text-image similarity | 350 MB | ~1 sec |
| YOLOv8 (nano) | Object detection | 6 MB | <1 sec |

**First run:** Models download automatically from Hugging Face and Ultralytics (takes 5-10 min)  
**Subsequent runs:** Models load from cache (takes 10-30 sec)

---

## 💡 Example Use Cases

1. **Fact-check social media images**: "Does this photo really show what they claim?"
2. **Verify AI-generated art**: "Did DALL-E include everything I asked for?"
3. **Test AI vision models**: "How accurate is GPT-4 Vision at describing images?"
4. **Detect fake product photos**: "Does this item actually look like the description?"
5. **Educational demos**: Teach students about AI hallucinations with visual examples

---

## 🐛 Troubleshooting

### "Model not found" error
```bash
# Re-run setup script
python _setup_utils.py
```

### "Out of memory" error
- Close other applications
- Use smaller images (<5MB)
- Restart the Streamlit app

### "YOLO download failed"
The YOLO model downloads on first use. If it fails:
```bash
# Manually download
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

### Slow performance
- First run is always slow (model downloads + initialization)
- CPU mode is 5-10x slower than GPU
- Consider using smaller images

---

## 📚 Learn More

- [BLIP Model Paper](https://arxiv.org/abs/2201.12086)
- [CLIP Model Paper](https://arxiv.org/abs/2103.00020)
- [YOLOv8 Documentation](https://docs.ultralytics.com/)
- [Project Plan](../session-state/.../plan.md) - Technical implementation details

---

Made with ❤️ using Streamlit, Hugging Face, and Ultralytics
