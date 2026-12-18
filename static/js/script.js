
const STORAGE_KEY = "scamshield_history_v1";

let scanHistory = loadHistory();

function loadHistory() {
    try {
        return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
    } catch {
        return [];
    }
}

function saveHistory() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(scanHistory));
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    }[char]));
}

function updateCounters() {
    document.getElementById("totalScans").textContent = scanHistory.length;

    document.getElementById("safeScans").textContent =
        scanHistory.filter(item => item.score < 40).length;

    document.getElementById("warningScans").textContent =
        scanHistory.filter(item => item.score >= 40 && item.score < 70).length;

    document.getElementById("dangerScans").textContent =
        scanHistory.filter(item => item.score >= 70).length;
}

function renderHistory() {
    const table = document.getElementById("historyTable");

    if (scanHistory.length === 0) {
        table.innerHTML = `
            <tr>
                <td colspan="5" class="empty-row">
                    No scans yet. Analyze an offer to begin.
                </td>
            </tr>`;
        updateCounters();
        return;
    }

    table.innerHTML = scanHistory.map((item, index) => {
        let verdictClass = "verdict-safe";

        if (item.score >= 70) verdictClass = "verdict-danger";
        else if (item.score >= 40) verdictClass = "verdict-warning";

        return `
            <tr>
                <td>${escapeHTML(item.timestamp)}</td>
                <td>${escapeHTML(item.company)}<br>${escapeHTML(item.job_title)}</td>
                <td>${item.score}/100</td>
                <td class="${verdictClass}">${escapeHTML(item.level)}</td>
                <td>
                    <button class="mini-btn" onclick="viewHistory(${index})">
                        View
                    </button>
                </td>
            </tr>`;
    }).join("");

    updateCounters();
}

function storeResult(result) {
    scanHistory.unshift(result);
    scanHistory = scanHistory.slice(0, 100);
    saveHistory();
    renderHistory();
}

function viewHistory(index) {
    const item = scanHistory[index];
    if (!item) return;

    displayResult(item, false);
    document.getElementById("resultSection").scrollIntoView({
        behavior: "smooth"
    });
}

function clearHistory() {
    if (!confirm("Clear all locally saved scan history?")) return;

    scanHistory = [];
    saveHistory();
    renderHistory();
}

function playDangerSound() {
    try {
        const AudioContextClass =
            window.AudioContext || window.webkitAudioContext;

        if (!AudioContextClass) return;

        const context = new AudioContextClass();
        const oscillator = context.createOscillator();
        const gain = context.createGain();

        oscillator.type = "sine";
        oscillator.frequency.setValueAtTime(880, context.currentTime);
        oscillator.frequency.setValueAtTime(660, context.currentTime + 0.18);

        gain.gain.setValueAtTime(0.15, context.currentTime);
        gain.gain.exponentialRampToValueAtTime(
            0.001,
            context.currentTime + 0.4
        );

        oscillator.connect(gain);
        gain.connect(context.destination);

        oscillator.start();
        oscillator.stop(context.currentTime + 0.4);

        oscillator.onended = () => context.close();
    } catch (error) {
        console.warn("Alert sound unavailable:", error);
    }
}

function speakResult(result) {
    if (!("speechSynthesis" in window)) {
        console.warn("Speech synthesis is unavailable in this browser.");
        return;
    }

    window.speechSynthesis.cancel();

    const message = result.score >= 70
        ? `Warning. Danger. High risk indicators detected. Risk score ${result.score} out of 100. Please verify this offer and do not pay money before verification.`
        : result.score >= 40
        ? `Caution. Suspicious indicators detected. Risk score ${result.score} out of 100. Please verify this offer independently.`
        : `Lower risk screening result. Risk score ${result.score} out of 100. No major configured warning indicators detected. Please still verify the employer.`;

    const speech = new SpeechSynthesisUtterance(message);
    speech.lang = "en-IN";
    speech.rate = 0.92;
    speech.pitch = 1;

    const voices = window.speechSynthesis.getVoices();
    const preferredVoice = voices.find(voice =>
        voice.lang.toLowerCase() === "en-in"
    );

    if (preferredVoice) {
        speech.voice = preferredVoice;
    }

    window.speechSynthesis.speak(speech);
}

function displayResult(result, shouldSpeak = true) {
    document.getElementById("resultSection").classList.remove("hidden");

    const verdict = document.getElementById("resultVerdict");
    const scoreCircle = document.getElementById("scoreCircle");
    const scoreBar = document.getElementById("scoreBar");
    const dangerBanner = document.getElementById("dangerBanner");

    verdict.textContent = result.verdict;
    document.getElementById("resultScore").textContent = result.score;
    document.getElementById("resultLevel").textContent = result.level;
    document.getElementById("resultMessage").textContent = result.message;

    scoreBar.style.width = `${result.score}%`;

    let color = "var(--green)";

    if (result.score >= 70) {
        color = "var(--red)";
    } else if (result.score >= 40) {
        color = "var(--yellow)";
    }

    verdict.style.color = color;
    scoreCircle.style.borderColor = color;
    scoreBar.style.background = color;

    dangerBanner.classList.toggle("hidden", result.score < 70);

    document.getElementById("reasonsList").innerHTML =
        (result.reasons || []).map(reason =>
            `<li>${escapeHTML(reason)}</li>`
        ).join("");

    if (shouldSpeak) {
        if (result.score >= 70) {
            playDangerSound();
        }
        speakResult(result);
    }
}

async function runDemo(demoId) {
    try {
        const response = await fetch(`/api/demo/${demoId}`);
        const result = await response.json();

        if (!response.ok) {
            alert(result.error || "Demo failed.");
            return;
        }

        const form = document.getElementById("analyzeForm");

        if (result.sample_data) {
            Object.entries(result.sample_data).forEach(([key, value]) => {
                const field = form.elements.namedItem(key);
                if (field) field.value = value;
            });
        }

        storeResult(result);
        displayResult(result);

        document.getElementById("resultSection").scrollIntoView({
            behavior: "smooth"
        });
    } catch (error) {
        alert("Could not connect to the local Flask server. Please check if app.py is running.");
    }
}

document.getElementById("analyzeForm").addEventListener("submit", async event => {
    event.preventDefault();

    const form = event.target;
    const button = document.getElementById("analyzeBtn");

    const data = Object.fromEntries(new FormData(form).entries());

    if (!data.description.trim()) {
        alert("Please enter a job or internship description.");
        return;
    }

    button.disabled = true;
    button.textContent = "Analyzing...";

    try {
        const response = await fetch("/api/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            alert(result.error || "Analysis failed.");
            return;
        }

        storeResult(result);
        displayResult(result);

        document.getElementById("resultSection").scrollIntoView({
            behavior: "smooth"
        });
    } catch (error) {
        alert("Could not connect to Flask. Please make sure the local server is running.");
    } finally {
        button.disabled = false;
        button.textContent = "⚡ Analyze Offer";
    }
});

renderHistory();
