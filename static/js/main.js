
// GABTECH GPA & CGPA CALCULATOR
// Main JavaScript file

document.addEventListener("DOMContentLoaded", () => {

    // Automatically dismiss flash messages
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach((alert) => {

        setTimeout(() => {

            alert.style.transition = "opacity 0.5s ease";
            alert.style.opacity = "0";

            setTimeout(() => {
                alert.remove();
            }, 500);

        }, 4000);

    });

    // Highlight active dashboard navigation link
    const links = document.querySelectorAll(".sidebar-link");

    links.forEach((link) => {

        link.addEventListener("click", () => {

            links.forEach((item) => {
                item.classList.remove("active");
            });

            link.classList.add("active");

        });

    });


    // Grade Distribution Chart
    const gradeCanvas = document.getElementById("gradeChart");

    if (gradeCanvas && typeof Chart !== "undefined") {
        new Chart(gradeCanvas, {
            type: "doughnut",

            data: {
                labels: ["A", "B", "C", "D", "E", "F"],

                datasets: [{
                    label: "Number of Courses",
                    data: Object.values(
                        analyticsData.grade_distribution
                    ),
                    borderWidth: 2
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: true,

                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            color: "#f1f3fa"
                        }
                    }
                }
            }
        });
    }

    // Semester GPA Performance Chart
    const gpaCanvas = document.getElementById("gpaChart");

    if (gpaCanvas && typeof Chart !== "undefined") {
        new Chart(gpaCanvas, {
            type: "line",

            data: {
                labels: analyticsData.semester_labels,

                datasets: [{
                    label: "Semester GPA",
                    data: analyticsData.semester_gpas,
                    tension: 0.35,
                    fill: false,
                    borderWidth: 3
                }]
            },

            options: {
                responsive: true,

                scales: {
                    y: {
                        beginAtZero: true,
                        max: 5,
                        ticks: {
                            color: "#f1f3fa"
                        },
                        grid: {
                            color: "rgba(255,255,255,0.08)"
                        }
                    },

                    x: {
                        ticks: {
                            color: "#f1f3fa"
                        },
                        grid: {
                            display: false
                        }
                    }
                },

                plugins: {
                    legend: {
                        labels: {
                            color: "#f1f3fa"
                        }
                    }
                }
            }
        });
    }

});