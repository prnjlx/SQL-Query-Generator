// frontend/app.js
async function generateSQL() {
  const promptInput = document.getElementById('userPrompt').value;
  const resultBox = document.getElementById('resultBox');
  const sqlOutput = document.getElementById('sqlOutput');
  const explanationOutput = document.getElementById('explanationOutput');
  const riskBadge = document.getElementById('riskBadge');
  const impactOutput = document.getElementById('impactOutput');
  const warningOutput = document.getElementById('warningOutput');
  const warningCard = document.getElementById('warningCard');
  
  // Reset copy button state on new search
  const copyBtnText = document.getElementById('copyBtnText');
  copyBtnText.innerText = "Copy Query";

  const suggestionBox = document.getElementById('suggestionBox');
  const suggestionList = document.getElementById('suggestionList');

  if (!promptInput) {
      alert("Please ask a question first!");
      return;
  }

  try {
      const response = await fetch('http://127.0.0.1:8000/api/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ prompt: promptInput })
      });

      const result = await response.json();

      if (result.status === "success") {
          const data = result.data;
          
          sqlOutput.innerText = data.generated_sql;
          explanationOutput.innerText = data.explanation;
          impactOutput.innerText = data.impact_estimate;
          warningOutput.innerText = data.warning_message;

          // --- PROCESS MULTI-TABLE SUGGESTIONS ---
          if (data.suggested_tables && data.suggested_tables.length > 0) {
              suggestionList.innerHTML = ""; 
              data.suggested_tables.forEach(table => {
                  const span = document.createElement('span');
                  span.className = "bg-blue-900 text-blue-200 border border-blue-700 px-3 py-1 rounded-full text-xs font-semibold";
                  span.innerText = table;
                  suggestionList.appendChild(span);
              });
              suggestionBox.classList.remove('hidden');
          } else {
              suggestionBox.classList.add('hidden');
          }

          // --- RISK UI HANDLING ---
          if (data.risk_level === "High") {
              riskBadge.className = "text-xs font-bold py-1 px-3 rounded bg-red-600 text-white";
              riskBadge.innerText = `🚨 ${data.risk_level} Risk Action`;
              warningCard.className = "bg-gray-750 p-4 rounded-lg border-l-4 border-red-500 text-red-400";
          } else if (data.risk_level === "Medium") {
              riskBadge.className = "text-xs font-bold py-1 px-3 rounded bg-yellow-600 text-black";
              riskBadge.innerText = `⚠️ ${data.risk_level} Risk Variant`;
              warningCard.className = "bg-gray-750 p-4 rounded-lg border-l-4 border-yellow-500 text-yellow-400";
          } else {
              riskBadge.className = "text-xs font-bold py-1 px-3 rounded bg-green-600 text-white";
              riskBadge.innerText = `✅ ${data.risk_level} Risk Safety Passed`;
              warningCard.className = "bg-gray-750 p-4 rounded-lg border-l-4 border-green-500 text-green-400";
          }
          
          resultBox.classList.remove('hidden');
      } else {
          alert("Error Processing: " + result.detail);
      }
  } catch (error) {
      console.error("Connection matrix failed:", error);
      alert("Server validation failure. Check terminal backend loop.");
  }
}

// Clipboard Copy Action Functionality
function copySQLToClipboard() {
  const sqlText = document.getElementById('sqlOutput').innerText;
  const copyBtnText = document.getElementById('copyBtnText');

  if (!sqlText) return;

  navigator.clipboard.writeText(sqlText).then(() => {
      copyBtnText.innerText = "Copied! ✅";
      setTimeout(() => {
          copyBtnText.innerText = "Copy Query";
      }, 3000);
  }).catch(err => {
      console.error("Clipboard routing failed: ", err);
  });
}