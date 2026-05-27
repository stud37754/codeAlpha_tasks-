# Task 2: Chatbot for FAQs

This project is a simple FAQ chatbot built for the CodeAlpha AI internship task.

![FAQ Chatbot Preview](image.png)

## Features

- Stores collected FAQ questions and answers in `faqs.json`.
- Preprocesses text by lowercasing, tokenizing, removing stop words, cleaning punctuation, and stemming.
- Uses cosine similarity to match the user question with the closest FAQ question.
- Returns the best matching answer through a Flask API.
- Includes a simple chat UI for user interaction.

## Project Files

- `server.py`: Flask backend, NLP preprocessing, and similarity matching.
- `faqs.json`: FAQ dataset.
- `index.html`: Chat interface.
- `style.css`: UI styling.
- `script.js`: Browser chat logic.

## How to Run

From the repository root:

```bash
.venv/bin/python t2/server.py
```

Then open:

```text
http://127.0.0.1:5001
```

## Example Questions

- What is artificial intelligence?
- Explain machine learning.
- How does this chatbot find an answer?
- What is cosine similarity?
- Can I add more FAQs?

## Optional Dependencies

The app runs with the current environment. If NLTK is installed, it will use NLTK tokenization and stemming automatically. Without NLTK, it uses a small built-in fallback tokenizer and stemmer.
