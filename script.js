const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("questionInput");
const chatMessages = document.getElementById("chatMessages");
const faqList = document.getElementById("faqList");

function addMessage(text, sender, meta = "") {
  const message = document.createElement("div");
  message.className = `message ${sender}`;

  const paragraph = document.createElement("p");
  paragraph.textContent = text;
  message.appendChild(paragraph);

  if (meta) {
    const detail = document.createElement("small");
    detail.textContent = meta;
    message.appendChild(detail);
  }

  chatMessages.appendChild(message);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function sendQuestion(question) {
  addMessage(question, "user");
  questionInput.value = "";
  questionInput.disabled = true;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Chat request failed");
    }

    const meta = data.matchedQuestion
      ? `Matched: ${data.matchedQuestion} | Confidence: ${data.confidence}`
      : `Confidence: ${data.confidence}`;
    addMessage(data.answer, "bot", meta);
  } catch (error) {
    addMessage("Something went wrong while finding an answer. Please try again.", "bot");
    console.error(error);
  } finally {
    questionInput.disabled = false;
    questionInput.focus();
  }
}

async function loadFaqSuggestions() {
  const response = await fetch("/api/faqs");
  const data = await response.json();

  faqList.innerHTML = "";
  data.faqs.slice(0, 8).forEach((faq) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = faq.question;
    button.addEventListener("click", () => sendQuestion(faq.question));
    faqList.appendChild(button);
  });
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();

  if (question) {
    sendQuestion(question);
  }
});

loadFaqSuggestions().catch((error) => {
  faqList.textContent = "FAQ suggestions could not be loaded.";
  console.error(error);
});
