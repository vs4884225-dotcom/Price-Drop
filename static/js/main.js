/* PriceDrop — front-end interactions */
(function () {
  "use strict";

  /* Mobile navigation ------------------------------------------------- */
  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", function () {
      links.classList.toggle("open");
      const open = links.classList.contains("open");
      toggle.innerHTML = open ? '<i class="fa-solid fa-xmark"></i>' : '<i class="fa-solid fa-bars"></i>';
    });
  }

  /* Auto-dismiss toast messages --------------------------------------- */
  document.querySelectorAll(".toast").forEach(function (toast) {
    const close = toast.querySelector("button");
    if (close) close.addEventListener("click", () => toast.remove());
    setTimeout(function () {
      toast.style.transition = "opacity .4s ease, transform .4s ease";
      toast.style.opacity = "0";
      toast.style.transform = "translateX(24px)";
      setTimeout(() => toast.remove(), 400);
    }, 5000);
  });

  /* Highlight the active navigation link ------------------------------ */
  const path = window.location.pathname;
  document.querySelectorAll(".nav-links a").forEach(function (link) {
    const href = link.getAttribute("href");
    if (href === path || (href !== "/" && path.startsWith(href))) link.classList.add("active");
  });

  /* Submit quantity changes without a separate button ------------------ */
  document.querySelectorAll("[data-autosubmit]").forEach(function (input) {
    input.addEventListener("change", () => input.closest("form").submit());
  });

  /* Confirm destructive actions --------------------------------------- */
  document.querySelectorAll("[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  /* Keep filter selects in sync with the listing form ------------------ */
  document.querySelectorAll("[data-filter-form] select").forEach(function (select) {
    select.addEventListener("change", () => select.closest("form").submit());
  });

  /* Price-history / dashboard charts ----------------------------------- */
  function drawCharts() {
    if (typeof Chart === "undefined") return;

    Chart.defaults.font.family = "'Plus Jakarta Sans', system-ui, sans-serif";
    Chart.defaults.color = "#5a6a85";

    document.querySelectorAll("canvas[data-chart]").forEach(function (canvas) {
      let labels = [];
      let values = [];
      try {
        labels = JSON.parse(canvas.dataset.labels || "[]");
        values = JSON.parse(canvas.dataset.values || "[]");
      } catch (err) {
        return;
      }
      if (!values.length) return;

      const type = canvas.dataset.chart;
      const context = canvas.getContext("2d");
      let background = "rgba(29, 78, 216, .14)";

      if (type === "line") {
        const gradient = context.createLinearGradient(0, 0, 0, canvas.height || 300);
        gradient.addColorStop(0, "rgba(29, 78, 216, .28)");
        gradient.addColorStop(1, "rgba(29, 78, 216, 0)");
        background = gradient;
      }

      new Chart(context, {
        type: type === "line" ? "line" : "bar",
        data: {
          labels: labels,
          datasets: [{
            label: canvas.dataset.label || "Lowest price (₹)",
            data: values,
            borderColor: "#1d4ed8",
            backgroundColor: type === "line" ? background : "#1d4ed8",
            borderWidth: type === "line" ? 3 : 0,
            fill: type === "line",
            tension: 0.35,
            pointRadius: type === "line" ? 3 : 0,
            pointHoverRadius: 6,
            pointBackgroundColor: "#fff",
            pointBorderWidth: 2,
            borderRadius: type === "line" ? 0 : 8,
            maxBarThickness: 44
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: { mode: "index", intersect: false },
          plugins: {
            legend: { display: false },
            tooltip: {
              backgroundColor: "#0a1733",
              padding: 12,
              cornerRadius: 10,
              titleFont: { weight: "700" },
              callbacks: {
                label: (item) => "  ₹" + Number(item.parsed.y).toLocaleString("en-IN")
              }
            }
          },
          scales: {
            x: { grid: { display: false }, ticks: { maxRotation: 0, autoSkipPadding: 14 } },
            y: {
              grid: { color: "rgba(20, 33, 61, .07)" },
              ticks: { callback: (value) => "₹" + Number(value).toLocaleString("en-IN") }
            }
          }
        }
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", drawCharts);
  } else {
    drawCharts();
  }
})();
