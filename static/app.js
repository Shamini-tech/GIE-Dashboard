const $ = (id) => document.getElementById(id);
const COLORS = ["#9db4d0", "#1f3a5f", "#e08a3c", "#4c9a6a"];
let skillChart;

async function getJSON(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response.json();
}

function option(value, text) {
  return new Option(text, value);
}

function barChart(id, labels, datasets, max) {
  return new Chart($(id), {
    type: "bar",
    data: { labels, datasets },
    options: { scales: { y: { beginAtZero: true, suggestedMax: max } } },
  });
}

async function showSummary() {
  const query = new URLSearchParams({ cohort: $("cohort").value });
  if ($("student").value) query.set("student", $("student").value);
  const data = await getJSON(`api/summary?${query}`);

  $("students").textContent = data.students;
  $("before").textContent = data.before;
  $("after").textContent = data.after;
  $("gain").textContent = data.gain;
  $("most").textContent = data.most_improved;
  $("least").textContent = data.least_improved;
  $("report").href = `api/report?${query}`;

  if (skillChart) skillChart.destroy();
  skillChart = barChart("skillChart", data.skills.map((s) => s.skill), [
    { label: "Before", data: data.skills.map((s) => s.before), backgroundColor: COLORS[0] },
    { label: "After", data: data.skills.map((s) => s.after), backgroundColor: COLORS[1] },
  ], 5);
}

async function showSupport() {
  const data = await getJSON(`api/support?cohort=${$("cohort").value}`);
  $("support").replaceChildren(...data.students.map((s) => {
    const row = document.createElement("tr");
    [s.name, s.after, s.gain].forEach((value) => {
      row.insertCell().textContent = value;
    });
    return row;
  }));
}

async function showComparison() {
  const data = await getJSON("api/comparison");
  const labels = data.cohorts[0].skills.map((s) => s.skill);
  barChart("cohortChart", labels, data.cohorts.map((c, i) => ({
    label: `Cohort ${c.cohort}`,
    data: labels.map((name) => c.skills.find((s) => s.skill === name)?.gain),
    backgroundColor: COLORS[(i + 1) % COLORS.length],
  })));
}

async function changeCohort() {
  const data = await getJSON(`api/students?cohort=${$("cohort").value}`);
  $("student").replaceChildren(option("", "All students"), ...data.students.map((n) => option(n, n)));
  await Promise.all([showSummary(), showSupport()]);
}

function run(task) {
  $("error").textContent = "";
  task().catch((error) => { $("error").textContent = error.message; });
}

run(async () => {
  const data = await getJSON("api/cohorts");
  $("cohort").replaceChildren(...data.cohorts.map((c) => option(c, `Cohort ${c}`)));
  $("cohort").addEventListener("change", () => run(changeCohort));
  $("student").addEventListener("change", () => run(showSummary));
  await Promise.all([changeCohort(), showComparison()]);
});
