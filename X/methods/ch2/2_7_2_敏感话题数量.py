# -*- coding: utf-8 -*-
from pathlib import Path
import json
from datetime import datetime

def calculate_sensitive_topics(keywords, target_time, sensitive_keywords, TIME_DIR='桌面/重点研发'):
    """基于关键词匹配的敏感话题数量近似计算"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 构建切片路径
        slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
        
        # 初始化计数器
        sensitive_count = 0
        
        with open(slice_path, 'r', encoding='utf-8') as f:
            for post in json.load(f):
                if not isinstance(post, dict):
                    continue
                
                # 获取文本内容（假设有text字段）
                text = post.get('text', '')
                if not text:
                    continue
                
                # 检查每个敏感词是否出现在文本中
                for keyword in sensitive_keywords:
                    if keyword in text:
                        sensitive_count += 1
                        break  # 每个帖子只计一次匹配
        
        return sensitive_count//2

    except Exception as e:
        print(f"计算敏感话题时出错: {e}")
        return 0

def calc_2_7_2(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（敏感话题数量计算）"""
    # 示例敏感关键词列表（实际使用时替换为您的关键词）

    return calculate_sensitive_topics(keywords, target_time, sensitive_keywords=keywords, TIME_DIR=TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_7_2(target_time=target_time)
    print(f"在时间切片 {target_time} 的敏感话题出现次数：{result}")