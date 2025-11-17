# -*- coding: utf-8 -*-
from datetime import datetime
import json


def calculate_potential_users(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算潜在用户数量"""
    # 平台用户基数（可根据实际情况调整）
    PLATFORM_USERS = 1000000
    
    # 转换目标时间格式
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    except ValueError:
        print("错误：时间格式应为 YYYY-MM-DD HH:MM:SS")
        return None

    # 构建小时切片路径（与之前代码保持一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    # if not slice_path.exists():
    #     print(f"时间切片文件 {hour_slice_file} 不存在")
    #     return None

    # 计算总浏览量
    total_views = 0
    try:
        with open(slice_path, 'r', encoding='utf-8') as f:
            hourly_posts = json.load(f)
            
            for post in hourly_posts:
                if isinstance(post, dict):
                    total_views += post.get('viewCount', 0)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"文件读取错误: {e}")
        return None

    # 计算潜在用户数量（公式可根据业务需求调整）
    potential_users = PLATFORM_USERS - (2 * total_views) // PLATFORM_USERS
    
    return potential_users


def calc_1_3_1(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（潜在用户数量计算）"""
    return calculate_potential_users(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_1_3_1(target_time=target_time)
    if result:
        print(f"在时间切片 {target_time} 中的潜在用户分析结果：")
        print(json.dumps(result, ensure_ascii=False, indent=2))