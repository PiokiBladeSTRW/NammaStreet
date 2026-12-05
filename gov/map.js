(function () {
    // 1. Initialize Leaflet map centered on Bengaluru
    const map = L.map("ward-map").setView([12.9716, 77.5946], 11);

    // CARTO tiles work reliably even when opened locally as a file
    L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", {
        attribution: "© OpenStreetMap contributors © CARTO",
        subdomains: "abcd",
        maxZoom: 20
    }).addTo(map);

    const STATUS_COLORS = {
        "Pending": "#D97706",
        "Pending Resolved": "#2563EB",
        "Resolved": "#059669"
    };

    // 2. Demo ward coordinates & complaints (replace with API data when ready)
    const SAMPLE_WARDS = {
        160: { name: "RR Nagar", coords: [12.9266, 77.5190] },
        168: { name: "Jayanagar", coords: [12.9250, 77.5830] },
        151: { name: "Koramangala", coords: [12.9352, 77.6245] },
        84:  { name: "Whitefield", coords: [12.9698, 77.7500] },
        111: { name: "Shanthala Nagar", coords: [12.9719, 77.6012] }
    };

    const DEMO_COMPLAINTS = [
        { id: "NS-101", ward: 160, title: "Deep pothole near bus stop", status: "Pending", lat: 12.9266, lng: 77.5190 },
        { id: "NS-102", ward: 160, title: "Road cave-in after rain", status: "Resolved", lat: 12.9320, lng: 77.5140 },
        { id: "NS-103", ward: 168, title: "Garbage piling at corner", status: "Pending", lat: 12.9250, lng: 77.5830 },
        { id: "NS-104", ward: 151, title: "Streetlight not working", status: "Pending Resolved", lat: 12.9352, lng: 77.6245 },
        { id: "NS-105", ward: 84,  title: "Sewage overflow on main road", status: "Pending", lat: 12.9698, lng: 77.7500 }
    ];

    const markerLayer = L.layerGroup().addTo(map);

    const wardForm = document.getElementById("ward-form");
    const wardInput = document.getElementById("ward-number");
    const wardReset = document.getElementById("ward-reset");
    const wardFilter = document.getElementById("ward-filter");
    const wardMsg = document.getElementById("ward-message");
    const wardSummary = document.getElementById("ward-summary");
    const wardTitle = document.getElementById("ward-title");
    const wardCounts = document.getElementById("ward-counts");
    const wardProblems = document.getElementById("ward-problems");

    // Populate dropdown with sample wards if it only has "All"
    if (wardFilter && wardFilter.options.length <= 1) {
        Object.keys(SAMPLE_WARDS).forEach(num => {
            const opt = document.createElement("option");
            opt.value = num;
            opt.textContent = `Ward ${num} – ${SAMPLE_WARDS[num].name}`;
            wardFilter.appendChild(opt);
        });
    }

    function renderPins(list) {
        markerLayer.clearLayers();
        list.forEach(c => {
            const color = STATUS_COLORS[c.status] || "#176B50";
            L.circleMarker([c.lat, c.lng], {
                radius: 9,
                color: "#FFFFFF",
                weight: 2,
                fillColor: color,
                fillOpacity: 0.95
            })
            .bindPopup(
                `<strong>${c.id}: ${c.title}</strong><br>` +
                `Ward ${c.ward}<br>` +
                `<span style="color:${color};font-weight:600;">${c.status}</span>`
            )
            .addTo(markerLayer);
        });
    }

    function showWard(wardNum) {
        wardMsg.textContent = "";

        if (!wardNum || wardNum === "all") {
            wardSummary.hidden = true;
            wardProblems.innerHTML = "";
            renderPins(DEMO_COMPLAINTS);
            map.setView([12.9716, 77.5946], 11);
            return;
        }

        const num = parseInt(wardNum, 10);
        if (isNaN(num) || num < 1 || num > 369) {
            wardMsg.textContent = "Please enter a valid ward number between 1 and 369.";
            return;
        }

        const wardInfo = SAMPLE_WARDS[num];
        const wardIssues = DEMO_COMPLAINTS.filter(c => c.ward === num);

        wardSummary.hidden = false;
        wardTitle.textContent = wardInfo ? `Ward ${num} — ${wardInfo.name}` : `Ward ${num}`;
        wardCounts.textContent = `${wardIssues.length} complaint(s) recorded`;

        wardProblems.innerHTML = wardIssues.length
            ? wardIssues.map(c => `<li><strong>${c.id}</strong>: ${c.title} (${c.status})</li>`).join("")
            : "<li>No active complaints in this ward.</li>";

        renderPins(wardIssues);

        if (wardInfo) {
            map.setView(wardInfo.coords, 14);
        } else {
            map.setView([12.9716, 77.5946], 12);
        }
    }

    // 3. Wire up form, reset button, and dropdown
    wardForm.addEventListener("submit", function (e) {
        e.preventDefault();
        showWard(wardInput.value);
    });

    wardReset.addEventListener("click", function () {
        wardInput.value = "";
        wardFilter.value = "all";
        showWard("all");
    });

    wardFilter.addEventListener("change", function () {
        wardInput.value = this.value === "all" ? "" : this.value;
        showWard(this.value);
    });

    // Initial load: show all pins across Bengaluru
    renderPins(DEMO_COMPLAINTS);
})();