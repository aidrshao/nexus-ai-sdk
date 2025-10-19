# 使用 Nexus AI SDK 搭建智能问答助手完整教程

## 📖 教程概述

本教程将手把手教你使用 Nexus AI SDK 搭建一个功能完整的 AI 智能问答助手。你将学会：

- ✅ 基础的文本问答
- ✅ 带记忆的多轮对话
- ✅ 流式实时响应
- ✅ 知识库问答（RAG）
- ✅ 图片生成能力
- ✅ 语音识别（ASR）

**难度级别**：入门 → 进阶

**预计时间**：30-60 分钟

**前置要求**：
- Python 3.8+
- 基础 Python 编程知识
- Nexus AI 平台 API Key（[获取 API Key](https://nexus-ai.juncai-ai.com)）

---

## 第一部分：环境准备

### 1.1 安装 SDK

```bash
# 安装 keystone-ai（Nexus AI SDK 的 PyPI 包名）
pip install keystone-ai

# 国内用户推荐使用镜像加速
pip install keystone-ai -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**验证安装**：

```python
import nexusai
print(f"SDK 版本: {nexusai.__version__}")
# 输出: SDK 版本: 0.2.1
```

### 1.2 配置 API Key

有三种方式配置 API Key：

**方式一：环境变量（推荐）**

```bash
# Linux/macOS
export NEXUS_API_KEY=nxs_your_api_key_here

# Windows PowerShell
$env:NEXUS_API_KEY="nxs_your_api_key_here"

# Windows CMD
set NEXUS_API_KEY=nxs_your_api_key_here
```

**方式二：.env 文件**

在项目根目录创建 `.env` 文件：

```bash
NEXUS_API_KEY=nxs_your_api_key_here
```

**方式三：代码中直接传入**

```python
from nexusai import NexusAIClient

client = NexusAIClient(api_key="nxs_your_api_key_here")
```

### 1.3 验证连接

创建 `test_connection.py` 验证 SDK 配置正确：

```python
from nexusai import NexusAIClient

# 初始化客户端
client = NexusAIClient()

# 测试简单的文本生成
response = client.text.generate("你好")
print(f"✅ 连接成功！AI 回复：{response.text}")
```

运行测试：

```bash
python test_connection.py
```

如果看到 AI 的回复，说明配置成功！

---

## 第二部分：基础问答助手（无记忆）

### 2.1 最简单的问答

创建 `simple_qa.py`：

```python
from nexusai import NexusAIClient

client = NexusAIClient()

def ask(question: str) -> str:
    """
    向 AI 提问并获取答案

    Args:
        question: 用户的问题

    Returns:
        AI 的回答
    """
    response = client.text.generate(
        prompt=question,
        model="gpt-5-mini",  # 推荐：速度快、成本低
        temperature=0.7       # 控制创造性（0-1，越高越有创意）
    )
    return response.text

# 使用示例
if __name__ == "__main__":
    print("=== 简单问答助手 ===\n")

    questions = [
        "什么是人工智能？",
        "Python 和 JavaScript 的主要区别是什么？",
        "如何学习机器学习？"
    ]

    for q in questions:
        print(f"问：{q}")
        answer = ask(q)
        print(f"答：{answer}\n")
```

**运行结果**：

```bash
python simple_qa.py
```

```
=== 简单问答助手 ===

问：什么是人工智能？
答：人工智能（AI）是计算机科学的一个分支，旨在创建能够模拟人类智能行为的系统...

问：Python 和 JavaScript 的主要区别是什么？
答：Python 主要用于后端开发、数据科学和机器学习，而 JavaScript 主要用于前端网页开发...
```

### 2.2 选择合适的模型

Nexus AI SDK 提供 **3 档 6 个文本模型**，按场景选择：

| 模型 | 适用场景 | 速度 | 成本 |
|------|---------|------|------|
| **🥇 高端模型** |
| `gpt-5` | 复杂推理 + 速度要求 | ⚡️⚡️⚡️ | 💰💰💰 |
| `gemini-2.5-pro` | 深度分析、最强推理 | ⚡️ | 💰💰💰 |
| **🥈 中端模型** |
| `gpt-5-mini` | 日常问答（推荐） | ⚡️⚡️ | 💰💰 |
| **🥉 经济模型** |
| `deepseek-v3.2-exp` | 大批量、成本优先（默认） | ⚡️⚡️ | 💰 |
| `gpt-4o-mini` | 经济型备选 | ⚡️⚡️ | 💰 |

**推荐配置**：

```python
# 通用场景：gpt-5-mini（平衡性能和成本）
response = client.text.generate(
    prompt="你的问题",
    model="gpt-5-mini"
)

# 复杂推理：gpt-5（需要高质量回答时）
response = client.text.generate(
    prompt="解释量子计算的工作原理",
    model="gpt-5"
)

# 大批量场景：deepseek-v3.2-exp（成本最低）
response = client.text.generate(
    prompt="总结这段文本",
    model="deepseek-v3.2-exp"
)
```

### 2.3 控制生成参数

```python
response = client.text.generate(
    prompt="写一首关于春天的诗",
    model="gpt-5-mini",
    temperature=0.9,      # 创造性（0=保守，1=创意）
    max_tokens=500,       # 最大生成长度
    top_p=0.95,           # 采样范围（通常 0.9-1.0）
)

print(f"生成的文本：{response.text}")
print(f"使用 token 数：{response.usage.total_tokens}")
```

**参数说明**：

- **temperature**：控制随机性
  - `0.0-0.3`：保守、一致性高（适合事实性问答）
  - `0.4-0.7`：平衡（推荐）
  - `0.8-1.0`：创造性、多样性（适合创意写作）

- **max_tokens**：控制生成长度
  - 简短回答：100-200
  - 中等回答：300-500
  - 长文本：1000-2000

- **top_p**：核采样，通常保持 0.95

---

## 第三部分：流式响应（实时打字效果）

### 3.1 为什么需要流式响应？

传统方式等待完整响应后一次性显示，用户体验差。流式响应可以**逐字显示**，像 ChatGPT 一样。

### 3.2 实现流式问答

创建 `streaming_qa.py`：

```python
from nexusai import NexusAIClient
import sys

client = NexusAIClient()

def ask_stream(question: str):
    """
    流式问答，逐字显示回答

    Args:
        question: 用户的问题
    """
    print(f"问：{question}")
    print("答：", end="", flush=True)

    # 使用 stream 方法获取流式响应
    for chunk in client.text.stream(
        prompt=question,
        model="gpt-5-mini"
    ):
        # 提取增量文本
        if "delta" in chunk:
            content = chunk["delta"].get("content", "")
            print(content, end="", flush=True)

    print("\n")  # 换行

# 使用示例
if __name__ == "__main__":
    print("=== 流式问答助手 ===\n")

    ask_stream("解释什么是区块链技术")
    ask_stream("如何保持身体健康？")
```

**运行效果**：文字会像打字机一样逐字出现！

```bash
python streaming_qa.py
```

### 3.3 进阶：累积完整响应

如果你需要在流式显示的同时保存完整响应：

```python
def ask_stream_with_save(question: str) -> str:
    """
    流式显示并保存完整响应

    Returns:
        完整的回答文本
    """
    print(f"问：{question}")
    print("答：", end="", flush=True)

    full_response = []  # 累积完整响应

    for chunk in client.text.stream(prompt=question, model="gpt-5-mini"):
        if "delta" in chunk:
            content = chunk["delta"].get("content", "")
            print(content, end="", flush=True)
            full_response.append(content)

    print("\n")
    return "".join(full_response)

# 使用
answer = ask_stream_with_save("Python 的优点有哪些？")
# answer 变量中保存了完整回答
```

---

## 第四部分：多轮对话助手（带记忆）

### 4.1 为什么需要 Session？

前面的问答没有记忆，每次提问都是独立的。**Session（会话）** 让 AI 记住上下文：

```python
# ❌ 无记忆（第二个问题 AI 不知道 Alice 是谁）
client.text.generate("我叫 Alice")
client.text.generate("我叫什么名字？")  # AI 回答：我不知道

# ✅ 有记忆（Session 自动管理上下文）
session = client.sessions.create()
session.invoke("我叫 Alice")
session.invoke("我叫什么名字？")  # AI 回答：你叫 Alice
```

### 4.2 创建基础对话助手

创建 `chat_assistant.py`：

```python
from nexusai import NexusAIClient

client = NexusAIClient()

def create_assistant(name: str = "智能助手"):
    """
    创建一个对话助手

    Args:
        name: 助手的名字

    Returns:
        Session 对象
    """
    session = client.sessions.create(
        name=name,
        agent_config={
            "model": "gpt-5-mini",
            "temperature": 0.7,
            "system_prompt": "你是一个友好、专业的 AI 助手，擅长回答各类问题。"
        }
    )
    return session

def chat(session, message: str) -> str:
    """
    与助手对话

    Args:
        session: 会话对象
        message: 用户消息

    Returns:
        助手的回复
    """
    response = session.invoke(message)
    return response.response.content

# 使用示例
if __name__ == "__main__":
    print("=== 多轮对话助手 ===")
    print("提示：输入 'quit' 退出\n")

    # 创建助手
    assistant = create_assistant("小智")
    print(f"✅ 助手已创建（Session ID: {assistant.session_id}）\n")

    # 对话循环
    while True:
        user_input = input("你：")

        if user_input.lower() in ["quit", "exit", "退出"]:
            print("再见！")
            break

        if not user_input.strip():
            continue

        # 获取回复
        reply = chat(assistant, user_input)
        print(f"助手：{reply}\n")
```

**运行示例**：

```bash
python chat_assistant.py
```

```
=== 多轮对话助手 ===
提示：输入 'quit' 退出

✅ 助手已创建（Session ID: sess_xxx）

你：我叫张三
助手：你好张三！很高兴认识你。

你：我刚才说我叫什么？
助手：你刚才说你叫张三。

你：推荐几本 Python 学习的书
助手：推荐以下几本：
1. 《Python 编程：从入门到实践》
2. 《流畅的 Python》
3. 《Python Cookbook》

你：quit
再见！
```

### 4.3 查看对话历史

```python
def show_history(session):
    """显示完整对话历史"""
    history = session.history()

    print("\n=== 对话历史 ===")
    for msg in history:
        role = "你" if msg.role == "user" else "助手"
        print(f"{role}: {msg.content}")
    print("=" * 30 + "\n")

# 使用
assistant = create_assistant()
chat(assistant, "我喜欢编程")
chat(assistant, "我还喜欢跑步")
show_history(assistant)
```

### 4.4 完整的命令行聊天程序

创建 `interactive_chat.py`：

```python
from nexusai import NexusAIClient
import sys

client = NexusAIClient()

class ChatAssistant:
    """智能对话助手"""

    def __init__(self, name: str = "AI助手"):
        self.name = name
        self.session = client.sessions.create(
            name=name,
            agent_config={
                "model": "gpt-5-mini",
                "temperature": 0.7,
            }
        )

    def chat(self, message: str) -> str:
        """发送消息并获取回复"""
        response = self.session.invoke(message)
        return response.response.content

    def stream_chat(self, message: str):
        """流式对话（逐字显示）"""
        # 注意：Session 的 stream 功能需要后端支持
        # 这里使用常规方式，实际项目可以用 text.stream
        reply = self.chat(message)

        # 模拟打字效果
        import time
        for char in reply:
            print(char, end="", flush=True)
            time.sleep(0.02)
        print()

        return reply

    def show_history(self):
        """显示对话历史"""
        history = self.session.history()
        print("\n" + "=" * 50)
        print("对话历史")
        print("=" * 50)
        for msg in history:
            role = "👤 你" if msg.role == "user" else "🤖 助手"
            print(f"{role}: {msg.content}\n")

    def reset(self):
        """重置对话（创建新会话）"""
        self.session = client.sessions.create(
            name=self.name,
            agent_config={"model": "gpt-5-mini"}
        )
        print("✅ 对话已重置")

def main():
    """主程序"""
    print("=" * 50)
    print("欢迎使用 Nexus AI 智能助手")
    print("=" * 50)
    print("命令：")
    print("  /history - 查看对话历史")
    print("  /reset   - 重置对话")
    print("  /quit    - 退出程序")
    print("=" * 50 + "\n")

    assistant = ChatAssistant("智能助手")

    while True:
        try:
            user_input = input("👤 你：").strip()

            if not user_input:
                continue

            # 处理命令
            if user_input.startswith("/"):
                command = user_input.lower()

                if command == "/quit":
                    print("👋 再见！")
                    break
                elif command == "/history":
                    assistant.show_history()
                elif command == "/reset":
                    assistant.reset()
                else:
                    print("❌ 未知命令")
                continue

            # 正常对话
            print("🤖 助手：", end="", flush=True)
            assistant.stream_chat(user_input)
            print()

        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 错误：{e}")

if __name__ == "__main__":
    main()
```

**运行效果**：一个完整的命令行聊天程序！

```bash
python interactive_chat.py
```

---

## 第五部分：知识库问答助手（RAG）

### 5.1 什么是 RAG？

**RAG（Retrieval-Augmented Generation）** = 检索增强生成

AI 结合你的**私有文档**回答问题，而不是仅凭训练数据。

**应用场景**：
- 企业内部文档问答
- 产品手册助手
- 客服知识库
- 学习资料问答

### 5.2 创建知识库

创建 `rag_assistant.py`：

```python
from nexusai import NexusAIClient
from pathlib import Path

client = NexusAIClient()

class KnowledgeBaseAssistant:
    """基于知识库的问答助手"""

    def __init__(self, kb_name: str):
        self.kb_name = kb_name
        self.kb = None

    def create_knowledge_base(self, description: str = ""):
        """创建知识库"""
        self.kb = client.knowledge_bases.create(
            name=self.kb_name,
            description=description
        )
        print(f"✅ 知识库已创建：{self.kb.kb_id}")
        return self.kb

    def upload_documents(self, file_paths: list):
        """
        上传文档到知识库

        Args:
            file_paths: 文档文件路径列表（支持 PDF、TXT、DOCX）
        """
        print(f"\n📤 正在上传 {len(file_paths)} 个文档...")

        for file_path in file_paths:
            print(f"  - 上传: {file_path}")

            # 方式一：直接上传（推荐）
            task = client.knowledge_bases.upload_document(
                kb_id=self.kb.kb_id,
                file=file_path
            )

            # 等待处理完成
            # SDK 会自动轮询任务状态
            print(f"    ✅ 上传成功")

        print("✅ 所有文档上传完成\n")

    def search(self, query: str, top_k: int = 3):
        """
        搜索知识库

        Args:
            query: 搜索问题
            top_k: 返回最相关的 K 个结果

        Returns:
            搜索结果列表
        """
        results = client.knowledge_bases.search(
            query=query,
            knowledge_base_ids=[self.kb.kb_id],
            top_k=top_k
        )
        return results.results

    def ask(self, question: str, top_k: int = 3) -> str:
        """
        基于知识库回答问题

        Args:
            question: 用户问题
            top_k: 使用最相关的 K 个文档片段

        Returns:
            AI 的回答
        """
        # 1. 搜索相关文档
        search_results = self.search(question, top_k)

        if not search_results:
            return "抱歉，在知识库中没有找到相关信息。"

        # 2. 构建上下文
        context = "\n\n".join([
            f"文档片段 {i+1}:\n{result.content}"
            for i, result in enumerate(search_results)
        ])

        # 3. 使用上下文生成回答
        prompt = f"""请根据以下文档内容回答用户的问题。

文档内容：
{context}

用户问题：{question}

请基于上述文档内容回答，如果文档中没有相关信息，请明确说明。"""

        response = client.text.generate(
            prompt=prompt,
            model="gpt-5-mini",
            temperature=0.3  # 降低创造性，更忠实于文档
        )

        return response.text

# 使用示例
if __name__ == "__main__":
    # 创建助手
    assistant = KnowledgeBaseAssistant("公司文档")
    assistant.create_knowledge_base("公司内部文档知识库")

    # 上传文档（假设你有这些文件）
    documents = [
        "company_policy.pdf",
        "employee_handbook.pdf",
        "product_manual.pdf"
    ]
    assistant.upload_documents(documents)

    # 问答
    print("=== 知识库问答 ===\n")

    questions = [
        "公司的假期政策是什么？",
        "如何申请报销？",
        "产品的保修期是多久？"
    ]

    for q in questions:
        print(f"问：{q}")
        answer = assistant.ask(q)
        print(f"答：{answer}\n")
```

### 5.3 完整的 RAG 问答系统

创建 `rag_chat.py`（结合对话和知识库）：

```python
from nexusai import NexusAIClient

client = NexusAIClient()

class RAGChatAssistant:
    """结合知识库的对话助手"""

    def __init__(self, kb_name: str):
        # 创建知识库
        self.kb = client.knowledge_bases.create(name=kb_name)

        # 创建对话会话
        self.session = client.sessions.create(
            name=f"{kb_name} 问答助手",
            agent_config={"model": "gpt-5-mini"}
        )

    def add_documents(self, file_paths: list):
        """添加文档到知识库"""
        for path in file_paths:
            client.knowledge_bases.upload_document(
                kb_id=self.kb.kb_id,
                file=path
            )
        print(f"✅ 已添加 {len(file_paths)} 个文档")

    def chat(self, message: str, use_kb: bool = True) -> str:
        """
        智能对话（可选是否使用知识库）

        Args:
            message: 用户消息
            use_kb: 是否搜索知识库增强回答
        """
        if use_kb:
            # 搜索知识库
            results = client.knowledge_bases.search(
                query=message,
                knowledge_base_ids=[self.kb.kb_id],
                top_k=2
            )

            if results.results:
                # 将知识库内容作为上下文
                context = "\n".join([r.content for r in results.results])
                enhanced_message = f"参考资料：\n{context}\n\n用户问题：{message}"
            else:
                enhanced_message = message
        else:
            enhanced_message = message

        # 使用 Session 对话（保持上下文）
        response = self.session.invoke(enhanced_message)
        return response.response.content

# 使用示例
if __name__ == "__main__":
    assistant = RAGChatAssistant("产品知识库")

    # 上传文档
    assistant.add_documents(["product_faq.pdf", "user_guide.pdf"])

    # 对话
    print(assistant.chat("产品如何使用？"))
    print(assistant.chat("价格是多少？"))
    print(assistant.chat("我刚才问了什么？", use_kb=False))  # 测试记忆
```

---

## 第六部分：多模态助手（文本 + 图片 + 语音）

### 6.1 添加图片生成能力

```python
from nexusai import NexusAIClient

client = NexusAIClient()

class MultimodalAssistant:
    """多模态助手（文本 + 图片）"""

    def __init__(self):
        self.session = client.sessions.create(
            name="多模态助手",
            agent_config={"model": "gpt-5-mini"}
        )

    def chat(self, message: str) -> dict:
        """
        智能对话，自动判断是否需要生成图片

        Returns:
            {"type": "text" | "image", "content": ...}
        """
        # 判断是否需要生成图片
        keywords = ["画", "生成图片", "画一张", "生成一张", "图片", "插图"]
        need_image = any(kw in message for kw in keywords)

        if need_image:
            # 提取图片描述
            prompt = self._extract_image_prompt(message)

            # 生成图片
            image = client.images.generate(
                prompt=prompt,
                model="doubao-seedream-4-0-250828",
                aspect_ratio="1:1"
            )

            return {
                "type": "image",
                "content": image.image_url,
                "prompt": prompt
            }
        else:
            # 文本对话
            response = self.session.invoke(message)
            return {
                "type": "text",
                "content": response.response.content
            }

    def _extract_image_prompt(self, message: str) -> str:
        """从用户消息中提取图片描述"""
        # 简单实现：移除"画"、"生成"等关键词
        import re
        prompt = re.sub(r'(请|帮我|给我)?(画|生成|创建)(一张|一个|一幅)?', '', message)
        prompt = prompt.replace("图片", "").replace("的", "").strip()
        return prompt if prompt else message

# 使用示例
if __name__ == "__main__":
    assistant = MultimodalAssistant()

    # 文本对话
    result = assistant.chat("你好，请介绍一下自己")
    print(f"[文本] {result['content']}")

    # 生成图片
    result = assistant.chat("画一张夕阳下的城市")
    if result['type'] == 'image':
        print(f"[图片] 已生成：{result['content']}")
        print(f"描述：{result['prompt']}")
```

### 6.2 添加语音识别（ASR）

```python
class VoiceAssistant(MultimodalAssistant):
    """支持语音输入的助手"""

    def transcribe_audio(self, audio_file: str) -> str:
        """
        将语音转为文字

        Args:
            audio_file: 音频文件路径（支持 MP3、WAV、M4A 等）

        Returns:
            识别的文字
        """
        # 1. 上传音频文件
        file_meta = client.files.upload(audio_file)

        # 2. 进行语音识别
        transcription = client.audio.transcribe(
            file_id=file_meta.file_id,
            language="zh"  # zh=中文, en=英文
        )

        return transcription.text

    def voice_chat(self, audio_file: str) -> dict:
        """
        语音对话：音频 → 文字 → AI回答

        Args:
            audio_file: 音频文件路径

        Returns:
            {"input": "识别的文字", "output": "AI回答"}
        """
        # 语音转文字
        text = self.transcribe_audio(audio_file)
        print(f"[识别] {text}")

        # AI 回答
        result = self.chat(text)

        return {
            "input": text,
            "output": result
        }

# 使用示例
if __name__ == "__main__":
    assistant = VoiceAssistant()

    # 语音问答
    result = assistant.voice_chat("question.mp3")
    print(f"你说：{result['input']}")
    print(f"AI：{result['output']['content']}")
```

---

## 第七部分：错误处理和最佳实践

### 7.1 优雅的错误处理

```python
from nexusai import NexusAIClient
from nexusai.error import (
    AuthenticationError,
    RateLimitError,
    APITimeoutError,
    NetworkError,
    APIError
)
import time

client = NexusAIClient()

def safe_ask(question: str, max_retries: int = 3) -> str:
    """
    安全的问答函数（带错误处理和重试）

    Args:
        question: 用户问题
        max_retries: 最大重试次数

    Returns:
        AI 回答，如果失败返回错误消息
    """
    for attempt in range(max_retries):
        try:
            response = client.text.generate(
                prompt=question,
                model="gpt-5-mini"
            )
            return response.text

        except AuthenticationError:
            return "❌ 认证失败：请检查 API Key 是否正确"

        except RateLimitError as e:
            if attempt < max_retries - 1:
                wait_time = e.retry_after or 5
                print(f"⚠️  请求过于频繁，{wait_time}秒后重试...")
                time.sleep(wait_time)
            else:
                return "❌ 请求频率超限，请稍后再试"

        except APITimeoutError:
            if attempt < max_retries - 1:
                print(f"⚠️  请求超时，正在重试 ({attempt + 1}/{max_retries})...")
                time.sleep(2 ** attempt)  # 指数退避
            else:
                return "❌ 请求超时，请检查网络连接"

        except NetworkError:
            return "❌ 网络错误，请检查网络连接"

        except APIError as e:
            return f"❌ API 错误：{e.message}"

        except Exception as e:
            return f"❌ 未知错误：{str(e)}"

    return "❌ 请求失败"

# 使用
answer = safe_ask("什么是机器学习？")
print(answer)
```

### 7.2 性能优化技巧

**1. 复用 Client 实例**

```python
# ❌ 不好：每次都创建新 client
def ask_bad(question):
    client = NexusAIClient()  # 每次都重新初始化
    return client.text.generate(prompt=question).text

# ✅ 好：复用 client
client = NexusAIClient()  # 只创建一次

def ask_good(question):
    return client.text.generate(prompt=question).text
```

**2. 批量处理**

```python
import asyncio

def batch_ask(questions: list) -> list:
    """批量问答（并发处理）"""
    # 注意：当前版本不支持原生 async，这里用循环
    # 未来版本将支持 async
    answers = []
    for q in questions:
        answer = client.text.generate(prompt=q).text
        answers.append(answer)
    return answers

# 使用
questions = ["问题1", "问题2", "问题3"]
answers = batch_ask(questions)
```

**3. 合理设置 max_tokens**

```python
# 简短回答：节省 token
response = client.text.generate(
    prompt="什么是 Python？",
    max_tokens=100  # 足够回答简短问题
)

# 长文本生成：设置更大的 limit
response = client.text.generate(
    prompt="写一篇 1000 字的文章关于 AI",
    max_tokens=1500  # 约 1000 字
)
```

### 7.3 Context Manager 使用

```python
# 推荐：使用 with 语句自动管理资源
with NexusAIClient() as client:
    response = client.text.generate("你好")
    print(response.text)
# 自动关闭连接

# 等价于：
client = NexusAIClient()
try:
    response = client.text.generate("你好")
    print(response.text)
finally:
    client.close()
```

---

## 第八部分：完整项目示例

### 8.1 Flask Web 应用

创建 `app.py`：

```python
from flask import Flask, request, jsonify, render_template_string
from nexusai import NexusAIClient

app = Flask(__name__)
client = NexusAIClient()

# 存储会话（实际项目应使用数据库）
sessions = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI 助手</title>
    <style>
        body { font-family: Arial; max-width: 600px; margin: 50px auto; }
        #chat { border: 1px solid #ccc; height: 400px; overflow-y: scroll; padding: 10px; }
        .message { margin: 10px 0; }
        .user { color: blue; }
        .assistant { color: green; }
        input { width: 80%; padding: 10px; }
        button { padding: 10px 20px; }
    </style>
</head>
<body>
    <h1>🤖 AI 智能助手</h1>
    <div id="chat"></div>
    <input type="text" id="input" placeholder="输入消息...">
    <button onclick="send()">发送</button>

    <script>
        async function send() {
            const input = document.getElementById('input');
            const message = input.value;
            if (!message) return;

            // 显示用户消息
            addMessage('user', message);
            input.value = '';

            // 发送到后端
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: message})
            });

            const data = await response.json();
            addMessage('assistant', data.reply);
        }

        function addMessage(role, content) {
            const chat = document.getElementById('chat');
            const div = document.createElement('div');
            div.className = 'message ' + role;
            div.textContent = (role === 'user' ? '你：' : 'AI：') + content;
            chat.appendChild(div);
            chat.scrollTop = chat.scrollHeight;
        }

        document.getElementById('input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') send();
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')

    # 获取或创建会话
    session_id = request.cookies.get('session_id', 'default')
    if session_id not in sessions:
        sessions[session_id] = client.sessions.create()

    session = sessions[session_id]

    # 获取回复
    response = session.invoke(message)

    return jsonify({
        'reply': response.response.content
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

**运行**：

```bash
pip install flask
python app.py
```

访问 `http://localhost:5000` 使用 Web 版 AI 助手！

### 8.2 命令行工具（CLI）

创建 `ai_cli.py`：

```python
import click
from nexusai import NexusAIClient

client = NexusAIClient()

@click.group()
def cli():
    """Nexus AI 命令行工具"""
    pass

@cli.command()
@click.argument('question')
@click.option('--model', default='gpt-5-mini', help='选择模型')
@click.option('--stream', is_flag=True, help='流式输出')
def ask(question, model, stream):
    """问答"""
    if stream:
        for chunk in client.text.stream(prompt=question, model=model):
            if "delta" in chunk:
                click.echo(chunk["delta"].get("content", ""), nl=False)
        click.echo()
    else:
        response = client.text.generate(prompt=question, model=model)
        click.echo(response.text)

@cli.command()
@click.argument('prompt')
@click.option('--ratio', default='1:1', help='图片比例')
def image(prompt, ratio):
    """生成图片"""
    click.echo("正在生成图片...")
    img = client.images.generate(prompt=prompt, aspect_ratio=ratio)
    click.echo(f"✅ 图片链接：{img.image_url}")

@cli.command()
def chat():
    """交互式对话"""
    click.echo("进入对话模式（输入 'quit' 退出）\n")
    session = client.sessions.create()

    while True:
        message = click.prompt("你", type=str)
        if message.lower() == 'quit':
            break

        response = session.invoke(message)
        click.echo(f"AI：{response.response.content}\n")

if __name__ == '__main__':
    cli()
```

**安装和使用**：

```bash
pip install click

# 问答
python ai_cli.py ask "什么是 AI？"

# 流式问答
python ai_cli.py ask "讲个笑话" --stream

# 生成图片
python ai_cli.py image "夕阳下的城市" --ratio 16:9

# 交互式对话
python ai_cli.py chat
```

---

## 第九部分：部署和生产环境

### 9.1 环境变量管理

**开发环境** (`.env.development`)：

```bash
NEXUS_API_KEY=nxs_dev_key
NEXUS_BASE_URL=http://localhost:8000/api/v1
```

**生产环境** (`.env.production`)：

```bash
NEXUS_API_KEY=nxs_prod_key
NEXUS_BASE_URL=https://nexus-ai.juncai-ai.com/api/v1
NEXUS_TIMEOUT=60
NEXUS_MAX_RETRIES=3
```

**加载配置**：

```python
import os
from dotenv import load_dotenv

# 根据环境加载不同配置
env = os.getenv('ENV', 'development')
load_dotenv(f'.env.{env}')

from nexusai import NexusAIClient
client = NexusAIClient()  # 自动读取环境变量
```

### 9.2 Docker 部署

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV NEXUS_API_KEY=${NEXUS_API_KEY}
ENV NEXUS_BASE_URL=https://nexus-ai.juncai-ai.com/api/v1

CMD ["python", "app.py"]
```

创建 `requirements.txt`：

```
keystone-ai==0.2.1
flask==3.0.0
python-dotenv==1.0.0
```

**构建和运行**：

```bash
# 构建镜像
docker build -t ai-assistant .

# 运行容器
docker run -p 5000:5000 \
  -e NEXUS_API_KEY=your_api_key \
  ai-assistant
```

### 9.3 性能监控

```python
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MonitoredAssistant:
    """带监控的助手"""

    def __init__(self):
        self.client = NexusAIClient()
        self.request_count = 0
        self.total_tokens = 0

    def ask(self, question: str) -> str:
        start_time = time.time()

        try:
            response = self.client.text.generate(prompt=question)

            # 记录指标
            elapsed = time.time() - start_time
            self.request_count += 1
            self.total_tokens += response.usage.total_tokens

            logger.info(
                f"Request #{self.request_count} | "
                f"Time: {elapsed:.2f}s | "
                f"Tokens: {response.usage.total_tokens} | "
                f"Total: {self.total_tokens}"
            )

            return response.text

        except Exception as e:
            logger.error(f"Error: {e}")
            raise

    def get_stats(self):
        """获取统计信息"""
        return {
            "total_requests": self.request_count,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_request": self.total_tokens / max(self.request_count, 1)
        }
```

---

## 第十部分：进阶技巧

### 10.1 自定义 System Prompt

```python
# 创建不同风格的助手
professional_assistant = client.sessions.create(
    agent_config={
        "model": "gpt-5-mini",
        "system_prompt": "你是一个专业、严谨的 AI 顾问，回答务必准确、有依据。"
    }
)

creative_assistant = client.sessions.create(
    agent_config={
        "model": "gpt-5-mini",
        "system_prompt": "你是一个富有创意、幽默风趣的 AI 伙伴，用轻松的语气交流。"
    }
)

# 对比不同风格
question = "如何学习编程？"
print("专业风格：", professional_assistant.invoke(question).response.content)
print("创意风格：", creative_assistant.invoke(question).response.content)
```

### 10.2 Token 使用优化

```python
def smart_ask(question: str, max_cost: int = 500) -> str:
    """
    智能问答：根据 token 预算选择模型

    Args:
        question: 问题
        max_cost: 最大 token 预算
    """
    # 估算问题长度
    estimated_tokens = len(question) * 2  # 粗略估算

    # 根据预算选择模型
    if max_cost > 1000:
        model = "gpt-5"  # 复杂任务用高端模型
    elif max_cost > 500:
        model = "gpt-5-mini"  # 中等任务
    else:
        model = "deepseek-v3.2-exp"  # 简单任务用经济模型

    response = client.text.generate(
        prompt=question,
        model=model,
        max_tokens=min(max_cost - estimated_tokens, 2000)
    )

    print(f"使用模型：{model}，消耗 token：{response.usage.total_tokens}")
    return response.text
```

### 10.3 缓存机制

```python
from functools import lru_cache
import hashlib

class CachedAssistant:
    """带缓存的助手（避免重复请求）"""

    def __init__(self):
        self.client = NexusAIClient()
        self.cache = {}

    def ask(self, question: str) -> str:
        # 计算问题的哈希值
        key = hashlib.md5(question.encode()).hexdigest()

        # 检查缓存
        if key in self.cache:
            print("✅ 从缓存返回")
            return self.cache[key]

        # 请求 API
        response = self.client.text.generate(prompt=question)

        # 存入缓存
        self.cache[key] = response.text
        return response.text

# 使用
assistant = CachedAssistant()
print(assistant.ask("什么是 AI？"))  # API 请求
print(assistant.ask("什么是 AI？"))  # 从缓存返回
```

---

## 总结

恭喜！你已经掌握了使用 Nexus AI SDK 搭建智能问答助手的完整技能：

### ✅ 你学会了：

1. **基础问答**：简单的一问一答
2. **流式响应**：实时打字效果
3. **多轮对话**：带记忆的上下文对话
4. **知识库问答**：基于私有文档的 RAG
5. **多模态能力**：文本 + 图片 + 语音
6. **错误处理**：优雅的异常处理和重试
7. **实际应用**：Web 应用、CLI 工具
8. **生产部署**：Docker、监控、优化

### 📚 更多资源

- **完整文档**：[https://github.com/aidrshao/nexus-ai-sdk](https://github.com/aidrshao/nexus-ai-sdk)
- **API 参考**：[API_REFERENCE_FOR_DEVELOPERS.md](https://github.com/aidrshao/nexus-ai-sdk/blob/main/API_REFERENCE_FOR_DEVELOPERS.md)
- **示例代码**：[examples/](https://github.com/aidrshao/nexus-ai-sdk/tree/main/examples)
- **问题反馈**：[GitHub Issues](https://github.com/aidrshao/nexus-ai-sdk/issues)

### 🚀 下一步

- 尝试构建自己的项目
- 探索更多模型和参数
- 集成到现有应用
- 贡献代码和文档

祝你构建出优秀的 AI 应用！🎉
