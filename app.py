import traceback
import os
from flask import Flask, render_template, request, jsonify
import requests
from bs4 import BeautifulSoup, Comment, Tag
from lxml import etree
import openai
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
openai.base_url = "https://xiaoai.plus/v1/"
openai.api_key = "sk-bXkGcQ5Miwz3YbCCtSlWznC8lxDwC7Og8NhrXviXLhTvRLJC"



def new_parse_jsoup_rule(soup, rule):
    """
    全新、健壮的 Jsoup 规则解析器，支持完整的链式调用。
    """
    rule_parts = rule.split('@')
    selectors = rule_parts[:-1]
    attribute = rule_parts[-1]

    # 如果规则中没有'@', 则整个规则都是选择器, 默认获取html
    if len(rule_parts) == 1:
        selectors = rule_parts
        attribute = 'html'

    elements = [soup]

    # 逐步执行链式选择器
    for selector in selectors:
        next_elements = []
        sub_parts = selector.split('.')
        
        # 提取类型, 名称, 和可选的位置索引
        part_type = sub_parts[0]
        part_name = sub_parts[1] if len(sub_parts) > 1 else None
        part_index = int(sub_parts[2]) if len(sub_parts) > 2 and sub_parts[2].strip('-').isdigit() else None

        css_selector = ""
        if part_type == 'class':
            css_selector = f".{part_name}"
        elif part_type == 'id':
            css_selector = f"#{part_name}"
        elif part_type == 'tag':
            css_selector = part_name

        if not css_selector: continue

        for element in elements:
            if not isinstance(element, Tag): continue
            
            found = element.select(css_selector)
            if part_index is not None:
                if 0 <= part_index < len(found):
                    next_elements.append(found[part_index])
                elif part_index < 0 and abs(part_index) <= len(found):
                    next_elements.append(found[part_index])
            else:
                next_elements.extend(found)
        
        elements = next_elements
        if not elements:
            return [] # 链条中断，提前返回

    # 所有选择器执行完毕，开始提取最终属性
    results = []
    for element in elements:
        if attribute == 'text':
            results.append(element.get_text(strip=True))
        elif attribute == 'ownText':
            results.append(''.join(element.find_all(string=True, recursive=False)).strip())
        elif attribute == 'html':
            results.append(str(element))
        elif attribute == 'textNodes':
            texts = element.find_all(string=True)
            filtered_texts = [t.strip() for t in texts if t.parent.name not in ['script', 'style'] and not isinstance(t, Comment)]
            results.append("\n".join(filter(None, filtered_texts)))
        else:
            results.append(element.get(attribute, ''))
            
    return results

# ... 其他函数保持不变 ...
def clean_html_for_llm(html_content):
    # ...
    soup = BeautifulSoup(html_content, 'lxml')
    for element in soup(["script", "style", "svg", "noscript", "header", "footer", "nav", "aside"]):
        element.decompose()
    body = soup.body
    if body:
        return str(body)
    return str(soup)

@app.route('/')
def index():
    return render_template('index.html')

# -------------------------------------------------------------------
# 2. 修改旧的 test_rule 接口，调用新的解析器
# -------------------------------------------------------------------
@app.route('/api/test_rule', methods=['POST'])
def test_rule():
    try:
        data = request.json
        target_url = data.get('url')
        rule = data.get('rule')
        proxy_str = data.get('proxy')

        proxies = {'http': proxy_str, 'https': proxy_str} if proxy_str else None

        if not target_url or not rule:
            return jsonify({'error': 'URL和规则不能为空'}), 400

        headers = {'User-Agent': 'Mozilla/5.0 ...'}
        response = requests.get(target_url, headers=headers, timeout=15, proxies=proxies)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        content = response.text
        
        soup = BeautifulSoup(content, 'lxml')
        # 调用全新的解析器
        result = new_parse_jsoup_rule(soup, rule)
        
        return jsonify({'success': True, 'result': result})

    except requests.exceptions.ProxyError as e:
        return jsonify({'error': f'代理错误: {e}'}), 500
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'网络请求失败: {e}'}), 500
    except Exception as e:
        return jsonify({'error': f'服务器内部错误: {e}\n{traceback.format_exc()}'}), 500

# -------------------------------------------------------------------
# 3. 全新增的、强大的分步调试接口
# -------------------------------------------------------------------
@app.route('/api/debug_rule', methods=['POST'])
def debug_rule():
    try:
        data = request.json
        target_url = data.get('url')
        rule = data.get('rule')
        proxy_str = data.get('proxy')

        # ... (与 test_rule 相同的请求和准备代码) ...
        proxies = {'http': proxy_str, 'https': proxy_str} if proxy_str else None
        if not target_url or not rule: return jsonify({'error': 'URL和规则不能为空'}), 400
        headers = {'User-Agent': 'Mozilla/5.0 ...'}
        response = requests.get(target_url, headers=headers, timeout=15, proxies=proxies)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        content = response.text
        soup = BeautifulSoup(content, 'lxml')

        # 分步调试逻辑
        debug_steps = []
        rule_parts = rule.split('@')
        elements = [soup]

        for i, part in enumerate(rule_parts):
            is_last_part = (i == len(rule_parts) - 1)
            
            # --- 选择器解析逻辑 (与 new_parse_jsoup_rule 类似) ---
            if not is_last_part or (is_last_part and not part in ['text', 'ownText', 'html', 'textNodes'] and '@' not in rule):
                next_elements = []
                sub_parts = part.split('.')
                part_type = sub_parts[0]
                part_name = sub_parts[1] if len(sub_parts) > 1 else None
                part_index = int(sub_parts[2]) if len(sub_parts) > 2 and sub_parts[2].strip('-').isdigit() else None
                css_selector = ""
                if part_type == 'class': css_selector = f".{part_name}"
                elif part_type == 'id': css_selector = f"#{part_name}"
                elif part_type == 'tag': css_selector = part_name
                
                if css_selector:
                    for element in elements:
                        if not isinstance(element, Tag): continue
                        found = element.select(css_selector)
                        if part_index is not None:
                            if 0 <= part_index < len(found): next_elements.append(found[part_index])
                            elif part_index < 0 and abs(part_index) <= len(found): next_elements.append(found[part_index])
                        else:
                            next_elements.extend(found)
                elements = next_elements
                preview = str(elements[0])[:300] + '...' if elements else "未匹配到"
                debug_steps.append({"rule_part": part, "match_count": len(elements), "preview": preview})
            
            # --- 属性提取逻辑 ---
            else: 
                results = []
                attribute = part
                for element in elements:
                    # ... (复制 new_parse_jsoup_rule 中的属性提取逻辑) ...
                    if attribute == 'text': results.append(element.get_text(strip=True))
                    elif attribute == 'ownText': results.append(''.join(element.find_all(string=True, recursive=False)).strip())
                    elif attribute == 'html': results.append(str(element))
                    elif attribute == 'textNodes': results.append("\n".join(filter(None, [t.strip() for t in element.find_all(string=True) if t.parent.name not in ['script', 'style'] and not isinstance(t, Comment)])))
                    else: results.append(element.get(attribute, ''))
                preview = results[0][:300] + '...' if results else "未提取到内容"
                debug_steps.append({"rule_part": f"@{attribute}", "match_count": len(results), "preview": preview})
            
            if not elements and not is_last_part:
                break # 链条中断

        final_result = new_parse_jsoup_rule(soup, rule)
        return jsonify({'success': True, 'steps': debug_steps, 'final_result': final_result})

    except Exception as e:
        return jsonify({'error': f'调试失败: {e}\n{traceback.format_exc()}'}), 500

def clean_html_for_llm(html_content):
    soup = BeautifulSoup(html_content, 'lxml')
    for element in soup(["script", "style", "svg", "noscript", "header", "footer", "nav", "aside"]):
        element.decompose()
    body = soup.body
    if body:
        return str(body)
    return str(soup)

@app.route('/api/generate_with_ai', methods=['POST'])
def generate_with_ai():
    if not openai.api_key:
        return jsonify({'error': '未配置 OpenAI API Key'}), 500

    try:
        data = request.json
        target_url = data.get('url')
        proxy_str = data.get('proxy')
        
        proxies = {'http': proxy_str, 'https': proxy_str} if proxy_str else None

        if not target_url:
            return jsonify({'error': '目标URL不能为空'}), 400

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/5.0 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(target_url, headers=headers, timeout=15, proxies=proxies)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        
        cleaned_html = clean_html_for_llm(response.text)

        # --- 更新后的AI提示词 (包含了规则手册) ---
        prompt = f"""
        你是一位专业的网络爬虫工程师，精通为 "开源阅读(Legado)" App 制作书源规则。
        首先，请你仔细学习并严格遵守以下这份 **《Legado Jsoup 规则手册》**。

        ---
        **《Legado Jsoup 规则手册》**

        1.  **核心结构**: 规则由 `选择器` 和 `@属性` 两部分组成，使用 `@` 分隔。
            -   例如: `class.content@text`

        2.  **选择器 (Selector)**:
            -   **链式调用**: 可以用 `@` 连接多个选择器，表示从上一个结果中继续查找。
            -   **基本格式**: `类型.名称.位置`
                -   **类型**: `class` (类名), `id` (ID), `tag` (标签名)。
                -   **名称**: 对应的类名、ID名或标签名。
                -   **位置 (可选)**:
                    -   一个数字，表示在找到的多个元素中选择第几个。从 `0` 开始计数。
                    -   负数表示倒数，`-1` 是倒数第一个，`-2` 是倒数第二个。
            -   **示例**:
                -   `id.main-content`: 选取 ID 为 `main-content` 的元素。
                -   `class.book-item.0`: 选取所有 class 为 `book-item` 的元素中的第一个。
                -   `id.list@tag.li.-1`: 选取 ID 为 `list` 的元素内部的最后一个 `li` 标签。

        3.  **属性 (Attribute)**: 位于规则的最后，指定要获取的内容。
            -   `@text`: 获取元素内所有文本内容。
            -   `@ownText`: 仅获取元素自身的文本，不包括子元素的文本。
            -   `@textNodes`: 获取元素内所有文本节点，通常用于提取正文，能更好地处理换行。
            -   `@html`: 获取元素的内部HTML代码。
            -   `@href`: 获取链接的 `href` 属性值。
            -   `@src`: 获取图片的 `src` 属性值。
            -   其他属性: 可以是任意HTML标签的属性，如 `@data-id`。

        ---

        **你的任务**:
        现在，请分析下面提供的书籍详情页HTML内容，并根据你刚刚学习的《Legado Jsoup 规则手册》，生成一套精确的解析规则。

        **输出要求**:
        1.  严格遵循手册中的Jsoup语法。
        2.  生成的规则必须包裹在一个JSON对象中。
        3.  你需要提取以下字段的规则: `name` (书名), `author` (作者), `intro` (简介), `coverUrl` (封面图片URL), `tocUrl` (目录页URL)。
        4.  尽量选择最稳定、最具有唯一性的选择器（优先使用id，其次是具有明确意义的class）。
        5.  如果某个字段在HTML中找不到，请将对应的规则值留空字符串 `""`。

        **待分析的HTML内容 (只截取了部分body内容)**:
        ```html
        {cleaned_html[:8000]}
        请只输出最终的JSON对象，不要包含任何额外的解释或代码块标记。
        """
        chat_completion = openai.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant designed to output JSON." # 增强JSON输出的稳定性
            },
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="gpt-5-chat", # 这是一个性价比很高的模型
        response_format={"type": "json_object"}
    )
    
        ai_response = chat_completion.choices[0].message.content
        return ai_response

    except openai.APIError as e:
        return jsonify({'error': f'OpenAI API 返回错误: {e}'}), 500
    except requests.exceptions.ProxyError as e:
        return jsonify({'error': f'代理错误: {e}'}), 500
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'网络请求失败: {e}'}), 500
    except Exception as e:
        return jsonify({'error': f'服务器内部错误: {e}\n{traceback.format_exc()}'}), 500
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)