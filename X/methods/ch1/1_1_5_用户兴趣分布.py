import json
from datetime import datetime


def calculate_interest_distribution(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算兴趣分布"""
    # 兴趣分类定义
    INTEREST_DISTRIBUTION = {
        "社会": 0,
        "国际关系": 0,
        "文化": 0,
        "科技": 0,
        "政治": 0,
        "经济": 0,
        "其他": 0
    }

    # 转换目标时间格式
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
    hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    
    # 构建小时切片路径（与之前代码保持一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    
    # if not slice_path.exists():
    #     return {k: "0.00%" for k in INTEREST_DISTRIBUTION}

    # 读取切片数据
    with open(slice_path, 'r', encoding='utf-8') as f:
        hourly_posts = json.load(f)
    
    # 统计兴趣分布
    processed_users = set()
    
    for post in hourly_posts:
        user_id = post.get('user_id_str')
        if user_id and user_id not in processed_users:
            processed_users.add(user_id)
            interest = post.get('interest', '').strip()
            
            # 统计兴趣分布
            if interest in INTEREST_DISTRIBUTION:
                INTEREST_DISTRIBUTION[interest] += 1
            else:
                INTEREST_DISTRIBUTION["其他"] += 1

    # 计算百分比
    total = sum(INTEREST_DISTRIBUTION.values())
    if total > 0:
        return {k: f"{(v/total)*100:.2f}%" for k, v in INTEREST_DISTRIBUTION.items()}
    return {k: "0.00%" for k in INTEREST_DISTRIBUTION}

def calc_1_1_5(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（适配新版数据结构）"""
    return calculate_interest_distribution(keywords, target_time, TIME_DIR)

if __name__ == '__main__':
    # 示例调用
    result = calc_1_1_5(target_time='2025-03-08 12:00:00')
    print(json.dumps(result, ensure_ascii=False, indent=2))