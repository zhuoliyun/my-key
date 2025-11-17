
import json
from datetime import datetime

def calculate_retweet_distribution(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算各用户类型平均转发量"""
    # 初始化角色转发量字典
    ROLE_RETWEETS = {
        '意见领袖': [],
        '普通网民': [],
        '当事人': [], 
        '官方媒体': [],
        '网络媒体': []
    }

    # 转换目标时间格式
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
    hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    
    # 构建小时切片路径（与之前代码保持一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    # if not slice_path.exists():
    #     print(f"文件 {hour_slice_file} 不存在")
    #     return {k: 0 for k in ROLE_RETWEETS}

    # 读取切片数据
    with open(slice_path, 'r', encoding='utf-8') as f:
        hourly_posts = json.load(f)
    
    # 统计转发量
    for post in hourly_posts:
        role = post.get('user_type')
        retweet_count = post.get('retweet_count', 0)
        
        if role in ROLE_RETWEETS:
            ROLE_RETWEETS[role].append(retweet_count)

    # 计算各角色平均转发量
    result = {}
    for role, values in ROLE_RETWEETS.items():
        result[role] = round(sum(values) / len(values), 2) if values else 0

    return result

def calc_1_2_2(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（转发量分析）"""
    return calculate_retweet_distribution(keywords, target_time, TIME_DIR)

if __name__ == '__main__':
    # 示例调用
    target_time = "2025-03-08 12:00:00"
    result = calc_1_2_2(target_time=target_time)
    print(f"在 {target_time} 各用户类型平均转发量：")
    print(json.dumps(result, ensure_ascii=False, indent=2))