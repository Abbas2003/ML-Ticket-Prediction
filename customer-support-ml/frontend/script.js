const API_BASE = "http://127.0.0.1:8000";

const predictForm = document.getElementById("predictForm");
const subjectInput = document.getElementById("subject");
const descriptionInput = document.getElementById("description");
const predictionResult = document.getElementById("predictionResult");
const ticketsTableBody = document.getElementById("ticketsTableBody");

async function fetchTickets() {
  try {
    const response = await fetch(`${API_BASE}/tickets`);
    if (!response.ok) {
      throw new Error("Failed to fetch ticket history.");
    }

    const tickets = await response.json();
    renderTickets(tickets);
  } catch (error) {
    ticketsTableBody.innerHTML = `<tr><td colspan="5">${error.message}</td></tr>`;
  }
}

function renderTickets(tickets) {
  if (!tickets.length) {
    ticketsTableBody.innerHTML = '<tr><td colspan="5">No tickets saved yet.</td></tr>';
    return;
  }

  const sortedTickets = [...tickets].sort((a, b) => (a.id ?? 0) - (b.id ?? 0));

  ticketsTableBody.innerHTML = sortedTickets
    .map(
      (ticket) => `
      <tr>
        <td>${ticket.id}</td>
        <td>${escapeHtml(ticket.subject)}</td>
        <td>${escapeHtml(ticket.description)}</td>
        <td>${escapeHtml(ticket.predicted_type)}</td>
        <td>${escapeHtml(ticket.created_at)}</td>
      </tr>
    `
    )
    .join("");
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.innerText = text ?? "";
  return div.innerHTML;
}

async function predictAndSaveTicket(subject, description) {
  const predictResponse = await fetch(`${API_BASE}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ subject, description }),
  });

  if (!predictResponse.ok) {
    const errorData = await predictResponse.json().catch(() => ({}));
    throw new Error(errorData.detail || "Prediction failed.");
  }

  const predictionData = await predictResponse.json();
  const predictedType = predictionData.predicted_ticket_type;

  const saveResponse = await fetch(`${API_BASE}/tickets`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      subject,
      description,
      predicted_type: predictedType,
    }),
  });

  if (!saveResponse.ok) {
    throw new Error("Prediction worked, but saving ticket failed.");
  }

  return predictedType;
}

predictForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const subject = subjectInput.value.trim();
  const description = descriptionInput.value.trim();

  if (!subject || !description) {
    predictionResult.classList.remove("hidden");
    predictionResult.innerText = "Please fill in both subject and description.";
    return;
  }

  predictionResult.classList.remove("hidden");
  predictionResult.innerText = "Predicting...";

  try {
    const predictedType = await predictAndSaveTicket(subject, description);
    predictionResult.innerText = `Predicted Ticket Type: ${predictedType}`;
    subjectInput.value = "";
    descriptionInput.value = "";
    await fetchTickets();
  } catch (error) {
    predictionResult.innerText = error.message;
  }
});

fetchTickets();
