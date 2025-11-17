import json
from datetime import datetime

def calculate_region_distribution(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算地域分布"""
    # 标准化省份字典
    PROVINCES = {
        "北京市": 0, "上海市": 0, "天津市": 0, "重庆市": 0,
        "河北省": 0, "山西省": 0, "辽宁省": 0, "吉林省": 0, "黑龙江省": 0,
        "江苏省": 0, "浙江省": 0, "安徽省": 0, "福建省": 0, "江西省": 0,
        "山东省": 0, "河南省": 0, "湖北省": 0, "湖南省": 0, "广东省": 0,
        "海南省": 0, "四川省": 0, "贵州省": 0, "云南省": 0, "陕西省": 0,
        "甘肃省": 0, "青海省": 0, "内蒙古自治区": 0, "广西壮族自治区": 0,
        "西藏自治区": 0, "宁夏回族自治区": 0, "新疆维吾尔自治区": 0,
        "香港特别行政区": 0, "澳门特别行政区": 0, "台湾省": 0
    }

    # 转换目标时间格式
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
    hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    
    # 构建小时切片路径
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    

    # 读取切片数据
    with open(slice_path, 'r', encoding='utf-8') as f:
        hourly_posts = json.load(f)
    
    # 统计地域分布（直接从切片数据获取place）
    province_counts = PROVINCES.copy()
    processed_users = set()
    
    for post in hourly_posts:
        user_id = post.get('user_id_str')
        if user_id and user_id not in processed_users:
            processed_users.add(user_id)
            place = post.get('place', '')
            if place in province_counts:
                province_counts[place] += 1
    
    # 计算百分比
    total = sum(province_counts.values())
    if total > 0:
        return {k: f"{(v/total)*100:.2f}" for k, v in province_counts.items()}
    return {k: "0.00" for k in PROVINCES}

def calc_1_1_1(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='data_utils'):
    """主分析函数（适配新版数据结构）"""
    # 无需单独加载用户数据，直接从切片获取
    return calculate_region_distribution(keywords, target_time, TIME_DIR)

if __name__ == '__main__':
    # 示例调用
    result = calc_1_1_1(target_time='2025-03-08 12:00:00')
    print(json.dumps(result, ensure_ascii=False, indent=2))