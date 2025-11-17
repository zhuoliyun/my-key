# -*- coding: utf-8 -*-
from collections import defaultdict
from datetime import datetime
import json


def calculate_top_negative_users(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算纯负面内容Top5用户（仅返回ID）"""
    # 转换目标时间格式
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    except ValueError:
        print("错误：时间格式应为 YYYY-MM-DD HH:MM:SS")
        return []

    # 构建小时切片路径（与之前代码保持一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    # if not slice_path.exists():
    #     print(f"时间切片文件 {hour_slice_file} 不存在")
    #     return []

    # 初始化数据结构
    user_negative_counts = defaultdict(int)
    positive_users = set()  # 存储发布过正面内容的用户

    # 读取切片数据
    try:
        with open(slice_path, 'r', encoding='utf-8') as f:
            hourly_posts = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"文件读取错误: {e}")
        return []

    # 第一遍：记录所有发布过正面内容的用户
    for post in hourly_posts:
        if not isinstance(post, dict):
            continue
            
        if (user_id := post.get('user_id_str')) and post.get('emotions') == '正面':
            positive_users.add(user_id)

    # 第二遍：统计负面内容（排除正面用户）
    for post in hourly_posts:
        if not isinstance(post, dict):
            continue
            
        if ((user_id := post.get('user_id_str')) and 
            user_id not in positive_users and 
            post.get('emotions') == '负面'):
            user_negative_counts[user_id] += 1

    # 获取Top5用户ID
    top_users = sorted(
        user_negative_counts.items(),
        key=lambda x: x[1],
        reverse=True
    )[:5]
    
    return [user_id for user_id, _ in top_users]

def calc_1_2_5(keywords='两会', target_time='2025-03-01 15:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（纯负面内容用户排名）"""
    return calculate_top_negative_users(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-01 15:00:00"
    result = calc_1_2_5(target_time=target_time)
    print(f"截止 {target_time} 的纯负面内容Top5用户ID：")
    print(json.dumps(result, ensure_ascii=False, indent=2))