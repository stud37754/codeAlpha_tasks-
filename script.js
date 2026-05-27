async function translateText() {
  const inputText = document.getElementById("inputText").value;
  const sourceLang = document.getElementById("sourceLang").value;
  const targetLang = document.getElementById("targetLang").value;

  try {
    const response = await fetch("/api/translate", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        text: inputText,
        sourceLang,
        targetLang,
      }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Translation failed");
    }

    document.getElementById("outputText").value = data.translatedText;
  } catch (error) {
    alert("Translation failed!");
    console.log(error);
  }
}

function copyText() {
  const output = document.getElementById("outputText");

  output.select();
  document.execCommand("copy");

  alert("Copied!");
}

function speakText() {
  const text = document.getElementById("outputText").value;
  const speech = new SpeechSynthesisUtterance(text);

  speech.lang = document.getElementById("targetLang").value;
  window.speechSynthesis.speak(speech);
}
