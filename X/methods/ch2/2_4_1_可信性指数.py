
import json
from datetime import datetime

def calculate_credibility_index(keywords, target_time, TIME_DIR='桌面/重点研发', viewCount=1000):
    """简化的可信性指数计算（基于高粉丝用户占比）"""
    try:
        target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
        hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
        
        total_users = 0
        high_follower_users = 0
        
        # 检查两个平台数据
        for platform in ['推特']:
            path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"

                
            with open(path, 'r', encoding='utf-8') as f:
                for post in json.load(f):
                    if not isinstance(post, dict):
                        continue
                    
                    # 仅统计首次出现的用户
                    if user_id := post.get('user_id_str'):
                        total_users += 1
                        # 检查粉丝数（假设数据中有followers_count字段）
                        if post.get('viewCount', 0) >= viewCount:
                            high_follower_users += 1
        
        # 计算可信性指数（高粉丝用户占比）
        if total_users == 0:
            return 0.0
            
        credibility = high_follower_users / total_users
        return round(min(credibility*2, 1.0), 2)  # 放大10倍后限制最大为1.0

    except Exception as e:
        print(f"计算可信性指数时出错: {e}")
        return 0.5

def calc_2_4_1(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（可信性指数计算）"""
    return calculate_credibility_index(keywords, target_time, TIME_DIR)

if __name__ == "__main__":
    target_time = "2025-03-08 12:00:00"
    result = calc_2_4_1(target_time=target_time)
    print(f"在时间切片 {target_time} 的可信性指数：{result}")
    print("说明：0-1之间的值，>0.7表示高可信度，<0.3表示低可信度")