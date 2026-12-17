# SVG Converter (SVG Çevirici)

[Türkçe](README.md) | **English**

A free Windows program that turns images into simple, flat-colored, true vector SVG files.

It opens PNG, JPG, WebP and BMP. Because it merges areas with similar tones, you get a small number of easy-to-edit shapes instead of tens of thousands of tiny pieces. Everything runs on your own computer; the program does not connect to the internet.

![Screenshot of the program](gorseller/screenshot.png)

## Features

- Before and after side by side, zoom with the mouse wheel
- Presets: Comic, Detailed, Very Simple, Logo
- **Protect Face:** the area you draw a box over keeps its detail while the rest is simplified
- Settings for simplicity, number of colors, speck removal and edge cleanup
- English and Turkish: switch with the button at the top right
- Remembers your last settings

## Installation

1. Open PowerShell and install Python. Skip this if you already have it:

   ```
   winget install -e --id Python.Python.3.13
   ```

2. Close PowerShell, open it again and install the required components:

   ```
   py -m pip install vtracer==1.0.0 pillow numpy opencv-python-headless
   ```

3. On this page press the green **Code** button, then **Download ZIP**. Extract the ZIP into a folder.
4. Double-click `SVG_Cevirici.pyw`.

## How to use

1. Press **Open Image** and choose your image.
2. Pick a preset, or set the sliders yourself.
3. If a part such as a face should keep its detail, press **Protect Face** and draw a box over it on the left image.
4. Press **Convert**. When you like the result, press **Save SVG**.

## Good to know

- The first conversion can take up to a minute. Converting again with new settings usually takes a few seconds.
- The window may briefly say "Not responding". Do not close it.
- It works best on comics, logos and flat-colored drawings. Results on photos can be weak.
- Transparent backgrounds become white for now.
- Images whose longer side is over 1024 pixels are scaled down to that size for processing.

## Roadmap

- A single `.exe` that runs without Python
- Drag and drop
- Transparent background support
- Converting a whole folder
- Adobe Illustrator: first a menu command, later a panel once Adobe's new plugin system (UXP) reaches Illustrator

This is a plan, not a promise. The detailed list is in [YOL_HARITASI.md](YOL_HARITASI.md) (Turkish).

## Bugs and suggestions

Use the **Issues** tab above. You can write in English or Turkish. A screenshot and the settings you used help a lot.

## License and credits

The code is open source under the [MIT license](LICENSE): you may use, change and share it.

It uses these open source tools: [VTracer](https://github.com/visioncortex/vtracer), [OpenCV](https://opencv.org), [NumPy](https://numpy.org), [Pillow](https://python-pillow.org).

The code was written with the help of AI (Claude).
