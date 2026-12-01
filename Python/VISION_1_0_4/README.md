# VISION 1.0.4 — Python version

This package contains version 1.0.4 of the original VISION application for
microscopy image analysis. It includes the Python scripts, helper modules and
GUI resources needed to start the application.

## Download

Download **[VISION_1_0_4_Python.zip](https://github.com/biosciflo/VISION/releases/download/V1.0.4/VISION_1_0_4_Python.zip)**
from the [1.0.4 release](https://github.com/biosciflo/VISION/releases/tag/V1.0.4)
and extract the entire ZIP. Keep the `ui` folder beside the Python files.
You can also clone this repository and use the `Python/VISION_1_0_4` folder.

## Install

The legacy application uses **Python 3.8.20**. Use a separate environment so its
older library versions do not change another project's installation.
Python and third-party packages are installed separately; they are not bundled
in the source ZIP. Installation requires an internet connection.

Open an Anaconda or Miniforge prompt in the extracted package directory:

```console
conda env create -f environment.yml
conda activate vision-legacy-104
python VISION_V1.0.4.py
```

If Python 3.8.20 is already installed, you can instead create a virtual environment:

```console
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python VISION_V1.0.4.py
```

The activation command above is for Windows Command Prompt. On macOS/Linux,
activate with `source .venv/bin/activate`; those platforms have not been tested
for this publication. Always run VISION from the package directory because the
original application uses relative resource paths. After activating the
environment on Windows, you can also use `Start_VISION.cmd`.

## Using VISION

Start the application and load your own microscopy images. The
[original user guide](https://github.com/biosciflo/VISION/blob/V1.0.4/README.md#user-guide-for-vision) and
[tutorials](https://github.com/biosciflo/VISION#youtube-tutorials) describe the
analysis workflow. The longer guide documents an earlier version, so some
screens and controls may differ. No research images or analysis results are
included in this package.

## Files

- `VISION_V1.0.4.py`: GUI entry point.
- `Analyzer_V1_0_4.py`, `AllFunctions.py`, `Packages.py`: analysis and imports.
- `custom_combobox.py`, `obf_support.py`: required local helper modules.
- `ui/`: Qt interface, icon and splash image.
- `requirements.txt`: direct dependencies; `constraints.txt` records the tested installation.
- `environment.yml`: creates the Python environment and installs the requirements.
- `SHA256SUMS.txt`: checksums of the package files.
- `LICENSE.txt`, `THIRD_PARTY_NOTICES.md`: VISION and third-party license terms.

## Source history and verification

This release publishes the existing local 1.0.4 source. The six Python modules
and three GUI assets are unchanged from that source archive. Compared with
the archived Windows 1.0.4 build's companion source, the Python entry point
disables the PyInstaller-only splash import and its first close call; the UI
also selects a different initial tab. Existing 1.0.3 files and earlier releases
remain available in this repository.

Installation instructions and packaging files were added for this publication.
The installation check uses Windows x64 and a fresh Python 3.8.20 virtual
environment. It covers dependency installation, imports, loading the GUI and
starting its event loop with Qt's offscreen platform. It does not establish
microscopy reader coverage, scientific validation, visual layout or operation
on another computer.

## License

VISION is distributed under [GPL-3.0](LICENSE.txt). The included OBF helper has
its own MIT notice; see [third-party notices](THIRD_PARTY_NOTICES.md).
Third-party packages installed by pip retain their respective licenses.
