# -*- coding: utf-8 -*-
from pathlib import Path
import json
from datetime import datetime

def calculate_sensitivity_index(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """简化的敏感性指数计算（基于文本长度和用户类型）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 初始化指标
        long_text_count = 0  # 长文本帖子数量（敏感话题代理）
        sensitive_user_count = 0  # 敏感用户数量（用户类型为"官方"或"媒体"）
        total_posts = 0
        
        # 检查两个平台

        path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"

            
        with open(path, 'r', encoding='utf-8') as f:
            for post in json.load(f):
                if not isinstance(post, dict):
                    continue
                
                total_posts += 1
                # 指标1：文本长度>100视为敏感内容
                if len(post.get('text', '')) > 100:
                    long_text_count += 1
                # 指标2：用户类型为官方/媒体视为敏感用户
                if post.get('user_type') in ['官方', '媒体']:
                    sensitive_user_count += 1
        
        # 简化计算（权重各50%）
        if total_posts == 0:
            return 0.0
            
        topic_ratio = long_text_count / total_posts  # 敏感内容占比
        user_ratio = sensitive_user_count / (total_posts + 1)  # 敏感用户占比
        
        sensitivity =  topic_ratio +  user_ratio
        return round(sensitivity, 2)

    except Exception as e:
        print(f"计算敏感性指数时出错: {e}")
        return 0.0

def calc_2_7_1(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（敏感性指数计算）"""
    return calculate_sensitivity_index(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_7_1(target_time=target_time)
    print(f"在时间切片 {target_time} 的敏感性指数：{result}")
    print("说明：0-1之间的值，越大表示敏感性越高")