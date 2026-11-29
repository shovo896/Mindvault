const apiBase =
  location.port === "5500" && ["127.0.0.1", "localhost"].includes(location.hostname)
    ? `http://${location.hostname}:5050`
    : "";

const conversation = document.querySelector("#conversation");
const uploadInput = document.querySelector("#document-upload");
const uploadStatus = document.querySelector("#upload-status");
const askForm = document.querySelector("#ask-form");
const questionInput = document.querySelector("#question");
const sendButton = document.querySelector(".send-button");
const sourceCount = document.querySelector("#source-count");
const newChatButton = document.querySelector("#new-chat");

function showStatus(message, isError = false) {
  uploadStatus.textContent = message;
  uploadStatus.classList.toggle("is-error", isError);
}

function addMessage(text, role = "assistant", state = "") {
  const message = document.createElement("article");
  message.className = `message ${role} ${state}`;

  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.textContent = role === "user" ? "AM" : "✦";

  const content = document.createElement("div");
  content.className = "message-content";
  content.textContent = text;

  message.append(avatar, content);
  conversation.append(message);
  message.scrollIntoView({ behavior: "smooth", block: "end" });
  return message;
}

function resizeComposer() {
  questionInput.style.height = "auto";
  questionInput.style.height = `${Math.min(questionInput.scrollHeight, 180)}px`;
}

async function loadStatus() {
  try {
    const response = await fetch(`${apiBase}/status`);
    if (!response.ok) return;
    const data = await response.json();
    sourceCount.textContent = `${data.sources} ${data.sources === 1 ? "source" : "sources"}`;
  } catch {
    sourceCount.textContent = "Backend offline";
  }
}

uploadInput.addEventListener("change", async () => {
  const [file] = uploadInput.files;
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);
  uploadInput.disabled = true;
  showStatus(`Uploading ${file.name}…`);

  try {
    const response = await fetch(`${apiBase}/upload`, { method: "POST", body: formData });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Upload failed.");
    showStatus(`${file.name} is ready. ${data.chunks} chunks indexed.`);
    addMessage(`I added ${file.name} to your knowledge library. You can ask me about it now.`);
    await loadStatus();
  } catch (error) {
    showStatus(error.message || "Upload failed. Start the Flask server and try again.", true);
  } finally {
    uploadInput.disabled = false;
    uploadInput.value = "";
  }
});

askForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (!question) return;

  addMessage(question, "user");
  questionInput.value = "";
  resizeComposer();
  sendButton.disabled = true;
  const pending = addMessage("Thinking…", "assistant", "thinking");

  try {
    const response = await fetch(`${apiBase}/ask`, {
      method: "POST",
      body: new URLSearchParams({ question }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Could not get an answer.");
    pending.querySelector(".message-content").textContent = data.answer;
    pending.classList.remove("thinking");
  } catch (error) {
    pending.querySelector(".message-content").textContent = error.message || "Could not reach the backend.";
    pending.classList.remove("thinking");
    pending.classList.add("error");
  } finally {
    sendButton.disabled = false;
    questionInput.focus();
  }
});

document.querySelectorAll(".suggestion").forEach((button) => {
  button.addEventListener("click", () => {
    questionInput.value = button.dataset.question;
    resizeComposer();
    questionInput.focus();
  });
});

newChatButton.addEventListener("click", () => {
  conversation.querySelectorAll(".message").forEach((message) => message.remove());
  questionInput.value = "";
  resizeComposer();
  questionInput.focus();
});

questionInput.addEventListener("input", resizeComposer);
questionInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    askForm.requestSubmit();
  }
});

resizeComposer();
loadStatus();
