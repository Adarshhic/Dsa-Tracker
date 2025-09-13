const form = document.getElementById("problem-form");
const tableBody = document.querySelector("#problem-table tbody");
const progressBar = document.getElementById("progress-bar");
const progressText = document.getElementById("progress-text");
const searchInput = document.getElementById("search");
const filterTopic = document.getElementById("filter-topic");
const filterDifficulty = document.getElementById("filter-difficulty");

const dailyGoalInput = document.getElementById("daily-goal");
const dailyCircle = document.getElementById("daily-circle");
const dailyText = document.getElementById("daily-text");
const goalStatus = document.getElementById("goal-status");

let problems = JSON.parse(localStorage.getItem("problems")) || [];

// --- Daily Goal Tracking ---
let today = new Date().toISOString().split("T")[0];
let dailyData = JSON.parse(localStorage.getItem("dailyData")) || { date: today, solved: 0 };

// Reset if new day
if (dailyData.date !== today) {
  dailyData = { date: today, solved: 0 };
}

// Update daily goal progress
function updateDailyProgress() {
  const goal = parseInt(dailyGoalInput.value) || 5;
  let percent = Math.min((dailyData.solved / goal) * 100, 100);
  
  dailyCircle.style.background = `conic-gradient(#28a745 ${percent * 3.6}deg, #ddd 0deg)`;
  dailyText.textContent = `${Math.round(percent)}%`;
  goalStatus.textContent = `${dailyData.solved} / ${goal} solved today`;

  localStorage.setItem("dailyData", JSON.stringify(dailyData));
}

// Render problems
function render() {
  tableBody.innerHTML = "";
  let solved = 0;
  let topics = new Set();

  problems.forEach((p, index) => {
    if (p.status === "Done") solved++;
    topics.add(p.topic);

    // Apply filters
    if (
      (filterTopic.value && p.topic !== filterTopic.value) ||
      (filterDifficulty.value && p.difficulty !== filterDifficulty.value) ||
      (searchInput.value && !p.name.toLowerCase().includes(searchInput.value.toLowerCase()))
    ) {
      return;
    }

    const row = document.createElement("tr");
    row.innerHTML = `
      <td><a href="${p.link}" target="_blank">${p.name}</a></td>
      <td>${p.topic}</td>
      <td>${p.difficulty}</td>
      <td>
        <span class="status-badge ${
          p.status === "Not Started"
            ? "status-notstarted"
            : p.status === "In Progress"
            ? "status-inprogress"
            : "status-done"
        }">
          ${p.status}
        </span>
        <select onchange="updateStatus(${index}, this.value)">
          <option ${p.status==="Not Started"?"selected":""}>Not Started</option>
          <option ${p.status==="In Progress"?"selected":""}>In Progress</option>
          <option ${p.status==="Done"?"selected":""}>Done</option>
        </select>
      </td>
      <td><button onclick="deleteProblem(${index})">❌</button></td>
    `;
    tableBody.appendChild(row);
  });

  // Progress bar update
  let percent = problems.length ? (solved / problems.length) * 100 : 0;
  progressBar.style.width = percent + "%";
  progressText.textContent = `Solved ${solved} / ${problems.length}`;

  // Update topic dropdown dynamically
  filterTopic.innerHTML = `<option value="">All Topics</option>`;
  topics.forEach(t => {
    const opt = document.createElement("option");
    opt.value = t;
    opt.textContent = t;
    if (filterTopic.value === t) opt.selected = true;
    filterTopic.appendChild(opt);
  });

  localStorage.setItem("problems", JSON.stringify(problems));
}

// Add problem
form.addEventListener("submit", (e) => {
  e.preventDefault();
  const name = document.getElementById("name").value;
  const topic = document.getElementById("topic").value;
  const link = document.getElementById("link").value;
  const difficulty = document.getElementById("difficulty").value;

  problems.push({ name, topic, link, difficulty, status: "Not Started" });
  form.reset();
  render();
});

// Update status
function updateStatus(index, status) {
  // Daily progress tracking
  if (problems[index].status !== "Done" && status === "Done") {
    dailyData.solved++;
  }
  if (problems[index].status === "Done" && status !== "Done") {
    dailyData.solved = Math.max(0, dailyData.solved - 1);
  }

  problems[index].status = status;
  render();
  updateDailyProgress();
}

// Delete problem
function deleteProblem(index) {
  if (problems[index].status === "Done") {
    dailyData.solved = Math.max(0, dailyData.solved - 1);
  }
  problems.splice(index, 1);
  render();
  updateDailyProgress();
}

// Filters
searchInput.addEventListener("input", render);
filterTopic.addEventListener("change", render);
filterDifficulty.addEventListener("change", render);

// Daily goal input change
dailyGoalInput.addEventListener("change", updateDailyProgress);

// Initial render
render();
updateDailyProgress();
