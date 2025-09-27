document.getElementById('symptomForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    const symptoms = document.getElementById('symptoms').value;
    const res = await fetch('/log', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ symptoms })
    });
    const data = await res.json();
    const resultDiv = document.getElementById('result');
    resultDiv.style.display = 'block';
    resultDiv.innerHTML = `<strong>Suggestion:</strong> ${data.suggestion}<br><em>Reasoning:</em> ${data.reasoning}`;
    // Add to history
    const history = document.getElementById('history');
    const li = document.createElement('li');
    li.innerHTML = `<strong>Symptoms:</strong> ${data.symptoms}<br><strong>Suggestion:</strong> ${data.suggestion}<br><em>Reasoning:</em> ${data.reasoning}`;
    history.insertBefore(li, history.firstChild);
    document.getElementById('symptomForm').reset();
});
