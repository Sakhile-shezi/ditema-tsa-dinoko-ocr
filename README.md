# Ditema tsa Dinoko OCR & Syllable Classifier

A custom Python optical character recognition (OCR) pipeline built to segment and classify **Ditema tsa Dinoko** (Southern Bantu featural syllabary) glyphs using computer vision and a modified K-Nearest Neighbors (KNN) classifier.

## Project Structure
```text
├── SPS919_binarization.py   # Grayscale preprocessing & custom binarization drift loops
├── SPS919_cluster.py        # Projection-sum segmentation & cluster-based feature extraction
├── SPS919_classifier.py     # Spatial-weighted KNN classifier with scratch-coded sorting
├── training tiles/          # Reference glyph training tiles
├── ditema_h_words/          # Horizontal word test images
├── ditema_v_words/          # Vertical word test images
├── output images/           # Generated output images
├── test.png                 # Sample test image
└── requirements.txt         # Python dependencies
```

## Key Technical Details
* **Binarization (`SPS919_binarization.py`):** Custom binarization drift loops to separate foreground glyph strokes cleanly from background noise.
* **Segmentation & Resizing (`SPS919_cluster.py`):** Custom projection-sum profiling to isolate syllabic tiles, resized to `28×28` using bilinear interpolation.
* **Classification (`SPS919_classifier.py`):** Modified KNN classifier built without high-level ML wrapper dependencies, featuring:
  * Structural salting parameter (`M = 4`).
  * Spatial-weighted distance metrics emphasizing upper glyph regions (`1.5×` weight on the top 25%, `0.75×` weight on the bottom 25%).
  * Scratch-coded bubble sort for neighbor ranking.

## Setup & Usage
1. Clone the repository:
   ```bash
   git clone [https://github.com/Sakhile-shezi/ditema-tsa-dinoko-ocr.git](https://github.com/Sakhile-shezi/ditema-tsa-dinoko-ocr.git)
   cd ditema-tsa-dinoko-ocr
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the scripts in pipeline order from the project root with your test images in `input/` and training tiles in `references/`:
   ```bash
   python SPS919_binarization.py
   python SPS919_cluster.py
   python SPS919_classifier.py
   ```