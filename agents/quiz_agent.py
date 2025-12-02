#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
试题生成与评分代理 (QuizAgent)
负责按知识点生成测验并进行判分
"""

import random


class QuizAgent:
    def __init__(self, content_agent):
        """
        初始化QuizAgent
        
        Args:
            content_agent: 资料管理代理实例
        """
        self.content_agent = content_agent
    
    def generate_quiz_by_knowledge_point(self, knowledge_point_id, question_count=5):
        """
        根据知识点生成测验
        
        Args:
            knowledge_point_id: 知识点ID
            question_count: 试题数量
            
        Returns:
            dict: 测验信息
        """
        # 获取知识点信息
        knowledge_point = self.content_agent.get_knowledge_point_by_id(knowledge_point_id)
        if not knowledge_point:
            raise ValueError(f"知识点ID {knowledge_point_id} 不存在")
        
        # 获取该知识点的所有试题
        available_questions = self.content_agent.get_questions_by_knowledge_point(knowledge_point_id)
        
        if not available_questions:
            raise ValueError(f"知识点 {knowledge_point['name']} 暂无试题")
        
        # 随机选择试题
        if len(available_questions) < question_count:
            selected_questions = available_questions
        else:
            selected_questions = random.sample(available_questions, question_count)
        
        # 打乱选项顺序
        for question in selected_questions:
            # 保存正确答案以便判分
            question["original_correct_answer"] = question["correct_answer"]
            # 复制选项列表并打乱
            options = question["options"].copy()
            random.shuffle(options)
            question["shuffled_options"] = options
        
        # 创建测验
        quiz = {
            "id": f"quiz_{random.randint(10000, 99999)}",
            "knowledge_point_id": knowledge_point_id,
            "knowledge_point_name": knowledge_point["name"],
            "chapter_id": knowledge_point["chapter_id"],
            "total_questions": len(selected_questions),
            "questions": selected_questions,
            "start_time": None,
            "end_time": None,
            "completed": False
        }
        
        return quiz
    
    def generate_mixed_quiz(self, knowledge_point_ids=None, question_count=10, difficulty=None):
        """
        生成混合知识点的测验
        
        Args:
            knowledge_point_ids: 知识点ID列表，如果为None则使用所有知识点
            question_count: 试题数量
            difficulty: 难度级别 (easy, medium, hard)
            
        Returns:
            dict: 测验信息
        """
        all_questions = []
        
        if knowledge_point_ids:
            # 从指定知识点获取试题
            for kp_id in knowledge_point_ids:
                questions = self.content_agent.get_questions_by_knowledge_point(kp_id)
                if difficulty:
                    questions = [q for q in questions if q["difficulty"] == difficulty]
                all_questions.extend(questions)
        else:
            # 随机获取试题
            all_questions = self.content_agent.get_random_questions(question_count, difficulty)
        
        if not all_questions:
            raise ValueError("没有符合条件的试题")
        
        # 随机选择试题
        if len(all_questions) < question_count:
            selected_questions = all_questions
        else:
            selected_questions = random.sample(all_questions, question_count)
        
        # 打乱选项顺序
        for question in selected_questions:
            question["original_correct_answer"] = question["correct_answer"]
            options = question["options"].copy()
            random.shuffle(options)
            question["shuffled_options"] = options
        
        # 创建混合测验
        quiz = {
            "id": f"quiz_{random.randint(10000, 99999)}",
            "type": "mixed",
            "knowledge_point_ids": knowledge_point_ids,
            "difficulty": difficulty,
            "total_questions": len(selected_questions),
            "questions": selected_questions,
            "start_time": None,
            "end_time": None,
            "completed": False
        }
        
        return quiz
    
    def start_quiz(self, quiz):
        """
        开始测验
        
        Args:
            quiz: 测验对象
            
        Returns:
            dict: 更新后的测验对象
        """
        from datetime import datetime
        quiz["start_time"] = datetime.now().isoformat()
        return quiz
    
    def evaluate_answer(self, question, user_answer):
        """
        评估单个试题的答案
        
        Args:
            question: 试题对象
            user_answer: 用户答案
            
        Returns:
            dict: 评估结果
        """
        is_correct = user_answer == question["original_correct_answer"]
        
        return {
            "question_id": question["id"],
            "user_answer": user_answer,
            "correct_answer": question["original_correct_answer"],
            "is_correct": is_correct
        }
    
    def submit_quiz(self, quiz, user_answers):
        """
        提交测验并评分
        
        Args:
            quiz: 测验对象
            user_answers: 用户答案字典，格式为 {question_id: user_answer}
            
        Returns:
            dict: 测验结果
        """
        from datetime import datetime
        
        # 确保测验已开始
        if not quiz.get("start_time"):
            raise ValueError("请先开始测验")
        
        # 计算测验结果
        results = []
        correct_count = 0
        total_score = 0
        
        for question in quiz["questions"]:
            question_id = question["id"]
            user_answer = user_answers.get(question_id, "")
            evaluation = self.evaluate_answer(question, user_answer)
            results.append(evaluation)
            
            if evaluation["is_correct"]:
                correct_count += 1
                # 根据难度计算分数
                difficulty_score = {
                    "easy": 1,
                    "medium": 2,
                    "hard": 3
                }.get(question.get("difficulty", "medium"), 2)
                total_score += difficulty_score
        
        # 计算正确率
        accuracy = correct_count / len(quiz["questions"]) * 100 if quiz["questions"] else 0
        
        # 更新测验信息
        quiz["end_time"] = datetime.now().isoformat()
        quiz["completed"] = True
        quiz["results"] = results
        
        # 创建综合报告
        report = {
            "quiz_id": quiz["id"],
            "start_time": quiz["start_time"],
            "end_time": quiz["end_time"],
            "total_questions": quiz["total_questions"],
            "correct_answers": correct_count,
            "accuracy": accuracy,
            "total_score": total_score,
            "detailed_results": results,
            "knowledge_point_analysis": self._analyze_knowledge_points(results, quiz)
        }
        
        # 根据正确率给出评价
        if accuracy >= 90:
            report["evaluation"] = "优秀！你对这部分知识掌握得非常好。"
        elif accuracy >= 70:
            report["evaluation"] = "良好！继续保持，有少量知识点需要加强。"
        elif accuracy >= 60:
            report["evaluation"] = "及格！建议重新复习相关知识点。"
        else:
            report["evaluation"] = "需要努力！请重点复习相关章节内容。"
        
        return report
    
    def _analyze_knowledge_points(self, results, quiz):
        """
        分析知识点掌握情况
        
        Args:
            results: 测验结果列表
            quiz: 测验对象
            
        Returns:
            dict: 知识点分析
        """
        kp_stats = {}
        
        # 为每个问题记录知识点的掌握情况
        for i, result in enumerate(results):
            question_id = result["question_id"]
            question = next((q for q in quiz["questions"] if q["id"] == question_id), None)
            
            if question:
                kp_id = question["knowledge_point_id"]
                if kp_id not in kp_stats:
                    kp_stats[kp_id] = {
                        "knowledge_point_id": kp_id,
                        "total_questions": 0,
                        "correct_answers": 0,
                        "accuracy": 0,
                        "question_ids": []
                    }
                
                kp_stats[kp_id]["total_questions"] += 1
                if result["is_correct"]:
                    kp_stats[kp_id]["correct_answers"] += 1
                kp_stats[kp_id]["question_ids"].append(question_id)
        
        # 计算每个知识点的正确率
        for kp_id in kp_stats:
            stats = kp_stats[kp_id]
            stats["accuracy"] = stats["correct_answers"] / stats["total_questions"] * 100
        
        return list(kp_stats.values())
    
    def generate_quality_score(self, accuracy):
        """
        根据正确率生成质量分（用于SM-2算法）
        
        Args:
            accuracy: 正确率（0-100）
            
        Returns:
            int: 质量分（0-5）
        """
        if accuracy >= 95:
            return 5  # 完美
        elif accuracy >= 85:
            return 4  # 很好
        elif accuracy >= 75:
            return 3  # 良好
        elif accuracy >= 65:
            return 2  # 一般
        elif accuracy >= 55:
            return 1  # 较差
        else:
            return 0  # 很差
    
    def get_wrong_questions(self, quiz_results):
        """
        获取答错的试题
        
        Args:
            quiz_results: 测验结果
            
        Returns:
            list: 答错的试题ID列表
        """
        wrong_questions = []
        for result in quiz_results.get("detailed_results", []):
            if not result["is_correct"]:
                wrong_questions.append({
                    "question_id": result["question_id"],
                    "user_answer": result["user_answer"],
                    "correct_answer": result["correct_answer"]
                })
        return wrong_questions