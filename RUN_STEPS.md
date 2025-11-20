# GraphRAG 项目本地跑通步骤（Windows + Conda）

以下步骤在 `E:\Github\graphrag` 源码仓库中完成，使用 Conda 创建隔离环境并从源码安装。示例数据使用古腾堡文本，流程覆盖初始化，索引与查询的准备工作。

## 环境准备

- 前置：已安装 Conda（Miniconda/Anaconda）与 Git。
- Python 版本：建议 `3.11`。

```powershell
# 1) 创建并激活环境
conda create -n graphrag python=3.11 -y
conda activate graphrag

# 2) 升级 pip 并从源码安装
python -m pip install -U pip
pip install -e .

# 3) 验证 CLI 安装
graphrag --help
```

## 准备示例数据与初始化

```powershell
# 在仓库根目录创建示例数据目录
mkdir .\christmas\input

# 下载示例文本（或替换为你自己的数据）
curl https://www.gutenberg.org/cache/epub/24022/pg24022.txt -o christmas/input/book.txt

# 初始化工作区（生成 settings.yml 与 .env 模板）
graphrag init --root .\christmas
```

初始化后，`christmas` 目录下会包含：
- `settings.yml`：项目配置（数据、模型、向量库等）。
- `.env`：环境变量模板；用于填写 API Key 等敏感配置。
- `input/`：原始数据输入目录。

## 配置 LLM 与向量库（索引与查询前）

索引与查询需要可用的 LLM/Embeddings 与向量库配置。按需在 `christmas/.env` 填写：

- `GRAPHRAG_API_KEY`：OpenAI 或 Azure OpenAI 的 API Key。
- 如使用 Azure OpenAI：相关 `AZURE_OPENAI_ENDPOINT`、`AZURE_OPENAI_API_KEY`、`AZURE_OPENAI_DEPLOYMENT` 等。
- 向量库（默认可用本地 LanceDB）：如需外部服务（Azure Search / Qdrant 等），在 `settings.yml` 中调整 `vector_store` 配置。

提示：大多数配置已通过 `settings.yml` 模板语法处理，`.env` 仅保留少量必要的变量。参考 `docs/config/env_vars.md` 与 `docs/get_started.md`。

## 运行索引

准备好 `.env` 后即可运行索引（会调用 LLM 与嵌入模型，首次执行可能较长）：

```powershell
graphrag index --root .\christmas
```

常见输出产物包含（路径以 `christmas/output` 为根）：
- `parquet/` 与 `graphs/`：结构化索引数据。
- `embeddings/`：文本向量数据（如使用本地 LanceDB 会在 `lancedb/` 目录）。

## 运行查询

索引完成后可进行查询：

```powershell
# 选择查询方法并传入问题文本
# 可选方法：global / local / drift / basic
graphrag query --root .\christmas --method global --query "What happens on Christmas Eve?"
```

提示：CLI 参数为 `--method` 与 `--query`，不支持 `--question`。

更多查询任务与参数详见：`docs/query/overview.md`（Local / Global / DRIFT / Basic / Question Generation）。

## 故障排查

- 提示缺少 API Key：请在 `christmas/.env` 正确填写并重新运行。
- 安装失败：先执行 `python -m pip install -U pip` 再执行 `pip install -e .`。
- Windows 下命令分隔：PowerShell 不支持 `&&`，请分行执行。
- 向量库报错：检查 `settings.yml` 的 `vector_store` 配置是否与实际依赖匹配。

## 参考文档

- `README.md`、`docs/get_started.md`
- `docs/index/overview.md`、`docs/index/default_dataflow.md`、`docs/index/architecture.md`
- `docs/query/overview.md`
- `docs/prompt_tuning/auto_prompt_tuning.md`

## 使用脚本进行批量查询（interactive_query.py）

在完成安装与索引后，除了使用 CLI（`graphrag query`），你也可以使用仓库内的脚本 `scripts/interactive_query.py` 进行批量或交互查询。脚本已统一为单一 `asyncio` 事件循环，避免 LiteLLM 日志线程导致的事件循环冲突。

### 前提条件
- 已在当前仓库根执行 `pip install -e .` 完成源码安装。
- 已按需在 `christmas/.env` 配置可用的 LLM 与 Embeddings（OpenAI/Azure OpenAI 或本地/远程服务）。
- 已运行 `graphrag index --root .\christmas` 完成索引。

### 创建问题文件（示例）
在 `christmas/input/` 下准备一个 `questions.txt`（UTF-8 编码），每行一个问题：

```text
What happens on Christmas Eve?
Who are the key characters and events?
What traditions are described in the story?
How does the story resolve conflicts?
What themes are emphasized throughout?
```

### 批量查询示例
- Global 方法（默认）：
  ```powershell
  python scripts/interactive_query.py --root .\christmas --method global --file .\christmas\input\questions.txt
  ```
- 启用流式输出（逐字生成）：
  ```powershell
  python scripts/interactive_query.py --root .\christmas --method global --file .\christmas\input\questions.txt --streaming
  ```
- 增加详细日志：
  ```powershell
  python scripts/interactive_query.py --root .\christmas --method global --file .\christmas\input\questions.txt --verbose
  ```
- 其他方法：`local`、`drift`、`basic` 皆可替换 `--method`。

### 交互查询示例
```powershell
python scripts/interactive_query.py --root .\christmas --method basic
```
进入交互后按提示输入问题，`/exit` 退出。

