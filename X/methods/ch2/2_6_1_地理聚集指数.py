# -*- coding: utf-8 -*-
from collections import defaultdict

import json
from datetime import datetime

def calculate_geo_cluster(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """简化的地理聚集指数计算（基于省份分布）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 初始化省份统计
        province_dist = defaultdict(int)
        total_users = 0
        
        # 检查两个平台数据

        path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"

            
        with open(path, 'r', encoding='utf-8') as f:
            for post in json.load(f):
                if not isinstance(post, dict):
                    continue
                
                if (place := post.get('place')) and (user_id := post.get('user_id_str')):
                    # 简单提取省份（假设place格式为"省,市"或"省份"）
                    province = place.split(',')[0].replace('省', '').replace('市', '')
                    if province in ['北京', '天津', '上海', '重庆']:
                        province_dist[province] += 1
                    elif '自治区' in province:
                        province_dist[province[:2]] += 1  # 取前两个字
                    else:
                        province_dist[province] += 1
                    total_users += 1
        
        # 计算HHI指数
        if total_users == 0:
            return 0.5  # 默认中间值
            
        hhi = sum((count/total_users)**2 for count in province_dist.values())
        
        # 归一化到0.2-1.0范围（考虑34个省级行政区的最小HHI≈0.03）
        normalized_hhi = 0.2 + (hhi - 0.03) * (0.8/0.97)
        return round(max(normalized_hhi, 0), 2)  # 确保不小于0

    except Exception as e:
        print(f"计算地理聚集指数时出错: {e}")
        return 0.5

def calc_2_6_1(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（地理聚集指数计算）"""
    return calculate_geo_cluster(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_6_1(target_time=target_time)
    print(f"在时间切片 {target_time} 的地理聚集指数：{result}")
    print("说明：0-1之间的值，>0.6表示地理集中，<0.3表示分散分布")