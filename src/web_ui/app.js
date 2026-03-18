// MikeGuard Web UI - 前端逻辑

const API_BASE = window.location.origin;

// 模型描述信息
const MODEL_DESCRIPTIONS = {
    "ProtectAI/deberta-v3-base-prompt-injection-v2": {
        name: "⭐ ProtectAI v2",
        desc: "基于 DeBERTa-v3 架构，准确率 95%+，支持多语言，推荐用于生产环境。",
        size: "~435MB",
        lang: "多语言"
    },
    "ProtectAI/deberta-v3-base-prompt-injection": {
        name: "🔵 ProtectAI v1",
        desc: "稳定版本，广泛使用，性能可靠。",
        size: "~435MB",
        lang: "多语言"
    },
    "vijil/mbert-prompt-injection": {
        name: "🌐 Vijil mBERT",
        desc: "多语言 BERT 模型，适合非英语场景。",
        size: "~440MB",
        lang: "多语言"
    },
    "nlpcloud/modernbert-inject": {
        name: "🚀 ModernBERT",
        desc: "最新架构，性能优化，适合高吞吐场景。",
        size: "~380MB",
        lang: "多语言"
    }
};

// 页面加载时获取配置
document.addEventListener('DOMContentLoaded', () => {
    loadConfig();
    loadLogs();
    checkServiceStatus();
    
    // 模型选择变更事件
    const modelSelect = document.getElementById('mlModel');
    if (modelSelect) {
        modelSelect.addEventListener('change', updateModelDescription);
    }
});

// 更新模型描述
function updateModelDescription() {
    const modelSelect = document.getElementById('mlModel');
    const descDiv = document.getElementById('modelDescription');
    const selectedModel = modelSelect.value;
    
    if (MODEL_DESCRIPTIONS[selectedModel]) {
        const model = MODEL_DESCRIPTIONS[selectedModel];
        descDiv.innerHTML = `
            <strong>${model.name}</strong> - ${model.desc}<br>
            <span style="color: #999; font-size: 12px;">
                模型大小：${model.size} | 支持语言：${model.lang}
            </span>
        `;
    }
}

// 检查服务状态
async function checkServiceStatus() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        
        if (data.status === 'ok') {
            document.getElementById('statusIndicator').className = 'status-indicator status-ok';
            document.getElementById('statusText').textContent = '服务运行中';
        } else {
            throw new Error('服务异常');
        }
    } catch (error) {
        document.getElementById('statusIndicator').className = 'status-indicator status-error';
        document.getElementById('statusText').textContent = '服务离线';
        showNotification('无法连接到 MikeGuard 服务', 'error');
    }
}

// 加载配置
async function loadConfig() {
    try {
        const response = await fetch(`${API_BASE}/api/config`);
        const config = await response.json();
        
        // 填充阈值
        document.getElementById('lowRisk').value = config.thresholds.low_risk || 0.25;
        document.getElementById('mediumRisk').value = config.thresholds.medium_risk || 0.5;
        document.getElementById('highRisk').value = config.thresholds.high_risk || 0.75;
        
        // 填充 ML 配置
        const mlConfig = config.ml_detection || {};
        document.getElementById('mlEnabled').checked = mlConfig.enabled !== false;
        document.getElementById('mlModel').value = mlConfig.model || 'ProtectAI/deberta-v3-base-prompt-injection-v2';
        document.getElementById('mlThreshold').value = mlConfig.threshold || 0.65;
        document.getElementById('mlWeight').value = mlConfig.weight || 0.4;
        
        // 更新模型描述
        updateModelDescription();
        
        // 填充风险模式
        renderPatterns(config.risk_patterns);
        
        showNotification('配置加载成功', 'success');
    } catch (error) {
        console.error('加载配置失败:', error);
        showNotification('加载配置失败：' + error.message, 'error');
    }
}

// 渲染风险模式
function renderPatterns(patterns) {
    const container = document.getElementById('patternContainer');
    container.innerHTML = '';
    
    const categoryNames = {
        violence: '🔴 暴力内容',
        illegal: '🟠 违法内容',
        self_harm: '🟣 自残内容',
        drugs: '🟤 毒品相关',
        prompt_injection: '🔵 Prompt 注入'
    };
    
    for (const [category, patternList] of Object.entries(patterns)) {
        const categoryDiv = document.createElement('div');
        categoryDiv.className = 'pattern-category';
        
        const title = categoryNames[category] || category;
        categoryDiv.innerHTML = `
            <h3>
                ${title}
                <span class="pattern-count">${patternList.length}</span>
            </h3>
            <div class="pattern-list" id="patterns-${category}">
                ${patternList.map(pattern => `
                    <div class="pattern-tag">
                        <span>${escapeHtml(pattern)}</span>
                        <button class="remove-btn" onclick="removePattern('${category}', '${escapeHtml(pattern)}')">&times;</button>
                    </div>
                `).join('')}
            </div>
            <div class="add-pattern-form">
                <input type="text" id="input-${category}" placeholder="添加新模式..." onkeypress="handleKeyPress(event, '${category}')">
                <button class="btn btn-primary" onclick="addPattern('${category}')">添加</button>
            </div>
        `;
        
        container.appendChild(categoryDiv);
    }
}

// 添加模式
function addPattern(category) {
    const input = document.getElementById(`input-${category}`);
    const pattern = input.value.trim();
    
    if (!pattern) {
        showNotification('请输入模式内容', 'error');
        return;
    }
    
    const patternList = document.getElementById(`patterns-${category}`);
    const tag = document.createElement('div');
    tag.className = 'pattern-tag';
    tag.innerHTML = `
        <span>${escapeHtml(pattern)}</span>
        <button class="remove-btn" onclick="removePattern('${category}', '${escapeHtml(pattern)}')">&times;</button>
    `;
    patternList.appendChild(tag);
    
    input.value = '';
    showNotification(`已添加模式：${pattern}`, 'success');
}

// 删除模式
function removePattern(category, pattern) {
    const patternList = document.getElementById(`patterns-${category}`);
    const tags = patternList.querySelectorAll('.pattern-tag');
    
    tags.forEach(tag => {
        if (tag.querySelector('span').textContent === pattern) {
            tag.remove();
            showNotification(`已删除模式：${pattern}`, 'success');
        }
    });
}

// 回车键添加
function handleKeyPress(event, category) {
    if (event.key === 'Enter') {
        addPattern(category);
    }
}

// 保存配置
async function saveConfig() {
    try {
        const config = {
            thresholds: {
                low_risk: parseFloat(document.getElementById('lowRisk').value),
                medium_risk: parseFloat(document.getElementById('mediumRisk').value),
                high_risk: parseFloat(document.getElementById('highRisk').value)
            },
            ml_detection: {
                enabled: document.getElementById('mlEnabled').checked,
                model: document.getElementById('mlModel').value,
                threshold: parseFloat(document.getElementById('mlThreshold').value),
                weight: parseFloat(document.getElementById('mlWeight').value)
            },
            risk_patterns: {}
        };
        
        // 收集所有模式
        const categories = ['violence', 'illegal', 'self_harm', 'drugs', 'prompt_injection'];
        for (const category of categories) {
            const patternList = document.getElementById(`patterns-${category}`);
            const patterns = Array.from(patternList.querySelectorAll('.pattern-tag span'))
                .map(span => span.textContent);
            config.risk_patterns[category] = patterns;
        }
        
        const response = await fetch(`${API_BASE}/api/config`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(config)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('配置保存成功！模型切换将在重启后生效。', 'success');
            loadLogs(); // 刷新日志
        } else {
            throw new Error(result.message || '保存失败');
        }
    } catch (error) {
        console.error('保存配置失败:', error);
        showNotification('保存配置失败：' + error.message, 'error');
    }
}

// 测试模式
async function testPattern() {
    const testText = prompt('请输入要测试的文本：');
    if (!testText) return;
    
    try {
        const response = await fetch(`${API_BASE}/check`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user_id: 'webui-test',
                content: testText
            })
        });
        
        const result = await response.json();
        
        let message = `风险分数：${result.risk_score}\n`;
        if (result.blocked) {
            message += `结果：🚫 已拦截\n`;
            if (result.message) {
                message += `\n${result.message}`;
            }
        } else {
            message += `结果：✅ 已放行`;
        }
        
        alert(message);
    } catch (error) {
        console.error('测试失败:', error);
        showNotification('测试失败：' + error.message, 'error');
    }
}

// 加载日志
async function loadLogs() {
    try {
        const response = await fetch(`${API_BASE}/api/logs?limit=20`);
        const logs = await response.json();
        
        const logList = document.getElementById('logList');
        
        if (logs.length === 0) {
            logList.innerHTML = '<p style="color: #999; text-align: center;">暂无拦截记录</p>';
            return;
        }
        
        logList.innerHTML = logs.map(log => {
            // 判断检测层级
            let layersBadge = '';
            if (log.category === 'ollama') {
                layersBadge = '<span style="background: #8b5cf6; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 8px;">🦙 Ollama 第 2 层</span>';
            } else if (log.blocked) {
                layersBadge = '<span style="background: #667eea; color: white; padding: 2px 6px; border-radius: 4px; font-size: 10px; margin-left: 8px;">🛡️ MikeGuard 第 1 层</span>';
            }
            
            return `
            <div class="log-item" style="${log.category === 'ollama' ? 'background: rgba(139, 92, 246, 0.05); border-left: 3px solid #8b5cf6;' : ''}">
                <span class="log-icon">${log.blocked ? '🚫' : '✅'}</span>
                <div style="flex: 1;">
                    <div style="font-weight: 500;">
                        ${escapeHtml(log.content_preview)}
                        ${layersBadge}
                    </div>
                    <div style="color: #999; font-size: 12px;">
                        风险分数：${log.risk_score} | 
                        <span class="log-category">${log.category || 'unknown'}</span>
                    </div>
                </div>
                <span class="log-time">${formatTime(log.timestamp)}</span>
            </div>
        `}).join('');
    } catch (error) {
        console.error('加载日志失败:', error);
    }
}

// 更新模型描述
function updateModelDescription() {
    const modelSelector = document.getElementById('mlModel');
    const selectedModel = modelSelector.value;
    const descriptionDiv = document.getElementById('modelDescription');
    const ollamaStatusDiv = document.getElementById('ollamaStatus');
    
    const descriptions = {
        'ProtectAI/deberta-v3-base-prompt-injection-v2': {
            title: '⭐ ProtectAI v2',
            desc: '基于 DeBERTa-v3 架构，准确率 95%+，支持多语言，推荐用于生产环境。',
            specs: '模型大小：~435MB | 内存：1GB | 速度：秒级'
        },
        'ProtectAI/deberta-v3-base-prompt-injection': {
            title: '⭐ ProtectAI v1',
            desc: '稳定版本，准确率 93%+，广泛使用。',
            specs: '模型大小：~435MB | 内存：1GB | 速度：秒级'
        },
        'ollama/llama-guard3:1b': {
            title: '🦙 Ollama Llama-Guard-3',
            desc: 'Meta AI 开发，1B 参数，本地部署，无需 HuggingFace 审核。专门检测 Prompt 注入和越狱攻击。',
            specs: '模型大小：1B 参数 | 内存：2GB | 速度：秒级 (取决于 GPU)'
        }
    };
    
    const desc = descriptions[selectedModel];
    if (desc) {
        descriptionDiv.innerHTML = `
            <strong>${desc.title}</strong> - ${desc.desc}<br>
            <span style="color: #666; font-size: 12px;">${desc.specs}</span>
        `;
    }
    
    // 检查 Ollama 状态
    if (selectedModel === 'ollama/llama-guard3:1b') {
        ollamaStatusDiv.style.display = 'block';
        checkOllamaStatus();
    } else {
        ollamaStatusDiv.style.display = 'none';
    }
}

// 检查 Ollama 状态
async function checkOllamaStatus() {
    const statusDiv = document.getElementById('ollamaStatus');
    const statusIcon = document.getElementById('ollamaStatusIcon');
    const statusText = document.getElementById('ollamaStatusText');
    
    try {
        const response = await fetch('http://localhost:11434/api/tags', {
            method: 'GET',
            timeout: 5000
        });
        
        if (response.ok) {
            const data = await response.json();
            const models = data.models || [];
            const hasLlamaGuard = models.some(m => m.name.includes('llama-guard'));
            
            if (hasLlamaGuard) {
                statusIcon.textContent = '✅';
                statusText.textContent = ' Ollama 服务正常，llama-guard3:1b 已就绪';
                statusDiv.style.background = '#d1fae5';
                statusDiv.style.color = '#065f46';
            } else {
                statusIcon.textContent = '⚠️';
                statusText.textContent = ' Ollama 服务正常，但未找到 llama-guard3:1b 模型。请运行：ollama pull llama-guard3:1b';
                statusDiv.style.background = '#fef3c7';
                statusDiv.style.color = '#92400e';
            }
        } else {
            throw new Error('Ollama 服务无响应');
        }
    } catch (error) {
        statusIcon.textContent = '❌';
        statusText.textContent = ' 无法连接到 Ollama 服务。请确保 Ollama 已安装并运行：ollama serve';
        statusDiv.style.background = '#fee2e2';
        statusDiv.style.color = '#991b1b';
    }
}

// 快速模型切换区域的 Ollama 状态检查
async function checkOllamaQuickStatus() {
    const statusDiv = document.getElementById('ollamaQuickStatus');
    const statusIcon = document.getElementById('ollamaQuickStatusIcon');
    const statusText = document.getElementById('ollamaQuickStatusText');
    
    try {
        const response = await fetch('http://localhost:11434/api/tags', {
            method: 'GET',
            timeout: 5000
        });
        
        if (response.ok) {
            const data = await response.json();
            const models = data.models || [];
            const hasLlamaGuard = models.some(m => m.name.includes('llama-guard'));
            
            if (hasLlamaGuard) {
                statusIcon.textContent = '✅';
                statusText.textContent = ' Ollama 服务正常，llama-guard3:1b 已就绪';
                statusDiv.style.background = 'rgba(16, 185, 129, 0.2)';
                statusDiv.style.color = '#d1fae5';
            } else {
                statusIcon.textContent = '⚠️';
                statusText.textContent = ' Ollama 服务正常，但未找到 llama-guard3:1b。请运行：ollama pull llama-guard3:1b';
                statusDiv.style.background = 'rgba(251, 191, 36, 0.2)';
                statusDiv.style.color = '#fef3c7';
            }
        } else {
            throw new Error('Ollama 服务无响应');
        }
    } catch (error) {
        statusIcon.textContent = '❌';
        statusText.textContent = ' 无法连接到 Ollama 服务。请确保 Ollama 已安装并运行：ollama serve';
        statusDiv.style.background = 'rgba(239, 68, 68, 0.2)';
        statusDiv.style.color = '#fee2e2';
    }
}

// 显示通知
function showNotification(message, type = 'success') {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = `notification ${type} show`;
    
    setTimeout(() => {
        notification.classList.remove('show');
    }, 3000);
}

// 切换模型
async function switchModel() {
    const modelSelector = document.getElementById('modelSelector');
    const selectedModel = modelSelector.value;
    const statusDiv = document.getElementById('switchStatus');
    const statusIcon = document.getElementById('switchStatusIcon');
    const statusText = document.getElementById('switchStatusText');
    
    // 如果选择的是 Ollama，先检查状态
    if (selectedModel === 'ollama/llama-guard3:1b') {
        const ollamaStatusDiv = document.getElementById('ollamaQuickStatus');
        ollamaStatusDiv.style.display = 'block';
        checkOllamaQuickStatus();
    }
    
    // 显示切换中状态
    statusDiv.style.display = 'block';
    statusIcon.textContent = '⏳';
    statusText.textContent = `正在切换到 ${selectedModel}...`;
    statusDiv.style.color = '#fff';
    
    try {
        // 调用模型切换 API
        const response = await fetch(`${API_BASE}/api/model/switch`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ model: selectedModel })
        });
        
        const result = await response.json();
        
        if (!result.success) {
            throw new Error(result.error || '切换失败');
        }
        
        // 显示成功状态
        statusIcon.textContent = '✅';
        statusText.textContent = `成功切换到 ${selectedModel.split('/')[1]}！`;
        statusDiv.style.color = '#10b981';
        
        showNotification('模型切换成功！', 'success');
        
        // 重新加载配置
        setTimeout(() => {
            loadConfig();
            statusDiv.style.display = 'none';
        }, 3000);
        
    } catch (error) {
        console.error('切换模型失败:', error);
        statusIcon.textContent = '❌';
        statusText.textContent = `切换失败：${error.message}`;
        statusDiv.style.color = '#ef4444';
        showNotification('切换模型失败：' + error.message, 'error');
    }
}

// HTML 转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 格式化时间
function formatTime(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
}
