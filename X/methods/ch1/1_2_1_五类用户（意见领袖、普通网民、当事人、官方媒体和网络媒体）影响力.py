
import json
from datetime import datetime


def calculate_influence_distribution(keywords, target_time, TIME_DIR='桌面/重点研发'):
    """基于小时切片计算用户影响力分布"""
    # 初始化角色影响力字典
    ROLE_INFLUENCE = {
        '意见领袖': [],
        '普通网民': [],
        '当事人': [], 
        '官方媒体': [],
        '网络媒体': [],
    }

    # 转换目标时间格式
    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
    hour_slice_file = target_dt.strftime('%Y-%m-%d-%H') + '.json'
    
    # 构建小时切片路径（与之前代码保持一致）
    slice_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keywords}/hourly_slices/{hour_slice_file}"
    
    # if not slice_path.exists():
    #     print(f"文件 {hour_slice_file} 不存在，目标时间切片无数据。")
    #     return {k: 0 for k in ROLE_INFLUENCE}

    # 读取切片数据
    with open(slice_path, 'r', encoding='utf-8') as f:
        hourly_posts = json.load(f)
    
    # 统计影响力
    for post in hourly_posts:
        # 获取用户角色类型
        role = post.get('user_type', '其他').strip()
        
        # 计算单条内容影响力 (加权公式可根据需求调整)
        influence = (
            post.get('favorite_count', 0) * 0.3 +
            post.get('viewCount', 0) * 0.1 + 
            post.get('retweet_count', 0) * 0.4 +
            post.get('reply_count', 0) * 0.2
        )
        
        # 按角色分类存储
        if role in ROLE_INFLUENCE:
            ROLE_INFLUENCE[role].append(influence)
    
    # 计算各角色平均影响力
    result = {}
    for role, values in ROLE_INFLUENCE.items():
        if values:
            result[role] = round(sum(values) / len(values), 2)
        else:
            result[role] = 0

    return result

def calc_1_2_1(keywords='两会', target_time='2025-03-08 12:00:00', TIME_DIR='桌面/重点研发'):
    """主分析函数（影响力计算）"""
    return calculate_influence_distribution(keywords, target_time, TIME_DIR)

if __name__ == '__main__':
    # 示例调用
    result = calc_1_2_1(target_time='2025-03-08 12:00:00')
    print(json.dumps(result, ensure_ascii=False, indent=2))