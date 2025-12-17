import os
from dotenv import load_dotenv
from openai import OpenAI
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

# 加载环境变量
load_dotenv()

class LLMIntegrator:
    def __init__(self, use_local_model=False, local_model_path=None):
        """
        初始化大模型集成器
        :param use_local_model: 是否使用本地模型
        :param local_model_path: 本地模型路径
        """
        self.use_local_model = use_local_model
        
        if use_local_model:
            # 初始化本地模型
            self._init_local_model(local_model_path)
        else:
            # 初始化OpenAI API
            self._init_openai()
    
    def _init_openai(self):
        """
        初始化OpenAI API客户端
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            # 如果没有API Key，设置一个默认值，实际运行时会报错，但不影响程序启动
            print("警告: OPENAI_API_KEY 环境变量未设置，将无法使用OpenAI API")
            self.client = None
        else:
            self.client = OpenAI(api_key=api_key)
        self.model = "gpt-3.5-turbo"  # 可以根据需要选择更大的模型，如"gpt-4"
    
    def _init_local_model(self, model_path):
        """
        初始化本地模型
        :param model_path: 本地模型路径
        """
        try:
            print(f"正在加载本地模型: {model_path}")
            
            # 加载模型和分词器
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_path,
                device_map="auto",  # 自动分配设备
                torch_dtype="auto",  # 自动选择数据类型
                low_cpu_mem_usage=True
            )
            
            # 创建文本生成管道
            self.pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer
            )
            
            print("本地模型加载完成")
            
        except Exception as e:
            print(f"加载本地模型失败: {e}")
            raise
    
    def summarize_text(self, text, max_length=200, temperature=0.7):
        """
        总结文本内容
        :param text: 要总结的文本
        :param max_length: 摘要最大长度
        :param temperature: 生成温度
        :return: 文本摘要
        """
        try:
            prompt = f"请总结以下文本，保持关键信息完整，长度不超过{max_length}字：\n\n{text}"
            
            if self.use_local_model:
                # 使用本地模型生成摘要
                result = self.pipeline(
                    prompt,
                    max_new_tokens=max_length,
                    temperature=temperature,
                    do_sample=True,
                    top_p=0.95,
                    top_k=50,
                    num_return_sequences=1
                )
                summary = result[0]["generated_text"].replace(prompt, "").strip()
            else:
                # 使用OpenAI API生成摘要
                if not self.client:
                    return "错误: 未配置OpenAI API Key"
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "你是一个专业的文本总结助手，能够准确提取关键信息并生成简洁的摘要。"},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_length,
                    temperature=temperature
                )
                summary = response.choices[0].message.content.strip()
            
            return summary
            
        except Exception as e:
            print(f"文本总结失败: {e}")
            return f"无法生成文本摘要: {str(e)}"
    
    def summarize_video_content(self, video_analysis_result, max_length=300, temperature=0.7):
        """
        总结视频内容
        :param video_analysis_result: 视频分析结果
        :param max_length: 摘要最大长度
        :param temperature: 生成温度
        :return: 视频内容摘要
        """
        try:
            # 提取视频分析结果中的关键信息
            transcription = video_analysis_result.get("transcription", {}).get("full_text", "")
            frame_analyses = video_analysis_result.get("frame_analyses", [])
            video_info = video_analysis_result.get("video_info", {})
            
            # 提取主要场景和对象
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
            
            # 构建视频信息提示
            video_info_text = f"视频时长: {video_info.get('duration', 0)}秒，分辨率: {video_info.get('width', 0)}x{video_info.get('height', 0)}"
            scenes_text = f"主要场景: {', '.join(main_scenes)}" if main_scenes else "未识别到明显场景"
            objects_text = f"主要对象: {', '.join(detected_objects)}" if detected_objects else "未识别到明显对象"
            
            # 构建提示
            prompt = f"请根据以下信息总结视频内容，包括主要内容、关键信息和核心观点，长度不超过{max_length}字：\n\n"
            prompt += f"视频基本信息：{video_info_text}\n"
            prompt += f"{scenes_text}\n"
            prompt += f"{objects_text}\n"
            prompt += f"视频转录文本：{transcription[:500]}...\n"
            
            if self.use_local_model:
                # 使用本地模型生成视频摘要
                result = self.pipeline(
                    prompt,
                    max_new_tokens=max_length,
                    temperature=temperature,
                    do_sample=True,
                    top_p=0.95,
                    top_k=50,
                    num_return_sequences=1
                )
                summary = result[0]["generated_text"].replace(prompt, "").strip()
            else:
                # 使用OpenAI API生成视频摘要
                if not self.client:
                    return "错误: 未配置OpenAI API Key"
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "你是一个专业的视频内容分析助手，能够根据视频的转录文本、场景和对象识别结果，生成准确、简洁的视频内容摘要。"},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_length,
                    temperature=temperature
                )
                summary = response.choices[0].message.content.strip()
            
            return summary
            
        except Exception as e:
            print(f"视频内容总结失败: {e}")
            return f"无法生成视频内容摘要: {str(e)}"
    
    def answer_question(self, context, question, temperature=0.7):
        """
        根据上下文回答问题
        :param context: 上下文信息
        :param question: 问题
        :param temperature: 生成温度
        :return: 回答
        """
        try:
            prompt = f"根据以下上下文，回答问题：\n\n上下文：{context}\n\n问题：{question}\n\n回答："
            
            if self.use_local_model:
                # 使用本地模型回答问题
                result = self.pipeline(
                    prompt,
                    max_new_tokens=200,
                    temperature=temperature,
                    do_sample=True,
                    top_p=0.95,
                    top_k=50,
                    num_return_sequences=1
                )
                answer = result[0]["generated_text"].replace(prompt, "").strip()
            else:
                # 使用OpenAI API回答问题
                if not self.client:
                    return "错误: 未配置OpenAI API Key"
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "你是一个专业的问答助手，能够根据提供的上下文准确回答问题。"},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=200,
                    temperature=temperature
                )
                answer = response.choices[0].message.content.strip()
            
            return answer
            
        except Exception as e:
            print(f"回答问题失败: {e}")
            return f"无法回答问题: {str(e)}"
    
    def analyze_webpage_content(self, webpage_text, video_analysis_results=None):
        """
        分析网页内容，包括文本和视频
        :param webpage_text: 网页文本内容
        :param video_analysis_results: 视频分析结果列表
        :return: 综合分析结果
        """
        try:
            # 总结网页文本
            text_summary = self.summarize_text(webpage_text, max_length=300)
            
            # 总结视频内容
            video_summaries = []
            if video_analysis_results:
                for i, video_result in enumerate(video_analysis_results):
                    if "error" not in video_result:
                        video_summary = self.summarize_video_content(video_result, max_length=200)
                        video_summaries.append({
                            "video_index": i,
                            "video_url": video_result.get("video_url", ""),
                            "summary": video_summary
                        })
            
            # 生成综合分析
            prompt = f"请根据以下信息，生成网页内容的综合分析：\n\n"
            prompt += f"网页文本摘要：{text_summary}\n\n"
            
            if video_summaries:
                prompt += "视频内容摘要：\n"
                for video_summary in video_summaries:
                    prompt += f"视频{video_summary['video_index']} ({video_summary['video_url']})：{video_summary['summary']}\n"
            
            prompt += "\n请生成一份全面的网页内容分析，包括主要主题、关键信息、视频内容总结和整体评估。"
            
            if self.use_local_model:
                # 使用本地模型生成综合分析
                result = self.pipeline(
                    prompt,
                    max_new_tokens=500,
                    temperature=0.7,
                    do_sample=True,
                    top_p=0.95,
                    top_k=50,
                    num_return_sequences=1
                )
                comprehensive_analysis = result[0]["generated_text"].replace(prompt, "").strip()
            else:
                # 使用OpenAI API生成综合分析
                if not self.client:
                    return {"text_summary": text_summary, "video_summaries": video_summaries, "comprehensive_analysis": "错误: 未配置OpenAI API Key"}
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "你是一个专业的网页内容分析助手，能够综合分析网页的文本和视频内容，生成全面、准确的分析报告。"},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=500,
                    temperature=0.7
                )
                comprehensive_analysis = response.choices[0].message.content.strip()
            
            return {
                "text_summary": text_summary,
                "video_summaries": video_summaries,
                "comprehensive_analysis": comprehensive_analysis
            }
            
        except Exception as e:
            print(f"分析网页内容失败: {e}")
            return {
                "text_summary": "无法生成文本摘要",
                "video_summaries": [],
                "comprehensive_analysis": f"无法生成综合分析: {str(e)}"
            }
