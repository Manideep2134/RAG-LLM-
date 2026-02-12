const chat = document.getElementById("chat");
const input = document.getElementById("question");
const typeSound = document.getElementById("typeSound");
const sendSound = document.getElementById("sendSound");

// Auto-resize chat on load
window.onload = () => {
    chat.scrollTop = chat.scrollHeight;
};

// Play sound on typing (throttled)
let lastSoundTime = 0;
input.addEventListener("input", () => {
  const now = Date.now();
  if (now - lastSoundTime > 100) {
    typeSound.currentTime = 0;
    typeSound.play().catch(e => console.log("Audio play failed", e));
    lastSoundTime = now;
  }
});

// Handle Enter key
input.addEventListener("keypress", (e) => {
    if (e.key === "Enter") send();
});

async function send() {
  const q = input.value.trim();
  if (!q) return;

  sendSound.play().catch(e => console.log("Audio play failed", e));
  
  // Add User Message
  addMsg(q, "user");
  input.value = "";

  // Show loading indicator or placeholder if needed
  // For now, we wait for the response to type it out

  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question: q})
    });

    const data = await res.json();
    typeAI(data.answer);
  } catch (err) {
    typeAI("⚠️ **System Error**: `Connection to RAG Core failed.`");
    console.error(err);
  }
}

function addMsg(text, type) {
  const div = document.createElement("div");
  div.className = `message ${type}`;
  
  if (type === "user") {
    div.innerText = text;
  } else {
    // For AI (or initial rendering), parse markdown
    // We'll trust the marked library which is loaded in index.html
    div.innerHTML = marked.parse(text);
  }
  
  chat.appendChild(div);
  scrollToBottom();
}

function formatResponse(text) {
    // Pre-process text if needed before markdown parsing
    return text;
}

function typeAI(text) {
  const div = document.createElement("div");
  div.className = "message ai";
  chat.appendChild(div);

  // If text is short, just show it. If it's code, we want to render it fully.
  // The character-by-character typing impact with Markdown is tricky because
  // it breaks HTML tags during typing.
  // STRATEGY: Render full markdown hidden, or just fade it in. 
  // Given the "Hologram" vibe, a "decoding" effect or just simple appear is best.
  
  // Option 1: Instant render with fade-in (Cleanest for code)
  div.innerHTML = marked.parse(text);
  scrollToBottom();
  
  // Play a short sound effect for receipt
  typeSound.play().catch(e=>{});
}

function scrollToBottom() {
    chat.scrollTop = chat.scrollHeight;
}

// PDF Upload
document.getElementById("pdfUpload").addEventListener("change", async e => {
  const file = e.target.files[0];
  if(!file) return;
  
  const form = new FormData();
  form.append("file", file);
  
  addMsg(`Uploading PDF: **${file.name}**...`, "ai");

  try {
      await fetch("/add_pdf", {method: "POST", body: form});
      addMsg(`✅ PDF **${file.name}** processed successfully.`, "ai");
  } catch (e) {
      addMsg(`❌ Error uploading PDF.`, "ai");
  }
});

// GitHub Upload
async function addGitHub() {
  const url = prompt("Enter GitHub Repo URL:");
  if (!url) return;

  addMsg(`Indexing GitHub Repo: ${url}...`, "ai");
  
  try {
      await fetch("/add_github", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({url})
      });
      addMsg(`✅ GitHub Repo indexed.`, "ai");
  } catch (e) {
      addMsg(`❌ Error indexing GitHub.`, "ai");
  }
}

function toggleTheme() {
    document.body.classList.toggle("light-mode"); // If you want to implement light mode later
}
