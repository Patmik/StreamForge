// Adres API Airflow (zmień na swój)
var AIRFLOW_API = "http://localhost:8080/api/v1";
var USERNAME = "airflow"; // Twój login
var PASSWORD = "airflow"; // Twoje hasło

function fetchDags() {
    var xhr = new XMLHttpRequest();
    xhr.open("GET", AIRFLOW_API + "/dags", true);
    xhr.setRequestHeader("Authorization", "Basic " + btoa(USERNAME + ":" + PASSWORD));

    xhr.onreadystatechange = function () {
        if (xhr.readyState === 4) {
            if (xhr.status === 200) {
                var data = JSON.parse(xhr.responseText);
                var table = document.getElementById("dag-table");

                // Wyczyść stare wiersze (zostaw nagłówek)
                while (table.rows.length > 1) {
                    table.deleteRow(1);
                }

                for (var i = 0; i < data.dags.length; i++) {
                    var dag = data.dags[i];
                    var row = document.createElement("tr");

                    // Nazwa DAG
                    var nameCell = document.createElement("td");
                    nameCell.textContent = dag.dag_id;
                    row.appendChild(nameCell);

                    // Status DAG
                    var statusCell = document.createElement("td");
                    if (dag.is_paused) {
                        statusCell.textContent = "Wstrzymany";
                        statusCell.style.color = "red";
                    } else {
                        statusCell.textContent = "Aktywny";
                        statusCell.style.color = "green";
                    }
                    row.appendChild(statusCell);

                    // Przycisk uruchamiania
                    var actionCell = document.createElement("td");
                    var runButton = document.createElement("button");
                    runButton.textContent = "Uruchom";
                    runButton.onclick = (function (dagId) {
                        return function () {
                            triggerDag(dagId);
                        };
                    })(dag.dag_id);
                    actionCell.appendChild(runButton);
                    row.appendChild(actionCell);

                    table.appendChild(row);
                }

            } else {
                console.error("Błąd pobierania DAG-ów:", xhr.status);
            }
        }
    };

    xhr.send();
}

function triggerDag(dagId) {
    var xhr = new XMLHttpRequest();
    xhr.open("POST", AIRFLOW_API + "/dags/" + dagId + "/dagRuns", true);
    xhr.setRequestHeader("Authorization", "Basic " + btoa(USERNAME + ":" + PASSWORD));
    xhr.setRequestHeader("Content-Type", "application/json");

    xhr.onreadystatechange = function () {
        if (xhr.readyState === 4) {
            if (xhr.status === 200 || xhr.status === 201) {
                alert("DAG '" + dagId + "' został uruchomiony");
                fetchDags(); // odśwież listę
            } else {
                alert("Błąd uruchamiania DAG-a: " + xhr.status);
            }
        }
    };

    xhr.send(JSON.stringify({ conf: {} }));
}

// Start i odświeżanie co 5 sekund
fetchDags();
setInterval(fetchDags, 5000);
