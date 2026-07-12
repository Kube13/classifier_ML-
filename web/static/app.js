const textInput = document.querySelector("#postText");
const counter = document.querySelector("#charCounter");
const validationMessage = document.querySelector("#validationMessage");
const classifyButton = document.querySelector("#classifyButton");
const loadingState = document.querySelector("#loadingState");
const results = document.querySelector("#results");
const categoryList = document.querySelector("#categoryList");
const modelVersion = document.querySelector("#modelVersion");
const maxChars = 500;
let categoryDescriptions = {};

function setError(message) {
  validationMessage.textContent = message || "";
}

function updateCounter() {
  counter.textContent = `${textInput.value.length} / ${maxChars}`;
}

function formatProbability(value) {
  return `${Math.round(value * 1000) / 10}%`;
}

function renderCategories(categories) {
  categoryList.innerHTML = "";
  categoryDescriptions = {};
  for (const item of categories) {
    categoryDescriptions[item.label] = item.description;
    const li = document.createElement("li");
    const strong = document.createElement("strong");
    strong.textContent = item.label;
    const span = document.createElement("span");
    span.textContent = `: ${item.description}`;
    li.append(strong, span);
    categoryList.append(li);
  }
}

function renderPredictions(predictions) {
  results.innerHTML = "";
  if (!predictions.length) {
    results.textContent = "No predictions returned.";
    return;
  }
  for (const prediction of predictions) {
    const card = document.createElement("article");
    card.className = "prediction";

    const top = document.createElement("div");
    top.className = "prediction-top";
    const label = document.createElement("strong");
    label.textContent = prediction.label;
    const probability = document.createElement("span");
    probability.className = "probability";
    probability.textContent = formatProbability(prediction.probability);
    top.append(label, probability);

    const track = document.createElement("div");
    track.className = "bar-track";
    track.setAttribute("aria-hidden", "true");
    const fill = document.createElement("div");
    fill.className = "bar-fill";
    fill.style.setProperty("--value", `${Math.max(0, Math.min(1, prediction.probability)) * 100}%`);
    track.append(fill);

    const description = document.createElement("p");
    description.className = "description";
    description.textContent = categoryDescriptions[prediction.label] || "No category description available.";

    card.append(top, track, description);
    results.append(card);
  }
}

async function loadMetadata() {
  try {
    const [modelResponse, categoryResponse] = await Promise.all([
      fetch("/model-info"),
      fetch("/categories"),
    ]);
    if (modelResponse.ok) {
      const modelInfo = await modelResponse.json();
      modelVersion.textContent = modelInfo.model_version || "Unavailable";
    } else {
      modelVersion.textContent = "Setup required";
    }
    if (categoryResponse.ok) {
      const categoryData = await categoryResponse.json();
      renderCategories(categoryData.categories || []);
    }
  } catch (_error) {
    modelVersion.textContent = "Setup required";
  }
}

async function classify() {
  const text = textInput.value.trim();
  results.innerHTML = "";
  if (!text) {
    setError("Enter a short English post first.");
    textInput.focus();
    return;
  }
  if (text.length > maxChars) {
    setError(`Keep the post at ${maxChars} characters or fewer.`);
    textInput.focus();
    return;
  }

  setError("");
  classifyButton.disabled = true;
  loadingState.hidden = false;
  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({text, top_k: 3}),
    });
    const body = await response.json();
    if (!response.ok) {
      const detail = body.detail;
      const message = typeof detail === "object" && detail.message
        ? detail.message
        : "The classifier is not available for this input.";
      setError(message);
      return;
    }
    modelVersion.textContent = body.model_version || "Unavailable";
    renderPredictions(body.predictions || []);
  } catch (_error) {
    setError("Could not reach the local classifier service.");
  } finally {
    classifyButton.disabled = false;
    loadingState.hidden = true;
  }
}

document.querySelectorAll("[data-example]").forEach((button) => {
  button.addEventListener("click", () => {
    textInput.value = button.dataset.example;
    updateCounter();
    setError("");
    textInput.focus();
  });
});

textInput.addEventListener("input", updateCounter);
classifyButton.addEventListener("click", classify);
textInput.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    classify();
  }
});

updateCounter();
loadMetadata();
