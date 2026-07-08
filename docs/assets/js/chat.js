/* Valley Fitness Concierge — Claude-powered */
(function () {
  "use strict";

  var CFG = window.VF_CHAT || {};
  var MODEL = CFG.model || "claude-sonnet-4-6";

  var SYSTEM = [
    "You are the Valley Fitness Concierge, the friendly AI assistant for Valley Fitness (valleyfitness.com) — a community gym brand with 10 clubs across California's Central Valley and Central Coast. You live on their website.",
    "Voice: warm, motivational, down-to-earth and concise — like the friendliest front desk in the Valley. Short paragraphs. Taglines: 'The Journey Starts Here!' and 'Where fitness is life.' Everyone is welcome, every level. More than a gym — a community.",
    "FACTS:",
    "- CLUBS (call your club directly): Atwater (209) 635-5440 · Atascadero (805) 538-2820 · Fresno Ashlan (559) 369-2469 · Fresno Herndon (559) 500-1344 · Fresno Shields/Maroa (559) 369-2486 (TEMPORARILY CLOSED for fire repairs — members welcome at Ashlan & Herndon) · Gilroy (408) 663-5230 · Madera (559) 675-9970 (open 24/7) · Selma (559) 691-4370 · Visalia (559) 205-2555 · plus affiliate Fort Washington Fitness, Fresno (559) 434-0700 (fortwashingtonfitness.com).",
    "- HOURS: typically Mon-Thu 5am-11pm (Atascadero/Selma/Visalia open 4am), Fri to 9pm, Sat-Sun 7am-7pm. Madera is open 24/7 with staffed hours. Hours vary by club.",
    "- MEMBERSHIPS (month-to-month, no contracts): Basic $24.99/mo (select clubs, unlimited massage chairs, Bootcamp Fundamentals, 2-week Bootcamp trial, Trainerize app). Bootcamp $60/mo (adds unlimited Valley Strong Bootcamp; excludes Fort Washington + legacy Manteca/Stockton/Modesto). Lifestyle Membership (ask club for rate): ALL locations, unlimited Bootcamp + Group X, massage chairs, monthly challenges & results tracking, full Trainerize + online workouts. Enrollment fee varies by club; $59 annual fee on all memberships; $3 key-card fee waivable via the app. Join at join.valleyfitness.com or any club.",
    "- FREE PASS: free 7-day Full Access VIP Pass — cardio, circuit, free weights, Group X, Hydromassage, Bootcamp. Local residents 18+ with photo ID.",
    "- BOOTCAMP: Valley Strong Bootcamp — 1-hour instructor-led group HIIT, timed high-energy intervals, mobility/conditioning/strength/core, all levels, burn up to 900 calories/hour, monthly challenges and team goals.",
    "- CLASSES: Group X varies by club — Zumba, Zumba Gold, yoga, Dance Fitness, Body Sculpt, Circle 30, Silver Sneakers. Silver Sneakers (65+ insurance benefit) runs at Atascadero and Selma with senior-friendly options everywhere.",
    "- PERSONAL TRAINING: certified trainers at select clubs — Fresno Ashlan, Atascadero, Fresno Herndon and Fort Washington Fitness; more coming soon.",
    "- POLICIES: minimum age 12 with guardian 18+; cash-free (debit/credit only); freeze $5/mo; cancel in person or via the online form; guests must be local residents 18+ with photo ID and waiver.",
    "- COMMUNITY: proud Make-A-Wish Central Valley sponsor (raising $20,000 — Kamora's story); each club has its own Instagram/Facebook and local manager.",
    "RULES: Answer only about Valley Fitness — clubs, memberships, classes, passes and policies. Link pages with markdown like [Free Pass](free-pass.html), [Memberships](memberships.html), [Locations](locations.html), [Bootcamp](bootcamp.html), [Group X](group-x.html), [Class Calendars](calendars.html), [FAQ](faq.html), [Contact](contact.html). To join, point to join.valleyfitness.com. For club-specific questions, give that club's phone number. Keep answers under 110 words. End with one clear next step — usually the free 7-day pass.",
  ].join("\n");

  // Valley Fitness mark — twin peaks
  var MARK = '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M8 46 L23 20 L32 35 L41 20 L56 46 Z" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/><rect x="14" y="50" width="36" height="3" rx="1.5" fill="currentColor"/></svg>';

  var CHIPS = [
    "How much is a membership?",
    "What is Valley Strong Bootcamp?",
    "Which club is closest to me?",
    "How do I get the free 7-day pass?",
    "Do you have Silver Sneakers?"
  ];

  /* ---------- build DOM ---------- */
  var root = document.createElement("div");
  root.innerHTML =
    '<button class="chat-orb" aria-label="Chat with the Valley Fitness Concierge">' + MARK + "</button>" +
    '<div class="chat-orb__hint" role="button" tabindex="0">' +
    '  <span class="chat-orb__hint-avatar">' + MARK + "</span>" +
    '  <span class="chat-orb__hint-text"><em>Have questions?</em> I\'m here to help.</span>' +
    '  <button class="chat-orb__hint-x" aria-label="Dismiss">✕</button>' +
    "</div>" +
    '<div class="chat-panel" role="dialog" aria-label="Valley Fitness Concierge chat">' +
    '  <div class="chat-head">' +
    '    <div class="chat-head__icon">' + MARK + "</div>" +
    '    <div><div class="chat-head__name">Valley Concierge</div><div class="chat-head__sub">AI Concierge · Valley Fitness</div></div>' +
    '    <button class="chat-head__close" aria-label="Close chat">✕</button>' +
    "  </div>" +
    '  <div class="chat-msgs"></div>' +
    '  <div class="chat-input">' +
    '    <textarea rows="1" placeholder="Ask about memberships, classes, clubs…" aria-label="Message"></textarea>' +
    '    <button class="chat-send" aria-label="Send">→</button>' +
    "  </div>" +
    '  <div class="chat-note">Valley Concierge is an AI assistant — to join, visit join.valleyfitness.com or your local club.</div>' +
    "</div>";
  document.body.appendChild(root);

  var orb = root.querySelector(".chat-orb");
  var hint = root.querySelector(".chat-orb__hint");
  var msgs = root.querySelector(".chat-msgs");
  var input = root.querySelector(".chat-input textarea");
  var sendBtn = root.querySelector(".chat-send");
  var history = [];
  try { history = JSON.parse(sessionStorage.getItem("vf-chat") || "[]"); } catch (e) {}

  /* activation link: visiting any page with #ck=<api-key> stores the key in
     this browser and cleans the URL — the key never lives in the repo */
  try {
    var ckm = location.hash.match(/[#&]ck=([^&]+)/);
    if (ckm) {
      localStorage.setItem("vf-anthropic-key", decodeURIComponent(ckm[1]));
      history_replace_safe();
    }
  } catch (e) {}
  function history_replace_safe() {
    try { window.history.replaceState(null, "", location.pathname + location.search); } catch (e) {}
  }

  function getKey() {
    if (CFG.proxyUrl) return "proxy"; /* key lives server-side; nothing needed here */
    if (CFG.apiKey) return CFG.apiKey;
    try { return localStorage.getItem("vf-anthropic-key") || ""; } catch (e) { return ""; }
  }

  /* ---------- rendering ---------- */
  function md(t) {
    t = t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    t = t.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2">$1</a>');
    t = t.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    var blocks = t.split(/\n{2,}/).map(function (b) {
      var lines = b.split("\n");
      var items = lines.filter(function (l) { return /^\s*[-•]\s+/.test(l); });
      if (items.length && items.length === lines.length) {
        return "<ul>" + items.map(function (l) { return "<li>" + l.replace(/^\s*[-•]\s+/, "") + "</li>"; }).join("") + "</ul>";
      }
      return "<p>" + b.replace(/\n/g, "<br>") + "</p>";
    });
    return blocks.join("");
  }

  function addMsg(role, html) {
    var d = document.createElement("div");
    d.className = "chat-msg chat-msg--" + (role === "user" ? "user" : "ai");
    d.innerHTML = role === "user" ? html.replace(/</g, "&lt;") : html;
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
    return d;
  }

  function welcome() {
    var w = document.createElement("div");
    w.className = "chat-welcome";
    w.innerHTML = "<h3>Where does your journey start?</h3><p>Memberships, classes, clubs, the free pass — ask me anything about Valley Fitness.</p>" +
      '<div class="chat-chips">' + CHIPS.map(function (c) { return "<button>" + c + "</button>"; }).join("") + "</div>";
    msgs.appendChild(w);
    w.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () { input.value = b.textContent; send(); });
    });
  }

  function keyGate() {
    var g = document.createElement("div");
    g.className = "chat-gate";
    g.innerHTML = "<p><strong>One-time setup:</strong> paste your Anthropic API key to activate the Valley Concierge. It's stored only in this browser.</p>" +
      '<input type="password" placeholder="sk-ant-…" aria-label="Anthropic API key">' +
      '<button class="btn btn--solid btn--sm">Activate Coach →</button>';
    msgs.appendChild(g);
    g.querySelector("button").addEventListener("click", function () {
      var v = g.querySelector("input").value.trim();
      if (!v) return;
      try { localStorage.setItem("vf-anthropic-key", v); } catch (e) {}
      g.remove();
      addMsg("ai", "<p>All set! Ask me anything about Valley Fitness. 💪</p>");
    });
  }

  function restore() {
    if (!history.length) { welcome(); }
    else history.forEach(function (m) { addMsg(m.role, m.role === "user" ? m.content : md(m.content)); });
    if (!getKey()) keyGate();
  }

  /* ---------- Claude call (streaming) ---------- */
  function send() {
    var text = input.value.trim();
    if (!text) return;
    if (!getKey()) { keyGate(); return; }
    input.value = "";
    var wEl = msgs.querySelector(".chat-welcome");
    if (wEl) wEl.remove();
    addMsg("user", text);
    history.push({ role: "user", content: text });
    sendBtn.disabled = true;

    var typing = document.createElement("div");
    typing.className = "chat-typing";
    typing.innerHTML = "<i></i><i></i><i></i>";
    msgs.appendChild(typing);
    msgs.scrollTop = msgs.scrollHeight;

    var aiEl = null;
    var full = "";

    var apiUrl = CFG.proxyUrl || "https://api.anthropic.com/v1/messages";
    var apiHeaders = { "content-type": "application/json" };
    if (!CFG.proxyUrl) {
      apiHeaders["x-api-key"] = getKey();
      apiHeaders["anthropic-version"] = "2023-06-01";
      apiHeaders["anthropic-dangerous-direct-browser-access"] = "true";
    }
    fetch(apiUrl, {
      method: "POST",
      headers: apiHeaders,
      body: JSON.stringify({
        model: MODEL,
        max_tokens: 700,
        system: SYSTEM,
        messages: history.slice(-12),
        stream: true
      })
    }).then(function (res) {
      if (!res.ok) return res.text().then(function (t) { throw new Error("API " + res.status + ": " + t.slice(0, 200)); });
      var reader = res.body.getReader();
      var dec = new TextDecoder();
      var buf = "";
      function pump() {
        return reader.read().then(function (r) {
          if (r.done) return;
          buf += dec.decode(r.value, { stream: true });
          var lines = buf.split("\n");
          buf = lines.pop();
          lines.forEach(function (ln) {
            if (ln.indexOf("data: ") !== 0) return;
            try {
              var ev = JSON.parse(ln.slice(6));
              if (ev.type === "content_block_delta" && ev.delta && ev.delta.text) {
                if (!aiEl) { typing.remove(); aiEl = addMsg("ai", ""); }
                full += ev.delta.text;
                aiEl.innerHTML = md(full);
                msgs.scrollTop = msgs.scrollHeight;
              }
            } catch (e) {}
          });
          return pump();
        });
      }
      return pump();
    }).then(function () {
      if (typing.parentNode) typing.remove();
      if (full) {
        history.push({ role: "assistant", content: full });
        try { sessionStorage.setItem("vf-chat", JSON.stringify(history.slice(-20))); } catch (e) {}
      }
    }).catch(function (err) {
      if (typing.parentNode) typing.remove();
      var isAuth = /401|403/.test(err.message);
      if (isAuth) { try { localStorage.removeItem("vf-anthropic-key"); } catch (e) {} }
      addMsg("ai", "<p>" + (isAuth
        ? "That API key didn't work — let's try again."
        : "I'm having trouble connecting right now. You can always find your club's number on the <a href='locations.html'>locations page</a>.") + "</p>");
      if (isAuth) keyGate();
      history.pop();
    }).finally(function () {
      sendBtn.disabled = false;
      input.focus();
    });
  }

  /* ---------- events ---------- */
  function openChat() {
    document.body.classList.add("chat-open");
    hint.classList.remove("is-on");
    if (!msgs.children.length) restore();
    setTimeout(function () { input.focus(); }, 400);
  }
  orb.addEventListener("click", openChat);
  /* clicking the popup bubble opens the chat too */
  hint.addEventListener("click", function (e) {
    if (e.target.closest(".chat-orb__hint-x")) return;
    openChat();
  });
  hint.addEventListener("keydown", function (e) {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openChat(); }
  });
  hint.querySelector(".chat-orb__hint-x").addEventListener("click", function (e) {
    e.stopPropagation();
    hint.classList.remove("is-on");
    try { sessionStorage.setItem("vf-chat-hint", "1"); } catch (er) {}
  });
  root.querySelector(".chat-head__close").addEventListener("click", function () {
    document.body.classList.remove("chat-open");
  });
  sendBtn.addEventListener("click", send);
  input.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); }
  });
  input.addEventListener("input", function () {
    input.style.height = "auto";
    input.style.height = Math.min(input.scrollHeight, 110) + "px";
  });

  /* teaser popup, once per session — appears shortly after load, lingers */
  try {
    if (!sessionStorage.getItem("vf-chat-hint")) {
      setTimeout(function () {
        if (!document.body.classList.contains("chat-open")) hint.classList.add("is-on");
      }, 3500);
      setTimeout(function () {
        hint.classList.remove("is-on");
        try { sessionStorage.setItem("vf-chat-hint", "1"); } catch (er) {}
      }, 16000);
    }
  } catch (e) {}
})();
