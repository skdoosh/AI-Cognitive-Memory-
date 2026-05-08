const API_URL = "http://127.0.0.1:8000";

// --- Navigation Logic ---
const navItems = document.querySelectorAll('.nav-item');
const views = document.querySelectorAll('.view');

navItems.forEach(item => {
    item.addEventListener('click', () => {
        // Update active nav
        navItems.forEach(nav => nav.classList.remove('active'));
        item.classList.add('active');

        // Show target view
        const targetId = item.getAttribute('data-target');
        views.forEach(view => {
            if(view.id === targetId) {
                view.classList.remove('hidden');
            } else {
                view.classList.add('hidden');
            }
        });
    });
});

// --- Chat Logic ---
const chatForm = document.getElementById('chat-form');
const queryInput = document.getElementById('query-input');
const chatHistory = document.getElementById('chat-history');
const sendBtn = document.getElementById('send-btn');

function appendMessage(role, content, context = null) {
    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', role);

    const icon = role === 'user' ? 'fa-user' : 'fa-robot';
    
    let htmlContent = `<p>${content}</p>`;
    
    // Append context sources if available
    if (context && context.length > 0) {
        let sourcesHtml = '<div class="sources-list"><strong>Sources:</strong><br>';
        const uniqueSources = new Set();
        context.forEach(item => {
            const srcStr = `[${item.source}] ${item.source_id || 'unknown'}`;
            uniqueSources.add(srcStr);
        });
        uniqueSources.forEach(src => {
            sourcesHtml += `<span class="source-tag">${src}</span>`;
        });
        sourcesHtml += '</div>';
        htmlContent += sourcesHtml;
    }

    msgDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid ${icon}"></i></div>
        <div class="bubble">${htmlContent}</div>
    `;

    chatHistory.appendChild(msgDiv);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

chatForm.addEventListener('submit', async (e) => {
    e.submitter?.blur(); // fix focus
    e.preventDefault();
    
    const query = queryInput.value.trim();
    if(!query) return;

    // Add user message
    appendMessage('user', query);
    queryInput.value = '';
    
    sendBtn.disabled = true;
    sendBtn.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i>';

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });

        if(!response.ok) throw new Error("API Error");
        
        const data = await response.json();
        appendMessage('assistant', data.answer, data.context);
        
    } catch (err) {
        appendMessage('assistant', "Sorry, I encountered an error connecting to the Memory API.");
    } finally {
        sendBtn.disabled = false;
        sendBtn.innerHTML = '<i class="fa-solid fa-paper-plane"></i>';
        queryInput.focus();
    }
});


// --- Upload Logic ---
const fileInput = document.getElementById('file-upload');
const statusCard = document.getElementById('upload-status');
const statusText = document.getElementById('upload-status-text');

fileInput.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if(!file) return;

    if(file.type !== "application/pdf") {
        alert("Only PDF files are supported!");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    statusCard.classList.remove('hidden');
    statusText.innerText = `Ingesting ${file.name}...`;

    try {
        const response = await fetch(`${API_URL}/ingest`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        if(response.ok) {
            statusText.innerText = `Success! ${data.chunks_added} chunks added from ${file.name}.`;
            // Hide after 3 seconds
            setTimeout(() => statusCard.classList.add('hidden'), 3500);
        } else {
            statusText.innerText = `Error: ${data.detail || 'Upload failed'}`;
        }
    } catch (err) {
        statusText.innerText = "Network error connecting to API.";
    }
    
    // Reset input
    fileInput.value = '';
});


// --- Gmail Sync Logic ---
const syncBtn = document.getElementById('sync-gmail-btn');
const syncStatus = document.getElementById('sync-status');

syncBtn.addEventListener('click', async () => {
    syncBtn.disabled = true;
    syncBtn.innerText = "Syncing...";
    syncStatus.innerText = "";
    syncStatus.className = "status-message";

    try {
        const response = await fetch(`${API_URL}/sync/gmail`, { method: 'POST' });
        const data = await response.json();
        
        if(response.ok) {
            syncStatus.innerText = `Successfully synced ${data.synced_count} emails.`;
            syncStatus.classList.add('success');
        } else {
            syncStatus.innerText = "Sync failed.";
            syncStatus.classList.add('error');
        }
    } catch (err) {
        syncStatus.innerText = "Error connecting to backend API.";
        syncStatus.classList.add('error');
    } finally {
        syncBtn.disabled = false;
        syncBtn.innerText = "Sync Now";
    }
});

// Check API health on load
window.addEventListener('load', async () => {
    try {
        await fetch(`${API_URL}/`);
    } catch (err) {
        console.warn("Backend API not reachable on load. Please run uvicorn.");
        const ind = document.querySelector('.dot');
        ind.classList.remove('online');
        ind.style.backgroundColor = '#ef4444';
        ind.parentElement.innerHTML = ind.outerHTML + " API Offline";
    }
});
