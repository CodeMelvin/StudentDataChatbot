"use strict";

(function () {
  const messagesEl = document.getElementById("messages");
  const inputEl = document.getElementById("chat-input");
  const sendBtn = document.getElementById("send-btn");
  const suggestStrip = document.getElementById("suggest-strip");

  const IMG_BOT = "/static/img/bot.png";
  const IMG_USER = "/static/img/user.png";

  let busy = false;

  function scrollToBottom() {
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function appendMessage(text, isUser) {
    const row = document.createElement("div");
    row.className = "message " + (isUser ? "user" : "bot");

    const avatar = document.createElement("img");
    avatar.className = "avatar";
    avatar.src = isUser ? IMG_USER : IMG_BOT;
    avatar.alt = isUser ? "You" : "Bot";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;

    row.appendChild(avatar);
    row.appendChild(bubble);
    messagesEl.appendChild(row);
    scrollToBottom();
    return row;
  }

  function showTyping() {
    const row = document.createElement("div");
    row.className = "message bot typing";

    const avatar = document.createElement("img");
    avatar.className = "avatar";
    avatar.src = IMG_BOT;
    avatar.alt = "Bot";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    for (let i = 0; i < 3; i++) {
      const dot = document.createElement("span");
      dot.className = "dot";
      bubble.appendChild(dot);
    }

    row.appendChild(avatar);
    row.appendChild(bubble);
    messagesEl.appendChild(row);
    scrollToBottom();
    return row;
  }

  async function sendMessage(text) {
    const message = (text || inputEl.value || "").trim();
    if (!message || busy) return;

    inputEl.value = "";
    inputEl.focus();

    appendMessage(message, true);
    const typing = showTyping();
    busy = true;
    sendBtn.disabled = true;

    try {
      const response = await fetch("api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: message }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        appendMessage(data.error || "Something went wrong. Please try again.", false);
      } else {
        appendMessage(data.reply || "Sorry, no answer was returned.", false);
      }
    } catch (err) {
      appendMessage("Connection to the server failed. Please try again.", false);
    } finally {
      typing.remove();
      busy = false;
      sendBtn.disabled = false;
    }
  }

  function renderSuggestions(suggestions) {
    suggestStrip.innerHTML = "";
    (suggestions || []).slice(0, 12).forEach(function (s) {
      const chip = document.createElement("button");
      chip.className = "suggest-chip";
      chip.type = "button";
      chip.textContent = s;
      chip.addEventListener("click", function () {
        sendMessage(s);
      });
      suggestStrip.appendChild(chip);
    });
  }

  sendBtn.addEventListener("click", function () {
    sendMessage(inputEl.value);
  });

  inputEl.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
      sendMessage(inputEl.value);
    }
  });

  fetch("api/suggestions")
    .then(function (response) {
      return response.json();
    })
    .then(function (data) {
      renderSuggestions(data.suggestions || []);
    })
    .catch(function () {
      /* suggestions are optional; ignore failures */
    });

  appendMessage(
    "Hello! I'm your student data assistant. Ask me about the number of students, " +
      "highest or lowest scores, averages, attendance, or grade distribution — or " +
      "tap one of the example questions above.",
    false
  );
})();
