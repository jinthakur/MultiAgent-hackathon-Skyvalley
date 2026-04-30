const audio = document.querySelector("#audio");
const playBtn = document.querySelector("#playBtn");
const playIcon = document.querySelector("#playIcon");
const seek = document.querySelector("#seek");
const currentTime = document.querySelector("#currentTime");
const duration = document.querySelector("#duration");
const lengthLabel = document.querySelector("#lengthLabel");
const backBtn = document.querySelector("#backBtn");
const forwardBtn = document.querySelector("#forwardBtn");
const cards = Array.from(document.querySelectorAll(".lyric-card"));
const tabs = Array.from(document.querySelectorAll(".section-tab"));
const runAgentsBtn = document.querySelector("#runAgentsBtn");
const generateSongBtn = document.querySelector("#generateSongBtn");
const themeForm = document.querySelector("#themeForm");
const themeInput = document.querySelector("#themeInput");
const finalPrompt = document.querySelector("#finalPrompt");
const copyPromptBtn = document.querySelector("#copyPromptBtn");
const generationStatus = document.querySelector("#generationStatus");
const agentCards = Array.from(document.querySelectorAll(".agent-card"));

const agentOutputs = [
  {
    id: "lyricist",
    target: "#lyricistOut",
    line: (theme) => `Hook drafted: "Hold on, love, we're not too late" anchors the theme of ${theme.toLowerCase()}.`,
  },
  {
    id: "songwriter",
    target: "#songwriterOut",
    line: () => "Structure locked: Verse A, Verse B, shared pre-chorus, chorus, bridge, final chorus.",
  },
  {
    id: "drummer",
    target: "#drummerOut",
    line: () => "Groove set: 72 BPM, soft kick heartbeat, brushed snare, cymbal lift into the final chorus.",
  },
  {
    id: "producer",
    target: "#producerOut",
    line: () => "Arrangement chosen: close piano, warm strings, low ambient pad, wide duet vocals.",
  },
  {
    id: "conductor",
    target: "#conductorOut",
    line: () => "Final pass: balance intimacy in the verses with a larger cinematic final refrain.",
  },
];

document.body.classList.add("is-paused");

function formatTime(seconds) {
  if (!Number.isFinite(seconds)) return "0:00";
  const minutes = Math.floor(seconds / 60);
  const remaining = Math.floor(seconds % 60).toString().padStart(2, "0");
  return `${minutes}:${remaining}`;
}

function syncProgress() {
  seek.value = audio.duration ? (audio.currentTime / audio.duration) * 100 : 0;
  currentTime.textContent = formatTime(audio.currentTime);
  highlightSection();
}

function highlightSection() {
  const current = audio.currentTime;
  let active = cards[0];
  for (const card of cards) {
    if (current >= Number(card.dataset.start)) active = card;
  }

  cards.forEach((card) => card.classList.toggle("active", card === active));
  tabs.forEach((tab) => {
    tab.classList.toggle("active", Number(tab.dataset.jump) === Number(active.dataset.start));
  });
}

function jumpTo(seconds) {
  audio.currentTime = Math.max(0, Math.min(seconds, audio.duration || seconds));
  syncProgress();
  audio.play();
}

function buildPrompt(theme) {
  const style = theme || "cinematic pop duet";
  return `Create a complete song using the displayed lyrics exactly. Style/theme: ${style}. Use two distinct vocalists, emotional call-and-response, piano-led verses, warm strings, ambient pads, restrained drums at 72 BPM, and a swelling final chorus. Preserve the lyric sections and make the whole song feel hopeful, intimate, and expansive.`;
}

function collectDisplayedLyrics() {
  return cards
    .map((card) => {
      const section = card.querySelector(".card-top span")?.textContent?.trim() || "Section";
      const text = card.querySelector("p")?.innerText?.trim() || "";
      return `[${section}]\n${text}`;
    })
    .join("\n\n");
}

function setAgentState(activeId) {
  agentCards.forEach((card) => {
    const isActive = card.dataset.agent === activeId;
    card.classList.toggle("active", isActive);
    card.classList.toggle("dancing", isActive);
    if (isActive) card.classList.add("done");
  });
}

function stopAgentDance() {
  agentCards.forEach((card) => card.classList.remove("dancing"));
}

async function runAgents() {
  const theme = themeInput.value.trim() || "cinematic pop duet";
  runAgentsBtn.disabled = true;
  runAgentsBtn.textContent = "Running";

  for (const agent of agentOutputs) {
    setAgentState(agent.id);
    document.querySelector(agent.target).textContent = "Thinking through the theme...";
    await new Promise((resolve) => setTimeout(resolve, 420));
    document.querySelector(agent.target).textContent = agent.line(theme);
  }

  finalPrompt.textContent = buildPrompt(theme);
  agentCards.forEach((card) => card.classList.remove("active"));
  agentCards.forEach((card) => card.classList.add("dancing"));
  setTimeout(stopAgentDance, 1600);
  runAgentsBtn.disabled = false;
  runAgentsBtn.textContent = "Run Agents";
}

async function generateSongFromPython() {
  const theme = themeInput.value.trim() || "cinematic pop duet";
  const displayedLyrics = collectDisplayedLyrics();
  await runAgents();

  generateSongBtn.disabled = true;
  generateSongBtn.textContent = "Generating";
  generationStatus.textContent = "Python server is calling ElevenLabs Music API. This can take a little while.";

  try {
    const response = await fetch("/api/generate-song", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        prompt: `${buildPrompt(theme)}\n\nUse these exact displayed lyrics:\n\n${displayedLyrics}`,
        seconds: 60,
      }),
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || "Generation failed.");
    }

    audio.src = payload.audioUrl;
    audio.load();
    generationStatus.textContent = `Generated ${payload.fileName}. Loaded into the player.`;
  } catch (error) {
    generationStatus.textContent = `Generation failed: ${error.message}`;
  } finally {
    generateSongBtn.disabled = false;
    generateSongBtn.textContent = "Generate Song";
  }
}

playBtn.addEventListener("click", () => {
  if (audio.paused) {
    audio.play();
  } else {
    audio.pause();
  }
});

backBtn.addEventListener("click", () => {
  audio.currentTime = Math.max(0, audio.currentTime - 10);
});

forwardBtn.addEventListener("click", () => {
  audio.currentTime = Math.min(audio.duration || audio.currentTime + 10, audio.currentTime + 10);
});

seek.addEventListener("input", () => {
  if (!audio.duration) return;
  audio.currentTime = (Number(seek.value) / 100) * audio.duration;
});

document.querySelectorAll("[data-jump]").forEach((button) => {
  button.addEventListener("click", () => jumpTo(Number(button.dataset.jump)));
});

themeForm.addEventListener("submit", (event) => {
  event.preventDefault();
  runAgents();
});

runAgentsBtn.addEventListener("click", runAgents);
generateSongBtn.addEventListener("click", generateSongFromPython);

copyPromptBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(finalPrompt.textContent.trim());
    copyPromptBtn.textContent = "Copied";
  } catch {
    copyPromptBtn.textContent = "Select Text";
  }
  setTimeout(() => {
    copyPromptBtn.textContent = "Copy";
  }, 1200);
});

audio.addEventListener("loadedmetadata", () => {
  duration.textContent = formatTime(audio.duration);
  lengthLabel.textContent = formatTime(audio.duration);
  syncProgress();
});

audio.addEventListener("timeupdate", syncProgress);

audio.addEventListener("play", () => {
  playIcon.textContent = "Pause";
  playBtn.setAttribute("aria-label", "Pause");
  document.body.classList.remove("is-paused");
  agentCards.forEach((card) => card.classList.add("dancing"));
});

audio.addEventListener("pause", () => {
  playIcon.textContent = "Play";
  playBtn.setAttribute("aria-label", "Play");
  document.body.classList.add("is-paused");
  stopAgentDance();
});

audio.addEventListener("ended", () => {
  audio.currentTime = 0;
  stopAgentDance();
  syncProgress();
});
