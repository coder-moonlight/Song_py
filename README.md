# 🎨 CRIMINAL | ASCII Animation

An experimental Python animation project where images transform into animated ASCII art scenes.

## ✨ About the Project

This project creates a cinematic visual experience using Python, Pygame and NumPy. It transforms 12 images into ASCII-style artwork, with animated particle movements, transitions and visual effects.

## 🌟 Features

- 🎨 12 image-based ASCII art scenes.
- ✨ 22,000 animated dots forming each scene.
- 🌧️ Multiple creative particle transition styles.
- 🎥 Camera movements, zooms and visual effects.
- ❤️ Animated effects and glowing particles.
- 📝 Custom scene captions and timing through `lyrics.txt`.
- 🎬 MP4 video export support using FFmpeg.

## 🛠️ Technologies Used

- Python
- Pygame
- NumPy
- FFmpeg (for video export)

## 📁 Project Structure

Keep the following files together in the same folder:

```text
CRIMINAL-ASCII/
│
├── ascii_story.py
├── lyrics.txt
├── scene01.png
├── scene02.png
├── scene03.png
├── scene04.png
├── scene05.png
├── scene06.png
├── scene07.png
├── scene08.png
├── scene09.png
├── scene10.png
├── scene11.png
└── scene12.png
```

**Note:** The script creates `lyrics.txt` automatically if it doesn't exist. All 12 scene images are required.

## 🚀 Installation & Setup

**1. Clone the repository**

```bash
git clone YOUR_REPOSITORY_URL
```

**2. Open the project folder**

```bash
cd CRIMINAL-ASCII
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run the animation**

```bash
python ascii_story.py
```

## 💻 Running in Visual Studio Code

1. Install Python and Visual Studio Code.
2. Open VS Code and install the Python extension by Microsoft.
3. Select **File → Open Folder** and open the project folder.
4. Open **Terminal → New Terminal**.
5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

6. Run the project:

   ```bash
   python ascii_story.py
   ```

## 🎮 Controls

| Key | Action |
|---|---|
| SPACE | Pause / Resume |
| ESC | Exit |

## 🎬 Export as Video

To export the animation as an MP4 video, install FFmpeg and make sure it is available in your system PATH.

Then run:

```bash
python ascii_story.py video
```

The exported video will be saved as `ascii_video.mp4`.

## 🎨 Customization

- Replace the 12 scene images with your own images, keeping the filenames.
- Edit `lyrics.txt` to adjust scene timings and captions.
- Experiment with the visual effects and scene transitions in the Python code.
- 
## 🖼️ Scene Images & Credits

The visual scenes used in this project were generated with the help of AI and are included in the `scenes` folder.

These images are part of the project's visual storytelling and are used to create the animated ASCII scenes.

## 💫 Project Note

This project explores the combination of ASCII art, animation and creative coding to turn static images into a visual storytelling experience.

**Created with Python and creativity.**
