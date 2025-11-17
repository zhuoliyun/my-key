# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
import json


def calculate_lapsed_posts(keywords, target_time, TIME_DIR='桌面/重点研发', time_window_hours=24):
    """基于时序数据计算停滞帖子数量（简化版停滞者指标）"""
    try:
        # 解析目标时间
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        current_hour_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 计算24小时前的时间点
        threshold_dt = target_dt - timedelta(hours=time_window_hours)
        threshold_hour_file = threshold_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 构建当前和24小时前的文件路径
        current_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{current_hour_file}"
        threshold_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{threshold_hour_file}"


        # 读取24小时前的帖子ID集合
        with open(threshold_path, 'r', encoding='utf-8') as f:
            threshold_posts = {post.get('post_id') for post in json.load(f) if isinstance(post, dict)}
        
        # 读取当前时间的帖子ID集合
        with open(current_path, 'r', encoding='utf-8') as f:
            current_posts = {post.get('post_id') for post in json.load(f) if isinstance(post, dict)}
        
        # 计算在24小时前存在但当前不存在的帖子数量（近似停滞者）
        lapsed_posts = threshold_posts - current_posts
        return len(lapsed_posts)

    except Exception as e:
        print(f"计算停滞帖子数量时出错: {e}")
        return 0

def calc_1_3_4(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（停滞帖子数量计算）"""
    return calculate_lapsed_posts(keywords, target_time, TIME_DIR, time_window_hours=24)

if __name__ == "__main__":
    target_time = "2025-02-21 12:00:00"
    result = calc_1_3_4(target_time=target_time)
    print(f"在 {target_time} 的24小时停滞帖子数量：{result}")