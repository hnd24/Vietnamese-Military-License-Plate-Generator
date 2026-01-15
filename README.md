# Vietnamese Military License Plate Generator (Synthetic Dataset)

This project is a Python-based tool designed to generate **synthetic datasets of Vietnamese Military License Plates** (Red background, White text). It is optimized for training Object Detection models (like YOLOv5, YOLOv8, etc.) by automatically generating images along with their corresponding YOLO format annotation files (`.txt`).


## 🚀 Features

* **Realistic Generation:** Uses real textured backgrounds (brushed metal, grunge) to simulate real-world conditions.
* **Auto-Annotation:** Automatically generates bounding boxes for each character and saves them in YOLO format (`class x_center y_center width height`).
* **Smart Detection:** Uses Otsu Thresholding to accurately detect white text on red backgrounds without manual coordinate hardcoding.
* **Customizable:** Easy to adjust fonts, colors, templates, and backgrounds.
* **Augmentation:** Supports basic augmentation (rotation, blur) to make the dataset more robust.

## 🛠️ Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/YourUsername/Vietnamese-Military-Plate-Generator.git](https://github.com/YourUsername/Vietnamese-Military-Plate-Generator.git)
    cd Vietnamese-Military-Plate-Generator
    ```

2.  **Install dependencies:**
    Ensure you have Python 3.8+ installed. Run the following command:
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: Key libraries include `opencv-python`, `numpy`, `pillow`, `progressbar2`)*

3.  **Prepare Resources:**
    * Ensure the `background/` folder contains your red plate base images (e.g., `rec_red.jpg`, `square_red.jpg`).
    * Ensure the font file `MyFont-Regular_ver3.otf` (or your custom font) is in the root directory.

## 💻 Usage

To generate a dataset, run the `synthesis_plate.py` script.

### Basic Command
Generate 100 images into the `dataset_bien_do` folder:

```bash
python synthesis_plate.py --numb 100 --output_dir dataset_bien_do# Vietnamese-Military-License-Plate-Generator
# Vietnamese-Military-License-Plate-Generator
