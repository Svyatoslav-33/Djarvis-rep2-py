const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const messagesElement = document.querySelector("#messages");
const sendButton = document.querySelector("#send");
const reactor = document.querySelector("#reactor");
const coreState = document.querySelector("#core-state");
const privacyLabel = document.querySelector("#privacy-label");
const suggestions = document.querySelector("#suggestions");
const clearButton = document.querySelector("#clear-chat");
const history = [];

fetch("/health")
  .then((response) => {
    if (!response.ok) throw new Error("Status unavailable");
    return response.json();
  })
  .then(({ provider }) => {
    privacyLabel.textContent =
      provider === "ollama" ? "Локальная модель · без облака" : "Подключён облачный провайдер";
  })
  .catch(() => {
    privacyLabel.textContent = "Не удалось проверить подключение";
  });

function setCoreState(state, label) {
  reactor.classList.toggle("thinking", state === "thinking");
  reactor.classList.toggle("error", state === "error");
  coreState.textContent = label;
}

function addMessage(role, content, extraClass = "") {
  document.querySelector("#welcome-card")?.remove();
  const article = document.createElement("article");
  article.className = `message ${role} ${extraClass}`.trim();
  const label = document.createElement("span");
  label.className = "message-label";
  label.textContent = role === "user" ? "You" : "Djarvis";
  const text = document.createElement("p");
  text.textContent = content;
  article.append(label, text);
  messagesElement.append(article);
  suggestions.hidden = true;
  article.scrollIntoView({ behavior: "smooth", block: "end" });
  return article;
}

suggestions.addEventListener("click", (event) => {
  const button = event.target.closest("[data-prompt]");
  if (!button) return;
  input.value = button.dataset.prompt;
  input.focus();
});

clearButton.addEventListener("click", () => {
  history.length = 0;
  messagesElement.replaceChildren();
  const welcome = document.createElement("div");
  welcome.className = "welcome-card";
  welcome.id = "welcome-card";
  const mark = document.createElement("span");
  mark.className = "welcome-mark";
  mark.setAttribute("aria-hidden", "true");
  mark.textContent = "✳";
  const greeting = document.createElement("p");
  greeting.textContent = "Привет, я Djarvis.";
  const prompt = document.createElement("span");
  prompt.textContent = "С чего начнём?";
  welcome.append(mark, greeting, prompt);
  messagesElement.append(welcome);
  suggestions.hidden = false;
  input.value = "";
  setCoreState("ready", "Готов к работе");
  input.focus();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addMessage("user", message);
  input.value = "";
  input.focus();
  sendButton.disabled = true;
  setCoreState("thinking", "Обрабатываю запрос");
  const pending = addMessage("assistant", "Думаю…", "pending");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history: history.slice(-20) }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail ?? "The request failed.");
    pending.querySelector("p").textContent = data.reply;
    setCoreState("ready", "Готов к работе");
    history.push(
      { role: "user", content: message },
      { role: "assistant", content: data.reply },
    );
    history.splice(0, Math.max(0, history.length - 20));
  } catch (error) {
    pending.querySelector("p").textContent = `Error: ${error.message}`;
    pending.classList.add("error");
    setCoreState("error", "Нужна проверка");
  } finally {
    pending.classList.remove("pending");
    sendButton.disabled = false;
  }
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});
