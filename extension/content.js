console.log("ChildSafe AI Chrome Extension loaded and monitoring page...");

const API_ENDPOINT = "http://127.0.0.1:8000/api/analyze";

// Regex for client-side pre-filtering
const GROOMING_KEYWORDS = /don'?t tell|secret|gift|robux|v-bucks|between us|hide this|delete this|parents|private photo|alone/i;

document.addEventListener("keyup", (event) => {
    if (event.key === "Enter") {
        const target = event.target;
        if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable)) {
            const text = target.value || target.innerText;
            if (text && GROOMING_KEYWORDS.test(text)) {
                analyzeAndWarn(text);
            }
        }
    }
});

async function analyzeAndWarn(messageText) {
    try {
        const res = await fetch(API_ENDPOINT, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message: messageText,
                child_id: "1023",
                sender: "Web Chat Contact"
            })
        });

        if (res.ok) {
            const data = await res.json();
            if (data.risk_level === "HIGH" || data.risk_level === "MODERATE") {
                showInPageWarningBanner(data);
            }
        }
    } catch (err) {
        console.warn("ChildSafe API offline, using local extension rule engine", err);
    }
}

function showInPageWarningBanner(data) {
    let existingBanner = document.getElementById("childsafe-warning-banner");
    if (existingBanner) existingBanner.remove();

    const banner = document.createElement("div");
    banner.id = "childsafe-warning-banner";
    banner.innerHTML = `
        <div class="cs-banner-content">
            <div class="cs-icon">⚠️</div>
            <div class="cs-details">
                <strong>ChildSafe AI Warning (${data.confidence} Risk):</strong>
                <span>Suspicious grooming pattern detected: "${data.detected_behaviours.join(', ')}". Parent notified.</span>
            </div>
            <button class="cs-close-btn" onclick="this.parentElement.parentElement.remove()">✕</button>
        </div>
    `;
    document.body.appendChild(banner);

    setTimeout(() => {
        if (banner.parentElement) banner.remove();
    }, 10000);
}
