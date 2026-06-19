const API_BASE = "http://127.0.0.1:8000";

function buildChart(canvasId, title, labels, values, color) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: title,
          data: values,
          backgroundColor: color,
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: {
          display: false,
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            precision: 0,
          },
        },
      },
    },
  });
}

async function loadAnalytics() {
  try {
    const response = await fetch(`${API_BASE}/analytics`);
    if (!response.ok) {
      throw new Error("Failed to load analytics data.");
    }

    const data = await response.json();

    buildChart(
      "ticketTypeChart",
      "Ticket Type",
      Object.keys(data.ticket_type),
      Object.values(data.ticket_type),
      "rgba(217, 108, 63, 0.75)"
    );

    buildChart(
      "priorityChart",
      "Priority",
      Object.keys(data.priority),
      Object.values(data.priority),
      "rgba(35, 122, 99, 0.75)"
    );

    buildChart(
      "statusChart",
      "Status",
      Object.keys(data.status),
      Object.values(data.status),
      "rgba(31, 41, 51, 0.75)"
    );
  } catch (error) {
    alert(error.message);
  }
}

loadAnalytics();
