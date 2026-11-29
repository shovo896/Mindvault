const apiBase =
  location.port === "5500" && ["127.0.0.1", "localhost"].includes(location.hostname)
    ? `http://${location.hostname}:5050`
    : "";

const uploadInput = document.querySelector("#document-upload");
const uploadStatus = document.querySelector("#upload-status");
const askForm = document.querySelector("#ask-form");
const questionInput = document.querySelector("#question");
const answerStatus = document.querySelector("#answer-status");
const sourceCount = document.querySelector("#source-count");

function showStatus(element, message, isError = false) {
  element.textContent = message;
  element.classList.toggle("is-error", isError);
}

async function loadStatus() {
  try {
    const response = await fetch(`${apiBase}/status`);
    const data = await response.json();
    sourceCount.textContent = `${data.sources} ${data.sources === 1 ? "source" : "sources"}`;
  } catch {
    // The visual preview remains usable until the Flask backend starts.
  }
}

uploadInput.addEventListener("change", async () => {
  const [file] = uploadInput.files;
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);
  uploadInput.disabled = true;
  showStatus(uploadStatus, `Uploading ${file.name}…`);

  try {
    const response = await fetch(`${apiBase}/upload`, { method: "POST", body: formData });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Upload failed.");
    showStatus(uploadStatus, `${data.message} ${data.chunks} chunks are ready to search.`);
    await loadStatus();
  } catch (error) {
    showStatus(uploadStatus, error.message || "Upload failed. Start the Flask server and try again.", true);
  } finally {
    uploadInput.disabled = false;
    uploadInput.value = "";
  }
});

askForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (!question) return showStatus(answerStatus, "Type a question first.", true);

  showStatus(answerStatus, "Searching your vault…");
  try {
    const response = await fetch(`${apiBase}/ask`, {
      method: "POST",
      body: new URLSearchParams({ question }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Could not get an answer.");
    showStatus(answerStatus, data.answer);
  } catch (error) {
    showStatus(answerStatus, error.message || "Could not reach the backend.", true);
  }
});

document.querySelectorAll(".prompt-row button").forEach((button) => {
  button.addEventListener("click", () => {
    questionInput.value = button.textContent;
    questionInput.focus();
  });
});

loadStatus();
