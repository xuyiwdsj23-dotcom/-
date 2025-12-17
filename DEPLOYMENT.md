# AI Web Reader - 部署指南

本指南将详细介绍如何将AI Web Reader部署到不同的平台，适合不同技术水平的用户。

## 目录

- [部署方式](#部署方式)
  - [1. Streamlit Community Cloud（推荐）](#1-streamlit-community-cloud推荐)
  - [2. Docker部署](#2-docker部署)
  - [3. 云服务器部署](#3-云服务器部署)
  - [4. 本地开发部署](#4-本地开发部署)
- [环境变量配置](#环境变量配置)
- [性能优化](#性能优化)
- [安全注意事项](#安全注意事项)

## 部署方式

### 1. Streamlit Community Cloud（推荐）

**适合人群**：所有用户，尤其是非技术用户

**优点**：
- 免费使用
- 部署简单，无需服务器
- 支持自动更新
- 无需配置环境

**部署步骤**：

#### 步骤1：准备代码

1. 注册或登录 [GitHub](https://github.com/)
2. 创建一个新的GitHub仓库
3. 将AI Web Reader的所有代码上传到GitHub仓库

#### 步骤2：部署到Streamlit Community Cloud

1. 访问 [Streamlit Community Cloud](https://streamlit.io/cloud)
2. 点击 "Get Started" 或 "Sign In"
3. 使用GitHub账号登录
4. 点击 "New app" 按钮
5. 选择你的GitHub仓库
6. 选择分支（默认：main）
7. 设置 "Main file path" 为 `app.py`
8. 点击 "Advanced settings"（可选）
   - 添加环境变量（如OpenAI API Key）
   - 配置其他设置
9. 点击 "Deploy!" 按钮
10. 等待部署完成（约2-5分钟）
11. 获得一个可访问的URL，如 `https://your-app.streamlit.app`

#### 步骤3：更新应用

1. 将更新后的代码推送到GitHub仓库
2. Streamlit Community Cloud会自动检测到更新并重新部署
3. 等待约2-5分钟，更新完成

### 2. Docker部署

**适合人群**：有一定技术基础的用户

**优点**：
- 支持本地部署和云服务器部署
- 环境隔离，避免依赖冲突
- 一键部署，配置简单
- 高度可定制

#### 方式A：使用Docker Compose（推荐）

1. **安装Docker和Docker Compose**
   - 下载并安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/)
   - 确保Docker服务正在运行

2. **部署应用**
   ```bash
   # 克隆代码仓库
   git clone https://github.com/your-username/ai-web-reader.git
   cd ai-web-reader
   
   # 启动服务
   docker-compose up -d
   ```

3. **访问应用**
   - 打开浏览器，访问 `http://localhost:8501`

4. **停止应用**
   ```bash
   docker-compose down
   ```

#### 方式B：手动使用Docker

1. **构建Docker镜像**
   ```bash
   docker build -t ai-web-reader .
   ```

2. **运行Docker容器**
   ```bash
   docker run -d \
     --name ai-web-reader \
     -p 8501:8501 \
     -v ./data:/app/data \
     -v ./temp:/tmp/ai_web_reader \
     ai-web-reader
   ```

3. **访问应用**
   - 打开浏览器，访问 `http://localhost:8501`

### 3. 云服务器部署

**适合人群**：有服务器管理经验的用户

**优点**：
- 完全控制服务器环境
- 适合大规模使用
- 支持自定义域名
- 更高的性能和安全性

**部署步骤**：

#### 步骤1：购买云服务器

选择一个云服务提供商，如：
- [AWS EC2](https://aws.amazon.com/ec2/)
- [Azure Virtual Machines](https://azure.microsoft.com/en-us/services/virtual-machines/)
- [Google Cloud Compute Engine](https://cloud.google.com/compute)
- [阿里云ECS](https://www.aliyun.com/product/ecs)
- [腾讯云CVM](https://cloud.tencent.com/product/cvm)

推荐配置：
- CPU：2核或以上
- 内存：8GB或以上
- 存储：40GB或以上
- 操作系统：Ubuntu 20.04 LTS或以上

#### 步骤2：连接服务器

使用SSH连接到服务器：
```bash
ssh username@your-server-ip
```

#### 步骤3：安装依赖

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Python和pip
sudo apt install -y python3 python3-pip python3-venv

# 安装系统依赖
sudo apt install -y ffmpeg tesseract-ocr tesseract-ocr-chi-sim git
```

#### 步骤4：部署应用

```bash
# 创建项目目录
mkdir -p ~/ai-web-reader
cd ~/ai-web-reader

# 克隆代码
git clone https://github.com/your-username/ai-web-reader.git .

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装Python依赖
pip install -r requirements.txt

# 安装Gunicorn（用于生产环境）
pip install gunicorn
```

#### 步骤5：启动应用

**方式A：使用Streamlit直接启动（开发环境）**
```bash
streamlit run app.py
```

**方式B：使用systemd管理（生产环境）**

1. 创建systemd服务文件：
   ```bash
sudo nano /etc/systemd/system/ai-web-reader.service
   ```

2. 写入以下内容：
   ```ini
   [Unit]
   Description=AI Web Reader
   After=network.target
   
   [Service]
   User=your-username
   WorkingDirectory=/home/your-username/ai-web-reader
   Environment="PATH=/home/your-username/ai-web-reader/venv/bin"
   ExecStart=/home/your-username/ai-web-reader/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```

3. 启用并启动服务：
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable ai-web-reader
   sudo systemctl start ai-web-reader
   ```

4. 查看服务状态：
   ```bash
   sudo systemctl status ai-web-reader
   ```

#### 步骤6：配置反向代理（可选）

推荐使用Nginx或Caddy作为反向代理，配置HTTPS和自定义域名。

### 4. 本地开发部署

**适合人群**：开发者，用于开发和测试

**部署步骤**：

1. **安装Python**
   - 下载并安装 [Python 3.9+](https://www.python.org/downloads/)
   - 确保pip已安装

2. **克隆代码**
   ```bash
   git clone https://github.com/your-username/ai-web-reader.git
   cd ai-web-reader
   ```

3. **安装系统依赖**
   - **Windows**：
     - 下载并安装 [FFmpeg](https://ffmpeg.org/download.html)
     - 下载并安装 [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
     - 将FFmpeg和Tesseract添加到系统PATH
   - **macOS**：
     ```bash
     brew install ffmpeg tesseract tesseract-lang
     ```
   - **Ubuntu/Debian**：
     ```bash
     sudo apt install -y ffmpeg tesseract-ocr tesseract-ocr-chi-sim
     ```

4. **安装Python依赖**
   ```bash
   # 创建虚拟环境（可选）
   python -m venv venv
   
   # 激活虚拟环境
   # Windows: venv\Scripts\activate
   # macOS/Linux: source venv/bin/activate
   
   # 安装依赖
   pip install -r requirements.txt
   ```

5. **启动应用**
   ```bash
   streamlit run app.py
   ```

6. **访问应用**
   - 打开浏览器，访问 `http://localhost:8501`

## 环境变量配置

### 必选环境变量

无，所有功能都有默认配置。

### 可选环境变量

| 变量名 | 描述 | 示例值 |
|--------|------|--------|
| `OPENAI_API_KEY` | OpenAI API Key，用于大模型功能 | `sk-xxxxxxxxxxxxxxxxxxxxxxxx` |
| `STREAMLIT_SERVER_PORT` | Streamlit服务器端口 | `8501` |
| `STREAMLIT_SERVER_ADDRESS` | Streamlit服务器地址 | `0.0.0.0` |
| `STREAMLIT_BROWSER_GATHER_USAGE_STATS` | 是否收集使用统计 | `false` |
| `TESSERACT_PATH` | Tesseract OCR可执行文件路径（Windows） | `C:\Program Files\Tesseract-OCR\tesseract.exe` |

### 配置方法

**Streamlit Community Cloud**：
- 在部署时的 "Advanced settings" 中添加
- 或在应用管理界面的 "Settings" > "Secrets" 中添加

**Docker部署**：
- 在 `docker-compose.yml` 文件的 `environment` 部分添加
- 或在 `Dockerfile` 中使用 `ENV` 命令添加

**云服务器部署**：
- 在systemd服务文件的 `Environment` 部分添加
- 或在 `.env` 文件中添加，然后在代码中使用 `load_dotenv()` 加载

## 性能优化

### 1. 模型选择

- **Whisper模型**：根据服务器性能选择合适的模型
  - `base`：适合CPU环境，速度快
  - `small`：平衡速度和准确性
  - `medium`：更高的准确性，需要更多资源
  - `large`：最高的准确性，需要大量资源（建议GPU环境）

  在 `video_content_analyzer.py` 中修改：
  ```python
  self.whisper_model = whisper.load_model("base")  # 可改为 "small", "medium", "large"
  ```

- **大模型**：
  - 优先使用OpenAI API，无需本地资源
  - 本地模型适合有GPU资源的环境

### 2. 资源限制

- **视频时长限制**：默认限制为600秒（10分钟），可在代码中修改
- **同时处理的视频数量**：建议一次处理1-2个视频
- **内存使用**：监控内存使用情况，及时清理临时文件

### 3. 缓存优化

- 使用Streamlit的缓存机制：
  - `@st.cache_resource`：缓存模型和资源
  - `@st.cache_data`：缓存数据

- 定期清理临时文件：
  - 在 `video_processor.py` 中添加清理逻辑

## 安全注意事项

### 1. API Key安全

- 不要将API Key硬编码到代码中
- 使用环境变量或配置文件管理API Key
- 限制API Key的权限和使用额度
- 定期更换API Key

### 2. 访问控制

- **Streamlit Community Cloud**：
  - 可以设置为 "Private app"，需要登录才能访问
  - 或使用 "Shareable link"，公开访问

- **云服务器部署**：
  - 配置防火墙，限制访问IP
  - 使用HTTPS加密传输
  - 配置反向代理，添加身份验证

### 3. 数据安全

- 定期清理临时文件和数据
- 不要存储敏感信息
- 遵守数据隐私法规

### 4. 代码安全

- 定期更新依赖包，修复安全漏洞
- 审查第三方库的安全性
- 使用安全的编码实践

## 常见问题

### Q: 部署失败怎么办？
A: 查看部署日志，根据错误信息排查问题。常见错误包括：
- 依赖安装失败：检查requirements.txt是否正确
- 端口被占用：更换端口
- 环境变量配置错误：检查环境变量是否正确
- 代码错误：检查代码是否有语法错误或逻辑错误

### Q: 应用运行缓慢怎么办？
A: 尝试以下优化：
- 选择更小的模型
- 降低视频时长限制
- 增加服务器资源
- 优化代码，减少不必要的计算

### Q: 如何自定义域名？
A: 
- **Streamlit Community Cloud**：
  1. 在应用管理界面的 "Settings" > "Custom domains" 中添加
  2. 在域名服务商处添加CNAME记录，指向 `your-app.streamlit.app`

- **云服务器部署**：
  1. 注册或购买域名
  2. 在域名服务商处添加A记录，指向服务器IP
  3. 配置Nginx或Caddy作为反向代理
  4. 申请SSL证书，配置HTTPS

### Q: 如何监控应用性能？
A: 
- 使用Streamlit的内置监控
- 配置日志系统，如ELK Stack
- 使用云服务商提供的监控工具
- 定期检查服务器资源使用情况

## 联系方式

如果您在部署过程中遇到问题，请：
- 查看代码仓库的Issues
- 提交新的Issue
- 联系项目维护者

---

**AI Web Reader** - 让AI帮助您理解网页和视频内容！
