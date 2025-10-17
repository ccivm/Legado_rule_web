document.addEventListener('DOMContentLoaded', () => {

    // --- 实时规则测试功能 ---
    const testButtons = document.querySelectorAll('.test-btn');
    testButtons.forEach(button => {
        button.addEventListener('click', async () => {
            const targetUrlId = button.dataset.targetUrl;
            const ruleInputId = button.dataset.ruleInput;
            const resultOutputId = button.dataset.resultOutput;

            const urlInput = document.getElementById(targetUrlId);
            const ruleInput = document.getElementById(ruleInputId);
            const resultBox = document.getElementById(resultOutputId);
            const proxyInput = document.getElementById('proxy');

            const url = urlInput.value.trim();
            const rule = ruleInput.value.trim();
            const proxy = proxyInput.value.trim();

            if (!url || !rule) {
                alert('请填写测试URL和解析规则！');
                return;
            }

            resultBox.style.display = 'block';
            resultBox.textContent = '测试中，请稍候...';

            try {
                const response = await fetch('/api/test_rule', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ url, rule, type: 'jsoup', proxy })
                });

                const data = await response.json();

                if (data.success) {
                    if (data.result && data.result.length > 0) {
                        resultBox.textContent = '测试成功:\n' + JSON.stringify(data.result, null, 2);
                    } else {
                        resultBox.textContent = '测试成功，但未匹配到任何内容。';
                    }
                } else {
                    resultBox.textContent = '测试失败:\n' + data.error;
                }

            } catch (error) {
                resultBox.textContent = '请求失败:\n' + error.message;
            }
        });
    });

    // --- 生成JSON功能 ---
    const generateBtn = document.getElementById('generate-json-btn');
    const modal = document.getElementById('json-modal');
    const closeBtn = document.querySelector('.close-btn');
    const jsonOutput = document.getElementById('json-output');

    generateBtn.addEventListener('click', () => {
        const sourceObject = {};
        const form = document.getElementById('source-form');
        const formData = new FormData(form);

        for (const [key, value] of formData.entries()) {
            if (value) {
                const keys = key.split('_');
                let current = sourceObject;
                for (let i = 0; i < keys.length - 1; i++) {
                    if (!current[keys[i]]) {
                        current[keys[i]] = {};
                    }
                    current = current[keys[i]];
                }
                current[keys[keys.length - 1]] = value;
            }
        }
        
        jsonOutput.value = JSON.stringify(sourceObject, null, 2);
        modal.style.display = 'block';
    });
    
    closeBtn.onclick = () => { modal.style.display = 'none'; };
    window.onclick = (event) => {
        if (event.target == modal) {
            modal.style.display = 'none';
        }
    };

    // --- 复制JSON功能 ---
    const copyBtn = document.getElementById('copy-json-btn');
    copyBtn.addEventListener('click', () => {
        jsonOutput.select();
        document.execCommand('copy');
        copyBtn.textContent = '已复制!';
        setTimeout(() => { copyBtn.textContent = '复制到剪贴板'; }, 2000);
    });

    // --- AI 智能生成逻辑 ---
    const aiGenerateBtn = document.getElementById('ai-generate-btn');
    aiGenerateBtn.addEventListener('click', async () => {
        const urlInput = document.getElementById('ai-url-detail');
        const proxyInput = document.getElementById('proxy');
        const statusBar = document.getElementById('ai-status-box');

        const url = urlInput.value.trim();
        const proxy = proxyInput.value.trim();

        if (!url) {
            alert('请输入要分析的书籍详情页URL！');
            return;
        }

        statusBar.style.display = 'block';
        statusBar.textContent = '🤖 AI 正在分析页面并生成规则，请耐心等待...';
        aiGenerateBtn.disabled = true;
        aiGenerateBtn.textContent = '生成中...';

        try {
            const response = await fetch('/api/generate_with_ai', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url, proxy })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
            }

            const rules = await response.json();
            
            // 使用AI返回的规则填充详情页表单
            document.getElementById('ruleBookInfo_name').value = rules.name || '';
            document.getElementById('ruleBookInfo_author').value = rules.author || '';
            document.getElementById('ruleBookInfo_intro').value = rules.intro || '';
            document.getElementById('ruleBookInfo_coverUrl').value = rules.coverUrl || '';
            document.getElementById('ruleBookInfo_tocUrl').value = rules.tocUrl || '';

            // 自动将AI分析的URL填入详情页测试框，方便用户立即测试
            document.getElementById('testUrlDetail').value = url;

            statusBar.textContent = '✅ AI 生成成功！已自动填充到下方的“详情页规则”表单中。';

        } catch (error) {
            statusBar.textContent = '❌ 生成失败:\n' + error.message;
        } finally {
            aiGenerateBtn.disabled = false;
            aiGenerateBtn.textContent = '🚀 开始智能生成';
        }
    });
    // --- 全新增的调试功能 ---
    const debugButtons = document.querySelectorAll('.debug-btn');
    debugButtons.forEach(button => {
        button.addEventListener('click', async () => {
            // 逻辑与测试按钮非常相似
            const targetUrlId = button.dataset.targetUrl;
            const ruleInputId = button.dataset.ruleInput;
            const resultOutputId = button.dataset.resultOutput;

            const urlInput = document.getElementById(targetUrlId);
            const ruleInput = document.getElementById(ruleInputId);
            const resultBox = document.getElementById(resultOutputId);
            const proxyInput = document.getElementById('proxy');

            const url = urlInput.value.trim();
            const rule = ruleInput.value.trim();
            const proxy = proxyInput.value.trim();

            if (!url || !rule) {
                alert('请填写测试URL和解析规则！');
                return;
            }

            resultBox.style.display = 'block';
            resultBox.textContent = '🔍 正在分步调试，请稍候...';

            try {
                // 调用新的 debug 接口
                const response = await fetch('/api/debug_rule', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ url, rule, proxy })
                });

                const data = await response.json();

                if (data.success) {
                    let debugReport = "--- 调试报告 ---\n\n";
                    data.steps.forEach(step => {
                        debugReport += `步骤: ${step.rule_part}\n`;
                        debugReport += `匹配数量: ${step.match_count}\n`;
                        debugReport += `内容预览: ${step.preview}\n`;
                        debugReport += `-----------------\n`;
                    });
                    debugReport += "\n最终结果: " + JSON.stringify(data.final_result, null, 2);
                    resultBox.textContent = debugReport;
                } else {
                    resultBox.textContent = '调试失败:\n' + data.error;
                }

            } catch (error) {
                resultBox.textContent = '请求失败:\n' + error.message;
            }
        });
    });
});