import streamlit as st
from web_crawler import WebCrawler
from video_processor import VideoProcessor
from video_content_analyzer import VideoContentAnalyzer
from llm_integrator import LLMIntegrator
import os
import tempfile
import sys

# 设置页面配置
st.set_page_config(
    page_title="AI Web Reader",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 配置临时目录，确保在网页环境中可用
temp_dir = os.path.join(tempfile.gettempdir(), "ai_web_reader")
os.makedirs(temp_dir, exist_ok=True)

# 页面标题和介绍
st.title("🤖 AI Web Reader")
st.markdown("能够读取网页内容并理解视频的AI系统")

# 部署说明
with st.expander("🚀 部署说明"):
    st.markdown("""
    这是一个基于Streamlit的网页应用，可以直接部署到以下平台：
    
    ### 1. Streamlit Community Cloud（推荐）
    - 免费使用
    - 部署简单，无需服务器
    - 支持自动更新
    - 访问 [Streamlit Community Cloud](https://streamlit.io/cloud) 了解更多
    
    ### 2. Docker部署
    - 支持本地部署和云服务器部署
    - 提供Dockerfile，一键构建镜像
    - 高度可定制
    
    ### 3. 云服务器部署
    - 支持AWS、Azure、GCP等
    - 完全控制服务器环境
    - 适合大规模使用
    
    详细部署指南请参考 `DEPLOYMENT.md` 文件。
    """)

# 初始化组件
@st.cache_resource
def init_components():
    """
    初始化各个组件，使用Streamlit的缓存机制，避免重复初始化
    """
    try:
        crawler = WebCrawler()
        processor = VideoProcessor(output_dir=temp_dir)
        analyzer = VideoContentAnalyzer()
        # 默认使用OpenAI API，如需使用本地模型，请设置use_local_model=True
        llm = LLMIntegrator(use_local_model=False)
        return crawler, processor, analyzer, llm
    except Exception as e:
        st.error(f"初始化组件失败: {e}")
        st.error("请检查依赖是否正确安装，或查看日志获取详细错误信息")
        st.stop()

# 初始化组件
try:
    crawler, processor, analyzer, llm = init_components()
except Exception as e:
    st.error(f"初始化组件失败: {e}")
    st.stop()

# 侧边栏设置
with st.sidebar:
    st.header("设置")
    
    # 网页爬取设置
    st.subheader("网页爬取")
    dynamic_content = st.checkbox("处理动态内容", value=False, help="使用Selenium处理JavaScript生成的动态内容")
    
    # 视频处理设置
    st.subheader("视频处理")
    max_video_duration = st.slider("最大视频时长（秒）", 60, 3600, 600, help="超过此时长的视频将被跳过")
    process_videos = st.checkbox("处理视频内容", value=True, help="分析网页中的视频内容")
    
    # 大模型设置
    st.subheader("大模型")
    use_local_model = st.checkbox("使用本地模型", value=False, help="使用本地大模型进行总结，需要提前下载模型")
    if use_local_model:
        local_model_path = st.text_input("本地模型路径", value="", help="本地大模型的路径")
    
    # 重置按钮
    if st.button("重置", type="primary"):
        st.rerun()

# 主界面
col1, col2 = st.columns([1, 1])

with col1:
    # 输入URL
    st.header("输入")
    url = st.text_input("请输入网页URL", placeholder="https://example.com")
    
    # 分析按钮
    analyze_button = st.button("开始分析", type="primary", use_container_width=True)

with col2:
    # 显示分析进度
    st.header("进度")
    progress_bar = st.progress(0)
    status_text = st.empty()

# 分析结果显示区域
st.header("分析结果")
result_tabs = st.tabs(["网页摘要", "视频分析", "综合分析"])

# 分析过程
if analyze_button and url:
    try:
        # 更新进度
        progress_bar.progress(0)
        status_text.text("开始分析网页...")
        
        # 1. 爬取网页内容
        status_text.text("正在爬取网页内容...")
        html_content = crawler.get_page_content(url, dynamic=dynamic_content)
        
        if not html_content:
            st.error("无法获取网页内容")
            st.stop()
        
        progress_bar.progress(20)
        
        # 2. 提取网页文本
        status_text.text("正在提取网页文本...")
        webpage_text = crawler.extract_text(html_content)
        
        progress_bar.progress(40)
        
        # 3. 提取视频链接
        video_links = crawler.extract_video_links(html_content, url)
        video_analysis_results = []
        
        if process_videos and video_links:
            status_text.text(f"发现 {len(video_links)} 个视频，正在分析...")
            
            for i, video_url in enumerate(video_links):
                status_text.text(f"正在分析视频 {i+1}/{len(video_links)}: {video_url}")
                
                # 分析视频内容
                video_result = analyzer.analyze_webpage_video(video_url)
                video_analysis_results.append(video_result)
            
        progress_bar.progress(70)
        
        # 4. 使用大模型生成摘要
        status_text.text("正在生成摘要...")
        
        # 总结网页文本
        text_summary = llm.summarize_text(webpage_text, max_length=500)
        
        # 总结视频内容
        video_summaries = []
        for i, video_result in enumerate(video_analysis_results):
            if "error" not in video_result:
                video_summary = llm.summarize_video_content(video_result, max_length=300)
                video_summaries.append({
                    "video_index": i,
                    "video_url": video_result.get("video_url", ""),
                    "summary": video_summary
                })
        
        # 生成综合分析
        comprehensive_analysis = llm.analyze_webpage_content(webpage_text, video_analysis_results)
        
        progress_bar.progress(100)
        status_text.text("分析完成！")
        
        # 显示结果
        with result_tabs[0]:
            st.subheader("网页文本摘要")
            st.write(text_summary)
            
            # 显示原始文本（可选）
            with st.expander("查看完整文本"):
                st.text_area("网页文本", webpage_text, height=300)
        
        with result_tabs[1]:
            st.subheader("视频分析")
            
            if video_analysis_results:
                for i, video_result in enumerate(video_analysis_results):
                    with st.expander(f"视频 {i+1}: {video_result.get('video_url', '未知URL')}"):
                        if "error" in video_result:
                            st.error(video_result["error"])
                        else:
                            # 显示视频信息
                            video_info = video_result.get("video_info", {})
                            if video_info:
                                st.write(f"视频时长: {video_info.get('duration', 0)}秒")
                                st.write(f"分辨率: {video_info.get('width', 0)}x{video_info.get('height', 0)}")
                            
                            # 显示视频转录文本
                            transcription = video_result.get("transcription", {}).get("full_text", "")
                            if transcription:
                                st.subheader("语音转录")
                                st.write(transcription)
                            
                            # 显示视频摘要
                            video_summary = llm.summarize_video_content(video_result, max_length=200)
                            st.subheader("视频摘要")
                            st.write(video_summary)
            else:
                st.write("未发现视频或未处理视频")
        
        with result_tabs[2]:
            st.subheader("综合分析")
            st.write(comprehensive_analysis["comprehensive_analysis"])
            
    except Exception as e:
        st.error(f"分析过程中发生错误: {e}")
        import traceback
        st.text(traceback.format_exc())
        progress_bar.progress(0)
        status_text.text("分析失败")

# 页脚
st.markdown("---")
st.write("AI Web Reader - 能够读取网页内容并理解视频的AI系统")
