
const themeBtn = document.getElementById("themeSwitcher");

if (themeBtn) {
    themeBtn.addEventListener("click", () => {
        document.body.classList.toggle("dark-mode");
        localStorage.setItem(
            "theme",
            document.body.classList.contains("dark-mode") ? "dark" : "light"
        );
    });

    if (localStorage.getItem("theme") === "dark") {
        document.body.classList.add("dark-mode");
    }
}


const notificationList = document.getElementById("notificationList");

if (notificationList) {
    const sampleNotifications = [
        "Budget Alert: You have exceeded 90% of your budget.",
        "Reminder: Rent is due in 3 days.",
        "New Expense Added Successfully.",
    ];

    sampleNotifications.forEach(msg => {
        const li = document.createElement("li");
        li.textContent = msg;
        notificationList.appendChild(li);
    });
}


const searchInput = document.getElementById("searchExpenses");

if (searchInput) {
    searchInput.addEventListener("keyup", function () {
        const filter = searchInput.value.toLowerCase();
        const rows = document.querySelectorAll("#expenseTable tr");

        rows.forEach((r, i) => {
            if (i === 0) return; // skip header
            r.style.display = r.textContent.toLowerCase().includes(filter)
                ? ""
                : "none";
        });
    });
}


document.querySelectorAll(".sortable th").forEach((header, index) => {
    header.addEventListener("click", () => {
        const table = header.parentNode.parentNode;
        const rowsArray = Array.from(table.querySelectorAll("tr:nth-child(n+2)"));

        rowsArray.sort((rowA, rowB) => {
            const cellA = rowA.children[index].innerText;
            const cellB = rowB.children[index].innerText;

            return cellA.localeCompare(cellB, undefined, { numeric: true });
        });

        rowsArray.forEach(row => table.appendChild(row));
    });
});


if (document.getElementById("spendingChart")) {
    const ctx = document.getElementById("spendingChart").getContext("2d");

    new Chart(ctx, {
        type: "pie",
        data: {
            labels: ["Food", "Transport", "Utilities", "Other"],
            datasets: [
                {
                    data: [150, 50, 100, 80],
                    backgroundColor: ["#2a9d8f", "#e76f51", "#457b9d", "#939393"],
                },
            ],
        }
    });
}
