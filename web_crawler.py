import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

class WebCrawler:
    def __init__(self):
        # 配置Selenium
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # 无头模式
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )
    
    def __del__(self):
        # 关闭浏览器
        if hasattr(self, 'driver'):
            self.driver.quit()
    
    def get_page_content(self, url, dynamic=False):
        """
        获取网页内容
        :param url: 网页URL
        :param dynamic: 是否需要处理动态内容
        :return: 网页HTML内容
        """
        if dynamic:
            return self._get_dynamic_content(url)
        else:
            return self._get_static_content(url)
    
    def _get_static_content(self, url):
        """
        获取静态网页内容
        """
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"静态爬取失败: {e}")
            return None
    
    def _get_dynamic_content(self, url):
        """
        获取动态网页内容
        """
        try:
            self.driver.get(url)
            # 等待页面加载
            time.sleep(3)
            # 滚动到底部加载更多内容
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            return self.driver.page_source
        except Exception as e:
            print(f"动态爬取失败: {e}")
            return None
    
    def extract_text(self, html_content):
        """
        从HTML内容中提取文本
        """
        if not html_content:
            return ""
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 移除脚本和样式标签
        for script in soup(['script', 'style', 'noscript', 'iframe', 'svg']):
            script.extract()
        
        # 提取正文内容（优先考虑常见的正文标签）
        main_content = soup.find('main') or soup.find('article') or soup.find('div', class_=lambda x: x and ('content' in x.lower() or 'main' in x.lower()))
        
        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        else:
            # 如果找不到明确的正文标签，提取整个页面文本
            text = soup.get_text(separator='\n', strip=True)
        
        # 清理文本
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        cleaned_text = '\n'.join(lines)
        
        return cleaned_text
    
    def extract_video_links(self, html_content, url):
        """
        从HTML内容中提取视频链接
        """
        if not html_content:
            return []
        
        soup = BeautifulSoup(html_content, 'html.parser')
        video_links = []
        
        # 提取video标签的src
        for video in soup.find_all('video'):
            src = video.get('src')
            if src:
                # 处理相对路径
                if src.startswith('http'):
                    video_links.append(src)
                else:
                    from urllib.parse import urljoin
                    video_links.append(urljoin(url, src))
        
        # 提取iframe标签中的视频（如YouTube、Vimeo等）
        for iframe in soup.find_all('iframe'):
            src = iframe.get('src')
            if src:
                if any(platform in src for platform in ['youtube.com', 'vimeo.com', 'dailymotion.com']):
                    video_links.append(src)
        
        # 提取包含video的meta标签或链接
        for link in soup.find_all('a'):
            href = link.get('href')
            if href and any(ext in href.lower() for ext in ['.mp4', '.avi', '.mov', '.wmv', '.flv']):
                if href.startswith('http'):
                    video_links.append(href)
                else:
                    from urllib.parse import urljoin
                    video_links.append(urljoin(url, href))
        
        # 去重
        return list(set(video_links))
