# -*- coding: utf-8 -*-
from pathlib import Path
import json
from datetime import datetime

def calculate_platform_cluster(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """简化的平台聚集指数计算（微博 vs 推特）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 初始化平台用户数
        platform_users = {
            '微博': set(),
            '推特': set()
        }
        
        # 统计推特用户
        twitter_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"

        with open(twitter_path, 'r', encoding='utf-8') as f:
            for post in json.load(f):
                if user_id := post.get('user_id_str'):
                    platform_users['推特'].add(user_id)
        
        # 计算各平台用户比例
        total_users = sum(len(users) for users in platform_users.values())
        if total_users == 0:
            return 0.5  # 默认中间值
            
        # 简化HHI计算（仅两个平台）
        weibo_ratio = len(platform_users['微博']) / total_users
        twitter_ratio = len(platform_users['推特']) / total_users
        hhi = weibo_ratio**2 + twitter_ratio**2
        
        # 将HHI归一化到0.5-1.0范围（因为只有两个平台）
        normalized_hhi = 0.5 + (hhi - 0.5) * 2  # 线性映射
        return round(min(max(normalized_hhi, 0), 1), 1)  # 限制在0-1之间

    except Exception as e:
        print(f"计算聚集指数时出错: {e}")
        return 0.5

def calc_2_6_3(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（平台聚集指数计算）"""
    return calculate_platform_cluster(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_6_3(target_time=target_time)
    print(f"在时间切片 {target_time} 的平台聚集指数：{result}")
    print("说明：0-1之间的值，>0.7表示高度集中，<0.3表示分散分布")