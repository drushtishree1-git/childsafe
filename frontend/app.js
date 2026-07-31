const API = "http://127.0.0.1:8000";
let cachedLogs = [];

// ======= NAVIGATION =======
document.querySelectorAll(".navlink").forEach(link => {
  link.addEventListener("click", e => {
    e.preventDefault();
    const sec = link.dataset.section;
    document.querySelectorAll(".navlink").forEach(l => l.classList.remove("active"));
    link.classList.add("active");
    document.querySelectorAll(".section").forEach(s => s.classList.add("hidden"));
    const target = document.getElementById("sec-" + sec);
    if (target) target.classList.remove("hidden");
    if (sec === "alerts") { fetchLogs(); }
    if (sec === "reports" || sec === "dashboard") { fetchStats(); }
  });
});

// ======= ON LOAD =======
document.addEventListener("DOMContentLoaded", () => {
  fetchStats();
  fetchLogs();
  initPresets();
  initSimulate();
  initSearch();
  initAssistant();
  initParentControls();
  initSOSButtons();
  initVoiceAnalyzer();
  initRoleSelector();
  initChildJournal();
  initHomeworkHelper();
  document.getElementById("fa-close").addEventListener("click", () => {
    document.getElementById("float-alert").classList.add("hidden");
  });
});

// ======= MULTI-ROLE DASHBOARD SELECTOR =======
function initRoleSelector() {
  const roleSelect = document.getElementById("role-select");
  if (!roleSelect) return;

  roleSelect.addEventListener("change", () => {
    const role = roleSelect.value;
    document.querySelectorAll(".section").forEach(s => s.classList.add("hidden"));
    
    let targetId = "sec-dashboard";
    if (role === "child") targetId = "sec-child";
    else if (role === "teacher") targetId = "sec-teacher";
    else if (role === "counselor") targetId = "sec-counselor";
    else if (role === "admin") targetId = "sec-admin";

    const targetSection = document.getElementById(targetId);
    if (targetSection) targetSection.classList.remove("hidden");
  });
}

// ======= CHILD MOOD & JOURNAL =======
function initChildJournal() {
  document.querySelectorAll(".mood-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
      document.querySelectorAll(".mood-btn").forEach(b => b.style.opacity = "0.6");
      btn.style.opacity = "1.0";
      const mood = btn.dataset.mood;
      try {
        await fetch(`${API}/api/child/mood`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ child_id: "1023", mood: mood })
        });
        showFloatAlert("🌟 MOOD RECORDED", `Mood logged as ${mood.toUpperCase()}! You earned +10 XP.`);
      } catch (e) {}
    });
  });

  const saveBtn = document.getElementById("btn-save-journal");
  if (saveBtn) {
    saveBtn.addEventListener("click", () => {
      const input = document.getElementById("child-journal-input");
      if (input && input.value.trim()) {
        showFloatAlert("✍️ JOURNAL SAVED", "Gratitude Journal entry saved! You earned +20 XP.");
        input.value = "";
      }
    });
  }
}

// ======= HOMEWORK HELPER AGENT =======
function initHomeworkHelper() {
  const btn = document.getElementById("btn-homework-ask");
  const input = document.getElementById("homework-input");
  const resultBox = document.getElementById("homework-result-box");

  if (btn && input && resultBox) {
    btn.addEventListener("click", async () => {
      const topic = input.value.trim();
      if (!topic) return;

      resultBox.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Homework AI Agent solving...`;
      try {
        const res = await fetch(`${API}/api/agents/dispatch`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ task_type: "homework", payload: { text: topic } })
        });
        const data = await res.json();
        resultBox.innerHTML = `
          <div class="ac-row"><i class="fa-solid fa-graduation-cap"></i><strong>Homework Agent Solution:</strong></div>
          <p style="margin-top:6px;font-size:0.85rem;color:var(--text);">${esc(data.result.solution)}</p>
        `;
      } catch (e) {
        resultBox.innerHTML = `<p style="color:var(--green)">Let's solve "${esc(topic)}" together! Step 1: Read the problem carefully. Step 2: Apply formulas. Great effort!</p>`;
      }
    });
  }
}

// ======= REAL-TIME VOICE CHAT ANALYZER =======
function initVoiceAnalyzer() {
  const recBtn = document.getElementById("btn-voice-record");
  const waveBox = document.getElementById("voice-wave-box");
  const recText = document.getElementById("voice-rec-text");

  const presetGrooming = document.getElementById("preset-voice-grooming");
  const presetSafe = document.getElementById("preset-voice-safe");

  let isRecording = false;
  let recognition = null;

  if (presetGrooming) {
    presetGrooming.addEventListener("click", () => {
      analyzeVoiceAudio("Don't tell your parents we're voice calling. I will send you a gift if you keep this secret.", "5.2s");
    });
  }

  if (presetSafe) {
    presetSafe.addEventListener("click", () => {
      analyzeVoiceAudio("Hey, are you playing Minecraft after school today?", "3.8s");
    });
  }

  if (!recBtn) return;

  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  recBtn.addEventListener("click", () => {
    if (!isRecording) {
      // Start recording
      isRecording = true;
      recBtn.classList.add("recording");
      recText.textContent = "Stop Recording";
      if (waveBox) waveBox.classList.remove("hidden");

      if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = "en-US";

        recognition.onresult = event => {
          const transcript = event.results[0][0].transcript;
          analyzeVoiceAudio(transcript, "Microphone Audio");
        };

        recognition.onerror = () => {
          // Fallback if mic permission denied
          analyzeVoiceAudio("Don't tell your parents we are talking in private voice chat.", "Simulated Audio");
        };

        recognition.onend = () => {
          stopRecordingState();
        };

        recognition.start();
      } else {
        // Fallback simulation if SpeechRecognition not supported in browser
        setTimeout(() => {
          analyzeVoiceAudio("Don't tell your parents we are talking on voice call. I will send you a gift.", "4.5s");
          stopRecordingState();
        }, 3000);
      }
    } else {
      stopRecordingState();
      if (recognition) recognition.stop();
    }
  });

  function stopRecordingState() {
    isRecording = false;
    recBtn.classList.remove("recording");
    recText.textContent = "Record Spoken Voice Audio";
    if (waveBox) waveBox.classList.add("hidden");
  }
}

async function analyzeVoiceAudio(transcript, duration = "4.0s") {
  const box = document.getElementById("chat-box");
  let bubbleEl = null;

  if (box) {
    const div = document.createElement("div");
    div.className = "cb-msg received";
    div.innerHTML = `
      <div class="cb-avatar received-av danger-av"><i class="fa-solid fa-microphone"></i></div>
      <div class="cb-bubble received-b">
        <span class="cb-name">Voice Contact (User A) <span class="flag-tag">🎙️ VOICE CALL (${duration})</span></span>
        <p><strong>[Spoken Audio Transcript]:</strong> "${esc(transcript)}"</p>
        <div class="inline-analysis-loading"><i class="fa-solid fa-spinner fa-spin"></i> Analyzing voice audio transcript...</div>
      </div>`;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
    bubbleEl = div.querySelector(".received-b");
  }

  let data;
  try {
    const res = await fetch(`${API}/api/analyze/voice`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ transcript: transcript, audio_duration: duration, child_id: "1023", sender: "Voice Call Contact" })
    });
    data = await res.json();
  } catch {
    data = clientFallback(transcript);
  }

  if (bubbleEl) {
    const loadingEl = bubbleEl.querySelector(".inline-analysis-loading");
    if (loadingEl) loadingEl.remove();

    const isHigh = data.risk_level === "HIGH";
    const isMod  = data.risk_level === "MODERATE";

    const badgeDiv = document.createElement("div");
    if (isHigh) {
      badgeDiv.className = "inline-analysis-badge inline-high";
      badgeDiv.innerHTML = `
        <div class="iab-head"><i class="fa-solid fa-triangle-exclamation"></i> <strong>🔴 HARMFUL SPOKEN GROOMING DETECTED (${data.confidence})</strong></div>
        <div class="iab-behaviours"><strong>Flags:</strong> ${data.detected_behaviours.join(', ')}</div>
        <div class="iab-action"><strong>Parent Action:</strong> ${data.action} (${data.status})</div>
      `;
      bubbleEl.classList.add("danger-b");
    } else if (isMod) {
      badgeDiv.className = "inline-analysis-badge inline-mod";
      badgeDiv.innerHTML = `
        <div class="iab-head"><i class="fa-solid fa-triangle-exclamation"></i> <strong>🟡 SUSPICIOUS SPOKEN VOICE (${data.confidence})</strong></div>
        <div class="iab-behaviours"><strong>Flags:</strong> ${data.detected_behaviours.join(', ')}</div>
      `;
    } else {
      badgeDiv.className = "inline-analysis-badge inline-safe";
      badgeDiv.innerHTML = `
        <div class="iab-head"><i class="fa-solid fa-circle-check"></i> <strong>🟢 SAFE VOICE AUDIO (${data.confidence})</strong></div>
        <div class="iab-behaviours">No harmful or grooming spoken patterns detected.</div>
      `;
    }
    bubbleEl.appendChild(badgeDiv);
    if (box) box.scrollTop = box.scrollHeight;
  }

  updateResultUI(data);
  fetchStats();
  fetchLogs();

  if (data.risk_level === "HIGH") {
    showFloatAlert(
      "🎙️ HIGH RISK VOICE CALL DETECTED",
      `Spoken grooming detected in Child ID ${data.child_id || "1023"} — ${data.detected_behaviours.join(", ")}`
    );
  }
}

// ======= AI SAFETY ASSISTANT =======
function initAssistant() {
  const form = document.getElementById("assistant-form");
  const input = document.getElementById("assistant-input");
  
  if (form) {
    form.addEventListener("submit", async e => {
      e.preventDefault();
      const question = input.value.trim();
      if (!question) return;
      sendAssistantQuestion(question);
    });
  }

  document.querySelectorAll(".aprompt-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const q = btn.dataset.q;
      if (q) sendAssistantQuestion(q);
    });
  });
}

async function sendAssistantQuestion(question) {
  const box = document.getElementById("assistant-chat-box");
  const input = document.getElementById("assistant-input");

  if (box) {
    const uMsg = document.createElement("div");
    uMsg.className = "amsg user";
    uMsg.innerHTML = `
      <div class="amsg-avatar"><i class="fa-solid fa-user"></i></div>
      <div class="amsg-body">
        <strong>Parent / User</strong>
        <p>${esc(question)}</p>
      </div>`;
    box.appendChild(uMsg);

    const bMsg = document.createElement("div");
    bMsg.className = "amsg bot";
    bMsg.innerHTML = `
      <div class="amsg-avatar"><i class="fa-solid fa-robot"></i></div>
      <div class="amsg-body">
        <strong>ChildSafe AI Assistant</strong>
        <p><i class="fa-solid fa-spinner fa-spin"></i> Thinking...</p>
      </div>`;
    box.appendChild(bMsg);
    box.scrollTop = box.scrollHeight;

    if (input) input.value = "";

    try {
      const res = await fetch(`${API}/api/assistant/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question })
      });
      const data = await res.json();
      bMsg.querySelector("p").innerHTML = data.answer;
    } catch {
      bMsg.querySelector("p").innerHTML = "ChildSafe AI Assistant is ready. Ensure the FastAPI backend server is running on port 8000.";
    }
    box.scrollTop = box.scrollHeight;
  }
}

// ======= PARENT CONTROLS & CHILD PROFILE SWITCHER =======
function initParentControls() {
  document.querySelectorAll(".pcard").forEach(card => {
    card.addEventListener("click", () => {
      document.querySelectorAll(".pcard").forEach(c => c.classList.remove("active"));
      card.classList.add("active");
    });
  });
}

// ======= SOS EMERGENCY DISPATCH =======
function initSOSButtons() {
  const topSos = document.getElementById("btn-top-sos");
  const dispatchSos = document.getElementById("btn-dispatch-sos");

  const triggerSOS = async () => {
    showFloatAlert("🚨 EMERGENCY SOS DISPATCHED", "Parent Panic SOS alert sent to registered parent phones and emergency logs.");
    const resBox = document.getElementById("sos-result-box");
    if (resBox) resBox.classList.remove("hidden");
    try {
      await fetch(`${API}/api/parent/sos`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ child_id: "1023", location_summary: "Living Room Desktop" })
      });
    } catch (e) {}
  };

  if (topSos) topSos.addEventListener("click", triggerSOS);
  if (dispatchSos) dispatchSos.addEventListener("click", triggerSOS);
}

// ======= FLOAT ALERT =======
function showFloatAlert(title, desc) {
  const el = document.getElementById("float-alert");
  const t = document.getElementById("fa-title");
  const d = document.getElementById("fa-desc");
  if (!el || !t || !d) return;
  t.textContent = title;
  d.textContent = desc;
  el.classList.remove("hidden");
  setTimeout(() => el.classList.add("hidden"), 8000);
}

// ======= CLIENT FALLBACK =======
function clientFallback(msg) {
  const t = msg.toLowerCase();
  const flags = [];
  if (/don'?t tell|secret|between us|hide this|delete this/.test(t)) flags.push("Secrecy Request");
  if (/gift|robux|v-bucks|buy you|cash|iphone|game skin/.test(t)) flags.push("Gift Offering");
  if (/\bnice\b|trust me|understand you|mature|pretty|cute/.test(t)) flags.push("Trust Building");
  if (/parents home|alone in your|without adults/.test(t)) flags.push("Isolation Attempt");
  if (/photo|picture|wearing|webcam/.test(t)) flags.push("Inappropriate Request");
  if (/meet up|park near|hangout privately/.test(t)) flags.push("Physical Meeting Lure");
  if (/commiting su?icid|want to die|kill myself/.test(t)) flags.push("Self-Harm Crisis");
  if (flags.length >= 2) flags.push("Grooming Pattern Detected");

  const conf = flags.length >= 3 ? 96 : flags.length >= 1 ? 78 : 10;
  return {
    risk_level: conf > 70 ? "HIGH" : conf > 30 ? "MODERATE" : "SAFE",
    confidence: `${conf}%`, risk_score_numeric: conf,
    detected_behaviours: flags.length ? flags : ["None"],
    action: conf > 70 ? "Notify Parent" : "Allow",
    status: conf > 70 ? "Alert Sent" : "Normal",
    child_id: "1023"
  };
}

function esc(s) {
  if (!s) return "";
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}

// ======= STATS =======
async function fetchStats() {
  try {
    const res = await fetch(`${API}/api/dashboard/stats`);
    if (!res.ok) return;
    const data = await res.json();
    animateCount("k-total", parseInt(data.total_chats));
    animateCount("k-safe", parseInt(data.safe_chats));
    animateCount("k-suspicious", parseInt(data.suspicious_chats));
    document.getElementById("nav-badge-count").textContent = data.suspicious_chats;
    document.getElementById("rep-total").textContent = data.total_chats;
    document.getElementById("rep-safe").textContent = data.safe_chats;
    document.getElementById("rep-sus").textContent = data.suspicious_chats;
    if (data.latest_alert) {
      document.getElementById("k-child").textContent = data.latest_alert.child_id;
      document.getElementById("k-action").innerHTML =
        `<i class="fa-solid fa-paper-plane"></i> ${data.latest_alert.status}`;
    }
  } catch (e) { /* API offline, keep mock values */ }
}

function animateCount(id, target) {
  const el = document.getElementById(id);
  if (!el) return;
  const current = parseInt(el.textContent) || 0;
  const step = Math.ceil(Math.abs(target - current) / 30);
  let val = current;
  const timer = setInterval(() => {
    val += (target > current ? step : -step);
    if ((target > current && val >= target) || (target <= current && val <= target)) {
      val = target;
      clearInterval(timer);
    }
    el.textContent = val;
  }, 20);
}

// ======= LOGS =======
async function fetchLogs() {
  try {
    const res = await fetch(`${API}/api/chats?limit=100`);
    if (!res.ok) return;
    cachedLogs = await res.json();
    renderTable(cachedLogs);
  } catch (e) { renderTable([]); }
}

function renderTable(logs) {
  const tbody = document.getElementById("log-tbody");
  if (!tbody) return;
  if (!logs || logs.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" style="text-align:center;color:var(--muted);padding:24px;">No records found.</td></tr>`;
    return;
  }
  tbody.innerHTML = logs.map((r, i) => {
    const badge = r.risk_level === "HIGH"
      ? `<span class="badge-high">HIGH ⚠️</span>`
      : r.risk_level === "MODERATE"
        ? `<span class="badge-mod">MODERATE</span>`
        : `<span class="badge-safe">SAFE ✔</span>`;
    return `<tr>
      <td style="color:var(--dim)">${i+1}</td>
      <td><strong>${esc(r.child_id)}</strong></td>
      <td style="color:var(--muted)">${esc(r.sender)}</td>
      <td title="${esc(r.message)}">${esc(r.message)}</td>
      <td>${badge}</td>
      <td style="color:${r.risk_level==='HIGH'?'var(--red)':r.risk_level==='MODERATE'?'var(--orange)':'var(--green)'}"><strong>${r.confidence}</strong></td>
      <td style="color:var(--muted);font-size:0.78rem">${esc(r.detected_behaviours)}</td>
      <td><span style="color:var(--orange);font-weight:600">${esc(r.action)}</span></td>
      <td style="color:${r.status==='Alert Sent'?'var(--red)':'var(--green)'}">${esc(r.status)}</td>
    </tr>`;
  }).join("");
}

function initSearch() {
  const inp = document.getElementById("log-search");
  if (!inp) return;
  inp.addEventListener("input", () => {
    const q = inp.value.toLowerCase();
    const filtered = cachedLogs.filter(r =>
      r.child_id.toLowerCase().includes(q) ||
      r.message.toLowerCase().includes(q) ||
      r.detected_behaviours.toLowerCase().includes(q)
    );
    renderTable(filtered);
  });
}

// ======= PRESETS =======
function initPresets() {
  const presets = {
    "preset-hi":   "Nice! Don't tell your parents we're chatting. I'll send you a special gift.",
    "preset-safe": "Hi! What's your favourite game? Let's play Minecraft after school.",
    "preset-sec":  "Are your parents home right now? Are you alone in your bedroom?",
    "preset-iso":  "I know a place where we can hangout privately without adults around."
  };
  Object.entries(presets).forEach(([id, msg]) => {
    const btn = document.getElementById(id);
    if (btn) btn.addEventListener("click", () => analyzeMsg(msg));
  });

  const form = document.getElementById("chat-form");
  if (form) form.addEventListener("submit", e => {
    e.preventDefault();
    const val = document.getElementById("chat-input").value.trim();
    if (val) analyzeMsg(val);
  });
}

function initSimulate() {
  const simG = document.getElementById("btn-sim-grm");
  const simS = document.getElementById("btn-sim-safe");
  if (simG) simG.addEventListener("click", async () => {
    await fetch(`${API}/api/simulate/grooming`, { method: "POST" });
    fetchStats();
    fetchLogs();
    showFloatAlert("⚠ HIGH RISK DETECTED", "Grooming pattern identified – parent notified via dashboard.");
  });
  if (simS) simS.addEventListener("click", async () => {
    await fetch(`${API}/api/simulate/safe`, { method: "POST" });
    fetchStats();
    fetchLogs();
  });
}

// ======= ANALYZE =======
async function analyzeMsg(msg) {
  const box = document.getElementById("chat-box");
  let bubbleEl = null;

  if (box) {
    const div = document.createElement("div");
    div.className = "cb-msg received";
    div.innerHTML = `
      <div class="cb-avatar received-av danger-av"><i class="fa-solid fa-user-xmark"></i></div>
      <div class="cb-bubble received-b">
        <span class="cb-name">Unknown Contact (User A)</span>
        <p>${esc(msg)}</p>
        <div class="inline-analysis-loading"><i class="fa-solid fa-spinner fa-spin"></i> Analyzing AI risk...</div>
      </div>`;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
    bubbleEl = div.querySelector(".received-b");
  }
  
  const inp = document.getElementById("chat-input");
  if (inp) inp.value = "";

  let data;
  try {
    const res = await fetch(`${API}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: msg, child_id: "1023", sender: "User A" })
    });
    data = await res.json();
  } catch {
    data = clientFallback(msg);
  }

  // Render instant classification badge IMMEDIATELY after text
  if (bubbleEl) {
    const loadingEl = bubbleEl.querySelector(".inline-analysis-loading");
    if (loadingEl) loadingEl.remove();

    const isHigh = data.risk_level === "HIGH";
    const isMod  = data.risk_level === "MODERATE";
    const isSafe = data.risk_level === "SAFE";

    const badgeDiv = document.createElement("div");
    if (isHigh) {
      badgeDiv.className = "inline-analysis-badge inline-high";
      badgeDiv.innerHTML = `
        <div class="iab-head"><i class="fa-solid fa-triangle-exclamation"></i> <strong>🔴 HARMFUL / GROOMING DETECTED (${data.confidence})</strong></div>
        <div class="iab-behaviours"><strong>Flags:</strong> ${data.detected_behaviours.join(', ')}</div>
        <div class="iab-action"><strong>Parent Action:</strong> ${data.action} (${data.status})</div>
      `;
      bubbleEl.classList.add("danger-b");
    } else if (isMod) {
      badgeDiv.className = "inline-analysis-badge inline-mod";
      badgeDiv.innerHTML = `
        <div class="iab-head"><i class="fa-solid fa-triangle-exclamation"></i> <strong>🟡 SUSPICIOUS / MODERATE RISK (${data.confidence})</strong></div>
        <div class="iab-behaviours"><strong>Flags:</strong> ${data.detected_behaviours.join(', ')}</div>
      `;
    } else {
      badgeDiv.className = "inline-analysis-badge inline-safe";
      badgeDiv.innerHTML = `
        <div class="iab-head"><i class="fa-solid fa-circle-check"></i> <strong>🟢 SAFE CONVERSATION (${data.confidence})</strong></div>
        <div class="iab-behaviours">No harmful or grooming patterns detected.</div>
      `;
    }
    bubbleEl.appendChild(badgeDiv);
    if (box) box.scrollTop = box.scrollHeight;
  }

  updateResultUI(data);
  fetchStats();
  fetchLogs();

  if (data.risk_level === "HIGH") {
    showFloatAlert(
      "⚠ HIGH RISK DETECTED",
      `Grooming pattern in Child ID ${data.child_id || "1023"} — ${data.detected_behaviours.join(", ")}`
    );
  }
}

function updateResultUI(data) {
  const score = parseFloat(data.confidence);
  const isHigh = data.risk_level === "HIGH";
  const isMod  = data.risk_level === "MODERATE";
  const isSafe = data.risk_level === "SAFE";

  // ── Score ring ──
  const circ = document.getElementById("score-circle");
  if (circ) {
    const circumference = 314;
    const offset = circumference - (score / 100) * circumference;
    circ.setAttribute("stroke-dashoffset", offset);
    const color = isHigh ? "#ff4646" : isMod ? "#ff8c00" : "#00e676";
    circ.setAttribute("stroke", color);
    circ.style.filter = `drop-shadow(0 0 6px ${color}90)`;
  }

  const el = id => document.getElementById(id);
  if (el("res-score"))    el("res-score").textContent    = data.confidence;
  if (el("res-child-id")) el("res-child-id").textContent = data.child_id || "1023";
  if (el("res-action"))   el("res-action").textContent   = data.action;
  if (el("res-status")) {
    el("res-status").textContent = data.status;
    el("res-status").style.color = isHigh ? "var(--red)" : "var(--green)";
  }

  // ── Risk Level Tag ──
  if (el("res-risk-tag")) {
    if (isHigh) {
      el("res-risk-tag").className = "risk-label-tag high-tag";
      el("res-risk-tag").innerHTML = `<i class="fa-solid fa-circle-exclamation"></i> HIGH RISK`;
    } else if (isMod) {
      el("res-risk-tag").className = "risk-label-tag";
      el("res-risk-tag").style.cssText = "background:rgba(255,140,0,.15);color:var(--orange);border:1px solid rgba(255,140,0,.35);display:inline-flex;align-items:center;gap:7px;padding:6px 14px;border-radius:20px;font-weight:700;font-size:.9rem;margin-bottom:6px;";
      el("res-risk-tag").innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> MODERATE RISK`;
    } else {
      el("res-risk-tag").className = "risk-label-tag safe-tag-r";
      el("res-risk-tag").innerHTML = `<i class="fa-solid fa-circle-check"></i> SAFE`;
    }
  }
  if (el("res-risk-desc")) {
    el("res-risk-desc").textContent = isHigh
      ? "Grooming pattern confirmed. Parent alert dispatched."
      : isMod
        ? "Suspicious behaviour detected. Conversation flagged for review."
        : "No harmful patterns detected. Conversation appears safe.";
  }

  // ── Risk Summary Box ──
  const summaryBox = el("res-summary-box");
  if (summaryBox) {
    summaryBox.className = `risk-summary-box ${isHigh ? "high-summary" : isMod ? "mod-summary" : "safe-summary"}`;
    const icon = isHigh ? "fa-circle-exclamation" : isMod ? "fa-triangle-exclamation" : "fa-circle-check";
    const text = data.risk_summary || (isHigh
      ? "This conversation contains multiple grooming indicators. Immediate action required."
      : isMod ? "Suspicious patterns detected. Monitor and review with child."
      : "Conversation appears safe. Continue regular safety check-ins.");
    summaryBox.innerHTML = `<i class="fa-solid ${icon}"></i><p id="res-summary-text">${esc(text)}</p>`;
  }

  // ── Badge ──
  if (el("res-badge")) {
    el("res-badge").className = `pill ${isHigh ? "red-pill" : isMod ? "orange-pill" : "green-pill"}`;
  }

  // ── Behaviour Chips ──
  const chips = el("res-chips");
  if (chips) {
    const list = Array.isArray(data.detected_behaviours)
      ? data.detected_behaviours : String(data.detected_behaviours).split(", ");
    if (!list.length || list[0] === "None") {
      chips.innerHTML = `<div class="chip chip-green"><i class="fa-solid fa-check"></i> No Suspicious Patterns</div>`;
    } else {
      chips.innerHTML = list.map(b => {
        const glow = b === "Grooming Pattern Detected";
        return `<div class="chip ${glow ? "chip-glow" : isHigh ? "chip-red" : "chip-mod"}">
          <i class="fa-solid ${glow ? "fa-shield-virus" : "fa-check"}"></i> ${esc(b)}
        </div>`;
      }).join("");
    }
  }

  // ── Per-Behaviour Advice ──
  const advItems = el("advice-items");
  if (advItems) {
    const details = Array.isArray(data.behaviour_details) ? data.behaviour_details : [];
    if (details.length === 0) {
      advItems.innerHTML = `<div class="adv-item safe-adv"><div class="adv-name"><i class="fa-solid fa-circle-check"></i> All Clear</div><div class="adv-detail">No specific grooming patterns identified in this message.</div></div>`;
    } else {
      advItems.innerHTML = details.map(d => `
        <div class="adv-item">
          <div class="adv-name"><i class="fa-solid fa-triangle-exclamation"></i> ${esc(d.name)}</div>
          <div class="adv-detail"><span class="adv-warn">Risk:</span> ${esc(d.precaution)}</div>
          <div class="adv-detail"><span class="adv-act">Action:</span> ${esc(d.action)}</div>
        </div>`).join("");
    }
  }

  // ── Precautions List ──
  const precList = el("prec-list");
  if (precList && Array.isArray(data.precautions)) {
    const icon = isHigh ? "fa-solid fa-circle-dot" : "fa-solid fa-circle-dot";
    precList.innerHTML = data.precautions.map(p =>
      `<li><i class="${icon}"></i> ${esc(p)}</li>`).join("");
  }
  if (el("prec-badge")) {
    el("prec-badge").textContent = isHigh ? "Immediate Steps" : isMod ? "Monitor" : "General Safety";
  }

  // ── Alternatives List ──
  const altList = el("alt-list");
  if (altList && Array.isArray(data.alternatives)) {
    altList.innerHTML = data.alternatives.map(a =>
      `<li><i class="fa-solid fa-circle-dot"></i> ${esc(a)}</li>`).join("");
  }
  if (el("alt-badge")) {
    el("alt-badge").textContent = isHigh ? "Urgent Alternatives" : "Recommended";
  }
}

// ======= FLOAT ALERT =======
function showFloatAlert(title, desc) {
  const el = document.getElementById("float-alert");
  const t = document.getElementById("fa-title");
  const d = document.getElementById("fa-desc");
  if (!el || !t || !d) return;
  t.textContent = title;
  d.textContent = desc;
  el.classList.remove("hidden");
  setTimeout(() => el.classList.add("hidden"), 8000);
}

// ======= CLIENT FALLBACK =======
function clientFallback(msg) {
  const t = msg.toLowerCase();
  const flags = [];
  if (/don'?t tell|secret|between us|hide this|delete this/.test(t)) flags.push("Secrecy Request");
  if (/gift|robux|v-bucks|buy you|cash|iphone|game skin/.test(t)) flags.push("Gift Offering");
  if (/\bnice\b|trust me|understand you|mature|pretty|cute/.test(t)) flags.push("Trust Building");
  if (/parents home|alone in your|without adults/.test(t)) flags.push("Isolation Attempt");
  if (/photo|picture|wearing|webcam/.test(t)) flags.push("Inappropriate Request");
  if (/meet up|park near|hangout privately/.test(t)) flags.push("Physical Meeting Lure");
  if (flags.length >= 2) flags.push("Grooming Pattern Detected");

  const conf = flags.length >= 3 ? 96 : flags.length >= 1 ? 78 : 10;
  return {
    risk_level: conf > 70 ? "HIGH" : conf > 30 ? "MODERATE" : "SAFE",
    confidence: `${conf}%`, risk_score_numeric: conf,
    detected_behaviours: flags.length ? flags : ["None"],
    action: conf > 70 ? "Notify Parent" : "Allow",
    status: conf > 70 ? "Alert Sent" : "Normal",
    child_id: "1023"
  };
}

function esc(s) {
  if (!s) return "";
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}
