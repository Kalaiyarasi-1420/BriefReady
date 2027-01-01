const API_URL = "https://briefready-backend-ui36.onrender.com";
const analyzeBtn = document.getElementById("analyze-btn");
const statusBox = document.getElementById("status");
const resultsBox = document.getElementById("results");
const questionsBox = document.getElementById("questions");
const warningsBox = document.getElementById("warnings");
let answers = {};
const edits = {};

async function analyze() {
  const text = inputBox.value.trim();
  if (text.length === 0 || text.length > 5000) {
    statusBox.textContent = "Please enter 1 to 5000 characters.";
    return;
  }
  statusBox.textContent = "Analyzing... first time can take a minute.";
  analyzeBtn.disabled = true;
  try {
    const response = await fetch(API_URL + "/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text, answers: answers })
    });
    const data = await response.json();
    if (!response.ok) {
      statusBox.textContent = data.error || "Something went wrong.";
      return;
    }
    render(data);
    statusBox.textContent = data.items.every(i => i.status === "missing")
      ? "I couldn't find project details. Try naming a website, app, pages or deadline."
      : "";
  } catch (error) {
    statusBox.textContent = "Could not reach the server.";
  } finally {
    analyzeBtn.disabled = false;
  }
}

function clearResults() {
  resultsBox.textContent = "";
  questionsBox.textContent = "";
  warningsBox.textContent = "";
}

function render(data) {
  clearResults();
  if (data.items.every(i => i.status === "missing")) {
    return;
  }
  for (const item of data.items) {
    const line = document.createElement("p");
    const key = item.topic + "|" + item.value;
    const who = item.source === "client_answer" ? "Client answered" : "Client said";
    line.className = "item " + item.status;
    line.textContent = item.topic + " - " + item.status + " - " + (item.value || "To be confirmed");
    if (item.quote) {
      line.textContent += " (" + who + ': "' + item.quote + '")';
    }
    if (edits[key]) line.textContent = edits[key];
    line.contentEditable = "true";
    line.addEventListener("input", function () {
      edits[key] = line.textContent;
    });
    line.addEventListener("dblclick", function () {
      const start = item.quote ? inputBox.value.indexOf(item.quote) : -1;
      if (start !== -1) {
        inputBox.focus();
        inputBox.setSelectionRange(start, start + item.quote.length);
      }
    });
    resultsBox.appendChild(line);
  }

  const heading = document.createElement("h3");
  heading.textContent = "Checklist";
  resultsBox.appendChild(heading);
  const topics = [...new Set(data.items.filter(i => i.status !== "excluded").map(i => i.topic))];
  for (const topic of topics) {
    const open = data.items.some(i => i.topic === topic && (i.status === "unclear" || i.status === "missing"));
    const label = document.createElement("label");
    const box = document.createElement("input");
    box.type = "checkbox";
    label.append(box, " " + topic + (open ? " (To be confirmed)" : ""));
    resultsBox.appendChild(label);
  }

  questionsBox.textContent = "";
  for (const q of data.questions) {
    const p = document.createElement("p");
    p.textContent = q.question;
    p.contentEditable = "true";
    const answer = document.createElement("input");
    answer.placeholder = "Type client's answer and press Enter";
    if (q.topic === "deadline") {
      // calendar picker: only today or a later date can be chosen
      const now = new Date();
      answer.type = "date";
      answer.min = new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
      answer.style.width = "200px";
    }
    answer.value = answers[q.topic] || "";
    answer.addEventListener("change", function () {
      const value = answer.value.trim().slice(0, 500);
      // ignore half-typed or past dates
      if (answer.type === "date" && value && value < answer.min) return;
      if (value) answers[q.topic] = value;
      else delete answers[q.topic];
      analyze();
    });
    questionsBox.append(p, answer);
  }

  warningsBox.textContent = "";
  for (const w of data.warnings || []) {
    const p = document.createElement("p");
    p.textContent = w;
    warningsBox.appendChild(p);
  }
}

analyzeBtn.addEventListener("click", function () {
  answers = {};
  for (const key in edits) delete edits[key];
  clearResults();
  analyze();
});

const inputBox = document.getElementById("input");
const exampleBtn = document.getElementById("example-btn");

exampleBtn.addEventListener("click", function () {
  inputBox.value = "I need a modern website with 3 pages. Make it 5 pages quickly. We don't need login.";
});

const copyBtn = document.getElementById("copy-btn");

copyBtn.addEventListener("click", function () {
  const brief = resultsBox.innerText + "\n" + questionsBox.innerText;
  navigator.clipboard.writeText(brief);
  statusBox.textContent = "Copied!";
});
  
