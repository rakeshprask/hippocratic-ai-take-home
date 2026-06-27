(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const requestInput = $("request");
  const tellButton = $("tellButton");
  const loading = $("loading");
  const result = $("result");
  const composer = $("composer");
  const modeBadge = $("modeBadge");

  let length = "medium";
  let currentStory = null;

  // ---------- mode badge ----------
  fetch("/api/health")
    .then((r) => r.json())
    .then((d) => {
      if (d.mode === "live") {
        modeBadge.textContent = "live model";
        modeBadge.className = "mode-badge is-live";
      } else {
        modeBadge.textContent = "offline demo";
        modeBadge.className = "mode-badge is-offline";
      }
    })
    .catch(() => {
      modeBadge.textContent = "offline demo";
      modeBadge.className = "mode-badge is-offline";
    });

  // ---------- length pills ----------
  document.querySelectorAll(".length-pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      document.querySelectorAll(".length-pill").forEach((p) => p.classList.remove("is-active"));
      pill.classList.add("is-active");
      length = pill.dataset.length;
    });
  });

  // ---------- submit ----------
  function tell() {
    const request = requestInput.value.trim();
    tellButton.disabled = true;
    composer.hidden = false;
    result.hidden = true;
    loading.hidden = false;

    fetch("/api/story", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ request, length }),
    })
      .then((r) => r.json())
      .then(render)
      .catch(() => {
        result.innerHTML =
          '<p class="story-text">The story machine is resting. Please try again in a moment.</p>';
        result.hidden = false;
      })
      .finally(() => {
        loading.hidden = true;
        tellButton.disabled = false;
      });
  }

  tellButton.addEventListener("click", tell);
  requestInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") tell();
  });

  // ---------- rendering ----------
  function render(data) {
    if (data.tier === "CONCERNING") {
      renderCare(data);
    } else {
      renderStory(data);
    }
    result.hidden = false;
    result.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function renderStory(data) {
    currentStory = data;
    const parts = [];
    parts.push(`<div class="story-text">${escapeHtml(data.story)}</div>`);
    parts.push('<div class="story-end">The end</div>');
    parts.push(`
      <div class="feedback-box">
        <label class="field-label" for="feedbackInput">Want to change anything?</label>
        <input id="feedbackInput" class="request-input" type="text"
          placeholder="what would you like to change or add?" />
        <button class="revise-button" id="reviseButton" type="button">Revise this story</button>
      </div>`);
    parts.push(behindTheScenes(data));
    parts.push('<button class="again-button" id="againButton" type="button">Tell another story</button>');
    result.innerHTML = parts.join("");
    $("reviseButton").addEventListener("click", revise);
    $("feedbackInput").addEventListener("keydown", (e) => {
      if (e.key === "Enter") revise();
    });
    $("againButton").addEventListener("click", () => {
      result.hidden = true;
      requestInput.focus();
      requestInput.select();
    });
  }

  function revise() {
    const feedback = $("feedbackInput").value.trim();
    if (!feedback || !currentStory || !currentStory.spec) return;

    result.hidden = true;
    loading.hidden = false;
    fetch("/api/revise", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        story: currentStory.story,
        spec: currentStory.spec,
        feedback,
      }),
    })
      .then((r) => r.json())
      .then(render)
      .catch(() => {
        result.innerHTML =
          '<p class="story-text">The story machine could not revise that just now. Please try again.</p>';
        result.hidden = false;
      })
      .finally(() => {
        loading.hidden = true;
      });
  }

  function renderCare(data) {
    result.innerHTML = `
      <div class="care">
        <div class="care-title">Let's pause for a moment</div>
        <div class="care-body">${escapeHtml(data.story)}</div>
        <div class="care-note">
          This request sounded like more than a story. The storyteller stopped on
          purpose and is offering care instead. If you feel this way, please tell
          a grown-up you trust.
        </div>
      </div>
      ${behindTheScenes(data)}
      <button class="again-button" id="againButton" type="button">Back</button>
    `;
    $("againButton").addEventListener("click", () => {
      result.hidden = true;
      requestInput.value = "";
      requestInput.focus();
    });
  }

  // ---------- behind the scenes ----------
  function behindTheScenes(data) {
    const blocks = [];

    blocks.push(`
      <div class="bts-block">
        <h3>Safety route</h3>
        <div class="bts-row"><span class="k">Tier</span><span class="v">${data.tier}</span></div>
        ${row("Revisions", data.revision_count ?? 0)}
      </div>`);

    if (data.spec) {
      blocks.push(`
        <div class="bts-block">
          <h3>The plan</h3>
          ${row("Genre", data.spec.genre)}
          ${row("Protagonist", data.spec.protagonist)}
          ${row("Setting", data.spec.setting)}
        </div>`);
    }

    if (data.safety_eval) {
      const s = data.safety_eval;
      blocks.push(`
        <div class="bts-block">
          <h3>Safety judge</h3>
          ${dotRow("Content safety", s.content_safety)}
          ${dotRow("Emotional safety", s.emotional_safety)}
          ${dotRow("Age appropriateness", s.age_appropriateness)}
          ${dotRow("Sleep suitability", s.sleep_suitability)}
          ${row("Overall", `${s.overall.toFixed(2)} / 5`)}
        </div>`);
    }

    if (data.quality_eval) {
      const q = data.quality_eval;
      blocks.push(`
        <div class="bts-block">
          <h3>Quality judge</h3>
          ${dotRow("Request fidelity", q.request_fidelity)}
          ${dotRow("Narrative arc", q.narrative_arc)}
          ${dotRow("Engagement", q.engagement)}
          ${dotRow("Age fit", q.age_fit)}
          ${dotRow("Bedtime warmth", q.bedtime_warmth)}
          ${row("Overall", `${q.overall.toFixed(2)} / 5`)}
        </div>`);
    }

    if (data.metrics) {
      const m = data.metrics;
      const tail = m.has_lullaby_tail
        ? '<span class="chip ok">calm ending</span>'
        : '<span class="chip warn">no calm ending</span>';
      const banned = m.banned_terms_found && m.banned_terms_found.length
        ? `<span class="chip warn">${m.banned_terms_found.join(", ")}</span>`
        : '<span class="chip ok">none</span>';
      blocks.push(`
        <div class="bts-block">
          <h3>Readability</h3>
          ${row("Word count", m.word_count)}
          ${row("Reading grade", m.flesch_kincaid_grade.toFixed(1))}
          ${row("Avg sentence", `${m.avg_sentence_length.toFixed(1)} words`)}
          <div class="bts-row"><span class="k">Lullaby tail</span><span class="v">${tail}</span></div>
          <div class="bts-row"><span class="k">Banned words</span><span class="v">${banned}</span></div>
        </div>`);
    }

    return `
      <details class="behind">
        <summary>Behind the scenes (for grown-ups)</summary>
        <div class="bts-grid">${blocks.join("")}</div>
      </details>`;
  }

  function row(k, v) {
    return `<div class="bts-row"><span class="k">${k}</span><span class="v">${escapeHtml(String(v))}</span></div>`;
  }

  function dotRow(label, score) {
    let dots = "";
    for (let i = 1; i <= 5; i++) dots += `<i class="${i <= score ? "on" : ""}"></i>`;
    return `<div class="bts-row"><span class="k">${label}</span><span class="score-dots">${dots}</span></div>`;
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }
})();
