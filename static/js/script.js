// ==========================================
// AI Device Log Analyzer Dashboard
// ==========================================

let changeChart = null;
let comparisonData = [];

document.addEventListener("DOMContentLoaded", () => {

    // ======================================
    // Chart
    // ======================================

    const ctx = document.getElementById("changeChart");

    if (ctx) {

        changeChart = new Chart(ctx, {

            type: "bar",

            data: {

                labels: [
                    "Added",
                    "Removed",
                    "Modified",
                    "Unchanged"
                ],

                datasets: [{

                    label: "Logs",

                    data: [0,0,0,0],

                    borderRadius:8,

                    backgroundColor:[
                        "#22c55e",
                        "#ef4444",
                        "#f59e0b",
                        "#3b82f6"
                    ]

                }]

            },

            options:{

                responsive:true,

                maintainAspectRatio:false,

                plugins:{
                    legend:{
                        display:false
                    }
                },

                scales:{
                    y:{
                        beginAtZero:true
                    }
                }

            }

        });

    }

    // ======================================
    // Upload File Name
    // ======================================

    document.querySelectorAll("input[type=file]").forEach(input=>{

        input.addEventListener("change",function(){

            if(this.files.length){

                const card=this.closest(".upload-card");

                let file=card.querySelector(".filename");

                if(!file){

                    file=document.createElement("p");

                    file.className="filename";

                    card.appendChild(file);

                }

                file.innerHTML="📄 <b>"+this.files[0].name+"</b>";

            }

        });

    });

    // ======================================
    // Compare Form
    // ======================================

    const form=document.getElementById("compareForm");

    if(form){

        form.addEventListener("submit",compareLogs);

    }

    // ======================================
    // Search
    // ======================================

    const search=document.querySelector(".table-header input");

    if(search){

        search.addEventListener("keyup",refreshTable);

    }

    // ======================================
    // Filter
    // ======================================

    const filter=document.querySelector(".table-header select");

    if(filter){

        filter.addEventListener("change",refreshTable);

    }

    // ======================================
    // Download
    // ======================================

    const download=document.getElementById("downloadBtn");

    if(download){

        download.addEventListener("click",()=>{

            window.location="/download";

        });

    }

});


// ==========================================
// Compare Logs
// ==========================================

async function compareLogs(e){

    e.preventDefault();

    showLoader();

    const form=document.getElementById("compareForm");

    const formData=new FormData(form);

    try{

        const response=await fetch("/compare",{

            method:"POST",

            body:formData

        });

        const data=await response.json();

        hideLoader();

        if(!data.success){

            showToast(data.message,"#dc2626");

            return;

        }

        comparisonData=data.rows;

        updateSummary(data.summary);

        updateChart(data.summary);

        populateTable(data.rows);

        updatePreview(data.rows);

        updateSystemInfo(data.system);

        document.getElementById("downloadBtn").disabled=false;

        showToast("Comparison Completed","#16a34a");

    }

    catch(err){

        hideLoader();

        console.error(err);

        showToast("Comparison Failed","#dc2626");

    }

}


// ==========================================
// Summary
// ==========================================

function updateSummary(summary){

    document.getElementById("day1Count").textContent=summary.day1;

    document.getElementById("day2Count").textContent=summary.day2;

    document.getElementById("addedCount").textContent=summary.added;

    document.getElementById("removedCount").textContent=summary.deleted;

    document.getElementById("modifiedCount").textContent=summary.modified;

    document.getElementById("equalCount").textContent=summary.equal;

}


// ==========================================
// Chart
// ==========================================

function updateChart(summary){

    if(!changeChart) return;

    changeChart.data.datasets[0].data=[

        summary.added,
        summary.deleted,
        summary.modified,
        summary.equal

    ];

    changeChart.update();

}


// ==========================================
// Table
// ==========================================

function populateTable(rows){

    comparisonData=rows;

    refreshTable();

}


// ==========================================
// Refresh Table
// ==========================================

function refreshTable(){

    const tbody=document.getElementById("comparisonBody");

    if(!tbody) return;

    tbody.innerHTML="";

    const search=document.querySelector(".table-header input").value.toLowerCase();

    const filter=document.querySelector(".table-header select").value.toLowerCase();

    comparisonData.forEach(row=>{

        const text=(
            row.old+
            row.new+
            row.status+
            row.ai
        ).toLowerCase();

        if(search && !text.includes(search))
            return;

        if(filter!=="all" &&
           row.status.toLowerCase()!==filter)
            return;

        const tr=document.createElement("tr");

        switch(row.status){

            case "Added":

                tr.style.background="#dcfce7";

                break;

            case "Deleted":

                tr.style.background="#fee2e2";

                break;

            case "Modified":

                tr.style.background="#fef3c7";

                break;

        }

        tr.innerHTML=`

            <td>${escapeHtml(row.old)}</td>

            <td>${escapeHtml(row.new)}</td>

            <td>

                <span class="status ${row.status.toLowerCase()}">

                ${row.status}

                </span>

            </td>

            <td>${escapeHtml(row.ai || "-")}</td>

        `;

        tbody.appendChild(tr);

    });

}


// ==========================================
// Preview
// ==========================================

function updatePreview(rows){

    const preview=document.getElementById("previewArea");

    if(!preview) return;

    let html="<table>";

    html+=`

    <tr>

        <th>Old</th>

        <th>New</th>

        <th>Status</th>

    </tr>

    `;

    rows.slice(0,25).forEach(r=>{

        html+=`

        <tr>

            <td>${escapeHtml(r.old)}</td>

            <td>${escapeHtml(r.new)}</td>

            <td>${r.status}</td>

        </tr>

        `;

    });

    html+="</table>";

    preview.innerHTML=html;

}


// ==========================================
// System Information
// ==========================================

function updateSystemInfo(info){

    const div=document.getElementById("systemInfo");

    if(!div) return;

    div.innerHTML=`

    <p><b>Comparison Engine:</b> ${info.engine}</p>

    <p><b>Execution Time:</b> ${info.execution} sec</p>

    <p><b>Generated:</b> ${info.generated}</p>

    `;

}


// ==========================================
// Loader
// ==========================================

function showLoader(){

    if(document.getElementById("loader")) return;

    const overlay=document.createElement("div");

    overlay.id="loader";

    overlay.innerHTML=`

    <div class="loader-box">

        <div class="spinner"></div>

        <h3>Comparing Logs...</h3>

        <p>Please wait while AI analyzes your files.</p>

    </div>

    `;

    document.body.appendChild(overlay);

}

function hideLoader(){

    const loader=document.getElementById("loader");

    if(loader){

        loader.remove();

    }

}


// ==========================================
// Toast
// ==========================================

function showToast(message,color="#2563eb"){

    const toast=document.createElement("div");

    toast.innerHTML=message;

    toast.style.position="fixed";
    toast.style.right="25px";
    toast.style.top="25px";
    toast.style.background=color;
    toast.style.color="#fff";
    toast.style.padding="15px 25px";
    toast.style.borderRadius="10px";
    toast.style.fontWeight="600";
    toast.style.zIndex="99999";
    toast.style.boxShadow="0 10px 30px rgba(0,0,0,.2)";

    document.body.appendChild(toast);

    setTimeout(()=>{

        toast.remove();

    },3000);

}


// ==========================================
// Escape HTML
// ==========================================

function escapeHtml(text){

    if(text===null || text===undefined)
        return "";

    return text
        .replace(/&/g,"&amp;")
        .replace(/</g,"&lt;")
        .replace(/>/g,"&gt;");
}