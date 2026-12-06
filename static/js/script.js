const modal = document.getElementById("taskModal");
const form = document.getElementById("taskForm");
const openButtons = [document.getElementById("openCreate"), document.getElementById("emptyCreate")].filter(Boolean);
const closeButtons = [document.getElementById("closeModal"), document.getElementById("cancelModal")];

function openModal() {
  form.action = "/tasks";
  form.reset();
  document.getElementById("modalTitle").textContent = "Create a task";
  document.getElementById("saveTask").textContent = "Save task";
  modal.classList.add("show");
  document.getElementById("taskTitle").focus();
}
function closeModal() { modal.classList.remove("show"); }
openButtons.forEach(button => button.addEventListener("click", openModal));
closeButtons.forEach(button => button.addEventListener("click", closeModal));
modal.addEventListener("click", event => { if (event.target === modal) closeModal(); });
document.addEventListener("keydown", event => { if (event.key === "Escape") closeModal(); });

document.querySelectorAll(".edit-task").forEach(button => {
  button.addEventListener("click", () => {
    form.action = `/tasks/${button.dataset.id}/update`;
    document.getElementById("modalTitle").textContent = "Edit task";
    document.getElementById("saveTask").textContent = "Update task";
    document.getElementById("taskTitle").value = button.dataset.title;
    document.getElementById("taskDescription").value = button.dataset.description;
    document.getElementById("taskPriority").value = button.dataset.priority;
    document.getElementById("taskStatus").value = button.dataset.status;
    document.getElementById("taskDate").value = button.dataset.date;
    modal.classList.add("show");
  });
});

const search = document.getElementById("search");
const priorityFilter = document.getElementById("priorityFilter");
let statusFilter = "all";
function filterTasks() {
  const term = search.value.trim().toLowerCase();
  let visible = 0;
  document.querySelectorAll(".task-card").forEach(card => {
    const matchesText = card.dataset.search.includes(term);
    const matchesPriority = priorityFilter.value === "all" || card.dataset.priority === priorityFilter.value;
    const matchesStatus = statusFilter === "all" || card.dataset.status === statusFilter;
    const show = matchesText && matchesPriority && matchesStatus;
    card.classList.toggle("hidden", !show);
    if (show) visible++;
  });
  const noResults = document.getElementById("noResults");
  if (noResults) noResults.classList.toggle("hidden", visible !== 0);
}
search.addEventListener("input", filterTasks);
priorityFilter.addEventListener("change", filterTasks);
document.querySelectorAll(".filter-link").forEach(button => {
  button.addEventListener("click", () => {
    statusFilter = button.dataset.filter;
    document.querySelectorAll(".filter-link").forEach(item => item.classList.remove("active"));
    button.classList.add("active");
    filterTasks();
    document.getElementById("sidebar").classList.remove("open");
  });
});
document.getElementById("mobileMenu").addEventListener("click", () => {
  document.getElementById("sidebar").classList.toggle("open");
});
document.getElementById("today").textContent = new Date().toLocaleDateString("en-IN", {
  weekday: "short", day: "numeric", month: "short", year: "numeric"
});
