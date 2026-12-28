/* ===================================================================
   Campus Safety - JavaScript
   Handles the SOS button, the student history, and the security
   dashboard. The code checks which page it is on before running,
   so the same file works for both dashboards.
   =================================================================== */

// ----- Small helper to show a short message at the bottom ("toast") -----
function showToast(message, type) {
  let toast = document.getElementById("toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "toast";
    toast.className = "toast";
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.className = "toast show " + (type || "");
  setTimeout(function () {
    toast.className = "toast " + (type || "");
  }, 3000);
}

// ----- Turn a status word into a coloured pill -----
function statusPill(status) {
  return '<span class="pill ' + status + '">' + status + "</span>";
}


/* ===================================================================
   STUDENT DASHBOARD
   =================================================================== */
var selectedLocation = null;

function initStudent() {
  // Let the student pick a campus location by clicking a point.
  var points = document.querySelectorAll(".map-point");
  points.forEach(function (point) {
    point.addEventListener("click", function () {
      points.forEach(function (p) { p.classList.remove("selected"); });
      point.classList.add("selected");
      selectedLocation = point.dataset.name;
      document.getElementById("selected-location").textContent =
        "Selected location: " + selectedLocation;
    });
  });

  // SOS button click.
  var sosBtn = document.getElementById("sos-btn");
  if (sosBtn) {
    sosBtn.addEventListener("click", sendSOS);
  }

  loadMyAlerts(); // show history on load
}

function sendSOS() {
  if (!selectedLocation) {
    showToast("Please select your campus location first.", "err");
    return;
  }

  var ok = confirm(
    "Send an emergency SOS alert from: " + selectedLocation + " ?"
  );
  if (!ok) return;

  fetch("/api/sos", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ location: selectedLocation }),
  })
    .then(function (r) { return r.json(); })
    .then(function (data) {
      if (data.ok) {
        showToast("🚨 " + data.message, "ok");
        loadMyAlerts();
      } else {
        showToast(data.message || "Could not send alert.", "err");
      }
    })
    .catch(function () {
      showToast("Network error. Please try again.", "err");
    });
}

function cancelAlert(id) {
  if (!confirm("Cancel this alert? Use this only for accidental alerts.")) return;

  fetch("/api/cancel/" + id, { method: "POST" })
    .then(function (r) { return r.json(); })
    .then(function (data) {
      showToast(data.message, data.ok ? "ok" : "err");
      loadMyAlerts();
    });
}

function loadMyAlerts() {
  fetch("/api/my_alerts")
    .then(function (r) { return r.json(); })
    .then(function (alerts) {
      var body = document.getElementById("my-alerts-body");
      if (!body) return;

      if (alerts.length === 0) {
        body.innerHTML =
          '<tr><td colspan="4" class="empty">No alerts yet. Stay safe!</td></tr>';
        return;
      }

      var rows = "";
      alerts.forEach(function (a) {
        var cancelBtn =
          a.status === "active"
            ? '<button class="btn-sm btn-cancel" onclick="cancelAlert(' +
              a.id +
              ')">Cancel</button>'
            : "—";
        rows +=
          "<tr>" +
          "<td>" + a.created_at + "</td>" +
          "<td>" + a.location + "</td>" +
          "<td>" + statusPill(a.status) + "</td>" +
          "<td>" + cancelBtn + "</td>" +
          "</tr>";
      });
      body.innerHTML = rows;
    });
}


/* ===================================================================
   SECURITY DASHBOARD
   =================================================================== */
function initSecurity() {
  loadAlerts();
  // Refresh automatically every 5 seconds so new alerts appear on their own.
  setInterval(loadAlerts, 5000);
}

function acknowledgeAlert(id) {
  fetch("/api/acknowledge/" + id, { method: "POST" })
    .then(function (r) { return r.json(); })
    .then(function (data) {
      showToast(data.message, data.ok ? "ok" : "err");
      loadAlerts();
    });
}

function resolveAlert(id) {
  fetch("/api/resolve/" + id, { method: "POST" })
    .then(function (r) { return r.json(); })
    .then(function (data) {
      showToast(data.message, data.ok ? "ok" : "err");
      loadAlerts();
    });
}

function loadAlerts() {
  fetch("/api/alerts")
    .then(function (r) { return r.json(); })
    .then(function (alerts) {
      var body = document.getElementById("alerts-body");
      if (!body) return;

      // Update the counters at the top.
      var counts = { active: 0, acknowledged: 0, resolved: 0 };
      alerts.forEach(function (a) {
        if (counts[a.status] !== undefined) counts[a.status]++;
      });
      setText("stat-active", counts.active);
      setText("stat-ack", counts.acknowledged);
      setText("stat-resolved", counts.resolved);
      setText("stat-total", alerts.length);

      if (alerts.length === 0) {
        body.innerHTML =
          '<tr><td colspan="7" class="empty">No alerts received yet.</td></tr>';
        return;
      }

      var rows = "";
      alerts.forEach(function (a) {
        var actions = "";
        if (a.status === "active") {
          actions =
            '<button class="btn-sm btn-ack" onclick="acknowledgeAlert(' + a.id + ')">Acknowledge</button>' +
            '<button class="btn-sm btn-res" onclick="resolveAlert(' + a.id + ')">Resolve</button>';
        } else if (a.status === "acknowledged") {
          actions =
            '<button class="btn-sm btn-res" onclick="resolveAlert(' + a.id + ')">Resolve</button>';
        } else {
          actions = "—";
        }

        rows +=
          "<tr>" +
          "<td>#" + a.id + "</td>" +
          "<td>" + a.student_name + "<br><small>" + a.student_user + "</small></td>" +
          "<td>" + a.location +
            "<br><small>(" + a.latitude + ", " + a.longitude + ")</small></td>" +
          "<td>" + a.created_at + "</td>" +
          "<td>" + statusPill(a.status) + "</td>" +
          "<td>" + actions + "</td>" +
          "</tr>";
      });
      body.innerHTML = rows;
    });
}

function setText(id, value) {
  var el = document.getElementById(id);
  if (el) el.textContent = value;
}


/* ===================================================================
   Decide which page we are on and start the right code.
   =================================================================== */
document.addEventListener("DOMContentLoaded", function () {
  if (document.body.dataset.page === "student") initStudent();
  if (document.body.dataset.page === "security") initSecurity();
});
