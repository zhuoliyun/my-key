import numpy as np

def get_location_by_text(text):
    """
    根据推文文本智能生成地理位置（保留原关键词，自动概率分配）
    参数:
        text: 推文文本内容（自动检测中英文）
    返回:
        地理位置字符串（如'北京市'或'美国'）
    """
    # 保留的关键词库（中国省份+外国国家）
    locations = {
        'china': [
            '北京市', '上海市', '天津市', '重庆市', '广东省', '江苏省', 
            '浙江省', '福建省', '四川省', '湖北省', '山东省', '陕西省',
            '辽宁省', '云南省', '新疆维吾尔自治区', '香港特别行政区',
            '澳门特别行政区', '台湾省', '河北省', '山西省', '吉林省',
            '黑龙江省', '安徽省', '江西省', '河南省', '湖南省',
            '广西壮族自治区', '海南省', '贵州省', '西藏自治区', '甘肃省',
            '青海省', '宁夏回族自治区', '内蒙古自治区'
        ],
        'foreign': [
            '美国', '英国', '加拿大', '澳大利亚', '日本', '德国', '法国',
            '俄罗斯', '新加坡', '马来西亚', '印度尼西亚', '泰国', '越南',
            '印度', '韩国', '意大利', '西班牙', '荷兰', '瑞士', '瑞典',
            '巴西', '墨西哥', '南非', '新西兰', '菲律宾', '巴基斯坦', '其他'
        ]
    }

    # 检测是否中文（简单版）
    is_chinese = any('\u4e00' <= char <= '\u9fff' for char in text)

    # 第一步：选择国家地区（中国/外国）
    if is_chinese:
        region = 'china' if np.random.random() < 0.7 else 'foreign'  # 中文推文70%中国
    else:
        region = 'china' if np.random.random() < 0.2 else 'foreign'  # 英文推文20%中国

    # 第二步：生成动态权重
    loc_list = locations[region]
    if region == 'china':
        # 中国省份权重逻辑
        weights = np.array([
            0.15 if loc in ['北京市', '上海市'] else
            0.10 if loc in ['天津市', '重庆市', '广东省'] else
            0.07 if loc in ['江苏省', '浙江省'] else
            0.05 if '自治区' in loc else
            0.03
            for loc in loc_list
        ])
    else:
        # 外国国家权重逻辑
        weights = np.array([
            0.30 if loc == '美国' else
            0.12 if loc in ['英国', '加拿大'] else
            0.08 if loc in ['日本', '澳大利亚'] else
            0.05 if loc in ['法国', '德国', '俄罗斯'] else
            0.02 if loc != '其他' else
            0.01
            for loc in loc_list
        ])

    # 归一化处理
    weights /= weights.sum()

    # 随机选择并返回
    return np.random.choice(loc_list, p=weights)


# ==================== 使用示例 ====================
if __name__ == '__main__':
    # 示例1：中文推文
    
    # 示例3：批量处理
    tweets = [
        {"text": "拜登和特朗普的辩论"},
        {"text": "US election poll results"},
        {"text": "台湾问题最新动态"}
    ]
    for tweet in tweets:
        print(f"推文: {tweet['text'][:10]}... | 生成位置: {get_location_by_text(tweet['text'])}")