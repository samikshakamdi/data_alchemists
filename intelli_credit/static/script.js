// Theme Toggle Logic
const savedTheme = localStorage.getItem("theme");
const systemPrefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;

if (savedTheme === "dark" || (!savedTheme && systemPrefersDark)) {
    document.documentElement.setAttribute("data-theme", "dark");
}

document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("analysisForm");
    const loadingOverlay = document.getElementById("loadingOverlay");
    const loadingText = document.getElementById("loadingText");
    const resultsSection = document.getElementById("resultsSection");
    let scoreChartInstance = null; // Store chart instance to destroy on re-runs

    // Button setup after DOM loads
    const themeToggleBtn = document.getElementById("themeToggleBtn");

    // Set initial button text based on applied theme
    if (document.documentElement.getAttribute("data-theme") === "dark") {
        themeToggleBtn.innerText = "☀️ Light Mode";
    } else {
        themeToggleBtn.innerText = "🌙 Dark Mode"; // Added this to correctly set initial text for light mode
    }

    themeToggleBtn.addEventListener("click", () => {
        const currentTheme = document.documentElement.getAttribute("data-theme");
        if (currentTheme === "dark") {
            document.documentElement.removeAttribute("data-theme");
            localStorage.setItem("theme", "light");
            themeToggleBtn.innerText = "🌙 Dark Mode";
        } else {
            document.documentElement.setAttribute("data-theme", "dark");
            localStorage.setItem("theme", "dark");
            themeToggleBtn.innerText = "☀️ Light Mode";
        }
    });

    // Elements for setting values
    const riskCategoryValue = document.getElementById("riskCategoryValue");
    const aiScoreValue = document.getElementById("aiScoreValue");
    const suggestedLimitValue = document.getElementById("suggestedLimitValue");
    const suggestedPricingValue = document.getElementById("suggestedPricingValue");

    // Capacity Slider Text Update
    const capSlider = document.getElementById("capacityUtil");
    const capVal = document.getElementById("capacityVal");
    capSlider.addEventListener("input", (e) => {
        capVal.innerText = `${e.target.value}%`;
    });

    // Tab Navigation Logic
    const tabBtns = document.querySelectorAll(".tab-btn");
    const tabContents = document.querySelectorAll(".tab-content");

    tabBtns.forEach(btn => {
        btn.addEventListener("click", () => {
            // Remove active class from all
            tabBtns.forEach(b => b.classList.remove("active"));
            tabContents.forEach(c => c.classList.remove("active"));

            // Add active class to clicked
            btn.classList.add("active");
            document.getElementById(btn.dataset.target).classList.add("active");
        });
    });

    // Prevent Enter Key from submitting the form unintentionally
    form.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && e.target.tagName !== "TEXTAREA") {
            e.preventDefault();
        }
    });

    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        // 1. Explicit File Validation
        const fileInput = document.getElementById("pdfFile");
        const file = fileInput.files[0];

        if (!file) {
            alert("❌ Please select a file to upload.");
            return;
        }

        if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
            alert("❌ Invalid File Type. Please upload a PDF file only.");
            // Reset the file input so they must choose again
            fileInput.value = "";
            return;
        }

        // Dynamic Loading state
        loadingOverlay.classList.remove("hidden");
        resultsSection.classList.add("hidden");

        const loadingMessages = [
            "Extracting Annual Report...",
            "Parsing Financial Structure...",
            "Agent running sentiment analysis...",
            "Calculating Intelli-Credit Score...",
            "Finalizing report generation..."
        ];
        let messageIndex = 0;
        loadingText.innerText = loadingMessages[0];

        const loadingInterval = setInterval(() => {
            messageIndex = (messageIndex + 1) % loadingMessages.length;
            loadingText.innerText = loadingMessages[messageIndex];
        }, 1500);

        const formData = new FormData(form);

        try {
            const response = await fetch("/analyze", {
                method: "POST",
                body: formData
            });

            if (!response.ok) {
                // Check if it's a 4xx validation error thrown by fastapi
                if (response.status === 400 || response.status === 422) {
                    const errData = await response.json();
                    throw new Error(errData.detail || "Validation Error on Server");
                }
                throw new Error("Server Error occurred during processing.");
            }

            const data = await response.json();

            if (data.error) {
                throw new Error(data.error);
            }

            // Populate Results
            populateMetrics(data.credit_score);
            populateFinancials(data.financials, data.ratios);
            populateAlerts(data.red_flags, data.strengths);
            populateResearch(data.research);
            populateScore(data.credit_score, formData.get("capacity_utilization"));

            // Setup Download base64 File Logic for CAM & PDF
            setupDownload(data.cam_document_b64, formData.get("company_name"));
            setupPdfDownload(formData.get("company_name"));

            // Show Results
            resultsSection.classList.remove("hidden");

        } catch (error) {
            alert("Error: " + error.message);
        } finally {
            clearInterval(loadingInterval);
            loadingOverlay.classList.add("hidden");
        }
    });

    function populateMetrics(score) {
        riskCategoryValue.innerText = score.risk_category;
        riskCategoryValue.style.color = score.risk_category === "Low Risk" ? "#2ecc71" : (score.risk_category === "Moderate Risk" ? "#f39c12" : "#e74c3c");
        aiScoreValue.innerText = `${score.final_score} / 10`;
        suggestedLimitValue.innerText = `₹ ${(score.suggested_limit || 0).toLocaleString('en-IN')} Cr`;
        suggestedPricingValue.innerText = score.interest_rate_spread;
    }

    function populateFinancials(financials, ratios) {
        const tbodyF = document.querySelector("#financialsTable tbody");
        tbodyF.innerHTML = "";
        for (const [key, val] of Object.entries(financials)) {
            tbodyF.innerHTML += `<tr><td>${key}</td><td>${val}</td></tr>`;
        }

        const tbodyR = document.querySelector("#ratiosTable tbody");
        tbodyR.innerHTML = "";
        for (const [key, val] of Object.entries(ratios)) {
            tbodyR.innerHTML += `<tr><td>${key}</td><td>${val}</td></tr>`;
        }
    }

    function populateAlerts(redFlags, strengths) {
        const rfCont = document.getElementById("redFlagsContainer");
        const rfList = document.getElementById("redFlagsList");
        if (redFlags && redFlags.length > 0) {
            rfList.innerHTML = redFlags.map(r => `<li>- ${r}</li>`).join("");
            rfCont.classList.remove("hidden");
        } else {
            rfCont.classList.add("hidden");
        }

        const stCont = document.getElementById("strengthsContainer");
        const stList = document.getElementById("strengthsList");
        if (strengths && strengths.length > 0) {
            stList.innerHTML = strengths.map(s => `<li>- ${s}</li>`).join("");
            stCont.classList.remove("hidden");
        } else {
            stCont.classList.add("hidden");
        }
    }

    function populateResearch(research) {
        document.getElementById("sentimentScoreDynamic").innerText = research.sentiment_score;

        const ps = document.getElementById("posSignalsList");
        ps.innerHTML = research.positive_signals.length > 0 ? research.positive_signals.map(s => `<li>- ${s}</li>`).join("") : "<li>- None detected</li>";

        const ns = document.getElementById("negSignalsList");
        ns.innerHTML = research.negative_signals.length > 0 ? research.negative_signals.map(s => `<li>- ${s}</li>`).join("") : "<li>- None detected</li>";

        const hs = document.getElementById("headlinesList");
        hs.innerHTML = research.headlines.map(h => {
            let cl = "alert-box info";
            if (h.includes("Legal") || h.includes("Concerns") || h.includes("Impact") || h.includes("Fraud") || h.includes("Red Flags") || h.includes("Initiated")) {
                cl = "error-text";
            } else if (!h.includes("Neutral")) {
                cl = "success-text";
            }
            return `<div class="${cl}" style="margin-bottom:10px;">📰 ${h}</div>`;
        }).join("");
    }

    function populateScore(score, capVal) {
        const rcCont = document.getElementById("reasonCodesContainer");
        if (score.reason_codes && score.reason_codes.length > 0) {
            rcCont.innerHTML = score.reason_codes.map(c => `<p>📝 ${c}</p>`).join("");
        } else {
            rcCont.innerHTML = `<p class="success-text">📝 Clean profile. No deductions applied.</p>`;
        }

        document.getElementById("dynamicCapacityCheck").innerText = `✅ Capacity Utils (${capVal}%) applied to qual score`;

        // Render Chart.js Pie Chart
        const labels = Object.keys(score.score_components);
        const dataVals = Object.values(score.score_components);

        const ctx = document.getElementById("scoreChart").getContext("2d");

        // Destroy existing chart if user runs analysis multiple times without refreshing
        if (scoreChartInstance) {
            scoreChartInstance.destroy();
        }

        // Detect current theme to set appropriate text colors
        const isDark = document.documentElement.getAttribute("data-theme") === "dark";
        const textColor = isDark ? "#f1f5f9" : "#334155";

        scoreChartInstance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: dataVals,
                    backgroundColor: [
                        '#3b82f6', // Financial - Primary Accent
                        '#ef4444', // Litigation - Danger
                        '#f59e0b', // Industry - Warning
                        '#10b981'  // Qual - Success
                    ],
                    borderWidth: 2,
                    borderColor: isDark ? '#1e293b' : '#ffffff'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: textColor
                        }
                    }
                }
            }
        });
    }

    function setupDownload(base64Data, companyName) {
        const btn = document.getElementById("downloadCamBtn");

        // Remove previous listeners if any (clone node tactic)
        const newBtn = btn.cloneNode(true);
        btn.parentNode.replaceChild(newBtn, btn);

        newBtn.addEventListener("click", () => {
            const byteCharacters = atob(base64Data);
            const byteNumbers = new Array(byteCharacters.length);
            for (let i = 0; i < byteCharacters.length; i++) {
                byteNumbers[i] = byteCharacters.charCodeAt(i);
            }
            const byteArray = new Uint8Array(byteNumbers);
            const blob = new Blob([byteArray], { type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document" });

            const link = document.createElement('a');
            link.href = window.URL.createObjectURL(blob);
            link.download = `${companyName.replace(/ /g, '_')}_CAM.docx`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        });
    }

    function setupPdfDownload(companyName) {
        const btn = document.getElementById("downloadDashboardPdfBtn");

        // Clone node tactic to prevent multiple listeners
        const newBtn = btn.cloneNode(true);
        btn.parentNode.replaceChild(newBtn, btn);

        newBtn.addEventListener("click", () => {
            const dashboardElement = document.getElementById("resultsSection");
            const opt = {
                margin: 0.5,
                filename: `${companyName.replace(/ /g, '_')}_Dashboard.pdf`,
                image: { type: 'jpeg', quality: 0.98 },
                html2canvas: { scale: 2 },
                jsPDF: { unit: 'in', format: 'a4', orientation: 'portrait' }
            };

            // 1. Store currently active tab so we can restore it later
            const tabContents = document.querySelectorAll(".tab-content");
            const activeTabId = Array.from(tabContents).find(t => t.classList.contains("active"))?.id;

            // 2. Temporarily force all tabs to display so html2pdf captures everything
            tabContents.forEach(tab => {
                tab.style.display = 'block';
                tab.style.opacity = '1';
            });

            // 3. Temporarily disable Dark Mode for the PDF export so the text is crisp and dark
            const wasDark = document.documentElement.getAttribute("data-theme") === "dark";
            if (wasDark) {
                document.documentElement.removeAttribute("data-theme");
            }

            // 4. Generate PDF, then reset tabs and theme back to original state
            html2pdf().set(opt).from(dashboardElement).save().then(() => {
                tabContents.forEach(tab => {
                    tab.style.display = ''; // Remove inline override
                    tab.style.opacity = '';

                    if (tab.id !== activeTabId) {
                        tab.classList.remove('active');
                    }
                });

                // Restore Dark Mode if it was active
                if (wasDark) {
                    document.documentElement.setAttribute("data-theme", "dark");
                }
            });
        });
    }
});
