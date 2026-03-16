/**
 * AutoAwl - 前端主脚本
 * 处理用户交互、API 调用和结果展示
 */

// DOM 元素
const userInput = document.getElementById('userInput');
const generateBtn = document.getElementById('generateBtn');
const clearBtn = document.getElementById('clearBtn');
const downloadBtn = document.getElementById('downloadBtn');
const copyBtn = document.getElementById('copyBtn');
const loading = document.getElementById('loading');
const result = document.getElementById('result');
const error = document.getElementById('error');
const empty = document.getElementById('empty');
const awlCode = document.getElementById('awlCode');
const errorMessage = document.getElementById('errorMessage');
const exampleButtons = document.getElementById('exampleButtons');

// 当前生成的 AWL 代码
let currentAwlCode = '';

/**
 * 初始化 - 加载示例
 */
async function loadExamples() {
    try {
        const response = await fetch('/api/examples');
        const data = await response.json();
        
        if (data.examples) {
            data.examples.forEach(example => {
                const btn = document.createElement('button');
                btn.className = 'example-btn';
                btn.textContent = example.title;
                btn.onclick = () => {
                    userInput.value = example.input;
                };
                exampleButtons.appendChild(btn);
            });
        }
    } catch (err) {
        console.error('加载示例失败:', err);
    }
}

/**
 * 生成 AWL 代码
 */
async function generateAwl() {
    const input = userInput.value.trim();
    
    if (!input) {
        showError('请输入控制逻辑描述');
        return;
    }
    
    // 显示加载状态
    showLoading();
    
    try {
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ input: input })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentAwlCode = data.awl_code;
            showResult(data.awl_code);
        } else {
            showError(data.error || '生成失败，请重试');
        }
    } catch (err) {
        showError('网络错误：' + err.message);
    }
}

/**
 * 下载 AWL 文件
 */
async function downloadAwl() {
    if (!currentAwlCode) {
        showError('没有可下载的内容');
        return;
    }
    
    try {
        const response = await fetch('/api/download', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                awl_code: currentAwlCode,
                filename: 'program.awl'
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'program.awl';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
        } else {
            showError('下载失败，请重试');
        }
    } catch (err) {
        showError('下载错误：' + err.message);
    }
}

/**
 * 复制代码到剪贴板
 */
function copyCode() {
    if (!currentAwlCode) {
        showError('没有可复制的内容');
        return;
    }
    
    navigator.clipboard.writeText(currentAwlCode).then(() => {
        const originalText = copyBtn.innerHTML;
        copyBtn.innerHTML = '✓ 已复制';
        copyBtn.style.background = '#dcfce7';
        copyBtn.style.color = '#166534';
        
        setTimeout(() => {
            copyBtn.innerHTML = originalText;
            copyBtn.style.background = '';
            copyBtn.style.color = '';
        }, 2000);
    }).catch(err => {
        showError('复制失败：' + err.message);
    });
}

/**
 * 清空输入
 */
function clearInput() {
    userInput.value = '';
    hideAll();
    empty.classList.remove('hidden');
}

/**
 * 显示加载状态
 */
function showLoading() {
    hideAll();
    loading.classList.remove('hidden');
    generateBtn.disabled = true;
}

/**
 * 显示结果
 */
function showResult(code) {
    hideAll();
    result.classList.remove('hidden');
    awlCode.textContent = code;
    generateBtn.disabled = false;
}

/**
 * 显示错误
 */
function showError(message) {
    hideAll();
    error.classList.remove('hidden');
    errorMessage.textContent = message;
    generateBtn.disabled = false;
}

/**
 * 隐藏所有状态区域
 */
function hideAll() {
    loading.classList.add('hidden');
    result.classList.add('hidden');
    error.classList.add('hidden');
    empty.classList.add('hidden');
}

/**
 * 事件监听
 */
function initEventListeners() {
    generateBtn.addEventListener('click', generateAwl);
    clearBtn.addEventListener('click', clearInput);
    downloadBtn.addEventListener('click', downloadAwl);
    copyBtn.addEventListener('click', copyCode);
    
    // 支持 Ctrl+Enter 快速生成
    userInput.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') {
            generateAwl();
        }
    });
}

/**
 * 页面加载完成
 */
document.addEventListener('DOMContentLoaded', () => {
    loadExamples();
    initEventListeners();
    hideAll();
    empty.classList.remove('hidden');
});
