import whisper
import cv2
import numpy as np
from PIL import Image
from transformers import pipeline
import os

class VideoContentAnalyzer:
    def __init__(self):
        # 加载Whisper模型用于语音识别
        print("正在加载Whisper模型...")
        self.whisper_model = whisper.load_model("base")  # 可以根据需要选择更大的模型，如"small", "medium", "large"
        
        # 加载图像分类模型
        print("正在加载图像分类模型...")
        self.image_classifier = pipeline("image-classification", model="google/vit-base-patch16-224")
        
        # 加载目标检测模型
        print("正在加载目标检测模型...")
        self.object_detector = pipeline("object-detection", model="facebook/detr-resnet-50")
    
    def transcribe_audio(self, audio_path, language="auto"):
        """
        将音频转换为文字
        :param audio_path: 音频文件路径
        :param language: 语言，默认为自动检测
        :return: 转录的文字
        """
        try:
            print(f"正在转录音频: {audio_path}")
            
            # 使用Whisper转录音频
            result = self.whisper_model.transcribe(audio_path, language=language)
            
            # 获取转录文本
            transcription = result.get("text", "")
            
            # 获取分段文本，包含时间戳
            segments = result.get("segments", [])
            segmented_text = []
            for segment in segments:
                start = segment.get("start", 0)
                end = segment.get("end", 0)
                text = segment.get("text", "")
                segmented_text.append({
                    "start": start,
                    "end": end,
                    "text": text
                })
            
            print("音频转录完成")
            return {
                "full_text": transcription,
                "segments": segmented_text
            }
            
        except Exception as e:
            print(f"音频转录失败: {e}")
            return {
                "full_text": "",
                "segments": []
            }
    
    def analyze_image(self, image_path):
        """
        分析图像内容
        :param image_path: 图像文件路径
        :return: 图像分析结果
        """
        try:
            image = Image.open(image_path)
            
            # 图像分类
            classification = self.image_classifier(image)
            
            # 目标检测
            detection = self.object_detector(image)
            
            return {
                "classification": classification,
                "detection": detection
            }
            
        except Exception as e:
            print(f"图像分析失败: {e}")
            return {
                "classification": [],
                "detection": []
            }
    
    def analyze_video_content(self, video_path, frame_interval=60):
        """
        全面分析视频内容
        :param video_path: 视频文件路径
        :param frame_interval: 帧分析间隔
        :return: 视频内容分析结果
        """
        try:
            # 1. 提取音频并转录
            audio_path = os.path.splitext(video_path)[0] + ".wav"
            if not os.path.exists(audio_path):
                # 如果音频文件不存在，使用ffmpeg提取
                print("正在提取音频...")
                cmd = f"ffmpeg -i '{video_path}' -vn -acodec pcm_s16le -ar 16000 -ac 1 '{audio_path}'"
                os.system(cmd)
            
            transcription_result = self.transcribe_audio(audio_path)
            
            # 2. 分析视频帧
            print("正在分析视频帧...")
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise Exception("无法打开视频文件")
            
            frame_count = 0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            frame_analyses = []
            key_frames = []
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if frame_count % frame_interval == 0:
                    # 保存当前帧用于分析
                    temp_frame_path = f"temp_frame_{frame_count}.jpg"
                    cv2.imwrite(temp_frame_path, frame)
                    
                    # 分析帧
                    frame_analysis = self.analyze_image(temp_frame_path)
                    
                    # 计算时间戳
                    timestamp = frame_count / fps
                    
                    frame_info = {
                        "timestamp": timestamp,
                        "frame_number": frame_count,
                        "analysis": frame_analysis
                    }
                    
                    frame_analyses.append(frame_info)
                    
                    # 保存关键帧路径
                    key_frames.append(temp_frame_path)
                
                frame_count += 1
            
            cap.release()
            
            # 3. 生成视频摘要
            video_summary = self.generate_video_summary(transcription_result, frame_analyses)
            
            return {
                "transcription": transcription_result,
                "frame_analyses": frame_analyses,
                "key_frames": key_frames,
                "summary": video_summary
            }
            
        except Exception as e:
            print(f"视频内容分析失败: {e}")
            return {
                "transcription": {"full_text": "", "segments": []},
                "frame_analyses": [],
                "key_frames": [],
                "summary": ""
            }
    
    def generate_video_summary(self, transcription_result, frame_analyses):
        """
        生成视频摘要
        :param transcription_result: 转录结果
        :param frame_analyses: 帧分析结果
        :return: 视频摘要
        """
        try:
            # 从转录文本中提取关键词
            full_text = transcription_result.get("full_text", "")
            
            # 从帧分析中提取主要场景和对象
            main_scenes = []
            detected_objects = []
            
            for frame_analysis in frame_analyses:
                classification = frame_analysis.get("analysis", {}).get("classification", [])
                if classification:
                    top_class = classification[0].get("label", "")
                    if top_class not in main_scenes:
                        main_scenes.append(top_class)
                
                detection = frame_analysis.get("analysis", {}).get("detection", [])
                for obj in detection:
                    label = obj.get("label", "")
                    if label not in detected_objects:
                        detected_objects.append(label)
            
            # 生成简单摘要
            summary = f"视频主要内容：{full_text[:200]}...\n"
            summary += f"主要场景：{', '.join(main_scenes)}\n"
            summary += f"出现的主要对象：{', '.join(detected_objects)}\n"
            
            return summary
            
        except Exception as e:
            print(f"生成视频摘要失败: {e}")
            return "无法生成视频摘要"
    
    def analyze_webpage_video(self, video_url):
        """
        分析网页中的视频
        :param video_url: 视频URL
        :return: 分析结果
        """
        from video_processor import VideoProcessor
        
        try:
            # 1. 下载视频
            processor = VideoProcessor()
            video_path = processor.download_video(video_url)
            
            if not video_path:
                return {"error": "视频下载失败"}
            
            # 2. 分析视频内容
            result = self.analyze_video_content(video_path)
            
            # 3. 添加视频基本信息
            video_info = processor.get_video_info(video_path)
            result["video_info"] = video_info
            result["video_url"] = video_url
            
            return result
            
        except Exception as e:
            print(f"分析网页视频失败: {e}")
            return {"error": str(e)}
