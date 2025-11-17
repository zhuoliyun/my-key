# -*- coding: utf-8 -*-
from pathlib import Path
import json
from datetime import datetime

def count_sensitive_users(keywords, target_time, length_threshold=100, TIME_DIR='桌面/重点研发'):
    """基于文本长度统计敏感用户数量（简化版）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        # 构建路径（同时检查微博和推特）
        path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
            
        
        sensitive_users = set()
        
       
                
        with open(path, 'r', encoding='utf-8') as f:
            for post in json.load(f):
                if not isinstance(post, dict):
                    continue
                
                # 判断条件：文本长度超过阈值即视为敏感用户
                text = post.get('text', '')
                if len(text) >= length_threshold:
                    if user_id := post.get('user_id_str'):
                        sensitive_users.add(user_id)
        
        return len(sensitive_users)

    except Exception as e:
        print(f"统计敏感用户时出错: {e}")
        return 0

def calc_2_7_3(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（敏感用户统计）"""
    return count_sensitive_users(keywords, target_time, length_threshold=100, TIME_DIR=TIME_DIR)  # 可调整阈值

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_7_3(target_time=target_time)
    print(f"在时间切片 {target_time} 的敏感用户数量：{result}（基于文本长度判定）")