const API_BASE = "yagnesh-portfolio-backend.onrender.com/";
// const API_BASE = "http://127.0.0.1:8000/";
const api = axios.create({ baseURL: API_BASE, headers: { "Content-Type": "application/json" } });

const el = (id) => document.getElementById(id);
el("year").textContent = new Date().getFullYear();

el("themeToggle").addEventListener("click", () => document.body.classList.toggle("light"));
el("menuToggle").addEventListener("click", () => el("navLinks").classList.toggle("open"));
document.querySelectorAll("#navLinks a").forEach(a => a.addEventListener("click", () => el("navLinks").classList.remove("open")));

function safeLink(url) { return url || "#"; }
function renderSkills(skills) {
  const groups = {};
  skills.forEach(s => (groups[s.category] ||= []).push(s.name));
  el("skillsGrid").innerHTML = Object.entries(groups).map(([category, names]) =>
    `<article class="skill-card"><h3>${escapeHtml(category)}</h3><div class="skill-tags">${names.map(n => `<span>${escapeHtml(n)}</span>`).join("")}</div></article>`
  ).join("");
}
function renderProjects(projects) {
  el("projectsGrid").innerHTML = projects.map((p, i) => `
    <article class="project-card"><div class="project-top">${String(i + 1).padStart(2, "0")}</div>
    <div class="project-body"><h3>${escapeHtml(p.title)}</h3><p>${escapeHtml(p.short_description)}</p>
    <div class="tech">${(p.technology_list || []).map(t => `<span>${escapeHtml(t)}</span>`).join("")}</div>
    <div class="project-links">${p.project_url ? `<a href="${safeLink(p.project_url)}" target="_blank" rel="noreferrer">Live project ↗</a>` : ""}
    ${p.github_url ? `<a href="${safeLink(p.github_url)}" target="_blank" rel="noreferrer">Source code ↗</a>` : ""}</div></div></article>`).join("");
}
function renderExperience(items) {
  el("experienceList").innerHTML = items.map(x => `<article class="timeline-item"><h4>${escapeHtml(x.role)} · ${escapeHtml(x.company)}</h4><span class="date">${escapeHtml(x.start_date)} — ${escapeHtml(x.end_date)}</span><p>${escapeHtml(x.description)}</p></article>`).join("");
}
function renderEducation(items) {
  el("educationList").innerHTML = items.map(x => `<article class="education-card"><h4>${escapeHtml(x.qualification)}</h4><p>${escapeHtml(x.institution)} · ${escapeHtml(x.period)}</p></article>`).join("");
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
async function loadPortfolio() {
  try {
    const { data } = await api.get("/portfolio/");
    const p = data.profile || {};
    el("headline").textContent = p.headline || el("headline").textContent;
    // el("summary").textContent = p.summary || el("summary").textContent;
    el("aboutText").textContent = p.summary || "";
    el("emailLink").textContent = `${p.email || ""} ↗`;
    el("emailLink").href = `mailto:${p.email || ""}`;
    el("githubLink").href = p.github_url || "#";
    el("linkedinLink").href = p.linkedin_url || "#";
    renderSkills(data.skills || []); renderProjects(data.projects || []);
    renderExperience(data.experience || []); renderEducation(data.education || []);
  } catch (err) {
    console.error(err);
    el("projectsGrid").innerHTML = '<p class="muted">Could not load portfolio data. Check that the Django API is running.</p>';
  }
}
el("contactForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const payload = Object.fromEntries(new FormData(form).entries());
  const status = el("formStatus");
  status.textContent = "Sending...";
  try {
    const response = await api.post("/contact/", payload);
    status.textContent = response.data.detail || "Message sent successfully.";
    form.reset();
  } catch (error) {
    status.textContent = error.response?.data ? "Please check the form fields and try again." : "Unable to send right now. Please try again later.";
  }
});
loadPortfolio();
