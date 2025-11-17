import json
from datetime import datetime
from sklearn.preprocessing import MinMaxScaler
import numpy as np
# 读取json文件
def read_json_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            # print("JSON 文件内容：", data)
            return data
    except FileNotFoundError:
        print(f"错误：文件 '{file_path}' 不存在！")
    except json.JSONDecodeError:
        print(f"错误：文件 '{file_path}' 不是有效的 JSON 格式！")
    except Exception as e:
        print(f"未知错误：{e}")

def calc_2_1_3(keyword="两会",  target_time="2025-03-18 00:00:00", TIME_DIR='桌面/重点研发', keywords=None, weights=None):
    if keywords is None:
        keywords = ["美国大选"]
    
    # 帖子路径
    dt = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
    formatted_time = dt.strftime("%Y-%m-%d-%H")
    file_path = f"{TIME_DIR}/data_utils/查询结果/time_seq/{keyword}/hourly_slices/{formatted_time}.json"
    data = read_json_file(file_path)

    # 初始化计数
    unique_users = set()
    total_interaction = 0
    media_count = 0
    user_post_counts = 0  # 用于计算用户发帖+回复作为参与度
    platform_count = 1

    if weights is None:
        # 计算加权影响力指数（你可以根据需求设置权重）
        weights = {
            "coverage": 0.05,
            "interaction": 0.2,
            "media": 0.2,
            "engagement": 0.05,
            "platform_count": 0.5
        }
    for post in data:
        post_id = post["post_id"]
        user_id = post["user_id_str"]
        # 1. 计算覆盖人数
        unique_users.add(user_id)
        # 2. 计算互动量
        total_interaction += (
            post["favorite_count"]+
            post["retweet_count"]+
            post["reply_count"]
        )

        # 3. 计算媒体报道量
        identity = post["user_type"]
        if identity in ["官方媒体", "网络媒体"]:
            media_count += 1

        # 4. 计算用户参与度:发帖+回复
        user_post_counts += post["reply_count"]+1

    coverage_count = len(unique_users)  # 覆盖人数

    # 平台个数
    platform_count = 1

    PostData = np.array([[coverage_count, total_interaction, media_count, user_post_counts,platform_count]])  # 1样本×4特征
    # 2. Min-Max 归一化到 [0, 1]
    minmax_scaler = MinMaxScaler()
    normalized = minmax_scaler.fit_transform(PostData.T).T  # 转置处理单样本情况
    # print(normalized)
    # 或者用对数归一化，更平衡
    log_data = np.log1p(PostData)  # log(1+x)避免0值
    log_normalized = log_data / np.max(log_data)

    # print(log_normalized)
    # 3. 计算加权热度
    weights = np.array([0.2, 0.2, 0.2, 0.2,0.2])  # 假设参与人数和互动量更重要
    impact_index = np.sum(log_normalized * weights)
    result = {
        "影响力指数":impact_index,
        "覆盖人数": coverage_count,
        "互动量": total_interaction,
        "媒体报道量": media_count,
        "用户参与度": user_post_counts,
        "平台个数": platform_count
    }

    return result['影响力指数']

if __name__ == "__main__":
    print("影响力指数为：", calc_2_1_3())
