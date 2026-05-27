# Language Translation Tool

A simple web-based language translator built for the CodeAlpha Task 1 requirement. Users can enter text, select source and target languages, translate the text, copy the result, and listen to the translated output using text-to-speech.

## Task Requirements

This project completes the required task:

- Create a user interface where users can enter text and select source and target languages.
- Use a translation API to process the input.
- Send the text to the API and get the translated response.
- Display the translated text clearly on the screen.
- Add optional copy and text-to-speech features.

## Features

- Text input for translation
- Source and target language selection
- Translation using the MyMemory Translation API
- Python Flask backend to call the translation API
- Clean translated output display
- Copy translated text button
- Text-to-speech support using the browser SpeechSynthesis API
- Error handling for empty input and failed API requests

## Tech Stack

- HTML
- CSS
- JavaScript
- Python
- Flask
- Requests
- MyMemory Translation API

## Project Structure

```text
t1/
├── index.html
├── script.js
├── style.css
├── image.png
├── server.py
├── .gitignore
└── README.md
```

## How It Works

1. The user enters text in the input box.
2. The user selects the source language and target language.
3. JavaScript sends the text and language choices to the Flask API endpoint.
4. Flask calls the MyMemory Translation API.
5. The translated response is sent back to the browser.
6. The translated text is displayed on the page.

## Installation

Install the required Python packages:

```bash
pip3 install flask requests
```

## Run The Project

Start the Flask server:

```bash
python3 server.py
```

Open this URL in your browser:

```text
http://localhost:5000
```

## Sample Output

Example input:

```text
hello
how are you!
```

Source language:

```text
English
```

Target language:

```text
Hindi
```

Translated output:

```text
नमस्ते आप कैसे हैं
```

## Output Screenshot

![Language Translation Tool Output](image.png)

## Supported Languages In UI

- English
- Hindi
- French
- Spanish

More languages can be added by placing extra language options in `index.html` with their ISO language codes.

## API Endpoint

The frontend calls this local Flask endpoint:

```text
POST /api/translate
```

Example request body:

```json
{
  "text": "hello",
  "sourceLang": "en",
  "targetLang": "hi"
}
```

Example response:

```json
{
  "translatedText": "नमस्ते"
}
```

## Notes

- The translation API used is MyMemory Translation API, which is free and does not require an API key for basic usage.
- The app should be opened through the Flask server, not directly as a `file://` HTML file.
- If port `5000` is already in use, change the port in `server.py`.
