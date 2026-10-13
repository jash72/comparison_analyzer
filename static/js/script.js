// ==========================================================
// AI DEVICE LOG ANALYZER
// ==========================================================

let changeChart = null;
let comparisonData = [];


// ==========================================================
// PAGE LOAD
// ==========================================================

document.addEventListener("DOMContentLoaded", () => {

    initializeChart();

    initializeFileInputs();

    initializeCompareForm();

    initializeSearch();

    initializeFilter();

    initializeDownload();

    initializeCheckboxes();

});


// ==========================================================
// CHART
// ==========================================================

function initializeChart() {

    const canvas = document.getElementById("changeChart");

    if (!canvas) {
        return;
    }

    changeChart = new Chart(canvas, {

        type: "bar",

        data: {

            labels: [
                "Added",
                "Deleted",
                "Modified",
                "Unchanged"
            ],

            datasets: [{

                label: "Logs",

                data: [
                    0,
                    0,
                    0,
                    0
                ],

                borderRadius: 8,

                backgroundColor: [
                    "#22c55e",
                    "#ef4444",
                    "#f59e0b",
                    "#3b82f6"
                ]

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                legend: {
                    display: false
                }

            },

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }

                }

            }

        }

    });

}


// ==========================================================
// FILE INPUT
// ==========================================================

function initializeFileInputs() {

    document
        .querySelectorAll('input[type="file"]')
        .forEach(input => {

            input.addEventListener("change", function () {

                if (!this.files || !this.files.length) {
                    return;
                }

                const card = this.closest(".upload-card");

                if (!card) {
                    return;
                }

                let filename = card.querySelector(".filename");

                if (!filename) {

                    filename = document.createElement("p");

                    filename.className = "filename";

                    card.appendChild(filename);

                }

                filename.innerHTML =
                    "📄 <b>" +
                    escapeHtml(this.files[0].name) +
                    "</b>";

            });

        });

}


// ==========================================================
// COMPARE FORM
// ==========================================================

function initializeCompareForm() {

    const form = document.getElementById("compareForm");

    if (!form) {
        return;
    }

    form.addEventListener("submit", compareLogs);

}

// ==========================================================
// CHECKBOXES FORMS
// ==========================================================

function initializeCheckboxes() {
    const showUnchanged =
        document.getElementById("showUnchanged") ||
        document.querySelector('[name="show_unchanged"]');

    const generateAI =
        document.getElementById("generateAI") ||
        document.querySelector('[name="generate_ai"]');

    // Ensure the checkboxes belong to the comparison form.
    const form = document.getElementById("compareForm");

    if (!form) return;

    if (showUnchanged && !showUnchanged.name) {
        showUnchanged.name = "show_unchanged";
        showUnchanged.value = "true";
    }

    if (generateAI && !generateAI.name) {
        generateAI.name = "generate_ai";
        generateAI.value = "true";
    }
}


// ==========================================================
// COMPARE LOGS
// ==========================================================

async function compareLogs(event) {

    event.preventDefault();

    const form = document.getElementById("compareForm");

    if (!form) {
        return;
    }

    const oldFile =
        form.querySelector('input[name="log_last_month"]');

    const newFile =
        form.querySelector('input[name="log_today"]');

    if (
        !oldFile ||
        !oldFile.files.length ||
        !newFile ||
        !newFile.files.length
    ) {

        showToast(
            "Please select both log files.",
            "#dc2626"
        );

        return;

    }


    // ------------------------------------------------------
    // Loader
    // ------------------------------------------------------

    showLoader();


    // ------------------------------------------------------
    // Disable button
    // ------------------------------------------------------

    const compareButton =
        document.getElementById("compareBtn");

    if (compareButton) {
        showLoader();
        compareButton.disabled = true;

        compareButton.innerHTML = `
            <i class="fa-solid fa-spinner fa-spin"></i>
            Comparing Logs...
        `;

    }


    // ------------------------------------------------------
    // Form Data
    // ------------------------------------------------------

    const formData = new FormData(form);
    const showUnchanged =
        document.getElementById("showUnchanged") ||
        form.querySelector('[name="show_unchanged"]');

    const generateAI =
        document.getElementById("generateAI") ||
        form.querySelector('[name="generate_ai"]');

    formData.set(
        "show_unchanged",
        showUnchanged && showUnchanged.checked ? "true" : "false"
    );

    formData.set(
        "generate_ai",
        generateAI && generateAI.checked ? "true" : "false"
    );

    try {

        const response = await fetch(
            "/compare",
            {
                method: "POST",
                body: formData
            }
        );


        // --------------------------------------------------
        // Check HTTP response
        // --------------------------------------------------

        if (!response.ok) {

            throw new Error(
                "Server returned HTTP " +
                response.status
            );

        }


        const data = await response.json();


        // --------------------------------------------------
        // Backend error
        // --------------------------------------------------

        if (!data.success) {

            throw new Error(
                data.message ||
                "Comparison failed."
            );

        }


        // --------------------------------------------------
        // Store rows
        // --------------------------------------------------

        comparisonData =
            Array.isArray(data.rows)
                ? data.rows
                : [];


        // --------------------------------------------------
        // Update UI
        // --------------------------------------------------

        updateSummary(data.summary);

        updateChart(data.summary);

        populateTable(comparisonData);

        updatePreview(comparisonData);

        updateSystemInfo(data.system);


        // --------------------------------------------------
        // Enable download
        // --------------------------------------------------

        const downloadButton =
            document.getElementById("downloadBtn");

        if (downloadButton) {

            downloadButton.disabled = false;

        }


        // --------------------------------------------------
        // Success
        // --------------------------------------------------

        showToast(
            "Comparison completed successfully.",
            "#16a34a"
        );

    }


    catch (error) {

        console.error(
            "Comparison Error:",
            error
        );


        showToast(
            error.message ||
            "Comparison failed.",
            "#dc2626"
        );

    }


    finally {

        hideLoader();


        // --------------------------------------------------
        // Restore compare button
        // --------------------------------------------------

        if (compareButton) {

            compareButton.disabled = false;

            compareButton.innerHTML = `
                <i class="fa-solid fa-code-compare"></i>
                Compare Logs
            `;

        }

    }

}


// ==========================================================
// SUMMARY
// ==========================================================

function updateSummary(summary) {

    if (!summary) {
        return;
    }

    setText(
        "day1Count",
        summary.day1 ?? 0
    );

    setText(
        "day2Count",
        summary.day2 ?? 0
    );

    setText(
        "addedCount",
        summary.added ?? 0
    );

    setText(
        "removedCount",
        summary.deleted ?? 0
    );

    setText(
        "modifiedCount",
        summary.modified ?? 0
    );

    setText(
        "equalCount",
        summary.equal ?? 0
    );

}


// ==========================================================
// UPDATE CHART
// ==========================================================

function updateChart(summary) {

    if (!changeChart || !summary) {
        return;
    }

    changeChart.data.datasets[0].data = [

        summary.added ?? 0,

        summary.deleted ?? 0,

        summary.modified ?? 0,

        summary.equal ?? 0

    ];

    changeChart.update();

}


// ==========================================================
// TABLE
// ==========================================================

function populateTable(rows) {

    comparisonData =
        Array.isArray(rows)
            ? rows
            : [];

    refreshTable();

}


// ==========================================================
// SEARCH
// ==========================================================

function initializeSearch() {

    const search =
        document.getElementById("searchInput") ||
        document.querySelector(".table-header input");

    if (!search) {
        return;
    }

    search.addEventListener(
        "input",
        refreshTable
    );

}


// ==========================================================
// FILTER
// ==========================================================

function initializeFilter() {

    const filter =
        document.getElementById("statusFilter") ||
        document.querySelector(".table-header select");

    if (!filter) {
        return;
    }

    filter.addEventListener(
        "change",
        refreshTable
    );

}


// ==========================================================
// REFRESH TABLE
// ==========================================================

// ==========================================================
// REFRESH TABLE
// ==========================================================

function refreshTable() {

    const tbody = document.getElementById("comparisonBody");

    if (!tbody) {
        return;
    }

    const searchElement =
        document.getElementById("searchInput") ||
        document.querySelector(".table-header input");

    const filterElement =
        document.getElementById("statusFilter") ||
        document.querySelector(".table-header select");

    const search = searchElement
        ? searchElement.value.toLowerCase().trim()
        : "";

    const filter = filterElement
        ? filterElement.value.toLowerCase()
        : "all";

    tbody.innerHTML = "";

    let visibleRows = 0;

    comparisonData.forEach(row => {

        // --------------------------------------------------
        // Values
        // --------------------------------------------------

        const oldValue = String(row.old ?? "");

        const newValue = String(row.new ?? "");

        const status = String(row.status ?? "");

        const similarity = row.similarity ?? 0;

        const ai = String(row.ai ?? "");


        // --------------------------------------------------
        // Search
        // --------------------------------------------------

        const searchableText = (

            oldValue + " " +
            newValue + " " +
            status + " " +
            String(similarity) + " " +
            ai

        ).toLowerCase();


        if (
            search &&
            !searchableText.includes(search)
        ) {
            return;
        }


        // --------------------------------------------------
        // Status Filter
        // --------------------------------------------------

        if (
            filter !== "all" &&
            status.toLowerCase() !== filter
        ) {
            return;
        }


        visibleRows++;


        // --------------------------------------------------
        // Status Class
        // --------------------------------------------------

        let statusClass = "status-equal";

        if (status === "Added") {

            statusClass = "status-added";

        }
        else if (status === "Deleted") {

            statusClass = "status-deleted";

        }
        else if (status === "Modified") {

            statusClass = "status-modified";

        }


        // --------------------------------------------------
        // AI Explanation
        // --------------------------------------------------

        let aiText = ai.trim();

        if (!aiText) {

            aiText = "No AI explanation available.";

        }


        // --------------------------------------------------
        // Create Table Row
        // --------------------------------------------------

        const tr = document.createElement("tr");

        tr.innerHTML = `

            <!-- OLD CONFIG -->

            <td>
                ${escapeHtml(oldValue)}
            </td>


            <!-- NEW CONFIG -->

            <td>
                ${escapeHtml(newValue)}
            </td>


            <!-- STATUS -->

            <td>

                <span class="status-badge ${statusClass}">

                    ${escapeHtml(status)}

                </span>

            </td>


            <!-- SIMILARITY -->

            <td class="similarity-cell">

                ${escapeHtml(String(similarity))}

            </td>


            <!-- AI EXPLANATION -->

            <td>

                <div class="ai-explanation">

                    ${escapeHtml(aiText)}

                </div>

            </td>

        `;


        tbody.appendChild(tr);

    });


    // ------------------------------------------------------
    // No Results
    // ------------------------------------------------------

    if (visibleRows === 0) {

        tbody.innerHTML = `

            <tr class="empty-row">

                <td colspan="5">

                    No matching comparison results.

                </td>

            </tr>

        `;

    }

}

// ==========================================================
// PREVIEW
// ==========================================================

function updatePreview(rows) {

    const preview =
        document.getElementById("previewArea");

    if (!preview) {
        return;
    }


    if (
        !Array.isArray(rows) ||
        rows.length === 0
    ) {

        preview.innerHTML =
            "No preview available.";

        return;

    }


    let html = `

        <div class="table-wrapper">

            <table>

                <thead>

                    <tr>

                        <th>Old</th>

                        <th>New</th>

                        <th>Status</th>

                    </tr>

                </thead>

                <tbody>

    `;


    rows.slice(0, 25).forEach(row => {

        html += `

            <tr>

                <td>
                    ${escapeHtml(row.old ?? "")}
                </td>

                <td>
                    ${escapeHtml(row.new ?? "")}
                </td>

                <td>
                    ${escapeHtml(row.status ?? "")}
                </td>

            </tr>

        `;

    });


    html += `

                </tbody>

            </table>

        </div>

    `;


    preview.innerHTML = html;

}


// ==========================================================
// SYSTEM INFORMATION
// ==========================================================

function updateSystemInfo(info) {

    const div =
        document.getElementById("systemInfo");

    if (!div || !info) {
        return;
    }


    div.innerHTML = `

        <p>

            <b>Comparison Engine:</b>

            ${escapeHtml(info.engine ?? "-")}

        </p>

        <p>

            <b>Execution Time:</b>

            ${escapeHtml(
                String(info.execution ?? "-")
            )}

            sec

        </p>

        <p>

            <b>Generated:</b>

            ${escapeHtml(
                info.generated ?? "-"
            )}

        </p>

    `;

}


// ==========================================================
// DOWNLOAD
// ==========================================================

function initializeDownload() {

    const download =
        document.getElementById("downloadBtn");

    if (!download) {
        return;
    }


    download.addEventListener(
        "click",
        () => {

            window.location.href =
                "/download";

        }
    );

}



// ==========================================================
// LOADER
// ==========================================================

function showLoader() {

    if (
        document.getElementById("loader")
    ) {

        return;

    }


    const overlay =
        document.createElement("div");


    overlay.id = "loader";

    
    const generateAI =
        document.getElementById("generateAI") ||
        document.querySelector('[name="generate_ai"]');

    const aiEnabled = generateAI && generateAI.checked;

    overlay.innerHTML = `
        <div class="loader-box">
            <div class="spinner"></div>
            <h3>Comparing Logs...</h3>
            <p>
                ${aiEnabled
                    ? "Comparing configurations and generating AI explanations..."
                    : "Comparing configuration files..."}
            </p>
        </div>
    `;



    document.body.appendChild(overlay);

}


function hideLoader() {

    const loader =
        document.getElementById("loader");


    if (loader) {

        loader.remove();

    }

}


// ==========================================================
// TOAST
// ==========================================================

function showToast(
    message,
    color = "#2563eb"
) {

    const toast =
        document.createElement("div");


    toast.innerHTML =
        escapeHtml(message);


    toast.style.position = "fixed";

    toast.style.right = "25px";

    toast.style.top = "25px";

    toast.style.background = color;

    toast.style.color = "#fff";

    toast.style.padding =
        "15px 25px";

    toast.style.borderRadius =
        "10px";

    toast.style.fontWeight =
        "600";

    toast.style.zIndex =
        "99999";

    toast.style.boxShadow =
        "0 10px 30px rgba(0,0,0,.2)";


    document.body.appendChild(toast);


    setTimeout(() => {

        toast.remove();

    }, 3000);

}


// ==========================================================
// SET TEXT
// ==========================================================

function setText(id, value) {

    const element =
        document.getElementById(id);

    if (element) {

        element.textContent =
            value;

    }

}


// ==========================================================
// ESCAPE HTML
// ==========================================================

function escapeHtml(text) {

    if (
        text === null ||
        text === undefined
    ) {

        return "";

    }


    return String(text)

        .replace(/&/g, "&amp;")

        .replace(/</g, "&lt;")

        .replace(/>/g, "&gt;")

        .replace(/"/g, "&quot;")

        .replace(/'/g, "&#039;");

}