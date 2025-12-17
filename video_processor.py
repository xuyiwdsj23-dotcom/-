import os
import yt_dlp
import cv2
import numpy as np
from PIL import Image
import pytesseract

class VideoProcessor:
    def __init__(self, output_dir="downloads"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def download_video(self, video_url, max_duration=600):
        """
        下载视频
        :param video_url: 视频URL
        :param max_duration: 最大下载时长（秒）
        :return: 下载的视频路径
        """
        try:
            # 配置yt-dlp
            ydl_opts = {
                'format': 'best[ext=mp4]',
                'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
                'noplaylist': True,
                'quiet': True,
                'no_warnings': True,
                # 限制下载时长
                'postprocessors': [{
                    'key': 'FFmpegVideoConvertor',
                    'preferedformat': 'mp4',
                }],
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # 先获取视频信息，检查时长
                info_dict = ydl.extract_info(video_url, download=False)
                duration = info_dict.get('duration', 0)
                
                if duration > max_duration:
                    print(f"视频时长超过限制 ({duration}秒 > {max_duration}秒)")
                    return None
                
                # 下载视频
                print(f"正在下载视频: {info_dict.get('title', '未知标题')}")
                ydl.download([video_url])
                
                # 获取下载的文件路径
                filename = ydl.prepare_filename(info_dict)
                # 转换为mp4格式
                if not filename.endswith('.mp4'):
                    filename = os.path.splitext(filename)[0] + '.mp4'
                
                if os.path.exists(filename):
                    print(f"视频下载完成: {filename}")
                    return filename
                else:
                    print("视频下载失败，文件不存在")
                    return None
                    
        except Exception as e:
            print(f"视频下载失败: {e}")
            return None
    
    def extract_audio(self, video_path, audio_format="wav"):
        """
        从视频中提取音频
        :param video_path: 视频路径
        :param audio_format: 音频格式
        :return: 音频文件路径
        """
        try:
            audio_path = os.path.splitext(video_path)[0] + f".{audio_format}"
            
            # 使用ffmpeg提取音频
            cmd = f"ffmpeg -i '{video_path}' -vn -acodec pcm_s16le -ar 16000 -ac 1 '{audio_path}'"
            os.system(cmd)
            
            if os.path.exists(audio_path):
                print(f"音频提取完成: {audio_path}")
                return audio_path
            else:
                print("音频提取失败")
                return None
                
        except Exception as e:
            print(f"音频提取失败: {e}")
            return None
    
    def extract_frames(self, video_path, frame_interval=30):
        """
        从视频中提取帧
        :param video_path: 视频路径
        :param frame_interval: 帧间隔
        :return: 帧文件列表
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                print("无法打开视频文件")
                return []
            
            frame_count = 0
            extracted_frames = []
            video_name = os.path.splitext(os.path.basename(video_path))[0]
            frames_dir = os.path.join(self.output_dir, f"frames_{video_name}")
            os.makedirs(frames_dir, exist_ok=True)
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if frame_count % frame_interval == 0:
                    frame_path = os.path.join(frames_dir, f"frame_{frame_count:06d}.jpg")
                    cv2.imwrite(frame_path, frame)
                    extracted_frames.append(frame_path)
                
                frame_count += 1
            
            cap.release()
            print(f"共提取 {len(extracted_frames)} 帧")
            return extracted_frames
            
        except Exception as e:
            print(f"帧提取失败: {e}")
            return []
    
    def ocr_frame(self, frame_path):
        """
        对单帧图像进行OCR文字识别
        :param frame_path: 帧图像路径
        :return: 识别的文字
        """
        try:
            # 读取图像
            img = cv2.imread(frame_path)
            if img is None:
                return ""
            
            # 转换为灰度图
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 增强对比度
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)
            
            # 使用Tesseract进行OCR
            text = pytesseract.image_to_string(enhanced, lang='chi_sim+eng')
            return text.strip()
            
        except Exception as e:
            print(f"OCR失败: {e}")
            return ""
    
    def analyze_video_frames(self, video_path, frame_interval=60):
        """
        分析视频帧，提取关键信息
        :param video_path: 视频路径
        :param frame_interval: 帧间隔
        :return: 帧分析结果
        """
        frames = self.extract_frames(video_path, frame_interval)
        frame_analysis = []
        
        for frame_path in frames:
            ocr_text = self.ocr_frame(frame_path)
            if ocr_text:
                frame_info = {
                    'frame_path': frame_path,
                    'ocr_text': ocr_text
                }
                frame_analysis.append(frame_info)
        
        return frame_analysis
    
    def get_video_info(self, video_path):
        """
        获取视频基本信息
        :param video_path: 视频路径
        :return: 视频信息字典
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return {}
            
            info = {
                'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                'fps': cap.get(cv2.CAP_PROP_FPS),
                'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                'duration': int(cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)) if cap.get(cv2.CAP_PROP_FPS) > 0 else 0
            }
            
            cap.release()
            return info
            
        except Exception as e:
            print(f"获取视频信息失败: {e}")
            return {}
