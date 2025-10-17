# Legado 书源可视化编辑器 (AI 增强版)

[![Python](https://img.shields.io/badge/Python-3.7+-blue?logo=python)](https://www.python.org/) [![Flask](https://img.shields.io/badge/Flask-2.0+-black?logo=flask)](https://flask.palletsprojects.com/) [![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-green?logo=openai)](https://openai.com/)

一个强大的 Web 工具，旨在彻底改变你为 [开源阅读 (Legado)](https://github.com/gedoor/legado) App 创建和调试书源的方式。

此项目解决了手动编写书源时效率低下、易出错、调试困难的核心痛点。通过集成强大的 AI 功能和创新的分步调试器，无论是新手还是专家，都能快速、准确地制作出高质量的书源。

---

## ✨ 核心功能

*   **🤖 AI 智能生成**: 只需输入一个书籍详情页的 URL，AI 即可自动分析页面结构，并一键生成所有详情页的解析规则，准确率高。
*   **🔍 强大的分步调试器**: 独创的调试功能，可以展示链式规则（如 `class.item@tag.div@tag.a@text`）**每一步**的匹配结果。让你能瞬间定位到是哪一段规则出了问题，告别盲猜。
*   **⚡️ 实时规则测试**: 对书源的每一个解析规则，都可以即时进行网络请求和测试，并立刻看到返回结果。
*   **🌐 全局代理配置**: 内置代理设置，轻松访问有网络限制的目标网站。
*   **📄 可视化表单编辑**: 友好的界面，通过填写表单来代替手动编写复杂的 JSON，自动生成符合规范的书源文件。
*   **🚀 一键导出**: 完成配置后，一键生成完整的书源 JSON，方便复制或导入到 Legado App 中。

---

## 🛠️ 分步调试器演示

当你遇到一个复杂的链式规则不生效时，分步调试器会给你这样的清晰报告：

```
--- 调试报告 ---

步骤: class.item.0
匹配数量: 1
内容预览: <div class="item">...</div>
-----------------
步骤: tag.dl
匹配数量: 1
内容预览: <dl>...</dl>
-----------------
步骤: tag.dt
匹配数量: 0  <-- 问题定位！
内容预览: 未匹配到
-----------------
步骤: tag.a
匹配数量: 0
内容预览: 未匹配到
-----------------

最终结果: []
```

---

## 🚀 技术栈

*   **后端**: Python 3, Flask
*   **AI 模型**: OpenAI (GPT-4o-mini / GPT-3.5-Turbo)
*   **HTTP 请求**: requests
*   **HTML 解析**: BeautifulSoup4, lxml
*   **前端**: 原生 HTML, CSS, JavaScript (无框架)

---

## ⚙️ 安装与运行

#### 1. 先决条件
-   确保你的电脑上已安装 [Python 3.7](https://www.python.org/downloads/) 或更高版本。

#### 2. 克隆并进入项目
```bash
git clone https://github.com/your-username/legado-source-editor.git
cd legado-source-editor
```

#### 3. 创建并激活虚拟环境 (推荐)
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

#### 4. 安装依赖
```bash
pip install -r requirements.txt
```

#### 5. 配置 API 密钥
-   在项目根目录下，创建一个名为 `.env` 的文件。
-   打开 `.env` 文件，并添加你的 OpenAI API 密钥，格式如下：
    ```
    OPENAI_API_KEY="sk-YourActualOpenAIKeyHere"
    ```

#### 6. 启动应用
```bash
python app.py
```

#### 7. 访问应用
-   打开你的浏览器，访问 `http://127.0.0.1:5000` 即可开始使用！

---

## 📖 使用指南

1.  **设置代理 (可选)**: 在 "全局配置" 中填入你的 HTTP 代理地址。
2.  **使用 AI 生成**: 在 "AI 智能生成" 区域输入一个目标网站的书籍详情页 URL，点击 "开始智能生成"，AI 会自动为你填充下方的 "详情页规则" 表单。
3.  **调试与测试**: 逐一检查 AI 生成的规则，或手动填写其他规则。使用黄色的 **"调试"** 按钮来分析复杂规则，使用绿色的 **"测试"** 按钮来验证最终结果。
4.  **填写基本信息**: 完善书源名称、URL 等基本信息。
5.  **生成 JSON**: 点击页面底部的 "生成 JSON" 按钮，在弹出的窗口中复制生成的代码，即可导入到 Legado App 中。