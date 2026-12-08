const API_BASE_URL = "http://127.0.0.1:8000";

const DATA_BASE_CANDIDATES = ["../data/raw/", "../data/processed/", "../data/", "data/raw/", "data/"];
let activeDataBase = DATA_BASE_CANDIDATES[0];
const datasets = { customers: [], sales: [], employees: [], tickets: [] };
const titles = { dashboard:"Dashboard", customers:"Customer Intelligence", sales:"Sales Analytics", employees:"Employee Data", tickets:"Ticket Intelligence", 'all-records':"All Records", documents:"Document Analyser", knowledge:"Knowledge Search", assistant:"AI Assistant", approvals:"Approvals & Audit" };

function showPage(name) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-link').forEach(b => b.classList.toggle('active', b.dataset.page === name));
  document.getElementById(`page-${name}`)?.classList.add('active');
  document.getElementById('page-title').textContent = titles[name] || 'Dashboard';
}
document.querySelectorAll('.nav-link').forEach(b => b.addEventListener('click', () => showPage(b.dataset.page)));
document.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => showPage(b.dataset.go)));

function parseCSV(text) {
  const rows=[]; let row=[], cell='', quoted=false;
  for(let i=0;i<text.length;i++) { const ch=text[i], next=text[i+1];
    if(ch==='"' && quoted && next==='"'){cell+='"';i++;}
    else if(ch==='"'){quoted=!quoted;}
    else if(ch===',' && !quoted){row.push(cell);cell='';}
    else if((ch==='\n'||ch==='\r')&&!quoted){if(ch==='\r'&&next==='\n')i++;row.push(cell);if(row.some(v=>v.trim()!==''))rows.push(row);row=[];cell='';}
    else cell+=ch;
  }
  row.push(cell); if(row.some(v=>v.trim()!==''))rows.push(row);
  if(!rows.length)return [];
  const headers=rows.shift().map(h=>h.trim());
  return rows.map(values=>Object.fromEntries(headers.map((h,i)=>[h,values[i]??''])));
}
function normalizeRows(value) {
  if(Array.isArray(value)) return value.map(v=>typeof v==='object'&&v!==null?v:{value:v});
  if(value && typeof value==='object') {
    for(const key of ['data','records','items','tickets','customers','sales','employees']) if(Array.isArray(value[key])) return normalizeRows(value[key]);
    return [value];
  }
  return [];
}
async function fetchDataFile(filename) {
  const attempted = [];
  for (const base of DATA_BASE_CANDIDATES) {
    const path = base + filename;
    attempted.push(path);
    try {
      const response = await fetch(path, { cache: "no-store" });
      if (response.ok) { activeDataBase = base; return response; }
    } catch (_) { /* Try the next possible folder. */ }
  }
  throw new Error(`${filename} was not found. Checked: ${attempted.join(", ")}`);
}
async function loadCSV(filename) { const response=await fetchDataFile(filename); return parseCSV(await response.text()); }
async function loadJSON(filename) { const response=await fetchDataFile(filename); return normalizeRows(await response.json()); }
function renderTable(tableId, rows) {
  const table=document.getElementById(tableId); table.replaceChildren();
  if(!rows.length){table.innerHTML='<tbody><tr><td>No records loaded. Check the data folder path and file name.</td></tr></tbody>';return;}
  const columns=[...new Set(rows.flatMap(r=>Object.keys(r)))];
  const thead=document.createElement('thead'), hr=document.createElement('tr');
  columns.forEach(c=>{const th=document.createElement('th');th.textContent=c;hr.appendChild(th);}); thead.appendChild(hr);
  const tbody=document.createElement('tbody');
  rows.forEach(record=>{const tr=document.createElement('tr');columns.forEach(c=>{const td=document.createElement('td');const v=record[c];td.textContent=typeof v==='object'&&v!==null?JSON.stringify(v):String(v??'');tr.appendChild(td);});tbody.appendChild(tr);});
  table.append(thead,tbody);
}
function getCombinedRecords() {
  return Object.entries(datasets).flatMap(([type, rows]) =>
    rows.map(record => ({ 'Record Type': type === 'tickets' ? 'Support Ticket' : type.charAt(0).toUpperCase() + type.slice(1), ...record }))
  );
}
function renderAllRecords() {
  const query = (document.getElementById('all-records-filter')?.value || '').trim().toLowerCase();
  const type = document.getElementById('all-records-type')?.value || 'all';
  const all = getCombinedRecords();
  const filtered = all.filter(record => {
    const typeMatches = type === 'all' || String(record['Record Type']).toLowerCase() === (type === 'tickets' ? 'support ticket' : type);
    const textMatches = !query || Object.values(record).some(value => String(typeof value === 'object' ? JSON.stringify(value) : value).toLowerCase().includes(query));
    return typeMatches && textMatches;
  });
  renderTable('all-records-table', filtered);
  document.getElementById('all-records-count').textContent = `Showing ${filtered.length} of ${all.length} records across all datasets.`;
}

function renderDashboardRecords() {
  const query = (document.getElementById('dashboard-record-filter')?.value || '').trim().toLowerCase();
  const all = getCombinedRecords();
  const filtered = !query ? all : all.filter(record => Object.values(record).some(value => String(typeof value === 'object' && value !== null ? JSON.stringify(value) : value).toLowerCase().includes(query)));
  renderTable('dashboard-record-table', filtered);
  document.getElementById('dashboard-record-count').textContent = `Showing ${filtered.length} of ${all.length} available records. All columns from the loaded files are included.`;
}
document.getElementById('dashboard-record-filter').addEventListener('input', renderDashboardRecords);

document.getElementById('all-records-filter').addEventListener('input', renderAllRecords);
document.getElementById('all-records-type').addEventListener('change', renderAllRecords);

function filterTable(inputId, tableId, key) {
  document.getElementById(inputId).addEventListener('input',e=>{
    const q=e.target.value.toLowerCase();
    const filtered=datasets[key].filter(row=>Object.values(row).some(v=>String(typeof v==='object'?JSON.stringify(v):v).toLowerCase().includes(q)));
    renderTable(tableId,filtered);
  });
}
async function loadAllData() {
  const errors=[]; const status=document.getElementById('data-status');
  status.textContent='Loading your original project files...';
  const jobs=[
    ['customers',()=>loadCSV('customers.csv')],
    ['sales',()=>loadCSV('sales.csv')],
    ['tickets',()=>loadJSON('support_tickets.json')],
    ['employees',()=>loadCSV('employees.csv')]
  ];
  for(const [key,loader] of jobs){try{datasets[key]=await loader();}catch(err){datasets[key]=[];errors.push(err.message);}}
  renderTable('customer-table',datasets.customers); renderTable('sales-table',datasets.sales); renderTable('ticket-table',datasets.tickets); renderTable('employee-table',datasets.employees); renderAllRecords(); renderDashboardRecords();
  document.getElementById('dash-customers').textContent=datasets.customers.length;
  document.getElementById('dash-sales').textContent=datasets.sales.length;
  document.getElementById('dash-employees').textContent=datasets.employees.length;
  document.getElementById('dash-tickets').textContent=datasets.tickets.length;
  document.getElementById('dash-total-records').textContent=Object.values(datasets).reduce((sum, rows)=>sum+rows.length,0);
  const total=datasets.sales.reduce((sum,r)=>{const n=Number(String(r.net_amount_inr??r.total_amount??r.amount??r.sales??r.revenue??0).replace(/[^0-9.-]/g,''));return sum+(Number.isFinite(n)?n:0);},0);
  document.getElementById('dash-total-revenue').textContent=`₹${total.toLocaleString('en-IN',{maximumFractionDigits:2})}`;
  document.getElementById('sales-summary').textContent=`${datasets.sales.length} sales records loaded. Total from a recognised amount column: ₹${total.toLocaleString('en-IN',{maximumFractionDigits:2})}. All source columns are shown below.`;
  status.textContent=errors.length?'Some files could not be loaded. See details below.':'All four datasets loaded successfully.';
  document.getElementById('load-errors').textContent=errors.length?errors.join(' | '):`Loaded from ${activeDataBase}: customers.csv, sales.csv, employees.csv and support_tickets.json.`;
}
document.getElementById('reload-data').addEventListener('click',loadAllData);
filterTable('customer-filter','customer-table','customers'); filterTable('sales-filter','sales-table','sales'); filterTable('employee-filter','employee-table','employees'); filterTable('ticket-filter','ticket-table','tickets');

function addChatMessage(message, sender) {
    const box = document.getElementById("chat-messages");
    const bubble = document.createElement("div");

    bubble.className = `chat-bubble ${
        sender === "user" ? "user-message" : "assistant-message"
    }`;

    bubble.textContent = message;
    box.appendChild(bubble);
    box.scrollTop = box.scrollHeight;
}

document.getElementById("chat-form").addEventListener("submit", async (e) => {
    e.preventDefault();

    const input = document.getElementById("chat-input");
    const message = input.value.trim();

    if (!message) return;

    input.value = "";
    addChatMessage(message, "user");

    try {
        const res = await fetch(`${API_BASE_URL}/api/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message })
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.detail || "Chat request failed");
        }

        let reply = "";

        if (data.formatted_revenue !== undefined) {
            reply =
                `Total Sales Revenue: ${data.formatted_revenue}\n` +
                `Total Bills: ${data.total_bills}`;
        } else {
            reply =
                data.response ||
                data.answer ||
                data.message ||
                JSON.stringify(data);
        }

        addChatMessage(reply, "assistant");

    } catch (err) {
        addChatMessage(
            `Cannot reach FastAPI at ${API_BASE_URL}. ${err.message}`,
            "assistant"
        );
    }
});

document.getElementById("search-button").addEventListener("click", () => {
    document.getElementById("search-result").textContent =
        "Connect this action to your existing FastAPI search route.";
});

document.getElementById("analyse-button").addEventListener("click", () => {
    const f = document.getElementById("document-file");

    document.getElementById("document-result").textContent =
        f.files.length
            ? "File selected. Connect your document upload API to analyse it."
            : "Please choose a document first.";
});

loadAllData();

