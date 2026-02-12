// ===============================
// FILE NAME DISPLAY
// ===============================
document.getElementById("pdfInput").addEventListener("change", function () {
    document.getElementById("fileName").textContent =
        this.files[0]?.name || "No file selected";
});


// ===============================
// SMOOTH SCROLL
// ===============================
function smoothScroll() {
    const chatBox = document.getElementById("chat-box");
    chatBox.scrollTo({
        top: chatBox.scrollHeight,
        behavior: "smooth"
    });
}


// ===============================
// ADD MESSAGE
// ===============================
function addMessage(type, text) {
    const chatBox = document.getElementById("chat-box");
    const div = document.createElement("div");
    div.className = `message ${type}`;

    // Preserve backend formatting exactly
    div.innerHTML = text.replace(/\n/g, "<br>");

    chatBox.appendChild(div);
    smoothScroll();
    return div;
}


// ===============================
// PDF UPLOAD
// ===============================
async function uploadPDF() {
    const fileInput = document.getElementById("pdfInput");

    if (!fileInput.files.length) {
        alert("Select a PDF first.");
        return;
    }

    addMessage("ai", "Uploading PDF...");
    
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    try {
        const response = await fetch("/add_pdf", {
            method: "POST",
            body: formData
        });

        const result = await response.json();
        addMessage("success", result.status || "PDF indexed successfully");

    } catch (error) {
        addMessage("ai", "Error uploading PDF.");
    }
}


// ===============================
// GITHUB UPLOAD
// ===============================
async function uploadGitHub() {
    const url = document.getElementById("githubUrl").value.trim();

    if (!url) {
        alert("Enter GitHub URL.");
        return;
    }

    addMessage("ai", "Indexing GitHub repository...");

    try {
        const response = await fetch("/add_github", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url: url })
        });

        const result = await response.json();
        
        if (response.ok) {
            addMessage("success", result.status || "Repository indexed successfully");
        } else {
            addMessage("ai", "❌ " + (result.status || "Error indexing repository."));
        }

    } catch (error) {
        addMessage("ai", "⚠️ Connection error or server timeout.");
        console.error("GitHub Upload Error:", error);
    }
}


// ===============================
// ASK QUESTION
// ===============================
async function askQuestion() {
    const questionInput = document.getElementById("question");
    const question = questionInput.value.trim();

    if (!question) return;

    // Show user question
    addMessage("user", question);
    questionInput.value = "";

    // Thinking bubble
    const thinking = addMessage("ai", "Thinking...");

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question: question })
        });

        const data = await response.json();

        // Remove thinking
        thinking.remove();

        // Show structured backend answer EXACTLY
        addMessage("ai", data.answer);

    } catch (error) {
        thinking.remove();
        addMessage("ai", "⚠️ Error retrieving response.");
    }
}


// ===============================
// ENTER KEY SUPPORT
// ===============================
document.getElementById("question").addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
        askQuestion();
    }
});