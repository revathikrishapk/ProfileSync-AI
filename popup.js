document.getElementById('syncBtn').addEventListener('click', async () => {
  const jobDesc = document.getElementById('jobDesc').value;
  const outputDiv = document.getElementById('output');
  outputDiv.style.display = "block";
  outputDiv.innerText = "Extracting tab context...";

  try {
    // 1. Fetch current active tab info
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab || !tab.id) {
      outputDiv.innerText = "Error: Cannot identify an active browser tab.";
      return;
    }

    // Stop execution on local browser settings pages
    if (tab.url && (tab.url.startsWith('chrome://') || tab.url.startsWith('about:'))) {
      outputDiv.innerText = "Please move to a public webpage (like LinkedIn) before running.";
      return;
    }

    outputDiv.innerText = "Processing semantic sync on backend...";

    // 2. Inject scripting logic to pull text content
    chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => document.body.innerText
    }, async (results) => {
      if (chrome.runtime.lastError) {
        outputDiv.innerText = "Scripting Error: " + chrome.runtime.lastError.message;
        return;
      }

      if (!results || !results[0] || !results[0].result) {
        outputDiv.innerText = "Could not pull text data from this tab layer.";
        return;
      }

      const extractedProfileText = results[0].result;

      // 3. Securely hit local Python server
      try {
        const response = await fetch('http://127.0.0.1:8000/optimize', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ profile: extractedProfileText, job_description: jobDesc })
        });

        if (!response.ok) {
          outputDiv.innerText = `Network Server Error: Status Code ${response.status}`;
          return;
        }

        const payload = await response.json();
        outputDiv.innerText = payload.optimized_resume || "Optimization complete!";
      } catch (networkErr) {
        outputDiv.innerText = "Connection blocked to localhost. Verify main.py terminal is actively running.";
      }
    });

  } catch (globalErr) {
    outputDiv.innerText = "Runtime boundary exception: " + globalErr.message;
  }
});