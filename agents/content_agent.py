#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
资料管理代理 (ContentAgent)
负责管理课程章节、知识点、题库，提供题目检索接口
"""

class ContentAgent:
    def __init__(self, data_manager):
        """
        初始化ContentAgent
        
        Args:
            data_manager: 数据管理器实例
        """
        self.data_manager = data_manager
        self.chapters = []  # 章节列表
        self.knowledge_points = {}  # 知识点映射 {知识点ID: 知识点对象}
        self.questions = []  # 试题列表
        
        # 加载示例数据
        self._load_example_data()
    
    def _load_example_data(self):
        """加载示例数据"""
        # 示例章节
        self.chapters = [
            {"id": "ch01", "name": "第一章：基础知识", "order": 1},
            {"id": "ch02", "name": "第二章：进阶概念", "order": 2},
            {"id": "ch03", "name": "第三章：高级应用", "order": 3}
        ]
        
        # 示例知识点
        self.knowledge_points = {
            "kp001": {"id": "kp001", "name": "基础概念A", "chapter_id": "ch01", "description": "基础概念A的详细描述"},
            "kp002": {"id": "kp002", "name": "基础概念B", "chapter_id": "ch01", "description": "基础概念B的详细描述"},
            "kp003": {"id": "kp003", "name": "进阶概念A", "chapter_id": "ch02", "description": "进阶概念A的详细描述"},
            "kp004": {"id": "kp004", "name": "进阶概念B", "chapter_id": "ch02", "description": "进阶概念B的详细描述"},
            "kp005": {"id": "kp005", "name": "高级应用A", "chapter_id": "ch03", "description": "高级应用A的详细描述"},
            "kp006": {"id": "kp006", "name": "高级应用B", "chapter_id": "ch03", "description": "高级应用B的详细描述"}
        }
        
        # 示例试题
        self.questions = [
            {
                "id": "q001",
                "content": "以下哪项是基础概念A的核心特征？",
                "options": ["特征1", "特征2", "特征3", "特征4"],
                "correct_answer": "特征1",
                "knowledge_point_id": "kp001",
                "difficulty": "easy"
            },
            {
                "id": "q002",
                "content": "基础概念B与基础概念A的主要区别在于？",
                "options": ["区别1", "区别2", "区别3", "区别4"],
                "correct_answer": "区别2",
                "knowledge_point_id": "kp002",
                "difficulty": "easy"
            },
            {
                "id": "q003",
                "content": "关于进阶概念A，以下说法正确的是？",
                "options": ["说法1", "说法2", "说法3", "说法4"],
                "correct_answer": "说法3",
                "knowledge_point_id": "kp003",
                "difficulty": "medium"
            },
            {
                "id": "q004",
                "content": "进阶概念B的应用场景包括哪些？",
                "options": ["场景1", "场景2", "场景1和2", "都不是"],
                "correct_answer": "场景1和2",
                "knowledge_point_id": "kp004",
                "difficulty": "medium"
            },
            {
                "id": "q005",
                "content": "高级应用A需要哪些前置知识？",
                "options": ["基础概念A", "进阶概念B", "全部都是", "都不是"],
                "correct_answer": "全部都是",
                "knowledge_point_id": "kp005",
                "difficulty": "hard"
            },
            {
                "id": "q006",
                "content": "高级应用B的主要挑战是什么？",
                "options": ["挑战1", "挑战2", "挑战3", "挑战4"],
                "correct_answer": "挑战4",
                "knowledge_point_id": "kp006",
                "difficulty": "hard"
            }
        ]
    
    def get_all_chapters(self):
        """获取所有章节
        
        Returns:
            list: 章节列表
        """
        return sorted(self.chapters, key=lambda x: x["order"])
    
    def get_chapter_by_id(self, chapter_id):
        """根据ID获取章节
        
        Args:
            chapter_id: 章节ID
            
        Returns:
            dict or None: 章节信息
        """
        for chapter in self.chapters:
            if chapter["id"] == chapter_id:
                return chapter
        return None
    
    def get_knowledge_points_by_chapter(self, chapter_id):
        """获取章节下的所有知识点
        
        Args:
            chapter_id: 章节ID
            
        Returns:
            list: 知识点列表
        """
        return [kp for kp in self.knowledge_points.values() if kp["chapter_id"] == chapter_id]
    
    def get_knowledge_point_by_id(self, knowledge_point_id):
        """根据ID获取知识点
        
        Args:
            knowledge_point_id: 知识点ID
            
        Returns:
            dict or None: 知识点信息
        """
        return self.knowledge_points.get(knowledge_point_id)
    
    def get_all_knowledge_points(self):
        """获取所有知识点
        
        Returns:
            list: 知识点列表
        """
        return list(self.knowledge_points.values())
    
    def get_questions_by_knowledge_point(self, knowledge_point_id, limit=None):
        """获取某个知识点的试题
        
        Args:
            knowledge_point_id: 知识点ID
            limit: 限制数量
            
        Returns:
            list: 试题列表
        """
        questions = [q for q in self.questions if q["knowledge_point_id"] == knowledge_point_id]
        if limit:
            return questions[:limit]
        return questions
    
    def get_random_questions(self, count, difficulty=None):
        """随机获取指定数量的试题
        
        Args:
            count: 试题数量
            difficulty: 难度级别 (easy, medium, hard)
            
        Returns:
            list: 试题列表
        """
        import random
        
        if difficulty:
            available_questions = [q for q in self.questions if q["difficulty"] == difficulty]
        else:
            available_questions = self.questions
        
        # 如果可用试题数量不足，返回全部
        if len(available_questions) <= count:
            return available_questions
        
        return random.sample(available_questions, count)
    
    def get_question_by_id(self, question_id):
        """根据ID获取试题
        
        Args:
            question_id: 试题ID
            
        Returns:
            dict or None: 试题信息
        """
        for question in self.questions:
            if question["id"] == question_id:
                return question
        return None