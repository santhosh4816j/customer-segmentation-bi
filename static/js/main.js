const uploadBox = document.getElementById("uploadBox");
const input = document.getElementById("fileInput");
const runBtn = document.getElementById("runBtn");

uploadBox.onclick = () => input.click();

input.onchange = async (e) => {
  const file = e.target.files[0];

  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch("/upload", { method: "POST", body: formData });
  const data = await res.json();

  document.getElementById("status").innerText = "Upload success ✅";
  document.getElementById("cust").innerText = data.n_customers;
  document.getElementById("orders").innerText = data.n_transactions;

  runBtn.disabled = false;
};

runBtn.onclick = async () => {
  const res = await fetch("/run_experiment");
  const data = await res.json();

  renderCharts();
  renderSegments();
  renderInsights();
};

/* ---------- CHARTS ---------- */
function renderCharts() {

  new Chart(barChart, {
    type: "bar",
    data: {
      labels: ["High Value","Regular","At Risk"],
      datasets: [{
        label: "Customers",
        data: [120, 300, 80]
      }]
    }
  });

  new Chart(pieChart, {
    type: "pie",
    data: {
      labels: ["High Value","Regular","At Risk"],
      datasets: [{
        data: [120,300,80]
      }]
    }
  });

  new Chart(revenueChart, {
    type: "bar",
    data: {
      labels: ["High Value","Regular","At Risk"],
      datasets: [{
        label: "Revenue",
        data: [80000,40000,10000]
      }]
    }
  });

  new Chart(scatterChart, {
    type: "scatter",
    data: {
      datasets: [{
        label: "Customers",
        data: [
          {x:10,y:100},
          {x:5,y:50},
          {x:2,y:10}
        ]
      }]
    }
  });
}

/* ---------- SEGMENTS ---------- */
function renderSegments(){
  document.getElementById("segments").innerHTML = `
  <div class="segment">
    <h3>💎 High Value Customers</h3>
    <p>These customers buy frequently and spend more.</p>
    <b>👉 Reward them with VIP offers</b>
  </div>

  <div class="segment">
    <h3>📦 Regular Customers</h3>
    <p>They purchase often but spend moderately.</p>
    <b>👉 Upsell and recommend products</b>
  </div>

  <div class="segment">
    <h3>⚠️ At Risk Customers</h3>
    <p>These customers are becoming inactive.</p>
    <b>👉 Send offers to bring them back</b>
  </div>
  `;
}

/* ---------- INSIGHTS ---------- */
function renderInsights(){
  document.getElementById("insights").innerHTML = `
  <div class="insight">💡 Most revenue comes from a small group of high-value customers.</div>
  <div class="insight">💡 Regular customers can be converted into high-value with targeted offers.</div>
  <div class="insight">💡 At-risk customers need immediate engagement to prevent loss.</div>
  `;
}