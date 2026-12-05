const API = "http://127.0.0.1:8000";
let allIssues = [];

function openImage(src) {
  document.getElementById("img-modal-src").src = src;
  document.getElementById("img-modal").style.display = "flex";
}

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
  const current = select.value;
  const wards = [...new Set(allIssues.map(i => i.ward))].sort((a, b) => a - b);
  select.innerHTML = `<option value="all">All Wards</option>` +
    wards.map(w => `<option value="${w}">Ward ${w}</option>`).join("");
  if (current) select.value = current;
}

function updateStats() {
  const stats = document.querySelectorAll(".gov-stat h2");
  const pending = allIssues.filter(i => i.status === "Pending" || i.status === "Disputed").length;
  const resolved = allIssues.filter(i => i.status === "Resolved" || i.status === "Pending Resolved").length;

  stats[0].textContent = allIssues.length;
  stats[1].textContent = pending;
  stats[2].textContent = resolved;
  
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
      <td>
        <div style="display:flex;align-items:center;gap:10px;">
          ${i.image_url ? `<img src="${API}${i.image_url}" onclick="openImage('${API}${i.image_url}')" style="width:42px;height:42px;object-fit:cover;border-radius:6px;cursor:zoom-in;flex-shrink:0;" alt="Issue photo">` : ""}
          <span>${i.title}</span>
        </div>
      </td> 
      <td>Ward ${i.ward}</td>
      <td>${i.category}</td>
      <td>
        ${i.status === "Resolved"
          ? `<span class="gov-status resolved">Verified Resolved</span>`
          : `<select onchange="updateStatus(${i.id}, this.value)">
               <option value="Pending" ${i.status === "Pending" || i.status === "Disputed" ? "selected" : ""}>Pending</option>
               <option value="Pending Resolved" ${i.status === "Pending Resolved" ? "selected" : ""}>Resolved (Awaiting Check)</option>
             </select>`
        }
      </td>
      <td>${i.dept || "General"}</td>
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