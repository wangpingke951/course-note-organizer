import logging
import os
import tempfile
import json
from typing import Optional, Dict, Any, List
from urllib.parse import urlparse
import requests
from sqlalchemy.orm import Session
from database.models import Record
from repositories.record_repository import RecordRepository
from core.exceptions import ValidationException, ProcessingException
from core.config import settings

logger = logging.getLogger(__name__)

class ParseService:
    """解析服务类 - 处理多模态输入"""
    
    def __init__(self, db: Session):
        self.db = db
        self.record_repo = RecordRepository(db)
    
    def parse_screenshot(self, image_data: bytes, user_id: int, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """解析截图（OCR处理）"""
        try:
            logger.info(f"开始解析截图，用户ID: {user_id}")
            
            # 验证图像数据
            if not image_data or len(image_data) == 0:
                raise ValidationException("图像数据不能为空")
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_file:
                temp_file.write(image_data)
                temp_file_path = temp_file.name
            
            try:
                # 使用OCR提取文本
                extracted_text = self._extract_text_from_image(temp_file_path)

                # 清理OCR噪音和乱码
                cleaned_text = self._clean_ocr_text(extracted_text)

                # 预处理文本
                processed_text = self._preprocess_text(cleaned_text)
                
                # 生成摘要和标签
                title, summary, tags = self._generate_summary_and_tags(processed_text)
                
                # 创建记录
                record_data = {
                    "user_id": user_id,
                    "source_type": "screenshot",
                    "content": processed_text,
                    "summary": summary,
                    "tags": tags,
                    "record_metadata": metadata or {}
                }
                
                record = self.record_repo.create(record_data)
                
                logger.info(f"截图解析成功，记录ID: {record.id}")
                
                return {
                    "id": record.id,
                    "title": title,
                    "content": record.content,
                    "summary": record.summary,
                    "tags": record.tags,
                    "source_type": record.source_type,
                    "created_at": record.created_at.isoformat()
                }
                
            finally:
                # 清理临时文件
                if os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
                    
        except Exception as e:
            logger.error(f"截图解析失败: {str(e)}")
            raise ProcessingException(f"截图解析失败: {str(e)}")
    
    def parse_url(self, url: str, user_id: int, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """解析URL（网页内容提取）"""
        try:
            logger.info(f"开始解析URL: {url}, 用户ID: {user_id}")
            
            # 验证URL格式
            parsed_url = urlparse(url)
            if not parsed_url.scheme or not parsed_url.netloc:
                raise ValidationException("无效的URL格式")
            
            # 获取网页内容
            webpage_content = self._fetch_webpage_content(url)
            
            # 提取关键信息
            title, content, open_graph = self._extract_webpage_info(webpage_content, url)
            
            # 预处理内容
            processed_content = self._preprocess_web_content(content, title)
            
            # 生成摘要和标签
            title, summary, tags = self._generate_summary_and_tags(processed_content)
            
            # 创建记录
            record_data = {
                "user_id": user_id,
                "source_type": "url",
                "content": processed_content,
                "summary": summary,
                "tags": tags,
                "record_metadata": {
                    "url": url,
                    "title": title,
                    "open_graph": open_graph,
                    **(metadata or {})
                }
            }
            
            record = self.record_repo.create(record_data)
            
            logger.info(f"URL解析成功，记录ID: {record.id}")
            
            return {
                "id": record.id,
                "title": title,
                "content": record.content,
                "summary": record.summary,
                "tags": record.tags,
                "source_type": record.source_type,
                "metadata": record.record_metadata,
                "created_at": record.created_at.isoformat()
            }
            
        except Exception as e:
            logger.error(f"URL解析失败: {str(e)}")
            raise ProcessingException(f"URL解析失败: {str(e)}")

    def parse_text(self, content: str, user_id: int, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """解析文本内容"""
        try:
            logger.info(f"开始解析文本，用户ID: {user_id}")
            
            # 验证文本内容
            if not content or not content.strip():
                raise ValidationException("文本内容为空")
            
            # 预处理文本
            raw_text = content.strip()
            
            # 清理Markdown格式符号
            clean_text = self._clean_markdown_format(raw_text)
            
            # 生成摘要和标签
            title, summary, tags = self._generate_summary_and_tags(clean_text)
            
            # 创建记录
            record_data = {
                "user_id": user_id,
                "source_type": "text",
                "content": clean_text,
                "summary": summary,
                "tags": tags,
                "record_metadata": metadata or {}
            }
            
            record = self.record_repo.create(record_data)
            
            logger.info(f"文本解析成功，记录ID: {record.id}")
            
            return {
                "id": record.id,
                "title": title,
                "content": record.content,
                "summary": record.summary,
                "tags": record.tags,
                "source_type": record.source_type,
                "metadata": record.record_metadata,
                "created_at": record.created_at.isoformat()
            }
            
        except Exception as e:
            logger.error(f"文本解析失败: {str(e)}")
            raise ProcessingException(f"文本解析失败: {str(e)}")

    def parse_file(self, file_data: bytes, filename: str, user_id: int, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """解析文件（PDF、DOCX等）"""
        try:
            logger.info(f"开始解析文件: {filename}, 用户ID: {user_id}")
            
            # 验证文件数据
            if not file_data or len(file_data) == 0:
                raise ValidationException("文件数据不能为空")
            
            # 根据文件类型选择解析方法
            file_extension = filename.lower().split('.')[-1] if '.' in filename else ''
            
            if file_extension in ['pdf']:
                extracted_text = self._parse_pdf_file(file_data)
            elif file_extension in ['docx', 'doc']:
                extracted_text = self._parse_docx_file(file_data)
            elif file_extension in ['txt']:
                extracted_text = self._parse_text_file(file_data)
            else:
                raise ValidationException(f"不支持的文件格式: {file_extension}")
            
            # 预处理文本
            processed_text = self._preprocess_text(extracted_text)
            
            # 生成摘要和标签
            title, summary, tags = self._generate_summary_and_tags(processed_text)
            
            # 创建记录
            record_data = {
                "user_id": user_id,
                "source_type": "file",
                "content": processed_text,
                "summary": summary,
                "tags": tags,
                "record_metadata": {
                    "filename": filename,
                    "file_size": len(file_data),
                    "file_type": file_extension,
                    **(metadata or {})
                }
            }
            
            record = self.record_repo.create(record_data)
            
            logger.info(f"文件解析成功，记录ID: {record.id}")
            
            return {
                "id": record.id,
                "title": title,
                "content": record.content,
                "summary": record.summary,
                "tags": record.tags,
                "source_type": record.source_type,
                "metadata": record.record_metadata,
                "created_at": record.created_at.isoformat()
            }
            
        except Exception as e:
            logger.error(f"文件解析失败: {str(e)}")
            raise ProcessingException(f"文件解析失败: {str(e)}")
    
    def parse_voice(self, audio_data: bytes, user_id: int, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """解析语音（语音转文本）"""
        try:
            logger.info(f"开始解析语音，用户ID: {user_id}")
            
            # 验证音频数据
            if not audio_data or len(audio_data) == 0:
                raise ValidationException("音频数据不能为空")
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_file_path = temp_file.name
            
            try:
                # 语音转文本
                transcribed_text = self._transcribe_audio(temp_file_path)
                
                # 预处理文本
                processed_text = self._preprocess_text(transcribed_text)
                
                # 生成摘要和标签
                title, summary, tags = self._generate_summary_and_tags(processed_text)
                
                # 创建记录
                record_data = {
                    "user_id": user_id,
                    "source_type": "voice",
                    "content": processed_text,
                    "summary": summary,
                    "tags": tags,
                    "record_metadata": metadata or {}
                }
                
                record = self.record_repo.create(record_data)
                
                logger.info(f"语音解析成功，记录ID: {record.id}")
                
                return {
                    "id": record.id,
                    "title": title,
                    "content": record.content,
                    "summary": record.summary,
                    "tags": record.tags,
                    "source_type": record.source_type,
                    "created_at": record.created_at.isoformat()
                }
                
            finally:
                # 清理临时文件
                if os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
                    
        except Exception as e:
            logger.error(f"语音解析失败: {str(e)}")
            raise ProcessingException(f"语音解析失败: {str(e)}")
    
    def _extract_text_from_image(self, image_path: str) -> str:
        """从图像中提取文本（OCR）"""
        import pytesseract
        from PIL import Image

        # 配置 Tesseract 可执行文件路径
        tesseract_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ]
        for path in tesseract_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                break

        # 设置中文语言包路径（优先使用本地 tessdata，回退到 Tesseract 安装目录）
        local_tessdata = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tessdata")
        if os.path.isdir(local_tessdata) and os.path.isfile(os.path.join(local_tessdata, "chi_sim.traineddata")):
            os.environ["TESSDATA_PREFIX"] = local_tessdata

        image = Image.open(image_path)

        # 图像预处理：转灰度
        try:
            image = image.convert("L")
        except Exception:
            pass

        try:
            text = pytesseract.image_to_string(image, lang="chi_sim+eng")
            result = text.strip()
            if result:
                return result
            return "图片未能识别出有效文字。请确认图片中包含清晰的中文或英文文本。"
        except Exception as e:
            logger.warning(f"Tesseract OCR 失败: {str(e)}")
            return "图片未能识别出有效文字。请确认图片中包含清晰的中文或英文文本。"

    def _clean_ocr_text(self, raw_text: str) -> str:
        """使用 DeepSeek 清理 OCR 噪音，移除无意义的乱码片段，修正明显识别错误"""
        if not raw_text or len(raw_text.strip()) < 10:
            return raw_text

        api_key = getattr(settings, "DEEPSEEK_API_KEY", "")
        if not api_key:
            logger.warning("DeepSeek API key 未配置，跳过 OCR 文本清理")
            return raw_text

        try:
            response = requests.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": getattr(settings, "DEEPSEEK_MODEL", "deepseek-chat"),
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "你是一个OCR文本清理专家。你的任务是整理OCR识别出的文本："
                                + chr(10) + "1. 删除明显无意义的乱码片段（如行首行尾的随机字符、数字、符号组合，例如 'a7 Os 口18'）"
                                + chr(10) + "2. 修正明显的OCR识别错误，根据上下文还原正确的汉字（如 '刹牙'→'刷牙'，'蹄手照脚'→'蹑手蹑脚'，'十嘛干暮'→'该干嘛干嘛'）"
                                + chr(10) + "3. 保留所有有意义的完整句子和叙事内容，不要改写、缩写或总结"
                                + chr(10) + "4. 删除邮件签名、水印、页码等非正文印刷标记"
                                + chr(10) + "5. 只输出整理后的文本，不要加任何说明、注释或标记"
                            ),
                        },
                        {"role": "user", "content": "请整理以下OCR识别文本：" + chr(10) + chr(10) + raw_text},
                    ],
                    "max_tokens": 4096,
                    "temperature": 0.1,
                    "stream": False,
                },
                timeout=60,
            )
            if response.status_code != 200:
                logger.warning(f"DeepSeek OCR清理请求失败 ({response.status_code})，使用原始文本")
                return raw_text

            result = response.json()
            choices = result.get("choices", [])
            if choices:
                cleaned = choices[0].get("message", {}).get("content", "").strip()
                if cleaned and len(cleaned) > len(raw_text) * 0.3:
                    return cleaned
            return raw_text
        except Exception as e:
            logger.warning(f"OCR文本清理失败: {str(e)}，使用原始文本")
            return raw_text

    def _fetch_webpage_content(self, url: str) -> str:
        """获取网页内容"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            return response.text
            
        except Exception as e:
            logger.error(f"获取网页内容失败: {str(e)}")
            raise ProcessingException(f"获取网页内容失败: {str(e)}")
    
    def _extract_webpage_info(self, html_content: str, url: str) -> tuple[str, str, Dict[str, Any]]:
        """提取网页关键信息"""
        try:
            from bs4 import BeautifulSoup
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 提取标题
            title = soup.find('title')
            title_text = title.get_text().strip() if title else "无标题"
            
            # 提取Open Graph信息
            open_graph = {}
            og_tags = soup.find_all('meta', property=lambda x: x and x.startswith('og:'))
            for tag in og_tags:
                property_name = tag.get('property', '').replace('og:', '')
                content = tag.get('content', '')
                if property_name and content:
                    open_graph[property_name] = content
            
            # 提取主要内容
            # 优先提取article、main等语义化标签的内容
            content_selectors = [
                'article',
                'main',
                '.content',
                '#content',
                '.article',
                '#article',
                '.post-content',
                '.entry-content'
            ]
            
            content_text = ""
            for selector in content_selectors:
                content_element = soup.select_one(selector)
                if content_element:
                    content_text = content_element.get_text(strip=True)
                    break
            
            # 如果没有找到特定内容区域，提取body内容
            if not content_text:
                body = soup.find('body')
                if body:
                    # 移除脚本和样式
                    for script in body.find_all(['script', 'style']):
                        script.decompose()
                    content_text = body.get_text(strip=True)
            
            # 限制内容长度
            if len(content_text) > 10000:
                content_text = content_text[:10000] + "..."
            
            return title_text, content_text, open_graph
            
        except ImportError:
            logger.warning("BeautifulSoup未安装，使用模拟网页解析")
            # 模拟网页解析结果
            return f"网页标题 - {url}", f"这是从 {url} 获取的模拟网页内容。由于网页解析功能未配置，这是示例文本。", {}
        except Exception as e:
            logger.error(f"网页信息提取失败: {str(e)}")
            return "网页解析失败", f"无法解析网页内容: {str(e)}", {}
    
    def _parse_pdf_file(self, file_data: bytes) -> str:
        """解析PDF文件"""
        try:
            import PyPDF2
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as temp_file:
                temp_file.write(file_data)
                temp_file_path = temp_file.name
            
            try:
                # 读取PDF
                with open(temp_file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
                    
                    return text.strip()
                    
            finally:
                if os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
                    
        except ImportError:
            logger.warning("PyPDF2未安装，使用模拟PDF解析")
            return "这是从PDF文件中提取的模拟文本内容。由于PDF解析功能未配置，这是示例文本。"
        except Exception as e:
            logger.error(f"PDF解析失败: {str(e)}")
            raise ProcessingException(f"PDF解析失败: {str(e)}")
    
    def _parse_docx_file(self, file_data: bytes) -> str:
        """解析DOCX文件"""
        try:
            import docx
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as temp_file:
                temp_file.write(file_data)
                temp_file_path = temp_file.name
            
            try:
                # 读取DOCX
                doc = docx.Document(temp_file_path)
                
                text = ""
                for paragraph in doc.paragraphs:
                    text += paragraph.text + "\n"
                
                return text.strip()
                
            finally:
                if os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
                    
        except ImportError:
            logger.warning("python-docx未安装，使用模拟DOCX解析")
            return "这是从DOCX文件中提取的模拟文本内容。由于DOCX解析功能未配置，这是示例文本。"
        except Exception as e:
            logger.error(f"DOCX解析失败: {str(e)}")
            raise ProcessingException(f"DOCX解析失败: {str(e)}")
    
    def _parse_text_file(self, file_data: bytes) -> str:
        """解析文本文件"""
        try:
            # 尝试UTF-8解码
            text = file_data.decode('utf-8')
            # 清理Markdown格式符号
            text = self._clean_markdown_format(text)
            return text.strip()
        except UnicodeDecodeError:
            # 尝试其他编码
            try:
                text = file_data.decode('gbk')
                # 清理Markdown格式符号
                text = self._clean_markdown_format(text)
                return text.strip()
            except UnicodeDecodeError:
                raise ProcessingException("无法解码文本文件编码")
    
    def _transcribe_audio(self, audio_path: str) -> str:
        """语音转文本"""
        import subprocess

        try:
            # 尝试使用 SpeechRecognition (Google Web Speech API)
            import speech_recognition as sr
            from pydub import AudioSegment

            logger.info("使用 SpeechRecognition 进行语音转录")

            # 转换为 WAV 格式（SpeechRecognition 需要 WAV）
            wav_path = audio_path.replace(".wav", "_converted.wav")
            try:
                audio_segment = AudioSegment.from_file(audio_path)
                audio_segment = audio_segment.set_frame_rate(16000).set_channels(1)
                audio_segment.export(wav_path, format="wav")
            except Exception as e:
                logger.warning(f"音频格式转换失败，尝试直接使用原始文件: {e}")
                wav_path = audio_path

            recognizer = sr.Recognizer()
            with sr.AudioFile(wav_path) as source:
                recognizer.adjust_for_ambient_noise(source)
                audio_data = recognizer.record(source)

            # 依次尝试不同的识别引擎
            text = None
            errors = []

            # 1. Google Web Speech API (免费，需要网络)
            try:
                text = recognizer.recognize_google(audio_data, language="zh-CN")
                logger.info("Google Web Speech 转录成功")
            except sr.UnknownValueError:
                errors.append("Google: 无法识别语音内容")
            except sr.RequestError as e:
                errors.append(f"Google: 请求失败: {e}")

            # 2. 如果 Google 失败，尝试 Sphinx (离线，不需要网络)
            if text is None:
                try:
                    text = recognizer.recognize_sphinx(audio_data, language="zh-CN")
                    logger.info("Sphinx 转录成功")
                except Exception as e:
                    errors.append(f"Sphinx: {e}")

            # 清理临时文件
            if wav_path != audio_path and os.path.exists(wav_path):
                os.unlink(wav_path)

            if text:
                return text

            logger.warning(f"所有语音识别引擎均失败: {'; '.join(errors)}")
            # 返回模拟文本而不是完全失败，以便用户仍可使用功能
            return (
                "（语音识别暂未成功，请检查网络连接或安装语音识别引擎。"
                "支持的引擎：Google Web Speech API（默认，需网络），"
                "或安装 openai-whisper 获得离线识别能力。）"
            )

        except ImportError as e:
            logger.warning(f"语音识别库未安装: {e}")
            # 尝试用 openai-whisper（如果在 requirements 中但未安装）
            try:
                import whisper
                logger.info("使用 Whisper 进行语音转录")
                model = whisper.load_model("base")
                result = model.transcribe(audio_path, language="zh")
                return result["text"].strip()
            except ImportError:
                logger.warning("Whisper 也未安装，返回模拟文本")
                return (
                    "这是从语音中转录的模拟文本内容。"
                    "请安装 SpeechRecognition (pip install SpeechRecognition) "
                    "或 openai-whisper 获得真正的语音识别能力。"
                )
            except Exception as e:
                logger.error(f"Whisper 转录失败: {e}")
                raise ProcessingException(f"语音转录失败: {e}")

        except Exception as e:
            logger.error(f"语音转录失败: {str(e)}")
            raise ProcessingException(f"语音转录失败: {str(e)}")
    
    def _preprocess_text(self, text: str) -> str:
        """预处理文本"""
        if not text:
            return ""
        
        # 去除多余空白字符
        text = ' '.join(text.split())
        
        # 去除特殊字符和标记
        import re
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)  # 控制字符
        text = re.sub(r'\s+', ' ', text)  # 多个空白字符
        
        return text.strip()
    
    def _preprocess_web_content(self, content: str, title: str) -> str:
        """预处理网页内容"""
        if not content:
            return ""
        
        # 组合标题和内容
        processed_content = f"标题: {title}\n\n内容: {content}"
        
        return self._preprocess_text(processed_content)
    
    def _generate_summary_and_tags(self, text: str) -> tuple[str, List[str]]:
        """生成摘要和标签"""
        if not text:
            return "", []
        
        # 清理文本，去除Markdown格式符号
        clean_text = self._clean_markdown_format(text)
        
        # 生成标题 — 优先使用 DeepSeek
        title = self._generate_title(clean_text)
        
        # 生成摘要（基于TextRank抽取式摘要）
        summary = self._generate_summary(clean_text)
        
        # 生成标签
        tags = self._extract_keywords(clean_text)
        
        return title, summary, tags
    
    def _clean_markdown_format(self, text: str) -> str:
        """清理Markdown格式符号"""
        if not text:
            return ""
        
        import re
        
        # 去除Markdown标题符号
        text = re.sub(r'^\s*#{1,6}\s+', '', text, flags=re.MULTILINE)
        # 去除多余的#符号
        text = re.sub(r'#+', '', text)
        # 去除其他Markdown格式符号
        text = re.sub(r'[*_`~]', '', text)
        # 去除多余空白字符
        text = ' '.join(text.split())
        
        return text.strip()
    
    def _generate_title(self, text: str) -> str:
        """生成标题 — 优先使用 DeepSeek，失败时回退到规则提取"""
        if not text:
            return "未命名记录"

        try:
            return self._generate_title_deepseek(text)
        except Exception as e:
            logger.warning(f'DeepSeek 标题生成失败，回退到规则提取: {str(e)}')
            return self._generate_title_fallback(text)

    def _generate_title_deepseek(self, text: str) -> str:
        """使用 DeepSeek API 生成标题"""
        api_key = getattr(settings, "DEEPSEEK_API_KEY", "")
        if not api_key:
            raise Exception("DeepSeek API key 未配置")

        prompt = "请为以下内容生成一个简洁标题（5-15字）：" + chr(10) + chr(10) + text
        response = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": getattr(settings, "DEEPSEEK_MODEL", "deepseek-chat"),
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一个标题生成专家。根据文本内容生成一个简洁的标题（5-15字）。只输出标题本身，不要加引号、换行或任何说明文字。",
                    },
                    {"role": "user", "content": prompt},
                ],
                "max_tokens": 200,
                "temperature": 0.3,
                "stream": False,
            },
            timeout=30,
        )
        if response.status_code != 200:
            raise Exception(f"DeepSeek API 错误 ({response.status_code}): {response.text}")

        result = response.json()
        choices = result.get("choices", [])
        if choices:
            title = choices[0].get("message", {}).get("content", "").strip()
            return title[:30] if title else self._generate_title_fallback(text)
        raise Exception("DeepSeek 返回格式异常")

    def _generate_title_fallback(self, text: str) -> str:
        """回退方案：取第一个句子作为标题"""
        import re
        match = re.search(r'([^。！？.!?]+[。！？.!?]?)', text)
        if match:
            first_sent = match.group(1).strip()
            first_sent = re.sub(r'[#*_`~]', '', first_sent)
            if 3 <= len(first_sent) <= 40:
                return first_sent
        title = text[:30]
        title = re.sub(r'[^\w\s一-龥]', '', title).strip()
        return title if title else "未命名记录"

    def _generate_summary(self, text: str) -> str:
        """生成摘要 — 优先使用 DeepSeek 生成式摘要，失败时回退到 TextRank"""
        if not text:
            return ""

        try:
            return self._generate_summary_deepseek(text)
        except Exception as e:
            logger.warning(f"DeepSeek 摘要生成失败，回退到 TextRank: {str(e)}")
            return self._generate_summary_textrank(text)

    def _generate_summary_deepseek(self, text: str) -> str:
        """使用 DeepSeek API 生成抽象式摘要（同步调用）"""
        api_key = getattr(settings, "DEEPSEEK_API_KEY", "")
        if not api_key:
            raise Exception("DeepSeek API key 未配置")

        response = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": getattr(settings, "DEEPSEEK_MODEL", "deepseek-chat"),
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一个文本摘要专家。请用1-3句话提炼核心要点，不要复述原文，要抓住核心信息和关键结论。输出纯文本，不要用Markdown格式。",
                    },
                    {
                        "role": "user",
                        "content": f"请总结以下内容的核心要点（1-3句话）：\n\n{text}",
                    },
                ],
                "max_tokens": 300,
                "temperature": 0.3,
                "stream": False,
            },
            timeout=60,
        )
        if response.status_code != 200:
            raise Exception(f"DeepSeek API 错误 ({response.status_code}): {response.text}")

        result = response.json()
        choices = result.get("choices", [])
        if choices:
            return choices[0].get("message", {}).get("content", "").strip()
        raise Exception("DeepSeek 返回格式异常")

    def _generate_summary_textrank(self, text: str, max_sentences: int = 3) -> str:
        """基于 TextRank 算法生成抽取式摘要（DeepSeek 不可用时的回退方案）"""
        if len(text) <= 150:
            return text

        import re
        import numpy as np

        sentences = re.split(r"(?<=[。！？\.\!\?])", text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 5]

        if len(sentences) <= max_sentences:
            return "".join(sentences) if sentences else text

        try:
            import jieba

            words_list = []
            word_set = set()
            for sent in sentences:
                words = [w for w in jieba.cut(sent) if len(w.strip()) > 1 and not w.isspace()]
                words_list.append(words)
                word_set.update(words)

            word_list = list(word_set)
            word_index = {w: i for i, w in enumerate(word_list)}
            n_words = len(word_list)
            n_sents = len(sentences)

            if n_words == 0 or n_sents == 0:
                return "".join(sentences[:max_sentences])

            tf_matrix = np.zeros((n_sents, n_words), dtype=np.float32)
            for i, words in enumerate(words_list):
                for w in words:
                    idx = word_index.get(w)
                    if idx is not None:
                        tf_matrix[i, idx] += 1.0

            row_sums = tf_matrix.sum(axis=1, keepdims=True)
            row_sums = np.where(row_sums == 0, 1, row_sums)
            tf_matrix = tf_matrix / row_sums

            similarity = np.dot(tf_matrix, tf_matrix.T)
            np.fill_diagonal(similarity, 0)

            d = 0.85
            max_iter = 100
            tol = 1e-6
            scores = np.ones(n_sents, dtype=np.float32) / n_sents

            for _ in range(max_iter):
                prev = scores.copy()
                scores = (1 - d) / n_sents + d * similarity.T.dot(prev)
                scores = scores / scores.sum()
                if np.sum(np.abs(scores - prev)) < tol:
                    break

            top_indices = set(np.argsort(scores)[-max_sentences:])
            ordered = sorted(top_indices)
            return "".join(sentences[i] for i in ordered)

        except ImportError:
            return text[:100] + "..."
        except Exception as e:
            logger.error(f"TextRank 摘要失败: {str(e)}")
            return text[:100] + "..."

    def _extract_keywords(self, text: str, max_tags: int = 5) -> List[str]:
        """提取关键词作为标签"""
        if not text:
            return []
        
        # 简单的关键词提取（基于词频）
        import jieba
        from collections import Counter
        
        try:
            # 中文分词
            words = jieba.cut(text)
            
            # 过滤停用词和短词
            stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '他', '她', '它'}
            
            filtered_words = [
                word for word in words 
                if len(word) > 1 
                and word not in stop_words
                and word.isalnum()
            ]
            
            # 统计词频
            word_counts = Counter(filtered_words)
            
            # 取前N个关键词
            top_words = [word for word, count in word_counts.most_common(max_tags)]
            
            return top_words
            
        except ImportError:
            logger.warning("jieba未安装，使用模拟关键词提取")
            # 模拟关键词
            return ["示例", "标签", "测试"]
        except Exception as e:
            logger.error(f"关键词提取失败: {str(e)}")
            return ["解析", "内容"]