const API_URL = "https://briefready-backend-ui36.onrender.com";
const analyzeBtn = document.getElementById("analyze-btn");
const statusBox = document.getElementById("status");
const resultsBox = document.getElementById("results");
const questionsBox = document.getElementById("questions");
const warningsBox = document.getElementById("warnings");
const dummyData = {
  items: [
    { topic: "pages", status: "confirmed", value: "5 pages", quote: "5 pages" },
    { topic: "deadline", status: "missing", value: null, quote: null }
  ],
    questions: [ { topic: "deadline", question: "When do you need it?" } ],
    warnings: ["Test warning: please check the page count"]
};

analyzeBtn.addEventListener("click", async function () {
      const text = inputBox.value.trim();

  if (text.length === 0 || text.length > 5000) {
    statusBox.textContent = "Please enter 1 to 5000 characters.";
    return;
  }
  statusBox.textContent = "Analyzing...";
  let data = dummyData;
    if (API_URL) {
    try {
      const response = await fetch(API_URL + "/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text })
      });
      data = await response.json();
      if (!response.ok) {
        statusBox.textContent = data.error || "Something went wrong.";
        return;
      }
    } catch (error) {
      statusBox.textContent = "Could not reach the server.";
      return;
    }
  }
    resultsBox.textContent = "";
      for (const item of data.items) {
    const line = document.createElement("p");
    line.className = "item " + item.status;
    line.dataset.topic = item.topic;
    line.textContent = item.topic + " - " + item.status + " - " + (item.value || "To be confirmed");
    if (item.quote) {
        line.textContent += ' (Client said: "' + item.quote + '")';
        }
        line.contentEditable = "true";
      line.addEventListener("dblclick", function () {
  const start = inputBox.value.indexOf(item.quote);
  if (item.quote && start !== -1) {
    inputBox.focus();
    inputBox.setSelectionRange(start, start + item.quote.length);
  }
});  
    resultsBox.appendChild(line);
  }
  const heading = document.createElement("h3");
heading.textContent = "Checklist";
resultsBox.appendChild(heading);

for (const item of data.items) {
  const label = document.createElement("label");
  const box = document.createElement("input");
  box.type = "checkbox";
  label.append(box, " " + item.topic);
  resultsBox.appendChild(label);
}
    questionsBox.textContent = "";
  for (const q of data.questions) {
    const p = document.createElement("p");
    p.textContent = q.question;
    p.contentEditable = "true";
    questionsBox.appendChild(p);
    const answer = document.createElement("input");
answer.placeholder = "Type client's answer and press Enter";
answer.addEventListener("change", function () {
  const card = resultsBox.querySelector('[data-topic="' + q.topic + '"]');
  if (card && answer.value.trim()) {
    card.className = "item confirmed";
    card.textContent = q.topic + " - confirmed - " + answer.value;
  }
});
questionsBox.appendChild(answer);
  }
    warningsBox.textContent = "";
  for (const w of data.warnings || []) {
    const p = document.createElement("p");
    p.textContent = w;
    warningsBox.appendChild(p);
  }
  statusBox.textContent = "";
});

const inputBox = document.getElementById("input");
const exampleBtn = document.getElementById("example-btn");

exampleBtn.addEventListener("click", function () {
  inputBox.value = "I need a website with 5 pages.";
});

const copyBtn = document.getElementById("copy-btn");

copyBtn.addEventListener("click", function () {
  const brief = resultsBox.innerText + "\n" + questionsBox.innerText;
  navigator.clipboard.writeText(brief);
  statusBox.textContent = "Copied!";
});
