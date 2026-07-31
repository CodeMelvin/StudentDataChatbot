"use strict";

(function () {
  const messagesEl = document.getElementById("messages");
  const inputEl = document.getElementById("chat-input");
  const sendBtn = document.getElementById("send-btn");
  const suggestToggle = document.getElementById("suggest-toggle");
  const suggestPanel = document.getElementById("suggest-panel");
  const suggestList = document.getElementById("suggest-list");

  let busy = false;

  function scrollToBottom() {
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function appendMessage(text, isUser) {
    const row = document.createElement("div");
    row.className = "message " + (isUser ? "user" : "bot");

    const avatar = document.createElement("img");
    avatar.className = "avatar";
    avatar.src = isUser ? "img/user.png" : "img/bot.png";
    avatar.alt = isUser ? "Anda" : "Bot";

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
    avatar.src = "img/bot.png";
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
        appendMessage(data.error || "Terjadi kesalahan. Coba lagi.", false);
      } else {
        appendMessage(data.reply || "Maaf, belum ada jawaban.", false);
      }
    } catch (err) {
      appendMessage("Koneksi ke server gagal. Coba lagi.", false);
    } finally {
      typing.remove();
      busy = false;
      sendBtn.disabled = false;
    }
  }

  function renderSuggestions(suggestions) {
    suggestList.innerHTML = "";
    suggestions.forEach(function (s) {
      const chip = document.createElement("button");
      chip.className = "suggest-chip";
      chip.type = "button";
      chip.textContent = s;
      chip.addEventListener("click", function () {
        sendMessage(s);
      });
      suggestList.appendChild(chip);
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

  suggestToggle.addEventListener("click", function () {
    const hidden = suggestPanel.classList.toggle("hidden");
    suggestToggle.setAttribute("aria-expanded", String(!hidden));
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
    "Halo! Saya chatbot analisis data mahasiswa. " +
      "Tanyakan hal-hal seperti jumlah siswa, nilai tertinggi/terendah, rata-rata nilai, kehadiran, hingga distribusi nilai.",
    false
  );
})();
