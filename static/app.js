// ──────────────────────────────────
// Daily Work Management System - JS
// ──────────────────────────────────

document.addEventListener("DOMContentLoaded", function () {

  // ─── Notifications ───
  const bellBtn = document.getElementById("notifBell");
  const notifDropdown = document.getElementById("notifDropdown");
  const notifBadge = document.getElementById("notifBadge");
  const notifList = document.getElementById("notifList");

  function loadNotifications() {
    fetch("/api/notifications")
      .then(r => r.json())
      .then(data => {
        if (notifBadge) {
          notifBadge.textContent = data.unread > 99 ? "99+" : data.unread;
          notifBadge.style.display = data.unread > 0 ? "flex" : "none";
        }
        if (notifList) {
          if (data.notifications.length === 0) {
            notifList.innerHTML = '<div class="notif-empty">No notifications yet</div>';
            return;
          }
          notifList.innerHTML = data.notifications.map(n => `
            <div class="notif-item ${n.IsRead ? '' : 'unread'}" data-id="${n.NotificationID}" data-link="${n.Link || ''}">
              <div class="notif-msg">${n.Message}</div>
              <div class="notif-time">${n.CreatedAt}</div>
            </div>
          `).join("");

          document.querySelectorAll(".notif-item").forEach(el => {
            el.addEventListener("click", function () {
              const id = this.dataset.id;
              fetch("/api/notifications/read/" + id);
              this.classList.remove("unread");
              const link = this.dataset.link;
              if (link) window.location.href = link;
            });
          });
        }
      });
  }

  if (bellBtn) {
    bellBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      notifDropdown.classList.toggle("open");
      loadNotifications();
    });
    document.addEventListener("click", function (e) {
      if (!bellBtn.contains(e.target) && !notifDropdown.contains(e.target)) {
        notifDropdown.classList.remove("open");
      }
    });
  }

  // Mark all read
  const markAllRead = document.getElementById("markAllRead");
  if (markAllRead) {
    markAllRead.addEventListener("click", function () {
      fetch("/api/notifications/read-all").then(() => {
        loadNotifications();
        document.querySelectorAll(".notif-item.unread").forEach(el => el.classList.remove("unread"));
      });
    });
  }

  // Auto refresh notifications every 30s
  if (bellBtn) {
    loadNotifications();
    setInterval(loadNotifications, 30000);
  }

  // ─── User Dropdown ───
  const userBtn = document.getElementById("userBtn");
  const userDropdown = document.getElementById("userDropdown");
  if (userBtn && userDropdown) {
    userBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      userDropdown.classList.toggle("open");
    });
    document.addEventListener("click", function (e) {
      if (!userBtn.contains(e.target) && !userDropdown.contains(e.target)) {
        userDropdown.classList.remove("open");
      }
    });
  }

  // ─── Delete confirmation ───
  document.querySelectorAll(".confirm-delete").forEach(el => {
    el.addEventListener("click", function (e) {
      if (!confirm("Are you sure you want to delete this item?")) {
        e.preventDefault();
      }
    });
  });

  // ─── Comparison Chart ───
  const compareBtn = document.getElementById("compareBtn");
  if (compareBtn) {
    compareBtn.addEventListener("click", function () {
      const m1 = document.getElementById("month1").value;
      const m2 = document.getElementById("month2").value;
      const year = document.getElementById("year").value;
      const results = document.getElementById("compareResults");

      if (!m1 || !m2) { alert("Please select both months"); return; }
      if (m1 === m2) { alert("Please select two different months"); return; }

      fetch(`/api/comparison?m1=${m1}&m2=${m2}&y=${year}`)
        .then(r => r.json())
        .then(data => {
          if (data.error) { alert(data.error); return; }
          renderComparison(data, results);
        });
    });
  }

  function renderComparison(data, container) {
    const months = data.months;
    const d = data.data;
    container.style.display = "block";

    // Summary cards
    let html = `<div class="compare-cards">`;
    const labels = { tickets: "Tickets", projects: "Projects", meetings: "Meetings", renewals: "Renewals" };
    Object.keys(d).forEach(key => {
      const m1v = d[key].month1, m2v = d[key].month2;
      const diff = m2v - m1v;
      const dir = diff > 0 ? "up" : diff < 0 ? "down" : "";
      html += `
        <div class="compare-card">
          <h4>${labels[key]}</h4>
          <div style="display:flex;justify-content:center;gap:20px;margin:8px 0">
            <div><small style="color:#0b7285">${months.m1}</small><div class="val m1">${m1v}</div></div>
            <div><small style="color:#f59e0b">${months.m2}</small><div class="val m2">${m2v}</div></div>
          </div>
          ${dir ? `<div class="diff ${dir}">${diff > 0 ? '▲' : '▼'} ${Math.abs(diff)} change</div>` : '<div class="diff">No change</div>'}
        </div>
      `;
    });
    html += `</div>`;

    // Chart
    html += `<div class="card"><h3 style="margin-top:0">Monthly Comparison Chart</h3><div class="chart-container"><canvas id="compareChart"></canvas></div></div>`;

    // Company breakdown
    if (data.company_tickets && data.company_tickets.length) {
      html += `<div class="card"><h3 style="margin-top:0">Tickets by Company</h3><div class="table-wrap"><table>
        <tr><th>Company</th><th>${months.m1}</th><th>${months.m2}</th><th>Change</th></tr>`;
      data.company_tickets.forEach(r => {
        const diff = r.m2 - r.m1;
        html += `<tr><td>${r.CompanyName}</td><td>${r.m1}</td><td>${r.m2}</td>
          <td style="color:${diff > 0 ? 'var(--success)' : diff < 0 ? 'var(--danger)' : 'var(--text-muted)'}">
            ${diff > 0 ? '+' : ''}${diff}
          </td></tr>`;
      });
      html += `</table></div></div>`;
    }

    container.innerHTML = html;

    // Draw chart
    const ctx = document.getElementById("compareChart").getContext("2d");
    new Chart(ctx, {
      type: "bar",
      data: {
        labels: Object.values(labels),
        datasets: [
          {
            label: months.m1,
            data: Object.values(d).map(v => v.month1),
            backgroundColor: "rgba(11,114,133,0.7)",
            borderColor: "#0b7285",
            borderWidth: 1
          },
          {
            label: months.m2,
            data: Object.values(d).map(v => v.month2),
            backgroundColor: "rgba(245,158,11,0.7)",
            borderColor: "#f59e0b",
            borderWidth: 1
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "top" } },
        scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
      }
    });
  }

});
