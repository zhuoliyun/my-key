# -*- coding: utf-8 -*-
from datetime import datetime
import json


def calculate_spreaders(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算传播者指标（平均每用户传播量）"""
    # 平台用户基数
    PLATFORM_USERS = 10000000000
    
    # 转换目标时间格式
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    except ValueError:
        print("错误：时间格式应为 YYYY-MM-DD HH:MM:SS")
        return 0

    # 构建小时切片路径（与项目一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"


    # 计算总传播量（浏览量）
    total_spread = 0
    try:
        with open(slice_path, 'r', encoding='utf-8') as f:
            hourly_posts = json.load(f)
            
            for post in hourly_posts:
                if isinstance(post, dict):
                    total_spread += post.get('viewCount', 0)  # 使用浏览量作为传播量指标
    except (json.JSONDecodeError, UnicodeDecodeError):
        return 0

    # 计算并返回平均每用户传播量
    return total_spread // PLATFORM_USERS

def calc_1_3_1(keywords='美国大选', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（传播者指标计算）"""
    return calculate_spreaders(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2024-11-08 12:00:00"
    result = calc_1_3_1(target_time=target_time)
    print(f"在时间切片 {target_time} 的传播者指标（平均每用户传播量）：{result}")