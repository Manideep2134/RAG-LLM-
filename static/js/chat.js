const chat = document.getElementById("chat");
const history = document.getElementById("history");
const sound = new Audio("/static/sounds/type.mp3");

function send() {
  const input = document.getElementById("question");
  const text = input.value.trim();
  if (!text) return;
  input.value = "";

  addBubble("user", text);
  saveHistory(text);

  fetch("/ask", {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({question:text})
  })
  .then(r=>r.json())
  .then(d=>typeAI(d.answer));
}

function addBubble(role, text) {
  const div = document.createElement("div");
  div.className = role;
  div.innerHTML = `<span>${text}</span>`;
  chat.appendChild(div);
}

function typeAI(text) {
  const div = document.createElement("div");
  div.className = "ai hologram";
  const span = document.createElement("span");
  div.appendChild(span);
  chat.appendChild(div);

  let i = 0;
  const t = setInterval(()=>{
    span.innerHTML += text[i++];
    sound.play();
    if (i >= text.length) clearInterval(t);
  }, 15);
}

function saveHistory(q) {
  const li = document.createElement("li");
  li.innerText = q;
  history.appendChild(li);
}

function uploadPDF() {
  const file = document.getElementById("pdf").files[0];
  const fd = new FormData();
  fd.append("file", file);
  fetch("/upload/pdf",{method:"POST",body:fd});
}

function addRepo() {
  const repo = prompt("GitHub Repo URL:");
  fetch("/upload/github",{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({repo})
  });
}

function toggleTheme() {
  document.body.classList.toggle("neon");
}
