document.addEventListener("DOMContentLoaded", function () {

    const changeIdInput = document.getElementById("changeId");
    const deviceSearch = document.getElementById("deviceSearch");

    const deviceList = document.getElementById("deviceList");
    const deviceCheckboxes = document.querySelectorAll(".device-checkbox");

    const selectedDeviceCount =
        document.getElementById("selectedDeviceCount");

    const selectAllBtn =
        document.getElementById("selectAllBtn");

    const clearAllBtn =
        document.getElementById("clearAllBtn");

    const downloadLogsBtn =
        document.getElementById("downloadLogsBtn");

    const downloadStatusCard =
        document.getElementById("downloadStatusCard");

    const downloadStatusList =
        document.getElementById("downloadStatusList");

    const overallStatus =
        document.getElementById("overallStatus");

    const noDevicesFound =
        document.getElementById("noDevicesFound");


    /* =====================================================
       UPDATE SELECTED DEVICE COUNT
       ===================================================== */

    function updateSelectedCount() {

        const checked =
            document.querySelectorAll(
                ".device-checkbox:checked"
            ).length;

        selectedDeviceCount.textContent = checked;

    }


    /* =====================================================
       DEVICE CHECKBOXES
       ===================================================== */

    deviceCheckboxes.forEach(function (checkbox) {

        checkbox.addEventListener("change", function () {

            updateSelectedCount();

        });

    });


    /* =====================================================
       SELECT ALL
       ===================================================== */

    selectAllBtn.addEventListener("click", function () {

        deviceCheckboxes.forEach(function (checkbox) {

            if (
                checkbox.closest(".device-item").style.display !== "none"
            ) {
                checkbox.checked = true;
            }

        });

        updateSelectedCount();

    });


    /* =====================================================
       CLEAR ALL
       ===================================================== */

    clearAllBtn.addEventListener("click", function () {

        deviceCheckboxes.forEach(function (checkbox) {

            checkbox.checked = false;

        });

        updateSelectedCount();

    });


    /* =====================================================
       DEVICE SEARCH
       ===================================================== */

    deviceSearch.addEventListener("input", function () {

        const searchValue =
            deviceSearch.value.trim().toLowerCase();

        let visibleCount = 0;

        deviceCheckboxes.forEach(function (checkbox) {

            const item =
                checkbox.closest(".device-item");

            const deviceName =
                checkbox.value.toLowerCase();

            if (deviceName.includes(searchValue)) {

                item.style.display = "flex";
                visibleCount++;

            } else {

                item.style.display = "none";

            }

        });


        if (visibleCount === 0) {

            noDevicesFound.style.display = "block";

        } else {

            noDevicesFound.style.display = "none";

        }

    });


    /* =====================================================
       DOWNLOAD BUTTON
       ===================================================== */

    downloadLogsBtn.addEventListener("click", function () {

        const changeId =
            changeIdInput.value.trim();

        const selectedDevices =
            Array.from(
                document.querySelectorAll(
                    ".device-checkbox:checked"
                )
            ).map(function (checkbox) {

                return checkbox.value;

            });


        /* Validate Change ID */

        if (!changeId) {

            alert("Please enter a Change ID.");

            changeIdInput.focus();

            return;

        }


        /* Validate devices */

        if (selectedDevices.length === 0) {

            alert("Please select at least one device.");

            return;

        }


        /*
         * FRONTEND TEST MODE
         *
         * Backend/PowerShell integration will be
         * added in the next stage.
         */

        showDownloadStatus(
            changeId,
            selectedDevices
        );

    });


    /* =====================================================
       SHOW DOWNLOAD STATUS
       ===================================================== */

    function showDownloadStatus(
        changeId,
        selectedDevices
    ) {

        downloadStatusCard.style.display = "block";

        downloadStatusList.innerHTML = "";

        overallStatus.textContent = "Processing";
        overallStatus.className =
            "status-badge processing";


        selectedDevices.forEach(function (device) {

            const statusItem =
                document.createElement("div");

            statusItem.className =
                "download-status-item processing";

            statusItem.innerHTML = `

                <div class="download-status-icon">

                    <i class="fa-solid fa-spinner fa-spin"></i>

                </div>

                <div class="download-status-information">

                    <strong>${escapeHtml(device)}</strong>

                    <small>
                        Waiting for backend integration...
                    </small>

                </div>

                <span class="status-badge processing">
                    Processing
                </span>

            `;

            downloadStatusList.appendChild(statusItem);

        });


        /*
         * TEMPORARY FRONTEND DEMO
         *
         * Remove this simulation once the backend
         * API is connected.
         */

        setTimeout(function () {

            const statusItems =
                document.querySelectorAll(
                    ".download-status-item"
                );

            statusItems.forEach(function (item) {

                item.className =
                    "download-status-item success";

                const icon =
                    item.querySelector(
                        ".download-status-icon"
                    );

                icon.innerHTML =
                    '<i class="fa-solid fa-check"></i>';

                const text =
                    item.querySelector(
                        ".download-status-information small"
                    );

                text.textContent =
                    "Ready for PowerShell integration";

                const badge =
                    item.querySelector(
                        ".status-badge"
                    );

                badge.textContent =
                    "Ready";

                badge.className =
                    "status-badge success";

            });


            overallStatus.textContent =
                "Ready";

            overallStatus.className =
                "status-badge success";

        }, 1000);

    }


    /* =====================================================
       HTML ESCAPE
       ===================================================== */

    function escapeHtml(value) {

        return String(value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");

    }


    /* Initial count */

    updateSelectedCount();

});