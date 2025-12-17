# AI Web Reader - 本地软件版本

将AI Web Reader转换为本地可执行软件的指南。

## 目录

- [构建方法](#构建方法)
  - [方法一：使用构建脚本（推荐）](#方法一使用构建脚本推荐)
  - [方法二：手动构建](#方法二手动构建)
- [运行软件](#运行软件)
- [使用说明](#使用说明)
- [注意事项](#注意事项)
- [故障排除](#故障排除)

## 构建方法

### 方法一：使用构建脚本（推荐）

1. **确保已安装Python**
   - 建议使用 Python 3.9 或更高版本
   - 确保Python已添加到系统PATH

2. **运行构建脚本**
   - 双击 `build.bat` 文件
   - 或在命令行中运行：
     ```bash
     build.bat
     ```

3. **等待构建完成**
   - 脚本会自动安装依赖包
   - 使用 PyInstaller 构建可执行文件
   - 复制必要文件到输出目录

4. **获取构建结果**
   - 构建成功后，可执行文件将位于 `dist\AIWebReader\` 目录中
   - 主要文件：`AIWebReader.exe`

### 方法二：手动构建

#### 步骤1：安装依赖

```bash
python -m pip install -r requirements.txt --upgrade
```

#### 步骤2：使用 PyInstaller 构建

```bash
python -m pyinstaller ai_web_reader.spec
```

#### 步骤3：使用 cx_Freeze 构建（可选）

```bash
python setup.py build_exe
```

## 运行软件

### 直接运行可执行文件

1. 打开 `dist\AIWebReader\` 目录
2. 双击 `AIWebReader.exe` 文件
3. 软件会自动启动Streamlit服务器并打开浏览器
4. 在浏览器中使用AI Web Reader

### 命令行运行

```bash
cd dist\AIWebReader
AIWebReader.exe
```

## 使用说明

1. **输入网页URL**
   - 在输入框中输入要分析的网页URL
   - 例如：`https://example.com`

2. **选择配置选项**
   - **处理动态内容**：启用后会使用Selenium处理JavaScript生成的动态内容
   - **最大视频时长**：超过此时长的视频将被跳过（默认为600秒）
   - **处理视频内容**：启用后会分析网页中的视频内容
   - **使用本地模型**：启用后会使用本地大模型进行总结

3. **开始分析**
   - 点击"开始分析"按钮
   - 等待分析完成
   - 查看分析结果

4. **查看结果**
   - **网页摘要**：显示网页文本的总结
   - **视频分析**：显示视频内容的分析结果
   - **综合分析**：显示网页和视频内容的综合报告

## 注意事项

### 系统要求

- **操作系统**：Windows 10/11
- **内存**：建议至少 8GB RAM
- **存储空间**：至少 2GB 可用空间
- **网络连接**：需要网络连接才能爬取网页和下载视频

### 必要的系统依赖

1. **FFmpeg**（用于视频和音频处理）
   - 下载地址：https://ffmpeg.org/download.html
   - 将FFmpeg的bin目录添加到系统PATH

2. **Tesseract OCR**（用于文字识别）
   - 下载地址：https://github.com/tesseract-ocr/tesseract
   - 将Tesseract的安装目录添加到系统PATH
   - 安装中文语言包（可选，用于识别中文）

3. **Chrome浏览器**（用于Selenium动态网页爬取）
   - 确保已安装最新版本的Chrome浏览器
   - WebDriver会自动下载

### 配置文件

- 如果需要使用OpenAI API，请在 `.env` 文件中配置：
  ```
  OPENAI_API_KEY=your_api_key
  ```
- `.env` 文件应放置在与 `AIWebReader.exe` 相同的目录中

## 故障排除

### 1. 构建失败

- **依赖安装失败**：
  - 检查网络连接
  - 尝试手动安装依赖：`python -m pip install -r requirements.txt --upgrade --proxy=http://proxy:port`

- **PyInstaller构建失败**：
  - 确保已安装最新版本的PyInstaller：`python -m pip install pyinstaller --upgrade`
  - 检查 `ai_web_reader.spec` 文件中的配置是否正确
  - 尝试使用 `--debug` 选项查看详细错误信息：`python -m pyinstaller ai_web_reader.spec --debug all`

### 2. 运行失败

- **缺少系统依赖**：
  - 确保已安装并配置好 FFmpeg 和 Tesseract OCR
  - 检查系统PATH中是否包含这些依赖的路径

- **浏览器无法打开**：
  - 检查浏览器是否已安装
  - 尝试手动打开 `http://localhost:8501`

- **内存不足**：
  - 关闭其他占用内存的程序
  - 减少同时处理的视频数量
  - 降低视频时长限制

### 3. 功能异常

- **无法爬取网页**：
  - 检查网络连接
  - 确保网页URL格式正确
  - 尝试启用"处理动态内容"选项

- **无法处理视频**：
  - 确保视频URL可访问
  - 检查FFmpeg是否正确安装
  - 尝试降低视频时长限制

- **语音识别失败**：
  - 确保音频质量良好
  - 检查Whisper模型是否已正确下载
  - 尝试使用更小的Whisper模型（在 `video_content_analyzer.py` 中修改）

### 4. 性能问题

- **分析速度慢**：
  - 减少视频时长限制
  - 关闭"处理视频内容"选项（如果不需要）
  - 尝试使用更小的模型

- **内存占用高**：
  - 关闭其他程序
  - 减少同时处理的视频数量
  - 降低视频时长限制

## 常见问题

### Q: 软件需要一直运行吗？
A: 是的，软件运行时会启动一个本地Web服务器，关闭软件后服务器会停止。

### Q: 可以在没有网络的情况下使用吗？
A: 部分功能可以使用，但需要网络连接来爬取网页和下载视频。如果使用本地模型，可以在离线状态下进行内容总结。

### Q: 支持哪些视频平台？
A: 支持大多数主流视频平台，包括YouTube、Vimeo、Dailymotion等，以及直接的视频文件链接。

### Q: 如何更新软件？
A: 需要重新下载最新的源代码，然后重新构建软件。

### Q: 可以在其他操作系统上运行吗？
A: 当前构建配置主要针对Windows系统，需要修改配置文件才能在其他操作系统上运行。

## 技术支持

如果遇到无法解决的问题，可以：

1. 检查是否有最新版本的源代码
2. 查看错误日志（如果有）
3. 检查依赖安装是否正确
4. 尝试重新构建软件

## 许可证

请参考主项目的许可证。
