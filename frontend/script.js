
const chatArea = document.getElementById("chatArea");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const micBtn = document.getElementById("micBtn");
const newChatBtn = document.getElementById("newChatBtn");
const sidebarToggle = document.getElementById("sidebarToggle");
const sidebarRestore = document.getElementById("sidebarRestore");
let isWaiting = false;

// Voice recognition setup
const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

let recognition = null;
let isListening = false;
let voiceReplyEnabled = false;

// Control sidebar visibility

const appContainer = document.querySelector(".app-container");
sidebarToggle.addEventListener("click", () => {
    appContainer.classList.add("sidebar-collapsed");
});

sidebarRestore.addEventListener("click", () => {
    appContainer.classList.remove("sidebar-collapsed");
});
/*
function toggleSidebar() {
    const isCollapsed =
        appContainer.classList.toggle("sidebar-collapsed");

    sidebarToggle.setAttribute(
        "aria-label",
        isCollapsed ? "Show sidebar" : "Hide sidebar"
    );

    sidebarRestore.setAttribute(
        "aria-expanded",
        String(!isCollapsed)
    );
}

sidebarToggle.addEventListener("click", toggleSidebar);
sidebarRestore.addEventListener("click", toggleSidebar);
*/
// Create and display a chat message
function addMessage(text, sender, sources = []) {
    const message = document.createElement("div");

    message.classList.add(
        "message",
        sender === "user" ? "user-message" : "bot-message"
    );

    // textContent prevents HTML/script injection through messages.
    message.textContent = text;

    chatArea.appendChild(message);

    // Display source documents separately.
    if (sender === "bot" && sources.length > 0) {
        const sourceLabel = document.createElement("div");
        sourceLabel.classList.add("source-label");
        sourceLabel.textContent = "Sources: " + sources.join(", ");
        chatArea.appendChild(sourceLabel);
    }

    chatArea.scrollTop = chatArea.scrollHeight;
}
// Make the assistant speak its response
function speakResponse(text) {

    if (!("speechSynthesis" in window)) {
        console.warn("Speech synthesis is not supported.");
        return;
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);

    speech.lang = "en-IN";
    speech.rate = 1;
    speech.pitch = 1;

    const voices = window.speechSynthesis.getVoices();

    const preferredVoice =
        voices.find(voice => voice.lang === "en-IN") ||
        voices.find(voice => voice.lang.startsWith("en"));

    if (preferredVoice) {
        speech.voice = preferredVoice;
    }

    speech.onend = () => {
        voiceReplyEnabled = false;
    };

    speech.onerror = (event) => {
        console.error("Speech synthesis error:", event.error);
        voiceReplyEnabled = false;
    };

    window.speechSynthesis.speak(speech);
}

// Show typing indicator
function showTyping() {
    const typing = document.createElement("div");
    typing.classList.add("typing");
    typing.id = "typingIndicator";
    typing.textContent = "WorkMate AI is thinking...";
    chatArea.appendChild(typing);

    chatArea.scrollTop = chatArea.scrollHeight;
}


// Remove typing indicator
function removeTyping() {
    const typing = document.getElementById("typingIndicator");

    if (typing) {
        typing.remove();
    }
}


// Send a question to the backend
async function sendMessage(question) {
    question = question.trim();

    if (!question || isWaiting) {
        return;
    }

    // Hide the welcome screen after the first question.
    const welcomeMessage = document.getElementById("welcomeMessage");

    if (welcomeMessage) {
        welcomeMessage.remove();
    }

    addMessage(question, "user");

    userInput.value = "";
    userInput.style.height = "auto";

    isWaiting = true;
    sendBtn.disabled = true;

    showTyping();

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        const data = await response.json();

        removeTyping();

        if (!response.ok) {
            throw new Error(
                data.detail || "Something went wrong."
            );
        }

        // Avoid displaying the source line twice.
        const answer = (data.answer || "I couldn't generate a response.")
            .replace(/\n*\s*Sources:\s*[^\n]*$/i, "")
            .trim();

        addMessage(answer, "bot", data.sources || []);
        // Speak the answer only when the question came through voice.
if (voiceReplyEnabled) {
    speakResponse(answer);
}

    } catch (error) {
        removeTyping();

        addMessage(
            "Sorry, I couldn't connect to WorkMate AI. Please try again.\n\nError: " +
            error.message,
            "bot"
        );

        console.error("Chat error:", error);

    } finally {
        isWaiting = false;
        sendBtn.disabled = false;
        userInput.focus();
    }
}


// Send button
sendBtn.addEventListener("click", () => {
    sendMessage(userInput.value);
});


// Enter sends; Shift + Enter creates a new line.
userInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage(userInput.value);
    }
});


// Automatically adjust textarea height.
userInput.addEventListener("input", () => {
    userInput.style.height = "auto";
    userInput.style.height =
        Math.min(userInput.scrollHeight, 120) + "px";
});


// Suggested question buttons
document.querySelectorAll(".suggestion").forEach((button) => {
    button.addEventListener("click", () => {
        sendMessage(button.textContent);
    });
});


// Start a fresh conversation.
newChatBtn.addEventListener("click", () => {
    window.location.reload();
});

// Voice recognition functionality

if (SpeechRecognition) {

    recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;

    let finalTranscript = "";

    micBtn.addEventListener("click", () => {

        if (isListening) {
            recognition.stop();
            return;
        }

        if (isWaiting) {
            return;
        }

        finalTranscript = "";
        voiceReplyEnabled = true;

        try {
            recognition.start();
        } catch (error) {
            console.error("Voice recognition error:", error);
        }
    });

    recognition.onstart = () => {
        isListening = true;

        micBtn.textContent = "⏹";
        micBtn.title = "Stop listening";
    };

    recognition.onresult = (event) => {

        let interimTranscript = "";

        for (let i = event.resultIndex;
             i < event.results.length;
             i++) {

            const transcript = event.results[i][0].transcript;

            if (event.results[i].isFinal) {
                finalTranscript += transcript;
            } else {
                interimTranscript += transcript;
            }
        }

        userInput.value =
            finalTranscript + interimTranscript;
    };

    recognition.onerror = (event) => {

        console.error("Speech recognition error:", event.error);

        voiceReplyEnabled = false;

        if (event.error === "not-allowed") {
            addMessage(
                "Microphone permission denied. Please allow microphone access in your browser.",
                "bot"
            );
        } else if (event.error !== "no-speech") {
            addMessage(
                "Sorry, I couldn't recognize your voice. Please try again.",
                "bot"
            );
        }
    };

    recognition.onend = () => {

        isListening = false;

        micBtn.textContent = "🎙";
        micBtn.title = "Speak your question";

        const question = finalTranscript.trim();

        if (question) {
            sendMessage(question);
        } else {
            voiceReplyEnabled = false;
            userInput.value = "";
        }
    };

} else {

    micBtn.addEventListener("click", () => {
        addMessage(
            "Speech recognition is not supported in this browser. Please try Google Chrome.",
            "bot"
        );
    });

}
