# Vietnamese Audiobook TTS Dataset Preparation

This repository contains a collection of Python scripts designed to process raw Vietnamese audiobooks (MP3) and text (PDF) into a structured dataset suitable for training Text-to-Speech (TTS) models (e.g., XTTSv2, VITS).

## Features

- **End-to-End Pipeline:** Automates everything from raw PDF and MP3 to a complete TTS dataset with aligned audio-text pairs.
- **Text Processing & Normalization:** Extracts text from PDFs, cleans out non-story elements, and normalizes Vietnamese text (e.g., "tp." -> "thành phố").
- **Audio Alignment & Slicing:** Uses **Aeneas** to force-align long audio files (up to 10+ hours) with text, and automatically slices them into short chunks (2-12 seconds).
- **Transcription Alignment Backup:** Uses Whisper to transcribe audio segments if an exact text alignment isn't available.
- **Metadata Generation:** Formats and splits the final metadata into `train.csv` and `eval.csv`, shuffling and formatting them perfectly for TTS training.

## File Structure

- `prepare.py`: **Main Orchestration Script.** An end-to-end pipeline that auto-detects a `.pdf` and `.mp3` file, extracts text, cleans it, converts MP3 to WAV using `ffmpeg`, trims silence, aligns text and audio using Aeneas, cuts audio into chunks, and saves the `metadata.csv`.
- `split_train_eval.py`: The final stage pipeline script. Reads the processed dataset (`metadata.csv`), standardizes the format (`wav_path|text|speaker`), splits it into `train.csv` and `eval.csv`, and randomizes the order.
- `extract_pdf.py`: Standalone script to extract and parse raw text from PDF files.
- `num_to_text.py`: Standalone script to convert numeric values into their Vietnamese textual representations.
- `audio_whisper.py` / `whisper_to_lab.py`: Utilizes the Whisper model to generate text transcriptions from audio chunks and saves them in `.lab` format.
- `split_audio.py`: Standalone script to split full audiobook chapters into smaller chunks based on desired durations.
- `generate_smil.py`: Utility to generate SMIL files for multimedia synchronization.

## Requirements

Ensure you have the following dependencies installed:
- Python 3.8+
- `ffmpeg` (must be installed and added to PATH)
- `aeneas` (for forced text-audio alignment)
- PyTorch & Whisper (`openai-whisper`)
- Other Python libraries: `fitz` (PyMuPDF), `pydub`, `underthesea`, `tqdm`.

## Recommended Workflow

1. **Auto Pipeline:** 
   Place your audiobook `.mp3` and corresponding `.pdf` in the root folder, then run:
   ```bash
   python prepare.py
   ```
   This will create a `dataset/` folder containing the sliced `wavs/` and a `metadata.csv`. *(Note: Aeneas alignment on long audio may take a significant amount of RAM and time).*

2. **Final Dataset Generation:** 
   Run `split_train_eval.py` to finalize your metadata:
   ```bash
   python split_train_eval.py
   ```
   This will output `dataset_final/train.csv` and `dataset_final/eval.csv`.

## Output Format

The final metadata files (`train.csv` and `eval.csv`) are formatted as follows:
```
[wav_path]|[transcript]|[speaker_name]
```
Example:
```
wavs/Chuong08_050.wav|Quan đi rồi, Lan Phi trở vào nhà.|Speaker_01
```
