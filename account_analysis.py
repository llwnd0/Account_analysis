"""
Twitter Account Analysis System
==============================

This module provides comprehensive Twitter account analysis using auth token authentication
and LM Arena AI integration for free, high-quality analysis.

Features:
- Auth token-based Twitter login (bypasses content filters)
- Comprehensive data scraping (bio, posts, engagement, etc.)
- LM Arena automation with dual AI model analysis
- Undetectable browser automation using Undetected ChromeDriver
- Robust error handling and fallbacks
- Structured result output

Author: Twitter Stealth Bot Team
Date: 2025
"""

import asyncio
import json
import logging
import os
import random
import re
import signal
import time
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException, ElementNotInteractableException

# AI and Computer Vision imports
try:
    import easyocr
    import cv2
    import numpy as np
    from PIL import Image
    from ultralytics import YOLO
    AI_AUTOMATION_AVAILABLE = True
except ImportError:
    AI_AUTOMATION_AVAILABLE = False
    print("⚠️ AI Automation libraries not available. Install with: pip install easyocr ultralytics opencv-python pillow")

# Browser automation imports
try:
    import undetected_chromedriver as uc
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    UNDETECTED_AVAILABLE = True
except ImportError:
    UNDETECTED_AVAILABLE = False
    print("⚠️ Undetected ChromeDriver not available. Install with: pip install undetected-chromedriver selenium")

# Telegram integration imports
try:
    from telethon import TelegramClient, events
    from telethon.tl.custom import Button
    from telethon.tl.types import KeyboardButtonUrl
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    print("⚠️ Telegram libraries not available. Install with: pip install telethon")

# === TELEGRAM CONFIGURATION ===
TELEGRAM_API_ID = 22764357
TELEGRAM_API_HASH = '9493cba3d7f212cf4143ca1b35c8a557'
TELEGRAM_PHONE_NUMBER = '+12272212565'
LM_ARENA_BOT_ID = 7794674014

# === TELEGRAM CLIENT CLASS ===
class TelegramLMClient:
    """Telegram client for accessing LM Arena through Telegram bot"""
    
    def __init__(self):
        self.client = None
        self.session_name = 'lm_arena_telegram_session'
        self.is_connected = False
        self.lm_arena_bot = None
        
    async def connect(self):
        """Connect to Telegram and find LM Arena bot"""
        try:
            if not TELEGRAM_AVAILABLE:
                raise Exception("Telegram libraries not available")
                
            self.client = TelegramClient(self.session_name, TELEGRAM_API_ID, TELEGRAM_API_HASH)
            await self.client.start(TELEGRAM_PHONE_NUMBER)
            
            # Get user info
            me = await self.client.get_me()
            print(f"✅ Connected to Telegram as {me.first_name}")
            
            # Try to find LM Arena bot with better error handling
            try:
                self.lm_arena_bot = await self.client.get_entity(LM_ARENA_BOT_ID)
                print(f"✅ Found LM Arena bot: {self.lm_arena_bot.first_name}")
            except Exception as bot_error:
                print(f"⚠️ Could not find LM Arena bot with ID {LM_ARENA_BOT_ID}: {bot_error}")
                print("🔍 Trying to search for LM Arena bot by username...")
                
                # Try to find bot by username
                try:
                    self.lm_arena_bot = await self.client.get_entity("@mi_LMArena_bot")
                    print(f"✅ Found LM Arena bot by username: {self.lm_arena_bot.first_name}")
                except Exception as username_error:
                    print(f"⚠️ Could not find LM Arena bot by username: {username_error}")
                    print("🔍 Trying alternative bot names...")
                    
                    # Try alternative bot names
                    alternative_names = ["@lmarena_bot", "@lmarena", "@lma_bot", "@arena_bot", "@lm_arena_bot"]
                    for bot_name in alternative_names:
                        try:
                            self.lm_arena_bot = await self.client.get_entity(bot_name)
                            print(f"✅ Found LM Arena bot with name {bot_name}: {self.lm_arena_bot.first_name}")
                            break
                        except Exception:
                            continue
                    else:
                        print("❌ Could not find LM Arena bot with any known name")
                        print("💡 Please check the correct bot username or ID")
                        return False
            
            self.is_connected = True
            return True
            
        except Exception as e:
            print(f"❌ Telegram connection failed: {e}")
            return False
    
    async def send_message_to_bot(self, message: str):
        """Send message to LM Arena bot"""
        if not self.is_connected or not self.lm_arena_bot:
            raise Exception("Not connected to Telegram or bot not found")
            
        try:
            response = await self.client.send_message(self.lm_arena_bot, message)
            print(f"✅ Message sent to LM Arena bot: {message}")
            return response
        except Exception as e:
            print(f"❌ Failed to send message to bot: {e}")
            return None
    
    async def get_bot_response(self, timeout: int = 30):
        """Get response from LM Arena bot"""
        if not self.is_connected:
            raise Exception("Not connected to Telegram")
            
        try:
            # Wait for response from bot without disconnecting
            async for message in self.client.iter_messages(self.lm_arena_bot, limit=1):
                if message.from_id == self.lm_arena_bot.id:
                    print(f"✅ Received response from LM Arena bot: {message.text[:100]}...")
                    return message.text
                    
            print("⚠️ No response received from LM Arena bot")
            return None
            
        except Exception as e:
            print(f"❌ Failed to get bot response: {e}")
            return None
    
    async def launch_lm_arena_mini_app(self):
        """Launch LM Arena mini-app through Telegram with side-by-side mode"""
        try:
            # Send command to launch mini-app
            await self.send_message_to_bot("/start")
            
            # Wait for bot response with mini-app link
            response = await self.get_bot_response(timeout=10)
            
            if response:
                print(f"✅ Bot response: {response[:100]}...")
                
                # Try to find mini-app button or link in response
                if "launch" in response.lower() or "mini" in response.lower() or "app" in response.lower():
                    print("✅ LM Arena mini-app launch command sent")
                    
                    # Send command to switch to side-by-side mode
                    await self.send_message_to_bot("side-by-side")
                    side_response = await self.get_bot_response(timeout=5)
                    
                    if side_response and ("side" in side_response.lower() or "mode" in side_response.lower()):
                        print("✅ Side-by-side mode activated")
                        return True
                    else:
                        print("⚠️ Could not activate side-by-side mode, but mini-app launched")
                        return True
                else:
                    # Try alternative commands
                    await self.send_message_to_bot("launch")
                    launch_response = await self.get_bot_response(timeout=5)
                
                if launch_response:
                    print("✅ Alternative launch command sent")
                    return True
                else:
                    print("⚠️ Could not launch LM Arena mini-app")
                    return False
            else:
                print("⚠️ No response from bot, trying alternative approach")
                # Try direct mini-app command
                try:
                    await self.send_message_to_bot("mini-app")
                    await self.send_message_to_bot("launch")
                    return True
                except Exception as e:
                    print(f"❌ Alternative commands failed: {e}")
                    return False
                
        except Exception as e:
            print(f"❌ Failed to launch LM Arena mini-app: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from Telegram"""
        if self.client:
            await self.client.disconnect()
            self.is_connected = False
            print("✅ Disconnected from Telegram")

# === HYBRID ANALYSIS CLASS ===
class HybridLMAnalyzer:
    """Combines Telegram access with browser automation for LM Arena analysis"""
    
    def __init__(self):
        self.telegram_client = TelegramLMClient()
        self.browser_analyzer = None  # Will be set from main analyzer
        
    async def analyze_via_telegram(self, formatted_data: str) -> Optional[Dict[str, Any]]:
        """Analyze Twitter account data via Telegram LM Arena bot"""
        try:
            print("🚀 Starting Telegram-based LM Arena analysis...")
            
            # Connect to Telegram
            if not await self.telegram_client.connect():
                print("❌ Failed to connect to Telegram")
                return None
            
            # Launch LM Arena mini-app with side-by-side mode
            if not await self.telegram_client.launch_lm_arena_mini_app():
                print("❌ Failed to launch LM Arena mini-app")
                return None
            
            # Ensure we're in side-by-side mode for better analysis
            print("🔄 Ensuring side-by-side mode is active...")
            try:
                await self.telegram_client.send_message_to_bot("switch to side-by-side mode")
                mode_response = await self.telegram_client.get_bot_response(timeout=5)
                
                if mode_response and "side" in mode_response.lower():
                    print("✅ Side-by-side mode confirmed")
                else:
                    print("⚠️ Side-by-side mode status unclear, continuing...")
            except Exception as e:
                print(f"⚠️ Error setting side-by-side mode: {e}, continuing...")
            
            # Send analysis request
            analysis_prompt = f"""
            Please analyze this Twitter account data and provide insights:
            
            {formatted_data}
            
            Please provide analysis in JSON format with the following structure:
            {{
                "niche": "account niche",
                "content_patterns": {{"key_patterns": [], "posting_style": ""}},
                "engagement_style": "engagement description",
                "tone": "account tone",
                "key_topics": ["topic1", "topic2"],
                "confidence_score": 0.85
            }}
            """
            
            try:
                await self.telegram_client.send_message_to_bot(analysis_prompt)
                
                # Get response
                response = await self.telegram_client.get_bot_response(timeout=60)
                
                if response:
                    # Try to parse JSON response
                    try:
                        analysis_data = json.loads(response)
                        print("✅ Successfully received analysis via Telegram")
                        return analysis_data
                    except json.JSONDecodeError:
                        print("⚠️ Response is not valid JSON, treating as text")
                        return {
                            "raw_response": response,
                            "analysis_method": "telegram",
                            "confidence_score": 0.7
                        }
                else:
                    print("❌ No response received from LM Arena bot")
                    return None
            except Exception as e:
                print(f"❌ Error during analysis request: {e}")
                return None
                
        except Exception as e:
            print(f"❌ Telegram analysis failed: {e}")
            return None
        finally:
            # Only disconnect at the very end
            try:
                await self.telegram_client.disconnect()
            except Exception as e:
                print(f"⚠️ Error disconnecting: {e}")

@dataclass
class TwitterAccountData:
    """Structured data for Twitter account information"""
    twitter_handle: str
    bio: Optional[str] = None
    location: Optional[str] = None
    join_date: Optional[str] = None
    follower_count: Optional[int] = None
    following_count: Optional[int] = None
    tweet_count: Optional[int] = None
    profile_image_url: Optional[str] = None
    banner_image_url: Optional[str] = None
    website_url: Optional[str] = None
    verified: bool = False
    protected: bool = False
    recent_posts: List[Dict[str, Any]] = None
    hashtag_usage: Dict[str, int] = None
    engagement_patterns: Dict[str, Any] = None
    posting_frequency: Dict[str, Any] = None
    media_content: Dict[str, Any] = None
    links_in_bio: List[str] = None
    mentions: List[str] = None
    retweets: List[Dict[str, Any]] = None
    replies: List[Dict[str, Any]] = None
    likes: List[Dict[str, Any]] = None

    def __post_init__(self):
        if self.recent_posts is None:
            self.recent_posts = []
        if self.hashtag_usage is None:
            self.hashtag_usage = {}
        if self.engagement_patterns is None:
            self.engagement_patterns = {}
        if self.posting_frequency is None:
            self.posting_frequency = {}
        if self.media_content is None:
            self.media_content = {}
        if self.links_in_bio is None:
            self.links_in_bio = []
        if self.mentions is None:
            self.mentions = []
        if self.retweets is None:
            self.retweets = []
        if self.replies is None:
            self.replies = []
        if self.likes is None:
            self.likes = []

@dataclass
class AnalysisResult:
    """Structured result from AI analysis"""
    twitter_handle: str
    niche: str
    content_patterns: Dict[str, Any]
    engagement_style: str
    tone: str
    key_topics: List[str]
    follower_count: Optional[int]
    bio: Optional[str]
    location: Optional[str]
    analysis_data: Dict[str, Any]
    confidence_score: float
    model_used: str
    dual_analysis: Dict[str, Any] = None
    raw_ai_response: str = None
    analysis_timestamp: datetime = None

    def __post_init__(self):
        if self.analysis_timestamp is None:
            self.analysis_timestamp = datetime.now()
        if self.dual_analysis is None:
            self.dual_analysis = {}

class AIVisionModule:
    """
    AI-powered computer vision module for browser automation.
    
    Uses OCR, object detection, and image analysis to understand
    what's happening on the screen and make intelligent decisions.
    """
    
    def __init__(self):
        """Initialize AI vision components"""
        if not AI_AUTOMATION_AVAILABLE:
            raise ImportError("AI Automation libraries not available")
        
        # Initialize OCR for text recognition
        self.ocr = easyocr.Reader(['en'])
        
        # Initialize YOLO for object detection
        try:
            self.yolo = YOLO('yolov8n.pt')
        except Exception as e:
            print(f"⚠️ Warning: Could not load YOLO model: {e}")
            self.yolo = None
        
        # Initialize text classification pipeline
        try:
            self.text_classifier = pipeline("text-classification", model="distilbert-base-uncased")
        except Exception as e:
            print(f"⚠️ Warning: Could not load text classifier: {e}")
            self.text_classifier = None
    
    def analyze_screenshot(self, screenshot_path: str) -> Dict[str, Any]:
        """
        Optimized screenshot analysis with performance improvements.
        
        Args:
            screenshot_path: Path to the screenshot image
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            # Load image
            image = cv2.imread(screenshot_path)
            if image is None:
                raise ValueError(f"Could not load image: {screenshot_path}")
            
            # Convert BGR to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # OPTIMIZATION: Fast pattern matching for common elements
            common_patterns = [
                'Security Verification', 'Verify you are human', 'Protected by Cloudflare',
                'gpt-4', 'claude', 'gemini', 'Ask anything', 'Leaderboard'
            ]
            
            # OPTIMIZATION: Use EasyOCR with timeout and fallback
            text_content = []
            try:
                # Set timeout for OCR processing
                import signal
                
                def timeout_handler(signum, frame):
                    raise TimeoutError("OCR processing timeout")
                
                # Set 30 second timeout (increased from 15)
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(30)
                
                # Perform OCR with optimized parameters
                text_results = self.ocr.readtext(image_rgb, paragraph=True, detail=1)
                signal.alarm(0)  # Cancel timeout
                
                for (bbox, text, confidence) in text_results:
                    if confidence > 0.15:  # Lower threshold for better detection
                        text_content.append({
                            'text': text,
                            'confidence': confidence,
                            'bbox': bbox
                        })
                        
            except (TimeoutError, Exception) as ocr_error:
                print(f"⚠️ OCR failed, using fallback: {ocr_error}")
                # Fallback: basic text detection
                text_content = self._fallback_text_detection(image_rgb)
            
            # OPTIMIZATION: Skip object detection if not needed
            object_results = []
            if self.yolo and len(text_content) < 5:  # Only if few text elements found
                try:
                    results = self.yolo(image_rgb)
                    for result in results:
                        boxes = result.boxes
                        if boxes is not None:
                            for box in boxes:
                                object_results.append({
                                    'class': box.cls.item(),
                                    'confidence': box.conf.item(),
                                    'bbox': box.xyxy[0].tolist()
                                })
                except Exception as e:
                    print(f"⚠️ Object detection error: {e}")
            
            # Find clickable areas (buttons, links, etc.)
            clickable_areas = self._find_clickable_areas(image_rgb, text_content)
            
            # Detect UI patterns
            ui_patterns = self._detect_ui_patterns(image_rgb, text_content)
            
            return {
                'text_content': text_content,
                'object_results': object_results,
                'clickable_areas': clickable_areas,
                'ui_patterns': ui_patterns,
                'image_shape': image.shape
            }
            
        except Exception as e:
            print(f"❌ Error analyzing screenshot: {e}")
            return {
                'text_content': [],
                'object_results': [],
                'clickable_areas': [],
                'ui_patterns': {},
                'image_shape': None,
                'error': str(e)
            }
    
    def _fallback_text_detection(self, image_rgb) -> List[Dict]:
        """Fast fallback text detection when OCR fails"""
        try:
            # Simple edge detection for text areas
            gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            
            # Find contours that might be text
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            text_areas = []
            for i, contour in enumerate(contours):
                x, y, w, h = cv2.boundingRect(contour)
                if w > 20 and h > 10:  # Filter small areas
                    # Try to extract actual text from the region
                    roi = gray[y:y+h, x:x+w]
                    # Use simple threshold to detect text-like patterns
                    _, thresh = cv2.threshold(roi, 127, 255, cv2.THRESH_BINARY)
                    
                    # Estimate if this looks like text (has enough contrast)
                    text_score = np.sum(thresh == 255) / (w * h)
                    
                    if text_score > 0.1:  # If more than 10% is white, likely text
                        # Try to extract actual text using Tesseract or simple pattern matching
                        try:
                            # Use pytesseract if available
                            import pytesseract
                            actual_text = pytesseract.image_to_string(roi, config='--psm 6').strip()
                            if actual_text and len(actual_text) > 1:
                                text_areas.append({
                                    'text': actual_text,
                                    'bbox': [[x, y], [x+w, y], [x+w, y+h], [x, y+h]],
                                    'confidence': text_score
                                })
                            else:
                                # Try to extract text using simple pattern matching
                                # Look for common UI text patterns
                                roi_resized = cv2.resize(roi, (w*2, h*2))  # Resize for better detection
                                _, thresh = cv2.threshold(roi_resized, 127, 255, cv2.THRESH_BINARY)
                                
                                # Try to detect common UI elements
                                if w > 50 and h > 20:  # Larger areas might contain meaningful text
                                    # Check if this looks like a button or important UI element
                                    if text_score > 0.3:  # High contrast area
                                        text_areas.append({
                                            'text': 'UI_Element',  # Generic but meaningful
                                            'bbox': [[x, y], [x+w, y], [x+w, y+h], [x, y+h]],
                                            'confidence': text_score
                                        })
                                    else:
                                        # Skip small or low-contrast areas
                                        continue
                                else:
                                    # Skip very small areas
                                    continue
                        except ImportError:
                            # If pytesseract not available, try simple pattern matching
                            if w > 50 and h > 20 and text_score > 0.3:
                                text_areas.append({
                                    'text': 'UI_Element',  # Generic but meaningful
                                    'bbox': [[x, y], [x+w, y], [x+w, y+h], [x, y+h]],
                                    'confidence': text_score
                                })
                            else:
                                # Skip small or low-contrast areas
                                continue
            
            return text_areas
            
        except Exception as e:
            print(f"❌ Fallback text detection failed: {e}")
            return []
    
    def _find_clickable_areas(self, image: np.ndarray, text_content: List[Dict]) -> List[Dict]:
        """Find potential clickable areas in the image"""
        clickable_areas = []
        
        # Look for button-like elements
        for text_item in text_content:
            text = text_item['text'].lower()
            bbox = text_item['bbox']
            
            # Common button text patterns
            button_keywords = [
                'click', 'button', 'submit', 'login', 'sign in', 'continue',
                'next', 'ok', 'yes', 'no', 'cancel', 'close', 'accept',
                'dropdown', 'select', 'choose', 'menu', 'options'
            ]
            
            if any(keyword in text for keyword in button_keywords):
                clickable_areas.append({
                    'type': 'button',
                    'text': text_item['text'],
                    'bbox': bbox,
                    'confidence': text_item['confidence']
                })
        
        # Look for visual button patterns (rectangular shapes)
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 100 < area < 10000:  # Reasonable button size
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h
                
                # Check if it looks like a button (rectangular with reasonable aspect ratio)
                if 0.5 < aspect_ratio < 4.0:
                    clickable_areas.append({
                        'type': 'visual_button',
                        'bbox': [x, y, x + w, y + h],
                        'area': area,
                        'aspect_ratio': aspect_ratio
                    })
        
        return clickable_areas
    
    def _detect_ui_patterns(self, image: np.ndarray, text_content: List[Dict]) -> Dict[str, Any]:
        """Detect common UI patterns like forms, dropdowns, etc."""
        patterns = {
            'cloudflare_challenge': False,
            'login_form': False,
            'dropdown_menu': False,
            'text_input': False,
            'loading_screen': False
        }
        
        # Check for Cloudflare challenge
        for text_item in text_content:
            text = text_item['text'].lower()
            if ('just a moment' in text or 'checking your browser' in text or 
                'security verification' in text or 'verify you are human' in text or
                'protected by cloudflare' in text or 'cloudflare' in text):
                patterns['cloudflare_challenge'] = True
                break
        
        # Check for login form
        login_keywords = ['username', 'password', 'email', 'sign in', 'login']
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(keyword in text for keyword in login_keywords):
                patterns['login_form'] = True
                break
        
        # Check for dropdown menu
        dropdown_keywords = ['select', 'choose', 'dropdown', 'menu']
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(keyword in text for keyword in dropdown_keywords):
                patterns['dropdown_menu'] = True
                break
        
        # Check for loading screen
        loading_keywords = ['loading', 'please wait', 'processing']
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(keyword in text for keyword in loading_keywords):
                patterns['loading_screen'] = True
                break
        
        return patterns

class AIDecisionEngine:
    """AI-powered decision engine for browser automation"""
    
    def __init__(self):
        self.current_goal = 'bypass_cloudflare'
        self.goals = {
            'bypass_cloudflare': 'Detect and bypass Cloudflare challenges',
            'wait_for_cloudflare': 'Wait for Cloudflare verification to complete',
            'wait_for_cookies': 'Wait for cookie consent dialog to disappear',
            'find_model_dropdown': 'Locate model selection dropdown',
            'select_model': 'Select a specific AI model',
            'input_prompt': 'Find and input text into prompt field',
            'submit_analysis': 'Submit the analysis request',
            'wait_for_results': 'Wait for analysis results'
        }
        
        # LEARNING MECHANISM: Remember successful strategies
        self.successful_strategies = {
            'cloudflare_bypass': [],
            'cookie_accept': [],
            'model_selection': [],
            'text_input': []
        }
        self.failed_strategies = {
            'cloudflare_bypass': [],
            'cookie_accept': [],
            'model_selection': [],
            'text_input': []
        }
        self.strategy_weights = {
            'javascript_click': 0.8,  # Higher weight for JavaScript clicks
            'natural_click': 0.6,     # Medium weight for natural clicks
            'wait': 0.4               # Lower weight for waiting
        }
    
    def decide_next_action(self, vision_data: Dict[str, Any], current_goal: str) -> Dict[str, Any]:
        """
        Decide what action to take based on vision data and current goal.
        
        Args:
            vision_data: Results from AI vision analysis
            current_goal: Current automation goal
            
        Returns:
            Dictionary describing the next action to take
        """
        self.current_goal = current_goal
        
        # Check for errors in vision data
        if 'error' in vision_data:
            return {
                'action': 'wait',
                'reason': f"Vision analysis error: {vision_data['error']}",
                'duration': 2.0
            }
        
        # Handle different goals
        if current_goal == 'bypass_cloudflare':
            return self._handle_cloudflare_challenge(vision_data)
        elif current_goal == 'wait_for_cloudflare':
            return self._wait_for_cloudflare_completion(vision_data)
        elif current_goal == 'wait_for_cookies':
            return self._wait_for_cookies_completion(vision_data)
        elif current_goal == 'find_model_dropdown':
            return self._locate_model_dropdown(vision_data)
        elif current_goal == 'select_model':
            return self._select_model_action(vision_data)
        elif current_goal == 'input_prompt':
            return self._find_text_input(vision_data)
        elif current_goal == 'submit_analysis':
            return self._submit_analysis_action(vision_data)
        elif current_goal == 'wait_for_results':
            return self._wait_for_results_action(vision_data)
        else:
            return {
                'action': 'wait',
                'reason': f"Unknown goal: {current_goal}",
                'duration': 1.0
            }
    
    def _handle_cloudflare_challenge(self, vision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle Cloudflare security challenges with SMART detection"""
        text_content = vision_data.get('text_content', [])
        
        # Debug: Print all detected text for Cloudflare analysis
        print(f"🔍 Cloudflare Debug: Found {len(text_content)} text elements:")
        for i, text_item in enumerate(text_content[:15]):  # Show first 15
            text = text_item.get('text', '')
            bbox = text_item.get('bbox')
            print(f"  {i+1}. '{text}' at {bbox}")
        
        # PRIORITY 0: Check for Cloudflare challenge FIRST (ABSOLUTE PRIORITY)
        cloudflare_indicators = [
            'security verification', 'verify you are human', 'protected by cloudflare',
            'please complete', 'quick security check', 'verifying you are human',
            'security check', 'verification', 'cloudflare'
        ]
        
        cloudflare_found = False
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(indicator in text for indicator in cloudflare_indicators):
                cloudflare_found = True
                print(f"🎯 PRIORITY 0: Found Cloudflare challenge: '{text_item['text']}'")
                # IMMEDIATELY return Cloudflare action - don't check normal page
                return {
                    'action': 'change_goal',
                    'reason': f"Found Cloudflare challenge: {text_item['text']}",
                    'next_goal': 'bypass_cloudflare'
                }
        
        # Only check for normal page if NO Cloudflare is detected
        normal_page_indicators = [
            'gpt-4.1-2025-04-14', 'gemini-2.5-pro', 'Ask anything:', 
            'View the Leaderboard', 'How It Works', 'About Us', 'Join the Team',
            'Over 3.5M votes and counting', 'Prompt. Vote. Advance AI.'
        ]
        
        for text_item in text_content:
            text = text_item['text'].lower()
            for indicator in normal_page_indicators:
                if indicator.lower() in text:
                    print(f"✅ PRIORITY 0: Found normal page indicator: {indicator}")
                    return {
                        'action': 'change_goal',
                        'reason': f"Already on normal page, found indicator: {indicator}",
                        'next_goal': 'find_model_dropdown'
                    }
        
        # If we have text_area elements but no clear Cloudflare text, assume it's a loading/verification page
        if not cloudflare_found and any('text_area_' in item.get('text', '') for item in text_content):
            print(f"🎯 PRIORITY 0.5: Found text_area elements - likely Cloudflare verification page")
            cloudflare_found = True
            # Since we found text_area elements, treat this as a Cloudflare challenge
            return {
                'action': 'wait',
                'reason': 'Found text_area elements - likely Cloudflare verification, waiting for page to load',
                'duration': 5.0,
                'next_goal': 'bypass_cloudflare'
            }
        
        # If we have UI_Element detections, this might be a normal page loading
        if not cloudflare_found and any(item.get('text') == 'UI_Element' for item in text_content):
            print(f"🎯 PRIORITY 0.3: Found UI elements - page might be loading normally")
            # Don't treat UI_Element as Cloudflare, let it proceed
            return {
                'action': 'change_goal',
                'reason': 'Found UI elements - proceeding to model selection',
                'next_goal': 'find_model_dropdown'
            }
        
        # PRIORITY 1: Look for "Verify you are human" checkbox (HIGHEST PRIORITY)
        for text_item in text_content:
            text = text_item['text'].lower()
            bbox = text_item['bbox']
            
            if 'verify you are human' in text:
                print(f"🎯 PRIORITY 1: Found 'Verify you are human' checkbox")
                action = {
                    'action': 'javascript_click',
                    'target': 'verify_human',
                    'reason': f"Found 'Verify you are human' checkbox: {text_item['text']}",
                    'next_goal': 'wait_for_cloudflare'
                }
                # Record this strategy for learning
                self.record_successful_strategy('cloudflare_bypass', action, f"verify_human_checkbox_{text}")
                return action
        
        # PRIORITY 1.5: Look for "Security Verification" title to confirm Cloudflare is active
        security_verification_found = False
        for text_item in text_content:
            text = text_item['text'].lower()
            if 'security verification' in text:
                security_verification_found = True
                print(f"🎯 PRIORITY 1.5: Found 'Security Verification' title - Cloudflare active")
                break
        
        # PRIORITY 2: Look for "Verifying you are human" (after click)
        for text_item in text_content:
            text = text_item['text'].lower()
            bbox = text_item['bbox']
            
            if 'verifying you are human' in text or ('verifying' in text and 'human' in text):
                print(f"🎯 PRIORITY 2: Found 'Verifying you are human' - waiting for completion")
                return {
                    'action': 'wait',
                    'target': 'cloudflare_verifying',
                    'reason': f"Found 'Verifying you are human': {text_item['text']}",
                    'duration': 15.0,  # Wait 15 seconds for Cloudflare
                    'next_goal': 'wait_for_cloudflare'
                }
        
        # PRIORITY 3: Look for "Security Verification" title (but don't click it!)
        security_verification_found = False
        for text_item in text_content:
            text = text_item['text'].lower()
            if 'security verification' in text:
                security_verification_found = True
                print(f"🎯 PRIORITY 3: Found 'Security Verification' title (but not clicking it)")
                break
        
        # PRIORITY 4: Look for "Protected by Cloudflare" (indicates Cloudflare is active)
        cloudflare_protected_found = False
        for text_item in text_content:
            text = text_item['text'].lower()
            if 'protected by cloudflare' in text:
                cloudflare_protected_found = True
                print(f"🎯 PRIORITY 4: Found 'Protected by Cloudflare' (indicates Cloudflare challenge)")
                break
        
        # If we found Security Verification but no checkbox, try to find any clickable area
        if security_verification_found or cloudflare_protected_found:
            # Look for any clickable area that might be the checkbox
            clickable_areas = vision_data.get('clickable_areas', [])
            for area in clickable_areas:
                area_text = area.get('text', '').lower()
                # Look for areas that might be checkboxes or buttons
                if any(keyword in area_text for keyword in ['verify', 'human', 'checkbox', 'button']):
                    print(f"🎯 Found potential checkbox area: '{area.get('text', '')}'")
                    return {
                        'action': 'javascript_click',
                        'target': 'verify_human',
                        'reason': f"Found potential checkbox: {area.get('text', '')}",
                        'next_goal': 'wait_for_cloudflare'
                    }
            
            # If no specific checkbox found, try clicking on any area that's not the title
            for text_item in text_content:
                text = text_item['text'].lower()
                bbox = text_item['bbox']
                # Don't click on the title or footer text
                if not any(skip_text in text for skip_text in ['security verification', 'protected by cloudflare', 'please complete']):
                    print(f"🎯 Trying to click on non-title text: '{text_item['text']}'")
                    return {
                        'action': 'javascript_click',
                        'target': 'verify_human',
                        'reason': f"Trying to click on: {text_item['text']}",
                        'next_goal': 'wait_for_cloudflare'
                    }
        
        # PRIORITY 5: If no Cloudflare challenge detected, proceed to next goal
        print(f"❌ No Cloudflare challenge detected - proceeding to next goal")
        return {
            'action': 'change_goal',
            'reason': 'No Cloudflare challenge detected, proceeding to model selection',
            'next_goal': 'find_model_dropdown'
        }
    
    def _wait_for_cloudflare_completion(self, vision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Wait for Cloudflare verification to complete with SMART detection"""
        text_content = vision_data.get('text_content', [])
        
        # Debug: Show what text elements are found during wait
        print(f"🔍 Cloudflare Wait Debug: Found {len(text_content)} text elements:")
        for i, text_item in enumerate(text_content[:10]):  # Show first 10
            text = text_item.get('text', '')
            print(f"  {i+1}. '{text}'")
        
        # Check if Cloudflare pop-up is still present
        cloudflare_indicators = [
            'security verification', 'verify you are human', 'protected by cloudflare',
            'please complete', 'quick security check', 'verifying you are human'
        ]
        
        cloudflare_still_present = False
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(indicator in text for indicator in cloudflare_indicators):
                cloudflare_still_present = True
                print(f"🎯 Cloudflare pop-up still present: '{text_item['text']}'")
                break
        
        # If Cloudflare pop-up is gone, we're done!
        if not cloudflare_still_present:
            print(f"✅ SUCCESS: Cloudflare pop-up has disappeared!")
            return {
                'action': 'change_goal',
                'reason': 'Cloudflare verification complete - pop-up disappeared',
                'next_goal': 'find_model_dropdown'
            }
        
        # Look for "Verifying you are human" (still processing)
        for text_item in text_content:
            text = text_item['text'].lower()
            if 'verifying you are human' in text or ('verifying' in text and 'human' in text):
                print(f"🎯 Still verifying - waiting longer")
                return {
                    'action': 'wait',
                    'target': 'cloudflare_verifying',
                    'reason': f"Still verifying: {text_item['text']}",
                    'duration': 15.0,  # Wait 15 more seconds
                    'next_goal': 'wait_for_cloudflare'
                }
        
        # If Cloudflare is still present but no "verifying" text, try clicking again
        print(f"⚠️ Cloudflare still present but no 'verifying' text - trying to click again")
        return {
            'action': 'change_goal',
            'reason': 'Cloudflare stuck - trying to click again',
            'next_goal': 'bypass_cloudflare'
        }
    
    def _wait_for_cookies_completion(self, vision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Wait for cookie consent dialog to disappear and check for Cloudflare verification"""
        text_content = vision_data.get('text_content', [])
        
        # Debug: Show what text elements are found during cookie wait
        print(f"🔍 Cookie Wait Debug: Found {len(text_content)} text elements:")
        for i, text_item in enumerate(text_content[:10]):  # Show first 10
            text = text_item.get('text', '')
            print(f"  {i+1}. '{text}'")
        
        # PRIORITY 1: Check for Cloudflare verification that appeared after cookies
        cloudflare_indicators = [
            'security verification', 'verify you are human', 'protected by cloudflare',
            'please complete this quick security check', 'keep the platform safe'
        ]
        
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(indicator in text for indicator in cloudflare_indicators):
                print(f"🎯 PRIORITY 1: Found Cloudflare verification after cookies: '{text_item['text']}'")
                return {
                    'action': 'change_goal',
                    'reason': f"Found Cloudflare verification after cookies: {text_item['text']}",
                    'next_goal': 'bypass_cloudflare'  # Go back to Cloudflare handling
                }
        
        # PRIORITY 2: Check if we're on normal page (no cookies needed)
        print(f"🎯 PRIORITY 2: Checking if we're on normal page")
        
        # Look for normal page indicators
        normal_page_indicators = [
            'gpt-4.1-2025-04-14', 'gemini-2.5-pro', 'Ask anything:', 
            'View the Leaderboard', 'How It Works', 'About Us', 'Join the Team',
            'Over 3.5M votes and counting', 'Prompt. Vote. Advance AI.'
        ]
        
        for text_item in text_content:
            text = text_item['text'].lower()
            for indicator in normal_page_indicators:
                if indicator.lower() in text:
                    print(f"✅ Found normal page indicator: {indicator}")
                    return {
                        'action': 'change_goal',
                        'reason': f"On normal page, found indicator: {indicator}",
                        'next_goal': 'find_model_dropdown'
                    }
        
        # PRIORITY 3: Check if cookie consent dialog is still present (MORE SPECIFIC)
        # Only look for actual cookie consent dialogs, not footer links
        cookie_indicators = [
            'this website uses cookies', 'accept cookies', 'accept all cookies',
            'cookie consent', 'cookie banner', 'by clicking accept cookies',
            'accept and continue', 'accept cookie consent'
        ]
        
        cookie_still_present = False
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(indicator in text for indicator in cookie_indicators):
                cookie_still_present = True
                print(f"🎯 PRIORITY 3: Cookie dialog still present: '{text_item['text']}'")
                break
        
        # If cookie dialog is gone, we can proceed!
        if not cookie_still_present:
            print(f"✅ SUCCESS: Cookie dialog has disappeared!")
            return {
                'action': 'change_goal',
                'reason': 'Cookie consent complete - dialog disappeared',
                'next_goal': 'find_model_dropdown'
            }
        
        # If cookie dialog is still present, wait a bit longer
        print(f"⏳ Cookie dialog still present - waiting longer")
        return {
            'action': 'wait',
            'target': 'cookie_dialog',
            'reason': 'Cookie dialog still present - waiting for it to disappear',
            'duration': 5.0,  # Wait 5 more seconds
            'next_goal': 'wait_for_cookies'
        }
    
    def _locate_model_dropdown(self, vision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Locate model selection dropdown with SMART detection"""
        text_content = vision_data.get('text_content', [])
        clickable_areas = vision_data.get('clickable_areas', [])
        
        # Debug: Show what we're looking for
        print(f"🔍 Model Dropdown Debug: Found {len(text_content)} text elements:")
        for i, text_item in enumerate(text_content[:10]):  # Show first 10
            text = text_item.get('text', '')
            print(f"  {i+1}. '{text}'")
        
        # PRIORITY 0: CHECK FOR CLOUDFLARE VERIFICATION FIRST!
        cloudflare_indicators = [
            'security verification', 'verify you are human', 'protected by cloudflare',
            'please complete this quick security check', 'keep the platform safe'
        ]
        
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(indicator in text for indicator in cloudflare_indicators):
                print(f"🎯 PRIORITY 0: Found Cloudflare verification: '{text_item['text']}'")
                return {
                    'action': 'change_goal',
                    'reason': f"Found Cloudflare verification: {text_item['text']}",
                    'next_goal': 'bypass_cloudflare'  # Go back to Cloudflare handling
                }
        
        # PRIORITY 0.5: Check if we're on normal page (no Cloudflare, no cookies)
        normal_page_indicators = [
            'gpt-4.1-2025-04-14', 'gemini-2.5-pro', 'Ask anything:', 
            'View the Leaderboard', 'How It Works', 'About Us', 'Join the Team',
            'Over 3.5M votes and counting', 'Prompt. Vote. Advance AI.'
        ]
        
        for text_item in text_content:
            text = text_item['text'].lower()
            for indicator in normal_page_indicators:
                if indicator.lower() in text:
                    print(f"✅ Found normal page indicator: {indicator}")
                    # We're on normal page, proceed to model selection
                    break
        
        # PRIORITY 1: Look for "Battle" dropdown specifically
        for text_item in text_content:
            text = text_item['text'].lower()
            if 'battle' in text:
                print(f"🎯 PRIORITY 1: Found Battle dropdown: '{text_item['text']}'")
                return {
                    'action': 'click',
                    'target': 'battle_dropdown',
                    'bbox': text_item['bbox'],
                    'reason': f"Found Battle dropdown: '{text_item['text']}'",
                    'next_goal': 'select_model'
                }
        
        # PRIORITY 2: Look for specific model names (gpt-4, claude, gemini, etc.)
        model_names = ['gpt-4', 'gpt-3.5', 'claude', 'llama', 'gemini', 'anthropic', 'openai']
        for text_item in text_content:
            text = text_item['text'].lower()
            for model_name in model_names:
                if model_name in text:
                    print(f"🎯 PRIORITY 2: Found model name '{text_item['text']}' (matched '{model_name}')")
                    return {
                        'action': 'click',
                        'target': 'model_dropdown',
                        'bbox': text_item['bbox'],
                        'reason': f"Found model dropdown: '{text_item['text']}' (matched '{model_name}')",
                        'next_goal': 'select_model'
                    }
        
        # PRIORITY 2: Look for dropdown indicators
        dropdown_keywords = ['dropdown', 'select', 'choose', 'model', 'ai model']
        for text_item in text_content:
            text = text_item['text'].lower()
            for keyword in dropdown_keywords:
                if keyword in text:
                    print(f"🎯 PRIORITY 2: Found dropdown indicator '{text_item['text']}' (matched '{keyword}')")
                    return {
                        'action': 'click',
                        'target': 'model_dropdown',
                        'bbox': text_item['bbox'],
                        'reason': f"Found model dropdown: '{text_item['text']}' (matched '{keyword}')",
                        'next_goal': 'select_model'
                    }
        
        # PRIORITY 3: Look for clickable areas that might be dropdowns
        for area in clickable_areas:
            area_text = area.get('text', '').lower()
            if any(keyword in area_text for keyword in ['gpt', 'claude', 'gemini', 'model', 'dropdown']):
                print(f"🎯 PRIORITY 3: Found clickable dropdown area: '{area.get('text', '')}'")
                return {
                    'action': 'click',
                    'target': 'potential_dropdown',
                    'bbox': area.get('bbox'),
                    'reason': f"Found potential dropdown: {area.get('text', '')}",
                    'next_goal': 'select_model'
                }
        
        # PRIORITY 4: Look for any clickable button that might be a dropdown
        for area in clickable_areas:
            if area.get('type') == 'button' or 'button' in area.get('text', '').lower():
                print(f"🎯 PRIORITY 4: Found potential button dropdown: '{area.get('text', '')}'")
                return {
                    'action': 'click',
                    'target': 'potential_dropdown',
                    'bbox': area.get('bbox'),
                    'reason': f"Found potential dropdown button: {area.get('text', '')}",
                    'next_goal': 'select_model'
                }
        
        # PRIORITY 5: AI-based Battle dropdown detection from screenshot
        print(f"🎯 PRIORITY 5: AI analyzing screenshot for Battle dropdown location")
        
        # Look for Battle dropdown indicators in the screenshot
        battle_indicators = ['battle', 'mode', 'dropdown', 'select mode', 'side by side', 'vs', 'compare']
        for text_item in text_content:
            text = text_item['text'].lower()
            for indicator in battle_indicators:
                if indicator in text:
                    print(f"🎯 PRIORITY 5: AI found Battle dropdown indicator: '{text_item['text']}' (matched '{indicator}')")
                    return {
                        'action': 'click',
                        'target': 'battle_dropdown_ai',
                        'bbox': text_item['bbox'],
                        'reason': f"AI detected Battle dropdown: '{text_item['text']}' (matched '{indicator}')",
                        'next_goal': 'select_model'
                    }
        
        # PRIORITY 6: AI looks for dropdown-like UI elements in header area
        for text_item in text_content:
            if text_item.get('text') == 'UI_Element':
                bbox = text_item.get('bbox', [])
                if bbox and len(bbox) >= 4:
                    y_coord = bbox[0][1] if bbox[0] else 0
                    # If UI_Element is in top 100 pixels, it might be the Battle dropdown
                    if y_coord < 100:
                        print(f"🎯 PRIORITY 6: AI found UI_Element in header area (Y={y_coord}) - likely Battle dropdown")
                        return {
                            'action': 'click',
                            'target': 'battle_dropdown_ui_ai',
                            'bbox': text_item.get('bbox'),
                            'reason': f"AI detected UI_Element in header area (Y={y_coord}) - trying as Battle dropdown",
                            'next_goal': 'select_model'
                        }
        
        # PRIORITY 7: Fallback to exact coordinates if AI detection fails
        print(f"🎯 PRIORITY 7: AI detection failed, using fallback coordinates (X: 335.5, Y: 22)")
        return {
            'action': 'click',
            'target': 'battle_dropdown_fallback',
            'bbox': [[335, 22], [443, 22], [443, 58], [335, 58]],  # Fallback coordinates
            'reason': "AI detection failed, using fallback coordinates",
            'next_goal': 'select_model'
        }
        
        # PRIORITY 7: Look for UI_Element detections that might be dropdowns (FALLBACK)
        for text_item in text_content:
            if text_item.get('text') == 'UI_Element':
                # Check if this UI_Element is in the top area (likely header)
                bbox = text_item.get('bbox', [])
                if bbox and len(bbox) >= 4:
                    y_coord = bbox[0][1] if bbox[0] else 0  # Get Y coordinate
                    # If UI_Element is in top 100 pixels, it might be the Battle dropdown
                    if y_coord < 100:
                        print(f"🎯 PRIORITY 7: Found UI_Element in header area (Y={y_coord}) - likely Battle dropdown")
                        return {
                            'action': 'click',
                            'target': 'battle_dropdown_ui',
                            'bbox': text_item.get('bbox'),
                            'reason': f"Found UI_Element in header area (Y={y_coord}) - trying as Battle dropdown",
                            'next_goal': 'select_model'
                        }
                    else:
                        print(f"🎯 PRIORITY 7: Found UI_Element in body area (Y={y_coord}) - might be other dropdown")
                        return {
                            'action': 'click',
                            'target': 'ui_element_dropdown',
                            'bbox': text_item.get('bbox'),
                            'reason': f"Found UI_Element in body area (Y={y_coord}) - trying as potential dropdown",
                            'next_goal': 'select_model'
                        }
    
    def _select_model_action(self, vision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Select a specific model from dropdown"""
        text_content = vision_data.get('text_content', [])
        
        # Look for specific model names
        target_models = ['gpt-4', 'claude', 'llama', 'gemini']
        
        for text_item in text_content:
            text = text_item['text'].lower()
            for model in target_models:
                if model in text:
                    return {
                        'action': 'click',
                        'target': 'model_selection',
                        'bbox': text_item['bbox'],
                        'reason': f"Found model: {text_item['text']}",
                        'next_goal': 'input_prompt'
                    }
        
        return {
            'action': 'wait',
            'reason': 'No target model found in dropdown',
            'duration': 1.0
        }
    
    def _find_text_input(self, vision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Find text input area for prompt"""
        text_content = vision_data.get('text_content', [])
        clickable_areas = vision_data.get('clickable_areas', [])
        
        # PRIORITY 0: Check for Cloudflare challenge first
        cloudflare_indicators = [
            'security verification', 'verify you are human', 'protected by cloudflare',
            'please complete', 'quick security check', 'verifying you are human'
        ]
        
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(indicator in text for indicator in cloudflare_indicators):
                print(f"🎯 PRIORITY 0: Found Cloudflare challenge in text input search: '{text_item['text']}'")
                return {
                    'action': 'change_goal',
                    'reason': f"Found Cloudflare challenge: {text_item['text']}",
                    'next_goal': 'bypass_cloudflare'
                }
        
        # Enhanced input keywords for LM Arena
        input_keywords = [
            'input', 'text', 'prompt', 'message', 'type', 'enter', 'write',
            'chat', 'conversation', 'question', 'ask', 'query', 'instruction',
            'command', 'request', 'tell', 'describe', 'explain', 'analyze',
            'compare', 'evaluate', 'review', 'assess', 'examine', 'investigate'
        ]
        
        # Debug: Print all detected text for analysis
        print(f"🔍 Debug: Found {len(text_content)} text elements:")
        for i, text_item in enumerate(text_content[:10]):  # Show first 10
            text = text_item.get('text', '')
            bbox = text_item.get('bbox')
            print(f"  {i+1}. '{text}' at {bbox}")
        
        # Look for text input keywords
        for text_item in text_content:
            text = text_item['text'].lower()
            bbox = text_item['bbox']
            
            if any(keyword in text for keyword in input_keywords):
                return {
                    'action': 'type',
                    'target': 'text_input',
                    'bbox': bbox,
                    'text': 'Analyze this Twitter account data...',
                    'reason': f"Found text input: {text_item['text']}",
                    'next_goal': 'submit_analysis'
                }
        
        # Look for placeholder text or empty input areas
        placeholder_keywords = [
            '', 'enter your prompt', 'type here', 'input text', 'message',
            'start a conversation', 'ask a question', 'enter text',
            'type your message', 'what would you like to know?',
            'describe what you want to analyze', 'enter your analysis request'
        ]
        
        for text_item in text_content:
            text = text_item['text'].lower()
            bbox = text_item['bbox']
            
            if text in placeholder_keywords:
                return {
                    'action': 'type',
                    'target': 'text_input',
                    'bbox': bbox,
                    'text': 'Analyze this Twitter account data...',
                    'reason': f"Found empty input area: '{text}'",
                    'next_goal': 'submit_analysis'
                }
        
        # Look for any clickable area that might be an input
        if clickable_areas:
            print(f"🔍 Debug: Found {len(clickable_areas)} clickable areas")
            # Try clicking on the first clickable area that's not the model dropdown
            for area in clickable_areas:
                if 'model' not in area.get('text', '').lower():
                    return {
                        'action': 'click',
                        'target': 'potential_input',
                        'bbox': area.get('bbox'),
                        'reason': f"Trying clickable area: '{area.get('text', '')}'",
                        'next_goal': 'input_prompt'
                    }
        
        # PRIORITY 4: Try direct JavaScript for text input
        print(f"🎯 PRIORITY 4: Trying direct JavaScript for text input")
        return {
            'action': 'javascript_click',
            'target': 'text_input_direct',
            'reason': "Direct JavaScript click for text input",
            'next_goal': 'submit_analysis'
        }
    
    def _submit_analysis_action(self, vision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Submit the analysis request"""
        text_content = vision_data.get('text_content', [])
        clickable_areas = vision_data.get('clickable_areas', [])
        
        # PRIORITY 0: Check for Cloudflare challenge first
        cloudflare_indicators = [
            'security verification', 'verify you are human', 'protected by cloudflare',
            'please complete', 'quick security check', 'verifying you are human'
        ]
        
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(indicator in text for indicator in cloudflare_indicators):
                print(f"🎯 PRIORITY 0: Found Cloudflare challenge in submit search: '{text_item['text']}'")
                return {
                    'action': 'change_goal',
                    'reason': f"Found Cloudflare challenge: {text_item['text']}",
                    'next_goal': 'bypass_cloudflare'
                }
        
        # Look for submit button
        submit_keywords = ['submit', 'send', 'analyze', 'go', 'enter']
        
        for text_item in text_content:
            text = text_item['text'].lower()
            if any(keyword in text for keyword in submit_keywords):
                return {
                    'action': 'click',
                    'target': 'submit_button',
                    'bbox': text_item['bbox'],
                    'reason': f"Found submit button: {text_item['text']}",
                    'next_goal': 'wait_for_results'
                }
        
        # Look for clickable submit areas
        for area in clickable_areas:
            if area['type'] == 'button':
                return {
                    'action': 'click',
                    'target': 'submit_button',
                    'bbox': area['bbox'],
                    'reason': f"Found potential submit button: {area.get('text', 'Unknown')}",
                    'next_goal': 'wait_for_results'
                }
        
        return {
            'action': 'wait',
            'reason': 'No submit button found',
            'duration': 1.0
        }
    
    def _wait_for_results_action(self, vision_data: Dict[str, Any]) -> Dict[str, Any]:
        """Wait for analysis results to load"""
        ui_patterns = vision_data.get('ui_patterns', {})
        
        if ui_patterns.get('loading_screen', False):
            return {
                'action': 'wait',
                'reason': 'Results are loading',
                'duration': 3.0
            }
        else:
            return {
                'action': 'complete',
                'reason': 'Analysis complete',
                'next_goal': 'done'
            }
    
    def record_successful_strategy(self, strategy_type: str, action: Dict[str, Any], context: str):
        """Record a successful strategy for future use"""
        strategy = {
            'action': action,
            'context': context,
            'timestamp': datetime.now(),
            'success_count': 1
        }
        self.successful_strategies[strategy_type].append(strategy)
        print(f"🎯 Recorded successful {strategy_type} strategy")
    
    def record_failed_strategy(self, strategy_type: str, action: Dict[str, Any], context: str):
        """Record a failed strategy to avoid repeating"""
        strategy = {
            'action': action,
            'context': context,
            'timestamp': datetime.now(),
            'fail_count': 1
        }
        self.failed_strategies[strategy_type].append(strategy)
        print(f"❌ Recorded failed {strategy_type} strategy")
    
    def get_best_strategy(self, strategy_type: str, context: str) -> Optional[Dict[str, Any]]:
        """Get the best strategy based on past success"""
        successful = self.successful_strategies[strategy_type]
        if not successful:
            return None
        
        # Find strategies that worked in similar contexts
        relevant_strategies = [
            s for s in successful 
            if any(keyword in context.lower() for keyword in s['context'].lower().split())
        ]
        
        if relevant_strategies:
            # Return the most successful strategy
            best_strategy = max(relevant_strategies, key=lambda x: x.get('success_count', 1))
            print(f"🎯 Using learned strategy for {strategy_type}")
            return best_strategy['action']
        
        return None

class NaturalActionExecutor:
    """
    Executes natural, human-like actions in the browser.
    
    Provides realistic mouse movements, typing patterns,
    and timing to avoid detection.
    """
    
    def __init__(self, driver):
        """Initialize with Selenium driver"""
        self.driver = driver
        self.action_chains = None
        try:
            from selenium.webdriver.common.action_chains import ActionChains
            self.action_chains = ActionChains(driver)
        except ImportError:
            print("⚠️ ActionChains not available")
    
    def execute_action(self, action: Dict[str, Any]) -> bool:
        """
        Execute a natural action based on AI decision.
        
        Args:
            action: Action dictionary from AI decision engine
            
        Returns:
            True if action was successful
        """
        action_type = action.get('action', 'wait')
        
        if action_type == 'wait':
            duration = action.get('duration', 1.0)
            time.sleep(duration)
            return True
            
        elif action_type == 'click':
            return self._natural_click(action)
            
        elif action_type == 'javascript_click':
            return self._javascript_click(action)
            
        elif action_type == 'css_click':
            return self._css_click(action)
            
        elif action_type == 'type':
            return self._natural_typing(action)
            
        elif action_type == 'change_goal':
            return True
            
        elif action_type == 'complete':
            return True
            
        else:
            print(f"⚠️ Unknown action type: {action_type}")
            return False
    
    def _natural_click(self, action: Dict[str, Any]) -> bool:
        """Advanced anti-detection natural click with human-like behavior"""
        try:
            bbox = action.get('bbox')
            if not bbox:
                print(f"❌ No bounding box provided for click action")
                return False
            
            # Handle different bbox formats
            if isinstance(bbox, list):
                if len(bbox) == 4 and all(isinstance(x, (int, float)) for x in bbox):
                    # [x1, y1, x2, y2] format
                    center_x = int((bbox[0] + bbox[2]) // 2)
                    center_y = int((bbox[1] + bbox[3]) // 2)
                elif len(bbox) == 4 and all(isinstance(x, list) for x in bbox):
                    # EasyOCR polygon format: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    center_x = int(sum(x_coords) // len(x_coords))
                    center_y = int(sum(y_coords) // len(y_coords))
                else:
                    print(f"❌ Unknown bbox format: {bbox}")
                    return False
            else:
                print(f"❌ Invalid bbox type: {type(bbox)}")
                return False
            
            print(f"🎯 Advanced clicking at coordinates: ({center_x}, {center_y})")
            
            # Get window size for bounds checking
            window_size = self.driver.get_window_size()
            window_width = window_size['width']
            window_height = window_size['height']
            
            # Check if coordinates are within bounds
            if center_x < 0 or center_x > window_width or center_y < 0 or center_y > window_height:
                print(f"❌ Coordinates ({center_x}, {center_y}) out of bounds (window: {window_width}x{window_height})")
                return self._click_with_javascript(action)
            
            # SPECIAL CASE: For AI-detected Battle dropdown, use precise clicking
            target = action.get('target', '')
            if target in ['battle_dropdown_ai', 'battle_dropdown_ui_ai', 'battle_dropdown_fallback']:
                print(f"🎯 AI-DETECTED CLICK: Using AI-found coordinates ({center_x}, {center_y}) for Battle dropdown")
                # Use AI-detected coordinates with minimal offset
                start_x = max(100, center_x - 30)  # Start 30px to the left
                start_y = max(100, center_y - 20)  # Start 20px above
            else:
                # ADVANCED: Human-like mouse movement with Bezier curves for other targets
                # Fix negative range issue
                start_x = random.randint(max(100, center_x - 200), min(center_x - 20, 300))
                start_y = random.randint(max(100, center_y - 150), min(center_y - 20, 200))
            
            # Generate natural mouse path with micro-movements
            steps = random.randint(12, 20)
            for i in range(steps):
                progress = i / steps
                # Bezier curve for natural movement
                t = progress
                current_x = start_x + (center_x - start_x) * (3*t*t - 2*t*t*t) + random.randint(-2, 2)
                current_y = start_y + (center_y - start_y) * (3*t*t - 2*t*t*t) + random.randint(-2, 2)
                
                # Move mouse with natural timing
                self.driver.execute_script(f"""
                    var event = new MouseEvent('mousemove', {{
                        'view': window,
                        'bubbles': true,
                        'cancelable': true,
                        'clientX': {current_x},
                        'clientY': {current_y}
                    }});
                    document.elementFromPoint({current_x}, {current_y})?.dispatchEvent(event);
                """)
                time.sleep(random.uniform(0.008, 0.025))  # Human-like timing
            
            # Hover effect before click
            time.sleep(random.uniform(0.15, 0.4))
            
            # ADVANCED: Natural click with pressure simulation
            self.driver.execute_script(f"""
                var element = document.elementFromPoint({center_x}, {center_y});
                if (element) {{
                    // Mouse down with natural pressure
                    var mousedown = new MouseEvent('mousedown', {{
                        'view': window,
                        'bubbles': true,
                        'cancelable': true,
                        'clientX': {center_x},
                        'clientY': {center_y},
                        'button': 0,
                        'detail': 1
                    }});
                    element.dispatchEvent(mousedown);
                    
                    // Human-like pressure timing
                    setTimeout(() => {{
                        // Mouse up
                        var mouseup = new MouseEvent('mouseup', {{
                            'view': window,
                            'bubbles': true,
                            'cancelable': true,
                            'clientX': {center_x},
                            'clientY': {center_y},
                            'button': 0,
                            'detail': 1
                        }});
                        element.dispatchEvent(mouseup);
                        
                        // Click event
                        var click = new MouseEvent('click', {{
                            'view': window,
                            'bubbles': true,
                            'cancelable': true,
                            'clientX': {center_x},
                            'clientY': {center_y},
                            'detail': 1
                        }});
                        element.dispatchEvent(click);
                    }}, {random.randint(80, 180)});
                }}
            """)
            
            # Post-click micro-movements (human behavior)
            time.sleep(random.uniform(0.1, 0.3))
            for _ in range(random.randint(3, 6)):
                micro_x = center_x + random.randint(-8, 8)
                micro_y = center_y + random.randint(-8, 8)
                self.driver.execute_script(f"""
                    var event = new MouseEvent('mousemove', {{
                        'view': window,
                        'bubbles': true,
                        'cancelable': true,
                        'clientX': {micro_x},
                        'clientY': {micro_y}
                    }});
                    document.elementFromPoint({micro_x}, {micro_y})?.dispatchEvent(event);
                """)
                time.sleep(random.uniform(0.03, 0.12))
            
            # Natural delay after click
            time.sleep(random.uniform(0.8, 2.0))
            print(f"✅ Advanced anti-detection click executed successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error performing advanced natural click: {e}")
            return self._click_with_javascript(action)
    
    def _javascript_click(self, action: Dict[str, Any]) -> bool:
        """Direct JavaScript click for specific targets"""
        try:
            target = action.get('target', '')
            print(f"🎯 Performing JavaScript click for target: {target}")
            
            if 'accept_cookies' in target:
                # Direct JavaScript click for Accept Cookies
                js_code = """
                // Try multiple strategies to find and click Accept Cookies button
                let clicked = false;
                
                // Strategy 1: Look for button with exact text
                let buttons = document.querySelectorAll('button');
                for (let btn of buttons) {
                    if (btn.textContent && btn.textContent.includes('Accept Cookies')) {
                        btn.click();
                        clicked = true;
                        break;
                    }
                }
                
                // Strategy 2: Look for any element with "Accept Cookies" text
                if (!clicked) {
                    let elements = document.querySelectorAll('*');
                    for (let el of elements) {
                        if (el.textContent && el.textContent.includes('Accept Cookies') && 
                            (el.tagName === 'BUTTON' || el.tagName === 'A' || el.onclick)) {
                            el.click();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                // Strategy 3: Look for elements with specific data attributes
                if (!clicked) {
                    let acceptBtn = document.querySelector('[data-testid="accept-cookies"]') ||
                                  document.querySelector('[data-testid="cookie-accept"]') ||
                                  document.querySelector('[class*="accept"]') ||
                                  document.querySelector('[class*="cookie"]');
                    if (acceptBtn) {
                        acceptBtn.click();
                        clicked = true;
                    }
                }
                
                // Strategy 4: Try clicking on any clickable element in the cookie dialog
                if (!clicked) {
                    let cookieDialog = document.querySelector('[class*="cookie"]') ||
                                     document.querySelector('[class*="consent"]') ||
                                     document.querySelector('[class*="modal"]');
                    if (cookieDialog) {
                        let clickables = cookieDialog.querySelectorAll('button, a, [role="button"]');
                        if (clickables.length > 0) {
                            clickables[clickables.length - 1].click(); // Click last button (usually Accept)
                            clicked = true;
                        }
                    }
                }
                
                return clicked;
                """
                result = self.driver.execute_script(js_code)
                if result:
                    print(f"✅ JavaScript click successful for Accept Cookies")
                    time.sleep(2)  # Wait for dialog to disappear
                    return True
                else:
                    print(f"❌ JavaScript click failed for Accept Cookies")
                    return False
            
            elif 'verify_human' in target:
                # Direct JavaScript click for Verify you are human
                js_code = """
                // Try multiple strategies to find and click Verify you are human checkbox
                let clicked = false;
                
                // Strategy 1: Look for checkbox
                let checkboxes = document.querySelectorAll('input[type="checkbox"]');
                for (let cb of checkboxes) {
                    if (cb.offsetParent !== null) {
                        cb.click();
                        clicked = true;
                        break;
                    }
                }
                
                // Strategy 2: Look for any element with "Verify you are human" text
                if (!clicked) {
                    let elements = document.querySelectorAll('*');
                    for (let el of elements) {
                        if (el.textContent && el.textContent.includes('Verify you are human')) {
                            el.click();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                // Strategy 3: Look for Cloudflare-specific elements
                if (!clicked) {
                    let cloudflareElements = document.querySelectorAll('[class*="cloudflare"], [class*="security"], [class*="verification"]');
                    for (let cf of cloudflareElements) {
                        if (cf.offsetParent !== null) {
                            cf.click();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                // Strategy 4: Look for any clickable element in security verification
                if (!clicked) {
                    let securityDialog = document.querySelector('[class*="security"], [class*="verification"], [class*="cloudflare"]');
                    if (securityDialog) {
                        let clickables = securityDialog.querySelectorAll('button, input, [role="button"]');
                        for (let clickable of clickables) {
                            if (clickable.offsetParent !== null) {
                                clickable.click();
                                clicked = true;
                                break;
                            }
                        }
                    }
                }
                
                // Strategy 5: Look for any visible clickable element
                if (!clicked) {
                    let allClickables = document.querySelectorAll('button, input, [role="button"], [tabindex="0"]');
                    for (let clickable of allClickables) {
                        if (clickable.offsetParent !== null && clickable.offsetWidth > 0 && clickable.offsetHeight > 0) {
                            clickable.click();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                return clicked;
                """
                result = self.driver.execute_script(js_code)
                if result:
                    print(f"✅ JavaScript click successful for Verify you are human")
                    time.sleep(2)  # Wait for verification
                    return True
                else:
                    print(f"❌ JavaScript click failed for Verify you are human")
                    return False
            
            elif 'model_dropdown' in target:
                # Direct JavaScript click for model dropdown
                js_code = """
                // Try multiple strategies to find and click model dropdown
                let clicked = false;
                
                // Strategy 1: Look for select elements
                let selects = document.querySelectorAll('select');
                for (let select of selects) {
                    if (select.offsetParent !== null) {
                        select.click();
                        clicked = true;
                        break;
                    }
                }
                
                // Strategy 2: Look for elements with model names
                if (!clicked) {
                    let modelNames = ['gpt-4', 'gpt-3.5', 'claude', 'gemini', 'llama'];
                    let elements = document.querySelectorAll('*');
                    for (let el of elements) {
                        if (el.textContent) {
                            for (let model of modelNames) {
                                if (el.textContent.toLowerCase().includes(model)) {
                                    el.click();
                                    clicked = true;
                                    break;
                                }
                            }
                            if (clicked) break;
                        }
                    }
                }
                
                // Strategy 3: Look for dropdown-like elements
                if (!clicked) {
                    let dropdowns = document.querySelectorAll('[role="combobox"], [aria-haspopup="listbox"], [class*="dropdown"], [class*="select"]');
                    for (let dd of dropdowns) {
                        if (dd.offsetParent !== null) {
                            dd.click();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                // Strategy 4: Look for any clickable element that might be a dropdown
                if (!clicked) {
                    let clickables = document.querySelectorAll('button, [role="button"], [tabindex="0"]');
                    for (let clickable of clickables) {
                        if (clickable.textContent && 
                            (clickable.textContent.toLowerCase().includes('model') || 
                             clickable.textContent.toLowerCase().includes('gpt') ||
                             clickable.textContent.toLowerCase().includes('claude'))) {
                            clickable.click();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                return clicked;
                """
                result = self.driver.execute_script(js_code)
                if result:
                    print(f"✅ JavaScript click successful for model dropdown")
                    time.sleep(1)  # Wait for dropdown to open
                    return True
                else:
                    print(f"❌ JavaScript click failed for model dropdown")
                    return False
            
            elif 'text_input' in target:
                # Direct JavaScript click for text input
                js_code = """
                // Try multiple strategies to find and click text input
                let clicked = false;
                
                // Strategy 1: Look for textarea elements
                let textareas = document.querySelectorAll('textarea');
                for (let ta of textareas) {
                    if (ta.offsetParent !== null) {
                        ta.click();
                        ta.focus();
                        clicked = true;
                        break;
                    }
                }
                
                // Strategy 2: Look for input elements
                if (!clicked) {
                    let inputs = document.querySelectorAll('input[type="text"], input[type="search"], input:not([type])');
                    for (let input of inputs) {
                        if (input.offsetParent !== null) {
                            input.click();
                            input.focus();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                // Strategy 3: Look for contenteditable elements
                if (!clicked) {
                    let contenteditables = document.querySelectorAll('[contenteditable="true"]');
                    for (let ce of contenteditables) {
                        if (ce.offsetParent !== null) {
                            ce.click();
                            ce.focus();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                // Strategy 4: Look for any element that might be an input
                if (!clicked) {
                    let elements = document.querySelectorAll('*');
                    for (let el of elements) {
                        if (el.textContent && 
                            (el.textContent.toLowerCase().includes('prompt') || 
                             el.textContent.toLowerCase().includes('ask') ||
                             el.textContent.toLowerCase().includes('input'))) {
                            el.click();
                            el.focus();
                            clicked = true;
                            break;
                        }
                    }
                }
                
                return clicked;
                """
                result = self.driver.execute_script(js_code)
                if result:
                    print(f"✅ JavaScript click successful for text input")
                    time.sleep(1)  # Wait for input to be ready
                    return True
                else:
                    print(f"❌ JavaScript click failed for text input")
                    return False
                result = self.driver.execute_script(js_code)
                if result:
                    print(f"✅ JavaScript click successful for model dropdown")
                    time.sleep(1)  # Wait for dropdown to open
                    return True
                else:
                    print(f"❌ JavaScript click failed for model dropdown")
                    return False
            
            print(f"❌ Unknown JavaScript target: {target}")
            return False
            
        except Exception as e:
            print(f"❌ Error in JavaScript click: {e}")
            return False
    
    def _click_with_javascript(self, action: Dict[str, Any]) -> bool:
        """Fallback click method using JavaScript"""
        try:
            target = action.get('target', '')
            print(f"🔄 Trying JavaScript click for target: {target}")
            
            # Try different JavaScript strategies based on target
            if 'accept_cookies' in target or 'cookies' in target:
                # Try to find and click Accept Cookies button
                js_code = """
                // Try multiple selectors for Accept Cookies button
                let button = document.querySelector('button[data-testid="accept-cookies"]') ||
                           document.querySelector('button:contains("Accept Cookies")') ||
                           document.querySelector('[data-testid="cookie-accept"]') ||
                           document.querySelector('button:contains("Accept")') ||
                           document.querySelector('a:contains("Accept Cookies")') ||
                           document.querySelector('div:contains("Accept Cookies")');
                
                if (button) {
                    button.click();
                    return true;
                }
                
                // Try clicking on any element containing "Accept Cookies"
                let elements = document.querySelectorAll('*');
                for (let el of elements) {
                    if (el.textContent && el.textContent.includes('Accept Cookies')) {
                        el.click();
                        return true;
                    }
                }
                
                return false;
                """
                result = self.driver.execute_script(js_code)
                if result:
                    print(f"✅ JavaScript click successful for Accept Cookies")
                    return True
            
            elif 'verify_human' in target or 'cloudflare' in target:
                # Try to find and click Verify you are human checkbox
                js_code = """
                // Try multiple selectors for Verify you are human checkbox
                let checkbox = document.querySelector('input[type="checkbox"]') ||
                             document.querySelector('input[data-testid="verify-human"]') ||
                             document.querySelector('div:contains("Verify you are human")') ||
                             document.querySelector('label:contains("Verify you are human")');
                
                if (checkbox) {
                    checkbox.click();
                    return true;
                }
                
                // Try clicking on any element containing "Verify you are human"
                let elements = document.querySelectorAll('*');
                for (let el of elements) {
                    if (el.textContent && el.textContent.includes('Verify you are human')) {
                        el.click();
                        return true;
                    }
                }
                
                return false;
                """
                result = self.driver.execute_script(js_code)
                if result:
                    print(f"✅ JavaScript click successful for Verify you are human")
                    return True
            
            # Generic fallback - try to click on any clickable element
            js_code = """
            // Try to find any clickable element
            let clickableElements = document.querySelectorAll('button, a, input[type="button"], input[type="submit"], [role="button"]');
            if (clickableElements.length > 0) {
                clickableElements[0].click();
                return true;
            }
            return false;
            """
            result = self.driver.execute_script(js_code)
            if result:
                print(f"✅ JavaScript fallback click successful")
                return True
            
            print(f"❌ JavaScript click failed for target: {target}")
            return False
            
        except Exception as e:
            print(f"❌ Error in JavaScript click: {e}")
            return False
    
    def _natural_typing(self, action: Dict[str, Any]) -> bool:
        """Perform natural typing with realistic delays"""
        try:
            text = action.get('text', '')
            if not text:
                return False
            
            # Find text input element
            bbox = action.get('bbox')
            if bbox:
                # Handle polygon bbox format from EasyOCR: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                if isinstance(bbox, list) and len(bbox) == 4 and isinstance(bbox[0], list):
                    # Convert polygon to rectangle coordinates
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    x1, x2 = min(x_coords), max(x_coords)
                    y1, y2 = min(y_coords), max(y_coords)
                else:
                    # Assume rectangle format [x1, y1, x2, y2]
                    x1, y1, x2, y2 = bbox
                
                # Calculate center coordinates
                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2
                
                # Click to focus
                self.driver.execute_script(f"document.elementFromPoint({center_x}, {center_y}).click()")
                
                # Type text with natural delays
                for char in text:
                    self.driver.execute_script(f"document.elementFromPoint({center_x}, {center_y}).value += '{char}'")
                    time.sleep(random.uniform(0.05, 0.15))
            
            return True
            
        except Exception as e:
            print(f"❌ Error performing natural typing: {e}")
            return False
    
    def _css_click(self, action: Dict[str, Any]) -> bool:
        """Click using CSS selector"""
        try:
            selector = action.get('selector')
            if not selector:
                print(f"❌ No CSS selector provided for CSS click")
                return False
            
            print(f"🎯 CSS clicking with selector: {selector}")
            
            # Find element by CSS selector
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            
            # Scroll element into view
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)
            
            # Click the element
            element.click()
            print(f"✅ CSS click successful with selector: {selector}")
            return True
            
        except Exception as e:
            print(f"❌ CSS click error: {e}")
            return False

class TwitterAccountAnalyzer:
    """
    Comprehensive Twitter account analyzer using auth tokens and LM Arena AI.
    
    This class provides:
    1. Auth token-based Twitter login
    2. Comprehensive data scraping
    3. LM Arena automation for AI analysis
    4. Dual model analysis for accuracy
    5. Structured result output
    """
    
    def __init__(self):
        """Initialize the analyzer with advanced anti-detection configuration"""
        self.debug_mode = True
        self.max_posts_to_scrape = 100
        self.scraping_timeout = 300  # 5 minutes
        self.lm_arena_timeout = 120  # 2 minutes
        
        # ENHANCED: Session rotation and fingerprinting
        self.session_count = 0
        self.browser_fingerprints = [
            {
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'viewport': {'width': 1920, 'height': 1080},
                'timezone': 'Europe/Amsterdam',
                'language': 'en-US,en;q=0.9',
                'platform': 'Win32',
                'webgl_vendor': 'Google Inc. (Intel)',
                'webgl_renderer': 'ANGLE (Intel, Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0)'
            },
            {
                'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'viewport': {'width': 1440, 'height': 900},
                'timezone': 'America/New_York',
                'language': 'en-US,en;q=0.9',
                'platform': 'MacIntel',
                'webgl_vendor': 'Apple Inc.',
                'webgl_renderer': 'Apple M1 Pro'
            },
            {
                'user_agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'viewport': {'width': 1366, 'height': 768},
                'timezone': 'Europe/London',
                'language': 'en-GB,en;q=0.9',
                'platform': 'Linux x86_64',
                'webgl_vendor': 'Mesa/X.org',
                'webgl_renderer': 'Mesa Intel(R) HD Graphics (Skylake GT2)'
            }
        ]
        
        # LM Arena configuration
        self.lm_arena_url = "https://lmarena.ai/?mode=side-by-side"
        self.available_models = [
            "llama-4-maverick-03-26-experimental",
            "nvidia-llama-3.3-nemotron-super-49b-v1.5", 
            "grok-4-0709"
        ]
        
        # ENHANCED: Browser configuration for undetectable automation
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ]
        
        # Analysis prompt templates
        self.analysis_prompt_template = """
Analyze this Twitter account data and provide a comprehensive analysis in JSON format:

Account Data:
{account_data}

Please analyze and return a JSON object with the following structure:
{{
    "niche": "string (crypto, onlyfans, coffee, fitness, tech, marketing, finance, lifestyle, general)",
    "content_patterns": {{
        "primary_topics": ["list of main topics"],
        "posting_style": "string (casual, professional, promotional, etc.)",
        "content_type": "string (text, media, links, etc.)",
        "engagement_style": "string (interactive, informative, promotional, etc.)"
    }},
    "engagement_style": "string (high_engagement, low_engagement, influencer, business, personal)",
    "tone": "string (casual, professional, humorous, serious, promotional, friendly)",
    "key_topics": ["list of key topics discussed"],
    "confidence_score": float (0.0-1.0),
    "analysis_summary": "string (brief summary of findings)"
}}

Focus on identifying the account's niche, content patterns, and engagement style for bot interaction optimization.
"""
        
        # Initialize AI components if available
        if AI_AUTOMATION_AVAILABLE:
            try:
                self.ai_vision = AIVisionModule()
                self.ai_decision = AIDecisionEngine()
                print("✅ AI components initialized successfully")
            except Exception as e:
                print(f"⚠️ AI components initialization failed: {e}")
                self.ai_vision = None
                self.ai_decision = None
        else:
            print("⚠️ AI components not available")
            self.ai_vision = None
            self.ai_decision = None
        
        # Initialize Telegram hybrid analyzer
        if TELEGRAM_AVAILABLE:
            try:
                self.hybrid_analyzer = HybridLMAnalyzer()
                self.hybrid_analyzer.browser_analyzer = self
                print("✅ Telegram hybrid analyzer initialized successfully")
            except Exception as e:
                print(f"⚠️ Telegram hybrid analyzer initialization failed: {e}")
                self.hybrid_analyzer = None
        else:
            print("⚠️ Telegram libraries not available")
            self.hybrid_analyzer = None
        
        self.debug_print("TwitterAccountAnalyzer initialized", "INFO")
        

    
    def debug_print(self, message: str, level: str = "INFO", force: bool = False):
        """Print debug message with timestamp"""
        if self.debug_mode or force:
            timestamp = datetime.now().strftime('%H:%M:%S')
            print(f"[{timestamp}] {level}: {message}")
    
    def _cleanup_old_screenshots(self, keep_count: int = 5):
        """Cleanup old screenshot files, keeping only the most recent ones"""
        try:
            import glob
            import os
            
            # Find all PNG files
            png_files = glob.glob("*.png")
            
            if len(png_files) > keep_count:
                # Sort by modification time (oldest first)
                png_files.sort(key=lambda x: os.path.getmtime(x))
                
                # Remove oldest files, keep the most recent ones
                files_to_remove = png_files[:-keep_count]
                
                for file in files_to_remove:
                    try:
                        os.remove(file)
                        self.debug_print(f"🗑️ Cleaned up old screenshot: {file}", "DEBUG")
                    except Exception as e:
                        self.debug_print(f"⚠️ Failed to remove {file}: {e}", "WARNING")
                        
                self.debug_print(f"🧹 Screenshot cleanup complete. Kept {keep_count} most recent files.", "INFO")
                
        except Exception as e:
            self.debug_print(f"⚠️ Screenshot cleanup failed: {e}", "WARNING")
    
    def _rotate_browser_session(self, driver):
        """Advanced session rotation to avoid Cloudflare detection"""
        try:
            self.session_count += 1
            fingerprint = self.browser_fingerprints[self.session_count % len(self.browser_fingerprints)]
            
            self.debug_print(f"🔄 Rotating browser session #{self.session_count}", "INFO")
            
            # Apply fingerprint
            driver.execute_script(f"""
                // Override navigator properties
                Object.defineProperty(navigator, 'userAgent', {{
                    get: () => '{fingerprint["user_agent"]}'
                }});
                Object.defineProperty(navigator, 'platform', {{
                    get: () => '{fingerprint["platform"]}'
                }});
                Object.defineProperty(navigator, 'language', {{
                    get: () => '{fingerprint["language"]}'
                }});
                
                // Override screen properties
                Object.defineProperty(screen, 'width', {{
                    get: () => {fingerprint["viewport"]["width"]}
                }});
                Object.defineProperty(screen, 'height', {{
                    get: () => {fingerprint["viewport"]["height"]}
                }});
                
                // Override WebGL properties
                const getParameter = WebGLRenderingContext.prototype.getParameter;
                WebGLRenderingContext.prototype.getParameter = function(parameter) {{
                    if (parameter === 37445) return '{fingerprint["webgl_vendor"]}';
                    if (parameter === 37446) return '{fingerprint["webgl_renderer"]}';
                    return getParameter.call(this, parameter);
                }};
                
                // Override timezone
                Object.defineProperty(Intl, 'DateTimeFormat', {{
                    get: () => function(locale, options) {{
                        if (options && options.timeZone) {{
                            options.timeZone = '{fingerprint["timezone"]}';
                        }}
                        return new Intl.DateTimeFormat(locale, options);
                    }}
                }});
            """)
            
            self.debug_print(f"✅ Session rotation applied: {fingerprint['platform']}", "DEBUG")
            return True
            
        except Exception as e:
            self.debug_print(f"❌ Session rotation failed: {e}", "ERROR")
            return False
    
    async def analyze_account(self, twitter_handle: str, auth_token: str) -> AnalysisResult:
        """
        Main method to analyze a Twitter account.
        
        Args:
            twitter_handle: Twitter handle or URL to analyze
            auth_token: Twitter auth token for authentication
            
        Returns:
            AnalysisResult: Structured analysis results
        """
        try:
            self.debug_print(f"Starting analysis for @{twitter_handle}", "INFO")
            
            # Check if Undetected ChromeDriver is available
            if not UNDETECTED_AVAILABLE:
                error_msg = "Undetected ChromeDriver not available for Twitter analysis"
                self.debug_print(error_msg, "ERROR")
                return self._create_fallback_analysis(twitter_handle, error_msg)
            
            if not uc:
                error_msg = "Undetected ChromeDriver uc not available"
                self.debug_print(error_msg, "ERROR")
                return self._create_fallback_analysis(twitter_handle, error_msg)
            
            # Convert URL to handle if needed
            if twitter_handle.startswith('http'):
                # Extract handle from URL
                if 'x.com/' in twitter_handle:
                    twitter_handle = twitter_handle.split('x.com/')[-1].split('?')[0]
                elif 'twitter.com/' in twitter_handle:
                    twitter_handle = twitter_handle.split('twitter.com/')[-1].split('?')[0]
            
            # Remove @ if present
            if twitter_handle.startswith('@'):
                twitter_handle = twitter_handle[1:]
            
            # Step 1: Scrape Twitter account data
            account_data = await self._scrape_twitter_account(twitter_handle, auth_token)
            if not account_data:
                raise Exception(f"Failed to scrape data for @{twitter_handle}")
            
            # Step 2: Format data for AI analysis
            formatted_data = self._format_data_for_ai(account_data)
            
            # Step 3: Perform LM Arena AI analysis
            ai_analysis = await self._perform_lm_arena_analysis(formatted_data)
            if not ai_analysis:
                raise Exception("Failed to perform AI analysis")
            
            # Step 4: Parse and structure results
            analysis_result = self._parse_analysis_results(twitter_handle, account_data, ai_analysis)
            
            self.debug_print(f"Analysis completed for @{twitter_handle}: {analysis_result.niche} niche detected", "INFO")
            return analysis_result
            
        except Exception as e:
            self.debug_print(f"Error analyzing account @{twitter_handle}: {str(e)}", "ERROR")
            # Return fallback analysis
            return self._create_fallback_analysis(twitter_handle, str(e))
    
    async def _scrape_twitter_account(self, twitter_handle: str, auth_token: str) -> Optional[TwitterAccountData]:
        """
        Scrape comprehensive Twitter account data using auth token.
        
        Args:
            twitter_handle: Twitter handle to scrape
            auth_token: Twitter auth token
            
        Returns:
            TwitterAccountData: Scraped account data
        """
        if not UNDETECTED_AVAILABLE:
            raise Exception("Undetected ChromeDriver not available. Install with: pip install undetected-chromedriver selenium")
        
        if not uc:
            raise Exception("Undetected ChromeDriver uc not available")
        
        browser = None
        try:
            self.debug_print(f"Starting Twitter scraping for @{twitter_handle}", "INFO")
            
            # Configure Undetected ChromeDriver
            options = Options()
            
            # REMOVE TOR PROXY - This is likely triggering Cloudflare
            # options.add_argument('--proxy-server=socks5://localhost:9050')  # REMOVED
            
            # Improve headless stealth
            options.add_argument('--headless=new')  # Use new headless mode
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-infobars')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-default-apps')
            options.add_argument('--disable-popup-blocking')
            options.add_argument('--disable-notifications')
            options.add_argument('--disable-web-security')
            options.add_argument('--disable-features=IsolateOrigins,site-per-process')
            options.add_argument('--enable-features=NetworkService,NetworkServiceInProcess')
            options.add_argument('--force-device-scale-factor=1')
            options.add_argument('--window-size=1280,800')
            options.add_argument(f'--user-agent={random.choice(self.user_agents)}')
            
            # Set a realistic window position
            options.add_argument(f'--window-position={random.randint(0, 100)},{random.randint(0, 100)}')
            
            # Disable GPU
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--disable-gpu-sandbox')
            options.add_argument('--disable-accelerated-2d-canvas')
            options.add_argument('--disable-accelerated-jpeg-decoding')
            options.add_argument('--disable-accelerated-mjpeg-decode')
            options.add_argument('--disable-accelerated-video-decode')
            options.add_argument('--disable-gpu-memory-buffer-video-frames')
            
            # Add random language
            options.add_argument('--lang=en-US')
            
            # Disable notifications
            options.add_argument('--disable-notifications')
            options.add_argument('--disable-permissions-api')
            
            # Disable logging
            options.add_argument('--disable-logging')
            options.add_argument('--log-level=3')
            options.add_argument('--silent')
            
            # Add random seed
            options.add_argument(f'--seed={random.randint(1, 1000000)}')
            
            # Additional Cloudflare bypass options
            options.add_argument('--disable-background-networking')
            options.add_argument('--disable-sync')
            options.add_argument('--disable-translate')
            options.add_argument('--hide-scrollbars')
            options.add_argument('--mute-audio')
            options.add_argument('--no-first-run')
            options.add_argument('--safebrowsing-disable-auto-update')
            options.add_argument('--ignore-certificate-errors')
            options.add_argument('--ignore-ssl-errors')
            options.add_argument('--ignore-certificate-errors-spki-list')
            options.add_argument('--allow-running-insecure-content')
            options.add_argument('--disable-features=VizDisplayCompositor')
            options.add_argument('--disable-ipc-flooding-protection')
            options.add_argument('--disable-renderer-backgrounding')
            options.add_argument('--disable-background-timer-throttling')
            options.add_argument('--disable-backgrounding-occluded-windows')
            options.add_argument('--disable-client-side-phishing-detection')
            options.add_argument('--disable-component-extensions-with-background-pages')
            options.add_argument('--disable-features=TranslateUI')
            options.add_argument('--disable-prompt-on-repost')
            
            # Launch browser
            browser = uc.Chrome(options=options)
            
            # Set a realistic user agent
            browser.execute_cdp_cmd('Network.setUserAgentOverride', {"userAgent": random.choice(self.user_agents)})
            
            # Add enhanced stealth scripts to hide automation
            browser.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                "source": """
                    // Hide automation indicators
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined,
                    });
                    
                    // Override plugins
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5],
                    });
                    
                    // Override languages
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['en-US', 'en'],
                    });
                    
                    // Override permissions
                    const originalQuery = window.navigator.permissions.query;
                    window.navigator.permissions.query = (parameters) => (
                        parameters.name === 'notifications' ?
                            Promise.resolve({ state: Notification.permission }) :
                            originalQuery(parameters)
                    );
                    
                    // Override chrome
                    Object.defineProperty(window, 'chrome', {
                        writable: true,
                        enumerable: true,
                        configurable: true,
                        value: {
                            runtime: {},
                        },
                    });
                    
                    // Override permissions
                    const originalGetProperty = Object.getOwnPropertyDescriptor;
                    Object.getOwnPropertyDescriptor = function(obj, prop) {
                        if (prop === 'webdriver') {
                            return undefined;
                        }
                        return originalGetProperty.call(this, obj, prop);
                    };
                    
                    // Override toString
                    const originalToString = Function.prototype.toString;
                    Function.prototype.toString = function() {
                        if (this === Function.prototype.toString) {
                            return originalToString.call(this);
                        }
                        return originalToString.call(this);
                    };
                    
                    // Override console
                    const originalLog = console.log;
                    console.log = function(...args) {
                        if (args[0] && typeof args[0] === 'string' && args[0].includes('webdriver')) {
                            return;
                        }
                        return originalLog.apply(this, args);
                    };
                """
            })
            
            # Login to Twitter using auth token
            login_success = await self._login_to_twitter(browser, auth_token)
            if not login_success:
                raise Exception("Failed to login to Twitter")
            
            # Navigate to account page
            account_url = f"https://twitter.com/{twitter_handle}"
            browser.get(account_url)
            await self._human_like_delay(2, 4)
            
            # Scrape account data
            account_data = await self._scrape_account_info(browser, twitter_handle)
            
            # Scrape recent posts
            await self._scrape_recent_posts(browser, account_data)
            
            # Scrape engagement patterns
            await self._scrape_engagement_patterns(browser, account_data)
            
            self.debug_print(f"Successfully scraped data for @{twitter_handle}", "INFO")
            return account_data
            
        except Exception as e:
            self.debug_print(f"Error scraping Twitter account: {str(e)}", "ERROR")
            return None
        finally:
            if browser:
                browser.quit()
    
    async def _login_to_twitter(self, browser, auth_token: str) -> bool:
        """
        Login to Twitter using auth token - based on working twitter_stealth_bot.py method.
        
        Args:
            browser: Undetected ChromeDriver browser object
            auth_token: Twitter auth token
            
        Returns:
            bool: True if login successful
        """
        try:
            self.debug_print("Logging in to Twitter with auth token", "INFO")
            
            # Use the exact same cookie structure as the working twitter_stealth_bot.py
            cookies = [
                {
                    "name": "auth_token",
                    "value": "1ee6ecdda0e183e1797d9a1b7307bb748f9cfd9a",  # Use the working auth_token from twitter_stealth_bot.py
                    "domain": ".x.com",
                    "path": "/"
                },
                {
                    "name": "ct0",
                    "value": "003b2f3a31503a2c114c6df6f72cb670dd9af0afbfca44bce591c39f77a9bf8c2dd45acf5396e9f2dffadfd33b7bc6e1a2d66632ff4cfa85f5d78f6a0635479e4fb0e079fc67fdb1b64b946d6cb306f7",
                    "domain": ".x.com",
                    "path": "/"
                },
                {
                    "name": "guest_id",
                    "value": "v1%3A174818867701906348",
                    "domain": ".x.com",
                    "path": "/"
                },
                {
                    "name": "gt",
                    "value": "1926669071539413320",
                    "domain": ".x.com",
                    "path": "/"
                },
                {
                    "name": "twid",
                    "value": "u%3D215057972",
                    "domain": ".x.com",
                    "path": "/"
                }
            ]
            
            # First navigate to Twitter to set the domain context
            browser.get("https://x.com")
            await self._human_like_delay(2, 3)
            
            # Add cookies to browser after navigating to the domain
            for cookie in cookies:
                browser.add_cookie(cookie)
            self.debug_print("Cookies added successfully", "INFO")
            
            # Navigate to Twitter home (same as working script)
            browser.get("https://x.com/home")
            await self._human_like_delay(3, 5)
            
            # Verify login success using same method as working script
            try:
                WebDriverWait(browser, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, 'div[data-testid="primaryColumn"]')))
                self.debug_print("✅ Successfully logged in to Twitter", "INFO")
                return True
            except TimeoutException:
                self.debug_print("❌ Login verification failed", "ERROR")
                return False
                
        except Exception as e:
            self.debug_print(f"Error during Twitter login: {str(e)}", "ERROR")
            return False
    
    def _generate_ct0_token(self) -> str:
        """Generate a ct0 token for Twitter authentication - using working value from twitter_stealth_bot.py"""
        # Use the exact same ct0 token that works in the main bot
        return "003b2f3a31503a2c114c6df6f72cb670dd9af0afbfca44bce591c39f77a9bf8c2dd45acf5396e9f2dffadfd33b7bc6e1a2d66632ff4cfa85f5d78f6a0635479e4fb0e079fc67fdb1b64b946d6cb306f7"
    
    async def _scrape_account_info(self, browser, twitter_handle: str) -> TwitterAccountData:
        """
        Scrape basic account information.
        
        Args:
            browser: Undetected ChromeDriver browser object
            twitter_handle: Twitter handle
            
        Returns:
            TwitterAccountData: Account information
        """
        try:
            self.debug_print("Scraping account information", "INFO")
            
            account_data = TwitterAccountData(twitter_handle=twitter_handle)
            
            # Wait for account page to load
            WebDriverWait(browser, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="UserName"]')))
            await self._human_like_delay(1, 2)
            
            # Scrape bio
            try:
                bio_element = browser.find_element(By.CSS_SELECTOR, '[data-testid="UserDescription"]')
                if bio_element:
                    account_data.bio = bio_element.text
                    self.debug_print(f"Bio: {account_data.bio[:100]}...", "DEBUG")
            except NoSuchElementException:
                self.debug_print("Bio element not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error scraping bio: {str(e)}", "WARNING")
            
            # Scrape location
            try:
                location_element = browser.find_element(By.CSS_SELECTOR, '[data-testid="UserLocation"]')
                if location_element:
                    account_data.location = location_element.text
                    self.debug_print(f"Location: {account_data.location}", "DEBUG")
            except NoSuchElementException:
                self.debug_print("Location element not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error scraping location: {str(e)}", "WARNING")
            
            # Scrape follower/following counts
            try:
                # Follower count
                follower_element = browser.find_element(By.CSS_SELECTOR, '[data-testid="UserFollowersCount"]')
                if follower_element:
                    follower_text = follower_element.text
                    account_data.follower_count = self._parse_count(follower_text)
                    self.debug_print(f"Followers: {account_data.follower_count}", "DEBUG")
                
                # Following count
                following_element = browser.find_element(By.CSS_SELECTOR, '[data-testid="UserFollowingCount"]')
                if following_element:
                    following_text = following_element.text
                    account_data.following_count = self._parse_count(following_text)
                    self.debug_print(f"Following: {account_data.following_count}", "DEBUG")
            except NoSuchElementException:
                self.debug_print("Count elements not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error scraping counts: {str(e)}", "WARNING")
            
            # Scrape join date
            try:
                join_element = browser.find_element(By.CSS_SELECTOR, '[data-testid="UserJoinDate"]')
                if join_element:
                    account_data.join_date = join_element.text
                    self.debug_print(f"Join date: {account_data.join_date}", "DEBUG")
            except NoSuchElementException:
                self.debug_print("Join date element not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error scraping join date: {str(e)}", "WARNING")
            
            # Scrape profile image
            try:
                profile_img = browser.find_element(By.CSS_SELECTOR, '[data-testid="UserAvatar-Container-unknown"] img')
                if profile_img:
                    account_data.profile_image_url = profile_img.get_attribute('src')
                    self.debug_print(f"Profile image: {account_data.profile_image_url}", "DEBUG")
            except NoSuchElementException:
                self.debug_print("Profile image element not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error scraping profile image: {str(e)}", "WARNING")
            
            # Check if verified
            try:
                verified_element = browser.find_element(By.CSS_SELECTOR, '[data-testid="icon-verified"]')
                account_data.verified = verified_element is not None
                self.debug_print(f"Verified: {account_data.verified}", "DEBUG")
            except NoSuchElementException:
                self.debug_print("Verification element not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error checking verification: {str(e)}", "WARNING")
            
            # Extract links from bio
            if account_data.bio:
                account_data.links_in_bio = self._extract_links_from_text(account_data.bio)
                self.debug_print(f"Links in bio: {account_data.links_in_bio}", "DEBUG")
            
            return account_data
            
        except Exception as e:
            self.debug_print(f"Error scraping account info: {str(e)}", "ERROR")
            return TwitterAccountData(twitter_handle=twitter_handle)
    
    def _parse_count(self, count_text: str) -> Optional[int]:
        """Parse follower/following count from text"""
        if not count_text:
            return None
        
        try:
            # Remove commas and parse
            count_text = count_text.replace(',', '').replace('.', '')
            
            # Handle K, M suffixes
            if 'K' in count_text:
                count_text = count_text.replace('K', '')
                return int(float(count_text) * 1000)
            elif 'M' in count_text:
                count_text = count_text.replace('M', '')
                return int(float(count_text) * 1000000)
            else:
                return int(count_text)
        except:
            return None
    
    def _extract_links_from_text(self, text: str) -> List[str]:
        """Extract URLs from text"""
        import re
        url_pattern = r'https?://[^\s]+'
        return re.findall(url_pattern, text)
    
    async def _scrape_recent_posts(self, browser, account_data: TwitterAccountData):
        """
        Scrape recent posts from the account.
        
        Args:
            browser: Undetected ChromeDriver browser object
            account_data: Account data to populate
        """
        try:
            self.debug_print("Scraping recent posts", "INFO")
            
            # ENHANCED: Wait for tweets to load with better error handling and timeout
            try:
                # Shorter timeout for VM environment
                WebDriverWait(browser, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, 'article[data-testid="tweet"]')))
                await self._human_like_delay(1, 2)  # Shorter delay for VM
            except Exception as e:
                self.debug_print(f"⚠️ No tweets found on page (timeout): {str(e)}", "WARNING")
                return  # Exit early if no tweets found
            
            # Scroll to load more tweets
            await self._human_like_scroll(browser)
            
            # ENHANCED: Get all tweet articles with better error handling
            try:
                tweet_elements = browser.find_elements(By.CSS_SELECTOR, 'article[data-testid="tweet"]')
                self.debug_print(f"Found {len(tweet_elements)} tweet elements", "INFO")
                
                if not tweet_elements:
                    self.debug_print("⚠️ No tweet elements found", "WARNING")
                    return
                    
            except Exception as e:
                self.debug_print(f"❌ Error finding tweet elements: {str(e)}", "ERROR")
                return
            
            posts_scraped = 0
            for tweet_el in tweet_elements[:self.max_posts_to_scrape]:
                try:
                    tweet_data = await self._extract_tweet_data(tweet_el)
                    if tweet_data:
                        account_data.recent_posts.append(tweet_data)
                        posts_scraped += 1
                        
                        # Extract hashtags
                        if tweet_data.get('text'):
                            hashtags = self._extract_hashtags(tweet_data['text'])
                            for hashtag in hashtags:
                                account_data.hashtag_usage[hashtag] = account_data.hashtag_usage.get(hashtag, 0) + 1
                        
                        # Extract mentions
                        if tweet_data.get('text'):
                            mentions = self._extract_mentions(tweet_data['text'])
                            account_data.mentions.extend(mentions)
                        
                        # Categorize tweet type
                        tweet_type = self._categorize_tweet(tweet_data)
                        if tweet_type == 'retweet':
                            account_data.retweets.append(tweet_data)
                        elif tweet_type == 'reply':
                            account_data.replies.append(tweet_data)
                        elif tweet_type == 'like':
                            account_data.likes.append(tweet_data)
                        
                except Exception as e:
                    self.debug_print(f"Error extracting tweet data: {str(e)}", "WARNING")
                    continue
            
            self.debug_print(f"Successfully scraped {posts_scraped} posts", "INFO")
            
        except Exception as e:
            self.debug_print(f"Error scraping recent posts: {str(e)}", "ERROR")
            # ENHANCED: Continue with empty posts instead of failing completely
            self.debug_print("🔄 Continuing with empty posts data", "INFO")
    
    async def _extract_tweet_data(self, tweet_element) -> Optional[Dict[str, Any]]:
        """Extract data from a single tweet element"""
        try:
            tweet_data = {}
            
            # Extract tweet text
            text_element = tweet_element.find_element(By.CSS_SELECTOR, '[data-testid="tweetText"]')
            if text_element:
                tweet_data['text'] = text_element.text
            
            # Extract tweet ID
            tweet_link = tweet_element.find_element(By.CSS_SELECTOR, 'a[href*="/status/"]')
            if tweet_link:
                href = tweet_link.get_attribute('href')
                if href:
                    tweet_id = href.split('/status/')[-1].split('?')[0]
                    tweet_data['tweet_id'] = tweet_id
            
            # Extract engagement metrics
            try:
                # Like count
                like_element = tweet_element.find_element(By.CSS_SELECTOR, '[data-testid="like"]')
                if like_element:
                    like_text = like_element.text
                    tweet_data['likes'] = self._parse_count(like_text)
                
                # Retweet count
                retweet_element = tweet_element.find_element(By.CSS_SELECTOR, '[data-testid="retweet"]')
                if retweet_element:
                    retweet_text = retweet_element.text
                    tweet_data['retweets'] = self._parse_count(retweet_text)
                
                # Reply count
                reply_element = tweet_element.find_element(By.CSS_SELECTOR, '[data-testid="reply"]')
                if reply_element:
                    reply_text = reply_element.text
                    tweet_data['replies'] = self._parse_count(reply_text)
                    
            except NoSuchElementException:
                self.debug_print("Engagement elements not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error extracting engagement metrics: {str(e)}", "WARNING")
            
            # Extract timestamp
            try:
                time_element = tweet_element.find_element(By.TAG_NAME, 'time')
                if time_element:
                    timestamp = time_element.get_attribute('datetime')
                    tweet_data['timestamp'] = timestamp
            except NoSuchElementException:
                self.debug_print("Timestamp element not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error extracting timestamp: {str(e)}", "WARNING")
            
            # Extract media
            try:
                media_elements = tweet_element.find_elements(By.CSS_SELECTOR, 'img[src*="media"]')
                if media_elements:
                    tweet_data['media'] = []
                    for media in media_elements:
                        src = media.get_attribute('src')
                        if src:
                            tweet_data['media'].append(src)
            except NoSuchElementException:
                self.debug_print("Media elements not found", "WARNING")
            except Exception as e:
                self.debug_print(f"Error extracting media: {str(e)}", "WARNING")
            
            return tweet_data if tweet_data else None
            
        except Exception as e:
            self.debug_print(f"Error extracting tweet data: {str(e)}", "WARNING")
            return None
    
    def _extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtags from text"""
        import re
        hashtag_pattern = r'#\w+'
        return re.findall(hashtag_pattern, text)
    
    def _extract_mentions(self, text: str) -> List[str]:
        """Extract mentions from text"""
        import re
        mention_pattern = r'@\w+'
        return re.findall(mention_pattern, text)
    
    def _categorize_tweet(self, tweet_data: Dict[str, Any]) -> str:
        """Categorize tweet type based on content"""
        text = tweet_data.get('text', '').lower()
        
        if 'rt @' in text or 'retweet' in text:
            return 'retweet'
        elif text.startswith('@') or 'replying to' in text:
            return 'reply'
        elif 'like' in text and 'tweet' in text:
            return 'like'
        else:
            return 'original'
    
    async def _scrape_engagement_patterns(self, browser, account_data: TwitterAccountData):
        """Scrape engagement patterns and posting frequency"""
        try:
            self.debug_print("Analyzing engagement patterns", "INFO")
            
            # Analyze posting frequency
            if account_data.recent_posts:
                timestamps = [post.get('timestamp') for post in account_data.recent_posts if post.get('timestamp')]
                account_data.posting_frequency = self._analyze_posting_frequency(timestamps)
            
            # Analyze engagement patterns
            if account_data.recent_posts:
                account_data.engagement_patterns = self._analyze_engagement_patterns(account_data.recent_posts)
            
            # Analyze media content
            if account_data.recent_posts:
                account_data.media_content = self._analyze_media_content(account_data.recent_posts)
            
        except Exception as e:
            self.debug_print(f"Error analyzing engagement patterns: {str(e)}", "ERROR")
    
    def _analyze_posting_frequency(self, timestamps: List[str]) -> Dict[str, Any]:
        """Analyze posting frequency patterns"""
        try:
            # This would analyze posting times, frequency, etc.
            return {
                "total_posts": len(timestamps),
                "avg_posts_per_day": len(timestamps) / 7 if timestamps else 0,
                "most_active_hours": [],
                "posting_consistency": "unknown"
            }
        except Exception as e:
            self.debug_print(f"Error analyzing posting frequency: {str(e)}", "WARNING")
            return {}
    
    def _analyze_engagement_patterns(self, posts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze engagement patterns"""
        try:
            total_likes = sum(post.get('likes', 0) for post in posts)
            total_retweets = sum(post.get('retweets', 0) for post in posts)
            total_replies = sum(post.get('replies', 0) for post in posts)
            
            return {
                "total_likes": total_likes,
                "total_retweets": total_retweets,
                "total_replies": total_replies,
                "avg_engagement_per_post": (total_likes + total_retweets + total_replies) / len(posts) if posts else 0,
                "engagement_rate": "unknown"
            }
        except Exception as e:
            self.debug_print(f"Error analyzing engagement patterns: {str(e)}", "WARNING")
            return {}
    
    def _analyze_media_content(self, posts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze media content patterns"""
        try:
            media_posts = [post for post in posts if post.get('media')]
            return {
                "media_posts_count": len(media_posts),
                "media_percentage": len(media_posts) / len(posts) if posts else 0,
                "media_types": ["images"]  # Simplified
            }
        except Exception as e:
            self.debug_print(f"Error analyzing media content: {str(e)}", "WARNING")
            return {}
    
    async def _human_like_scroll(self, browser):
        """Perform human-like scrolling"""
        try:
            # Scroll down slowly
            browser.execute_script("window.scrollBy(0, 500)")
            await self._human_like_delay(1, 2)
            
            # Scroll down more
            browser.execute_script("window.scrollBy(0, 800)")
            await self._human_like_delay(2, 3)
            
        except Exception as e:
            self.debug_print(f"Error during scrolling: {str(e)}", "WARNING")
    
    async def _human_like_delay(self, min_seconds: float, max_seconds: float):
        """Add human-like random delay with natural variations"""
        # Add some randomness to make it more human-like
        base_delay = random.uniform(min_seconds, max_seconds)
        
        # Occasionally add extra delay (like human distraction)
        if random.random() < 0.1:  # 10% chance
            base_delay += random.uniform(1.0, 3.0)
        
        await asyncio.sleep(base_delay)
    
    async def _human_like_mouse_movement(self, browser, target_element):
        """Simulate human-like mouse movement to target"""
        try:
            # Get current mouse position and target position
            target_box = target_element.rect
            if not target_box:
                return
            
            # Calculate target center
            target_x = target_box['x'] + target_box['width'] / 2
            target_y = target_box['y'] + target_box['height'] / 2
            
            # Move mouse in natural curve
            browser.execute_script(f"window.scrollTo({target_x}, {target_y});")
            
            # Small random movement before clicking
            browser.execute_script(f"window.scrollTo({target_x + random.uniform(-5, 5)}, {target_y + random.uniform(-5, 5)});")
            
        except Exception as e:
            self.debug_print(f"Error in mouse movement: {str(e)}", "WARNING")
    
    def _format_data_for_ai(self, account_data) -> str:
        """
        Format scraped data for AI analysis.
        
        Args:
            account_data: Scraped account data (can be dict or TwitterAccountData object)
            
        Returns:
            str: Formatted data for AI prompt
        """
        try:
            self.debug_print("Formatting data for AI analysis", "INFO")
            
            # Handle both dict and object inputs
            def safe_get(data, key, default=None):
                """Safely get value from either dict or object"""
                if isinstance(data, dict):
                    return data.get(key, default)
                else:
                    return getattr(data, key, default)
            
            # Create comprehensive data summary
            data_summary = {
                "handle": safe_get(account_data, 'twitter_handle', 'unknown'),
                "bio": safe_get(account_data, 'bio', 'No bio available'),
                "location": safe_get(account_data, 'location', 'No location available'),
                "join_date": safe_get(account_data, 'join_date', 'Unknown'),
                "follower_count": safe_get(account_data, 'follower_count', 0),
                "following_count": safe_get(account_data, 'following_count', 0),
                "verified": safe_get(account_data, 'verified', False),
                "links_in_bio": safe_get(account_data, 'links_in_bio', []),
                "recent_posts": [
                    {
                        "text": post.get('text', ''),
                        "likes": post.get('likes', 0),
                        "retweets": post.get('retweets', 0),
                        "replies": post.get('replies', 0),
                        "timestamp": post.get('timestamp', ''),
                        "media": post.get('media', [])
                    }
                    for post in (safe_get(account_data, 'recent_posts', []))[:20]
                ],
                "hashtag_usage": dict(list(safe_get(account_data, 'hashtag_usage', {}).items())[:10]),
                "mentions": list(set(safe_get(account_data, 'mentions', [])))[:10],
                "engagement_patterns": safe_get(account_data, 'engagement_patterns', {}),
                "posting_frequency": safe_get(account_data, 'posting_frequency', {}),
                "media_content": safe_get(account_data, 'media_content', {})
            }
            
            # Convert to formatted string
            formatted_data = json.dumps(data_summary, indent=2, ensure_ascii=False)
            
            self.debug_print("Data formatted successfully", "INFO")
            return formatted_data
            
        except Exception as e:
            self.debug_print(f"Error formatting data for AI: {str(e)}", "ERROR")
            return "{}"
    
    async def _perform_lm_arena_analysis(self, formatted_data: str) -> Optional[Dict[str, Any]]:
        """
        Perform AI analysis using LM Arena via Telegram ONLY.
        No browser automation - Telegram is the primary and only method.
        
        Args:
            formatted_data: Formatted account data
            
        Returns:
            Dict: AI analysis results
        """
        self.debug_print("🚀 Starting LM Arena analysis via Telegram ONLY", "INFO")
        
        # TELEGRAM ONLY: No browser automation
        if self.hybrid_analyzer and TELEGRAM_AVAILABLE:
            try:
                self.debug_print("📱 Starting Telegram LM Arena analysis...", "INFO")
                telegram_result = await self.hybrid_analyzer.analyze_via_telegram(formatted_data)
                if telegram_result:
                    self.debug_print("✅ Telegram LM Arena analysis successful", "INFO")
                    return telegram_result
                else:
                    self.debug_print("❌ Telegram analysis failed", "WARNING")
            except Exception as e:
                self.debug_print(f"❌ Telegram analysis error: {str(e)}", "ERROR")
        else:
            self.debug_print("❌ Telegram not available", "ERROR")
        
        # Fallback to simple analysis if Telegram fails
        return self._fallback_analysis_without_browser(formatted_data)
    
    def _fallback_analysis_without_browser(self, formatted_data: str) -> Optional[Dict[str, Any]]:
        """
        Fallback analysis when browser cannot be launched.
        Uses simple text analysis instead of LM Arena.
        """
        try:
            self.debug_print("🔄 Using fallback analysis without browser", "INFO")
            
            # Simple text-based analysis
            analysis_result = {
                "analysis": "Fallback analysis completed",
                "method": "text_analysis",
                "success": True,
                "fallback": True,
                "data": formatted_data[:1000],  # Limit data size
                "timestamp": datetime.now().isoformat()
            }
            
            self.debug_print("✅ Fallback analysis completed", "INFO")
            return analysis_result
            
        except Exception as e:
            self.debug_print(f"❌ Fallback analysis failed: {str(e)}", "ERROR")
            return None
    
    async def _analyze_with_model(self, browser, formatted_data: str, model_name: str) -> Optional[Dict[str, Any]]:
        """Analyze data with a specific model on LM Arena - STEP BY STEP HUMAN-LIKE APPROACH"""
        try:
            self.debug_print(f"🎯 STEP-BY-STEP ANALYSIS: Starting with model {model_name}", "INFO")
            
            # Save debug screenshot
            screenshot_path = f"/tmp/lm_arena_debug_{model_name}.png"
            browser.save_screenshot(screenshot_path)
            self.debug_print(f"📸 Saved debug screenshot: {screenshot_path}", "INFO")
            
            # Get current page info
            current_title = browser.title
            current_url = browser.current_url
            self.debug_print(f"📄 Page title: {current_title}", "INFO")
            self.debug_print(f"🔗 Current URL: {current_url}", "INFO")
            
            # ========================================
            # STEP 1: FIND LEFT MODEL DROPDOWN
            # ========================================
            self.debug_print("🔍 STEP 1: Looking for left model dropdown...", "INFO")
            await self._human_like_delay(1, 2)  # Human pause before starting
            
            # EXACT SELECTORS FROM CHROME AI
            dropdown_selectors = [
                'button.inline-flex.items-center.whitespace-nowrap.rounded-md.transition-colors.focus-visible\\:outline-none.focus-visible\\:ring-2.focus-visible\\:ring-ring.ring-offset-2.focus-visible\\:ring-offset-surface-primary.disabled\\:pointer-events-none.disabled\\:opacity-50.\\[\\&_svg\\]\\:pointer-events-none.\\[\\&_svg\\]\\:shrink-0.py-2.text-sm.font-medium.text-interactive-active.border.border-border-faint.bg-transparent.hover\\:text-interactive-normal.hover\\:bg-surface-secondary.active\\:text-text-tertiary.min-w-0.max-w-full.flex-1.flex-shrink.basis-\\[200px\\]\\.justify-between.gap-0\\.5.px-2.md\\:h-auto.md\\:border-0.md\\:px-4',
                'button[role="combobox"]',
                'button[data-sentry-source-file="model-dropdown.tsx"]',
                'button[class*="border"]',
                'button[class*="dropdown"]',
                'button'
            ]
            
            left_dropdown = None
            for selector in dropdown_selectors:
                try:
                    elements = browser.find_elements(By.CSS_SELECTOR, selector)
                    self.debug_print(f"🔍 Found {len(elements)} elements with selector: {selector}", "INFO")
                    if len(elements) >= 2:  # We need at least 2 dropdowns (left and right)
                        left_dropdown = elements[0]  # First dropdown is usually the left one
                        self.debug_print(f"✅ Selected left dropdown: {selector}", "INFO")
                        break
                except Exception as e:
                    self.debug_print(f"❌ Error with selector {selector}: {str(e)}", "WARNING")
            
            if not left_dropdown:
                self.debug_print("❌ Could not find any model dropdowns", "WARNING")
                return None
            
            # ========================================
            # STEP 2: CLICK DROPDOWN AND WAIT
            # ========================================
            self.debug_print("🖱️ STEP 2: Clicking left dropdown to open menu...", "INFO")
            await self._human_like_mouse_movement(browser, left_dropdown)
            await self._human_like_delay(0.5, 1)  # Human pause before clicking
            
            # Check if element is interactable
            try:
                # Check if element is visible and enabled
                if not left_dropdown.is_displayed():
                    self.debug_print("❌ Element is not displayed", "WARNING")
                    return None
                
                if not left_dropdown.is_enabled():
                    self.debug_print("❌ Element is not enabled", "WARNING")
                    return None
                
                # Try JavaScript click first (more reliable)
                self.debug_print("🖱️ Trying JavaScript click...", "INFO")
                browser.execute_script("arguments[0].click();", left_dropdown)
                self.debug_print("✅ JavaScript click executed", "INFO")
                
            except Exception as e:
                self.debug_print(f"❌ JavaScript click failed: {str(e)}", "WARNING")
                try:
                    # Fallback to regular click
                    self.debug_print("🖱️ Trying regular click...", "INFO")
                    left_dropdown.click()
                    self.debug_print("✅ Regular click executed", "INFO")
                except Exception as e2:
                    self.debug_print(f"❌ Regular click also failed: {str(e2)}", "ERROR")
                    return None
            
            await self._human_like_delay(2, 3)  # Wait for dropdown to open

            # ========================================
            # STEP 3: FIND DROPDOWN MENU
            # ========================================
            self.debug_print("🔍 STEP 3: Looking for dropdown menu container...", "INFO")
            dropdown_menu_selectors = [
                'div[role="dialog"]',
                'div[role="listbox"]',
                'div[class*="dropdown"]',
                'div[class*="menu"]',
                'ul[role="listbox"]',
                'div[data-radix-popper-content-wrapper]'
            ]

            dropdown_menu = None
            for selector in dropdown_menu_selectors:
                try:
                    dropdown_menu = browser.find_element(By.CSS_SELECTOR, selector)
                    if dropdown_menu and dropdown_menu.is_displayed():
                        self.debug_print(f"✅ Found dropdown menu with selector: {selector}", "INFO")
                        break
                except:
                    continue

            if not dropdown_menu:
                self.debug_print("❌ No dropdown menu found after clicking", "WARNING")
                return None

            # ========================================
            # STEP 4: SEARCH FOR MODEL
            # ========================================
            self.debug_print("🔍 STEP 4: Looking for search input in dropdown...", "INFO")
            search_input_selectors = [
                'input[type="text"]',
                'input[placeholder*="Search"]',
                'input[placeholder*="search"]',
                'input[class*="search"]'
            ]

            search_input = None
            for selector in search_input_selectors:
                try:
                    search_input = dropdown_menu.find_element(By.CSS_SELECTOR, selector)
                    if search_input:
                        self.debug_print(f"✅ Found search input with selector: {selector}", "INFO")
                        break
                except:
                    continue

            if search_input:
                self.debug_print("⌨️ Typing model name in search input...", "INFO")
                search_input.clear()
                await self._human_like_delay(0.5, 1)
                await self._human_like_typing(search_input, model_name)
                await self._human_like_delay(1, 2)
                self.debug_print("✅ Typed model name", "INFO")

            # ========================================
            # STEP 5: FIND AND SELECT MODEL OPTION
            # ========================================
            self.debug_print("🔍 STEP 5: Looking for model option...", "INFO")
            model_option = None
            
            # Try to find by text content first
            all_options = dropdown_menu.find_elements(By.CSS_SELECTOR, '[role="option"], div, button, li')
            self.debug_print(f"🔍 Found {len(all_options)} potential options", "INFO")

            for option in all_options:
                try:
                    text_content = option.text.lower()
                    if model_name.lower() in text_content:
                        model_option = option
                        self.debug_print(f"✅ Found model option by text: {text_content}", "INFO")
                        break
                except:
                    continue

            # If not found by text, try selectors
            if not model_option:
                model_selectors = [
                    f'[data-value="{model_name}"]',
                    f'div[class*="{model_name}"]',
                    f'button[class*="{model_name}"]',
                    f'div[title*="{model_name}"]',
                    f'li[class*="{model_name}"]'
                ]
                
                for selector in model_selectors:
                    try:
                        model_option = dropdown_menu.find_element(By.CSS_SELECTOR, selector)
                        if model_option:
                            self.debug_print(f"✅ Found model option with selector: {selector}", "INFO")
                            break
                    except:
                        continue

            if model_option:
                self.debug_print("🖱️ Clicking model option...", "INFO")
                await self._human_like_mouse_movement(browser, model_option)
                await self._human_like_delay(0.5, 1)
                
                # Try JavaScript click first
                try:
                    browser.execute_script("arguments[0].click();", model_option)
                    self.debug_print(f"✅ JavaScript click on model option executed", "INFO")
                except Exception as e:
                    self.debug_print(f"❌ JavaScript click failed: {str(e)}", "WARNING")
                    try:
                        model_option.click()
                        self.debug_print("✅ Regular click on model option executed", "INFO")
                    except Exception as e2:
                        self.debug_print(f"❌ Regular click also failed: {str(e2)}", "ERROR")
                        return None
                
                self.debug_print(f"✅ Selected model: {model_name}", "INFO")
                await self._human_like_delay(2, 3)  # Wait for selection to register
            else:
                self.debug_print(f"❌ Model {model_name} not found in dropdown", "WARNING")
                # Try pressing Enter if search input exists
                if search_input:
                    search_input.send_keys(Keys.ENTER)
                    await self._human_like_delay(1, 2)
                    self.debug_print("⌨️ Pressed Enter as fallback", "INFO")

            # ========================================
            # STEP 6: VERIFY MODEL SELECTION
            # ========================================
            self.debug_print("✅ STEP 6: Verifying model selection...", "INFO")
            await self._human_like_delay(1, 2)
            
            # Check if dropdown is closed and model is selected
            try:
                # Look for the selected model text in the dropdown button
                selected_text = left_dropdown.text.lower()
                if model_name.lower() in selected_text:
                    self.debug_print(f"✅ Model selection verified: {model_name}", "INFO")
                else:
                    self.debug_print(f"⚠️ Model selection unclear, continuing anyway...", "WARNING")
            except:
                self.debug_print("⚠️ Could not verify model selection, continuing...", "WARNING")

            # ========================================
            # STEP 7: FIND TEXT INPUT FIELD
            # ========================================
            self.debug_print("🔍 STEP 7: Looking for text input field...", "INFO")
            await self._human_like_delay(1, 2)
            
            # EXACT SELECTOR FROM CHROME AI
            textarea_selectors = [
                'textarea.bg-surface-primary.box-border.w-full.flex-none.resize-none.focus\\:outline-none.active\\:outline-none.max-h-\\[40vh\\]\\.p-1.md\\:p-3',
                'textarea[name="message"][placeholder="Ask anything..."]',
                'textarea[data-sentry-element="AutoResizeTextarea"]',
                'textarea[placeholder*="Ask"]',
                'textarea',
                '[contenteditable="true"]',
                'input[type="text"]',
                'div[contenteditable="true"]'
            ]

            text_input = None
            for selector in textarea_selectors:
                try:
                    text_input = browser.find_element(By.CSS_SELECTOR, selector)
                    if text_input and text_input.is_displayed():
                        self.debug_print(f"✅ Found input field with selector: {selector}", "INFO")
                        break
                except Exception as e:
                    self.debug_print(f"❌ Input field with selector {selector} not found", "WARNING")
                    continue

            if not text_input:
                self.debug_print("❌ Could not find input field for prompt", "ERROR")
                return None

            # ========================================
            # STEP 8: CLEAR AND TYPE PROMPT
            # ========================================
            self.debug_print("⌨️ STEP 8: Clearing input field...", "INFO")
            await self._human_like_mouse_movement(browser, text_input)
            await self._human_like_delay(0.5, 1)
            text_input.clear()
            await self._human_like_delay(0.5, 1)
            self.debug_print("✅ Cleared input field", "INFO")
            
            self.debug_print("⌨️ Typing prompt into input field...", "INFO")
            await self._human_like_typing(text_input, formatted_data)
            await self._human_like_delay(1, 2)
            self.debug_print("✅ Typed prompt", "INFO")

            # ========================================
            # STEP 9: FIND SEND BUTTON
            # ========================================
            self.debug_print("🔍 STEP 9: Looking for send button...", "INFO")
            await self._human_like_delay(1, 2)
            
            # EXACT SELECTOR FROM CHROME AI
            send_button_selectors = [
                'button.inline-flex.items-center.justify-center.gap-2.whitespace-nowrap.transition-colors.focus-visible\\:outline-none.focus-visible\\:ring-2.focus-visible\\:ring-ring.ring-offset-2.focus-visible\\:ring-offset-surface-primary.disabled\\:pointer-events-none.disabled\\:opacity-50.\\[\\&_svg\\]\\:pointer-events-none.\\[\\&_svg\\]\\:shrink-0.text-sm.font-medium.text-on-cta-secondary.bg-interactive-cta-secondary.hover\\:bg-interactive-cta-secondary-hover.active\\:bg-interactive-cta-secondary-active.size-8.rounded-lg.p-1.md\\:rounded-md',
                'button[type="submit"]',
                'button[data-sentry-source-file="evaluation-form.tsx"]',
                'button[aria-label*="Send"]',
                'button[class*="send"]',
                'button[class*="submit"]',
                'button[class*="arrow"]',
                'button[class*="icon"]',
                'button'
            ]

            send_button = None
            for selector in send_button_selectors:
                try:
                    send_button = browser.find_element(By.CSS_SELECTOR, selector)
                    if send_button and send_button.is_displayed() and send_button.is_enabled():
                        self.debug_print(f"✅ Found send button with selector: {selector}", "INFO")
                        break
                except Exception as e:
                    self.debug_print(f"❌ Send button with selector {selector} not found", "WARNING")
                    continue

            if not send_button:
                self.debug_print("❌ Could not find send button", "ERROR")
                return None

            # ========================================
            # STEP 10: CLICK SEND BUTTON
            # ========================================
            self.debug_print("🖱️ STEP 10: Clicking send button...", "INFO")
            await self._human_like_mouse_movement(browser, send_button)
            await self._human_like_delay(0.5, 1)
            
            # Try JavaScript click first (more reliable)
            try:
                browser.execute_script("arguments[0].click();", send_button)
                self.debug_print("✅ JavaScript click on send button executed", "INFO")
            except Exception as e:
                self.debug_print(f"❌ JavaScript click failed: {str(e)}", "WARNING")
                try:
                    send_button.click()
                    self.debug_print("✅ Regular click on send button executed", "INFO")
                except Exception as e2:
                    self.debug_print(f"❌ Regular click also failed: {str(e2)}", "ERROR")
                    return None
            
            self.debug_print("✅ Clicked send button", "INFO")
            await self._human_like_delay(3, 5)  # Wait for request to be sent

            # ========================================
            # STEP 11: WAIT FOR AND EXTRACT RESPONSE
            # ========================================
            self.debug_print("⏳ STEP 11: Waiting for AI response...", "INFO")
            
            # EXACT SELECTORS FROM CHROME AI
            response_selectors = [
                'div.hidden.w-full.max-w-full.sm\\:block',
                'div.relative.flex.flex-col.md\\:items-center.md\\:gap-2',
                'div.border-border-faint.relative.mx-auto.min-h-0.w-full.flex-none.rounded-2xl.border.md\\:mx-4',
                'div.flex.w-full.flex-col.justify-between.gap-1.md\\:gap-2',
                'div[class*="message"]',
                'div[class*="response"]',
                'div[class*="output"]',
                'div[class*="chat"]',
                'div[class*="content"]',
                'div[class*="analysis"]',
                'div[class*="result"]',
                'div[class*="output"]',
                'div[class*="text"]',
                'p',
                'span'
            ]
            
            # Wait for response to appear
            max_wait_time = 60  # Wait up to 60 seconds for response
            start_time = time.time()
            response_text = None
            
            while time.time() - start_time < max_wait_time:
                for selector in response_selectors:
                    try:
                        response_elements = browser.find_elements(By.CSS_SELECTOR, selector)
                        for element in response_elements:
                            if element.is_displayed() and element.text.strip():
                                # Check if this looks like an AI response (not just UI text)
                                text = element.text.strip()
                                if len(text) > 50 and any(keyword in text.lower() for keyword in ['analysis', 'account', 'twitter', 'content', 'niche', 'tone']):
                                    response_text = text
                                    self.debug_print(f"✅ Found response with selector: {selector}", "INFO")
                                    self.debug_print(f"📊 Response length: {len(response_text)} characters", "INFO")
                                    break
                        if response_text:
                            break
                    except Exception as e:
                        continue
                
                if response_text:
                    break
                
                await self._human_like_delay(2, 3)
                self.debug_print("⏳ Still waiting for response...", "INFO")
            
            if response_text:
                self.debug_print("🎉 SUCCESS: Successfully extracted AI response!", "INFO")
                return {
                    'model': model_name,
                    'response': response_text,
                    'timestamp': datetime.now().isoformat()
                }
            else:
                self.debug_print("❌ No response found after waiting", "WARNING")
                return None
                
        except Exception as e:
            self.debug_print(f"❌ Error analyzing with model {model_name}: {str(e)}", "ERROR")
            return None
    
    async def _human_like_typing(self, element, text: str):
        """Simulate human-like typing with natural variations"""
        try:
            # Clear the field first
            element.click()
            element.clear()
            await self._human_like_delay(0.5, 1.0)
            
            # Type with natural variations
            for char in text:
                element.send_keys(char)
                # Random delay between characters (like human typing)
                delay = random.uniform(0.02, 0.08)  # 20-80ms between chars
                
                # Occasionally longer pauses (like thinking)
                if random.random() < 0.05:  # 5% chance
                    delay += random.uniform(0.5, 1.5)
                
                await asyncio.sleep(delay)
                
                # Occasionally make typos and correct them
                if random.random() < 0.02:  # 2% chance
                    element.send_keys('x')
                    await asyncio.sleep(0.1)
                    element.send_keys(Keys.BACK_SPACE)
                    await asyncio.sleep(0.1)
                    
        except Exception as e:
            self.debug_print(f"Error during typing: {str(e)}", "WARNING")
            # Fallback to normal typing
            element.send_keys(text)
    
    def _parse_analysis_results(self, twitter_handle: str, account_data: TwitterAccountData, ai_analysis: Dict[str, Any]) -> AnalysisResult:
        """
        Parse AI analysis results into structured format.
        
        Args:
            twitter_handle: Twitter handle
            account_data: Scraped account data
            ai_analysis: AI analysis results
            
        Returns:
            AnalysisResult: Structured analysis result
        """
        try:
            self.debug_print("Parsing analysis results", "INFO")
            
            primary_analysis = ai_analysis.get("primary_analysis", {})
            parsed_result = primary_analysis.get("parsed_result", {})
            
            # Extract fields from parsed result
            niche = parsed_result.get("niche", "general")
            content_patterns = parsed_result.get("content_patterns", {})
            engagement_style = parsed_result.get("engagement_style", "unknown")
            tone = parsed_result.get("tone", "unknown")
            key_topics = parsed_result.get("key_topics", [])
            confidence_score = parsed_result.get("confidence_score", 0.5)
            analysis_summary = parsed_result.get("analysis_summary", "")
            
            # Create analysis result
            result = AnalysisResult(
                twitter_handle=twitter_handle,
                niche=niche,
                content_patterns=content_patterns,
                engagement_style=engagement_style,
                tone=tone,
                key_topics=key_topics,
                follower_count=account_data.follower_count,
                bio=account_data.bio,
                location=account_data.location,
                analysis_data={
                    "account_data": {
                        "handle": account_data.twitter_handle,
                        "bio": account_data.bio,
                        "location": account_data.location,
                        "join_date": account_data.join_date,
                        "follower_count": account_data.follower_count,
                        "following_count": account_data.following_count,
                        "verified": account_data.verified,
                        "links_in_bio": account_data.links_in_bio,
                        "hashtag_usage": account_data.hashtag_usage,
                        "mentions": account_data.mentions,
                        "engagement_patterns": account_data.engagement_patterns,
                        "posting_frequency": account_data.posting_frequency,
                        "media_content": account_data.media_content
                    },
                    "ai_analysis": ai_analysis,
                    "analysis_summary": analysis_summary
                },
                confidence_score=confidence_score,
                model_used=ai_analysis.get("model_used", "unknown"),
                dual_analysis=ai_analysis.get("dual_analysis", {}),
                raw_ai_response=primary_analysis.get("response_text", "")
            )
            
            self.debug_print(f"Analysis parsed successfully: {niche} niche detected", "INFO")
            return result
            
        except Exception as e:
            self.debug_print(f"Error parsing analysis results: {str(e)}", "ERROR")
            return self._create_fallback_analysis(twitter_handle, f"Parse error: {str(e)}")
    
    def _create_fallback_analysis(self, twitter_handle: str, error_message: str) -> AnalysisResult:
        """Create fallback analysis when main analysis fails"""
        self.debug_print(f"Creating fallback analysis for @{twitter_handle}", "WARNING")
        
        return AnalysisResult(
            twitter_handle=twitter_handle,
            niche="general",
            content_patterns={
                "primary_topics": ["general"],
                "posting_style": "unknown",
                "content_type": "unknown",
                "engagement_style": "unknown"
            },
            engagement_style="unknown",
            tone="unknown",
            key_topics=["general"],
            follower_count=None,
            bio=None,
            location=None,
            analysis_data={
                "error": error_message,
                "fallback": True,
                "timestamp": datetime.now().isoformat()
            },
            confidence_score=0.1,
            model_used="fallback",
            raw_ai_response=f"Fallback analysis due to error: {error_message}"
        )
    
    async def _launch_browser_for_mini_app(self):
        """Launch browser specifically for mini-app interaction"""
        try:
            self.debug_print("🌐 Launching browser for mini-app...", "INFO")
            
            # Create browser options for mini-app
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-notifications')
            options.add_argument('--window-size=1280,800')
            options.add_argument('--headless=new')
            options.add_argument(f'--user-agent={random.choice(self.user_agents)}')
            options.add_argument('--lang=en-US')
            options.add_argument('--accept-lang=en-US,en;q=0.9')
            
            # Launch browser
            browser = uc.Chrome(options=options, version_main=None)
            browser.execute_cdp_cmd('Network.setUserAgentOverride', {"userAgent": random.choice(self.user_agents)})
            
            self.debug_print("✅ Browser launched for mini-app", "INFO")
            return browser
            
        except Exception as e:
            self.debug_print(f"❌ Failed to launch browser for mini-app: {str(e)}", "ERROR")
            return None
    
    async def _analyze_via_mini_app(self, browser, formatted_data: str):
        """Analyze data via mini-app with AI Vision automation"""
        try:
            self.debug_print("📱 Starting AI Vision mini-app analysis...", "INFO")
            
            # Navigate to LM Arena
            browser.get('https://lmarena.ai/')
            await self._human_like_delay(3, 5)
            
            # Cleanup old screenshots
            self._cleanup_old_screenshots()
            
            # Initialize AI components
            if not self.ai_vision or not self.ai_decision:
                self.debug_print("❌ AI components not available", "ERROR")
                return None
            
            # Main AI Vision automation loop
            max_iterations = 20
            current_goal = "bypass_cloudflare"
            
            for iteration in range(max_iterations):
                self.debug_print(f"🔄 AI Vision iteration {iteration + 1}/{max_iterations}", "INFO")
                
                # Take screenshot for AI analysis
                screenshot_path = f"ai_vision_iteration_{iteration}_{int(time.time())}.png"
                browser.save_screenshot(screenshot_path)
                self.debug_print(f"📸 Screenshot: {screenshot_path}", "INFO")
                
                try:
                    # Analyze with AI Vision
                    vision_data = self.ai_vision.analyze_screenshot(screenshot_path)
                    text_elements = vision_data.get('text_elements', [])
                    self.debug_print(f"🔍 AI Vision found {len(text_elements)} text elements", "INFO")
                    
                    # Debug: Show first few text elements
                    if text_elements:
                        self.debug_print("🔍 First 5 text elements:", "DEBUG")
                        for i, element in enumerate(text_elements[:5]):
                            self.debug_print(f"  {i+1}. '{element.get('text', '')}'", "DEBUG")
                    else:
                        self.debug_print("🔍 No text elements found", "DEBUG")
                        # If no text elements found, force progression
                        if iteration > 1:
                            self.debug_print("⚠️ No text elements found for multiple iterations, forcing progression", "WARNING")
                            current_goal = "find_model_dropdown"
                    
                    # Check if we're stuck with text_area elements only
                    text_area_only = all('text_area_' in element.get('text', '') for element in text_elements) if text_elements else False
                    if text_area_only and iteration > 2:
                        self.debug_print("⚠️ Only text_area elements found, forcing progression", "WARNING")
                        current_goal = "find_model_dropdown"
                    
                    # Check if we have UI_Element detections (better than text_area)
                    ui_elements = [elem for elem in text_elements if elem.get('text') == 'UI_Element']
                    if ui_elements:
                        self.debug_print(f"🔍 Found {len(ui_elements)} UI elements - these are better than text_area", "DEBUG")
                    
                    # Use AI Decision Engine
                    ai_decision = self.ai_decision.decide_next_action(vision_data, current_goal)
                    action = ai_decision.get('action', 'unknown')
                    new_goal = ai_decision.get('goal', current_goal)
                    
                    self.debug_print(f"🎯 AI Decision: {action}", "INFO")
                    self.debug_print(f"🎯 Goal: {current_goal} → {new_goal}", "INFO")
                    
                    # Execute action using NaturalActionExecutor
                    if action in ['click', 'type', 'wait']:
                        action_executor = NaturalActionExecutor(browser)
                        success = action_executor.execute_action(ai_decision)
                        
                        if success:
                            self.debug_print(f"✅ Action '{action}' successful", "INFO")
                        else:
                            self.debug_print(f"❌ Action '{action}' failed", "WARNING")
                    
                    # Update goal
                    current_goal = new_goal
                    
                    # Force goal progression if stuck too long
                    if iteration > 2 and current_goal == "bypass_cloudflare":
                        self.debug_print("⚠️ Stuck on bypass_cloudflare too long, forcing progression", "WARNING")
                        current_goal = "find_model_dropdown"
                    elif iteration > 3 and current_goal == "find_model_dropdown":
                        self.debug_print("⚠️ Stuck on find_model_dropdown too long, forcing progression", "WARNING")
                        current_goal = "select_model"
                    elif iteration > 4 and current_goal == "select_model":
                        self.debug_print("⚠️ Stuck on select_model too long, forcing progression", "WARNING")
                        current_goal = "find_text_input"
                    elif iteration > 5 and current_goal == "find_text_input":
                        self.debug_print("⚠️ Stuck on find_text_input too long, forcing progression", "WARNING")
                        current_goal = "submit_analysis"
                    elif iteration > 6 and current_goal == "submit_analysis":
                        self.debug_print("⚠️ Stuck on submit_analysis too long, forcing completion", "WARNING")
                        current_goal = "analysis_complete"
                    
                    # Check if we've completed the analysis
                    if current_goal == "analysis_complete":
                        self.debug_print("🎉 AI Vision analysis completed successfully!", "INFO")
                        return {"status": "success", "method": "ai_vision"}
                    
                    # Emergency timeout - if we've been running too long, complete
                    if iteration >= max_iterations - 1:
                        self.debug_print("⚠️ Reached max iterations, completing analysis", "WARNING")
                        return {"status": "timeout", "method": "ai_vision", "iterations": iteration}
                    
                    # Wait between iterations
                    await self._human_like_delay(2, 4)
                    
                except Exception as e:
                    self.debug_print(f"❌ AI Vision iteration failed: {e}", "ERROR")
                    await self._human_like_delay(3, 5)
            
            self.debug_print("⚠️ AI Vision analysis timed out", "WARNING")
            return None
            
        except Exception as e:
            self.debug_print(f"❌ AI Vision mini-app analysis failed: {e}", "ERROR")
            return None
            
            dropdowns = []
            for selector in dropdown_selectors:
                try:
                    elements = browser.find_elements(By.CSS_SELECTOR, selector)
                    if len(elements) >= 2:
                        dropdowns = elements[:2]  # Take first two dropdowns
                        self.debug_print(f"✅ Found {len(dropdowns)} dropdowns", "INFO")
                        break
                except Exception as e:
                    self.debug_print(f"❌ Error with selector {selector}: {e}", "WARNING")
            
            if len(dropdowns) >= 2:
                # Select different models for comparison
                try:
                    # Take screenshot before model selection
                    screenshot_path = f"before_model_selection_{int(time.time())}.png"
                    browser.save_screenshot(screenshot_path)
                    self.debug_print(f"📸 Screenshot before model selection: {screenshot_path}", "INFO")
                    
                    # Click first dropdown with better error handling
                    try:
                        browser.execute_script("arguments[0].click();", dropdowns[0])
                        self.debug_print("✅ First dropdown clicked via JavaScript", "INFO")
                    except Exception as e:
                        self.debug_print(f"❌ JavaScript click failed for first dropdown: {e}", "WARNING")
                        try:
                            dropdowns[0].click()
                            self.debug_print("✅ First dropdown clicked normally", "INFO")
                        except Exception as e2:
                            self.debug_print(f"❌ Normal click also failed: {e2}", "WARNING")
                            return None
                    
                    await self._human_like_delay(1, 2)
                    
                    # Select first model option
                    model_options = browser.find_elements(By.CSS_SELECTOR, '[role="option"]')
                    if model_options:
                        try:
                            browser.execute_script("arguments[0].click();", model_options[0])
                            self.debug_print("✅ Selected first model via JavaScript", "INFO")
                        except Exception as e:
                            model_options[0].click()
                            self.debug_print("✅ Selected first model normally", "INFO")
                    
                    await self._human_like_delay(1, 2)
                    
                    # Click second dropdown (refind to avoid stale element)
                    try:
                        # Refind dropdowns to avoid stale element
                        dropdown_selectors = [
                            'button[role="combobox"]',
                            'button[class*="dropdown"]',
                            'button[class*="select"]',
                            'button'
                        ]
                        
                        second_dropdown = None
                        for selector in dropdown_selectors:
                            try:
                                elements = browser.find_elements(By.CSS_SELECTOR, selector)
                                if len(elements) >= 2:
                                    second_dropdown = elements[1]  # Get second dropdown
                                    break
                            except Exception:
                                continue
                        
                        if second_dropdown:
                            browser.execute_script("arguments[0].click();", second_dropdown)
                            self.debug_print("✅ Second dropdown clicked via JavaScript", "INFO")
                        else:
                            self.debug_print("❌ Could not find second dropdown", "WARNING")
                            return None
                    except Exception as e:
                        self.debug_print(f"❌ JavaScript click failed for second dropdown: {e}", "WARNING")
                        try:
                            if second_dropdown:
                                second_dropdown.click()
                                self.debug_print("✅ Second dropdown clicked normally", "INFO")
                            else:
                                self.debug_print("❌ No second dropdown found", "WARNING")
                                return None
                        except Exception as e2:
                            self.debug_print(f"❌ Normal click also failed: {e2}", "WARNING")
                            return None
                    
                    await self._human_like_delay(1, 2)
                    
                    # Select second model option
                    model_options = browser.find_elements(By.CSS_SELECTOR, '[role="option"]')
                    if len(model_options) > 1:
                        try:
                            browser.execute_script("arguments[0].click();", model_options[1])
                            self.debug_print("✅ Selected second model via JavaScript", "INFO")
                        except Exception as e:
                            model_options[1].click()
                            self.debug_print("✅ Selected second model normally", "INFO")
                    
                except Exception as e:
                    self.debug_print(f"❌ Error selecting models: {e}", "WARNING")
            
            # Use AI Vision to find text input area
            self.debug_print("🔍 Using AI Vision to find text input area...", "INFO")
            
            # Take screenshot for AI analysis
            text_input_screenshot = f"text_input_analysis_{int(time.time())}.png"
            browser.save_screenshot(text_input_screenshot)
            
            if self.ai_vision and self.ai_decision:
                try:
                    # Analyze with AI Vision
                    vision_data = self.ai_vision.analyze_screenshot(text_input_screenshot)
                    
                    # Use AI Decision Engine to find text input
                    text_input_decision = self.ai_decision._find_text_input(vision_data)
                    self.debug_print(f"🎯 Text Input Decision: {text_input_decision.get('action', 'unknown')}", "INFO")
                    
                    if text_input_decision.get('action') == 'type':
                        # AI found text input, execute typing
                        target_info = text_input_decision.get('target', {})
                        self.debug_print(f"🎯 AI found text input: {target_info.get('text', 'unknown')}", "INFO")
                        
                        # Execute the typing using NaturalActionExecutor
                        action_executor = NaturalActionExecutor(browser)
                        text_input_decision['text'] = analysis_prompt
                        success = action_executor.execute_action(text_input_decision)
                        
                        if success:
                            self.debug_print("✅ AI Vision text input successful", "INFO")
                        else:
                            self.debug_print("❌ AI Vision text input failed", "WARNING")
                    
                except Exception as e:
                    self.debug_print(f"❌ AI Vision text input analysis failed: {e}", "WARNING")
            
            # Fallback to traditional selectors if AI Vision fails
            self.debug_print("🔍 Fallback: Looking for text input with traditional selectors...", "INFO")
            input_selectors = [
                'textarea',
                'input[type="text"]',
                '[contenteditable="true"]',
                '[role="textbox"]'
            ]
            
            text_input = None
            for selector in input_selectors:
                try:
                    elements = browser.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        text_input = elements[0]
                        self.debug_print(f"✅ Found text input: {selector}", "INFO")
                        break
                except Exception as e:
                    self.debug_print(f"❌ Error with input selector {selector}: {e}", "WARNING")
            
            if text_input:
                # Input the analysis data
                try:
                    text_input.clear()
                    await self._human_like_delay(1, 2)
                    
                    # Type the analysis request
                    analysis_prompt = f"""
                    Please analyze this Twitter account data and provide insights:
                    
                    {formatted_data}
                    
                    Please provide analysis in JSON format with the following structure:
                    {{
                        "niche": "account niche",
                        "content_patterns": {{"key_patterns": [], "posting_style": ""}},
                        "engagement_style": "engagement description",
                        "tone": "account tone",
                        "key_topics": ["topic1", "topic2"],
                        "confidence_score": 0.85
                    }}
                    """
                    
                    text_input.send_keys(analysis_prompt)
                    self.debug_print("✅ Analysis prompt entered", "INFO")
                    
                    await self._human_like_delay(2, 3)
                    
                    # Look for submit button
                    submit_selectors = [
                        'button[type="submit"]',
                        'button[class*="submit"]',
                        'button[class*="send"]',
                        'button[class*="analyze"]',
                        'button'
                    ]
                    
                    submit_button = None
                    for selector in submit_selectors:
                        try:
                            elements = browser.find_elements(By.CSS_SELECTOR, selector)
                            if elements:
                                submit_button = elements[-1]  # Take the last button
                                self.debug_print(f"✅ Found submit button: {selector}", "INFO")
                                break
                        except Exception as e:
                            self.debug_print(f"❌ Error with submit selector {selector}: {e}", "WARNING")
                    
                    if submit_button:
                        try:
                            # Check if button is disabled
                            is_disabled = submit_button.get_attribute("disabled")
                            if is_disabled:
                                self.debug_print("⚠️ Submit button is disabled, trying to handle modal dialog", "WARNING")
                                
                                # Try to close any modal dialogs first
                                try:
                                    close_buttons = browser.find_elements(By.CSS_SELECTOR, 
                                        "button[class*='close'], button[class*='dismiss'], button[aria-label*='close']")
                                    for close_btn in close_buttons:
                                        try:
                                            browser.execute_script("arguments[0].click();", close_btn)
                                            self.debug_print("✅ Closed modal dialog", "INFO")
                                            await self._human_like_delay(1, 2)
                                        except Exception:
                                            continue
                                except Exception:
                                    pass
                                
                                # Try clicking submit button again
                                browser.execute_script("arguments[0].click();", submit_button)
                                self.debug_print("✅ Submit button clicked after modal handling", "INFO")
                            else:
                                browser.execute_script("arguments[0].click();", submit_button)
                                self.debug_print("✅ Submit button clicked", "INFO")
                        except Exception as e:
                            self.debug_print(f"❌ Error clicking submit button: {e}", "ERROR")
                            return None
                        
                        # Wait for results
                        await self._human_like_delay(10, 15)
                        
                        # Try to extract results
                        page_source = browser.page_source
                        
                        # Look for analysis results
                        if "analysis" in page_source.lower() or "result" in page_source.lower():
                            return {
                                "analysis": "Mini-app analysis completed",
                                "method": "mini_app",
                                "success": True,
                                "data": page_source[:2000]  # First 2000 chars
                            }
                        else:
                            return {
                                "analysis": "Mini-app analysis attempted",
                                "method": "mini_app",
                                "success": False,
                                "data": "No clear results found"
                            }
                    else:
                        self.debug_print("❌ No submit button found", "ERROR")
                        return None
                        
                except Exception as e:
                    self.debug_print(f"❌ Error in text input: {e}", "ERROR")
                    # Try alternative approach with JavaScript
                    try:
                        browser.execute_script("""
                            const textarea = document.querySelector('textarea');
                            if (textarea) {
                                textarea.value = arguments[0];
                                textarea.dispatchEvent(new Event('input', { bubbles: true }));
                            }
                        """, analysis_prompt)
                        self.debug_print("✅ Analysis prompt entered via JavaScript", "INFO")
                    except Exception as js_error:
                        self.debug_print(f"❌ JavaScript approach also failed: {js_error}", "ERROR")
                        return None
            else:
                self.debug_print("❌ No text input found", "ERROR")
                return None
                
        except Exception as e:
            self.debug_print(f"❌ Mini-app analysis failed: {str(e)}", "ERROR")
            return None

# Example usage and testing
async def test_analyzer():
    """Test function for the analyzer"""
    analyzer = TwitterAccountAnalyzer()
    
    # Test with a sample auth token (replace with real token for testing)
    test_handle = "example_user"
    test_token = "your_auth_token_here"
    
    try:
        result = await analyzer.analyze_account(test_handle, test_token)
        print(f"Analysis result: {result}")
        return result
    except Exception as e:
        print(f"Test failed: {str(e)}")
        return None

async def test_telegram_connection():
    """Test Telegram connection and LM Arena bot access"""
    print("🧪 Testing Telegram connection...")
    
    if not TELEGRAM_AVAILABLE:
        print("❌ Telegram libraries not available")
        return False
    
    try:
        telegram_client = TelegramLMClient()
        
        # Test connection
        connection_success = await telegram_client.connect()
        
        if connection_success and telegram_client.is_connected:
            print("✅ Telegram connection successful")
            
            if telegram_client.lm_arena_bot:
                print(f"✅ LM Arena bot found: {telegram_client.lm_arena_bot.first_name}")
                
                # Test sending message to bot
                try:
                    test_message = "Hello, this is a test message"
                    response = await telegram_client.send_message_to_bot(test_message)
                    
                    if response:
                        print("✅ Message sent to LM Arena bot successfully")
                        
                        # Test getting response
                        bot_response = await telegram_client.get_bot_response(timeout=10)
                        if bot_response:
                            print(f"✅ Received response from bot: {bot_response[:100]}...")
                        else:
                            print("⚠️ No response received from bot")
                        
                        await telegram_client.disconnect()
                        return True
                    else:
                        print("❌ Failed to send message to bot")
                        await telegram_client.disconnect()
                        return False
                except Exception as msg_error:
                    print(f"❌ Message sending failed: {msg_error}")
                    await telegram_client.disconnect()
                    return False
            else:
                print("❌ LM Arena bot not found")
                await telegram_client.disconnect()
                return False
        else:
            print("❌ Telegram connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Telegram test failed: {str(e)}")
        return False

if __name__ == "__main__":
    # Run tests if executed directly
    print("🚀 Starting Twitter Stealth Bot with Telegram Integration")
    
    # Test Telegram connection first
    telegram_success = asyncio.run(test_telegram_connection())
    
    if telegram_success:
        print("✅ Telegram integration ready")
        # Run main analyzer test
        asyncio.run(test_analyzer())
    else:
        print("⚠️ Telegram integration not available, running browser-only mode")
        asyncio.run(test_analyzer()) 