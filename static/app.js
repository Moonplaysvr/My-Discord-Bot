let models = [];
let activeModelId = '';

async function fetchModels() {
    try {
        const response = await fetch('/api/models');
        const data = await response.json();
        models = data.models;
        activeModelId = data.active_model;
        renderModels();
        updateActiveModelDisplay();
    } catch (error) {
        console.error('Error fetching models:', error);
        showToast('Failed to load models', 'error');
    }
}

async function fetchFilterStatus() {
    try {
        const response = await fetch('/api/filter');
        const data = await response.json();
        document.getElementById('filter-toggle').checked = data.enabled;
        document.getElementById('strictness-select').value = data.strictness;
        updateFilterStatusDisplay(data);
    } catch (error) {
        console.error('Error fetching filter status:', error);
    }
}

function updateFilterStatusDisplay(data) {
    const statusEl = document.getElementById('filter-status');
    statusEl.innerHTML = `
        <span style="color: ${data.enabled ? '#28a745' : '#dc3545'}">
            ${data.enabled ? 'Enabled' : 'Disabled'}
        </span>
        <span style="color: #a0a0a0; margin-left: 10px;">
            (${data.strictness})
        </span>
    `;
}

function updateActiveModelDisplay() {
    const model = models.find(m => m.id === activeModelId);
    if (model) {
        document.getElementById('active-model-display').textContent = model.name;
    }
}

function renderModels() {
    const grid = document.getElementById('models-grid');
    
    if (models.length === 0) {
        grid.innerHTML = '<p>No models available. Add one to get started!</p>';
        return;
    }
    
    grid.innerHTML = models.map(model => `
        <div class="model-card ${model.id === activeModelId ? 'active' : ''}">
            <h3>${escapeHtml(model.name)}</h3>
            <div class="model-id">${escapeHtml(model.id)}</div>
            <div class="personality">${escapeHtml(model.personality)}</div>
            <div class="meta">
                <span>Temp: ${model.temperature}</span>
                <span>Tokens: ${model.max_tokens}</span>
            </div>
            <div class="actions">
                ${model.id !== activeModelId ? 
                    `<button class="btn btn-primary btn-small" onclick="selectModel('${model.id}')">Select</button>` : 
                    ''
                }
                <button class="btn btn-secondary btn-small" onclick="editModel('${model.id}')">Edit</button>
                ${model.id !== 'default' ? 
                    `<button class="btn btn-danger btn-small" onclick="deleteModel('${model.id}')">Delete</button>` : 
                    ''
                }
            </div>
        </div>
    `).join('');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

async function selectModel(modelId) {
    try {
        const response = await fetch(`/api/models/${modelId}/select`, {
            method: 'POST'
        });
        
        if (response.ok) {
            activeModelId = modelId;
            renderModels();
            updateActiveModelDisplay();
            showToast('Model selected successfully', 'success');
        } else {
            throw new Error('Failed to select model');
        }
    } catch (error) {
        console.error('Error selecting model:', error);
        showToast('Failed to select model', 'error');
    }
}

async function deleteModel(modelId) {
    if (!confirm('Are you sure you want to delete this model?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/models/${modelId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            models = models.filter(m => m.id !== modelId);
            renderModels();
            showToast('Model deleted successfully', 'success');
        } else {
            throw new Error('Failed to delete model');
        }
    } catch (error) {
        console.error('Error deleting model:', error);
        showToast('Failed to delete model', 'error');
    }
}

function showAddModal() {
    document.getElementById('add-modal').classList.add('active');
    document.getElementById('add-model-form').reset();
}

function hideAddModal() {
    document.getElementById('add-modal').classList.remove('active');
}

async function addModel(event) {
    event.preventDefault();
    
    const modelData = {
        id: document.getElementById('model-id').value.toLowerCase().replace(/\s+/g, '_'),
        name: document.getElementById('model-name').value,
        personality: document.getElementById('model-personality').value,
        temperature: parseFloat(document.getElementById('model-temperature').value),
        max_tokens: parseInt(document.getElementById('model-tokens').value)
    };
    
    try {
        const response = await fetch('/api/models', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(modelData)
        });
        
        if (response.ok) {
            const data = await response.json();
            models.push(data.model);
            renderModels();
            hideAddModal();
            showToast('Model added successfully', 'success');
        } else {
            throw new Error('Failed to add model');
        }
    } catch (error) {
        console.error('Error adding model:', error);
        showToast('Failed to add model', 'error');
    }
}

function editModel(modelId) {
    const model = models.find(m => m.id === modelId);
    if (!model) return;
    
    document.getElementById('edit-model-id').value = model.id;
    document.getElementById('edit-model-name').value = model.name;
    document.getElementById('edit-model-personality').value = model.personality;
    document.getElementById('edit-model-temperature').value = model.temperature;
    document.getElementById('edit-model-tokens').value = model.max_tokens;
    
    document.getElementById('edit-modal').classList.add('active');
}

function hideEditModal() {
    document.getElementById('edit-modal').classList.remove('active');
}

async function updateModel(event) {
    event.preventDefault();
    
    const modelId = document.getElementById('edit-model-id').value;
    const modelData = {
        name: document.getElementById('edit-model-name').value,
        personality: document.getElementById('edit-model-personality').value,
        temperature: parseFloat(document.getElementById('edit-model-temperature').value),
        max_tokens: parseInt(document.getElementById('edit-model-tokens').value)
    };
    
    try {
        const response = await fetch(`/api/models/${modelId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(modelData)
        });
        
        if (response.ok) {
            const data = await response.json();
            const index = models.findIndex(m => m.id === modelId);
            if (index !== -1) {
                models[index] = data.model;
            }
            renderModels();
            hideEditModal();
            showToast('Model updated successfully', 'success');
        } else {
            throw new Error('Failed to update model');
        }
    } catch (error) {
        console.error('Error updating model:', error);
        showToast('Failed to update model', 'error');
    }
}

async function toggleFilter() {
    const enabled = document.getElementById('filter-toggle').checked;
    
    try {
        const response = await fetch('/api/filter', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ enabled })
        });
        
        if (response.ok) {
            const data = await response.json();
            updateFilterStatusDisplay(data);
            showToast(`Filter ${enabled ? 'enabled' : 'disabled'}`, 'success');
        }
    } catch (error) {
        console.error('Error toggling filter:', error);
        showToast('Failed to update filter', 'error');
    }
}

async function setStrictness() {
    const strictness = document.getElementById('strictness-select').value;
    
    try {
        const response = await fetch('/api/filter', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ strictness })
        });
        
        if (response.ok) {
            const data = await response.json();
            updateFilterStatusDisplay(data);
            showToast(`Strictness set to ${strictness}`, 'success');
        }
    } catch (error) {
        console.error('Error setting strictness:', error);
        showToast('Failed to update strictness', 'error');
    }
}

async function checkBotStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        const statusEl = document.getElementById('bot-status');
        if (data.bot_running) {
            statusEl.classList.add('online');
            statusEl.classList.remove('offline');
            statusEl.querySelector('.text').textContent = 'Online';
        } else {
            statusEl.classList.add('offline');
            statusEl.classList.remove('online');
            statusEl.querySelector('.text').textContent = 'Offline';
        }
    } catch (error) {
        console.error('Error checking bot status:', error);
    }
}

function showToast(message, type) {
    let toast = document.querySelector('.toast');
    if (!toast) {
        toast = document.createElement('div');
        toast.className = 'toast';
        document.body.appendChild(toast);
    }
    
    toast.textContent = message;
    toast.className = `toast ${type}`;
    
    setTimeout(() => toast.classList.add('show'), 10);
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

document.addEventListener('DOMContentLoaded', () => {
    fetchModels();
    fetchFilterStatus();
    checkBotStatus();
    
    setInterval(checkBotStatus, 30000);
});
