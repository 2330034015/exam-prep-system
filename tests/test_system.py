#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
考试准备系统测试脚本
用于测试系统各组件的基本功能
"""

import os
import sys
import unittest
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data_manager import DataManager
from agents.content_agent import ContentAgent
from agents.planner_agent import PlannerAgent
from agents.quiz_agent import QuizAgent
from agents.scheduler_agent import SchedulerAgent
from agents.analytics_agent import AnalyticsAgent
from agents.refine_agent import RefineAgent


class TestExamPrepSystem(unittest.TestCase):
    """考试准备系统测试类"""
    
    def setUp(self):
        """每个测试用例执行前的准备工作"""
        # 使用测试专用的数据目录
        self.test_data_dir = os.path.join(os.path.dirname(__file__), 'test_data')
        os.makedirs(self.test_data_dir, exist_ok=True)
        
        # 初始化各个组件
        self.data_manager = DataManager(data_dir=self.test_data_dir)
        self.content_agent = ContentAgent(self.data_manager)
        self.planner_agent = PlannerAgent(self.data_manager, self.content_agent)
        self.quiz_agent = QuizAgent(self.data_manager, self.content_agent)
        self.scheduler_agent = SchedulerAgent(self.data_manager)
        self.analytics_agent = AnalyticsAgent(self.data_manager)
        self.refine_agent = RefineAgent(self.data_manager, self.content_agent)
        
        # 加载示例数据
        example_data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'example_data.json')
        if os.path.exists(example_data_path):
            self.content_agent.load_from_json(example_data_path)
    
    def tearDown(self):
        """每个测试用例执行后的清理工作"""
        # 清理测试数据文件
        for filename in os.listdir(self.test_data_dir):
            file_path = os.path.join(self.test_data_dir, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
    
    def test_content_agent(self):
        """测试ContentAgent的基本功能"""
        print("\n测试ContentAgent...")
        
        # 测试获取所有章节
        chapters = self.content_agent.get_all_chapters()
        self.assertGreaterEqual(len(chapters), 5, "章节数量应该不少于5个")
        print(f"✓ 获取到 {len(chapters)} 个章节")
        
        # 测试获取知识点
        knowledge_points = self.content_agent.get_knowledge_points_by_chapter("ch1")
        self.assertGreaterEqual(len(knowledge_points), 3, "第一章应该至少有3个知识点")
        print(f"✓ 获取到第一章的 {len(knowledge_points)} 个知识点")
        
        # 测试获取题目
        questions = self.content_agent.get_questions_by_knowledge_point("kp1_1")
        self.assertGreaterEqual(len(questions), 2, "知识点kp1_1应该至少有2个题目")
        print(f"✓ 获取到知识点kp1_1的 {len(questions)} 个题目")
    
    def test_planner_agent(self):
        """测试PlannerAgent的基本功能"""
        print("\n测试PlannerAgent...")
        
        # 设置考试日期（30天后）
        exam_date = datetime.now() + timedelta(days=30)
        start_date = datetime.now()
        
        # 生成学习计划
        study_plan = self.planner_agent.generate_study_plan(
            start_date=start_date, 
            exam_date=exam_date
        )
        
        self.assertIsNotNone(study_plan, "学习计划应该被成功生成")
        self.assertGreater(len(study_plan), 0, "学习计划应该包含任务")
        print(f"✓ 成功生成包含 {len(study_plan)} 天任务的学习计划")
        
        # 测试获取今日任务
        today_tasks = self.planner_agent.get_today_tasks()
        self.assertIsNotNone(today_tasks, "今日任务应该可以获取")
        print(f"✓ 成功获取今日任务")
    
    def test_quiz_agent(self):
        """测试QuizAgent的基本功能"""
        print("\n测试QuizAgent...")
        
        # 测试按知识点生成测验
        quiz = self.quiz_agent.generate_quiz_by_knowledge_point("kp1_1", num_questions=2)
        self.assertEqual(len(quiz), 2, "测验应该包含2个题目")
        print(f"✓ 成功生成包含2个题目的知识点测验")
        
        # 测试生成混合知识点测验
        mixed_quiz = self.quiz_agent.generate_mixed_quiz(num_questions=5)
        self.assertEqual(len(mixed_quiz), 5, "混合测验应该包含5个题目")
        print(f"✓ 成功生成包含5个题目的混合知识点测验")
        
        # 测试评估答案
        question = quiz[0]
        is_correct = self.quiz_agent.evaluate_answer(question['question_id'], question['correct_answer'])
        self.assertTrue(is_correct, "正确答案应该被评估为正确")
        print("✓ 成功评估答案正确性")
    
    def test_scheduler_agent(self):
        """测试SchedulerAgent的基本功能"""
        print("\n测试SchedulerAgent...")
        
        # 初始化复习计划
        knowledge_point_id = "kp1_1"
        self.scheduler_agent.initialize_review_plan(knowledge_point_id)
        
        # 更新复习记录
        review_success = self.scheduler_agent.update_review(knowledge_point_id, quality=4)
        self.assertTrue(review_success, "复习记录应该被成功更新")
        print("✓ 成功更新复习记录")
        
        # 获取复习计划
        review_plan = self.scheduler_agent.get_review_plan(knowledge_point_id)
        self.assertIsNotNone(review_plan, "复习计划应该存在")
        print(f"✓ 获取到复习计划，下次复习日期: {review_plan['next_review_date']}")
    
    def test_analytics_agent(self):
        """测试AnalyticsAgent的基本功能"""
        print("\n测试AnalyticsAgent...")
        
        # 记录答题
        question_id = "q1_1_1"
        knowledge_point_id = "kp1_1"
        is_correct = True
        
        self.analytics_agent.record_answer(
            question_id=question_id,
            knowledge_point_id=knowledge_point_id,
            is_correct=is_correct,
            timestamp=datetime.now()
        )
        print("✓ 成功记录答题数据")
        
        # 获取知识点统计
        stats = self.analytics_agent.get_knowledge_point_stats(knowledge_point_id)
        self.assertIsNotNone(stats, "知识点统计应该存在")
        print(f"✓ 获取到知识点统计: 练习次数={stats['attempts']}, 正确率={stats['correct_rate']*100:.1f}%")
        
        # 生成学习报告
        report = self.analytics_agent.generate_performance_report()
        self.assertIn('overall', report, "学习报告应该包含总体信息")
        print("✓ 成功生成学习表现报告")
    
    def test_refine_agent(self):
        """测试RefineAgent的基本功能"""
        print("\n测试RefineAgent...")
        
        # 创建错题笔记
        question_id = "q1_1_1"
        user_answer = "A"
        correct_answer = "B"
        
        note_id = self.refine_agent.create_error_note(
            question_id=question_id,
            user_answer=user_answer,
            correct_answer=correct_answer,
            note="需要加强冯·诺依曼体系结构的理解"
        )
        
        self.assertIsNotNone(note_id, "错题笔记应该被成功创建")
        print("✓ 成功创建错题笔记")
        
        # 获取所有错题笔记
        notes = self.refine_agent.get_all_error_notes()
        self.assertGreaterEqual(len(notes), 1, "应该至少有一个错题笔记")
        print(f"✓ 获取到 {len(notes)} 个错题笔记")
    
    def test_integration(self):
        """测试系统集成功能"""
        print("\n测试系统集成...")
        
        # 1. 生成学习计划
        exam_date = datetime.now() + timedelta(days=30)
        study_plan = self.planner_agent.generate_study_plan(
            start_date=datetime.now(),
            exam_date=exam_date
        )
        
        # 2. 获取今日学习的知识点
        today_tasks = self.planner_agent.get_today_tasks()
        if today_tasks and 'knowledge_points' in today_tasks and today_tasks['knowledge_points']:
            knowledge_point_id = today_tasks['knowledge_points'][0]['knowledge_point_id']
            
            # 3. 为该知识点生成测验
            quiz = self.quiz_agent.generate_quiz_by_knowledge_point(knowledge_point_id, num_questions=2)
            
            # 4. 回答问题并记录
            for question in quiz:
                is_correct = question['correct_answer'] == 'A'  # 模拟回答
                self.analytics_agent.record_answer(
                    question_id=question['question_id'],
                    knowledge_point_id=knowledge_point_id,
                    is_correct=is_correct,
                    timestamp=datetime.now()
                )
                
                # 5. 更新复习计划
                quality = 5 if is_correct else 2
                self.scheduler_agent.update_review(knowledge_point_id, quality=quality)
            
            print("✓ 成功完成系统集成测试流程")
        else:
            print("⚠ 今日无学习任务，跳过部分集成测试")


if __name__ == '__main__':
    print("开始测试考试准备系统...")
    unittest.main(verbosity=2)