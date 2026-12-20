# 🍽️ Zomato / Swiggy Review Analyser

An AI-powered restaurant review analyser built using Python, Streamlit and Ollama.

## Project Overview

This application analyses restaurant customer reviews and classifies them into Positive, Negative and Mixed sentiments using a locally running AI model through Ollama.

## Features

- Manual review entry
- Upload restaurant reviews through CSV
- AI-powered sentiment analysis
- Positive, Negative and Mixed classification
- Interactive sentiment dashboard
- Sentiment distribution and comparison charts
- Search reviews using keywords
- Filter reviews by sentiment
- AI-generated review explanations
- Download PDF analysis reports


## Technologies Used

- Python
- Streamlit
- Ollama
- Ollama local LLM model (Qwen or another supported model)
- Large Language Models (LLMs)
- Pandas
- Matplotlib
- ReportLab


## Installation

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Install Ollama and download a supported model.
5. Start Ollama.
6. Run the application:

```bash
streamlit run app.py
```


## Project Structure

my_zomato_project/
│
├── screenshots/
│   ├── sentiment_dashboard.png
│   ├── search_filter.png
│   ├── pdf_report.png
│   ├── Dashboard.png
│   └── csv_upload.png
│
├── .gitignore
├── analyser.py
├── app.py
├── README.md
├── requirements.txt
├── rest_reviews.csv
└── restaurant_reviews.csv


## How It Works

1. Enter reviews manually or upload a CSV file.
2. Select the review column if using CSV.
3. Click Analyse Reviews.
4. The Ollama AI model analyses each review.
5. View sentiment results and charts.
6. Search and filter customer reviews.
7. Download the PDF report.

## Future Improvements

- More advanced sentiment classification
- Customer satisfaction insights
- Restaurant performance analysis
- Additional visualisations

## Author

Developed by [BhavanaKnatreedi]

This project demonstrates practical implementation
of Python, Generative AI, Ollama and Streamlit.

## Application Screenshots

### Sentiment Dashboard
![sentiment_dashboard](screenshots/sentiment_dashboard.png)

### Search and Filter
![search_filter](screenshots/search_filter.png)

### PDF Report
![pdf_report](screenshots/pdf_report.png)

### Main Dashboard
![Dashboard](screenshots/Dashboard.png)

### CSV Upload
![csv_upload](screenshots/csv_upload.png)