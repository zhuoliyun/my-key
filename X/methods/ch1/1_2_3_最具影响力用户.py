# -*- coding: utf-8 -*-
from collections import defaultdict
from datetime import datetime
import json


def calculate_top_influential_users(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算影响力Top5用户（仅返回ID）"""
    # 转换目标时间格式
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    except ValueError:
        print("错误：时间格式应为 YYYY-MM-DD HH:MM:SS")
        return []

    # 构建小时切片路径
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    # if not slice_path.exists():
    #     print(f"时间切片文件 {hour_slice_file} 不存在")
    #     return []

    # 初始化用户影响力字典
    user_influence = defaultdict(float)

    # 读取切片数据
    try:
        with open(slice_path, 'r', encoding='utf-8') as f:
            hourly_posts = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"文件读取错误: {e}")
        return []

    # 计算用户影响力
    for post in hourly_posts:
        if not isinstance(post, dict):
            continue
            
        # 影响力计算公式
        influence = (
            post.get("favorite_count", 0) * 0.3 +
            post.get("viewCount", 0) * 0.1 +
            post.get("retweet_count", 0) * 0.4 +
            post.get("reply_count", 0) * 0.2
        )
        
        if user_id := post.get("user_id_str"):
            user_influence[user_id] += influence

    # 获取Top5用户ID
    top_users = sorted(
        user_influence.items(),
        key=lambda x: x[1],
        reverse=True
    )[:5]
    
    return [user_id for user_id, _ in top_users]

def calc_1_2_3(keywords='两会', target_time='2025-08-01 15:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（仅返回影响力Top5用户ID）"""
    return calculate_top_influential_users(keywords, target_time, TIME_DIR)

if __name__ == '__main__':
    target_time = "2025-03-01 15:00:00"
    result = calc_1_2_3(target_time=target_time)
    print(f"在时间切片 {target_time} 中，影响力Top5用户ID：")
    print(json.dumps(result, ensure_ascii=False, indent=2))