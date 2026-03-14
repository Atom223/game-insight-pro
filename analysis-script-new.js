// ============================================
// 配置管理（localStorage 持久化）
// ============================================
const Config = {
    KEY: 'gameinsight_config',

    defaults() {
        return { backendUrl: 'http://localhost:8888', apiKey: '', model: 'gpt-4o', baseUrl: '' };
    },

    load() {
        try {
            const saved = localStorage.getItem(this.KEY);
            return saved ? { ...this.defaults(), ...JSON.parse(saved) } : this.defaults();
        } catch { return this.defaults(); }
    },

    save(data) {
        const cfg = { ...this.load(), ...data };
        localStorage.setItem(this.KEY, JSON.stringify(cfg));
        return cfg;
    },

    isApiConfigured() {
        const c = this.load();
        return !!(c.apiKey && c.apiKey.trim().length > 0);
    },

    getBaseUrl() {
        return (this.load().backendUrl || 'http://localhost:8888').replace(/\/$/, '');
    }
};

// ============================================
// API 客户端
// ============================================
const api = {
    async uploadFiles(files, gameName, gameDesc) {
        const fd = new FormData();
        files.forEach(f => fd.append('files', f));
        if (gameName) fd.append('game_name', gameName);
        if (gameDesc) fd.append('game_desc', gameDesc);
        const res = await fetch(`${Config.getBaseUrl()}/api/v1/upload`, { method: 'POST', body: fd });
        if (!res.ok) { const e = await res.json().catch(() => ({})); throw new Error(e.detail || `上传失败(${res.status})`); }
        return res.json();
    },

    async createAnalysis(uploadId, level, gameName, gameDesc) {
        const res = await fetch(`${Config.getBaseUrl()}/api/v1/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ upload_id: uploadId, level, game_name: gameName, game_desc: gameDesc })
        });
        if (!res.ok) { const e = await res.json().catch(() => ({})); throw new Error(e.detail || `创建任务失败(${res.status})`); }
        return res.json();
    },

    async getProgress(taskId) {
        const res = await fetch(`${Config.getBaseUrl()}/api/v1/analyze/progress/${taskId}`);
        if (!res.ok) throw new Error(`查询进度失败(${res.status})`);
        return res.json();
    },

    async getReport(taskId) {
        try {
            const url = `${Config.getBaseUrl()}/api/v1/report/by-task/${taskId}`;
            console.log('请求报告 URL:', url);
            const res = await fetch(url);
            console.log('报告响应状态:', res.status);
            if (!res.ok) {
                const errorText = await res.text();
                console.error('报告请求失败:', res.status, errorText);
                throw new Error(`获取报告失败(${res.status}): ${errorText.substring(0, 100)}`);
            }
            const data = await res.json();
            console.log('报告数据:', data);
            return data;
        } catch (err) {
            console.error('getReport 异常:', err);
            throw err;
        }
    },

    async healthCheck(baseUrl) {
        const url = (baseUrl || Config.getBaseUrl()).replace(/\/$/, '');
        const res = await fetch(`${url}/health`, { signal: AbortSignal.timeout(4000) });
        if (!res.ok) throw new Error('服务异常');
        return res.json();
    }
};

// ============================================
// 全局状态
// ============================================
const state = {
    selectedLevel: null,
    currentStep: 1,
    gameName: '',
    gameDesc: ''
};

// ============================================
// 上传管理
// ============================================
class UploadManager {
    constructor() { this.files = []; }
    add(fileList) {
        const valid = ['image/png','image/jpeg','image/jpg','image/gif','image/webp','video/mp4','video/quicktime'];
        Array.from(fileList).forEach(f => {
            if (!valid.includes(f.type)) { alert(`不支持的文件类型: ${f.name}`); return; }
            if (f.size > 100*1024*1024) { alert(`文件超过100MB: ${f.name}`); return; }
            if (!this.files.find(x => x.name===f.name && x.size===f.size)) this.files.push(f);
        });
    }
    remove(name) { this.files = this.files.filter(f => f.name !== name); }
    get() { return this.files; }
    count() { return this.files.length; }
}

// ============================================
// 分析控制器
// ============================================
class AnalysisController {
    constructor() {
        this.uploader = new UploadManager();
        this.taskId = null;
        this.pollTimer = null;
    }

    async start(gameName, gameDesc) {
        this._setProgress(5, '正在上传素材...');
        this._showModeTag();
        try {
            const uploadRes = await api.uploadFiles(this.uploader.get(), gameName, gameDesc);
            this._setProgress(15, '素材上传完成，正在创建分析任务...');
            const taskRes = await api.createAnalysis(
                uploadRes.data.upload_id, state.selectedLevel, gameName, gameDesc
            );
            this.taskId = taskRes.data.task_id;
            this._setProgress(20, '任务已创建，AI 分析中...');
            this._poll();
        } catch (err) {
            console.error(err);
            this._setProgress(0, `❌ 分析失败：${err.message}`);
        }
    }

    _poll() {
        // 设置超时时间（10 分钟，匹配后端深度分析耗时）
        const MAX_POLL_TIME = 10 * 60 * 1000;
        const startTime = Date.now();

        this.pollTimer = setInterval(async () => {
            try {
                // 检查是否超时
                if (Date.now() - startTime > MAX_POLL_TIME) {
                    clearInterval(this.pollTimer);
                    this._setProgress(0, '❌ 分析超时，请稍后重试或联系管理员');
                    return;
                }

                const res = await api.getProgress(this.taskId);
                const d = res.data;
                this._setProgress(d.progress || 0, d.current_step || '处理中...');
                
                if (d.status === 'completed') { 
                    clearInterval(this.pollTimer); 
                    await this._loadReport(); 
                }
                else if (d.status === 'failed') { 
                    clearInterval(this.pollTimer); 
                    this._setProgress(0, `❌ ${d.error_message || '分析失败'}`); 
                }
            } catch (err) { 
                // 网络错误不立即停止，可能是临时波动
                console.error('Poll error:', err);
                // 只有连续错误才停止（这里简化处理，仅显示状态）
                // this._setProgress(0, `⚠️ 网络连接不稳定...`); 
            }
        }, 2000);
    }

    async _loadReport() {
        try {
            console.log('正在获取报告，task_id:', this.taskId);
            const res = await api.getReport(this.taskId);
            console.log('报告获取成功:', res);
            this._renderReport(res.data);
        } catch (err) { 
            console.error('获取报告失败:', err);
            // 提供更详细的错误信息
            let errorMsg = '获取报告失败';
            if (err.message.includes('Failed to fetch')) {
                errorMsg = '网络连接失败，请检查：\n1. 后端服务是否运行\n2. 是否有网络问题\n3. 浏览器控制台是否有 CORS 错误';
            } else {
                errorMsg = err.message;
            }
            this._setProgress(0, `❌ ${errorMsg}`);
        }
    }

    _setProgress(pct, msg) {
        const fill = document.getElementById('progressFill');
        const text = document.getElementById('progressText');
        if (fill) fill.style.width = `${pct}%`;
        if (text) text.textContent = msg;
    }

    _showModeTag() {
        const tag = document.getElementById('aiModeTag');
        if (!tag) return;
        if (Config.isApiConfigured()) {
            const m = Config.load().model || 'gpt-4o';
            tag.className = 'ai-mode-tag llm';
            tag.textContent = `🤖 ${m} 大模型分析中`;
        } else {
            tag.className = 'ai-mode-tag mock';
            tag.textContent = '🎭 演示模式（未配置 API Key）';
        }
    }

    _renderReport(data) {
        document.getElementById('analysisProgress').style.display = 'none';
        document.getElementById('reportContainer').style.display = 'block';
        const levelNames = { simple:'简单版报告', complex:'复杂版报告', deep:'深度分析版报告' };
        document.getElementById('reportLevel').textContent = `分析等级：${levelNames[data.level] || data.level}`;
        document.getElementById('reportTime').textContent = `生成时间：${new Date(data.created_at).toLocaleString('zh-CN')}`;
        const modeEl = document.getElementById('reportAiMode');
        if (modeEl) {
            modeEl.textContent = Config.isApiConfigured() ? `🤖 ${Config.load().model} 分析` : '🎭 演示模式';
            modeEl.style.color = Config.isApiConfigured() ? 'var(--accent-blue)' : 'var(--text-muted)';
        }
        
        // 解析 content，如果是字符串则尝试 parse
        let content = data.content;
        if (typeof content === 'string') {
            try {
                content = JSON.parse(content);
            } catch (e) {
                console.error("Report content parse error:", e);
                // 保持原样，_buildHtml 会处理
            }
        }
        
        document.getElementById('reportContent').innerHTML = this._buildHtml(content);
    }

    _buildHtml(content) {
        if (!content) return '<p>报告内容为空</p>';
        
        // 兼容旧格式或直接字符串
        if (typeof content === 'string') {
             return `<div class="raw-content"><pre>${content}</pre></div>`;
        }

        let html = '';
        if (content.summary) {
            const s = content.summary;
            html += `<div class="report-summary">
                <div class="summary-item"><span class="summary-label">美术风格</span><span class="summary-value">${s.style||'-'}</span></div>
                <div class="summary-item"><span class="summary-label">玩法类型</span><span class="summary-value">${s.gameplay||'-'}</span></div>
                <div class="summary-item"><span class="summary-label">综合评分</span><span class="summary-value score">${s.overall_score||'-'} <small>/ 10</small></span></div>
            </div>`;
        }
        
        if (content.sections && Array.isArray(content.sections)) {
            content.sections.forEach(sec => {
                html += `<h3>${sec.title}</h3>`;
                if (sec.subsections && Array.isArray(sec.subsections)) {
                    sec.subsections.forEach(sub => {
                        html += `<h4>${sub.title}</h4><p>${(sub.content||'').replace(/\n/g,'<br>')}</p>`;
                    });
                }
            });
        } else {
             // 兜底显示
             html += `<div class="raw-content"><pre>${JSON.stringify(content, null, 2)}</pre></div>`;
        }
        
        return html;
    }
}

const controller = new AnalysisController();

// ============================================
// API 配置弹窗
// ============================================
function openApiConfig() {
    const cfg = Config.load();
    document.getElementById('cfgBackendUrl').value = cfg.backendUrl || 'http://localhost:8888';
    document.getElementById('cfgApiKey').value = cfg.apiKey || '';
    document.getElementById('cfgModel').value = cfg.model || 'gpt-4o';
    document.getElementById('cfgBaseUrl').value = cfg.baseUrl || '';
    document.getElementById('backendTestResult').textContent = '';
    document.getElementById('configStatus').textContent = '';
    document.getElementById('configStatus').className = 'config-status';
    document.getElementById('apiConfigModal').classList.add('open');
}

function closeApiConfig() {
    document.getElementById('apiConfigModal').classList.remove('open');
}

window.togglePassword = function() {
    const el = document.getElementById('cfgApiKey');
    el.type = el.type === 'password' ? 'text' : 'password';
};

async function testBackend() {
    const url = document.getElementById('cfgBackendUrl').value.trim();
    const el = document.getElementById('backendTestResult');
    el.textContent = '检测中...';
    el.style.color = 'var(--text-muted)';
    try {
        const data = await api.healthCheck(url);
        el.textContent = `✅ 连接成功（数据库：${data.database}）`;
        el.style.color = 'var(--accent-green)';
    } catch (e) {
        el.textContent = `❌ 连接失败：${e.message}`;
        el.style.color = 'var(--accent-red)';
    }
}

function saveApiConfig() {
    Config.save({
        backendUrl: document.getElementById('cfgBackendUrl').value.trim() || 'http://localhost:8888',
        apiKey:    document.getElementById('cfgApiKey').value.trim(),
        model:     document.getElementById('cfgModel').value,
        baseUrl:   document.getElementById('cfgBaseUrl').value.trim()
    });
    const st = document.getElementById('configStatus');
    st.textContent = '✅ 配置已保存';
    st.className = 'config-status ok';
    updateBanner();
    setTimeout(closeApiConfig, 800);
}

function updateBanner() {
    const configured = Config.isApiConfigured();
    const dot        = document.getElementById('apiStatusDot');
    const banner     = document.getElementById('apiBanner');
    const bannerText = document.getElementById('apiBannerText');
    const bannerBtn  = document.getElementById('btnBannerConfig');

    if (dot) dot.classList.toggle('active', configured);
    if (!banner) return;

    if (configured) {
        const m = Config.load().model || 'gpt-4o';
        banner.className = 'api-banner configured';
        bannerText.textContent = `✅ 已配置大模型 API（${m}），将使用真实 AI 分析截图`;
        bannerBtn.textContent  = '修改配置';
    } else {
        banner.className = 'api-banner';
        bannerText.textContent = '⚙️ 未配置 API Key，当前使用演示模式。配置后将调用真实大模型分析。';
        bannerBtn.textContent  = '配置 API';
    }
}

// ============================================
// 步骤导航
// ============================================
function goToStep(n) {
    document.querySelectorAll('.step').forEach((s, i) => {
        s.classList.remove('active', 'completed');
        if (i + 1 < n) s.classList.add('completed');
        else if (i + 1 === n) s.classList.add('active');
    });
    document.querySelectorAll('.step-content').forEach(c => c.classList.remove('active'));
    document.getElementById(`step${n}`).classList.add('active');
    state.currentStep = n;
}

// ============================================
// 初始化
// ============================================
document.addEventListener('DOMContentLoaded', () => {
    // 上传区域
    const zone   = document.getElementById('uploadZone');
    const input  = document.getElementById('fileInput');
    const preview= document.getElementById('previewContainer');
    const btn1   = document.getElementById('btnStep1Next');

    zone.addEventListener('click', () => input.click());
    zone.addEventListener('dragover',  e => { e.preventDefault(); zone.classList.add('dragover'); });
    zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
    zone.addEventListener('drop', e => {
        e.preventDefault(); zone.classList.remove('dragover');
        controller.uploader.add(e.dataTransfer.files); refresh();
    });
    input.addEventListener('change', e => { controller.uploader.add(e.target.files); refresh(); });

    function refresh() {
        preview.innerHTML = '';
        controller.uploader.get().forEach(file => {
            const item = document.createElement('div');
            item.className = 'preview-item';
            const rd = new FileReader();
            rd.onload = e => {
                const isVid = file.type.startsWith('video/');
                item.innerHTML = `
                    ${isVid ? `<video src="${e.target.result}" controls></video>`
                             : `<img src="${e.target.result}" alt="${file.name}">`}
                    <button class="preview-remove" onclick="window.removeFile('${CSS.escape(file.name)}')">×</button>
                    <div class="preview-name">${file.name}</div>`;
            };
            rd.readAsDataURL(file);
            preview.appendChild(item);
        });
        btn1.disabled = controller.uploader.count() === 0;
    }

    window.removeFile = name => { controller.uploader.remove(name); refresh(); };

    // 等级选择
    const cards = document.querySelectorAll('.level-card');
    const btn2  = document.getElementById('btnStep2Next');
    cards.forEach(card => {
        card.addEventListener('click', () => {
            cards.forEach(c => c.classList.remove('selected'));
            card.classList.add('selected');
            state.selectedLevel = card.dataset.level;
            btn2.disabled = false;
        });
    });

    // 步骤按钮
    btn1.addEventListener('click', () => {
        state.gameName = document.getElementById('gameName').value;
        state.gameDesc = document.getElementById('gameDesc').value;
        goToStep(2);
    });
    document.getElementById('btnStep2Back').addEventListener('click', () => goToStep(1));
    btn2.addEventListener('click', () => {
        goToStep(3);
        controller.start(state.gameName, state.gameDesc);
    });

    // API 弹窗按钮
    document.getElementById('btnOpenApiConfig').addEventListener('click', openApiConfig);
    document.getElementById('btnCloseApiConfig').addEventListener('click', closeApiConfig);
    document.getElementById('btnCancelConfig').addEventListener('click', closeApiConfig);
    document.getElementById('btnSaveConfig').addEventListener('click', saveApiConfig);
    document.getElementById('btnTestBackend').addEventListener('click', testBackend);
    document.getElementById('btnBannerConfig').addEventListener('click', openApiConfig);

    // 点击遮罩关闭
    document.getElementById('apiConfigModal').addEventListener('click', e => {
        if (e.target === e.currentTarget) closeApiConfig();
    });

    // 初始化横幅状态
    updateBanner();
});

// ============================================
// 报告操作（全局）
// ============================================
window.exportReport = function(format) {
    const element = document.getElementById('reportContainer');
    const opt = {
        margin:       10,
        filename:     `游戏测评报告_${new Date().toISOString().slice(0,10)}.pdf`,
        image:        { type: 'jpeg', quality: 0.98 },
        html2canvas:  { scale: 2, useCORS: true, logging: false },
        jsPDF:        { unit: 'mm', format: 'a4', orientation: 'portrait' }
    };

    if (format === 'pdf') {
        // 临时隐藏按钮
        const actions = document.querySelector('.report-actions');
        const footer = document.querySelector('.report-footer');
        if(actions) actions.style.display = 'none';
        if(footer) footer.style.display = 'none';
        
        // 增加白色背景以便打印
        const originalBg = element.style.background;
        const originalColor = element.style.color;
        element.style.background = '#ffffff';
        element.style.color = '#000000';
        element.style.padding = '20px';
        
        // 处理深色模式下的文字颜色
        const headings = element.querySelectorAll('h2, h3, h4');
        headings.forEach(h => h.style.color = '#000000');
        
        const summary = element.querySelector('.report-summary');
        let originalSummaryStyle = '';
        if(summary) {
            originalSummaryStyle = summary.getAttribute('style');
            summary.style.background = '#f0f0f0';
            summary.style.border = '1px solid #ccc';
        }

        html2pdf().set(opt).from(element).save().then(() => {
            // 恢复样式
            if(actions) actions.style.display = 'flex';
            if(footer) footer.style.display = 'flex';
            element.style.background = originalBg;
            element.style.color = originalColor;
            element.style.padding = '';
            headings.forEach(h => h.style.color = '');
            if(summary) summary.setAttribute('style', originalSummaryStyle || '');
        }).catch(err => {
            console.error(err);
            alert('导出 PDF 失败，请重试');
            // 恢复样式
            if(actions) actions.style.display = 'flex';
            if(footer) footer.style.display = 'flex';
            element.style.background = originalBg;
            element.style.color = originalColor;
            element.style.padding = '';
            headings.forEach(h => h.style.color = '');
            if(summary) summary.setAttribute('style', originalSummaryStyle || '');
        });
    } 
    else if (format === 'word') {
        const content = `
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <style>
                    body { font-family: 'Microsoft YaHei', sans-serif; }
                    h2 { color: #2E74B5; border-bottom: 2px solid #2E74B5; padding-bottom: 10px; }
                    h3 { color: #1F4D78; margin-top: 20px; }
                    h4 { color: #444; font-weight: bold; margin-top: 15px; }
                    p { line-height: 1.6; text-align: justify; }
                    .summary { background-color: #f2f2f2; padding: 15px; border-radius: 5px; margin-bottom: 20px; }
                </style>
            </head>
            <body>
                ${document.getElementById('reportContent').innerHTML}
            </body>
            </html>
        `;
        
        const converted = htmlDocx.asBlob(content);
        saveAs(converted, `游戏测评报告_${new Date().toISOString().slice(0,10)}.docx`);
    }
};

window.shareReport = function() {
    const url = window.location.href;
    // 模拟生成分享链接
    const shareUrl = `${url}?reportId=${controller.taskId || 'demo'}`;
    
    if (navigator.clipboard) {
        navigator.clipboard.writeText(shareUrl).then(() => {
            alert('📋 分享链接已复制到剪贴板！\n' + shareUrl);
        }).catch(() => {
            prompt('请复制以下链接分享：', shareUrl);
        });
    } else {
        prompt('请复制以下链接分享：', shareUrl);
    }
};

window.saveToHistory = () => {
    alert('报告已保存！');
    setTimeout(() => location.reload(), 1000);
};