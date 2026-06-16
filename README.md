# ☁️ Word Cloud Generator

A fully offline Streamlit app that turns any text into a beautiful, customizable word cloud. No API keys, no accounts, no internet connection required.

## Features

- Three text sources: built-in sample texts, your own pasted text, or an uploaded .txt / .md / .csv file.
- Live appearance controls: color theme, background color, dimensions, max words, horizontal preference, and render scale.
- Smart stopword filtering with built-in common words plus your own custom comma-separated list.
- Frequency analysis tab with an interactive table, bar chart, and CSV export.
- One-click PNG download of the generated word cloud.

## Project structure

- app.py - the Streamlit application
- requirements.txt - Python dependencies
- README.md - this file

## Setup

1. (Optional) create and activate a virtual environment:

   python3 -m venv venv
   source venv/bin/activate

2. Install the dependencies:

   pip install -r requirements.txt

3. Run the app:

   streamlit run app.py

Then open the URL shown in your terminal (usually http://localhost:8501).

## How it works

Text is tokenized into words, lowercased, and filtered by length and stopwords. The remaining words are counted, and the wordcloud library sizes each word by its frequency. Everything runs locally on your machine.

## Tabs

1. Word Cloud - generate and download the image, with quick stats.
2. Frequency Analysis - inspect the top words, view a bar chart, and export a CSV.
3. About & Tips - guidance for getting the best results.

## License

Free to use and modify.
