const API = "http://127.0.0.1:8000";
let allIssues = [];

async function loadDashboard() {
  const res = await fetch(`${API}/api/issues`);
  allIssues = await res.json();
  populateWardDropdown();
  updateStats();
  renderTable();
  loadPerformance();
}

function populateWardDropdown() {
  const select = document.getElementById("ward-filter");
  const wards = [...new Set(allIssues.map(i => i.ward))].sort((a, b) => a - b);
  select.innerHTML = `<option value="all">All Wards</option>` +
    wards.map(w => `<option value="${w}">Ward ${w}</option>`).join("");
}

function updateStats() {
  const stats = document.querySelectorAll(".gov-stat h2");
  const pending = allIssues.filter(i => i.status === "Pending").length;
  const resolved = allIssues.filter(i => i.status === "Resolved").length;
  const escalated = allIssues.filter(i => i.status === "Escalated").length;
  if (stats.length >= 4) {
    stats[0].textContent = allIssues.length;
    stats[1].textContent = pending;
    stats[2].textContent = resolved;
    stats[3].textContent = escalated;
  }
  const escCount = document.querySelector(".escalation-summary h2");
  if (escCount) escCount.textContent = escalated;
}

function renderTable() {
  const search = document.getElementById("complaint-search").value.toLowerCase();
  const statusVal = document.getElementById("status-filter").value;
  const wardVal = document.getElementById("ward-filter").value;

  const filtered = allIssues.filter(i => {
    const matchSearch = !search || i.title.toLowerCase().includes(search) || `#ns${i.id}`.includes(search);
    const matchStatus = statusVal === "all" || i.status === statusVal;
    const matchWard = wardVal === "all" || String(i.ward) === wardVal;
    return matchSearch && matchStatus && matchWard;
  });

  const tbody = document.getElementById("complaint-table");
  const emptyMsg = document.getElementById("empty-message");

  if (!filtered.length) {
    tbody.innerHTML = "";
    emptyMsg.hidden = false;
    return;
  }
  emptyMsg.hidden = true;

  tbody.innerHTML = filtered.map(i => `
    <tr>
      <td>#NS${i.id}</td>
      <td>${i.title}</td>
      <td>Ward ${i.ward}</td>
      <td>${i.category}</td>
      <td>
        <select onchange="updateStatus(${i.id}, this.value)">
          ${["Pending", "In Progress", "Resolved", "Escalated"].map(s =>
            `<option value="${s}" ${i.status === s ? "selected" : ""}>${s}</option>`
          ).join("")}
        </select>
      </td>
      <td>${i.status === "Escalated" ? "High" : "Normal"}</td>
    </tr>
  `).join("");
}

async function updateStatus(id, newStatus) {
  await fetch(`${API}/api/issues/${id}/status?status=${encodeURIComponent(newStatus)}`, {
    method: "PATCH",
  });
  await loadDashboard();
}

async function loadPerformance() {
  const res = await fetch(`${API}/api/wards/scores`);
  const wards = await res.json();
  const grid = document.querySelector(".performance-grid");
  if (!grid || !wards.length) return;
  grid.innerHTML = wards.map(w => `
    <div class="performance-item">
      <span>Ward ${w.ward}</span>
      <strong>${w.score}%</strong>
      <div class="performance-bar"><div style="width:${w.score}%"></div></div>
    </div>
  `).join("");
}

document.getElementById("complaint-search").addEventListener("input", renderTable);
document.getElementById("status-filter").addEventListener("change", renderTable);
document.getElementById("ward-filter").addEventListener("change", renderTable);

loadDashboard();