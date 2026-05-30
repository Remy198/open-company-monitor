const API_BASE = "";

const SAMPLE_DOCUMENT_TEXT = `Company: Hanse Robotics GmbH
Fiscal year: 2024

The company develops automation systems for industrial customers.

Balance sheet total: EUR 2,450,000
Equity: EUR 820,000
Liabilities: EUR 1,230,000
Revenue: EUR 4,100,000
Net income: EUR 240,000

Management does not report material going concern uncertainty in this excerpt.`;

const state = {
  selectedCompany: null,
  uploadedDocumentId: null,
  extractedData: null,
  latestRisk: null,
};

const elements = {
  healthStatus: document.getElementById("healthStatus"),
  companyQuery: document.getElementById("companyQuery"),
  searchButton: document.getElementById("searchButton"),
  companyResults: document.getElementById("companyResults"),
  documentFile: document.getElementById("documentFile"),
  uploadMeta: document.getElementById("uploadMeta"),
  rawText: document.getElementById("rawText"),
  loadSampleButton: document.getElementById("loadSampleButton"),
  analyseButton: document.getElementById("analyseButton"),
  messageBox: document.getElementById("messageBox"),
  companyBadge: document.getElementById("companyBadge"),
  extractBadge: document.getElementById("extractBadge"),
  riskBadge: document.getElementById("riskBadge"),
  companyCard: document.getElementById("companyCard"),
  financialCard: document.getElementById("financialCard"),
  signalsCard: document.getElementById("signalsCard"),
  evidencePackCard: document.getElementById("evidencePackCard"),
  copyJsonButton: document.getElementById("copyJsonButton"),
  copyMarkdownButton: document.getElementById("copyMarkdownButton"),
  sourcesCard: document.getElementById("sourcesCard"),
};

function setMessage(text, tone = "neutral") {
  elements.messageBox.textContent = text;
  elements.messageBox.dataset.tone = tone;
}

function formatJson(value) {
  return JSON.stringify(value, null, 2);
}

async function apiFetch(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {
      // Keep generic detail.
    }
    throw new Error(detail);
  }
  return response.json();
}

async function checkHealth() {
  try {
    const health = await apiFetch("/api/health");
    elements.healthStatus.textContent = health.status === "ok" ? "API online" : "API unknown";
    elements.healthStatus.dataset.state = "ok";
  } catch {
    elements.healthStatus.textContent = "API offline";
    elements.healthStatus.dataset.state = "error";
  }
}

async function searchCompanies() {
  const query = elements.companyQuery.value.trim();
  if (!query) {
    setMessage("Enter a company search term.", "warning");
    return;
  }

  setMessage("Searching demo company data...");
  const companies = await apiFetch(`/api/companies/search?q=${encodeURIComponent(query)}`);
  elements.companyResults.innerHTML = "";

  if (companies.length === 0) {
    elements.companyResults.textContent = "No demo companies found.";
    return;
  }

  companies.forEach((company) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "company-result";
    button.innerHTML = `
      <strong>${company.company_name}</strong>
      <span>${company.register_number || "No register number"} · ${company.court || "No court"}</span>
    `;
    button.addEventListener("click", () => selectCompany(company.company_id));
    elements.companyResults.appendChild(button);
  });
}

async function selectCompany(companyId) {
  const company = await apiFetch(`/api/companies/${encodeURIComponent(companyId)}`);
  state.selectedCompany = company;
  elements.companyBadge.textContent = "Selected";
  elements.companyCard.textContent = formatJson({
    company_name: company.company_name,
    register_number: company.register_number,
    court: company.court,
    legal_form: company.legal_form,
    status: company.status,
    sources: company.sources,
  });
  setMessage(`Selected ${company.company_name}.`, "success");
}

function loadSampleDocument() {
  elements.rawText.value = SAMPLE_DOCUMENT_TEXT;
  setMessage("Sample document loaded. Run the analysis to review indicators and signals.", "success");
}

async function uploadDocument() {
  const file = elements.documentFile.files[0];
  if (!file) {
    return;
  }

  const formData = new FormData();
  formData.append("file", file);
  setMessage("Uploading document...");

  const upload = await apiFetch("/api/documents/upload", {
    method: "POST",
    body: formData,
  });

  state.uploadedDocumentId = upload.document_id;
  elements.uploadMeta.textContent = `${upload.filename} · ${upload.detected_type} · ${upload.document_id}`;
  elements.financialCard.textContent = upload.text_preview || "No preview extracted.";
  elements.extractBadge.textContent = "Uploaded";
  setMessage("Document uploaded.", "success");
}

async function runAnalysis() {
  const rawText = elements.rawText.value.trim();
  if (!rawText && !state.uploadedDocumentId) {
    setMessage("Upload a document or paste text before analysis.", "warning");
    return;
  }

  setMessage("Extracting document data...");
  const extractionPayload = rawText ? { raw_text: rawText } : { document_id: state.uploadedDocumentId };
  const extracted = await apiFetch("/api/documents/extract", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(extractionPayload),
  });
  state.extractedData = extracted;
  elements.extractBadge.textContent = "Extracted";
  elements.financialCard.textContent = formatJson(extracted);

  setMessage("Running risk analysis...");
  const risk = await apiFetch("/api/analysis/company-risk", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      extracted_data: extracted,
      company_data: state.selectedCompany,
    }),
  });

  state.latestRisk = risk;
  renderRisk(risk);
  setMessage("Analysis complete.", "success");
}

function renderRisk(risk) {
  elements.riskBadge.textContent = risk.risk_level.toUpperCase();
  elements.riskBadge.dataset.level = risk.risk_level;
  elements.signalsCard.innerHTML = "";

  const summary = document.createElement("p");
  summary.className = "risk-summary";
  summary.textContent = risk.summary;
  elements.signalsCard.appendChild(summary);

  if (risk.risk_level === "green") {
    const caveat = document.createElement("p");
    caveat.className = "green-caveat";
    caveat.textContent = "Green only refers to the provided demo document. External sources were not checked.";
    elements.signalsCard.appendChild(caveat);
  }

  const list = document.createElement("ul");
  risk.signals.forEach((signal) => {
    const item = document.createElement("li");
    item.textContent = signal;
    list.appendChild(item);
  });
  elements.signalsCard.appendChild(list);

  renderEvidencePack(risk.risk_evidence_pack);

  elements.sourcesCard.textContent = formatJson({
    source_references: risk.source_references,
    limitations: risk.limitations,
  });
}

function renderEvidencePack(pack) {
  elements.evidencePackCard.innerHTML = "";

  if (!pack) {
    elements.evidencePackCard.textContent = "No evidence pack generated yet.";
    return;
  }

  const header = document.createElement("div");
  header.className = "evidence-overview";
  header.innerHTML = `
    <div><span>Use case</span><strong>${pack.use_case}</strong></div>
    <div><span>Verification</span><strong>${pack.verification_status}</strong></div>
    <div><span>Human review</span><strong>${pack.human_review_required ? "Required" : "Not flagged"}</strong></div>
    <div><span>Relevant for</span><strong>${pack.intended_users.join(", ")}</strong></div>
  `;
  elements.evidencePackCard.appendChild(header);

  const summary = document.createElement("p");
  summary.className = "risk-summary";
  summary.textContent = pack.summary;
  elements.evidencePackCard.appendChild(summary);

  elements.evidencePackCard.appendChild(renderSignalTable(pack.signals || []));
  elements.evidencePackCard.appendChild(renderTextList("Missing information", pack.missing_information || []));
  elements.evidencePackCard.appendChild(renderVerificationGaps(pack.verification_gaps || []));
  elements.evidencePackCard.appendChild(renderTextList("Human review checklist", pack.human_review_checklist || []));
}

function renderSignalTable(signals) {
  const section = document.createElement("section");
  section.className = "evidence-section";
  const title = document.createElement("h2");
  title.textContent = "Signals";
  section.appendChild(title);

  if (signals.length === 0) {
    const empty = document.createElement("p");
    empty.textContent = "No document-derived warning signals generated from the provided data.";
    section.appendChild(empty);
    return section;
  }

  signals.forEach((signal) => {
    const item = document.createElement("article");
    item.className = "evidence-signal";
    item.innerHTML = `
      <div class="signal-heading">
        <strong>${signal.signal_type}</strong>
        <span>${signal.severity}</span>
      </div>
      <p>${signal.business_relevance}</p>
      <dl>
        <dt>Indicator</dt><dd>${signal.extracted_indicator}</dd>
        <dt>Evidence</dt><dd>${signal.evidence_text_short}</dd>
        <dt>Source</dt><dd>${signal.source_reference}</dd>
        <dt>Confidence</dt><dd>${signal.confidence}</dd>
        <dt>Limitation</dt><dd>${signal.limitation}</dd>
        <dt>Next step</dt><dd>${signal.recommended_next_step}</dd>
      </dl>
    `;
    section.appendChild(item);
  });

  return section;
}

function renderVerificationGaps(gaps) {
  const section = document.createElement("section");
  section.className = "evidence-section";
  const title = document.createElement("h2");
  title.textContent = "Verification gaps";
  section.appendChild(title);

  if (gaps.length === 0) {
    const empty = document.createElement("p");
    empty.textContent = "None recorded.";
    section.appendChild(empty);
    return section;
  }

  gaps.forEach((gap) => {
    const item = document.createElement("article");
    item.className = "evidence-signal verification-gap";
    item.innerHTML = `
      <div class="signal-heading">
        <strong>${gap.gap_type}</strong>
        <span>${gap.status}</span>
      </div>
      <p>${gap.business_relevance}</p>
      <dl>
        <dt>Limitation</dt><dd>${gap.limitation}</dd>
        <dt>Next step</dt><dd>${gap.recommended_next_step}</dd>
      </dl>
    `;
    section.appendChild(item);
  });

  return section;
}

function renderTextList(titleText, items) {
  const section = document.createElement("section");
  section.className = "evidence-section";
  const title = document.createElement("h2");
  title.textContent = titleText;
  section.appendChild(title);

  const list = document.createElement("ul");
  (items.length ? items : ["None recorded."]).forEach((itemText) => {
    const item = document.createElement("li");
    item.textContent = itemText;
    list.appendChild(item);
  });
  section.appendChild(list);
  return section;
}

async function copyEvidenceJson() {
  if (!state.latestRisk?.risk_evidence_pack) {
    setMessage("Run an analysis before copying the evidence pack.", "warning");
    return;
  }
  await navigator.clipboard.writeText(formatJson(state.latestRisk.risk_evidence_pack));
  setMessage("Evidence pack JSON copied.", "success");
}

async function copyEvidenceMarkdown() {
  if (!state.latestRisk?.risk_evidence_pack_markdown) {
    setMessage("Run an analysis before copying the evidence pack.", "warning");
    return;
  }
  await navigator.clipboard.writeText(state.latestRisk.risk_evidence_pack_markdown);
  setMessage("Evidence pack Markdown copied.", "success");
}

elements.searchButton.addEventListener("click", () => searchCompanies().catch((error) => setMessage(error.message, "error")));
elements.companyQuery.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    searchCompanies().catch((error) => setMessage(error.message, "error"));
  }
});
elements.documentFile.addEventListener("change", () => uploadDocument().catch((error) => setMessage(error.message, "error")));
elements.loadSampleButton.addEventListener("click", loadSampleDocument);
elements.analyseButton.addEventListener("click", () => runAnalysis().catch((error) => setMessage(error.message, "error")));
elements.copyJsonButton.addEventListener("click", () => copyEvidenceJson().catch((error) => setMessage(error.message, "error")));
elements.copyMarkdownButton.addEventListener("click", () => copyEvidenceMarkdown().catch((error) => setMessage(error.message, "error")));

checkHealth();
searchCompanies().catch(() => {
  elements.companyResults.textContent = "Start the backend to search demo companies.";
});
