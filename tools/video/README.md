# Lab video pipeline

Code used to make the ProdBreak lab walkthrough videos (caption-free picture, English + Egyptian Arabic audio).
Working directory convention: copy this folder to `/home/claude/video/` and a lab's folder (e.g. `lab03/`) files next to the scripts.

- `render.py` / `assemble_nc.py`: render the picture once (`NOCAP=1`), timeline = longer of EN/AR per beat, mux EN-first + AR audio.
- `tts.py`: English narration (Kokoro). `prep_ar.py`: build Arabic beats from Colab output.
- `thumb.py`: 1280x720 thumbnails.
- `lab03/`: that lab's beats (`script.py`), Arabic lines (`ar_script.py`), real command captures (`captures.json`, `capture.py`), Colab notebook.
