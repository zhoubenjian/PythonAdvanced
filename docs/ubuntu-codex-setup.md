# Ubuntu 上检查 Codex CLI 与本地模型

适合已用 nvm 安装 Node.js、可能已经装过 Codex CLI 的 Ubuntu 机器。
先做第 1、2 节。只想用本地模型，可直接接着做第 4 节。
以下命令在 Ubuntu 的 Bash 中运行，逐段检查输出。

## 1. 同步项目

在已有的 PythonAdvanced 仓库目录打开终端。先查看当前分支与本地改动。

```bash
git status --short --branch
git pull --ff-only
less docs/ubuntu-codex-setup.md
```

本项目使用 `master` 分支。若拉取提示分支分叉或本地改动将被覆盖，
先保留本地工作，记录 Git 提示。阅读时按 `q` 退出 less。

## 2. 确认昨晚安装的 CLI 是否在当前终端可用

```bash
command -v nvm
nvm current
nvm ls
node -v
npm -v
command -v codex
codex --version
codex login status
```

- `codex --version` 能显示版本，说明当前终端可以启动 CLI，跳过安装步骤。
- `codex login status` 只查看登录状态。未登录也可以继续检查硬件和本地模型。
- 如果提示找不到 nvm，先在当前 Bash 会话加载它，再执行 `nvm ls`。

```bash
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if [ -s "$NVM_DIR/nvm.sh" ]; then
  . "$NVM_DIR/nvm.sh"
fi
command -v nvm
```

如果仍找不到 nvm，检查安装时选择的目录和 Bash 启动文件。
如果 Node.js 正常但找不到 codex，先查当前版本的全局包。

```bash
npm prefix -g
npm list -g --depth=0 @openai/codex
```

nvm 管理的不同 Node.js 版本通常各自有一套全局包。
用 `nvm ls` 找到昨晚使用的版本，再用 `nvm use 22` 切换
（这里的 22 仅作示例，换成已安装的实际版本）。
重新执行 `codex --version`。确认该版本缺少 CLI 且能访问 npm 仓库时才安装。

```bash
npm install -g @openai/codex
codex --version
```

## 3. 云端登录与实际请求

在中国大陆使用时，先核对官方的服务地区要求。
如果所在地不在对应服务的支持名单里，直接看第 4 节的本地路线。
安装 npm 包、登录和完成模型请求是三个独立检查项。

- [ChatGPT 支持地区](https://help.openai.com/en/articles/7947663)
- [OpenAI API 支持地区](https://platform.openai.com/docs/supported-countries)
- [Codex CLI 官方说明](https://developers.openai.com/codex/cli/)

在服务支持且网络可用的环境，若尚未登录，运行 `codex login`，
按终端提示在浏览器完成登录。已经登录可以直接测试。

```bash
codex login status
codex --sandbox read-only
```

在 Codex 的对话输入框里输入下面这句话。

> 请读取 week04/README.md，告诉我训练段和验证段分别有多少个正例。
> 只回答问题，不修改文件。

预期读到 **训练 242 个，验证 73 个**。这一步能验证模型回复和本地文件读取。
若 CLI 能启动，但请求报超时、连接失败或地区限制，记录原始错误类型。
网络超时本身无法判断具体原因。使用 `/quit` 退出交互。

## 4. 检查硬件与可选的本地推理

下面这组命令可以离线执行。重点记录架构、CPU、可用内存、磁盘和显存。

```bash
cat /etc/os-release
uname -m
lscpu
free -h
df -h .
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi
else
  echo "未找到 nvidia-smi，先记录 CPU 和内存配置"
fi
```

找不到 `nvidia-smi` 时，可能是没有 NVIDIA 显卡，也可能缺驱动或工具。
选模型时要给上下文缓存、操作系统和 IDE 留出内存，先从能在本机运行的小模型试起。

### 已有 Ollama 的情况

```bash
command -v ollama
ollama --version
ollama list
codex --help | grep -E -- '--oss|--local-provider|--model|--sandbox'
```

- 缺少 Ollama 时，在能联网的准备环境参考 [Linux 安装说明](https://docs.ollama.com/linux)。
- 若提示无法连接本地服务，先检查 `systemctl status ollama`。
  手动安装且服务尚未运行时，可在另一个终端执行 `ollama serve`。
- 若 `ollama list` 为空，需要先准备好模型权重。
  首次下载需要可访问的模型源。离线时优先使用已经在本机安装的模型。
- 从 `ollama list` 复制本地模型的完整名称（含标签）。
  选择能处理工具调用且上下文容量足够的模型，再尝试 Codex 集成。

```bash
read -r -p "输入 ollama list 中的本地模型名和标签：" LOCAL_MODEL
ollama run "$LOCAL_MODEL" "请只回答 2 + 3 的结果"
```

如果输出 5，说明本地模型能生成文本。若当前 CLI 帮助中有上述选项，
在同一个终端、项目根目录运行以下命令。

```bash
codex --oss --local-provider ollama --model "$LOCAL_MODEL" --sandbox read-only
```

重复第 3 节的只读提问，检查能否读取文件并答出 242 和 73。
若本地生成成功、文件读取失败，检查模型的工具调用能力、上下文长度和 CLI 版本。
接入 Ollama 后使用的是所选本地模型，能力取决于模型和硬件。
也可以在已安装并配置好本地提供方的 Continue 中测试同一问题。

## 5. 晚上测试记录

复制下表填写，便于后续排查。只分享版本、硬件规格和必要的报错摘要。
请勿贴出令牌、API Key、登录链接、设备验证码或完整认证文件。

| 检查项 | 实测结果 |
| --- | --- |
| Ubuntu 版本、CPU 架构 | 待填写 |
| Node、npm、Codex 版本 | 待填写 |
| nvm 当前版本和 CLI 路径 | 待填写 |
| 云端登录与只读请求 | 成功 / 失败 / 跳过 |
| 可用内存、磁盘、GPU 与显存 | 待填写 |
| Ollama 版本与本地模型标签 | 待填写 |
| 本地生成与读取文件 | 分别记录 |
| 失败的步骤与错误摘要 | 待填写 |

如果当晚只有 Python 环境可用，仍可从 [Week 04](../week04/README.md)
开始练习超时预测。内网准备见 [学习路线](java-ai-weekly-roadmap.md)。
