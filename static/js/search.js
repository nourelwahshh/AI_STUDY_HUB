(function () {
    const input = document.getElementById("liveSearchInput");
    const resultsBox = document.getElementById("liveSearchResults");
    if (!input || !resultsBox) return;

    // Defaults to the notes search API for backward compatibility.
    // Pages can override via data-endpoint / data-detail-url / data-empty-label attributes.
    const endpoint = input.dataset.endpoint || "/notes/api/search/";
    // Use "__ID__" as a placeholder if the id isn't simply appended, e.g. "/resources/__ID__/edit/"
    const detailUrl = input.dataset.detailUrl || "/notes/";
    const emptyLabel = input.dataset.emptyLabel || "No results found";

    let timer = null;

    input.addEventListener("input", function () {
        clearTimeout(timer);
        const query = input.value.trim();

        if (query.length === 0) {
            resultsBox.innerHTML = "";
            resultsBox.classList.add("d-none");
            return;
        }

        timer = setTimeout(function () {
            fetch(`${endpoint}?q=${encodeURIComponent(query)}`)
                .then((res) => res.json())
                .then((data) => {
                    resultsBox.innerHTML = "";
                    if (data.results.length === 0) {
                        resultsBox.innerHTML = `<div class="list-group-item">${emptyLabel}</div>`;
                    } else {
                        data.results.forEach((item) => {
                            const label = item.category || item.type || "";
                            const el = document.createElement("a");
                            el.href = detailUrl.includes("__ID__")
                                ? detailUrl.replace("__ID__", item.id)
                                : `${detailUrl}${item.id}/`;
                            el.className = "list-group-item list-group-item-action";
                            el.innerHTML = `<strong>${item.title}</strong> <span class="text-muted small">(${label})</span>`;
                            resultsBox.appendChild(el);
                        });
                    }
                    resultsBox.classList.remove("d-none");
                });
        }, 250);
    });

    document.addEventListener("click", function (e) {
        if (!resultsBox.contains(e.target) && e.target !== input) {
            resultsBox.classList.add("d-none");
        }
    });
})();
