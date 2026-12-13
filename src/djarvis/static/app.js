const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const messagesElement = document.querySelector("#messages");
const sendButton = document.querySelector("#send");
const history = [];

function addMessage(role, content, extraClass = "") {
  const article = document.createElement("article");
  article.className = `message ${role} ${extraClass}`.trim();
  const label = document.createElement("span");
  label.className = "message-label";
  label.textContent = role === "user" ? "You" : "Djarvis";
  const text = document.createElement("p");
  text.textContent = content;
  article.append(label, text);
  messagesElement.append(article);
  article.scrollIntoView({ behavior: "smooth", block: "end" });
  return article;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addMessage("user", message);
  input.value = "";
  input.focus();
  sendButton.disabled = true;
  const pending = addMessage("assistant", "Thinking…", "pending");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history: history.slice(-20) }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail ?? "The request failed.");
    pending.querySelector("p").textContent = data.reply;
    history.push(
      { role: "user", content: message },
      { role: "assistant", content: data.reply },
    );
    history.splice(0, Math.max(0, history.length - 20));
  } catch (error) {
    pending.querySelector("p").textContent = `Error: ${error.message}`;
    pending.classList.add("error");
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
