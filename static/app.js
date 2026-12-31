const complaintForm = document.getElementById("complaintForm");
const complaintMessage = document.getElementById("complaintMessage");

if (complaintForm && complaintMessage) {
  complaintForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const response = await fetch("/complaint", {
        method: "POST",
        body: new FormData(complaintForm),
      });
      const data = await response.json();
      complaintMessage.textContent = data.message || "Request completed";
      complaintMessage.className = "form-message " + (response.ok ? "ok" : "err");
      if (response.ok) {
        complaintForm.reset();
        setTimeout(() => window.location.reload(), 800);
      }
    } catch {
      complaintMessage.textContent = "CivicTrack is unavailable. Try again shortly.";
      complaintMessage.className = "form-message err";
    }
  });
}