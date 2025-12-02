#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
数据管理器 (DataManager)
负责管理应用的数据存储、读取和持久化
"""

import json
import os
from datetime import datetime


class DataManager:
    def __init__(self, data_dir="data"):
        """
        初始化数据管理器
        
        Args:
            data_dir: 数据存储目录
        """
        # 获取项目根目录
        self.root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.data_dir = os.path.join(self.root_dir, data_dir)
        
        # 确保数据目录存在
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        
        # 数据文件路径
        self.user_progress_file = os.path.join(self.data_dir, "user_progress.json")
        self.schedule_file = os.path.join(self.data_dir, "schedule.json")
        self.analytics_file = os.path.join(self.data_dir, "analytics.json")
        self.notes_file = os.path.join(self.data_dir, "notes.json")
        
        # 初始化数据结构
        self._initialize_data_files()
    
    def _initialize_data_files(self):
        """初始化数据文件"""
        # 用户进度数据
        if not os.path.exists(self.user_progress_file):
            default_progress = {
                "study_records": [],
                "last_study_date": None
            }
            self._save_json(self.user_progress_file, default_progress)
        
        # 学习计划数据
        if not os.path.exists(self.schedule_file):
            default_schedule = {
                "daily_tasks": [],
                "exam_date": None
            }
            self._save_json(self.schedule_file, default_schedule)
        
        # 分析数据
        if not os.path.exists(self.analytics_file):
            default_analytics = {
                "answer_records": [],
                "knowledge_point_stats": {}
            }
            self._save_json(self.analytics_file, default_analytics)
        
        # 笔记数据
        if not os.path.exists(self.notes_file):
            default_notes = {
                "review_notes": []
            }
            self._save_json(self.notes_file, default_notes)
    
    def _load_json(self, file_path):
        """加载JSON文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            dict: 文件内容
        """
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def _save_json(self, file_path, data):
        """保存数据到JSON文件
        
        Args:
            file_path: 文件路径
            data: 要保存的数据
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except IOError:
            return False
    
    # 用户进度相关方法
    def save_study_record(self, chapter_id, knowledge_point_id, duration_minutes):
        """保存学习记录
        
        Args:
            chapter_id: 章节ID
            knowledge_point_id: 知识点ID
            duration_minutes: 学习时长（分钟）
        """
        progress_data = self._load_json(self.user_progress_file)
        record = {
            "timestamp": datetime.now().isoformat(),
            "chapter_id": chapter_id,
            "knowledge_point_id": knowledge_point_id,
            "duration_minutes": duration_minutes
        }
        progress_data["study_records"].append(record)
        progress_data["last_study_date"] = datetime.now().isoformat()
        return self._save_json(self.user_progress_file, progress_data)
    
    def get_study_records(self):
        """获取学习记录
        
        Returns:
            list: 学习记录列表
        """
        progress_data = self._load_json(self.user_progress_file)
        return progress_data.get("study_records", [])
    
    # 学习计划相关方法
    def save_daily_tasks(self, tasks):
        """保存每日任务
        
        Args:
            tasks: 任务列表
        """
        schedule_data = self._load_json(self.schedule_file)
        schedule_data["daily_tasks"] = tasks
        return self._save_json(self.schedule_file, schedule_data)
    
    def get_daily_tasks(self):
        """获取每日任务
        
        Returns:
            list: 任务列表
        """
        schedule_data = self._load_json(self.schedule_file)
        return schedule_data.get("daily_tasks", [])
    
    def save_exam_date(self, exam_date):
        """保存考试日期
        
        Args:
            exam_date: 考试日期
        """
        schedule_data = self._load_json(self.schedule_file)
        schedule_data["exam_date"] = exam_date
        return self._save_json(self.schedule_file, schedule_data)
    
    def get_exam_date(self):
        """获取考试日期
        
        Returns:
            str: 考试日期
        """
        schedule_data = self._load_json(self.schedule_file)
        return schedule_data.get("exam_date")
    
    # 分析数据相关方法
    def save_answer_record(self, question_id, knowledge_point_id, is_correct, quality_score):
        """保存答题记录
        
        Args:
            question_id: 试题ID
            knowledge_point_id: 知识点ID
            is_correct: 是否正确
            quality_score: 质量分（0-5）
        """
        analytics_data = self._load_json(self.analytics_file)
        record = {
            "timestamp": datetime.now().isoformat(),
            "question_id": question_id,
            "knowledge_point_id": knowledge_point_id,
            "is_correct": is_correct,
            "quality_score": quality_score
        }
        analytics_data["answer_records"].append(record)
        
        # 更新知识点统计
        if knowledge_point_id not in analytics_data["knowledge_point_stats"]:
            analytics_data["knowledge_point_stats"][knowledge_point_id] = {
                "total_attempts": 0,
                "correct_attempts": 0,
                "last_attempt_date": None
            }
        
        stats = analytics_data["knowledge_point_stats"][knowledge_point_id]
        stats["total_attempts"] += 1
        if is_correct:
            stats["correct_attempts"] += 1
        stats["last_attempt_date"] = datetime.now().isoformat()
        
        return self._save_json(self.analytics_file, analytics_data)
    
    def get_answer_records(self):
        """获取答题记录
        
        Returns:
            list: 答题记录列表
        """
        analytics_data = self._load_json(self.analytics_file)
        return analytics_data.get("answer_records", [])
    
    def get_knowledge_point_stats(self, knowledge_point_id=None):
        """获取知识点统计
        
        Args:
            knowledge_point_id: 知识点ID，如果为None则获取所有知识点统计
            
        Returns:
            dict: 知识点统计数据
        """
        analytics_data = self._load_json(self.analytics_file)
        stats = analytics_data.get("knowledge_point_stats", {})
        
        if knowledge_point_id:
            return stats.get(knowledge_point_id, {
                "total_attempts": 0,
                "correct_attempts": 0,
                "last_attempt_date": None
            })
        return stats
    
    # 笔记相关方法
    def save_review_note(self, knowledge_point_id, question_id, note_content, suggestion):
        """保存复习笔记
        
        Args:
            knowledge_point_id: 知识点ID
            question_id: 试题ID
            note_content: 笔记内容
            suggestion: 学习建议
        """
        notes_data = self._load_json(self.notes_file)
        note = {
            "id": f"note_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "knowledge_point_id": knowledge_point_id,
            "question_id": question_id,
            "content": note_content,
            "suggestion": suggestion
        }
        notes_data["review_notes"].append(note)
        return self._save_json(self.notes_file, notes_data)
    
    def get_review_notes(self, knowledge_point_id=None):
        """获取复习笔记
        
        Args:
            knowledge_point_id: 知识点ID，如果为None则获取所有笔记
            
        Returns:
            list: 笔记列表
        """
        notes_data = self._load_json(self.notes_file)
        all_notes = notes_data.get("review_notes", [])
        
        if knowledge_point_id:
            return [note for note in all_notes if note["knowledge_point_id"] == knowledge_point_id]
        return all_notes