# -*- coding: utf-8 -*-
from collections import defaultdict
from pathlib import Path
import json
from datetime import datetime

def calculate_human_cluster(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """简化的人群聚集指数计算（基于年龄段分布）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 初始化年龄段统计
        age_groups = {
            '18岁以下': 0,
            '18-24岁': 0,
            '25-34岁': 0,
            '35-44岁': 0,
            '45岁以上': 0
        }

        # 检查两个平台数据

        path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"

            
        with open(path, 'r', encoding='utf-8') as f:
            for post in json.load(f):
                if not isinstance(post, dict):
                    continue
                
                age = post.get('age')
                if isinstance(age, int):
                    if age < 18:
                        age_groups['18岁以下'] += 1
                    elif 18 <= age <= 24:
                        age_groups['18-24岁'] += 1
                    elif 25 <= age <= 34:
                        age_groups['25-34岁'] += 1
                    elif 35 <= age <= 44:
                        age_groups['35-44岁'] += 1
                    else:
                        age_groups['45岁以上'] += 1

        # 计算HHI指数
        total_users = sum(age_groups.values())
        if total_users == 0:
            return 0.5  # 默认中间值
            
        hhi = 0.0
        for count in age_groups.values():
            proportion = count / total_users
            hhi += proportion ** 2
        
        # 归一化到0.2-1.0范围（考虑5个分组的最小HHI为0.2）
        normalized_hhi = (hhi - 0.2) / 0.8
        return round(max(normalized_hhi, 0), 2)  # 确保不小于0

    except Exception as e:
        print(f"计算人群聚集指数时出错: {e}")
        return 0.5

def calc_2_6_2(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（人群聚集指数计算）"""
    return calculate_human_cluster(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_6_2(target_time=target_time)
    print(f"在时间切片 {target_time} 的人群聚集指数：{result}")
    print("说明：0-1之间的值，>0.6表示人群集中，<0.3表示分散分布")